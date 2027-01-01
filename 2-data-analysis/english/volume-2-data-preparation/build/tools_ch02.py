"""Tools of chapter 2 (Series 2, Volume II): read and harmonize the shop's messy sources, then stack them.

The BOOK shows these steps one at a time in small blocks; this module gathers them so that the WORKBOOK (and the sections that start again from a table
already built) do not have to rewrite them. No cleaning step reads the `truth_*` files: the truth only serves to judge
(`load_crm` reads `truth_crm.csv` only to return the true pairs).

    import sys; sys.path.insert(0, "build")
    import tools_ch02 as T
"""
import glob
import io
import os
import re
import unicodedata

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA", "data")
SALES_TAX = 0.20           # fictional sales tax rate, for illustration
PRICE_RISE_2025 = 1.03     # the shop's price rise on January 1, 2025


def NUM(key, val):
    """prints "NUM key value": the numbers quoted in the prose can be checked against these lines"""
    print(f"NUM {key} {val}")


# ------------------------------------------------------------------------------------------------ text
def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s)) if unicodedata.category(c) != "Mn")


def norm_text(s):
    """lowercase, no accents, punctuation replaced with spaces, repeated spaces collapsed"""
    s = strip_accents(s).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9@ ]", " ", s)).strip()


# ------------------------------------------------------------------------------------------------ cash register
REGISTER_NAMES = {"Ticket no.": "ticket", "Ticket": "ticket", "Date": "date", "Time": "time", "Item": "item", "Category": "category",
                  "Qty": "quantity", "Quantity": "quantity", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}


def read_register_file(path):
    """reads one register export, whatever its format (encoding, separator, decimal mark, column names, date format);
    returns (harmonized DataFrame, total displayed at the foot of the file)"""
    raw = open(path, "rb").read()
    try:
        text, enc = raw.decode("utf-8-sig"), "utf-8-sig"
    except UnicodeDecodeError:
        text, enc = raw.decode("cp1252"), "cp1252"
    lines = text.splitlines()
    sep = ";" if lines[3].count(";") > lines[3].count(",") else ","
    dec = "," if sep == ";" else "."
    total = float(lines[-1].split(sep)[-1].replace(dec, "."))
    df = pd.read_csv(io.StringIO("\n".join(lines[3:-1])), sep=sep, dtype=str, keep_default_na=False).rename(columns=REGISTER_NAMES)
    df = df[~df["ticket"].isin(["Ticket no.", "Ticket"])].copy()          # headers repeated on each "page"
    for c in ["unit_price", "amount"] + (["discount_pct"] if "discount_pct" in df else []):
        df[c] = pd.to_numeric(df[c].str.replace(dec, "."), errors="coerce")
    df["quantity"] = df["quantity"].astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y" if len(df["date"].iloc[0]) == 10 else "%d/%m/%y")      # European settings: day first
    df["file"] = os.path.basename(path)
    df["position"] = np.arange(len(df))
    df["order_id"] = df["ticket"].str.lstrip("T").astype(int)
    if "discount_pct" not in df:
        df["discount_pct"] = np.nan
    return df, total


def load_register(folder=None):
    """stacks the 12 files; returns (table, control table with one row per file)"""
    folder = folder or os.path.join(DATA, "register")
    pieces, ctrl = [], []
    for f in sorted(glob.glob(os.path.join(folder, "register_2025-*.csv"))):
        df, total = read_register_file(f)
        pieces.append(df)
        ctrl.append((os.path.basename(f), len(df), total, round(df["amount"].sum(), 2), int(df["amount"].isna().sum())))
    ctrl = pd.DataFrame(ctrl, columns=["file", "lines", "displayed_total", "sum_read", "empty_amounts"])
    ctrl["gap"] = (ctrl["displayed_total"] - ctrl["sum_read"]).round(2)
    return pd.concat(pieces, ignore_index=True), ctrl


# ------------------------------------------------------------------------------------------------ website
def website_amount(text, in_cents):
    s = text.replace("$", "").strip()
    if in_cents:
        return int(s) / 100
    return float(s.replace(" ", "").replace(",", "."))


def read_website(folder=None):
    """returns (raw orders with types, lines) of the website; removes nothing: duplicates, tests and cancellations are flagged by columns"""
    folder = folder or DATA
    so = pd.read_csv(os.path.join(folder, "site_orders.csv"), dtype=str, keep_default_na=False)
    sl = pd.read_csv(os.path.join(folder, "site_lines.csv"))
    so["in_utc"] = so["created_at"].str.endswith("Z")
    so["datetime"] = pd.to_datetime(so["created_at"].str.replace("Z", "", regex=False), format="ISO8601")
    so["email_norm"] = so["customer_email"].str.strip().str.lower()
    so["is_test"] = so["email_norm"] == "test@example.com"
    so["status_norm"] = so["status"].str.lower()
    so["is_duplicate"] = so.duplicated("order_ref", keep="first")
    so["total_num"] = [np.nan if t else website_amount(m, u) for m, u, t in zip(so["total"], so["in_utc"], so["is_test"])]
    so["order_id"] = pd.to_numeric(so["order_ref"].str[4:], errors="coerce")        # "WEB-023473" -> 23473; the test references give NaN
    return so, sl


# ------------------------------------------------------------------------------------------------ product list and sales
def load_products(folder=None):
    p = pd.read_csv(os.path.join(folder or DATA, "products.csv"))
    p["name_norm"] = p["product_name"].map(norm_text)
    p["price_2025"] = (p["selling_price"] * PRICE_RISE_2025).round(2)
    return p


def match_register_products(register, products):
    """finds product_id for the register lines (name + 2025 price; two products carry the same name);
    returns register with product_id (NaN if ambiguous), ambiguous_product, purchase_cost (mean of the candidates if ambiguous)"""
    c = register.reset_index(drop=True).copy()
    c["name_norm"] = c["item"].map(norm_text)
    cand = c[["name_norm", "unit_price"]].reset_index().merge(products[["product_id", "name_norm", "price_2025", "purchase_cost"]], on="name_norm")
    cand = cand[(cand["unit_price"] - cand["price_2025"]).abs() < 0.011]
    g = cand.groupby("index").agg(n=("product_id", "size"), product_id=("product_id", "first"), purchase_cost=("purchase_cost", "mean"))
    c["product_id"] = g["product_id"].where(g["n"] == 1)
    c["ambiguous_product"] = (g["n"] > 1).reindex(c.index, fill_value=False)
    c["purchase_cost"] = g["purchase_cost"].reindex(c.index)
    return c


def sales_2025(folder=None):
    """the 2025 sales table (register + website) in the common schema, as the chapter builds it step by step;
    returns (sales, register control table)"""
    products = load_products(folder)
    register, ctrl = load_register(os.path.join(folder, "register") if folder else None)
    register = match_register_products(register, products)
    register["empty_amount"] = register["amount"].isna()
    discount = register["discount_pct"].fillna(0)
    register["corrected_amount"] = register["amount"].fillna((register["quantity"] * register["unit_price"] * (1 - discount / 100)).round(2))
    register["same_as_previous"] = register.duplicated(["ticket", "date", "time", "item", "category", "quantity", "unit_price", "amount"])
    name_ref = products.drop_duplicates("name_norm").set_index("name_norm")[["product_name", "category"]]
    s_register = register.drop(columns=["category"]).join(name_ref, on="name_norm")
    s_register = s_register.assign(source="register", channel="Shop", amount=s_register["corrected_amount"], rebuilt_amount=s_register["empty_amount"])
    orders, lines = read_website(folder)
    ok = orders[~orders["is_test"] & ~orders["is_duplicate"] & (orders["status_norm"] != "cancelled")]
    ls = lines.merge(ok[["order_ref", "order_id", "datetime"]], on="order_ref", validate="m:1")
    ls["order_id"] = ls["order_id"].astype(int)
    ls = ls.assign(product_id=ls["sku"].str[1:].astype(int), quantity=ls["qty"])                # unit_price and discount_pct already have their final names
    ls["amount"] = (ls["quantity"] * ls["unit_price"] * (1 - ls["discount_pct"] / 100)).round(2)
    s_website = ls.merge(products[["product_id", "product_name", "category", "purchase_cost"]], on="product_id", validate="m:1")
    s_website = s_website.assign(source="website", channel="Website", date=s_website["datetime"].dt.normalize(), rebuilt_amount=False, same_as_previous=False)
    cols = ["source", "channel", "order_id", "date", "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "amount",
            "purchase_cost", "rebuilt_amount", "same_as_previous"]
    sales = pd.concat([s_register[cols], s_website[cols]], ignore_index=True)
    sales["margin_before_tax"] = sales["amount"] / (1 + SALES_TAX) - sales["quantity"] * sales["purchase_cost"]
    return sales, ctrl


# ------------------------------------------------------------------------------------------------ CRM and catalog (section 2.5)
AR_LETTERS = "أبتثجحخدذرزسشصضطظعغف"


def city_key(s):
    """city key: "المدينة أ" -> "city a"; "Cty A." -> "city a" """
    s = s.strip()
    if s.startswith("المدينة"):
        return "city " + chr(97 + AR_LETTERS.index(s.split()[-1]))
    return re.sub(r"^cty", "city", norm_text(s))


def load_crm(folder=None):
    """the CRM without the test rows, with normalized fields; returns (crm, true pairs according to truth_crm.csv)"""
    import itertools
    import ftfy
    folder = folder or DATA
    crm = pd.read_csv(os.path.join(folder, "crm_customers.csv"), dtype=str, keep_default_na=False)
    crm = crm[crm["email"] != "test@example.com"].copy()
    crm["crm_id"] = crm["crm_id"].astype(int)
    crm["email_norm"] = crm["email"].str.strip().str.lower().replace("", np.nan)
    crm["phone_norm"] = crm["phone"].str.replace(r"\D", "", regex=True).str[-9:]
    crm["full_name"] = (crm["first_name"] + " " + crm["last_name"]).map(lambda s: norm_text(ftfy.fix_text(s)))
    crm["sorted_name"] = crm["full_name"].str.split().map(lambda t: " ".join(sorted(t)))
    crm["city_norm"] = crm["city"].map(city_key)
    crm["birth_year"] = pd.to_numeric(crm["birth_date"].str.extract(r"(\d{4})")[0]).where(lambda a: a.between(1920, 2010))
    truth = pd.read_csv(os.path.join(folder, "truth_crm.csv"))
    groups = crm.merge(truth[["crm_id", "customer_id"]], on="crm_id").groupby("customer_id")["crm_id"].apply(sorted)
    true_pairs = {p for g in groups for p in itertools.combinations(g, 2)}
    return crm, true_pairs


def pairs(df, keys, max_size=100):
    """all the pairs of rows that share the same key value (groups of `max_size` rows or more are ignored: too large to be a useful block)"""
    import itertools
    out = set()
    for _, g in df.dropna(subset=keys).groupby(keys)["crm_id"]:
        ids = sorted(g)
        if 1 < len(ids) < max_size:
            out.update(itertools.combinations(ids, 2))
    return out


def judge(found, true_pairs):
    ok = len(found & true_pairs)
    return {"pairs": len(found), "precision": round(ok / max(1, len(found)), 3), "recall": round(ok / len(true_pairs), 3)}


def score_pairs(crm, block, true_pairs=None):
    """similarity score (name 60%, local part of the email 40%; name alone x 0.9 if an email is missing) for each pair of the block"""
    from rapidfuzz import fuzz
    rec = crm.set_index("crm_id")[["sorted_name", "email_norm"]].to_dict("index")
    local = lambda m: m.split("@")[0] if isinstance(m, str) else None
    rows = []
    for a, b in sorted(block):
        name = fuzz.token_set_ratio(rec[a]["sorted_name"], rec[b]["sorted_name"])
        lx, ly = local(rec[a]["email_norm"]), local(rec[b]["email_norm"])
        if lx is None or ly is None:
            rows.append((a, b, name, np.nan, 0.9 * name))
        else:
            email = fuzz.ratio(lx, ly)
            rows.append((a, b, name, email, 0.6 * name + 0.4 * email))
    S = pd.DataFrame(rows, columns=["a", "b", "name", "email", "score"])
    if true_pairs is not None:
        S["is_true"] = [(a, b) in true_pairs for a, b in zip(S["a"], S["b"])]
    return S


def match_catalog(name_threshold=70, price_threshold=0.035, folder=None):
    """links the supplier's catalog to the products (similar name within the same family, penalized by the gap in purchase price);
    returns one row per supplier code: product chosen, similarity, price gap, decision, product chosen by the name alone"""
    from rapidfuzz import fuzz
    folder = folder or DATA
    cat = pd.read_csv(os.path.join(folder, "supplier_catalog.csv"))
    products = pd.read_csv(os.path.join(folder, "products.csv"))
    cat["key"] = cat["description"].map(norm_text); cat["fam"] = cat["family"].map(norm_text)
    products["name_key"] = products["product_name"].map(norm_text); products["fam"] = products["category"].map(norm_text)
    res = []
    for r in cat.itertuples():
        cand = products[products["fam"] == r.fam]
        name = cand["name_key"].map(lambda x: max(fuzz.token_sort_ratio(r.key, x), fuzz.ratio(r.key, x)))
        gap = (r.purchase_price_before_tax / cand["purchase_cost"] - 1).abs()
        i = (name - 100 * gap).idxmax()
        res.append((r.supplier_code, cand.loc[i, "product_id"], name[i], gap[i], cand.loc[name.idxmax(), "product_id"]))
    R = pd.DataFrame(res, columns=["supplier_code", "product_id", "similarity", "price_gap", "id_name_only"])
    R["accepted"] = (R["similarity"] >= name_threshold) & (R["price_gap"] <= price_threshold)
    return R
