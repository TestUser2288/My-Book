#!/usr/bin/env python3
"""SIMULATED data for Series 2 (Data Analyst), Volume II "Data Preparation": fixed seeds, everything is fictional.

Same world as Volume I (the shop: `shop_data_a1.py`, copied here unchanged), turned into **messy sources**, together with the
**truth** (files `truth_*.csv`) that lets us judge a cleaning. People's names are **invented** (syllables), with no particular origin.
The data equal those of the French edition value by value; only the labels are translated.

Usage: python build/messy_data_a2.py -> writes data/ (about 10 s).

BUILT-IN TRUTH
==============
crm_customers.csv (7,140 rows for 6,000 customers, 140 test rows included): the shop's CRM; 900 customers appear twice and 50 appear 3 times ("fuzzy" duplicates: case,
    spaces, typos, first name cut to an initial, first and last names swapped, different or missing email); 2% of test rows; phone numbers in 5 layouts; postal codes that lost their
    leading zero (3%) or are missing (6%); birth dates in 4 formats (dd/mm/yyyy, yyyy-mm-dd, "12 March 1985", mm/dd/yyyy for 15% of the rows), about 1% of them impossible
    (31/02, year 1900 or 2030); city written in 6 ways ("City A", "CITY A", "city a", "Cty A" (typo), "City A.", and in Arabic for 3%); consent written in 7 ways;
    about 3% of last names in "mojibake" (UTF-8 read as cp1252). The CRM was set up with European settings: day first. Truth: `truth_crm.csv` (crm_id -> customer_id, duplicate flag, defects injected).
site_orders.csv / site_lines.csv (orders of the Website channel in 2025, about 6,000): export of the web platform; 2% of orders in double (export retried), 1% of test orders
    (email `test@example.com`), 3% cancelled, status written in 3 ways, amounts as text ("45,90 $", "45.90", "1 245,00": the platform's export has European settings), dates without a time zone
    until September 14, 2025, then in UTC (`Z`) from September 15, and from September 15 on `total` is **in cents** (the platform changed the unit without notice). Truth: `truth_site.csv`.
register/register_2025-MM.csv (12 files, Shop channel, about 12,700 lines): the layout drifts. January-June: `cp1252`, `;`, decimal comma, header "Qty", dates dd/mm/yyyy; July-September:
    UTF-8 with BOM, header "Quantity", dates dd/mm/yy; October-December: separator `,`, decimal point, quoted fields, an extra column "Discount (%)"; 3 title lines, repeated headers,
    a total line, about 3% of empty amounts, 0.5% of lines in double (scanned twice). Truth: `truth_register.csv`.
supplier_catalog.csv (118 rows): a supplier's catalog; codes `F-xxxx`, descriptions rewritten (case, accents, abbreviations, word order, 5% in French), purchase price before tax = purchase cost +/- 3%,
    12 of the shop's products missing, 10 products that the shop does not sell; NB: 60 product names of the shop are each carried by TWO products with different prices (see Volume I). Truth: `truth_products.csv`.
stock_spreadsheet.xlsx: monthly stock for 2025 typed into a spreadsheet "by hand" (titles, merged cells for the categories, subtotals, months in columns, "ND" for "no data", "—", "out", numbers stored as text with a space).
    Truth: `truth_stock.csv` (product_id, month, stock).
customer_profiles.csv / customer_profiles_truth.csv (6,000 customers): age, estimated annual income, orders and spending in 2025, average satisfaction, minutes on the website. Missing values:
    `spend_2025` MCAR (5% at random); `annual_income` MAR (35% missing before age 30, 12% after, plus 10 points for the Social channel); `avg_satisfaction` MNAR (the lower the true
    satisfaction, the more often it is missing: 40% missing when it is 2.5 or less, 8% above). The complete truth is in `customer_profiles_truth.csv`.
entered_amounts.csv / truth_amounts.csv (6,000 order lines, 2023-2024): amounts with about 1.5% of injected anomalies: decimal point shifted (x10, x100), sign flipped, zero, placeholder 9999. Truth: type of anomaly and real amount.
"""
import os
import re
import unicodedata
import numpy as np
import pandas as pd

import shop_data_a1 as A1

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
AR_LETTERS = ["أ", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش", "ص", "ض", "ط", "ظ", "ع", "غ", "ف"]
SYL1 = ["Mi", "Ta", "Lo", "Ka", "Ve", "Na", "So", "Ri", "Du", "Ba", "Fe", "Ju", "Ma", "Pi", "Zo", "El", "Or", "Ar", "Yu", "Se"]
SYL2 = ["rel", "vin", "dar", "lon", "sen", "tel", "mar", "nor", "val", "bor", "ken", "ris", "dan", "sol", "ven", "tar", "mon", "lis", "gar", "nel"]
SYL3 = ["a", "o", "e", "i", "u", "ia", "ea", "an", "in", "el"]
LAST1 = ["Dor", "Kel", "Mon", "Tar", "Val", "Bren", "Sor", "Lan", "Per", "Gal", "Hav", "Ros", "Tor", "Wen", "Fal", "Cor", "Nev", "Ost", "Rav", "Dun"]
LAST2 = ["vane", "mar", "tier", "lin", "gren", "dis", "ver", "sac", "ner", "mont", "lais", "bert", "net", "rand", "sen", "bel", "dal", "mer", "voir", "kan"]


def _strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def identities(cus, seed=7001):
    rng = np.random.default_rng(seed)
    n = len(cus)
    first = [SYL1[rng.integers(20)] + SYL2[rng.integers(20)] + SYL3[rng.integers(10)] for _ in range(n)]
    last = [LAST1[rng.integers(20)] + LAST2[rng.integers(20)] for _ in range(n)]
    cities = sorted(cus["city"].unique())
    postal = {v: f"{(i * 4 + 1) :02d}{rng.integers(100, 999)}" for i, v in enumerate(cities)}   # 5 digits, some start with 0
    postal_cus = [postal[v] for v in cus["city"]]
    phone = [f"0{rng.integers(1, 9)}{rng.integers(10000000, 99999999)}" for _ in range(n)]
    birth = []
    for a in cus["birth_year"].values:
        d = pd.Timestamp(int(a), 1, 1) + pd.Timedelta(days=int(rng.integers(0, 365)))
        birth.append(d)
    ident = pd.DataFrame({"customer_id": cus["customer_id"].values, "first_name": first, "last_name": last, "city": cus["city"].values,
                          "postal_code": postal_cus, "phone": phone, "birth_date": birth})
    base = (ident["first_name"].map(_strip_accents).str.lower() + "." + ident["last_name"].map(_strip_accents).str.lower())
    domain = rng.choice(["example.org", "courier.test", "mail.example"], n, p=[0.5, 0.3, 0.2])
    number = rng.integers(1, 99, n)
    ident["email"] = [f"{b}{x if (i % 7 == 0) else ''}@{d}" for i, (b, d, x) in enumerate(zip(base, domain, number))]
    return ident


def _typo(s, rng):
    if len(s) < 4:
        return s
    i = int(rng.integers(1, len(s) - 1))
    k = rng.integers(0, 3)
    if k == 0:
        return s[:i] + s[i + 1:]                  # letter dropped
    if k == 1:
        return s[:i] + s[i] + s[i:]               # letter doubled
    return s[:i - 1] + s[i] + s[i - 1] + s[i + 1:]  # letters swapped


def _mojibake(s):
    try:
        return s.encode("utf-8").decode("cp1252", errors="replace")
    except Exception:
        return s


def _city_variant(v, rng, idx):
    letter = v[-1]
    k = rng.random()
    if k < 0.60:
        return v
    if k < 0.74:
        return v.upper()
    if k < 0.84:
        return v.lower()
    if k < 0.90:
        return "Cty " + letter
    if k < 0.97:
        return v + "."
    return "المدينة " + AR_LETTERS[idx]


def crm(cus, ident, seed=7002):
    rng = np.random.default_rng(seed)
    cities = sorted(cus["city"].unique())
    idx_c = {v: i for i, v in enumerate(cities)}
    n = len(ident)
    nb = np.ones(n, int)
    dup1 = rng.choice(n, 950, replace=False)
    nb[dup1] = 2
    nb[dup1[:50]] = 3
    rows, truth = [], []
    k = 1
    ins = cus.set_index("customer_id")["signup_date"]
    for i in range(n):
        r = ident.iloc[i]
        for c in range(nb[i]):
            first, last = r["first_name"], r["last_name"]
            email, phone, city, postal, dn = r["email"], r["phone"], r["city"], r["postal_code"], r["birth_date"]
            defects = []
            if c > 0:                               # duplicate row: degrade it
                m = rng.random()
                if m < 0.25:
                    last, first = last.upper(), first.upper(); defects.append("case")
                elif m < 0.45:
                    last, first = _strip_accents(last), _strip_accents(first); defects.append("same_name")
                elif m < 0.65:
                    last = _typo(last, rng); defects.append("typo")
                elif m < 0.80:
                    first = first[0] + "."; defects.append("initial")
                elif m < 0.90:
                    first, last = last, first; defects.append("swapped")
                else:
                    first = " " + first + "  "; defects.append("spaces")
                m2 = rng.random()
                if m2 < 0.25:
                    email = None; defects.append("email_missing")
                elif m2 < 0.5:
                    email = email.upper(); defects.append("email_uppercase")
                elif m2 < 0.6:
                    email = email.replace("@", "@@") if rng.random() < 0.5 else email.replace(".", "..", 1); defects.append("email_invalid")
            # phone
            f = rng.integers(0, 5)
            if phone is not None:
                d = phone
                phone = [d, f"{d[:2]} {d[2:4]} {d[4:6]} {d[6:8]} {d[8:]}" if len(d) >= 10 else d, f"{d[:2]}.{d[2:4]}.{d[4:6]}.{d[6:8]}.{d[8:]}" if len(d) >= 10 else d,
                       f"+99 {d[1:2]} {d[2:4]} {d[4:6]} {d[6:8]} {d[8:]}" if len(d) >= 10 else d, f"({d[:1]}){d[1:2]} {d[2:]}"][f]
            # postal code
            u = rng.random()
            if u < 0.06:
                postal = None; defects.append("postal_missing")
            elif u < 0.15 and str(postal).startswith("0"):
                postal = str(int(postal)); defects.append("postal_zero_lost")
            # city
            v2 = _city_variant(city, rng, idx_c[city])
            if v2 != city:
                defects.append("city_variant")
            # birth date
            u = rng.random()
            if u < 0.01:
                dnt = rng.choice(["31/02/1980", "00/00/0000", "15/13/1990", "01/01/1900", "01/01/2030"]); defects.append("birth_impossible")
            else:
                fmt = rng.choice(["dmy", "iso", "text", "mdy"], p=[0.5, 0.25, 0.1, 0.15])
                dnt = {"dmy": dn.strftime("%d/%m/%Y"), "iso": dn.strftime("%Y-%m-%d"), "text": f"{dn.day} {MONTHS[dn.month - 1]} {dn.year}", "mdy": dn.strftime("%m/%d/%Y")}[fmt]
                if fmt == "mdy":
                    defects.append("birth_us_format")
            consent = rng.choice(["yes", "Yes", "YES", "Y", "1", "TRUE", ""], p=[0.35, 0.1, 0.05, 0.05, 0.1, 0.05, 0.3])
            if rng.random() < 0.03:
                last = _mojibake(last + "é"); defects.append("mojibake")
            rows.append((k, first, last, email, phone, v2, postal, dnt, ins.loc[r["customer_id"]].strftime("%d/%m/%Y"), consent,
                           rng.choice(["checkout", "website", "import"], p=[0.5, 0.4, 0.1])))
            truth.append((k, int(r["customer_id"]), int(c > 0), ";".join(defects)))
            k += 1
    df = pd.DataFrame(rows, columns=["crm_id", "first_name", "last_name", "email", "phone", "city", "postal_code", "birth_date", "signup_date", "marketing_consent", "entry_source"])
    # test rows
    test = pd.DataFrame({"crm_id": np.arange(len(df) + 1, len(df) + 1 + 140), "first_name": "Test", "last_name": "TEST", "email": "test@example.com", "phone": "0000000000",
                         "city": "City A", "postal_code": "01000", "birth_date": "01/01/2000", "signup_date": "01/06/2025", "marketing_consent": "no", "entry_source": "website"})
    ver_t = pd.DataFrame({"crm_id": test["crm_id"], "customer_id": -1, "is_duplicate": 0, "defects": "test"})
    df = pd.concat([df, test], ignore_index=True).sample(frac=1, random_state=3).reset_index(drop=True)
    vdf = pd.concat([pd.DataFrame(truth, columns=["crm_id", "customer_id", "is_duplicate", "defects"]), ver_t], ignore_index=True)
    return df, vdf


def site(orders_df, rows, ident, seed=7003):
    rng = np.random.default_rng(seed)
    c = orders_df[(orders_df["channel"] == "Website") & (orders_df["order_date"] >= "2025-01-01")].copy()
    amount = rows.groupby("order_id")["amount"].sum().round(2)
    c["total"] = c["order_id"].map(amount)
    ident_i = ident.set_index("customer_id")
    n = len(c)
    ref = [f"WEB-{i:06d}" for i in c["order_id"].values]
    dates = pd.to_datetime(c["order_date"] + " " + c["order_time"])
    after = dates >= pd.Timestamp("2025-09-15")
    created = np.where(after, dates.dt.strftime("%Y-%m-%dT%H:%M:%SZ"), dates.dt.strftime("%Y-%m-%d %H:%M:%S"))
    status = rng.choice(["paid", "PAID", "Paid"], n, p=[0.6, 0.25, 0.15]).astype(object)
    defect = np.array([""] * n, dtype=object)
    cancelled = rng.random(n) < 0.03
    status[cancelled] = "cancelled"; defect[cancelled] = "cancelled"
    total_txt = np.empty(n, dtype=object)
    for i, (t, ap) in enumerate(zip(c["total"].values, after.values)):
        if ap:
            total_txt[i] = str(int(round(t * 100)))
        else:
            m = rng.random()
            total_txt[i] = (f"{t:,.2f}".replace(",", " ").replace(".", ",") + " $") if m < 0.4 else (f"{t:.2f}" if m < 0.8 else f"{t:,.2f}".replace(",", " ").replace(".", ","))
    email = [ident_i.loc[x, "email"] for x in c["customer_id"].values]
    email = [e.upper() if rng.random() < 0.1 else (" " + e if rng.random() < 0.03 else e) for e in email]
    last = [f"{ident_i.loc[x, 'first_name']} {ident_i.loc[x, 'last_name']}" for x in c["customer_id"].values]
    out = pd.DataFrame({"order_ref": ref, "created_at": created, "status": status, "customer_email": email, "customer_name": last,
                        "total": total_txt, "currency": rng.choice(["USD", "usd", "$"], n, p=[0.8, 0.1, 0.1]), "promo_code": c["promo_code"].replace("", np.nan).values,
                        "shipping_mode": c["delivery_mode"].values})
    ver = pd.DataFrame({"order_ref": ref, "order_id": c["order_id"].values, "customer_id": c["customer_id"].values, "true_total": c["total"].values, "defect": defect})
    # test orders
    nt = int(0.01 * n)
    tst = out.sample(nt, random_state=5).copy()
    tst["order_ref"] = [f"WEB-T{i:04d}" for i in range(nt)]
    tst["customer_email"] = "test@example.com"; tst["customer_name"] = "Test Test"; tst["total"] = "1,00"
    vt = pd.DataFrame({"order_ref": tst["order_ref"], "order_id": -1, "customer_id": -1, "true_total": 0.0, "defect": "test"})
    # export duplicates
    nd = int(0.02 * n)
    dup = out.sample(nd, random_state=6).copy()
    vd = ver[ver["order_ref"].isin(dup["order_ref"])].copy(); vd["defect"] = "export_duplicate"
    out = pd.concat([out, tst, dup], ignore_index=True).sort_values("created_at", kind="stable").reset_index(drop=True)
    ver = pd.concat([ver, vt, vd], ignore_index=True)
    # lines
    lg = rows[rows["order_id"].isin(c["order_id"])].merge(c[["order_id"]], on="order_id")
    prod = lg["product_id"].map(lambda p: f"P{p:03d}")
    lout = pd.DataFrame({"order_ref": [f"WEB-{i:06d}" for i in lg["order_id"].values], "sku": prod, "qty": lg["quantity"].values, "unit_price": lg["unit_price"].values,
                         "discount_pct": lg["discount_pct"].values})
    return out, lout, ver


def _headers(month):
    if month <= 6:
        return ["Ticket no.", "Date", "Time", "Item", "Category", "Qty", "Unit price", "Amount"]
    if month <= 9:
        return ["Ticket no.", "Date", "Time", "Item", "Category", "Quantity", "Unit price", "Amount"]
    return ["Ticket", "Date", "Time", "Item", "Category", "Qty", "Unit price", "Discount (%)", "Amount"]


def register(orders_df, rows, products_df, folder, seed=7004):
    rng = np.random.default_rng(seed)
    c = orders_df[(orders_df["channel"] == "Shop") & (orders_df["order_date"] >= "2025-01-01")]
    l = rows[rows["order_id"].isin(c["order_id"])].merge(c[["order_id", "order_date", "order_time"]], on="order_id").merge(
        products_df[["product_id", "product_name", "category"]], on="product_id").sort_values(["order_date", "order_time", "line_id"])
    os.makedirs(os.path.join(folder, "register"), exist_ok=True)
    ver = []
    for month in range(1, 13):
        m = l[l["order_date"].str[5:7] == f"{month:02d}"]
        dec = "," if month <= 9 else "."
        sep = ";" if month <= 9 else ","
        fmt = lambda x: f"{x:.2f}".replace(".", dec)
        enc = "cp1252" if month <= 6 else "utf-8-sig"
        text_lines = [f"Register export - Shop{sep * (len(_headers(month)) - 1)}", f"Period: month {month:02d} of 2025{sep * (len(_headers(month)) - 1)}", sep * (len(_headers(month)) - 1)]
        head = _headers(month)
        text_lines.append(sep.join(head))
        k = 0
        for r in m.itertuples():
            d = pd.Timestamp(r.order_date)
            ds = d.strftime("%d/%m/%Y") if month <= 6 else (d.strftime("%d/%m/%y") if month <= 9 else d.strftime("%d/%m/%Y"))
            art = r.product_name if rng.random() > 0.05 else r.product_name.upper()
            amount = fmt(r.amount) if rng.random() > 0.03 else ""
            row = [f"T{r.order_id}", ds, r.order_time, art, r.category, str(r.quantity), fmt(r.unit_price)]
            if month >= 10:
                row.append(str(r.discount_pct))
            row.append(amount)
            rep = 2 if rng.random() < 0.005 else 1
            for j in range(rep):
                txt = sep.join(f'"{x}"' if (month >= 10 and x) else x for x in row)
                text_lines.append(txt)
                k += 1
                ver.append((f"register_2025-{month:02d}.csv", len(text_lines), int(r.line_id), int(j > 0)))
                if k % 60 == 0:
                    text_lines.append(sep.join(head))
        text_lines.append(sep * (len(head) - 2) + f"Total{sep}{fmt(m['amount'].sum())}")
        with open(os.path.join(folder, "register", f"register_2025-{month:02d}.csv"), "w", encoding=enc, newline="") as f:
            f.write("\n".join(text_lines) + "\n")
    return pd.DataFrame(ver, columns=["file", "file_line_number", "line_id", "is_duplicate"])


def catalog(products_df, seed=7005):
    rng = np.random.default_rng(seed)
    p = products_df.copy()
    missing = set(rng.choice(p["product_id"].values, 12, replace=False))
    abbr = {"Saucepan": "Saucep.", "Pendant": "Pend.", "Planter": "Plant.", "Tealight": "Tealt.", "Taper": "Tpr", "Binder": "Bindr"}
    fr = {"Bowl": "Bol", "Throw": "Plaid", "Vase": "Vase", "Frame": "Cadre", "Notepad": "Carnet"}
    rows, ver = [], []
    k = 1
    for r in p.itertuples():
        if r.product_id in missing:
            continue
        words = r.product_name.split()
        m = rng.random()
        if m < 0.30:
            des = r.product_name.upper()
        elif m < 0.50:
            des = _strip_accents(r.product_name)
        elif m < 0.65 and not r.product_name.startswith(("Candle scented", "Placemat")):   # same rows as in the French edition
            des = f"{words[-1]} {' '.join(words[:-1])}"
        elif m < 0.80:
            des = abbr.get(words[0], words[0][:5] + ".") + " " + " ".join(words[1:])
        elif m < 0.85:
            des = fr.get(words[0], words[0]) + " " + " ".join(words[1:])
        else:
            des = r.product_name
        if rng.random() < 0.15:
            des = " " + des + " "
        price = round(r.purchase_cost * rng.uniform(0.97, 1.03), 2)
        rows.append((f"F-{1000 + k * 7}", des, r.category.upper() if rng.random() < 0.3 else r.category, price, r.supplier))
        ver.append((f"F-{1000 + k * 7}", int(r.product_id)))
        k += 1
    for j in range(10):
        rows.append((f"F-{1000 + k * 7}", f"New item {j + 1} {rng.choice(['Matte', 'Glossy', 'XL'])}", "Home", round(float(rng.uniform(3, 40)), 2), f"Supplier {chr(65 + j % 8)}"))
        ver.append((f"F-{1000 + k * 7}", -1))
        k += 1
    df = pd.DataFrame(rows, columns=["supplier_code", "description", "family", "purchase_price_before_tax", "supplier"]).sample(frac=1, random_state=9).reset_index(drop=True)
    return df, pd.DataFrame(ver, columns=["supplier_code", "product_id"])


def stock(products_df, path, seed=7006):
    import xlsxwriter
    rng = np.random.default_rng(seed)
    cats = list(products_df["category"].unique())
    wb = xlsxwriter.Workbook(path)
    ws = wb.add_worksheet("Stock 2025")
    fm = wb.add_format({"bold": True, "align": "center", "bg_color": "#DDEBF7", "border": 1})
    ft = wb.add_format({"bold": True, "font_size": 14})
    fc = wb.add_format({"bold": True, "bg_color": "#F2F2F2"})
    ws.write(0, 0, "Month-end stock - shop", ft)
    ws.write(1, 0, "Typed by hand: please do not change without telling us")
    ws.write(3, 0, "Ref.", fm); ws.write(3, 1, "Description", fm)
    for j, m in enumerate(MONTHS):
        ws.write(3, 2 + j, m[:3] + ".", fm)
    r = 4
    ver = []
    for cat in cats:
        ws.merge_range(r, 0, r, 13, cat.upper(), fc); r += 1
        sub = products_df[products_df["category"] == cat]
        first_row = r
        for p in sub.itertuples():
            ws.write(r, 0, f"P{p.product_id:03d}"); ws.write(r, 1, p.product_name)
            s = int(rng.integers(5, 120))
            for j in range(12):
                s = max(0, s + int(rng.integers(-15, 12)))
                x = rng.random()
                if x < 0.03:
                    ws.write(r, 2 + j, "ND"); ver.append((int(p.product_id), j + 1, np.nan))
                elif x < 0.05:
                    ws.write(r, 2 + j, "—"); ver.append((int(p.product_id), j + 1, np.nan))
                elif s == 0 or x < 0.07:
                    ws.write(r, 2 + j, "out"); ver.append((int(p.product_id), j + 1, 0))
                elif x < 0.17:
                    ws.write(r, 2 + j, f"{s:,}".replace(",", " ") if s >= 1000 else (str(s) + " ")); ver.append((int(p.product_id), j + 1, s))
                else:
                    ws.write_number(r, 2 + j, s); ver.append((int(p.product_id), j + 1, s))
            r += 1
        ws.write(r, 1, "Subtotal " + cat, fc)
        for j in range(12):
            col = chr(ord("C") + j)
            ws.write_formula(r, 2 + j, f"=SUM({col}{first_row + 1}:{col}{r})", fc)
        r += 2
    ws.set_column(0, 0, 8); ws.set_column(1, 1, 28); ws.set_column(2, 13, 7)
    wb.close()
    return pd.DataFrame(ver, columns=["product_id", "month", "stock"])


def profiles(cus, orders_df, rows, seed=7007):
    rng = np.random.default_rng(seed)
    n = len(cus)
    age = (2025 - cus["birth_year"].values)
    c25 = orders_df[orders_df["order_date"] >= "2025-01-01"]
    amount = rows.groupby("order_id")["amount"].sum()
    c25 = c25.assign(m=c25["order_id"].map(amount))
    spend = c25.groupby("customer_id")["m"].sum().reindex(cus["customer_id"]).fillna(0.0).values
    nb = c25.groupby("customer_id").size().reindex(cus["customer_id"]).fillna(0).astype(int).values
    city_idx = cus["city"].map(lambda v: ord(v[-1]) - 65).values
    income = np.exp(rng.normal(10.2 + 0.012 * (np.clip(age, 18, 60) - 40) - 0.01 * city_idx, 0.35, n)).round(-2)
    sat = np.clip(rng.normal(3.7 + 0.15 * (cus["acquisition_channel"] == "Shop").values - 0.1 * (nb == 0), 0.7, n), 1, 5).round(2)
    minutes = np.clip(rng.gamma(2.0, 6.0, n) * (1 + 0.5 * (cus["acquisition_channel"] == "Website").values), 0, 120).round(1)
    ver = pd.DataFrame({"customer_id": cus["customer_id"].values, "age": age, "acquisition_channel": cus["acquisition_channel"].values, "annual_income": income,
                        "orders_2025": nb, "spend_2025": spend.round(2), "avg_satisfaction": sat, "site_minutes": minutes})
    t = ver.copy()
    t.loc[rng.random(n) < 0.05, "spend_2025"] = np.nan                                              # MCAR
    p_rev = np.where(age < 30, 0.35, 0.12) + 0.10 * (cus["acquisition_channel"] == "Social").values     # MAR
    t.loc[rng.random(n) < p_rev, "annual_income"] = np.nan
    p_sat = np.where(sat <= 2.5, 0.40, 0.08)                                                           # MNAR
    t.loc[rng.random(n) < p_sat, "avg_satisfaction"] = np.nan
    return t, ver


def amounts(rows, seed=7008):
    rng = np.random.default_rng(seed)
    s = rows[rows["line_id"] % 5 == 0].head(6000).copy()
    true = s["amount"].values.copy()
    m = true.copy()
    typ = np.array([""] * len(s), dtype=object)
    u = rng.random(len(s))
    m[u < 0.005] *= 10; typ[u < 0.005] = "decimal_x10"
    sel = (u >= 0.005) & (u < 0.008); m[sel] *= 100; typ[sel] = "decimal_x100"
    sel = (u >= 0.008) & (u < 0.011); m[sel] = -m[sel]; typ[sel] = "sign_flipped"
    sel = (u >= 0.011) & (u < 0.013); m[sel] = 0; typ[sel] = "zero"
    sel = (u >= 0.013) & (u < 0.015); m[sel] = 9999; typ[sel] = "placeholder_9999"
    out = pd.DataFrame({"line_id": s["line_id"].values, "order_id": s["order_id"].values, "product_id": s["product_id"].values, "quantity": s["quantity"].values,
                        "unit_price": s["unit_price"].values, "amount": np.round(m, 2)})
    ver = pd.DataFrame({"line_id": s["line_id"].values, "anomaly": typ, "true_amount": true})
    return out, ver


def generate(folder=DATA):
    os.makedirs(folder, exist_ok=True)

    def write(df, last, **kw):
        df.to_csv(os.path.join(folder, last), index=False, **kw)
        print(f"{last:34s} {len(df):>8d} rows")

    cus, prod, orders_all, lines_all, ret, days = A1.universe()
    orders_all = orders_all.fillna({"promo_code": ""})
    ident = identities(cus)
    crmdf, vcrm = crm(cus, ident)
    write(crmdf, "crm_customers.csv"); write(vcrm, "truth_crm.csv")
    so, sl, vs = site(orders_all, lines_all, ident)
    write(so, "site_orders.csv"); write(sl, "site_lines.csv"); write(vs, "truth_site.csv")
    vc = register(orders_all, lines_all, prod, folder)
    write(vc, "truth_register.csv")
    cat, vcat = catalog(prod)
    write(cat, "supplier_catalog.csv"); write(vcat, "truth_products.csv")
    vst = stock(prod, os.path.join(folder, "stock_spreadsheet.xlsx"))
    write(vst, "truth_stock.csv")
    t, ver = profiles(cus, orders_all, lines_all)
    write(t, "customer_profiles.csv"); write(ver, "customer_profiles_truth.csv")
    mo, vm = amounts(lines_all)
    write(mo, "entered_amounts.csv"); write(vm, "truth_amounts.csv")
    # useful copies from Volume I (same base data)
    for last, df in [("customers.csv", cus), ("products.csv", prod), ("orders.csv", orders_all), ("order_lines.csv", lines_all)]:
        write(df, last)
    write(ident[["customer_id", "first_name", "last_name", "email"]], "truth_identities.csv")


if __name__ == "__main__":
    generate()
