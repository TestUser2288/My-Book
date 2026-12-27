"""Tools for chapter 5 (data engineering), shared by the book's hidden blocks and the workbook.

Contents: reading the dirty sources, cleaning the orders (pandas), quality rules, normalization and matching,
a LOCAL HTTP server (HTML page + paginated JSON API with rate limiting) for data collection, a lineage log.
No outside connection: everything runs locally, with seeds and counters (no clock) so that it stays deterministic.
"""
import json
import os
import re
import threading
import unicodedata
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(ROOT, "data", "sources")


def read_source(name, **kw):
    """Reads a raw export AS IS: everything as text (dtype=str), so that nothing is lost or guessed."""
    return pd.read_csv(os.path.join(SOURCES, name + ".csv"), dtype=str, keep_default_na=False, na_values=[""], **kw)


# ----------------------------------------------------------------------------- transforming the orders
def parse_date(s):
    """Three formats occur: YYYY-MM-DD, DD/MM/YYYY (with slashes) and MM-DD-YYYY (hyphens, year last)."""
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return pd.NaT
    s = str(s).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", s):
        return pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    if re.fullmatch(r"\d{2}-\d{2}-\d{4}", s):
        return pd.to_datetime(s, format="%m-%d-%Y", errors="coerce")
    return pd.NaT


def type_orders(raw):
    """Typing: dates, prices with a decimal comma, quantities. Removes NO row (that is the next step's job)."""
    d = raw.copy()
    d["date"] = d["date"].map(parse_date)
    d["unit_price"] = pd.to_numeric(d["unit_price"].str.replace(",", ".", regex=False), errors="coerce")
    d["quantity"] = pd.to_numeric(d["quantity"], errors="coerce")
    d["order_id"] = d["order_id"].astype(int)
    d["customer_id"] = d["customer_id"].astype(int)
    return d


def reject_reason(d, known_customers, known_products):
    """Reason for rejecting a typed row (None if the row is accepted). Business rules, in order of severity."""
    m = pd.Series([None] * len(d), index=d.index, dtype=object)
    m[d["quantity"].isna()] = "missing quantity"
    m[d["quantity"] < 1] = "zero or negative quantity"
    m[d["unit_price"].isna() | (d["unit_price"] <= 0)] = "invalid price"
    m[~d["product_id"].isin(known_products)] = "unknown product"
    m[~d["customer_id"].isin(known_customers)] = "unknown customer"
    m[d["date"].isna()] = "unreadable date"
    return m


def etl_orders(raw, known_customers, known_products):
    """Full in-memory pipeline: typing -> deduplication -> rejects. Returns (clean, rejects, statistics)."""
    typed = type_orders(raw)
    before = len(typed)
    dedup = typed.drop_duplicates()
    unique_key = dedup.drop_duplicates("order_id")
    reason = reject_reason(unique_key, known_customers, known_products)
    clean = unique_key[reason.isna()].copy()
    clean["amount"] = (clean["quantity"] * clean["unit_price"]).round(2)
    rejects = unique_key[reason.notna()].assign(reason=reason[reason.notna()])
    stats = {"raw_rows": before, "after_exact_duplicates": len(dedup), "after_unique_key": len(unique_key),
             "rejects": len(rejects), "clean": len(clean)}
    return clean, rejects, stats


# ----------------------------------------------------------------------------- normalizing labels
ABBREVIATIONS = {"cer.": "ceramic", "cot.": "cotton", "sil.": "silver"}
STOP_WORDS = {"in", "of", "the", "a", "an", "with", "lot", "(lot)"}


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")


def normalize(s, expand=True, sort=True):
    """Lowercase, no accents, abbreviations expanded, stop words removed, tokens sorted."""
    t = str(s).lower().strip()
    t = re.sub(r"\s+", " ", t)
    if expand:
        for a, b in ABBREVIATIONS.items():
            t = t.replace(a, b)
    t = strip_accents(t)
    tokens = [w for w in re.findall(r"[a-z0-9]+", t) if w not in {strip_accents(x).strip("()") for x in STOP_WORDS}]
    return " ".join(sorted(tokens) if sort else tokens)


# ----------------------------------------------------------------------------- local HTTP server (section 5.5)
class _Handler(BaseHTTPRequestHandler):
    """Small fictitious site: /robots.txt, /catalog (HTML), /api/reviews?page=&size= (paginated JSON, rate limited)."""

    counter = 0                        # number of requests received on /api (DETERMINISTIC limit: 1 request out of 7 is refused)

    def log_message(self, *a, **k):    # silence
        pass

    def _send(self, code, body, type_="application/json", headers=None):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_ + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        srv = self.server
        if u.path == "/robots.txt":
            return self._send(200, "User-agent: *\nDisallow: /private/\nCrawl-delay: 1\n", "text/plain")
        if u.path == "/private/customers":
            return self._send(403, json.dumps({"error": "forbidden"}))
        if u.path in ("/catalog", "/catalog-v2"):
            rows = []
            for _, r in srv.catalog.iterrows():
                if u.path == "/catalog":
                    rows.append(f'<div class="product" data-id="{r.product_id}"><h3 class="name">{r.label}</h3>'
                                f'<span class="price">${r.list_price:.2f}</span><span class="cat">Category {r.category}</span></div>')
                else:                      # new layout: the classes change, and so does the structure
                    rows.append(f'<article id="{r.product_id}"><a>{r.label}</a><p><b>{r.list_price:.2f}</b> USD</p></article>')
            return self._send(200, "<html><body>" + "".join(rows) + "</body></html>", "text/html")
        if u.path == "/api/reviews":
            type(self).counter += 1
            if type(self).counter % 7 == 0:
                return self._send(429, json.dumps({"error": "too many requests"}), headers={"Retry-After": "0"})
            page, size = int(q.get("page", ["1"])[0]), int(q.get("size", ["50"])[0])
            rv = srv.reviews
            chunk = rv.iloc[(page - 1) * size: page * size]
            body = {"page": page, "total": len(rv), "next": page + 1 if page * size < len(rv) else None,
                    "results": chunk.to_dict(orient="records")}
            return self._send(200, json.dumps(body, ensure_ascii=False))
        return self._send(404, json.dumps({"error": "not found"}))


@contextmanager
def local_server(catalog, reviews):
    """Starts the fake site in a thread (free port chosen by the system) and yields its base URL."""
    _Handler.counter = 0
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    srv.catalog, srv.reviews = catalog, reviews
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}"
    finally:
        srv.shutdown()
        srv.server_close()


# ----------------------------------------------------------------------------- lineage log
class LineageLog:
    """Records each step of a pipeline: inputs, outputs, rows before/after (lineage metadata)."""

    def __init__(self):
        self.steps = []

    def record(self, name, inputs, outputs, rows_in, rows_out):
        self.steps.append({"step": name, "inputs": list(inputs), "outputs": list(outputs), "rows_in": int(rows_in), "rows_out": int(rows_out)})
        return outputs

    def table(self):
        return pd.DataFrame(self.steps)


# ----------------------------------------------------------------------------- reconciling customers (section 5.3)
def crm_with_typos(crm, truth, seed=5, share=0.35):
    """CRM + ground truth (true_id); adds typos (two letters swapped) to the last name
    of `share` of the recent duplicates (crm_id > 4200), to make the problem realistic. Returns (table, number of typos)."""
    d = crm.merge(truth.astype(int), on="crm_id")
    rng = np.random.default_rng(seed)
    idx = d.index[d["crm_id"] > 4200]
    hit = rng.random(len(idx)) < share

    def typo(s):
        j = int(rng.integers(0, len(s) - 1))
        return s[:j] + s[j + 1] + s[j] + s[j + 2:]
    d.loc[idx[hit], "last_name"] = [typo(n) for n in d.loc[idx[hit], "last_name"]]
    return d, int(hit.sum())


def candidate_pairs(d, keys):
    """Pairs (i, j) of index labels that share the same values in the `keys` columns: BLOCKING."""
    from itertools import combinations
    out = []
    for _, g in d.groupby(keys):
        if len(g) > 1:
            out += list(combinations(g.index.tolist(), 2))
    return out
