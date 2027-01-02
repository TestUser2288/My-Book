#!/usr/bin/env python3
"""Tools for Chapter 2 (Volume V), "ETL and Workflow Automation": everything is SIMULATED, with fixed seeds.

This module contains:
  1. the generator of the LANDING FOLDER: the files delivered every month by the shop's order system (12 files for 2025 + resends), with realistic defects
     (built-in truth below);
  2. the pieces of the pipeline (extract, transform, load, check, run) in their FINAL version: the book builds them step by step in the text;
     the workbook, which must stand alone, imports them from here;
  3. small tools: deterministic clock, logging, alerts, scheduling (cron), toys (graph runner, dbt-style SQL models);
  4. the local demonstration servers (API, test SMTP) and the figures.

Usage: python build/tools_ch02.py generate   -> rewrites data/ch02-landing/ (deterministic); python build/tools_ch02.py pipeline --help

BUILT-IN TRUTH OF THE LANDING FOLDER (data/ch02-landing/, seed 20250)
=====================================================================
Source: the shop's order lines for 2025 (29,827 rows, 12,946 orders, $1,324,763.72 with tax: exactly the numbers of Volume III).
One file per month, `orders_2025-MM.csv` (columns line_id, order_id, order_date, customer_id, channel, product_id, quantity, amount; separator ",", UTF-8) and a
manifest `manifest.csv` (file, delivery date, number of rows ANNOUNCED by the exporter). Injected defects:
  - March: first delivery with 12 amounts multiplied by 10 (entry error); `orders_2025-03_v2.csv` resent on April 14 with the right amounts;
  - May: the `amount` column is called `line_total` (schema drift);
  - July: dates in dd/mm/yyyy format;
  - August: file encoded in cp1252, not in UTF-8; the label "Social" ends with a nonbreaking space (byte 0xA0), which UTF-8 cannot decode;
  - September: EMPTY file (0 bytes); complete `_v2` delivered on October 9;
  - October: TRUNCATED file (the first 2,249 rows of 2,645, that is 85%, cut cleanly at the end of a row); complete `_v2` delivered on November 6;
  - November: 25 exact duplicate rows;
  - 18 "orphan" rows (customers 90001-90018, absent from the customer table) and 9 negative amounts (credit notes), spread over the year, ADDED to the original rows.
  The injected rows have line_id >= 900001: the total of the valid rows is exactly $1,324,763.72.
"""
import atexit
import contextlib
import io
import json
import logging
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from graphlib import TopologicalSorter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
LANDING = os.path.join(DATA, "ch02-landing")
COLS = ["line_id", "order_id", "order_date", "customer_id", "channel", "product_id", "quantity", "amount"]
ALIAS = {"line_total": "amount"}
CHANNELS = {"Shop", "Website", "Social"}
SALES_TAX = 0.20      # the shop's example sales tax rate (Volume III)


def fmt(x, nd=1, sign=False):
    """Number for a reader: comma for thousands, decimal point (1,234.5)."""
    return f"{x:+,.{nd}f}" if sign else f"{x:,.{nd}f}"


# =========================================================================================== 1. the landing folder
def generate_landing(data=DATA, seed=20250):
    rng = np.random.default_rng(seed)
    landing = os.path.join(data, "ch02-landing")
    os.makedirs(landing, exist_ok=True)
    c = pd.read_csv(os.path.join(data, "orders.csv"))
    c = c[c["order_date"].str[:4] == "2025"]
    li = pd.read_csv(os.path.join(data, "order_lines.csv"))
    x = li.merge(c[["order_id", "order_date", "customer_id", "channel"]], on="order_id").sort_values("line_id")
    x = x[COLS].reset_index(drop=True)
    x["month"] = x["order_date"].str[:7]
    x["amount"] = x["amount"].round(2)
    customers = pd.read_csv(os.path.join(data, "customers.csv"))["customer_id"]
    # injected rows
    months = sorted(x["month"].unique())
    extras = {m: [] for m in months}
    nid = 900001
    for k in range(18):
        m = months[int(rng.integers(0, 12))]
        base = x[x["month"] == m].iloc[int(rng.integers(0, 200))]
        extras[m].append({**base[COLS].to_dict(), "line_id": nid, "customer_id": 90001 + k})
        nid += 1
    for k in range(9):
        m = months[int(rng.integers(0, 12))]
        base = x[x["month"] == m].iloc[int(rng.integers(0, 200))]
        extras[m].append({**base[COLS].to_dict(), "line_id": nid, "customer_id": int(rng.choice(customers)), "amount": -round(float(rng.uniform(20, 120)), 2)})
        nid += 1
    entries, facts = [], {"total_original": round(float(x["amount"].sum()), 2), "original_rows": int(len(x)), "orders": int(x["order_id"].nunique()),
                          "by_month": {}, "orphans": 18, "negatives": 9, "november_duplicates": 25, "march_wrong_rows": 12}
    for i, m in enumerate(months):
        d = x[x["month"] == m][COLS].copy()
        ex = pd.DataFrame(extras[m], columns=COLS) if extras[m] else pd.DataFrame(columns=COLS)
        d = pd.concat([d, ex], ignore_index=True)
        if len(ex):
            # the injected rows are slipped in at random positions, without touching the relative order of the others
            base_idx = list(range(len(d) - len(ex)))
            for j in range(len(ex)):
                base_idx.insert(int(rng.integers(0, len(base_idx) + 1)), len(d) - len(ex) + j)
            d = d.iloc[base_idx].reset_index(drop=True)
        if m == "2025-11":
            dup = d.sample(25, random_state=7)
            d = pd.concat([d, dup], ignore_index=True)
        facts["by_month"][m] = {"original_rows": int((x["month"] == m).sum()), "file_rows": int(len(d)), "total_original": round(float(x[x["month"] == m]["amount"].sum()), 2)}
        delivery = (datetime(2025, i + 2, 3) if i < 11 else datetime(2026, 1, 3)).strftime("%Y-%m-%d")
        name = f"orders_{m}.csv"
        announced = len(d)
        header = ",".join(COLS)
        if m == "2025-05":
            header = header.replace("amount", "line_total")
        out = d.copy()
        if m == "2025-07":
            out["order_date"] = pd.to_datetime(out["order_date"]).dt.strftime("%d/%m/%Y")
        if m == "2025-08":
            out["channel"] = out["channel"].replace("Social", "Social\u00a0")
        body = out.to_csv(index=False, header=False, lineterminator="\n")
        text = header + "\n" + body
        if m == "2025-03":                                      # v1: wrong amounts; v2: right ones
            wrong = d[d["line_id"] < 900000].sample(12, random_state=3).index
            v1 = out.copy()
            v1.loc[wrong, "amount"] = (v1.loc[wrong, "amount"] * 10).round(2)
            text_v1 = header + "\n" + v1.to_csv(index=False, header=False, lineterminator="\n")
            write_file(landing, name, text_v1)
            write_file(landing, "orders_2025-03_v2.csv", text)
            entries += [(name, delivery, announced), ("orders_2025-03_v2.csv", "2025-04-14", announced)]
            continue
        if m == "2025-09":
            write_file(landing, name, "")
            write_file(landing, "orders_2025-09_v2.csv", text)
            entries += [(name, delivery, announced), ("orders_2025-09_v2.csv", "2025-10-09", announced)]
            continue
        if m == "2025-10":
            rows = text.splitlines(keepends=True)
            write_file(landing, name, "".join(rows[:1 + 2249]))      # the header and the first 2,249 rows: 85% of the file
            write_file(landing, "orders_2025-10_v2.csv", text)
            entries += [(name, delivery, announced), ("orders_2025-10_v2.csv", "2025-11-06", announced)]
            continue
        write_file(landing, name, text, encoding="cp1252" if m == "2025-08" else "utf-8")
        entries.append((name, delivery, announced))
    pd.DataFrame(entries, columns=["file", "delivery_date", "announced_rows"]).sort_values(["delivery_date", "file"]).to_csv(os.path.join(landing, "manifest.csv"), index=False)
    with open(os.path.join(landing, "truth.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=1)
    return facts


def write_file(folder, name, text, encoding="utf-8"):
    with open(os.path.join(folder, name), "wb") as f:
        f.write(text.encode(encoding))


def manifest(landing=LANDING):
    m = pd.read_csv(os.path.join(landing, "manifest.csv"))
    m["month"] = m["file"].str.extract(r"(\d{4}-\d{2})")[0]
    return m


def truth(landing=LANDING):
    with open(os.path.join(landing, "truth.json"), encoding="utf-8") as f:
        return json.load(f)


# =========================================================================================== 2. the pieces of the pipeline
class ContractViolated(Exception):
    """The file does not respect the data contract (missing columns, for example)."""


class EmptySource(Exception):
    """The delivered file is empty."""


class CheckFailed(Exception):
    """A quality check failed: nothing is written."""


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def extract(path):
    text = read_text(path)
    if not text.strip():
        raise EmptySource(os.path.basename(path) + " is empty")
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False).rename(columns=ALIAS)
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        raise ContractViolated("missing columns: " + ", ".join(missing))
    return df[COLS]


def transform(df, customers):
    d = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    d = d.fillna(pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce"))
    numbers = ["line_id", "order_id", "customer_id", "product_id", "quantity", "amount"]
    t = df.assign(order_date=d, channel=df["channel"].str.strip(), **{c: pd.to_numeric(df[c], errors="coerce") for c in numbers})
    reason = np.select([df.duplicated(), t.isna().any(axis=1), ~t["channel"].isin(CHANNELS), t["amount"] < 0, ~t["customer_id"].isin(customers)],
                       ["exact duplicate", "unreadable or missing value", "unknown channel", "negative amount", "unknown customer"], default="")
    ok = reason == ""
    v = t[ok].astype({c: "int64" for c in numbers[:5]}).reset_index(drop=True)
    return v, df[~ok].assign(reason=reason[~ok], row_number=np.flatnonzero(~ok) + 2).reset_index(drop=True)


DDL = """
CREATE TABLE dim_customer(customer_id INTEGER PRIMARY KEY, city VARCHAR, acquisition_channel VARCHAR);
CREATE TABLE dim_product(product_id INTEGER PRIMARY KEY, product_name VARCHAR, category VARCHAR, selling_price DOUBLE, purchase_cost DOUBLE);
CREATE TABLE fact_line(line_id INTEGER PRIMARY KEY, order_id INTEGER, order_date DATE, customer_id INTEGER, channel VARCHAR,
                       product_id INTEGER, quantity INTEGER, amount DOUBLE, file VARCHAR);
CREATE TABLE rejects(file VARCHAR, row_number INTEGER, reason VARCHAR, content VARCHAR);
CREATE TABLE runs(run_id INTEGER, month VARCHAR, file VARCHAR, started_at TIMESTAMP, ended_at TIMESTAMP, status VARCHAR,
                  rows_read INTEGER, rows_loaded INTEGER, rows_rejected INTEGER, message VARCHAR);
"""


def folder_of(con):
    """Temporary folder that holds the DuckDB database of the connection (a place for a lock, a log...)."""
    return os.path.dirname(con.execute("PRAGMA database_list").fetchone()[2])


def new_warehouse(name="warehouse"):
    """A brand-new DuckDB warehouse in a temporary folder (deleted on exit): returns the connection."""
    import duckdb
    folder = tempfile.mkdtemp(prefix="ch02_", dir=os.environ.get("TMPDIR"))
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    con = duckdb.connect(os.path.join(folder, name + ".duckdb"))
    con.execute(DDL)
    return con


def load_dimensions(con, data=DATA):
    cu = pd.read_csv(os.path.join(data, "customers.csv"))[["customer_id", "city", "acquisition_channel"]]
    pr = pd.read_csv(os.path.join(data, "products.csv"))[["product_id", "product_name", "category", "selling_price", "purchase_cost"]]
    for name, df in (("dim_customer", cu), ("dim_product", pr)):
        con.execute(f"DELETE FROM {name}")
        con.register("tmp_dim", df)
        con.execute(f"INSERT INTO {name} SELECT * FROM tmp_dim")
        con.unregister("tmp_dim")
    return set(cu["customer_id"])


def load(con, v, file):
    """Merge (upsert) on the natural key line_id: running it again gives the same state. Returns (inserted, updated)."""
    con.register("batch", v.assign(file=file)[COLS + ["file"]])
    known = con.execute("SELECT count(*) FROM batch WHERE line_id IN (SELECT line_id FROM fact_line)").fetchone()[0]
    con.execute("INSERT OR REPLACE INTO fact_line SELECT * FROM batch")
    con.unregister("batch")
    return len(v) - known, known


# ----- deterministic clock and log (so that the book always gives the same outputs)
class Clock:
    """Fake clock: each call moves forward by `step` seconds. `go_to` jumps to a date (the delivery of a file)."""

    def __init__(self, start="2025-02-03 06:00:00", step=3):
        self.t = datetime.fromisoformat(start).replace(tzinfo=timezone.utc)
        self.step = step

    def __call__(self):
        self.t += timedelta(seconds=self.step)
        return self.t

    def go_to(self, day, at="06:00:00"):
        self.t = datetime.fromisoformat(f"{day} {at}").replace(tzinfo=timezone.utc)


class ClockFormatter(logging.Formatter):
    def __init__(self, clock, fmt_, json_=False):
        super().__init__(fmt_)
        self.clock, self.json_ = clock, json_

    def format(self, record):
        record.stamp = self.clock().strftime("%Y-%m-%d %H:%M:%S")
        if self.json_:
            return json.dumps({"t": record.stamp, "level": record.levelname, "step": getattr(record, "step", ""), "month": getattr(record, "month", ""),
                               "message": record.getMessage()}, ensure_ascii=False)
        return super().format(record)


def make_log(clock, name="pipeline", json_=False, level=logging.INFO, file=None):
    """Returns (logger, buffer): the log is written to a memory buffer (and to `file` if asked)."""
    log = logging.getLogger(f"{name}.{id(clock)}")
    log.handlers.clear()
    log.propagate = False
    log.setLevel(level)
    buffer = io.StringIO()
    pattern = "%(stamp)s %(levelname)-7s %(message)s"
    for h in [logging.StreamHandler(buffer)] + ([logging.FileHandler(file, encoding="utf-8")] if file else []):
        h.setFormatter(ClockFormatter(clock, pattern, json_))
        log.addHandler(h)
    return log, buffer


_SILENT = logging.getLogger("pipeline.silent")
_SILENT.addHandler(logging.NullHandler())
_SILENT.propagate = False


def run(con, path, announced, customers, clock, log=None, max_reject_rate=0.02, month=None):
    """One complete run for one file: all or nothing, a trace in `runs`, rejected rows in quarantine."""
    name = os.path.basename(path)
    month = month or re.search(r"(\d{4}-\d{2})", name).group(1)
    started, read, loaded, rejected, message, status = clock(), 0, 0, 0, "", "SUCCESS"
    log = log or _SILENT
    log.info("start %s", name, extra={"step": "start", "month": month})
    try:
        df = extract(path)
        read = len(df)
        if read != announced:
            raise CheckFailed(f"{read:,} rows read, {announced:,} announced")
        v, r = transform(df, customers)
        rejected = len(r)
        if rejected / max(read, 1) > max_reject_rate:
            raise CheckFailed(f"{rejected:,} of {read:,} rows rejected (limit {max_reject_rate * 100:.2f}%)")
        con.execute("BEGIN")
        try:
            ins, upd = load(con, v, name)
            outside = con.execute("SELECT count(*) FROM fact_line WHERE file = ? AND strftime(order_date, '%Y-%m') <> ?", [name, month]).fetchone()[0]
            if outside:
                raise CheckFailed(f"{outside:,} rows outside the month {month}")
            gap = con.execute("SELECT sum(amount) FROM fact_line WHERE file = ?", [name]).fetchone()[0] - float(v["amount"].sum())
            if abs(gap) > 0.005:
                raise CheckFailed(f"gap of {gap:,.2f} dollars between the source and the warehouse")
            con.execute("DELETE FROM rejects WHERE file = ?", [name])          # running the same file again does not double the quarantine
            if len(r):
                rr = r.assign(file=name)[["file", "row_number", "reason"]].assign(content=r[COLS].astype(str).agg(",".join, axis=1))
                con.register("rr", rr)
                con.execute("INSERT INTO rejects SELECT * FROM rr")
                con.unregister("rr")
            con.execute("COMMIT")
        except BaseException:
            con.execute("ROLLBACK")
            raise
        loaded = len(v)
        message = f"{ins:,} inserted, {upd:,} updated"
        log.info("end %s: %s, %s rejected", name, message, f"{rejected:,}", extra={"step": "end", "month": month})
    except Exception as e:
        status, message = "FAILED", f"{type(e).__name__}: {e}"
        log.error("%s: %s", name, message, extra={"step": "error", "month": month})
    ended = clock()
    nid = con.execute("SELECT coalesce(max(run_id), 0) + 1 FROM runs").fetchone()[0]
    con.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?)", [nid, month, name, started.replace(tzinfo=None), ended.replace(tzinfo=None), status, read, loaded, rejected, message])
    return status


def replay(con, landing, customers, clock, log=None, max_reject_rate=0.02):
    """Replays the deliveries in the order in which they arrived (the manifest gives the order and the announced row counts)."""
    m = manifest(landing)
    for _, row in m.iterrows():
        clock.go_to(row["delivery_date"])
        run(con, os.path.join(landing, row["file"]), int(row["announced_rows"]), customers, clock, log, max_reject_rate)


def fingerprint(con):
    """Count, total, and signature of the warehouse rows: two identical states have the same fingerprint."""
    return con.execute("""SELECT count(*), round(sum(amount), 2),
           md5(string_agg(line_id || ':' || amount, ',' ORDER BY line_id)) FROM fact_line""").fetchone()


def to_catch_up(con, landing):
    """Months whose latest delivery has not been loaded successfully."""
    m = manifest(landing).sort_values("delivery_date").groupby("month").tail(1)
    ok = con.execute("SELECT DISTINCT file FROM runs WHERE status = 'SUCCESS'").df()["file"].tolist()
    return m[~m["file"].isin(ok)]


# ----- retries, alerts
def with_retries(function, attempts=4, base=1.0, sleep=time.sleep, seed=0, transient=(ConnectionError, TimeoutError)):
    """Retries `function` after a transient error, with an exponential wait (1, 2, 4 s...) and a little randomness (jitter)."""
    rng = np.random.default_rng(seed)
    for k in range(attempts):
        try:
            return function()
        except transient:
            if k == attempts - 1:
                raise
            sleep(base * 2 ** k * (1 + 0.25 * rng.random()))


def evaluate_alerts(con, today, landing=LANDING, days_without_success=35, max_reject_rate=0.005):
    """Alert rules: only what calls for an action. Returns a list of (severity, message)."""
    ex = con.execute("SELECT * FROM runs ORDER BY run_id").df()
    ex = ex[ex["started_at"] < pd.Timestamp(today) + pd.Timedelta(days=1)]          # we only see what has already happened
    al = []
    for _, e in ex[ex["status"] == "FAILED"].iterrows():
        later = ex[(ex["month"] == e["month"]) & (ex["run_id"] > e["run_id"]) & (ex["status"] == "SUCCESS")]
        if later.empty:
            al.append(("CRITICAL", f"{e['month']}: unresolved failure ({e['message']})"))
    for _, e in ex[ex["status"] == "SUCCESS"].iterrows():
        if e["rows_read"] and e["rows_rejected"] / e["rows_read"] > max_reject_rate:
            al.append(("WARNING", f"{e['month']}: {e['rows_rejected']:,} of {e['rows_read']:,} rows in quarantine"))
    last = ex[ex["status"] == "SUCCESS"]["ended_at"].max()
    if pd.isna(last) or (pd.Timestamp(today) - last).days > days_without_success:
        al.append(("CRITICAL", f"no successful load for more than {days_without_success} days"))
    return al


# =========================================================================================== 3. cron
def cron_field(txt, low, high):
    """Allowed values of a cron field: *, lists, ranges a-b, steps */n or a-b/n."""
    values = set()
    for part in txt.split(","):
        span, _, step = part.partition("/")
        if span == "*":
            a, b = low, high
        elif "-" in span:
            a, b = map(int, span.split("-"))
        else:
            a = b = int(span)
        values |= set(range(a, b + 1, int(step or 1)))
    return values


def next_run(expr, since):
    """First date strictly after `since` that satisfies the five-field cron expression (local time, no time zone)."""
    m, h, dm, mo, dw = expr.split()
    minutes, hours = cron_field(m, 0, 59), cron_field(h, 0, 23)
    month_days, months, week_days = cron_field(dm, 1, 31), cron_field(mo, 1, 12), cron_field(dw, 0, 7)
    week_days = {d % 7 for d in week_days}                                    # 0 and 7 = Sunday
    day = since.replace(hour=0, minute=0, second=0, microsecond=0)
    for _ in range(3660):
        dow = (day.weekday() + 1) % 7                                         # Monday=1 ... Sunday=0
        ok_day = (day.day in month_days and dow in week_days) if (dm.startswith("*") or dw.startswith("*")) else (day.day in month_days or dow in week_days)
        if day.month in months and ok_day:
            for hh in sorted(hours):
                for mm in sorted(minutes):
                    t = day.replace(hour=hh, minute=mm)
                    if t > since:
                        return t
        day += timedelta(days=1)
    return None


# =========================================================================================== 4. toys
def run_graph(graph, actions, state=None):
    """Minimal graph runner: topological order, later tasks skipped if an earlier one fails, can resume from `state`."""
    state = dict(state or {})
    for task in TopologicalSorter(graph).static_order():
        if state.get(task) == "ok":
            continue
        if any(state.get(p) != "ok" for p in graph.get(task, ())):
            state[task] = "skipped"
            continue
        try:
            actions[task]()
            state[task] = "ok"
        except Exception:
            state[task] = "failed"
    return state


def build_models(con, models):
    """Mini-dbt: reads the `{{ ref('x') }}`, orders the models, and creates them as views. Returns the build order and the compiled SQL."""
    refs = {n: set(re.findall(r"ref\('(\w+)'\)", s)) for n, s in models.items()}
    order, compiled = [], {}
    for n in TopologicalSorter(refs).static_order():
        compiled[n] = re.sub(r"\{\{\s*ref\('(\w+)'\)\s*\}\}", r"\1", models[n])
        con.execute(f"CREATE OR REPLACE VIEW {n} AS {compiled[n]}")
        order.append(n)
    return order, compiled


def test_model(con, model, test):
    """dbt-style tests: 'unique:col1,col2' (no duplicate key), 'not_null:col' (no missing value). Returns the number of failing rows."""
    kind, _, cols = test.partition(":")
    cols = cols.split(",")
    if kind == "unique":
        return con.execute(f"SELECT count(*) FROM (SELECT {', '.join(cols)} FROM {model} GROUP BY ALL HAVING count(*) > 1)").fetchone()[0]
    return con.execute(f"SELECT count(*) FROM {model} WHERE {cols[0]} IS NULL").fetchone()[0]


def read_api(url, key, size=500, sleep=time.sleep, trace=None):
    """Reads every page of /parcels (cursors), retries 429 and 500, stops on the other errors. Returns (DataFrame, announced total)."""
    import requests
    trace = [] if trace is None else trace
    session = requests.Session()
    session.headers["Authorization"] = "Bearer " + key
    rows, cursor = [], "c0"
    while cursor:
        for attempt in range(5):
            r = session.get(url + "/parcels", params={"cursor": cursor, "size": size}, timeout=10)
            trace.append((cursor, r.status_code))
            if r.status_code not in (429, 500, 502, 503):
                r.raise_for_status()
                break
            sleep(float(r.headers.get("Retry-After", 2 ** attempt)))
        else:
            raise RuntimeError("too many failures on page " + cursor)
        page = r.json()
        rows += page["data"]
        cursor = page["next"]
    return pd.DataFrame(rows), page["total"]


# =========================================================================================== 5. demonstration email and API servers
@contextlib.contextmanager
def smtp_server(port=20130):
    """LOCAL test SMTP server (aiosmtpd): keeps the received messages in a list. Nothing leaves the machine."""
    from aiosmtpd.controller import Controller
    received = []

    class Capture:
        async def handle_DATA(self, server, session, envelope):
            received.append({"from": envelope.mail_from, "to": list(envelope.rcpt_tos), "bytes": envelope.content})
            return "250 Message accepted"

    ctl = Controller(Capture(), hostname="127.0.0.1", port=port)
    ctl.start()
    try:
        yield received
    finally:
        ctl.stop()


@contextlib.contextmanager
def api_server(port=20120, key="demo-key-0000"):
    """Starts the local API `ch02_api` (uvicorn) as a subprocess, waits until it answers, and stops it cleanly."""
    import subprocess
    import requests
    env = dict(os.environ, PARCEL_API_KEY=key, DATA=DATA)
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "ch02_api:app", "--app-dir", os.path.dirname(os.path.abspath(__file__)), "--host", "127.0.0.1",
                          "--port", str(port), "--log-level", "error"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                if requests.get(f"http://127.0.0.1:{port}/health", timeout=1).status_code == 200:
                    break
            except requests.exceptions.RequestException:
                time.sleep(0.2)
        yield f"http://127.0.0.1:{port}"
    finally:
        p.terminate()
        try:
            p.wait(timeout=10)
        except Exception:
            p.kill()


# =========================================================================================== 6. figures (called by hidden blocks)
def _style():
    from style import setup
    setup()
    import matplotlib.pyplot as plt
    return plt


def box(ax, x, y, w, h, text, color="#cde2fb", edge="#2a78d6", fs=9, bold=False):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=color, ec=edge, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#0b0b0b", fontweight="bold" if bold else "normal", linespacing=1.25)


def arrow(ax, x1, y1, x2, y2, style="-|>", color="#52514e", lw=1.4, ls="-", rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle=style, color=color, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def fig_chain(png="ch02-etl-chain.png"):
    from style import BLUE, ORANGE, AQUA, VIOLET, RED, save
    plt = _style()
    fig, ax = plt.subplots(figsize=(10.4, 3.9))
    ax.set_xlim(0, 13.4)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.grid(False)
    box(ax, 0.1, 3.0, 2.0, 1.2, "Sources\ndelivered files,\nAPI, database", "#f0efec", "#898781")
    box(ax, 2.9, 3.0, 2.0, 1.2, "Landing (staging)\nraw copy,\nnever modified", "#cde2fb", BLUE)
    box(ax, 5.7, 3.0, 2.2, 1.2, "Transform\ncontract, types,\nrules, checks", "#fde2d6", ORANGE)
    box(ax, 8.7, 3.0, 2.0, 1.2, "Warehouse\nfacts and\ndimensions", "#d3f1e5", AQUA)
    box(ax, 11.4, 3.0, 1.9, 1.2, "Marts, reports,\ndashboard,\nemail", "#e4e0f5", VIOLET)
    for a, b in ((2.1, 2.9), (4.9, 5.7), (7.9, 8.7), (10.7, 11.4)):
        arrow(ax, a, 3.6, b, 3.6)
    box(ax, 5.7, 0.55, 2.2, 1.2, "Quarantine\nrejected rows\n+ reason", "#fbdcdb", RED)
    arrow(ax, 6.8, 3.0, 6.8, 1.75, color=RED)
    box(ax, 8.7, 0.55, 4.6, 1.2, "Log and table of runs\nwho, when, how many rows, what status", "#f0efec", "#898781")
    arrow(ax, 9.7, 3.0, 9.7, 1.75, style="-|>", ls="--")
    arrow(ax, 7.9, 3.2, 8.7, 1.5, ls="--", rad=-0.1)
    ax.text(3.9, 4.6, "E: extract", ha="center", fontsize=10, color=BLUE, fontweight="bold")
    ax.text(6.8, 4.6, "T: transform", ha="center", fontsize=10, color=ORANGE, fontweight="bold")
    ax.text(9.7, 4.6, "L: load", ha="center", fontsize=10, color="#117a54", fontweight="bold")
    box(ax, 0.1, 0.55, 2.4, 1.2, "Scheduler\nstarts the chain\nat a set time", "#f0efec", "#898781")
    arrow(ax, 1.3, 1.75, 3.2, 3.0, ls="--")
    save(fig, png)


def fig_cron(png="ch02-cron.png"):
    from style import BLUE, ORANGE, AQUA, VIOLET, RED, save
    plt = _style()
    fig, ax = plt.subplots(figsize=(9.4, 3.3))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.grid(False)
    fields = [("minute", "0-59", "0", BLUE, "#cde2fb"), ("hour", "0-23", "6", ORANGE, "#fde2d6"), ("day of the month", "1-31", "3", AQUA, "#d3f1e5"),
              ("month", "1-12", "*", VIOLET, "#e4e0f5"), ("day of the week", "0-6 or 0-7\n(Sunday = 0)", "*", RED, "#fbdcdb")]
    for i, (name, span, val, c, f) in enumerate(fields):
        x = 0.2 + i * 1.95
        box(ax, x, 1.55, 1.7, 1.0, val, f, c, fs=20, bold=True)
        ax.text(x + 0.85, 3.05, name, ha="center", fontsize=9.5, color=c, fontweight="bold")
        ax.text(x + 0.85, 1.0, span, ha="center", va="center", fontsize=8.5, color="#52514e")
    ax.text(5, 3.7, "0 6 3 * *", ha="center", fontsize=13, color="#0b0b0b", family="monospace")
    ax.text(5, 0.25, "= the 3rd of every month, at 6:00 a.m. (the day the shop's files are delivered)", ha="center", fontsize=9.5, color="#0b0b0b")
    save(fig, png)


def fig_automation_cost(hours, png="ch02-automation-cost.png"):
    """`hours`: {name: (build, maintenance per year, color)}; curves of the cumulative time over four years."""
    from style import save
    plt = _style()
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    t = np.linspace(0, 4, 81)
    for name, (build, upkeep, c) in hours.items():
        y = build + upkeep * t
        ax.plot(t, y, color=c, lw=2.2)
        ax.text(4.04, y[-1], name, va="center", fontsize=9, color=c)
    ax.set_xlim(0, 4)
    ax.set_xticks(range(5))
    ax.set_xlabel("years after the start of the project")
    ax.set_ylabel("cumulative hours (build + maintenance)")
    ax.set_title("The screen robot never pays for itself here; loading from a file pays off in a little over a year", loc="left", fontsize=10)
    fig.subplots_adjust(right=0.74)
    save(fig, png)


def fig_idempotence(steps, naive, idem, true_total, png="ch02-idempotence.png"):
    from style import BLUE, ORANGE, save
    plt = _style()
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    x = np.arange(len(steps))
    ax.bar(x - 0.2, naive, 0.38, color=ORANGE, label="loading by plain append")
    ax.bar(x + 0.2, idem, 0.38, color=BLUE, label="loading by merge on the key")
    for i, (a, b) in enumerate(zip(naive, idem)):
        ax.text(i - 0.2, a + 12000, f"{a / 1000:,.0f}", ha="center", fontsize=8.5, color="#0b0b0b")
        ax.text(i + 0.2, b + 12000, f"{b / 1000:,.0f}", ha="center", fontsize=8.5, color="#0b0b0b")
    ax.axhline(true_total, color="#0b0b0b", lw=1.1, ls="--")
    ax.text(-0.45, true_total + 10000, "true total of the quarter", ha="left", fontsize=8.5, color="#0b0b0b")
    ax.set_xticks(x)
    ax.set_xticklabels(steps, fontsize=9)
    ax.set_ylabel("revenue with tax loaded ($ thousand)")
    ax.set_yticks([0, 200000, 400000])
    ax.set_yticklabels(["0", "200", "400"])
    ax.set_ylim(0, 520000)
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title("Loading twice: the total doubles, or it stays right", loc="left", fontsize=10.5)
    save(fig, png)


def fig_graph(graph, state, png, positions, title=None, width=9.6, height=3.2):
    """Draws a task graph (columns = levels); the state is shown by the color AND by a symbol."""
    from style import BLUE, AQUA, RED, MUTED, save
    plt = _style()
    fig, ax = plt.subplots(figsize=(width, height))
    ax.axis("off")
    ax.grid(False)
    xs = [p[0] for p in positions.values()]
    ys = [p[1] for p in positions.values()]
    ax.set_xlim(min(xs) - 1.1, max(xs) + 1.3)
    ax.set_ylim(min(ys) - 0.8, max(ys) + 0.8)
    look = {"ok": ("#d3f1e5", AQUA, "✓"), "failed": ("#fbdcdb", RED, "✗"), "skipped": ("#f0efec", MUTED, "–"), None: ("#cde2fb", BLUE, "")}
    for t, preds in graph.items():
        for p in preds:
            (x1, y1), (x2, y2) = positions[p], positions[t]
            arrow(ax, x1 + 0.78, y1, x2 - 0.78, y2)
    for t, (x, y) in positions.items():
        fc, ec, sym = look.get(state.get(t) if state else None, look[None])
        box(ax, x - 0.78, y - 0.28, 1.56, 0.56, f"{t} {sym}".strip(), fc, ec, fs=8.5)
    if title:
        ax.set_title(title, loc="left", fontsize=10.5)
    save(fig, png)


def fig_calendar(ex, png="ch02-run-calendar.png"):
    """Each run = one marker at its date, on the line of the month processed; the shape gives the status (not only the color)."""
    from style import RED, AQUA, save
    plt = _style()
    months = sorted(ex["month"].unique())
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    for _, e in ex.iterrows():
        y = months.index(e["month"])
        ok = e["status"] == "SUCCESS"
        ax.scatter(pd.Timestamp(e["started_at"]).normalize(), y, s=50, marker="o" if ok else "X", color=AQUA if ok else RED, zorder=3 if ok else 4, edgecolor="#0b0b0b", linewidth=0.5)
    ax.set_yticks(range(len(months)))
    ax.set_yticklabels(months, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("date of the run")
    ax.grid(axis="x", alpha=0.5)
    ax.scatter([], [], s=50, marker="o", color=AQUA, edgecolor="#0b0b0b", linewidth=0.5, label="success")
    ax.scatter([], [], s=50, marker="X", color=RED, edgecolor="#0b0b0b", linewidth=0.5, label="failure")
    ax.legend(loc="lower left", fontsize=9)
    ax.set_title("One line per month processed: three months needed a second delivery", loc="left", fontsize=10.5)
    import matplotlib.dates as md
    ax.xaxis.set_major_formatter(md.DateFormatter("%b %Y"))
    save(fig, png)


def fig_rejects(rej, png="ch02-rejects.png"):
    from style import BLUE, ORANGE, AQUA, VIOLET, RED, save
    plt = _style()
    t = rej.pivot_table(index="month", columns="reason", values="n", aggfunc="sum", fill_value=0)
    fig, ax = plt.subplots(figsize=(8.8, 3.8))
    low = np.zeros(len(t))
    for col, c in zip(t.columns, (BLUE, VIOLET, ORANGE, RED, AQUA)):
        ax.bar(t.index.str[5:], t[col], bottom=low, color=c, label=col, width=0.7)
        low += t[col].to_numpy()
    for i, v in enumerate(low):
        ax.text(i, v + 0.5, str(int(v)), ha="center", fontsize=8.5, color="#0b0b0b")
    ax.set_xlabel("month of 2025")
    ax.set_ylabel("rows in quarantine")
    ax.set_ylim(0, 29)
    ax.legend(fontsize=8.5, loc="upper left")
    ax.set_title("What the quarantine holds: mostly November (duplicates)", loc="left", fontsize=10.5)
    save(fig, png)


def fig_api_trace(trace, png="ch02-api-trace.png"):
    """The requests in order: page requested (vertical axis), shape and color = result (200 success, 429 too many requests, 500 server error)."""
    from style import BLUE, ORANGE, RED, save
    plt = _style()
    fig, ax = plt.subplots(figsize=(8.8, 3.9))
    pages = sorted({c for c, _ in trace}, key=lambda c: int(c[1:]))
    style = {200: ("o", BLUE, "200: page received"), 429: ("^", ORANGE, "429: too many requests"), 500: ("X", RED, "500: server error")}
    seen = set()
    for i, (c, code) in enumerate(trace, start=1):
        m, col, lab = style.get(code, ("s", "#898781", str(code)))
        ax.scatter(i, pages.index(c), marker=m, color=col, s=60, edgecolor="#0b0b0b", linewidth=0.5, label=None if code in seen else lab, zorder=3)
        seen.add(code)
    ax.set_yticks(range(len(pages)))
    ax.set_yticklabels([f"page {k + 1}" for k in range(len(pages))], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("request number")
    ax.set_xticks(range(1, len(trace) + 1))
    ax.tick_params(axis="x", labelsize=8)
    ax.legend(loc="lower left", fontsize=8.5)
    ax.set_title("Sixteen pages, eighteen requests: two transient failures, two retries", loc="left", fontsize=10.5)
    save(fig, png)


def report_html(df, title, note):
    """Small HTML report for the body of an email (inline styles: mail programs ignore style sheets)."""
    th = "".join(f"<th style='text-align:{'left' if i == 0 else 'right'};padding:4px 10px;border-bottom:2px solid #c3c2b7'>{c}</th>" for i, c in enumerate(df.columns))
    rows = "".join("<tr>" + "".join(f"<td style='text-align:{'left' if i == 0 else 'right'};padding:4px 10px;border-bottom:1px solid #e1e0d9'>{v}</td>" for i, v in enumerate(r)) + "</tr>" for r in df.itertuples(index=False))
    return (f"<div style='font:14px DejaVu Sans,sans-serif;color:#0b0b0b'><h3 style='margin:0 0 8px'>{title}</h3>"
            f"<table style='border-collapse:collapse'><tr>{th}</tr>{rows}</table><p style='color:#52514e;font-size:12px'>{note}</p></div>")


def log_page(lines, title="pipeline log"):
    """HTML of a log (level in color AND spelled out): used for a real screenshot with Chromium."""
    colors = {"INFO": "#256abf", "WARNING": "#9a5b00", "ERROR": "#b3261e"}
    body = []
    for l in lines:
        m = re.match(r"(\S+ \S+) (\w+)\s+(.*)", l)
        if m:
            body.append(f"<div><span class='t'>{m.group(1)}</span> <b style='color:{colors.get(m.group(2), '#222')}'>{m.group(2):<7}</b> {m.group(3)}</div>")
        else:
            body.append(f"<div>{l}</div>")
    return ("<html><body style='margin:0;background:#fcfcfb'><div style='font:13px DejaVu Sans Mono,monospace;padding:14px 18px;color:#0b0b0b;line-height:1.55'>"
            f"<div style='font:600 13px DejaVu Sans,sans-serif;color:#52514e;margin-bottom:8px'>{title}</div>" + "".join(body) +
            "</div><style>.t{color:#6b6a65}</style></body></html>")


def email_page(sender, to, subject, attachments, body_html):
    """Generic rendering of a received message (not a real mail program): used for a screenshot with Chromium."""
    att = "".join(f"<span style='border:1px solid #c3c2b7;border-radius:4px;padding:2px 8px;margin-right:6px;font-size:12px'>📎 {p}</span>" for p in attachments)
    return ("<html><body style='margin:0;background:#fcfcfb;font:14px DejaVu Sans,sans-serif;color:#0b0b0b'>"
            "<div style='border-bottom:1px solid #e1e0d9;padding:12px 18px;background:#f4f3ef'>"
            f"<div style='font-weight:600;font-size:15px;margin-bottom:6px'>{subject}</div>"
            f"<div style='font-size:12px;color:#52514e'>From: {sender}<br>To: {to}</div><div style='margin-top:8px'>{att}</div></div>"
            f"<div style='padding:14px 18px'>{body_html}</div></body></html>")


# =========================================================================================== 7. command line
def build_parser():
    import argparse
    p = argparse.ArgumentParser(prog="pipeline", description="Loads the orders delivered each month into the warehouse.")
    p.add_argument("--landing", default=LANDING, help="folder of the delivered files")
    p.add_argument("--month", help="a single month (YYYY-MM); otherwise every month to catch up")
    p.add_argument("--dry-run", action="store_true", help="writes nothing: lists what would be done")
    p.add_argument("--max-reject-rate", type=float, default=0.02, help="maximum share of rejected rows (0.02 = 2%%)")
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    con = new_warehouse()
    customers = load_dimensions(con)
    m = manifest(a.landing).sort_values("delivery_date").groupby("month").tail(1)       # latest version delivered for each month
    if a.month:
        m = m[m["month"] == a.month]
    if a.dry_run:
        for _, row in m.iterrows():
            print(f"[dry run] would load {row['file']} ({row['announced_rows']:,} rows announced)")
        return 0
    h = Clock()
    log, buffer = make_log(h)
    statuses = []
    for _, row in m.iterrows():
        h.go_to(row["delivery_date"])
        statuses.append(run(con, os.path.join(a.landing, row["file"]), int(row["announced_rows"]), customers, h, log, a.max_reject_rate))
    print(buffer.getvalue().rstrip())
    return 1 if "FAILED" in statuses else 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "generate":
        v = generate_landing()
        print("landing folder written:", f"{v['original_rows']:,}", "original rows,", f"{v['total_original']:,.2f}", "dollars")
    elif len(sys.argv) > 1 and sys.argv[1] == "pipeline":
        sys.exit(main(sys.argv[2:]))
    else:
        print(__doc__)
