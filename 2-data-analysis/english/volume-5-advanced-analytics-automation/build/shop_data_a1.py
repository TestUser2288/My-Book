#!/usr/bin/env python3
"""SIMULATED data for Series 2 (Data Analyst), Volume I "Foundations": fixed seeds, everything is fictional.

Setting: **the shop** (a small home and decoration retailer: 6 categories, 120 products), its customers ("City A ... City T") and its three channels
(`Shop`, `Website`, `Social`), amounts in $. You are the analyst the shop has just hired; the owner asks you questions.

Usage: python build/shop_data_a1.py -> writes data/ (about 10 s). The functions return DataFrames (default seed).

BUILT-IN TRUTH (revealed in the chapters when it teaches something)
===================================================================
customers.csv (6,000 customers): 4,000 customers already signed up on January 1, 2023 (signup 2018-2022) + 2,000 who signed up during 2023-2025; `birth_year` (mean age about 43),
    `city` (20 cities, decreasing weights), `acquisition_channel`, `loyalty_card` (35%), `valid_email` (92%), `marketing_consent` (60%). Each customer has a
    gamma "propensity" (heterogeneity): a few big customers, many small ones.
products.csv (120 products): 6 categories x 20; `selling_price` in $ with tax (Cookware 8-60, Home 12-150, Décor 6-120, Stationery 3-25, Garden 8-180, Bath 7-70),
    `purchase_cost` = 40-65% of the price, 8 suppliers ("Supplier A... H"); a 3% price increase on January 1, 2025.
    Names read "product, then range" ("Candle nordic"); only 60 distinct names: each name belongs to TWO products with different prices (on purpose).
orders.csv / order_lines.csv (2023-01-01 to 2025-12-31; about 36,000 orders, 84,000 lines): daily intensity = base x trend (+6% a year) x season
    (monthly: dip in January-February and in summer, peak in November-December) x day of week (Saturday +40%, Sunday -35%) x promotion (+18% orders on promotion days:
    winter and summer sales, "Black Friday") x weather (rain: -8% for the Shop channel, +5% for the Website). Share of the Website: 35% to 48% in three years;
    Social about 10-12%. Promo codes: none about 84%, SALE about 8% (-20%, during promotion periods), HELLO about 1% (-10%, orders placed within 30 days of signup), LOYALTY about 7% (-5%, customers with the card).
    A basket holds 1 + Poisson(1.3) lines (maximum 8); the Garden category weighs more in spring and summer (temperature acts on the MIX, not on the total volume) and Décor
    weighs more in December.
returns.csv: about 6% of the lines; return rate: Website 9%, Shop 3%, Social 7%; reasons: defect, wrong item, late delivery, changed mind, another reason.
daily_activity.csv (1,096 days): orders and revenue of the day, `avg_temp` (City A: sine curve, mean 13 °C, amplitude 9 °C, noise 2.5 °C), `rain_mm`,
    `promo_active`, `ad_spend` (daily advertising spend, higher in November-December and in spring: it is CORRELATED with the season, hence a correlation
    with sales that is not causal by itself; built-in true effect: +1.5% orders for +$1,000 of weekly spend). The correlation between temperature and Garden sales is strong
    but goes through the season.
satisfaction_survey.csv (about 960 responses for about 3,900 invitations: every customer who ordered in 2025): overall satisfaction 1-5, delivery, price, advice (Shop only), recommendation 0-10, short comment;
    response bias: recent customers, very satisfied or very unhappy customers and card holders respond more; a few duplicates (3%), some straight-lining (4%),
    20% anonymous responses (`customer_id` missing).
sales_2025.xlsx: Excel workbook (sheets `Lines`, `Products`, `Customers`) for the year 2025, used by the Excel chapter.
register_export_raw.csv: a messy export from a cash register set up with European settings (semicolon, decimal comma, dd/mm/yyyy dates, title line, total line, repeated header, empty cells, cp1252 encoding)
    for one week of the physical shop, used by the chapters on reading data and by the project.
shop.db: SQLite database (tables customers, products, orders, order_lines, returns, daily_activity) for the SQL chapter.
"""
import os
import sqlite3
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA") or os.path.join(ROOT, "data")
CITIES = [f"City {chr(65 + i)}" for i in range(20)]
CHANNELS = ["Shop", "Website", "Social"]
CATEGORIES = ["Cookware", "Home", "Décor", "Stationery", "Garden", "Bath"]
PRICES = {"Cookware": (8, 60), "Home": (12, 150), "Décor": (6, 120), "Stationery": (3, 25), "Garden": (8, 180), "Bath": (7, 70)}
WORDS = {"Cookware": ["Saucepan", "Skillet", "Bowl", "Cutting board", "Teapot", "Knife", "Cake pan", "Carafe", "Apron", "Placemat"],
         "Home": ["Throw", "Cushion", "Lamp", "Étagère", "Mirror", "Rug", "Basket", "Curtain", "Hanger", "Box"],
         "Décor": ["Candle", "Vase", "Frame", "Garland", "Figurine", "Clock", "Tealight holder", "Poster", "Pendant lamp", "Taper holder"],
         "Stationery": ["Notebook", "Notepad", "Pen", "Planner", "Binder", "Bookmark", "Pencil case", "Calendar", "Folder", "Stickers"],
         "Garden": ["Watering can", "Flowerpot", "Planter", "Pruning shears", "Parasol", "Deck chair", "Lantern", "Gloves", "Tub", "Hammock"],
         "Bath": ["Soap", "Bath oil", "Diffuser", "Incense", "Scrub", "Herbal tea", "Face mask", "Bathrobe", "Candle scented", "Room mist"]}
RANGES = ["classic", "nordic", "natural", "compact", "XL", "matte", "glossy", "rustic", "pastel", "modern"]
SEASON = np.array([0.80, 0.75, 0.85, 0.92, 0.97, 0.92, 0.80, 0.70, 1.00, 1.05, 1.30, 1.60])
AGE_BANDS = ["under 25", "25-34", "35-44", "45-54", "55-64", "65 and over"]


def _promo_days(dates):
    """promotion days: winter sales (early January, about 3 weeks), summer sales (late June, about 3 weeks), Black Friday (last days of November)"""
    promo = np.zeros(len(dates), bool)
    for i, d in enumerate(dates):
        if (d.month == 1 and 8 <= d.day <= 28) or (d.month == 6 and d.day >= 24) or (d.month == 7 and d.day <= 14):
            promo[i] = True
        if d.month == 11 and d.day >= 22 and d.day <= 30:
            promo[i] = True
    return promo


def products(seed=6101):
    rng = np.random.default_rng(seed)
    rows = []
    k = 1
    for cat in CATEGORIES:
        lo, hi = PRICES[cat]
        for m in range(20):
            name = WORDS[cat][m % 10] + " " + RANGES[(m * 3 + k) % 10]
            price = float(np.round(np.exp(rng.uniform(np.log(lo), np.log(hi))), 0) - 0.1)
            cost = round(price * rng.uniform(0.40, 0.65), 2)
            rows.append((k, name, cat, price, cost, f"Supplier {chr(65 + int(rng.integers(0, 8)))}",
                         pd.Timestamp("2018-01-01") + pd.Timedelta(days=int(rng.integers(0, 2200)))))
            k += 1
    return pd.DataFrame(rows, columns=["product_id", "product_name", "category", "selling_price", "purchase_cost", "supplier", "launch_date"])


def customers(seed=6102):
    rng = np.random.default_rng(seed)
    n_old, n_new = 4000, 2000
    n = n_old + n_new
    signup_old = pd.Timestamp("2018-01-01") + pd.to_timedelta(rng.integers(0, 1826, n_old), unit="D")
    signup_new = pd.Timestamp("2023-01-01") + pd.to_timedelta(np.sort(rng.integers(0, 1095, n_new)), unit="D")
    signup = np.concatenate([np.sort(signup_old.values), signup_new.values])
    w = np.exp(-np.arange(20) / 7.0); w /= w.sum()
    df = pd.DataFrame({"customer_id": np.arange(1, n + 1), "signup_date": pd.to_datetime(signup),
                       "birth_year": np.clip(np.round(rng.normal(1982, 14, n)), 1940, 2007).astype(int),
                       "city": rng.choice(CITIES, n, p=w),
                       "acquisition_channel": rng.choice(CHANNELS, n, p=[0.5, 0.38, 0.12]),
                       "loyalty_card": (rng.random(n) < 0.35).astype(int),
                       "valid_email": (rng.random(n) < 0.92).astype(int),
                       "marketing_consent": (rng.random(n) < 0.6).astype(int)})
    return df


def _weather(dates, rng):
    doy = dates.dayofyear.values
    temp = 13 + 9 * np.sin(2 * np.pi * (doy - 110) / 365.25) + rng.normal(0, 2.5, len(dates))
    rain = np.where(rng.random(len(dates)) < 0.28, rng.gamma(1.5, 4.0, len(dates)), 0.0)
    return temp.round(1), rain.round(1)


def universe(seed=6103):
    """generates orders, lines, returns and days from the customers and products"""
    rng = np.random.default_rng(seed)
    cus = customers()
    prod = products()
    dates = pd.date_range("2023-01-01", "2025-12-31", freq="D")
    nd = len(dates)
    temp, rain = _weather(dates, rng)
    promo = _promo_days(dates)
    t = np.arange(nd) / 365.25
    dow = dates.dayofweek.values
    wk = np.array([0.95, 0.9, 0.95, 1.0, 1.15, 1.4, 0.65])[dow]
    season = SEASON[dates.month.values - 1]
    # daily advertising spend: tied to the season (November-December, spring), with noise; built-in causal effect: +1.5% per $1,000 a week
    ad_base = 120 + 260 * (np.isin(dates.month.values, [11, 12])) + 110 * np.isin(dates.month.values, [3, 4, 5]) + 80 * promo
    ads = np.clip(ad_base * np.exp(rng.normal(0, 0.25, nd)), 20, None)
    weekly_ads = pd.Series(ads).rolling(7, min_periods=1).sum().values
    ad_effect = 1 + 0.015 * weekly_ads / 1000
    base = 30.0
    lam_tot = base * (1.06 ** t) * season * wk * (1 + 0.18 * promo) * ad_effect
    # channels
    share_web = 0.35 + 0.13 * (t / (nd / 365.25))
    share_social = 0.10 + 0.02 * (t / (nd / 365.25))
    share_shop = 1 - share_web - share_social
    rainy = (rain > 1.0)
    lam_shop = lam_tot * share_shop * np.where(rainy, 0.92, 1.0)
    lam_web = lam_tot * share_web * np.where(rainy, 1.05, 1.0)
    lam_social = lam_tot * share_social
    n_shop, n_web, n_social = rng.poisson(lam_shop), rng.poisson(lam_web), rng.poisson(lam_social)
    # orders
    day_idx = np.repeat(np.arange(nd), n_shop + n_web + n_social)
    channel_idx = np.concatenate([np.repeat([0, 1, 2], [n_shop[i], n_web[i], n_social[i]]) for i in range(nd)])
    n_ord = len(day_idx)
    order = np.lexsort((rng.random(n_ord), day_idx))
    day_idx, channel_idx = day_idx[order], channel_idx[order]
    # customers: weighted draw among those signed up by the month of the order
    prop = rng.gamma(0.8, 1.0, len(cus))
    signup = cus["signup_date"].values
    cus_ord = np.empty(n_ord, int)
    d_ord = dates.values[day_idx]
    for m in pd.period_range("2023-01", "2025-12", freq="M"):
        idx = np.where((dates[day_idx].to_period("M") == m))[0]
        if len(idx) == 0:
            continue
        active = np.where(signup <= np.datetime64(m.end_time.date()))[0]
        p = prop[active] / prop[active].sum()
        cus_ord[idx] = cus["customer_id"].values[rng.choice(active, len(idx), p=p)]
    # rule: nobody orders before signing up (rare cases: the order is moved to the signup day)
    signup_of = cus.set_index("customer_id")["signup_date"]
    ord_days = pd.to_datetime(d_ord)
    before = signup_of.loc[cus_ord].values > ord_days.values
    ord_days = pd.to_datetime(np.where(before, signup_of.loc[cus_ord].values, ord_days.values))
    # time of day
    hours = np.clip(np.round(rng.normal(15.5, 3.2, n_ord)), 8, 21).astype(int)
    minutes = rng.integers(0, 60, n_ord)
    # promo code
    card = cus.set_index("customer_id")["loyalty_card"].loc[cus_ord].values
    recent = (ord_days.values - signup_of.loc[cus_ord].values) < np.timedelta64(30, "D")
    pr = promo[np.clip(((ord_days - pd.Timestamp("2023-01-01")).days).values, 0, nd - 1)]
    code = np.full(n_ord, "", dtype=object)
    u = rng.random(n_ord)
    code[(pr) & (u < 0.55)] = "SALE"
    code[(~pr) & recent & (u < 0.6)] = "HELLO"
    code[(code == "") & (card == 1) & (u < 0.22)] = "LOYALTY"
    discount_rate = {"": 0.0, "SALE": 0.20, "HELLO": 0.10, "LOYALTY": 0.05}
    mode = np.where(channel_idx == 0, rng.choice(["Store pickup"], n_ord), rng.choice(["Home delivery", "Pickup point", "Store pickup"], n_ord, p=[0.55, 0.38, 0.07]))
    orders = pd.DataFrame({"order_id": np.arange(1, n_ord + 1), "order_date": ord_days.strftime("%Y-%m-%d"),
                           "order_time": [f"{h:02d}:{m:02d}" for h, m in zip(hours, minutes)], "customer_id": cus_ord,
                           "channel": np.array(CHANNELS)[channel_idx], "delivery_mode": mode, "promo_code": code})
    # lines
    n_l = np.minimum(1 + rng.poisson(1.3, n_ord), 8)
    ord_rep = np.repeat(np.arange(n_ord), n_l)
    month_l = ord_days.month.values[ord_rep]
    cat_weight = np.ones((12, 6))
    for mo in range(12):
        temp_m = 13 + 9 * np.sin(2 * np.pi * ((mo * 30.4 + 15) - 110) / 365.25)
        cat_weight[mo, 4] = np.exp(0.12 * (temp_m - 13))          # Garden follows the temperature
        cat_weight[mo, 2] = 1.0 + (0.8 if mo == 11 else 0.0)      # Décor in December
        cat_weight[mo, 3] = 1.0 + (0.5 if mo == 8 else 0.0)       # Stationery: back to school
    cat_weight = cat_weight * np.array([1.0, 1.0, 1.0, 0.8, 0.9, 0.7])
    cat_weight = cat_weight / cat_weight.sum(axis=1, keepdims=True)
    cats = np.empty(len(ord_rep), int)
    for mo in range(12):
        ii = np.where(month_l == mo + 1)[0]
        cats[ii] = rng.choice(6, len(ii), p=cat_weight[mo])
    prod_id = np.empty(len(ord_rep), int)
    for c in range(6):
        ii = np.where(cats == c)[0]
        pw = np.exp(-np.arange(20) / 12.0); pw /= pw.sum()
        prod_id[ii] = 1 + c * 20 + rng.choice(20, len(ii), p=pw)
    qty = rng.choice([1, 2, 3, 4], len(ord_rep), p=[0.85, 0.11, 0.03, 0.01])
    price0 = prod.set_index("product_id")["selling_price"].loc[prod_id].values
    year_l = ord_days.year.values[ord_rep]
    unit_price = np.round(price0 * np.where(year_l == 2025, 1.03, 1.0), 2)
    disc = np.array([discount_rate[c] for c in code])[ord_rep]
    lines = pd.DataFrame({"line_id": np.arange(1, len(ord_rep) + 1), "order_id": orders["order_id"].values[ord_rep],
                          "product_id": prod_id, "quantity": qty, "unit_price": unit_price, "discount_pct": (disc * 100).round(0).astype(int)})
    lines["amount"] = (lines["quantity"] * lines["unit_price"] * (1 - lines["discount_pct"] / 100)).round(2)
    # returns
    channel_l = orders["channel"].values[ord_rep]
    p_ret = np.select([channel_l == "Website", channel_l == "Social"], [0.09, 0.07], 0.03)
    ret = rng.random(len(lines)) < p_ret
    ir = np.where(ret)[0]
    reasons = ["Defect", "Wrong item", "Late delivery", "Changed mind", "Another reason"]
    returns = pd.DataFrame({"return_id": np.arange(1, len(ir) + 1), "line_id": lines["line_id"].values[ir],
                            "return_date": (ord_days[ord_rep[ir]] + pd.to_timedelta(rng.integers(3, 21, len(ir)), unit="D")).strftime("%Y-%m-%d"),
                            "reason": rng.choice(reasons, len(ir), p=[0.18, 0.32, 0.12, 0.30, 0.08]),
                            "refund_amount": lines["amount"].values[ir]})
    # daily activity
    rev_d = pd.Series(lines["amount"].values).groupby(ord_days.values[ord_rep]).sum()
    n_d = pd.Series(1, index=ord_days.values).groupby(level=0).sum()
    days = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "weekday": dates.dayofweek.values + 1, "order_count": n_d.reindex(dates, fill_value=0).values,
                         "revenue": rev_d.reindex(dates, fill_value=0.0).round(2).values, "avg_temp": temp, "rain_mm": rain,
                         "promo_active": promo.astype(int), "ad_spend": ads.round(1)})
    return cus, prod, orders, lines, returns, days


def survey(orders, lines, customers_df, seed=6104):
    rng = np.random.default_rng(seed)
    amounts = lines.groupby("order_id")["amount"].sum()
    last = orders[orders["order_date"] >= "2025-01-01"].copy()
    last["amount"] = last["order_id"].map(amounts)
    inv = last.drop_duplicates("customer_id", keep="last")          # invited: every customer who ordered in 2025 (last order)
    inv = inv.merge(customers_df[["customer_id", "loyalty_card", "birth_year"]], on="customer_id")
    days_since = (pd.Timestamp("2025-12-31") - pd.to_datetime(inv["order_date"])).dt.days.values
    # latent satisfaction
    lat = rng.normal(3.6, 0.9, len(inv)) + 0.3 * (inv["channel"] == "Shop").values - 0.25 * (inv["delivery_mode"] == "Pickup point").values
    p_resp = 0.17 + 0.10 * np.exp(-days_since / 60) + 0.05 * inv["loyalty_card"].values + 0.06 * (np.abs(lat - 3.5) > 1.2)
    resp = rng.random(len(inv)) < np.clip(p_resp, 0, 0.8)
    r = inv[resp].reset_index(drop=True)
    lat = lat[resp]
    n = len(r)
    lik = lambda x: np.clip(np.round(x + rng.normal(0, 0.7, n)), 1, 5).astype(int)
    sat = lik(lat)
    deliv = lik(lat + rng.normal(0, 0.3, n) - 0.2)
    price = lik(lat - 0.3)
    advice = lik(lat + 0.2).astype(float)
    advice[r["channel"].values != "Shop"] = np.nan
    reco = np.clip(np.round(2 * lat + rng.normal(0, 1.6, n) - 0.5), 0, 10).astype(int)
    band = pd.cut(2025 - r["birth_year"].values, [0, 24, 34, 44, 54, 64, 120], labels=AGE_BANDS).astype(str)
    pos = ["Fast delivery, items as described.", "Very warm welcome, thank you.", "Nice selection, I will be back.", "Carefully packed.", "Good value for money."]
    neu = ["Fine, nothing more.", "Nothing to report.", "Delivery a bit slow.", "Limited choice in my city."]
    neg = ["Item damaged on arrival.", "Delivery far too late.", "Too expensive for the quality.", "Customer service hard to reach."]
    com = np.where(sat >= 4, rng.choice(pos, n), np.where(sat == 3, rng.choice(neu, n), rng.choice(neg, n)))
    com = np.where(rng.random(n) < 0.55, "", com)
    df = pd.DataFrame({"response_id": np.arange(1, n + 1), "response_date": (pd.to_datetime(r["order_date"]) + pd.to_timedelta(rng.integers(1, 15, n), unit="D")).dt.strftime("%Y-%m-%d"),
                       "customer_id": r["customer_id"].values, "channel": r["channel"].values, "age_band": band, "overall_satisfaction": sat, "delivery_satisfaction": deliv,
                       "price_satisfaction": price, "advice_satisfaction": advice, "recommend_0_10": reco, "comment": com,
                       "response_time_s": np.clip(rng.lognormal(4.3, 0.55, n), 25, 1200).round(0).astype(int)})
    ano = rng.random(n) < 0.20
    df.loc[ano, "customer_id"] = np.nan
    # straight-lining: 4% answer 5-5-5 very quickly
    sl = rng.random(n) < 0.04
    for c in ["overall_satisfaction", "delivery_satisfaction", "price_satisfaction"]:
        df.loc[sl, c] = 5
    df.loc[sl, "response_time_s"] = rng.integers(8, 20, sl.sum())
    # duplicates (3%)
    dup = df.sample(int(0.03 * n), random_state=3).copy()
    df = pd.concat([df, dup], ignore_index=True).sort_values("response_date", kind="stable").reset_index(drop=True)
    df["response_id"] = np.arange(1, len(df) + 1)
    df.attrs["invited"] = len(inv)
    return df


def register_export_raw(orders, lines, products_df, seed=6105):
    """one week of the physical shop's cash register, messy, encoded in cp1252 (European settings)"""
    rng = np.random.default_rng(seed)
    c = orders[(orders["channel"] == "Shop") & (orders["order_date"] >= "2025-11-03") & (orders["order_date"] <= "2025-11-09")]
    l = lines[lines["order_id"].isin(c["order_id"])].merge(c[["order_id", "order_date", "order_time"]], on="order_id").merge(
        products_df[["product_id", "product_name", "category"]], on="product_id")
    l = l.sort_values(["order_date", "order_time", "line_id"])
    comma = lambda x: f"{x:.2f}".replace(".", ",")
    header = "Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount"
    text = ["Register export - Shop;;;;;;;", "Period: 03/11/2025 to 09/11/2025;;;;;;;", ";;;;;;;", header]
    k = 0
    for r in l.itertuples():
        d = pd.Timestamp(r.order_date).strftime("%d/%m/%Y")
        item = r.product_name if rng.random() > 0.05 else r.product_name.upper()
        cat = r.category if rng.random() > 0.04 else r.category.lower()
        amount = comma(r.amount) if rng.random() > 0.03 else ""
        text.append(f"T{r.order_id};{d};{r.order_time};{item};{cat};{r.quantity};{comma(r.unit_price)};{amount}")
        k += 1
        if k % 60 == 0:
            text.append(header)      # header repeated on every "page"
    text.append(f";;;;;;Total;{comma(l['amount'].sum())}")
    return "\n".join(text) + "\n"


def workbook_2025(orders, lines, products_df, customers_df, path):
    import xlsxwriter
    o25 = orders[orders["order_date"] >= "2025-01-01"]
    l25 = lines[lines["order_id"].isin(o25["order_id"])].merge(o25[["order_id", "order_date", "customer_id", "channel", "promo_code"]], on="order_id")
    l25 = l25.merge(products_df[["product_id", "product_name", "category"]], on="product_id")
    l25["order_date"] = pd.to_datetime(l25["order_date"])
    cols = ["line_id", "order_id", "order_date", "customer_id", "channel", "promo_code", "product_id", "product_name", "category", "quantity", "unit_price", "discount_pct", "amount"]
    l25 = l25[cols].sort_values("line_id")
    wb = xlsxwriter.Workbook(path)
    fd = wb.add_format({"num_format": "mm/dd/yyyy"}); fa = wb.add_format({"num_format": "#,##0.00"}); fh = wb.add_format({"bold": True, "bg_color": "#DDEBF7", "border": 1})
    ws = wb.add_worksheet("Lines")
    for j, c in enumerate(cols):
        ws.write(0, j, c, fh)
    for i, row in enumerate(l25.itertuples(index=False), start=1):
        for j, v in enumerate(row):
            if j == 2:
                ws.write_datetime(i, j, v.to_pydatetime(), fd)
            elif j in (10, 12):
                ws.write_number(i, j, float(v), fa)
            elif isinstance(v, (int, np.integer)):
                ws.write_number(i, j, int(v))
            else:
                ws.write(i, j, "" if (isinstance(v, float) and np.isnan(v)) else v)
    ws.freeze_panes(1, 0); ws.set_column(0, 12, 14); ws.set_column(7, 8, 22)
    wp = wb.add_worksheet("Products")
    pc = ["product_id", "product_name", "category", "selling_price", "purchase_cost", "supplier"]
    for j, c in enumerate(pc):
        wp.write(0, j, c, fh)
    for i, row in enumerate(products_df[pc].itertuples(index=False), start=1):
        for j, v in enumerate(row):
            wp.write(i, j, v if not isinstance(v, np.generic) else v.item())
    wp.set_column(0, 5, 16)
    wc = wb.add_worksheet("Customers")
    cc = ["customer_id", "city", "birth_year", "acquisition_channel", "loyalty_card"]
    for j, c in enumerate(cc):
        wc.write(0, j, c, fh)
    for i, row in enumerate(customers_df[cc].itertuples(index=False), start=1):
        for j, v in enumerate(row):
            wc.write(i, j, v if not isinstance(v, np.generic) else v.item())
    wc.set_column(0, 4, 18)
    wb.close()


def generate(folder=DATA):
    os.makedirs(folder, exist_ok=True)

    def write(df, name):
        df.to_csv(os.path.join(folder, name), index=False)
        print(f"{name:30s} {len(df):>8d} rows")

    cus, prod, orders, lines, rets, days = universe()
    write(cus, "customers.csv"); write(prod, "products.csv"); write(orders, "orders.csv"); write(lines, "order_lines.csv")
    write(rets, "returns.csv"); write(days, "daily_activity.csv")
    sur = survey(orders, lines, cus)
    write(sur, "satisfaction_survey.csv")
    print("invitations:", sur.attrs.get("invited"))
    with open(os.path.join(folder, "register_export_raw.csv"), "w", encoding="cp1252", newline="") as f:
        f.write(register_export_raw(orders, lines, prod))
    workbook_2025(orders, lines, prod, cus, os.path.join(folder, "sales_2025.xlsx"))
    db = os.path.join(folder, "shop.db")
    if os.path.exists(db):
        os.remove(db)
    con = sqlite3.connect(db)
    for name, df in [("customers", cus), ("products", prod), ("orders", orders), ("order_lines", lines), ("returns", rets), ("daily_activity", days)]:
        d = df.copy()
        for c in d.columns:
            if str(d[c].dtype).startswith("datetime"):
                d[c] = d[c].dt.strftime("%Y-%m-%d")
        d.to_sql(name, con, index=False)
    con.execute("create index idx_ord_customer on orders(customer_id)"); con.execute("create index idx_ord_date on orders(order_date)")
    con.execute("create index idx_line_order on order_lines(order_id)"); con.execute("create index idx_line_product on order_lines(product_id)")
    con.commit(); con.close()
    print("shop.db written")


if __name__ == "__main__":
    generate()
