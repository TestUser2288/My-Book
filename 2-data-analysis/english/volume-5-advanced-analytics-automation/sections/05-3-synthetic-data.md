## 5.3 Generating Synthetic Data

Sometimes you need data that **look like** the real ones without **being** the real ones: to test a loading pipeline (Chapter 2), to fill a demonstration dashboard, to prepare an exercise, to check a query before launching it on production. A language model seems made for this ("generate a hundred plausible orders for me"). This section shows why it is tempting, what you really get, and how to **measure** the quality of a synthetic dataset before using it.

```python hide
real = O.load_real(con)
real["order_date"] = pd.to_datetime(real["order_date"])
cat = pd.read_csv(os.path.join(os.environ["DATA"], "products.csv"))
s_rules = O.synthetic_rules(real, cat)
s_naive = O.synthetic_naive(real, cat)
s_copy = O.synthetic_noisy_copy(real)
```

### 5.3.1 What a synthetic dataset is for, and what it is not for

The legitimate uses fit in three words: **test**, **show**, **learn**. Test, because a pipeline must be tried on data whose content you control, edge cases included. Show, because a dashboard mock-up must not expose real customers. Learn, because an exercise needs a shared dataset with no confidentiality at stake. That is precisely the case of **all the data in this book**.

It is **not** for drawing conclusions about the real world. A synthetic dataset contains only what its generator put into it: you can "discover" in it only what was programmed there. Nor does it, by default, **protect** personal data: we will see this in 5.3.4.

> 💡 **Intuition.** A synthetic dataset is an architect's model: useful for checking that the door is wide enough, useless for knowing whether the house will stand up to the winter.

### 5.3.2 A rule-based generator

The reliable method is a **generator that you write**, in which every rule is explicit. For the shop, the rules can be read in the aggregates of the real data: each month's share of the orders (the seasonality), each channel's share, the number of items per order, the quantity per line. The product catalog is not personal data; we reuse it as it is.

```python
o = real.drop_duplicates("order_id")
month_share = o["order_date"].dt.month.value_counts(normalize=True).sort_index()
print("month:", (100 * month_share).round(1).to_dict())
print("channel:", (100 * o["channel"].value_counts(normalize=True)).round(1).to_dict())
```
<!--output-->
```text
month: {1: 7.3, 2: 5.9, 3: 7.4, 4: 7.2, 5: 8.7, 6: 7.7, 7: 7.3, 8: 6.0, 9: 8.2, 10: 8.4, 11: 11.7, 12: 14.1}
channel: {'Shop': 46.7, 'Website': 42.5, 'Social': 10.8}
```

We then draw each order according to these proportions, its items from the catalog, and its customer from a distribution where a few customers are very active and many are occasional. Each row **refers to** an order and a product that exist: **integrity** is guaranteed by construction, which a language model does not do reliably over thousands of rows.

```python
print(s_rules.head(5).to_string(index=False))
print(f"{len(s_rules):,} rows, {s_rules['order_id'].nunique():,} orders")
```
<!--output-->
```text
 order_id  customer_id order_date channel  product_id  quantity  unit_price  amount
        1            6 2024-10-18 Website           9         1        42.9    42.9
        1            6 2024-10-18 Website          97         1         7.9     7.9
        1            6 2024-10-18 Website           1         1        42.9    42.9
        1            6 2024-10-18 Website          28         1        48.9    48.9
        2            8 2024-04-04    Shop          37         1        36.9    36.9
13,832 rows, 6,000 orders
```

### 5.3.3 Having a language model write the rows

Now let us see what the other method gives. We asked the small local model to continue a CSV file after one sample row. Here is what it produced (recorded output).

```python
print(outputs["csv_rows"]["prompt"].strip())
print("\n".join(outputs["csv_rows"]["text"].strip().splitlines()[:6]))
```
<!--output-->
```text
customer,order_date,channel,amount
12,2024-03-02,Website,38.50
12,2024-03-02,Website,38.50
12,2024-03-02,Website,38.50
12,2024-03-02,Website,38.50
12,2024-03-
```

This tiny model merely repeats the sample row: it is an extreme case. But the underlying problem does not depend on the size of the model: you get **rows**, never a **distribution** that you control. A more capable model produces rows that are more varied and more plausible, without the overall distribution being the one you wanted. For a dataset of several thousand rows, you often observe (and this is to be **checked on your own outputs**, with the battery of tests below):

- a **hidden regularity**: rounded amounts, the same prices repeated, dates spread too evenly;
- no **seasonality**, and none of the dependencies of real data (a promo code that sets the discount of every line of an order);
- **integrity constraints** respected over ten rows, forgotten over ten thousand (keys that do not exist, duplicates);
- sometimes, the **copying of real data** the model has memorized.

To illustrate these defects without attributing them to a model, we programmed an **imitation**: a "naive" generator that spreads the dates evenly, draws prices from seven round values, and draws uniform quantities. **It is not the output of a model**; it is a caricature of classic defects, used to check that our tests catch them. Here is the **battery**: five quality checks, each with its threshold.

```python
def read(df):
    b = O.battery(df, real, cat["product_id"])
    return (b["measure"] + b["passed"].map({True: " ✔", False: " ✘"})).to_numpy()
checks = O.battery(s_rules, real, cat["product_id"])
bat = pd.DataFrame({"threshold": checks["threshold"].to_numpy(), "rules": read(s_rules),
                    "naive": read(s_naive), "noisy copy": read(s_copy)}, index=checks["check"])
print(bat.to_string())
```
<!--output-->
```text
                           threshold    rules    naive noisy copy
check                                                            
referential integrity             0%   0.0% ✔   0.0% ✔     0.0% ✔
amounts (KS distance)         < 0.05  0.030 ✔  0.399 ✘    0.019 ✔
seasonality (correlation)     > 0.80   0.99 ✔  -0.23 ✘     0.99 ✔
distinct prices (real: 64)      ≥ 32     64 ✔      7 ✘       64 ✔
leak of real rows               < 1%   0.0% ✔   0.0% ✔    95.0% ✘
```

The **KS distance** (Kolmogorov-Smirnov) is the largest gap between the two cumulative distributions: 0 when they are identical, 1 when they have nothing in common. The rule-based dataset passes all five checks; the naive one fails all those that concern the shape of the data; the noisy copy (which we present below) passes the shape checks with flying colors, and fails the last one. The charts show the same thing as the numbers.

```python hide
F.fig_synth(real, {"rules": s_rules, "naive (imitation)": s_naive})
```
<!--output-->
```text
figure: ch05-synthetic.png
```

![Amounts, unit prices, and seasonality: the real data (gray), the rule-based dataset (blue), and the naive imitation (orange).](figures/ch05-synthetic.png)

> 🧭 **In practice: use the model to write the generator, not the rows.** A language model is very good at writing the **code** of a generator ("write a function that draws orders with this seasonality"), which you read through, run, and test with the battery. You then have a dataset that is reproducible (fixed seed), large, and whose every rule is known.

### 5.3.4 A synthetic dataset is not automatically anonymous

There is an opposite temptation: start from the **real** rows and "shuffle them a little" to produce a "synthetic" dataset that can be shared. Our third dataset does exactly that: it copies 30% of the real rows, shifting the dates by two days at most and the amounts by about 1%. Its distributions are almost perfect, since they are the real ones. The last check of the battery measures the **leak**: what share of the rows is almost identical to a real row (same customer, same product, same channel, date within three days, amount within 2%)?

```python
sets = {"rules": s_rules, "naive": s_naive, "noisy copy": s_copy}
print({name: O.battery(df, real, cat["product_id"]).iloc[4]["measure"] for name, df in sets.items()})
```
<!--output-->
```text
{'rules': '0.0%', 'naive': '0.0%', 'noisy copy': '95.0%'}
```

Almost all the rows of the "noisy copy" (95%) can therefore be **found again** in the real data: anyone who knows a customer and one purchase can link them. Remember three rules.

1. **A synthetic dataset that starts from the real rows inherits their sensitivity.** Treat it like the original data as long as you have not **measured** the leak.
2. **The right method is to model aggregates** (like the rule-based generator) and draw new rows, rather than alter the old ones.
3. **No single test proves anonymity.** Formal methods exist (differential privacy, for example), at the cost of some precision; they are a matter for data science and for legal experts, not for a well-written prompt.

### 5.3.5 When to use it, and how to say so

A **useful** synthetic dataset has three properties: you know **how** it was produced (seed, rules, version), you have **measured** its resemblance on the points that matter for the use (a dashboard demo does not need the same fidelity as a load test), and you **label** it as synthetic in the file name and in the documentation. A synthetic dataset that circulates without a label always ends up being taken for the real one.

> ✅ **Key takeaways.** To test, show, and learn, a synthetic dataset is excellent **provided you measure it**. Have the model write the **generator**, not the rows; check **integrity, distributions, seasonality, and leaks**; and never confuse "synthetic" with "anonymous."

> 📒 **Practice.** Workbook, chapter 5: application 5.5 (write and test a generator) and exercises 5.8 and 5.9.
