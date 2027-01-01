"""Tools of chapter 3 (data quality and reconciliation) — Volume II of Series 2.

Functions shared by the book (hidden blocks) and the workbook: robust reading of the register files (schema drift), reading of the website's amounts,
small checks, waterfall chart. No dependency on any other chapter.
"""
import csv
import io
import os
import re
import unicodedata

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA", "data")


# ------------------------------------------------------------------------------------------------ reading
def read_text(path):
    """reads a text file, trying UTF-8 (with or without a BOM) and then cp1252; returns (text, encoding)"""
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    raise ValueError("unknown encoding")


def read_register_file(path):
    """Reads ONE register file, whatever its format (separator, encoding, decimal mark, date, columns); returns (lines, printed_total, meta).
    `lines`: typed DataFrame; `printed_total`: the total printed at the bottom of the file; `meta`: dict (encoding, separator, decimal, columns)."""
    text, enc = read_text(path)
    rows = text.splitlines()
    i0 = next(i for i, l in enumerate(rows) if l.startswith(("Ticket no.", "Ticket")))
    sep = ";" if rows[i0].count(";") > rows[i0].count(",") else ","
    parsed = list(csv.reader(rows[i0:], delimiter=sep))
    header = parsed[0]
    body = [r for r in parsed[1:] if r and r != header]
    total = None
    if body and "Total" in body[-1]:
        total = body.pop()
        total = float([x for x in total if x and x != "Total"][-1].replace(",", "."))
    df = pd.DataFrame(body, columns=header)
    df = df.rename(columns={"Ticket no.": "ticket", "Ticket": "ticket", "Date": "date", "Time": "time", "Item": "item", "Category": "category",
                            "Qty": "qty", "Quantity": "qty", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"})
    for c in ("unit_price", "amount"):
        df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False), errors="coerce")
    df["qty"] = df["qty"].astype(int)
    if "discount_pct" in df:
        df["discount_pct"] = df["discount_pct"].astype(float)
    fmt = "%d/%m/%y" if df["date"].str.len().iloc[0] == 8 else "%d/%m/%Y"      # the register writes the day first
    df["date"] = pd.to_datetime(df["date"], format=fmt)
    df["order_id"] = df["ticket"].str[1:].astype(int)
    meta = {"encoding": enc, "separator": sep, "decimal": "," if sep == ";" else ".", "columns": len(header)}
    return df, total, meta


def read_register(folder=None):
    """Reads the year's 12 files; returns (lines of the whole year with a `file` column, table of the files)"""
    folder = folder or os.path.join(DATA, "register")
    parts, infos = [], []
    for name in sorted(os.listdir(folder)):
        df, total, meta = read_register_file(os.path.join(folder, name))
        df.insert(0, "file", name)
        df["line_number"] = np.arange(len(df))
        parts.append(df)
        infos.append({"file": name, "lines": len(df), "printed_total": total, **meta})
    return pd.concat(parts, ignore_index=True), pd.DataFrame(infos)


def site_amount_to_number(text):
    """"1 245,00 $", "45.9", "4590" -> number (WITHOUT guessing the unit: the text "4590" becomes 4590.0)"""
    t = str(text).replace("$", "").replace("\u202f", "").replace(" ", "").strip().replace(",", ".")
    return float(t)


# ------------------------------------------------------------------------------------------------ checks
def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def summarize_checks(results, n):
    """`results`: dict name -> Boolean mask of the FAILING rows; returns a table (number of failures, rate)"""
    t = pd.DataFrame({"check": list(results), "failures": [int(m.sum()) for m in results.values()]})
    t["rate_pct"] = (100 * t["failures"] / n).round(1)
    return t


# ------------------------------------------------------------------------------------------------ waterfall chart
def waterfall(ax, steps, color_pos="#1baf7a", color_neg="#e34948", color_tot="#2a78d6", fmt=lambda v: f"{v:,.0f}"):
    """Draws a waterfall. `steps`: list of (label, value, kind) with kind 'total' (full bar from 0) or 'delta' (change)."""
    cum = 0.0
    xs = range(len(steps))
    for i, (lab, v, kind) in enumerate(steps):
        if kind == "total":
            ax.bar(i, v, color=color_tot, width=0.6)
            cum = v
            ax.text(i, v, fmt(v), ha="center", va="bottom", fontsize=8)
        else:
            low = min(cum, cum + v)
            ax.bar(i, abs(v), bottom=low, color=color_pos if v >= 0 else color_neg, width=0.6)
            ax.text(i, max(cum, cum + v), ("+" if v >= 0 else "−") + fmt(abs(v)), ha="center", va="bottom", fontsize=8)
            cum += v
    ax.set_xticks(list(xs))
    ax.set_xticklabels([s[0] for s in steps], fontsize=8)
    return ax


# ------------------------------------------------------------------------------------------------ CRM checks
RE_EMAIL = r"[^@\s.]+(\.[^@\s.]+)*@[^@\s.]+(\.[^@\s.]+)+"
RE_POSTAL = r"\d{5}"
MONTHS = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6, "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12}
AR_LETTERS = ["أ", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش", "ص", "ض", "ط", "ظ", "ع", "غ", "ف"]
CITIES = [f"City {chr(65 + i)}" for i in range(20)]


def parse_birth(s):
    """Birth dates in mixed formats -> Timestamp or NaT. DAY-FIRST reading for dd/mm/yyyy (the US format mm/dd/yyyy cannot be detected in general)."""
    s = pd.Series(s, dtype="string")
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[us]")
    iso = s.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False)
    out[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d", errors="coerce")
    dmy = s.str.fullmatch(r"\d{2}/\d{2}/\d{4}", na=False)
    out[dmy] = pd.to_datetime(s[dmy], format="%d/%m/%Y", errors="coerce")
    txt = s.str.extract(r"^(\d{1,2}) ([A-Za-z]+) (\d{4})$")
    ok = txt[0].notna() & txt[1].isin(MONTHS.keys())
    if ok.any():
        out[ok] = pd.to_datetime(dict(year=txt.loc[ok, 2].astype(int), month=txt.loc[ok, 1].map(MONTHS).astype(int), day=txt.loc[ok, 0].astype(int)), errors="coerce")
    return out


def normalize_phone(s):
    """digits only; +99 becomes 0; returns None if the result does not have the form of a 10-digit number"""
    d = s.str.replace(r"\D", "", regex=True)
    d = d.where(~d.str.startswith("99") | (d.str.len() != 11), "0" + d.str[2:])
    return d.where(d.str.fullmatch(r"0\d{9}", na=False))


def canonical_city(s):
    """"CITY A", "city a.", "City A" -> "City A"; typos ("Cty A") and Arabic stay NOT recognized (None)"""
    t = s.str.lower().str.replace(".", "", regex=False).str.strip()
    m = t.str.extract(r"^city ([a-t])$")[0]
    return ("City " + m.str.upper()).where(m.notna())


def normalize_consent(s):
    t = s.str.strip().str.lower()
    yes = t.isin(["yes", "y", "1", "true"])
    return pd.Series(np.where(yes, "yes", np.where(t == "no", "no", None)), index=s.index, dtype="object")


# ------------------------------------------------------------------------------------------------ quality dashboard
def line_key(df, col_item, col_price="unit_price", col_qty="qty"):
    """key for line-by-line matching: ticket, item (lowercase), quantity, price, rank (to tell identical lines apart)"""
    d = pd.DataFrame({"order_id": df["order_id"].values, "item_key": df[col_item].str.lower().values, "qty": df[col_qty].values, "unit_price": df[col_price].values})
    d["rank"] = d.groupby(["order_id", "item_key", "qty", "unit_price"]).cumcount()
    return d


def match_register_database(register, orders, lines, products):
    """Matches each register line to a line of the database (Shop channel, 2025) with the key ticket + item + quantity + price + rank.
    Returns the result of the outer merge with the `_merge` column (both / left_only = in the register only / right_only = in the database only)."""
    b = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id").merge(products[["product_id", "product_name"]], on="product_id")
    b = b[(b["channel"] == "Shop") & (b["order_date"] >= "2025-01-01")].rename(columns={"quantity": "qty"})
    kr, kb = line_key(register, "item"), line_key(b, "product_name")
    r2 = pd.concat([register.reset_index(drop=True), kr[["item_key", "rank"]]], axis=1)
    b2 = pd.concat([b.reset_index(drop=True)[["line_id", "amount", "discount_pct"]], kb], axis=1)
    keys = ["order_id", "item_key", "qty", "unit_price", "rank"]
    return r2.merge(b2, on=keys, how="outer", suffixes=("", "_db"), indicator=True)


def quality_indicators(crm, site, site_l, register, files, orders, lines, products, ref):
    """Table (source, dimension, indicator, value): value = percentage of compliance, except for timeliness (delay in days)."""
    L = []

    def add(src, dim, ind, v):
        L.append((src, dim, ind, float(v)))

    # --- CRM
    nn = crm["email"].ne("test@example.com")
    add("CRM", "Completeness", "email filled in", 100 * crm["email"].notna().mean())
    add("CRM", "Completeness", "postal code filled in", 100 * crm["postal_code"].notna().mean())
    add("CRM", "Completeness", "consent filled in", 100 * crm["marketing_consent"].notna().mean())
    add("CRM", "Validity", "well-formed email", 100 * (1 - (crm["email"].notna() & ~crm["email"].str.fullmatch(RE_EMAIL, na=False)).sum() / crm["email"].notna().sum()))
    add("CRM", "Validity", "5-digit postal code", 100 * (1 - (crm["postal_code"].notna() & ~crm["postal_code"].str.fullmatch(RE_POSTAL, na=False)).sum() / crm["postal_code"].notna().sum()))
    birth = parse_birth(crm["birth_date"])
    add("CRM", "Validity", "plausible birth date", 100 * ((birth.dt.year >= 1925) & (birth <= pd.Timestamp("2009-12-31"))).mean())
    add("CRM", "Validity", "recognized city", 100 * canonical_city(crm["city"]).notna().mean())
    add("CRM", "Validity", "not a test row", 100 * nn.mean())
    key = crm["email"].str.strip().str.lower()
    dup = key.notna() & nn & key.duplicated(keep="first")
    add("CRM", "Uniqueness", "non-redundant row (same email)", 100 * (1 - dup.sum() / nn.sum()))
    signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
    signup_age = (signup - birth).dt.days / 365.25
    ok_age = signup_age.dropna()
    add("CRM", "Consistency", "at least 16 years old at signup", 100 * (ok_age >= 16).mean())
    cc = canonical_city(crm["city"])
    postal_ok = crm["postal_code"].where(crm["postal_code"].str.fullmatch(RE_POSTAL, na=False))
    mode = postal_ok.groupby(cc).agg(lambda s: s.mode().iloc[0] if s.notna().any() else None)
    dd = pd.DataFrame({"c": cc, "postal": crm["postal_code"]}).dropna()
    add("CRM", "Consistency", "postal code matches the city", 100 * (dd["postal"] == dd["c"].map(mode)).mean())
    add("CRM", "Timeliness", "delay of the last signup (days)", (ref - signup.max()).days)
    # --- Website
    add("Website", "Completeness", "required fields filled in", 100 * site[["order_ref", "created_at", "status", "customer_email", "total"]].notna().all(axis=1).mean())
    add("Website", "Validity", "status in lowercase (strict list)", 100 * site["status"].isin(["paid", "cancelled"]).mean())
    add("Website", "Validity", "currency = USD", 100 * site["currency"].eq("USD").mean())
    add("Website", "Validity", "not a test order", 100 * site["customer_email"].ne("test@example.com").mean())
    add("Website", "Uniqueness", "unique order number", 100 * (1 - site["order_ref"].duplicated().sum() / len(site)))
    t = site["total"].map(site_amount_to_number)
    line_sum = site_l.assign(m=site_l["qty"] * site_l["unit_price"] * (1 - site_l["discount_pct"] / 100)).groupby("order_ref")["m"].sum()
    gap = (t - site["order_ref"].map(line_sum)).abs()
    add("Website", "Consistency", "header total = sum of the lines (raw reading)", 100 * (gap.dropna() <= 0.05).mean())
    db_total = lines.groupby("order_id")["amount"].sum()
    oid = site["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(float)
    true = oid.map(db_total)
    add("Website", "Accuracy", "total matches the database (raw reading)", 100 * ((t - true).abs().dropna() <= 0.01).mean())
    add("Website", "Timeliness", "delay of the last order (days)", (ref - pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="ISO8601").max().normalize()).days)
    # --- Register
    add("Register", "Completeness", "amount filled in", 100 * register["amount"].notna().mean())
    dupl = register.duplicated(subset=["file", "ticket", "date", "time", "item", "qty", "unit_price", "amount"], keep="first")
    add("Register", "Uniqueness", "line not duplicated (exact copy)", 100 * (1 - dupl.mean()))
    fmt_cols = ["encoding", "separator", "decimal", "columns"]
    add("Register", "Consistency", "files in the format of the first file", 100 * (files[fmt_cols].eq(files.iloc[0][fmt_cols]).all(axis=1)).mean())
    read = register.groupby("file")["amount"].sum()
    printed = files.set_index("file")["printed_total"]
    add("Register", "Consistency", "months whose control total is met (±0.5%)", 100 * ((read - printed).abs() / printed <= 0.005).mean())
    r = match_register_database(register, orders, lines, products)
    add("Register", "Accuracy", "line found in the database", 100 * (r["_merge"] == "both").sum() / (r["_merge"] != "right_only").sum())
    add("Register", "Timeliness", "delay of the last sale (days)", (ref - register["date"].max()).days)
    return pd.DataFrame(L, columns=["source", "dimension", "indicator", "value"])


# ------------------------------------------------------------------------------------------------ validation frameworks
import contextlib


@contextlib.contextmanager
def quiet():
    """hides the error stream (the progress bars of Great Expectations) during a block"""
    import contextlib
    with contextlib.redirect_stderr(io.StringIO()):
        yield


def build_data_docs(df, png, width=1200, height=900):
    """Validates `df` (CRM) with Great Expectations in a temporary project, builds the Data Docs, and photographs the validation result page
    with headless Chromium. REAL screenshot of free software run here; launched only if the variable REGENERATE_CAPTURES is set."""
    import shutil
    import tempfile
    import warnings
    warnings.filterwarnings("ignore")
    import great_expectations as gx
    from great_expectations.checkpoint import UpdateDataDocsAction
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(prefix="gx_", dir=os.environ.get("TMPDIR"))
    try:
        with quiet():
            ctx = gx.get_context(mode="file", project_root_dir=tmp)
            bd = ctx.data_sources.add_pandas("shop").add_dataframe_asset("crm").add_batch_definition_whole_dataframe("all")
            E = gx.expectations
            suite = ctx.suites.add(gx.ExpectationSuite(name="crm"))
            for e in [E.ExpectColumnValuesToNotBeNull(column="email", mostly=0.95), E.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$", mostly=0.99),
                      E.ExpectColumnValuesToBeInSet(column="marketing_consent", value_set=["yes", "no"], mostly=0.9), E.ExpectColumnValuesToBeUnique(column="crm_id")]:
                suite.add_expectation(e)
            vd = ctx.validation_definitions.add(gx.ValidationDefinition(name="crm_def", data=bd, suite=suite))
            cp = ctx.checkpoints.add(gx.Checkpoint(name="cp", validation_definitions=[vd], actions=[UpdateDataDocsAction(name="docs")]))
            cp.run(batch_parameters={"dataframe": df})
        page = [os.path.join(r, x) for r, d, f in os.walk(tmp) for x in f if x == "shop-crm.html" or (x.endswith(".html") and "validations" in r)][0]
        os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", os.path.expanduser("~/.cache/ms-playwright"))
        with sync_playwright() as p:
            browser = p.chromium.launch()
            pg = browser.new_page(viewport={"width": width, "height": height + 120}, device_scale_factor=2)
            pg.goto("file://" + page)
            pg.add_style_tag(content="img{display:none !important}")
            pg.get_by_text("Failed Only").first.click()          # the page's own filter: show the failed expectations
            pg.wait_for_timeout(400)
            pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": width, "height": height})
            browser.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return png
