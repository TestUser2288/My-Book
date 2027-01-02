"""Chapter 5 (Volume V): using LLMs for analysis — the checking HARNESS, run for real.

No LLM service is used here. Three sources of "model outputs":
  1. a VERY SMALL local model (SmolLM2-135M-Instruct, 135 million parameters), whose outputs are RECORDED in `data/ch05-model-outputs.json`
     (to record them again: `REGENERATE_OUTPUTS=1 python build/tools_ch05.py`; the folder with the model's weights is not versioned);
  2. ILLUSTRATIVE ANSWERS written by the author (`data/ch05-proposals.json`): they stand for frequent mistakes of LLMs, they are not
     the output of any product;
  3. PROGRAMMED imitations of typical defects ("naive" synthetic data), clearly presented as such.
What is real: the read-only DuckDB warehouse, the sqlglot validation, the bounded execution, the comparison with a reference, the number checker,
the tests of the synthetic data.

Ports reserved for the chapter: 20180-20189 (not used here).
"""
import hashlib
import html
import json
import os
import re
import tempfile
import threading
import warnings

import duckdb
import numpy as np
import pandas as pd
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
TMP = os.environ.get("TMPDIR") or tempfile.gettempdir()

# ------------------------------------------------------------------------------------------------ the schema shown to the model
# (table -> [(column, type, description)])
SCHEMA = {
    "orders": [("order_id", "INTEGER", "order identifier"), ("order_date", "DATE", "day of the order"),
               ("order_time", "TIME", "time of the order"), ("customer_id", "INTEGER", "customer (customers.customer_id)"),
               ("channel", "VARCHAR", "Shop, Website, or Social"), ("delivery_mode", "VARCHAR", "Home delivery, Pickup point, or Store pickup"),
               ("promo_code", "VARCHAR", "code used; NULL if none"),
               ("shipping_fee", "DOUBLE", "shipping fee charged, ONE value per ORDER (not per line)")],
    "order_lines": [("line_id", "INTEGER", "line identifier"), ("order_id", "INTEGER", "orders.order_id"),
                    ("product_id", "INTEGER", "products.product_id"), ("quantity", "INTEGER", "quantity"),
                    ("unit_price", "DOUBLE", "unit price with tax"), ("discount_pct", "DOUBLE", "discount in %"),
                    ("amount", "DOUBLE", "amount of the line with tax, after discount; revenue = sum of the amounts")],
    "products": [("product_id", "INTEGER", "product identifier (120)"), ("product_name", "VARCHAR", "name: WARNING, 60 names for 120 products"),
                 ("category", "VARCHAR", "6 categories"), ("selling_price", "DOUBLE", "selling price with tax"), ("purchase_cost", "DOUBLE", "purchase cost before tax"),
                 ("supplier", "VARCHAR", "supplier"), ("launch_date", "DATE", "launch date")],
    "customers": [("customer_id", "INTEGER", "identifier"), ("signup_date", "DATE", "signup"), ("birth_year", "INTEGER", "year of birth"),
                  ("city", "VARCHAR", "City A ... City T"), ("acquisition_channel", "VARCHAR", "acquisition channel"),
                  ("loyalty_card", "INTEGER", "1 if loyalty card, otherwise 0"), ("valid_email", "INTEGER", "0/1"), ("marketing_consent", "INTEGER", "0/1")],
    "deliveries": [("order_id", "INTEGER", "orders.order_id (Website and Social orders only)"), ("order_date", "DATE", "day of the order"),
                   ("channel", "VARCHAR", "channel"), ("delivery_mode", "VARCHAR", "mode"), ("carrier", "VARCHAR", "Carrier A, B, or C"),
                   ("ship_date", "DATE", "shipping"), ("delivery_date", "DATE", "delivery"), ("promised_days", "INTEGER", "promised lead time in days"),
                   ("damaged", "INTEGER", "0/1"), ("late", "INTEGER", "1 if delivered after the promised lead time")],
    "returns": [("return_id", "INTEGER", "identifier"), ("line_id", "INTEGER", "order_lines.line_id"), ("return_date", "DATE", "date"),
                ("reason", "VARCHAR", "reason for the return"), ("refund_amount", "DOUBLE", "amount refunded")],
}
TABLES = list(SCHEMA)
RULES = [
    "Revenue is the sum of order_lines.amount (amounts include sales tax, at an example rate of 20%).",
    "Product names are not unique (60 names for 120 products): group by product_id.",
    "shipping_fee is one value per order: do not sum it after a join with order_lines.",
    "The data run from 2023-01-01 to 2025-12-31: \"last quarter\" means the 4th quarter of 2025.",
    "Write ONE SELECT query in the DuckDB dialect, with no comments.",
]


def ddl(with_descriptions=False):
    """The schema as CREATE TABLE statements (with or without column comments)."""
    out = []
    for t, cols in SCHEMA.items():
        lines = [f"  {c} {typ}" + (f",  -- {d}" if with_descriptions else ",") for c, typ, d in cols]
        lines[-1] = lines[-1].replace(",  --", "  --").rstrip(",")
        out.append(f"CREATE TABLE {t} (\n" + "\n".join(lines) + "\n);")
    return "\n".join(out)


def schema_sqlglot():
    return {t: {c: typ for c, typ, _ in cols} for t, cols in SCHEMA.items()}


def prompt_text(question, version="v3"):
    """The prompt in 3 versions: v1 the question alone; v2 + schema; v3 + descriptions, rules, and two examples."""
    start = f"-- Question: {question}\nSELECT"
    if version == "v1":
        return "-- Write a DuckDB query.\n" + start
    if version == "v2":
        return "-- DuckDB schema\n" + ddl() + "\n" + start
    examples = ("-- Question: how many orders in 2023?\nSELECT COUNT(*) FROM orders WHERE order_date >= DATE '2023-01-01' AND order_date < DATE '2024-01-01';\n"
                "-- Question: number of lines per product category\nSELECT p.category, COUNT(*) AS n FROM order_lines l JOIN products p USING (product_id) GROUP BY p.category;\n")
    rules = "\n".join("-- " + r for r in RULES)
    return "-- DuckDB schema\n" + ddl(True) + "\n" + rules + "\n" + examples + start


# ------------------------------------------------------------------------------------------------ the local warehouse (DuckDB, read-only)
def build_warehouse(path):
    """Loads the shop's CSV files into a DuckDB file. `orders` receives `shipping_fee` (fictional rule: home 4.90; pickup point 2.90; otherwise 0)."""
    if os.path.exists(path):
        os.remove(path)
    con = duckdb.connect(path)
    for t in TABLES:
        f = os.path.join(DATA, f"{t}.csv")
        if t == "orders":
            con.execute(f"CREATE TABLE orders AS SELECT *, CASE delivery_mode WHEN 'Home delivery' THEN 4.9 WHEN 'Pickup point' THEN 2.9 ELSE 0.0 END AS shipping_fee "
                        f"FROM read_csv_auto('{f}')")
        else:
            con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{f}')")
    con.close()
    return path


def open_read_only(path):
    """READ-ONLY connection: the engine itself refuses any write, even if the validation had let a query through."""
    con = duckdb.connect(path, read_only=True)
    con.execute("SET enable_external_access = false")
    return con


# ------------------------------------------------------------------------------------------------ the harness: validation
FORBIDDEN = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create, exp.Alter, exp.Command, exp.Copy, exp.Pragma, exp.Set, exp.Use, exp.Merge, exp.TruncateTable)


def validate(sql, tables_ok=None):
    """(ok, reason). A SINGLE statement, of type SELECT, on known tables, with columns that exist, without any function that reads files."""
    tables_ok = set(tables_ok or TABLES)
    try:
        trees = sqlglot.parse(sql, dialect="duckdb")
    except sqlglot.errors.SqlglotError as e:
        return False, "syntax: " + str(e).split("\n")[0][:90]
    trees = [a for a in trees if a is not None]
    if len(trees) != 1:
        return False, f"{len(trees)} statements (only one allowed)"
    a = trees[0]
    for n in a.walk():
        if isinstance(n, FORBIDDEN):
            return False, "forbidden statement: " + type(n).__name__.upper()
    if not isinstance(a, exp.Query):
        return False, "not a SELECT query (" + type(a).__name__ + ")"
    cte = {c.alias for c in a.find_all(exp.CTE)}
    for t in a.find_all(exp.Table):
        if not isinstance(t.this, exp.Identifier):
            return False, "forbidden table function: " + t.sql(dialect="duckdb")[:40]
        if t.name not in tables_ok and t.name not in cte:
            return False, f"unknown table: {t.name}"
    try:
        qualify(a.copy(), schema=schema_sqlglot(), dialect="duckdb", validate_qualify_columns=True)
    except sqlglot.errors.SqlglotError as e:
        return False, "unknown column: " + str(e).split(".")[0][:80]
    return True, "ok"


def execute(con, sql, limit=1000, timeout=10.0):
    """Bounded execution: at most `limit` rows, interrupted after `timeout` seconds. Returns (DataFrame | None, message)."""
    timer = threading.Timer(timeout, con.interrupt)
    timer.start()
    try:
        cur = con.execute(f"SELECT * FROM ({sql.rstrip().rstrip(';')}) AS _q LIMIT {int(limit)}")
        return cur.fetchdf(), "ok"
    except duckdb.InterruptException:
        return None, f"interrupted after {timeout:g} s"
    except duckdb.Error as e:
        return None, str(e).split("\n")[0][:110]
    finally:
        timer.cancel()


# ------------------------------------------------------------------------------------------------ comparison with the reference
def _normalize(df, ordered):
    rows = []
    for t in df.itertuples(index=False):
        rows.append(tuple(round(float(v), 2) if isinstance(v, (float, np.floating, int, np.integer)) and not isinstance(v, bool) and np.isfinite(v) else str(v) for v in t))
    return rows if ordered else sorted(rows, key=lambda r: tuple(str(x) for x in r))


def equal(obtained, ref, ordered=False, tol=0.011):
    """Same rows (column names do not matter), same values to within 0.01; the order counts only if `ordered`."""
    if obtained is None or obtained.shape != ref.shape:
        return False
    a, b = _normalize(obtained, ordered), _normalize(ref, ordered)
    for x, y in zip(a, b):
        for u, v in zip(x, y):
            if isinstance(u, float) and isinstance(v, float):
                if abs(u - v) > tol:
                    return False
            elif u != v:
                return False
    return True


def gold_questions():
    return pd.read_csv(os.path.join(DATA, "ch05-gold-questions.csv"))


def references(con, qs):
    """Result of the reference query of each question."""
    res = {}
    for r in qs.itertuples():
        df, msg = execute(con, r.reference_sql)
        assert df is not None, (r.id, msg)
        res[r.id] = df
    return res


def evaluate(con, qs, refs, proposals, source="", version=""):
    """Sends each proposal (dict id -> SQL) through the harness: validation, execution, comparison. Returns a DataFrame, one row per question."""
    rows = []
    for r in qs.itertuples():
        sql = proposals.get(r.id, "")
        ok, reason = validate(sql)
        if not ok:
            status, detail = "refused", reason
        else:
            df, msg = execute(con, sql)
            if df is None:
                status, detail = "execution error", msg
            elif equal(df, refs[r.id], ordered=bool(r.ordered)):
                status, detail = "correct", ""
            else:
                status, detail = "ran but wrong", f"{df.shape[0]} row(s) × {df.shape[1]} col. instead of {refs[r.id].shape[0]} × {refs[r.id].shape[1]}" \
                    if df.shape != refs[r.id].shape else "different values"
        rows.append({"id": r.id, "source": source, "version": version, "status": status, "detail": detail, "sql": sql})
    return pd.DataFrame(rows)


def load_json(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------ correction loop with a log
def loop(con, question, generate, max_tries=3):
    """Calls `generate(question, previous_error)` until the harness accepts a query, at most `max_tries` times. Returns (sql, log).
    Beware: the loop fixes ERRORS (syntax, column, execution), not answers that are plausible but wrong."""
    log, error = [], None
    for attempt in range(1, max_tries + 1):
        sql = generate(question, error)
        ok, reason = validate(sql)
        if ok:
            df, msg = execute(con, sql)
            if df is not None:
                log.append({"try": attempt, "result": "accepted", "message": f"{df.shape[0]} row(s)"})
                return sql, log
            reason = msg
        log.append({"try": attempt, "result": "rejected", "message": reason})
        error = reason
    return None, log


# ------------------------------------------------------------------------------------------------ the numbers of a report, and the number checker
def monthly_facts(con, year=2025, month=12):
    """The calculated numbers (not the raw data) passed to the model so that it can write the comment on a month."""
    q = f"""WITH m AS (SELECT year(o.order_date) y, month(o.order_date) mo, SUM(l.amount) revenue, COUNT(DISTINCT o.order_id) n
                 FROM orders o JOIN order_lines l USING (order_id) GROUP BY ALL)
            SELECT * FROM m WHERE (y, mo) IN (({year}, {month}), ({year}, {month - 1}), ({year - 1}, {month}))"""
    m = con.execute(q).fetchdf().set_index(["y", "mo"])
    rev, n = float(m.loc[(year, month), "revenue"]), int(m.loc[(year, month), "n"])
    rev_p, n_p = float(m.loc[(year, month - 1), "revenue"]), int(m.loc[(year, month - 1), "n"])
    rev_y, n_y = float(m.loc[(year - 1, month), "revenue"]), int(m.loc[(year - 1, month), "n"])
    cat = con.execute(f"""SELECT p.category, SUM(l.amount) revenue FROM orders o JOIN order_lines l USING (order_id) JOIN products p USING (product_id)
                         WHERE year(o.order_date) = {year} AND month(o.order_date) = {month} GROUP BY ALL ORDER BY revenue DESC LIMIT 1""").fetchdf()
    late = con.execute(f"""SELECT 100.0 * AVG(late) FROM deliveries WHERE year(order_date) = {year} AND month(order_date) = {month}""").fetchone()[0]
    return {"month": f"{MONTHS[month - 1]} {year}", "revenue": round(rev), "orders": n, "average_order_value": round(rev / n, 1),
            "revenue_vs_previous_month_pct": round(100 * (rev / rev_p - 1), 1), "revenue_vs_previous_year_pct": round(100 * (rev / rev_y - 1), 1),
            "orders_vs_previous_year_pct": round(100 * (n / n_y - 1), 1), "top_category": cat.iloc[0, 0],
            "top_category_share_pct": round(100 * float(cat.iloc[0, 1]) / rev, 1), "late_deliveries_pct": round(float(late), 1)}


NUMBER = re.compile(r"(?<![\w.])([+\-−–]?)(\$?)([\-−–]?)(\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.(\d+))?"
                    r"(?:\s*(%|percentage points?\b|percent\b|points?\b|(?:thousand|million|billion|[KkMB])\b(?: dollars\b)?|dollars\b))?")
SCALES = {"thousand": "K", "k": "K", "million": "M", "m": "M", "billion": "B", "b": "B"}


def _unit(dollar, word):
    """The unit as written -> one of "", "%", "points", "$", "$K", "$M", "$B" (without a dollar sign or the word "dollars": "K", "M", "B")."""
    word = (word or "").strip()
    if word in ("%", "percent"):
        return "%"
    if "point" in word:
        return "points"
    money = "$" if dollar or word.endswith("dollars") else ""
    return money + SCALES.get(word.replace("dollars", "").strip().lower(), "")


def extract_numbers(text):
    """All the numbers of an English text ("$1,325 thousand", "$1.8 million", "$184K", "-3.4%", "12"), with their unit, position, and precision (decimals written)."""
    out = []
    for m in NUMBER.finditer(text):
        sign, dollar, sign2, whole, dec, word = m.groups()
        sign = sign or sign2
        v = float(whole.replace(",", "") + ("." + dec if dec else ""))
        if sign in ("-", "−", "–"):
            v = -v
        out.append({"text": m.group(0).strip(), "value": v, "unit": _unit(dollar, word), "decimals": len(dec) if dec else 0, "start": m.start(), "end": m.end(), "sign": bool(sign)})
    return out


def allowed_values(facts):
    """The values a text is allowed to quote, with their unit: the facts, their obvious conversions (dollars -> thousands -> millions), and their absolute values."""
    ok = []
    for key, v in facts.items():
        if isinstance(v, (int, float)):
            u = "%" if key.endswith("pct") else ("$" if key in ("revenue", "average_order_value") else "")
            ok.append((key, float(v), u))
            if u == "$" and key == "revenue":
                ok.append((key, v / 1000, "$K"))
                ok.append((key, v / 1e6, "$M"))
            if u == "%":
                ok.append((key, abs(float(v)), "%"))
    return ok


def check_numbers(text, facts, years=(2024, 2025, 2026)):
    """Compares each number of the text with the facts. Returns a DataFrame: number, unit, status ("confirmed" / "not found" / "doubtful unit"), matching fact.
    Tolerance: the implicit rounding of the number as written (number of decimals). Years and days of a date ("2025", "December 31") are ignored."""
    ok = allowed_values(facts)
    rows = []
    for n in extract_numbers(text):
        before, after = text[max(0, n["start"] - 12):n["start"]].rstrip(), text[n["end"]:n["end"] + 12].strip()
        day = n["decimals"] == 0 and 1 <= n["value"] <= 31 and (before.endswith(MONTHS) or after.startswith(MONTHS))
        if n["unit"] == "" and (n["value"] in years or day):
            continue
        tol = 0.5 * 10 ** (-n["decimals"])
        found = None
        other_units = None
        for key, v, u in ok:
            value = n["value"]
            if abs(abs(value) - abs(v)) <= tol + 1e-9:
                if u == n["unit"] or (u == "" and n["unit"] == ""):
                    found = key
                    break
                other_units = key
        status = "confirmed" if found else ("doubtful unit" if other_units else "not found")
        rows.append({"number": n["text"], "unit": n["unit"], "status": status, "fact": found or other_units or "", "start": n["start"], "end": n["end"]})
    return pd.DataFrame(rows, columns=["number", "unit", "status", "fact", "start", "end"])


MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
UP_WORDS = r"\b(?:up|increas\w*|ris(?:e|es|ing|en)|rose|gr(?:ow\w*|ew)|gain\w*|climb\w*|higher|better)\b"
DOWN_WORDS = r"\b(?:down|decreas\w*|fall\w*|fell|drop\w*|declin\w*|los[et]\w*|lower|worse)\b"


def check_directions(text, facts):
    """Checks the sentences that quote a change: the written direction (increase/decrease) must be that of the fact. The first direction word of the sentence
    counts. One fact per sentence, spotted by a keyword."""
    keys = {"revenue_vs_previous_month_pct": ("november", "previous month"), "revenue_vs_previous_year_pct": ("december 2024", "last year", "previous year", "2024"),
            "orders_vs_previous_year_pct": ("orders",)}
    res = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        low = sentence.lower()
        up, down = re.search(UP_WORDS, low), re.search(DOWN_WORDS, low)
        if not (up or down):
            continue
        direction = "increase" if up and (not down or up.start() < down.start()) else "decrease"
        for key, words in keys.items():
            if key in facts and any(m in low for m in words):
                actual = "increase" if facts[key] > 0 else "decrease"
                res.append({"sentence": sentence[:80], "written": direction, "actual": actual, "status": "confirmed" if direction == actual else "contradictory direction", "fact": key})
                break
    return pd.DataFrame(res, columns=["sentence", "written", "actual", "status", "fact"])


def annotate_html(text, check):
    """The text with each number highlighted: green (confirmed), orange (doubtful unit), red (not found)."""
    colors = {"confirmed": "#d6f0e3", "doubtful unit": "#fde4c8", "not found": "#f9c9c8"}
    out, pos = "", 0
    for r in check.sort_values("start").itertuples():
        out += html.escape(text[pos:r.start]) + f'<mark style="background:{colors[r.status]};padding:1px 3px;border-radius:3px;white-space:nowrap" title="{r.status}">' + html.escape(text[r.start:r.end]) + "</mark>"
        pos = r.end
    return out + html.escape(text[pos:])


# ------------------------------------------------------------------------------------------------ synthetic data: generators and test battery
def load_real(con):
    """Flat table of the real data (one row = one order line), to compare with the synthetic datasets."""
    return con.execute("""SELECT o.order_id, o.customer_id, o.order_date, o.channel, l.product_id, l.quantity, l.unit_price, l.amount
                          FROM orders o JOIN order_lines l USING (order_id) WHERE year(o.order_date) = 2024""").fetchdf()


def synthetic_rules(real, products, n_orders=6000, seed=2024):
    """RULE-BASED generator: the catalog (not personal data), the monthly seasonality, the split of the channels, the number of items, and the quantities are
    estimated on the real aggregates, then drawn; every row refers to an order and a product that exist."""
    rng = np.random.default_rng(seed)
    o = real.drop_duplicates("order_id")
    p_month = o["order_date"].dt.month.value_counts(normalize=True).sort_index()
    p_channel = o["channel"].value_counts(normalize=True)
    n_items = real.groupby("order_id").size().value_counts(normalize=True).sort_index()
    p_qty = real["quantity"].value_counts(normalize=True).sort_index()
    month = rng.choice(p_month.index, n_orders, p=p_month.values)
    day = rng.integers(1, 29, n_orders)
    dates = pd.to_datetime({"year": 2024, "month": month, "day": day})
    channels = rng.choice(p_channel.index, n_orders, p=p_channel.values)
    customers = rng.zipf(1.6, n_orders) % 1500 + 1                      # a few very active customers, many occasional ones
    ids = np.arange(1, n_orders + 1)
    orders = pd.DataFrame({"order_id": ids, "customer_id": customers, "order_date": dates, "channel": channels})
    k = rng.choice(n_items.index, n_orders, p=n_items.values)
    l = orders.loc[orders.index.repeat(k)].reset_index(drop=True)
    prod = products.sample(len(l), replace=True, random_state=seed, weights=None).reset_index(drop=True)
    l["product_id"] = prod["product_id"].to_numpy()
    l["quantity"] = rng.choice(p_qty.index, len(l), p=p_qty.values)
    l["unit_price"] = prod["selling_price"].to_numpy()
    l["amount"] = (l["quantity"] * l["unit_price"]).round(2)
    return l[real.columns]


def synthetic_naive(real, products, n_orders=6000, seed=7):
    """PROGRAMMED IMITATION of the typical defects of a dataset "written by hand" or produced without measuring: evenly spread dates, round prices, uniform
    quantities, customers in equal shares, amounts drawn from a few values. It is not the output of a model: it is a caricature, to test the tests."""
    rng = np.random.default_rng(seed)
    n = n_orders * 2
    ids = np.repeat(np.arange(1, n_orders + 1), 2)
    days = pd.date_range("2024-01-01", "2024-12-31")
    dates = days[np.repeat(np.arange(n_orders), 2) % len(days)]
    q = rng.integers(1, 6, n)
    price = rng.choice([9.99, 14.99, 19.99, 24.99, 29.99, 49.99, 99.99], n)
    return pd.DataFrame({"order_id": ids, "customer_id": (np.repeat(np.arange(n_orders), 2) % 1500) + 1, "order_date": dates,
                         "channel": rng.choice(["Shop", "Website", "Social"], n), "product_id": rng.integers(1, 121, n), "quantity": q,
                         "unit_price": price, "amount": (q * price).round(2)})


def synthetic_noisy_copy(real, seed=11, share=0.3):
    """A "synthetic dataset" obtained by copying real rows with a little noise (dates ±2 days, amounts ±1%): a privacy leak."""
    rng = np.random.default_rng(seed)
    s = real.sample(frac=share, random_state=seed).copy().reset_index(drop=True)
    s["order_date"] = s["order_date"] + pd.to_timedelta(rng.integers(-2, 3, len(s)), unit="D")
    s["amount"] = (s["amount"] * (1 + rng.normal(0, 0.01, len(s)))).round(2)
    return s


def battery(synth, real, product_ids):
    """Five quality checks of a synthetic dataset; returns a DataFrame (check, measure, threshold, passed)."""
    from scipy.stats import ks_2samp
    res = []
    # 1. referential integrity
    missing = (~synth["product_id"].isin(product_ids)).mean()
    res.append(("referential integrity", f"{100 * missing:.1f}%", "0%", missing == 0))
    # 2. distribution of the amounts (Kolmogorov-Smirnov)
    ks = ks_2samp(synth["amount"], real["amount"]).statistic
    res.append(("amounts (KS distance)", f"{ks:.3f}", "< 0.05", ks < 0.05))
    # 3. monthly seasonality
    a = synth.drop_duplicates("order_id")["order_date"].dt.month.value_counts(normalize=True).sort_index()
    b = real.drop_duplicates("order_id")["order_date"].dt.month.value_counts(normalize=True).sort_index()
    corr = float(np.corrcoef(a.reindex(range(1, 13), fill_value=0), b.reindex(range(1, 13), fill_value=0))[0, 1])
    res.append(("seasonality (correlation)", f"{corr:.2f}", "> 0.80", corr > 0.8))
    # 4. diversity of the prices
    d_s, d_r = synth["unit_price"].nunique(), real["unit_price"].nunique()
    res.append(("distinct prices (real: %d)" % d_r, f"{d_s}", f"≥ {int(0.5 * d_r)}", d_s >= 0.5 * d_r))
    # 5. leak: share of rows almost identical to a real row (same customer, product, channel, amount within 2%, date within 3 days)
    key = ["customer_id", "product_id", "channel"]
    m = synth.merge(real[key + ["amount", "order_date"]], on=key, suffixes=("", "_r"))
    close = m[(abs(m["amount"] / m["amount_r"] - 1) < 0.02) & ((m["order_date"] - m["order_date_r"]).abs() <= pd.Timedelta(days=3))]
    share = close.drop_duplicates(["order_id", "product_id"]).shape[0] / len(synth)
    res.append(("leak of real rows", f"{100 * share:.1f}%", "< 1%", share < 0.01))
    return pd.DataFrame(res, columns=["check", "measure", "threshold", "passed"])


# ------------------------------------------------------------------------------------------------ recording the outputs of the small local model (optional)
def regenerate_outputs():
    """Makes `data/ch05-model-outputs.json` again with SmolLM2-135M-Instruct (offline, greedy, deterministic). Needs `HF_HOME` to point to the local cache of the models."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")                         # before the import: the library reads it when it loads
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    name = "HuggingFaceTB/SmolLM2-135M-Instruct"
    tok, mod = AutoTokenizer.from_pretrained(name), AutoModelForCausalLM.from_pretrained(name)
    mod.eval()

    def complete(prompt, n=100):
        ids = tok(prompt, return_tensors="pt").input_ids
        with torch.no_grad():
            out = mod.generate(ids, max_new_tokens=n, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True)

    def cut_sql(raw):
        s = "SELECT" + raw
        s = re.split(r"\n--|;\s*\n", s)[0].strip()
        return s if s.endswith(";") else s.rstrip(";") + ";"

    qs = gold_questions()
    output = {"model": name, "parameters": "135 million", "decoding": "greedy (deterministic)", "sql": {}, "tokens": [], "logits": {}}
    for v in ("v1", "v2", "v3"):
        output["sql"][v] = {r.id: cut_sql(complete(prompt_text(r.question, v))) for r in qs.itertuples()}
    # token counts
    texts = {"schema_ddl": ddl(), "schema_descriptions": ddl(True), "csv_rows": "1,1,24,1,33.9,0,33.9\n2,1,10,1,49.9,0,49.9\n3,2,87,2,12.5,10,22.5\n",
             "sentence": "December revenue is up 12.4% compared with December 2024.", "query": "SELECT category, COUNT(*) FROM products GROUP BY category;"}
    for k, t in texts.items():
        output["tokens"].append({"name": k, "text": t, "characters": len(t), "tokens": len(tok(t).input_ids)})
    # scores of the next token (the probabilities at several temperatures are computed from them)
    start = "Revenue in December has"
    ids = tok(start, return_tensors="pt").input_ids
    with torch.no_grad():
        lg = mod(ids).logits[0, -1].float()
    top = torch.topk(lg, 12)
    output["logits"] = {"prompt_start": start, "tokens": [tok.decode([int(i)]) for i in top.indices], "scores": [round(float(x), 3) for x in top.values]}
    # a comment and some rows
    f = monthly_facts(open_read_only(build_warehouse(os.path.join(TMP, "ch05_regen_en.duckdb"))))
    p = ("Facts (JSON): " + json.dumps(f, ensure_ascii=False) + "\nWrite a three-sentence comment on the month for the owner, without inventing any number.\nComment:")
    output["comment"] = {"facts": f, "text": complete(p, 90).strip()}
    p = "customer,order_date,channel,amount\n12,2024-03-02,Website,38.50\n"
    output["csv_rows"] = {"prompt": p, "text": complete(p, 80)}
    with open(os.path.join(DATA, "ch05-model-outputs.json"), "w", encoding="utf-8") as fh:
        json.dump(output, fh, ensure_ascii=False, indent=1)
    print("outputs recorded")


if __name__ == "__main__":
    if os.environ.get("REGENERATE_OUTPUTS") == "1":
        regenerate_outputs()
    else:
        print(__doc__)
