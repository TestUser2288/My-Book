"""The shop's SQLite database (chapter 5): section 5.1.3 prints an excerpt of this code.
Usage: from shop_db import build_shop; con = build_shop()   (reads data/orders.csv)"""
import sqlite3

import numpy as np
import pandas as pd


def build_shop(csv_path="data/orders.csv"):
    rng = np.random.default_rng(2025)
    cmd = pd.read_csv(csv_path)                       # the 400 orders from chapter 3
    n = len(cmd)

    # ---- catalog: 4 categories, 16 products (prices in $) --------------------------
    categories = ["Pottery", "Textiles", "Jewelry", "Cosmetics"]
    products = [
        ("Decorative plate", 1, 45), ("Ceramic bowl", 1, 18),
        ("Hand-painted vase", 1, 65), ("Large serving platter", 1, 38),
        ("Cotton throw", 2, 28), ("Small rug", 2, 120),
        ("Silk scarf", 2, 55), ("Embroidered pouch", 2, 22),
        ("Silver ring", 3, 48), ("Pendant", 3, 35),
        ("Beaded bracelet", 3, 15), ("Earrings", 3, 42),
        ("Olive oil soap", 4, 6), ("Scented water", 4, 14),
        ("Body oil", 4, 24), ("Scented candle", 4, 20),
    ]
    prices = np.array([p[2] for p in products], dtype=float)

    # ---- dates: 400 orders over 2025, more of them in summer and at the end of the year ------
    days = pd.date_range("2025-01-01", "2025-12-31")
    month_weights = np.array([0.8, 0.7, 0.9, 1.0, 1.0, 1.2, 1.4, 1.4, 1.0, 0.9, 1.3, 1.9])
    p_day = month_weights[days.month - 1]
    dates = np.sort(rng.choice(days, size=n, p=p_day / p_day.sum()))   # increasing id = chronological

    # ---- customers: 80 registered (14 without an order: 8 by design, 6 by chance) ---------------------
    first_names = ["Alex", "Sam", "Leah", "Noah", "Mia", "Hugo", "Zoe", "Eli", "Lou", "Jules",
               "Nina", "Theo", "Lina", "Adam", "Ines", "Wes", "Elsa", "Luke", "Anna", "Paul"]
    last_names = ["Martin", "Bennett", "Davis", "Moore", "Hughes", "Smith", "Miller", "Kelly",
            "Garcia", "Reed", "Foster", "Green", "Evans", "Brown", "Morgan", "Harris"]
    cities = ["City H", "City C", "City A", "City F", "City G", "City E", "City B", "City D"]
    city = rng.choice(cities, size=80, p=[0.22, 0.12, 0.10, 0.14, 0.12, 0.10, 0.10, 0.10])
    local = np.isin(city, ["City H", "City C", "City A"])            # the store is in City H
    weights = rng.gamma(1.5, 1.0, size=80)                               # a few more loyal customers
    weights[rng.choice(80, size=8, replace=False)] = 0                   # registered but never active
    customer = np.empty(n, dtype=int)
    for i, c in enumerate(cmd["channel"]):
        w = weights * (local if c == "Shop" else 1)
        customer[i] = rng.choice(80, p=w / w.sum())
    first_order = pd.Series(dates).groupby(customer).min()                  # each customer's first order
    signup = np.array([first_order[k] - pd.Timedelta(days=int(rng.integers(0, 25))) if k in first_order.index
                      else rng.choice(days) for k in range(80)], dtype="datetime64[ns]")
    order_idx = np.argsort(signup, kind="stable")                           # renumber: increasing id = signup order
    new_id = np.empty(80, dtype=int); new_id[order_idx] = np.arange(80)
    customer = new_id[customer]
    customers = []
    for rank, k in enumerate(order_idx):
        first, last = rng.choice(first_names), rng.choice(last_names)
        phone = None if rng.random() < 0.2 else f"{rng.choice([1, 2, 3, 4, 5, 6, 7, 9])}{rng.integers(100000, 999999)}"
        referrer = int(rng.integers(1, rank + 1)) if rank >= 3 and rng.random() < 0.35 else None
        customers.append((rank + 1, first, last, city[k], str(signup[k])[:10], phone, referrer))

    # ---- order lines: each order's total must match its amount -
    lines = []
    for i in range(n):
        target, best = cmd["amount"][i], None
        for _ in range(150):                                           # look for a plausible basket
            k = int(rng.choice([1, 2, 3], p=[0.55, 0.3, 0.15]))
            prod = rng.choice(16, size=k, replace=False)
            qty = rng.choice([1, 2, 3], size=k, p=[0.7, 0.22, 0.08])
            qty[-1] = 1                                                # the last line absorbs the rounding
            f = target / (prices[prod] * qty).sum()                       # ratio of price paid to list price
            if best is None or abs(np.log(f)) < abs(np.log(best[0])):
                best = (f, prod, qty)
        f, prod, qty = best
        paid = np.round(prices[prod] * f, 2)                               # price paid: promotions, price changes
        paid[-1] = np.round((target - (paid[:-1] * qty[:-1]).sum()) / qty[-1], 2)
        for p_, q_, u_ in zip(prod, qty, paid):
            lines.append((i + 1, int(p_) + 1, int(q_), float(u_)))

    # ---- create the database (in memory) ---------------------------------------------
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript("""
    CREATE TABLE categories (category_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
        category_id INTEGER NOT NULL REFERENCES categories(category_id),
        list_price REAL NOT NULL CHECK (list_price > 0));
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY, first_name TEXT NOT NULL, last_name TEXT NOT NULL, city TEXT NOT NULL,
        signup_date TEXT NOT NULL, phone TEXT,
        referrer_id INTEGER REFERENCES customers(customer_id));
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
        order_date TEXT NOT NULL,
        channel TEXT NOT NULL CHECK (channel IN ('Social', 'Website', 'Shop')),
        amount REAL NOT NULL, delivery_days INTEGER NOT NULL,
        satisfaction INTEGER CHECK (satisfaction BETWEEN 1 AND 5));
    CREATE TABLE order_lines (
        order_id INTEGER NOT NULL REFERENCES orders(order_id),
        product_id INTEGER NOT NULL REFERENCES products(product_id),
        quantity INTEGER NOT NULL CHECK (quantity > 0), unit_price REAL NOT NULL,
        PRIMARY KEY (order_id, product_id));
    """)
    con.executemany("INSERT INTO categories VALUES (?, ?)", list(enumerate(categories, 1)))
    con.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", [(i + 1, *p) for i, p in enumerate(products)])
    con.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?)", customers)
    con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [(i + 1, int(customer[i]) + 1, str(dates[i])[:10], cmd.channel[i], float(cmd.amount[i]),
                      int(cmd.delivery_days[i]), int(cmd.satisfaction[i])) for i in range(n)])
    con.executemany("INSERT INTO order_lines VALUES (?, ?, ?, ?)", lines)
    con.commit()
    return con
