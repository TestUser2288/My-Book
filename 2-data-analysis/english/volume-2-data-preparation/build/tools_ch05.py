"""Tools for chapter 5 (data privacy and anonymization), shared by the book (hidden blocks) and the workbook.

Contents: loading the files, hashing and keyed hashing, dictionary attack, the "table to share" (customers + profile), generalization
(city → region, year → ten-year band), group sizes and k-anonymity statistics, suppression to reach k, Laplace noise.
Everything is deterministic (fixed seeds). The data are simulated; people's names are invented.
"""
import hashlib
import hmac
import os
import unicodedata

import numpy as np
import pandas as pd

D = os.environ.get("DATA") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DOMAINS = ["example.org", "courier.test", "mail.example"]
YES = ["yes", "Yes", "YES", "Y", "1", "TRUE"]


def load():
    """dictionary of the tables used in the chapter"""
    t = {}
    t["customers"] = pd.read_csv(os.path.join(D, "customers.csv"))
    t["profile"] = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
    t["crm"] = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype={"phone": str, "postal_code": str, "birth_date": str})
    t["tcrm"] = pd.read_csv(os.path.join(D, "truth_crm.csv"))
    t["ident"] = pd.read_csv(os.path.join(D, "truth_identities.csv"))
    t["orders"] = pd.read_csv(os.path.join(D, "orders.csv"))
    t["lines"] = pd.read_csv(os.path.join(D, "order_lines.csv"))
    return t


def sha256(text):
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


def hmac256(text, key):
    return hmac.new(key, str(text).encode("utf-8"), hashlib.sha256).hexdigest()


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def directory(ident):
    """dictionary {hash: email} of every email of the form first.last@domain that can be built from a directory of names"""
    d = {}
    for f, l in zip(ident["first_name"], ident["last_name"]):
        for dom in DOMAINS:
            e = f"{strip_accents(f).lower()}.{strip_accents(l).lower()}@{dom}"
            d[sha256(e)] = e
    return d


def region(v):
    """groups the twenty cities (A to T) into four regions of five cities"""
    return f"Region {(ord(v[-1]) - 65) // 5 + 1}"


def table_to_share(t):
    """table we would like to hand to a service provider: quasi-identifiers and measures (income, spending, satisfaction), without names or emails"""
    x = t["customers"][["customer_id", "city", "birth_year", "acquisition_channel", "loyalty_card"]].merge(
        t["profile"][["customer_id", "annual_income", "spend_2025", "avg_satisfaction"]], on="customer_id")
    x["age"] = 2025 - x["birth_year"]
    return x


def generalize(x):
    y = x.copy()
    y["region"] = y["city"].map(region)
    y["band"] = pd.cut(y["birth_year"], range(1935, 2025, 10), right=False).astype(str).str.replace(r"\[(\d+), (\d+)\)", lambda m: f"{m.group(1)}-{int(m.group(2)) - 1}", regex=True)
    return y


def group_sizes(x, cols):
    """for each row, the number of rows that share the same values of `cols`"""
    return x.groupby(cols)[cols[0]].transform("size")


def k_stats(x, cols, k=5):
    """groups, smallest group, unique customers, customers in a group of fewer than k"""
    n = group_sizes(x, cols)
    return {"groups": int(x.groupby(cols).ngroups), "k_min": int(n.min()), "unique": int((n == 1).sum()), "below_k": int((n < k).sum())}


def laplace_noise(count, eps, rng, n=1):
    """count + Laplace noise of scale 1/eps (sensitivity 1: one person changes a count by at most 1)"""
    return count + rng.laplace(0.0, 1.0 / eps, n)


QI_OUT = ["region", "band", "acquisition_channel", "loyalty_card"]


def prepare_outgoing(x, key, k=5):
    """file to hand to a service provider: identifier replaced with a keyed pseudonym, quasi-identifiers generalized, income rounded to the thousand,
    rows of groups of fewer than k people suppressed, rows sorted by value (the original order follows the customer numbers: it would give people away).
    Returns (file, number of suppressed rows)."""
    g = generalize(x)
    g["pseudonym"] = ["c_" + hmac256(i, key)[:10] for i in g["customer_id"]]
    g["rounded_income"] = (g["annual_income"] / 1000).round() * 1000
    keep = group_sizes(g, QI_OUT) >= k
    out = g.loc[keep, ["pseudonym", "region", "band", "acquisition_channel", "loyalty_card", "rounded_income", "avg_satisfaction"]]
    out = out.sort_values(QI_OUT + ["rounded_income", "avg_satisfaction", "pseudonym"]).reset_index(drop=True)
    return out, int((~keep).sum())


PATTERNS = {"email": r"[^@\s]+@[^@\s]+\.[a-z]{2,}", "phone": r"^\+?(?:\d[\s().-]?){9,}$"}
SUSPECT_NAMES = ("name", "mail", "phone", "address", "birth_date", "customer_id", "crm_id")


def check_before_sending(df, quasi_identifiers, k=5):
    """a few automatic checks before sending a file: columns whose name or content suggests a direct identifier,
    the file's k for the quasi-identifiers, number of unique rows. Does not replace a review by a person."""
    suspects = []
    for c in df.columns:
        if any(m in c.lower() for m in SUSPECT_NAMES):
            suspects.append(c); continue
        if df[c].dtype == object or str(df[c].dtype).startswith("str"):
            sample = df[c].dropna().astype(str).head(200)
            if len(sample) and any(sample.str.contains(p, regex=True).mean() > 0.5 for p in PATTERNS.values()):
                suspects.append(c)
    s = k_stats(df, quasi_identifiers, k)
    return {"suspect_columns": suspects, "k_min": s["k_min"], "unique": s["unique"], "rows_below_k": s["below_k"], "ok": (not suspects) and s["k_min"] >= k}
