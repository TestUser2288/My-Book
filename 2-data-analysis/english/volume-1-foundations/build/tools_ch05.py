"""Tools for chapter 5 (data types, data collection, surveys): typed loading, the population invited to the survey, the built-in truth about satisfaction,
a local mini HTTP server (API, HTML pages, open data) for section 5.5, and sampling simulations.

Everything is local and reproducible: the server listens on 127.0.0.1 (free port chosen by the system), with no outside network access."""
import json
import os
import threading
import time
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
SURVEY_END = pd.Timestamp("2025-12-31")
API_KEY = "demo-key-123"


# ------------------------------------------------------------------------------------------------ data
def load():
    """The shop's tables with their types (dates as datetime, identifiers as integers). Returns a dictionary of DataFrames."""
    d = DATA
    t = {"customers": pd.read_csv(os.path.join(d, "customers.csv"), parse_dates=["signup_date"]),
         "orders": pd.read_csv(os.path.join(d, "orders.csv"), parse_dates=["order_date"]),
         "lines": pd.read_csv(os.path.join(d, "order_lines.csv")),
         "products": pd.read_csv(os.path.join(d, "products.csv"), parse_dates=["launch_date"]),
         "returns": pd.read_csv(os.path.join(d, "returns.csv"), parse_dates=["return_date"]),
         "days": pd.read_csv(os.path.join(d, "daily_activity.csv"), parse_dates=["date"]),
         "survey": pd.read_csv(os.path.join(d, "satisfaction_survey.csv"), parse_dates=["response_date"])}
    return t


def invited(orders, customers):
    """The population invited to the survey: one customer per row (everyone who ordered in 2025), with their last 2025 order, the number of days since
    that order (`days_since`), their loyalty card and their age band. This is what we KNOW about the people invited, whether they responded or not."""
    o25 = orders[orders["order_date"] >= "2025-01-01"].sort_values(["order_date", "order_id"])
    inv = o25.drop_duplicates("customer_id", keep="last").merge(customers[["customer_id", "loyalty_card", "birth_year", "valid_email", "city"]], on="customer_id")
    inv["days_since"] = (SURVEY_END - inv["order_date"]).dt.days
    inv["age_band"] = age_band(2025 - inv["birth_year"])
    return inv.reset_index(drop=True)


def age_band(age):
    return pd.cut(age, [0, 24, 34, 44, 54, 64, 120], labels=["under 25", "25-34", "35-44", "45-54", "55-64", "65 and over"]).astype(str)


def clean_survey(s, fast_threshold=25):
    """Removes exact duplicates (apart from `response_id`) and flags "fast straight-lining" (5-5-5 in less than `fast_threshold` seconds).
    Returns (survey without duplicates, mask of fast straight-lining on that survey)."""
    cols = [c for c in s.columns if c != "response_id"]
    u = s.drop_duplicates(subset=cols).reset_index(drop=True)
    sl = (u["overall_satisfaction"] == 5) & (u["delivery_satisfaction"] == 5) & (u["price_satisfaction"] == 5) & (u["response_time_s"] < fast_threshold)
    return u, sl


def nps(x, z=1.96):
    """Net Promoter Score (in points) and half-width of the 95% confidence interval (formula for the variance of a difference of proportions)."""
    x = np.asarray(x)
    n = len(x)
    p, d = (x >= 9).mean(), (x <= 6).mean()
    var = (p + d - (p - d) ** 2) / n
    return 100 * (p - d), 100 * z * np.sqrt(var)


def satisfaction_truth(inv, repetitions=400, seed=0):
    """BUILT-IN TRUTH. Replays the satisfaction model of `build/shop_data_a1.py` on ALL the customers invited (respondents or not) and returns the
    means expected if everyone had responded, along with those we would observe among respondents only. The seeds differ from those of the
    file: we compare means over `repetitions` draws, not the draws themselves."""
    rng = np.random.default_rng(seed)
    n = len(inv)
    shop = (inv["channel"] == "Shop").values
    pickup = (inv["delivery_mode"] == "Pickup point").values
    loyal = inv["loyalty_card"].values
    days_since = inv["days_since"].values
    sat_pop, sat_resp, nps_pop, nps_resp, rate = [], [], [], [], []
    for _ in range(repetitions):
        lat = rng.normal(3.6, 0.9, n) + 0.3 * shop - 0.25 * pickup
        sat = np.clip(np.round(lat + rng.normal(0, 0.7, n)), 1, 5)
        rec = np.clip(np.round(2 * lat + rng.normal(0, 1.6, n) - 0.5), 0, 10)
        p_resp = np.clip(0.17 + 0.10 * np.exp(-days_since / 60) + 0.05 * loyal + 0.06 * (np.abs(lat - 3.5) > 1.2), 0, 0.8)
        rp = rng.random(n) < p_resp
        sat_pop.append(sat.mean()); sat_resp.append(sat[rp].mean())
        nps_pop.append(nps(rec)[0]); nps_resp.append(nps(rec[rp])[0]); rate.append(rp.mean())
    return {"sat_population": float(np.mean(sat_pop)), "sat_respondents": float(np.mean(sat_resp)), "nps_population": float(np.mean(nps_pop)),
            "nps_respondents": float(np.mean(nps_resp)), "response_rate": float(np.mean(rate))}


def open_cities(seed=5):
    """A fictional "open data" table on the 20 cities (population, median income): served by the mini-server, joined to the customers."""
    rng = np.random.default_rng(seed)
    names = [f"City {chr(65 + i)}" for i in range(20)]
    pop = (np.round(rng.lognormal(10.2, 0.7, 20), -2)).astype(int)
    pop = np.sort(pop)[::-1]
    inc = np.round(rng.normal(21500, 2800, 20), -2).astype(int)
    return pd.DataFrame({"city": names, "population": pop, "median_income": inc})


# ------------------------------------------------------------------------------------------------ local mini-server
CATALOG_V1 = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The shop's catalog (demonstration)</title></head><body>
<h1>Catalog</h1>
{cards}
<p class="pagination"><a rel="next" href="{next_page}">Next page</a></p></body></html>"""
CARD_V1 = ('<div class="product" data-id="{id}"><h2 class="name">{name}</h2><span class="category">{cat}</span>'
           '<span class="price">${price}</span></div>')
CARD_V2 = ('<article class="item" id="p{id}"><header><h3>{name}</h3></header><p class="meta">{cat}</p>'
           '<p class="rate"><strong>{price}</strong> USD</p></article>')


class MiniServer:
    """Demonstration HTTP server, local (127.0.0.1), started in a thread.

    Routes: `/api/v1/products` (paginated JSON; API key `X-API-Key`; rate limit: 3 requests per window of `window` seconds, otherwise 429 with
    `Retry-After`), `/catalog?page=n` and `/catalog-v2?page=n` (HTML pages), `/robots.txt`, `/private/stock` (disallowed by robots.txt),
    `/open/cities.csv|json|xml` and `/open/cities.meta.json` (fictional open data). Counters: `server.log` (list of (path, status))."""

    def __init__(self, products, cities, window=1.0, limit=3, default_per_page=25):
        self.products, self.cities = products.reset_index(drop=True), cities
        self.window, self.limit, self.default_per_page = window, limit, default_per_page
        self.log = []
        self._calls = []
        self._lock = threading.Lock()
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, status, body, type_="application/json; charset=utf-8", headers=None):
                b = body.encode("utf-8") if isinstance(body, str) else body
                with outer._lock:                       # log written BEFORE the response: the client cannot get ahead of the server
                    outer.log.append((self.path.split("?")[0], status))
                self.send_response(status)
                self.send_header("Content-Type", type_)
                self.send_header("Content-Length", str(len(b)))
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(b)

            def do_GET(self):
                u = urlparse(self.path)
                q = {k: v[0] for k, v in parse_qs(u.query).items()}
                if u.path == "/api/v1/products":
                    return self._api(q)
                if u.path in ("/catalog", "/catalog-v2"):
                    return self._catalog(u.path, q)
                if u.path == "/robots.txt":
                    return self._send(200, "User-agent: *\nDisallow: /private/\nCrawl-delay: 1\n", "text/plain; charset=utf-8")
                if u.path == "/private/stock":
                    return self._send(200, "<html><body>Internal stock: do not collect.</body></html>", "text/html; charset=utf-8")
                if u.path.startswith("/open/"):
                    return self._open(u.path)
                return self._send(404, json.dumps({"error": "not found", "path": u.path}))

            def _api(self, q):
                if self.headers.get("X-API-Key") != API_KEY:
                    return self._send(401, json.dumps({"error": "missing or invalid API key"}))
                with outer._lock:
                    t = time.monotonic()
                    outer._calls = [a for a in outer._calls if t - a < outer.window]
                    exceeded = len(outer._calls) >= outer.limit
                    if not exceeded:
                        outer._calls.append(t)
                if exceeded:
                    return self._send(429, json.dumps({"error": "too many requests"}), headers={"Retry-After": str(int(np.ceil(outer.window)))})
                try:
                    page = int(q.get("page", 1)); per_page = min(int(q.get("per_page", outer.default_per_page)), 50)
                    assert page >= 1 and per_page >= 1
                except (ValueError, AssertionError):
                    return self._send(400, json.dumps({"error": "invalid parameters"}))
                n = len(outer.products)
                pages = -(-n // per_page)
                block = outer.products.iloc[(page - 1) * per_page: page * per_page]
                data = [{"product_id": int(r.product_id), "name": r.product_name, "category": r.category, "selling_price": float(r.selling_price)} for r in block.itertuples()]
                next_page = f"/api/v1/products?page={page + 1}&per_page={per_page}" if page < pages else None
                return self._send(200, json.dumps({"page": page, "per_page": per_page, "total": n, "pages": pages, "data": data, "next": next_page}, ensure_ascii=False))

            def _catalog(self, path, q):
                page = int(q.get("page", 1))
                block = outer.products.iloc[(page - 1) * 10: page * 10]
                template = CARD_V1 if path == "/catalog" else CARD_V2
                cards = "\n".join(template.format(id=int(r.product_id), name=r.product_name, cat=r.category, price=f"{r.selling_price:.2f}") for r in block.itertuples())
                next_page = f"{path}?page={page + 1}" if page * 10 < len(outer.products) else ""
                return self._send(200, CATALOG_V1.format(cards=cards, next_page=next_page), "text/html; charset=utf-8")

            def _open(self, path):
                v = outer.cities
                if path.endswith("cities.csv"):
                    return self._send(200, v.to_csv(index=False), "text/csv; charset=utf-8")
                if path.endswith("cities.json"):
                    return self._send(200, v.to_json(orient="records", force_ascii=False))
                if path.endswith("cities.xml"):
                    root = ET.Element("cities")
                    for r in v.itertuples():
                        e = ET.SubElement(root, "city", name=r.city)
                        ET.SubElement(e, "population").text = str(r.population)
                        ET.SubElement(e, "median_income").text = str(r.median_income)
                    return self._send(200, ET.tostring(root, encoding="unicode"), "application/xml; charset=utf-8")
                if path.endswith("cities.meta.json"):
                    return self._send(200, json.dumps({"title": "Cities of the region (demonstration)", "license": "Fictional open license v1",
                                                       "source": "Fictional statistics office", "last_updated": "2025-06-30"}, ensure_ascii=False))
                return self._send(404, json.dumps({"error": "not found"}))

        self._srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._srv.server_address[1]}"
        self._thread = None

    def start(self):
        self._thread = threading.Thread(target=self._srv.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self):
        self._srv.shutdown()
        self._srv.server_close()


# ------------------------------------------------------------------------------------------------ sampling designs (simulation)
def spending_2025(orders, lines, customers, products=None):
    """2025 and 2024 spending of each customer who ordered in 2025 (the "population" of the sampling simulations)."""
    m = lines.merge(orders[["order_id", "customer_id", "order_date"]], on="order_id")
    m["yr"] = m["order_date"].dt.year
    pv = m.pivot_table(index="customer_id", columns="yr", values="amount", aggfunc="sum", fill_value=0.0)
    pv.columns = [f"spend_{a}" for a in pv.columns]
    pop = pv[pv["spend_2025"] > 0].reset_index().merge(customers[["customer_id", "acquisition_channel", "city", "loyalty_card", "valid_email", "marketing_consent"]], on="customer_id")
    return pop


def simulate_designs(pop, n=300, repetitions=500, seed=1):
    """Compares four sampling designs for estimating the mean 2025 spending per customer. Returns a DataFrame (one row per repetition)."""
    rng = np.random.default_rng(seed)
    y = pop["spend_2025"].values
    N = len(pop)
    strata = pd.qcut(pop["spend_2024"].rank(method="first"), 3, labels=False).values       # strata known BEFORE the survey: 2024 spending
    cities = pop["city"].values
    city_list = np.unique(cities)
    reachable = ((pop["valid_email"] == 1) & (pop["marketing_consent"] == 1)).values
    results = []
    for _ in range(repetitions):
        i = rng.choice(N, n, replace=False)
        srs = y[i].mean()
        # proportional stratified
        est = 0.0
        for s in range(3):
            idx = np.where(strata == s)[0]
            k = int(round(n * len(idx) / N))
            est += len(idx) / N * y[rng.choice(idx, k, replace=False)].mean()
        # clusters: 4 cities drawn at random, all their customers (then a subsample of n)
        v = rng.choice(city_list, 4, replace=False)
        idx = np.where(np.isin(cities, v))[0]
        cl = y[rng.choice(idx, min(n, len(idx)), replace=False)].mean()
        # convenience: customers reachable by email (consent) AND the most active (here: highest 2024 spending, a proxy for activity)
        cand = np.where(reachable)[0]
        cand = cand[np.argsort(-pop["spend_2024"].values[cand], kind="stable")][: 3 * n]
        conv = y[rng.choice(cand, n, replace=False)].mean()
        results.append((srs, est, cl, conv))
    return pd.DataFrame(results, columns=["simple_random", "stratified", "cluster", "convenience"])


def n_corr(e, N=None, p=0.5, z=1.96):
    """Number of responses needed to estimate a proportion with margin of error `e` (half-width of the 95% CI); finite population correction if N is given."""
    n0 = z * z * p * (1 - p) / e ** 2
    return n0 if N is None else n0 / (1 + (n0 - 1) / N)
