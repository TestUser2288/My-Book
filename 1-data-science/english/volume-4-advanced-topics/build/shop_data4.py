"""Datasets of Volume IV (advanced topics): the shop, 2025. Everything is simulated, with fixed seeds.

    python3 build/shop_data4.py   ->  writes data/reviews.csv, daily_sales.csv, sources/*.csv

Tables
------
reviews.csv (8,000 customer reviews in English; ~6% in French, ~3% almost empty)
    review_id, category (A to D), channel (Shop/Website/Social), rating (1 to 5), topic (delivery/quality/price/service/packaging),
    text. The rating drives the tone of the text, with ~8% of disagreements (noisy labels), negations ("not bad at all"),
    typos, a few emojis.
daily_sales.csv (1,096 days, 2023-2025; 2024 is a leap year): date, sales ($), promo (0/1), weekday, month;
    trend + weekly and yearly seasonality (December peak) + promotions + noise.
customers_ml.csv: copy of the Volume III file (12,000 customers, target churn_90d), for the "production" part.
sources/ (data engineering): deliberately dirty "raw" exports:
    orders_export.csv (about 20,000 rows: exact duplicates and near-duplicates, dates in 3 formats, amounts with a decimal comma,
    unknown customers, negative quantities, missing values), customers_crm.csv (about 5,000 rows, some people twice:
    emails in capitals, misspelled cities), product_catalog.csv and product_supplier.csv (same products, different keys and
    labels: to be reconciled), truth_products.csv and truth_customers.csv (the truth of the reconciliation, for evaluation).
large_volume(n): n transaction rows (written as Parquet in data/large/, ignored by git, can be regenerated) for Spark.
Truth (reconciliation): 1 catalog product out of 6 is missing from product_supplier; labels differ in case, abbreviations
and word order.
"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

# ------------------------------------------------------------------ customer reviews
TOPICS = ["delivery", "quality", "price", "service", "packaging"]
SENTENCES = {
    "delivery": {
        "pos": ["The delivery was very fast.", "Parcel received in two days, perfect.", "Delivered on time, nothing to add.", "Careful and fast shipping.", "Arrived before the announced date, well done."],
        "neu": ["The delivery took a week.", "Parcel received within the announced time.", "Delivery was fine, no more than that.", "The courier came at the end of the day."],
        "neg": ["The delivery was far too slow.", "Parcel arrived ten days late.", "Disastrous delivery, nobody answered.", "The courier did not keep the appointment.", "Parcel lost, then found after three weeks."],
    },
    "quality": {
        "pos": ["The product is of very good quality.", "Flawless finish, I am delighted.", "It is exactly like the photo.", "Very sturdy and well finished.", "A quality that exceeds my expectations."],
        "neu": ["The quality is decent for the price.", "Product as described.", "Nothing exceptional but it does the job.", "Average finish."],
        "neg": ["The product arrived damaged.", "The quality is disappointing, it broke within a week.", "Sloppy finish, I am not satisfied.", "It looks nothing like the photo.", "Fragile material, very disappointed."],
    },
    "price": {
        "pos": ["The value for money is excellent.", "Very reasonable price for what it is.", "A real bargain.", "The price is fair and honest."],
        "neu": ["The price is about average.", "Neither cheap nor expensive.", "Usual price for this kind of item."],
        "neg": ["Far too expensive for what it is.", "The price is not justified.", "Disappointing value for money.", "The shipping fees are excessive."],
    },
    "service": {
        "pos": ["Customer service was attentive and efficient.", "Reply within minutes, very kind.", "A friendly team that solves problems quickly.", "Immediate replacement, no questions asked."],
        "neu": ["Customer service replied after two days.", "I got a standard reply.", "Service was okay."],
        "neg": ["Customer service never replies.", "I was sent from one department to another without a solution.", "No answer to my emails, this is unacceptable.", "Refund refused without explanation."],
    },
    "packaging": {
        "pos": ["The packaging is neat and protects well.", "Nicely wrapped, perfect for a gift.", "Tissue paper and a solid box, well done."],
        "neu": ["The packaging is simple.", "Standard box."],
        "neg": ["The packaging was torn.", "No protection, everything was broken inside.", "Poor packaging, damaged product."],
    },
}
# NEGATIVE sentences that use positive words, and POSITIVE ones that use negative words (negation, light irony)
NEGATED = {
    "delivery": {"neg": ["Fast, the delivery? Not really.", "I would not say that the delivery was fast.", "Fast delivery? Think again."],
                 "pos": ["The delivery was not slow at all.", "No delay to report on the delivery.", "No nasty surprise with the delivery."]},
    "quality": {"neg": ["Good quality? Not at all.", "I did not find the product to be of good quality.", "Flawless? Certainly not."],
                "pos": ["Nothing disappointing about the quality.", "No manufacturing defect, not a single flaw.", "The quality is not bad, quite the opposite."]},
    "price": {"neg": ["Good value for money? I don't think so.", "There is nothing reasonable about the price.", "A bargain? Not at all."],
              "pos": ["The price is not excessive at all.", "Not expensive for what it is.", "No reason to complain about the price."]},
    "service": {"neg": ["Attentive service? Not with them.", "I cannot say that the service was efficient.", "Kind? Not really."],
                "pos": ["Customer service did not leave my email unanswered.", "No problem getting a refund.", "No need to chase them, they were responsive."]},
    "packaging": {"neg": ["Neat, the packaging? Not at all.", "I would not say that the parcel was well protected."],
                  "pos": ["The packaging was not damaged at all.", "Nothing broken, everything was well protected."]},
}
OPENINGS = ["", "", "", "Really. ", "Frankly, ", "Honestly, ", "Overall, "]
ENDINGS = {"pos": ["I recommend it.", "I will buy again without hesitation.", "Thank you!", "Recommended.", ""],
           "neu": ["Nothing more.", "We will see.", "", ""],
           "neg": ["I do not recommend it.", "Avoid.", "I will not buy again.", "Very disappointed.", ""]}
NEG_TRICK = {"pos": ["Not bad at all, I am pleasantly surprised.", "Nothing to fault.", "Impossible to complain."], "neg": ["Not great.", "I was not expecting this.", "Not at all what I expected."]}
FRENCH = {"pos": ["Très bon produit, livraison rapide, je recommande.", "Belle qualité et bien emballé.", "Très content de mon achat."],
          "neu": ["Correct pour le prix.", "La livraison était correcte, sans plus."], "neg": ["Arrivé abîmé et le support n'a jamais répondu.", "Mauvaise qualité, très déçu.", "Trop cher et en retard."]}


def reviews(n=8000, seed=4001):
    rng = np.random.default_rng(seed)
    rating = rng.choice([1, 2, 3, 4, 5], n, p=[0.07, 0.09, 0.16, 0.30, 0.38])
    rows = []
    for i in range(n):
        s = int(rating[i])
        pol_rating = "pos" if s >= 4 else "neg" if s <= 2 else "neu"
        topic = rng.choice(TOPICS, p=[0.28, 0.28, 0.16, 0.18, 0.10])
        pol = pol_rating
        if rng.random() < 0.08:                                     # disagreement between rating and text
            pol = rng.choice(["pos", "neg", "neu"])
        k = int(rng.choice([1, 2, 3], p=[0.35, 0.45, 0.20]))
        topics = [topic] + list(rng.choice(TOPICS, k - 1, replace=False)) if k > 1 else [topic]
        sentences = []
        for tp in topics:
            p_loc = pol if rng.random() < 0.65 else ("neu" if pol != "neu" else pol_rating)
            if p_loc in ("pos", "neg") and rng.random() < 0.50:
                sentences.append(str(rng.choice(NEGATED[tp][p_loc])))
            else:
                sentences.append(str(rng.choice(SENTENCES[tp][p_loc])))
        opening = str(rng.choice(OPENINGS))
        body = " ".join(sentences)
        lower = opening.endswith(", ") and not body.startswith("I ")   # "Frankly, the delivery..." but "Frankly, I..."
        text = opening + (body[0].lower() + body[1:] if lower else body)
        if rng.random() < 0.10 and pol in ("pos", "neg"):
            text += " " + str(rng.choice(NEG_TRICK[pol]))
        text = text.strip() + ((" " + str(rng.choice(ENDINGS[pol]))) if rng.random() < 0.35 else "")
        r = rng.random()
        if r < 0.06:
            text = str(rng.choice(FRENCH[pol]))
        elif r < 0.09:
            text = str(rng.choice(["Nothing", "ok", "Good", "Bad", "Great !!", "Average"]))
        if rng.random() < 0.05:                                     # typos
            j = int(rng.integers(0, max(1, len(text) - 1)))
            text = text[:j] + text[j + 1] + text[j] + text[j + 2:]
        if rng.random() < 0.04:
            text += " " + str(rng.choice(["👍", "😡", "🙂", "😍", "👎"]))
        rows.append((i + 1, str(rng.choice(list("ABCD"), p=[0.3, 0.3, 0.2, 0.2])), str(rng.choice(["Shop", "Website", "Social"], p=[0.25, 0.45, 0.30])), s, topic, text.strip()))
    return pd.DataFrame(rows, columns=["review_id", "category", "channel", "rating", "topic", "text"])


# ------------------------------------------------------------------ daily sales
def daily_sales(seed=4002):
    rng = np.random.default_rng(seed)
    days = pd.date_range("2023-01-01", "2025-12-31", freq="D")
    t = np.arange(len(days))
    weekly = np.array([0.75, 0.80, 0.85, 0.95, 1.15, 1.45, 1.05])[days.dayofweek]
    yearly = 1 + 0.35 * np.exp(-0.5 * ((days.dayofyear - 350) / 12.0) ** 2) + 0.12 * np.sin(2 * np.pi * (days.dayofyear - 100) / 365)
    promo = (rng.random(len(days)) < 0.08).astype(int)
    noise = rng.lognormal(0, 0.12, len(days))
    sales = np.round(120 * (1 + 0.0004 * t) * weekly * yearly * (1 + 0.25 * promo) * noise, 1)
    return pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "sales": sales, "promo": promo, "weekday": days.dayofweek, "month": days.month})


# ------------------------------------------------------------------ dirty sources (data engineering)
def sources(seed=4003):
    rng = np.random.default_rng(seed)
    cities = [f"City {chr(65 + k)}" for k in range(12)]
    first_names = ["Alex", "Sam", "Zoë", "Noah", "Mia", "Hugo", "Chloé", "Eli", "Lou", "Julian", "Nina", "Theo", "Lena", "Adam", "Inés", "Ryan", "Elsa", "Luke", "Anna", "Paul"]
    last_names = ["Martin", "Bennett", "Dawson", "Murphy", "Lawson", "Simmons", "Mitchell", "Harrison", "Garcia", "Reed", "Foster", "Graham", "Ford", "Black", "Morris", "Lambert"]
    # --- CRM customers: 4,200 people, ~800 duplicates with variations
    n0 = 4200
    base = pd.DataFrame({"crm_id": np.arange(1, n0 + 1), "first_name": rng.choice(first_names, n0), "last_name": rng.choice(last_names, n0), "city": rng.choice(cities, n0)})
    base["email"] = (base["first_name"].str.lower() + "." + base["last_name"].str.lower() + base["crm_id"].astype(str) + "@example.test")
    base["signup_date"] = pd.to_datetime("2022-01-01") + pd.to_timedelta(rng.integers(0, 1400, n0), unit="D")
    dup = base.sample(800, random_state=1).copy()
    dup["crm_id"] = np.arange(n0 + 1, n0 + 801)
    dup["email"] = dup["email"].str.upper()
    dup["city"] = [v.replace("City ", "city ") if rng.random() < 0.5 else v + " " for v in dup["city"]]
    dup["first_name"] = [p if rng.random() < 0.7 else p.lower() for p in dup["first_name"]]
    customers = pd.concat([base, dup], ignore_index=True)
    customers["signup_date"] = customers["signup_date"].dt.strftime("%Y-%m-%d")
    truth_customers = pd.DataFrame({"crm_id": customers["crm_id"], "true_id": list(range(1, n0 + 1)) + list(base.loc[dup.index, "crm_id"])})
    # --- products: in-house catalog / supplier
    categories = {"A": ["Dish", "Bowl", "Vase", "Plate"], "B": ["Throw", "Rug", "Scarf", "Pouch"], "C": ["Ring", "Pendant", "Bracelet", "Earrings"], "D": ["Soap", "Perfume", "Oil", "Candle"]}
    materials = ["ceramic", "cotton", "silver", "olive", "oak", "wool", "glass", "silk"]
    cat_rows = []
    for c, items in categories.items():
        for o in items:
            for m in rng.choice(materials, 3, replace=False):
                cat_rows.append((c, o, str(m)))
    prod = pd.DataFrame(cat_rows, columns=["category", "item", "material"])
    prod["product_id"] = [f"P{i:03d}" for i in range(1, len(prod) + 1)]
    prod["label"] = prod["item"] + " in " + prod["material"]
    prod["list_price"] = np.round(np.exp(rng.normal(3.3, 0.6, len(prod))), 2)
    catalog = prod[["product_id", "category", "label", "list_price"]].copy()
    present = prod.sample(frac=5 / 6, random_state=2).sort_index()
    f = present.copy()
    f["supplier_ref"] = [f"F-{rng.integers(10000, 99999)}" for _ in range(len(f))]
    abbr = {"ceramic": "cer.", "cotton": "cot.", "silver": "sil."}
    f["description"] = [rng.choice([f"{o.upper()} {m}", f"{m.capitalize()} {o.lower()}", f"{o} {abbr.get(m, m)}", f"{o}  {m} (lot)"]) for o, m in zip(f["item"], f["material"])]
    f["cost_price"] = np.round(f["list_price"] * rng.uniform(0.45, 0.65, len(f)), 2)
    supplier = f[["supplier_ref", "description", "cost_price"]]
    truth_products = pd.DataFrame({"supplier_ref": f["supplier_ref"], "product_id": f["product_id"]})
    # --- raw orders: ~20,000 dirty rows
    n = 18000
    dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D")
    fmt = rng.choice(["iso", "eu", "us"], n, p=[0.6, 0.3, 0.1])
    date_txt = [d.strftime("%Y-%m-%d") if f_ == "iso" else d.strftime("%d/%m/%Y") if f_ == "eu" else d.strftime("%m-%d-%Y") for d, f_ in zip(dates, fmt)]
    qty = rng.choice([1, 2, 3, 4], n, p=[0.6, 0.25, 0.1, 0.05]).astype(object)
    qty[rng.random(n) < 0.01] = -1
    qty[rng.random(n) < 0.015] = None
    pu = np.round(np.exp(rng.normal(3.3, 0.6, n)), 2)
    price_txt = [f"{p:.2f}".replace(".", ",") if rng.random() < 0.3 else f"{p:.2f}" for p in pu]
    cust = rng.integers(1, n0 + 1, n)
    cust[rng.random(n) < 0.02] = 999999                     # unknown customers
    orders = pd.DataFrame({"order_id": np.arange(1, n + 1), "date": date_txt, "customer_id": cust, "product_id": rng.choice(prod["product_id"], n), "quantity": qty, "unit_price": price_txt})
    dups = orders.sample(1200, random_state=3)              # exact duplicates
    near = orders.sample(500, random_state=4).copy(); near["unit_price"] = near["unit_price"].str.replace(",", ".")  # near-duplicates
    orders = pd.concat([orders, dups, near], ignore_index=True).sample(frac=1, random_state=5).reset_index(drop=True)
    return {"orders_export": orders, "customers_crm": customers, "product_catalog": catalog, "product_supplier": supplier,
            "truth_products": truth_products, "truth_customers": truth_customers}


# ------------------------------------------------------------------ large volume (Spark)
def large_volume(n=5_000_000, files=8, seed=4004, folder=None):
    """Writes n transaction rows in `files` Parquet files. Returns the folder."""
    import pyarrow as pa, pyarrow.parquet as pq
    folder = folder or os.path.join(DATA, "large")
    os.makedirs(folder, exist_ok=True)
    rng = np.random.default_rng(seed)
    per = n // files
    for k in range(files):
        days = rng.integers(0, 365, per)
        t = pa.table({
            "transaction_id": np.arange(k * per, (k + 1) * per),
            "date": (np.datetime64("2025-01-01") + days.astype("timedelta64[D]")).astype("datetime64[ms]"),
            "customer_id": rng.integers(1, 200_001, per).astype(np.int64),
            "product_id": rng.integers(1, 501, per).astype(np.int32),
            "store": rng.choice([f"City {chr(65 + j)}" for j in range(10)], per),
            "channel": rng.choice(["Shop", "Website", "Social"], per, p=[0.25, 0.45, 0.30]),
            "amount": np.round(np.exp(rng.normal(3.4, 0.7, per)), 2)})
        pq.write_table(t, os.path.join(folder, f"part-{k:02d}.parquet"))
    return folder


def generate():
    os.makedirs(os.path.join(DATA, "sources"), exist_ok=True)
    reviews().to_csv(os.path.join(DATA, "reviews.csv"), index=False)
    daily_sales().to_csv(os.path.join(DATA, "daily_sales.csv"), index=False)
    for name, df in sources().items():
        df.to_csv(os.path.join(DATA, "sources", name + ".csv"), index=False)


if __name__ == "__main__":
    generate()
    a = pd.read_csv(os.path.join(DATA, "reviews.csv"))
    print("reviews", a.shape, a.rating.value_counts().sort_index().to_dict())
    print(a.sample(4, random_state=0)[["rating", "text"]].to_string(index=False))
