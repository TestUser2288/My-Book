"""Tools for chapter 4 (documentation and data dictionaries): cleaning log, dataset sheet, skeleton and check of a dictionary,
glossary, lineage (dependency graph), file fingerprints, audit log. Shared by the book (hidden blocks) and the workbook.

Nothing here depends on the clock: timestamps are passed as parameters, so that the outputs stay identical from one run to the next.
"""
import hashlib
import io
import json
import os
import unicodedata

import numpy as np
import pandas as pd

# ------------------------------------------------------------------------------------------------------------------ loading
def data_dir():
    return os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def load(name, **kw):
    return pd.read_csv(os.path.join(data_dir(), name + ".csv"), **kw)


# ------------------------------------------------------------------------------------------------------------------ fingerprints
def fingerprint_df(df, columns=None):
    """short fingerprint (12 hexadecimal characters) of a table's content: same content, same fingerprint; one changed cell, another fingerprint"""
    d = df if columns is None else df[columns]
    return hashlib.sha256(d.to_csv(index=False).encode("utf-8")).hexdigest()[:12]


def fingerprint_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------------------------ cleaning log
class Log:
    """Records each step of a cleaning: rule, reason, row counts before/after, rows removed and modified, fingerprint of the result."""

    def __init__(self, name, raw=None):
        self.name = name
        self.rows = []
        if raw is not None:
            self.rows.append({"step": "read", "rule": "read the raw file, everything as text", "reason": "guess nothing",
                              "before": len(raw), "after": len(raw), "removed": 0, "modified": 0, "fingerprint": fingerprint_df(raw)})

    def step(self, before, after, rule, reason, modified=0):
        self.rows.append({"step": f"{len(self.rows)}", "rule": rule, "reason": reason, "before": len(before), "after": len(after),
                          "removed": len(before) - len(after), "modified": int(modified), "fingerprint": fingerprint_df(after)})
        return after

    def table(self):
        return pd.DataFrame(self.rows)

    def conservation(self):
        """conservation equation: rows read - rows removed = final rows"""
        t = self.table()
        return int(t["before"].iloc[0]), int(t["removed"].sum()), int(t["after"].iloc[-1])


def _strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def clean_crm(raw, log=None):
    """Minimal cleaning of the CRM (the details are the subject of chapter 1 and section 2.5): we use it to show a log."""
    j = log or Log("crm", raw)
    df = raw.copy()
    # 1. test rows
    is_test = df["email"].fillna("").str.strip().str.lower().eq("test@example.com")
    df = j.step(df, df[~is_test].copy(), "remove the test rows (email test@example.com)", "they are not customers")
    # 2. email: spaces and case, invalid addresses set to empty
    email_before = df["email"].copy()
    df["email"] = df["email"].str.strip().str.lower()
    invalid = df["email"].notna() & ((df["email"].str.count("@") != 1) | df["email"].str.contains(r"\.\.", regex=True))
    df.loc[invalid, "email"] = np.nan
    changed = (df["email"].fillna("") != email_before.fillna("")).sum()
    df = j.step(df, df, 'normalize the emails (spaces, lowercase); set to empty those without exactly one @ or containing ".."',
                "an address can only be compared once normalized", modified=changed)
    # 3. phone: digits only
    phone_before = df["phone"].copy()
    df["phone"] = df["phone"].fillna("").str.replace(r"\D", "", regex=True).replace("", np.nan)
    changed = (df["phone"].fillna("") != phone_before.fillna("")).sum()
    df = j.step(df, df, "phone: keep only the digits", "a single format, to be able to compare", modified=changed)
    # 4. exact email duplicates (keep the oldest entry: the smallest crm_id)
    df["crm_id"] = df["crm_id"].astype(int)
    df = df.sort_values("crm_id")
    dup = df["email"].notna() & df.duplicated("email", keep="first")
    df = j.step(df, df[~dup].copy(), "duplicates: one row per normalized email (keep the smallest crm_id)",
                "two rows with the same address are the same customer")
    return df, j


# ------------------------------------------------------------------------------------------------------------------ dataset sheet
def dataset_sheet(df, **meta):
    """prints a sheet ("datasheet"): metadata given by hand + facts measured in the table"""
    facts = {"rows": f"{len(df):,}", "columns": len(df.columns), "content fingerprint": fingerprint_df(df)}
    for k, v in {**meta, **facts}.items():
        print(f"{k:<22}: {v}")


# ------------------------------------------------------------------------------------------------------------------ data dictionary
def skeleton(df):
    """dictionary skeleton: everything that can be deduced from the table itself (and nothing more)"""
    rows = []
    for c in df.columns:
        s = df[c]
        nn = s.dropna()
        is_num = pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
        rows.append({"column": c, "type": str(s.dtype), "missing_pct": round(100 * s.isna().mean(), 1), "distinct": int(s.nunique()),
                     "min": nn.min() if is_num and len(nn) else (nn.astype(str).min() if len(nn) else None),
                     "max": nn.max() if is_num and len(nn) else (nn.astype(str).max() if len(nn) else None),
                     "example": nn.iloc[0] if len(nn) else None})
    return pd.DataFrame(rows)


def dictionary_to_markdown(dico, columns):
    header = "| " + " | ".join(columns) + " |"
    sep = "|" + "|".join("---" for _ in columns) + "|"
    body = ["| " + " | ".join("" if pd.isna(x) else str(x) for x in r) + " |" for r in dico[columns].itertuples(index=False)]
    return "\n".join([header, sep] + body)


def check_dictionary(df, dico):
    """compares a table with its dictionary (columns `column`, `type`, and possibly `allowed_values`, `min_allowed`, `max_allowed`, `required`).
    Returns the list of anomalies: columns missing from the dictionary or from the file, different types, values outside the domain, empty required cells."""
    an = []
    d = dico.set_index("column")
    for c in df.columns:
        if c not in d.index:
            an.append(f"column missing from the dictionary: {c}")
    for c in d.index:
        if c not in df.columns:
            an.append(f"dictionary column missing from the file: {c}")
            continue
        s = df[c]
        t = d.loc[c, "type"]
        if t and str(s.dtype) != t and not (t in ("str", "object") and str(s.dtype) in ("str", "object")):
            an.append(f"type of {c}: expected {t}, found {s.dtype}")
        av = d.loc[c].get("allowed_values")
        if isinstance(av, str) and av:
            ok = set(av.split("|"))
            outside = (~s.dropna().astype(str).isin(ok)).sum()
            if outside:
                an.append(f"{c}: {outside} value(s) outside the domain ({av if len(ok) <= 6 else str(len(ok)) + ' allowed values'})")
        lo, hi = d.loc[c].get("min_allowed"), d.loc[c].get("max_allowed")
        if pd.notna(lo) and pd.api.types.is_numeric_dtype(s):
            n = (s.dropna() < float(lo)).sum()
            if n:
                an.append(f"{c}: {n} value(s) below {lo}")
        if pd.notna(hi) and pd.api.types.is_numeric_dtype(s):
            n = (s.dropna() > float(hi)).sum()
            if n:
                an.append(f"{c}: {n} value(s) above {hi}")
        if d.loc[c].get("required") in (True, "yes", "True") and s.isna().any():
            an.append(f"{c}: {int(s.isna().sum())} empty value(s) although the column is required")
    return an


# ------------------------------------------------------------------------------------------------------------------ lineage
class Lineage:
    """dependency graph: each node depends on other nodes; going upstream = finding all the sources of a result"""

    def __init__(self):
        self.nodes = {}        # name -> {"type": ..., "depends": [...], "note": ...}

    def add(self, name, type_, depends=(), note=""):
        self.nodes[name] = {"type": type_, "depends": list(depends), "note": note}
        return self

    def upstream(self, name):
        seen, stack = [], list(self.nodes[name]["depends"])
        while stack:
            n = stack.pop()
            if n not in seen:
                seen.append(n)
                stack.extend(self.nodes.get(n, {"depends": []})["depends"])
        return sorted(seen)

    def downstream(self, name):
        return sorted(n for n in self.nodes if name in self.upstream(n))

    def sources(self, name):
        return [n for n in self.upstream(name) if not self.nodes.get(n, {"depends": []})["depends"]]

    def layers(self):
        depth = {}

        def p(n):
            if n not in depth:
                dep = self.nodes[n]["depends"] if n in self.nodes else []
                depth[n] = 0 if not dep else 1 + max(p(x) for x in dep)
            return depth[n]
        for n in self.nodes:
            p(n)
        return depth

    def draw(self, file_name, title=None, highlight=None, width=9.5, height=4.2):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import FancyBboxPatch
        import style as S
        S.setup()
        depth = self.layers()
        nc = max(depth.values()) + 1
        by_layer = {}
        for n, k in depth.items():
            by_layer.setdefault(k, []).append(n)
        colors = {"source": S.MUTED, "query": S.BLUE, "table": S.AQUA, "output": S.ORANGE, "script": S.VIOLET}
        fig, ax = plt.subplots(figsize=(width, height))
        ax.axis("off")
        pos = {}
        for k in range(nc):
            names = by_layer.get(k, [])
            for i, n in enumerate(names):
                pos[n] = (k * 3.0, -(i - (len(names) - 1) / 2) * 1.0)
        for n, info in self.nodes.items():
            for d in info["depends"]:
                (x0, y0), (x1, y1) = pos[d], pos[n]
                strong = highlight is not None and n in highlight and d in highlight
                skip = depth[n] - depth[d] > 1
                ax.annotate("", xy=(x1 - 1.25, y1), xytext=(x0 + 1.25, y0), zorder=0,
                            arrowprops=dict(arrowstyle="-|>", color=S.INK if strong else S.AXIS, lw=1.8 if strong else 1.0,
                                            connectionstyle=f"arc3,rad={0.28 if depth[d] > 0 and y0 < y1 else -0.28}" if skip else "arc3,rad=0"))
        for n, (x, y) in pos.items():
            t = self.nodes[n]["type"]
            active = highlight is None or n in highlight
            ax.add_patch(FancyBboxPatch((x - 1.2, y - 0.3), 2.4, 0.6, boxstyle="round,pad=0.02,rounding_size=0.08", fc=colors.get(t, S.MUTED),
                                        ec="none", alpha=1.0 if active else 0.25))
            ax.text(x, y, n, ha="center", va="center", fontsize=7.6 if len(n) <= 20 else 6.6, color="white" if active else S.INK2, weight="bold", zorder=3)
        ax.set_xlim(-1.3, (nc - 1) * 3.0 + 1.3)
        ylo = min(y for _, y in pos.values()) - 0.6
        yhi = max(y for _, y in pos.values()) + 0.6
        ax.set_ylim(ylo, yhi)
        if title:
            ax.set_title(title, loc="left")
        S.save(fig, file_name)


# ------------------------------------------------------------------------------------------------------------------ audit log
def record(path, when, who, action, item, fingerprint=""):
    """appends one JSON line to an audit log (never any change to an existing line: we only append)"""
    line = {"when": when, "who": who, "action": action, "item": item, "fingerprint": fingerprint}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def read_audit(path):
    with open(path, encoding="utf-8") as f:
        return pd.DataFrame([json.loads(l) for l in f])


# ------------------------------------------------------------------------------------------------------------------ replaying a documentation
def replay(doc, folder=None):
    """runs the calculation described in a documentation (a dictionary): reads the source files, checks their fingerprints, applies the filters and the aggregate"""
    d = folder or data_dir()
    res = {"fingerprints_ok": True}
    tables = {}
    for name, info in doc["sources"].items():
        path = os.path.join(d, info["file"])
        if fingerprint_file(path)[:12] != info["fingerprint"]:
            res["fingerprints_ok"] = False
        tables[name] = pd.read_csv(path)
    rows = tables["order_lines"].merge(tables["orders"], on="order_id")
    for col, op, val in doc["filters"]:
        rows = rows[rows.eval(f"{col} {op} {val!r}")]
    res["value"] = round(float(rows[doc["measure"]].sum()), 2)
    res["rows"] = len(rows)
    return res


# ------------------------------------------------------------------------------------------------------------------ metadata entered by hand
# column -> (label, unit, allowed_values, required, missing_code, rule_or_source, sensitivity)
META = {
    "customer_profiles": {
        "customer_id": ("Customer identifier", "", "", "yes", "never empty", "customer key, same as customers.customer_id", "indirect"),
        "age": ("Age on 2025-12-31", "years", "", "yes", "never empty", "2025 - birth year", "personal"),
        "acquisition_channel": ("Channel through which the customer arrived", "", "Shop|Website|Social", "yes", "never empty", "CRM, first order", ""),
        "annual_income": ("Estimated annual household income", "$", "", "no", "empty = not estimated", "external estimation model (see limits)", "personal"),
        "orders_2025": ("Number of orders placed in 2025", "orders", "", "yes", "0 if none", "COUNT of the 2025 orders", ""),
        "spend_2025": ("Total spend in 2025, with tax, after discounts", "$", "", "no", "empty = not computed", "SUM(order_lines.amount) for 2025", ""),
        "avg_satisfaction": ("Average reported satisfaction", "score from 1 to 5", "", "no", "empty = no response", "mean of the survey responses", ""),
        "site_minutes": ("Time spent on the website", "minutes", "", "yes", "never empty", "browsing log, 2025 total", "personal"),
    },
    "customers": {
        "customer_id": ("Customer identifier", "", "", "yes", "never empty", "primary key", "indirect"),
        "signup_date": ("Signup date", "date (yyyy-mm-dd)", "", "yes", "never empty", "CRM", ""),
        "birth_year": ("Birth year", "year", "", "yes", "never empty", "stated at signup", "personal"),
        "city": ("City of residence", "", "", "yes", "never empty", "billing address (City A to City T)", "personal"),
        "acquisition_channel": ("Acquisition channel", "", "Shop|Website|Social", "yes", "never empty", "CRM", ""),
        "loyalty_card": ("Has the loyalty card", "0 = no, 1 = yes", "0|1", "yes", "never empty", "CRM", ""),
        "valid_email": ("The email address has been validated", "0 = no, 1 = yes", "0|1", "yes", "never empty", "reply to the validation message", "indirect"),
        "marketing_consent": ("Accepts marketing messages", "0 = no, 1 = yes", "0|1", "yes", "never empty", "box checked at signup", "personal"),
    },
    "products": {
        "product_id": ("Product identifier", "", "", "yes", "never empty", "primary key", ""),
        "product_name": ("Trade name", "", "", "yes", "never empty", "catalog; NOT unique (see limits)", ""),
        "category": ("Category", "", "Cookware|Home|Décor|Stationery|Garden|Bath", "yes", "never empty", "catalog", ""),
        "selling_price": ("Catalog selling price, with tax", "$", "", "yes", "never empty", "price list in force on 2025-12-31", ""),
        "purchase_cost": ("Unit purchase cost, before tax", "$", "", "yes", "never empty", "latest supplier invoice", "confidential"),
        "supplier": ("Supplier", "", "", "yes", "never empty", "Supplier A to H", ""),
        "launch_date": ("Date added to the catalog", "date (yyyy-mm-dd)", "", "yes", "never empty", "catalog", ""),
    },
    "crm_customers": {
        "crm_id": ("CRM row number", "", "", "yes", "never empty", "entry number: it is NOT a customer identifier", "indirect"),
        "first_name": ("First name", "", "", "yes", "never empty", "typed freely", "personal"),
        "last_name": ("Last name", "", "", "yes", "never empty", "typed freely", "personal"),
        "email": ("Email address", "", "", "no", "empty = unknown", "typed freely", "personal"),
        "phone": ("Phone", "", "", "no", "empty = unknown", "typed freely", "personal"),
        "city": ("City", "", "City A|City B|City C|City D|City E|City F|City G|City H|City I|City J|City K|City L|City M|City N|City O|City P|City Q|City R|City S|City T", "yes", "never empty", "typed freely", "personal"),
        "postal_code": ("Postal code", "5 characters", "", "no", "empty = unknown", "typed freely", "personal"),
        "birth_date": ("Birth date", "date", "", "no", "empty = unknown", "typed freely", "personal"),
        "signup_date": ("Signup date", "date (dd/mm/yyyy)", "", "yes", "never empty", "automatic", ""),
        "marketing_consent": ("Consent to marketing messages", "", "yes|no", "yes", "empty = not filled in", "typed freely", "personal"),
        "entry_source": ("Origin of the row", "", "checkout|website|import", "yes", "never empty", "automatic", ""),
    },
}
META_COLS = ["label", "unit", "allowed_values", "required", "missing_code", "rule_or_source", "sensitivity"]


def full_dictionary(df, dataset):
    """automatic skeleton + metadata entered by hand (the dictionary's type is the observed one: it is checked afterwards)"""
    sk = skeleton(df)[["column", "type", "missing_pct", "example"]]
    meta = pd.DataFrame([(c, *v) for c, v in META[dataset].items()], columns=["column"] + META_COLS)
    out = sk.merge(meta, on="column", how="outer")
    out["order"] = out["column"].map({c: i for i, c in enumerate(df.columns)})
    return out.sort_values("order").drop(columns="order").reset_index(drop=True)


def usd(v, nd=2):
    """formats an amount: $211,433.79"""
    return f"${v:,.{nd}f}"


def number(v, nd=0):
    return f"{v:,.{nd}f}"
