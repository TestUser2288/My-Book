## 8.1 Pareto and ABC analysis

### 8.1.1 An observation, not a law

At the end of the 19th century, the economist Vilfredo Pareto observed that about 80% of a country's land belonged to about 20% of its inhabitants. The **Pareto principle**, or "80/20 rule", has kept his name: *a small share of the causes produces the largest share of the effects*. In business, it comes in many versions: 20% of the products make 80% of the revenue, 20% of the customers 80% of the sales, 20% of the defects 80% of the complaints.

It is an **empirical observation**, not a law: the proportions 80 and 20 are an order of magnitude that is often met, and sometimes very far from reality. Serious analysis does not **assume** the rule, it **measures** it. That is the first job of this chapter.

### 8.1.2 Calculating a Pareto curve

The calculation takes three moves: **rank** the items from largest to smallest, **accumulate** their share of the total value, and **compare** it with the cumulative share of items. The chapter's `pareto` function does these three things. Let us apply it to 2025 revenue by product, by customer, and to the amounts refunded by product.

```python
product_rev = l25.groupby("product_id")["amount"].sum()
customer_rev = l25.groupby("customer_id")["amount"].sum()
returns_2025 = l25[l25["returned"]].merge(ret[["line_id", "refund_amount"]], on="line_id")
refunded = returns_2025.groupby("product_id")["refund_amount"].sum()
curves = {"products (revenue)": O.pareto(product_rev),
          "customers (revenue)": O.pareto(customer_rev), "products (refunds)": O.pareto(refunded)}
for name, d in curves.items():
    top20 = d.loc[d["item_share"] <= 20, "cum_share"].max()
    n80 = int((d["cum_share"] < 80).sum() + 1)
    print(f"{name:20s} {len(d):5d} items | the top 20% make {top20:5.1f}% | "
          f"for 80% of the value: {n80} items ({n80 / len(d) * 100:.0f}%)")
```
<!--output-->
```text
products (revenue)     120 items | the top 20% make  51.0% | for 80% of the value: 56 items (47%)
customers (revenue)   3875 items | the top 20% make  51.8% | for 80% of the value: 1753 items (45%)
products (refunds)     120 items | the top 20% make  53.2% | for 80% of the value: 54 items (45%)
```

**Reading the result.** None of the three curves follows the 80/20 rule. The 20% best-selling products make **51.0%** of revenue, the 20% of customers who spend the most **51.8%**, and the 20% most refunded products **53.2%** of refunds. To reach 80% of revenue, it takes 56 products out of 120 (47%) and 1,753 customers out of 3,875 (45%), counting only the customers who bought in 2025. Concentration exists, but it is closer to "50/20" than to "80/20": the customer base and the catalog are fairly balanced. Checking before believing is exactly the point.

```python hide
O.pareto_curve("ch08-pareto.png", list(curves.values()), "Pareto curves for 2025", list(curves))
```
<!--output-->
```text
figure: ch08-pareto.png
```

![Pareto curves: products, customers, and refunds. The dashed diagonal would represent a perfectly equal distribution; the thin lines mark 20% of the items and 80% of the value.](figures/ch08-pareto.png)

### 8.1.3 ABC analysis

**ABC** analysis turns the curve into **classes for action**. You rank the items by decreasing value and draw two thresholds on the cumulative share, classically 80% and 95%:

- **A**: the items that, taken together, make the first 80 percent of the value;
- **B**: those that bring the next 15 percent;
- **C**: those that bring the last 5 percent.

The `abc_classes` function applies the rule: an item is in A as long as the cumulative share **before it** is below 80%, in B up to 95%, in C after that.

```python
abc = O.abc_classes(product_rev)
total_rev = product_rev.sum()
tab = pd.DataFrame({"products": abc.value_counts(),
                    "share of products %": (abc.value_counts() / len(abc) * 100).round(1),
                    "share of revenue %": (product_rev.groupby(abc).sum() / total_rev * 100).round(1)})
tab = tab.sort_index()
print(tab.to_string())
```
<!--output-->
```text
   products  share of products %  share of revenue %
A        56                 46.7                80.6
B        32                 26.7                14.6
C        32                 26.7                 4.8
```

**Reading the result.** Class A has 56 products (46.7% of the catalog) for 80.6% of revenue; class B, 32 products for 14.6%; class C, 32 products for 4.8%. Class A remains **large**: there is no handful of products to protect, but nearly half of the catalog.

> 💡 **Intuition.** The thresholds 80 and 95 are **conventions**, not constants of nature. What matters is the idea: separating what weighs a lot (to protect), what weighs a fair amount (to monitor), and what weighs little (to question). Changing them (70-90, 85-98) is legitimate, provided you say so.

### 8.1.4 What sets the classes apart

A class is only of interest if it **tells you something**: do its items differ from the others in margin, in returns, in category? (The prices include sales tax at an example rate of 20%: dividing by 1.2 brings revenue back to its value before tax.)

```python
a = l25.assign(abc=l25["product_id"].map(abc))
profile = a.groupby("abc").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                               lines=("line_id", "size"), returns=("returned", "sum"),
                               price=("unit_price", "mean"))
profile["margin rate %"] = (profile["margin"] / (profile["revenue"] / 1.2) * 100).round(1)
profile["return rate %"] = (profile["returns"] / profile["lines"] * 100).round(1)
profile["average price"] = profile["price"].round(1)
print(profile[["margin rate %", "return rate %", "average price"]].to_string())
print(pd.crosstab(a.drop_duplicates("product_id")["abc"],
                  a.drop_duplicates("product_id")["category"]).to_string())
```
<!--output-->
```text
     margin rate %  return rate %  average price
abc                                             
A             38.0            6.3           52.0
B             37.3            6.0           23.0
C             39.6            6.7           10.4
category  Bath  Cookware  Décor  Garden  Home  Stationery
abc                                                      
A            4        12     14      12    14           0
B            9         4      4       4     5           6
C            7         4      2       4     1          14
```

**Reading the result.** The classes **differ neither in margin** (38.0%, 37.3%, and 39.6%) **nor in returns** (6.3%, 6.0%, and 6.7%), but in **average price** (\$52, \$23, and \$10) and in **category**: Stationery supplies 14 of the 32 C products and no A product, whereas Décor and Home bring 14 A products each. The ranking by revenue mostly reflects the **price** of the product.

### 8.1.5 Rank on revenue or on margin?

Ranking by revenue is the default choice, but it is not the most **useful**: a product that makes a lot of revenue at a very low margin weighs less than it seems. We redo the analysis on **margin** and cross the two rankings.

```python
product_margin = l25.groupby("product_id")["margin"].sum()
abc_margin = O.abc_classes(product_margin)
crossed = pd.crosstab(abc.rename("revenue class"), abc_margin.rename("margin class"))
print(crossed.to_string())
change = abc[(abc != abc_margin.reindex(abc.index))]
print("products whose class changes:", len(change), "out of", len(abc))
```
<!--output-->
```text
margin class    A   B   C
revenue class            
A              50   6   0
B               4  26   2
C               0   2  30
products whose class changes: 14 out of 120
```

**Reading the result.** Fourteen products out of 120 change class when you go from revenue to margin: six products that are A in revenue are B in margin, four B are A, two B are C, and two C are B. A large majority stays in its class: here, the two criteria are close, because margin rates vary little from one product to another.

### 8.1.6 Adding the regularity of demand: ABC-XYZ

Two products in the same class A can sell very differently: one sells **steadily** every month, the other in bursts (a peak in December). For managing stock, **regularity** matters as much as volume. **XYZ** analysis classifies products by the **coefficient of variation** of their monthly sales (the standard deviation divided by the mean): X (regular demand), Y (variable), Z (irregular).

```python
monthly = l25.groupby(["product_id", "month"])["quantity"].sum().unstack(fill_value=0)
cv = monthly.std(axis=1) / monthly.mean(axis=1)
xyz = pd.cut(cv, [0, 0.45, 0.60, 10], labels=["X", "Y", "Z"], right=False)
print("coefficient of variation: median", round(cv.median(), 2), "| min", round(cv.min(), 2),
      "| max", round(cv.max(), 2))
print(pd.crosstab(abc.rename("ABC"), xyz.rename("XYZ")).to_string())
```
<!--output-->
```text
coefficient of variation: median 0.48 | min 0.25 | max 0.88
XYZ   X   Y   Z
ABC            
A    23  21  12
B    16   8   8
C    13  13   6
```

**Reading the result.** The monthly demand for the products is fairly regular: the coefficient of variation has a median of 0.48 (from 0.25 to 0.88). Among the 56 A products, 23 are X (regular), 21 Y, and 12 Z (irregular): these twelve products are the ones that need the most planning, whereas AX products are simpler to manage. Irregular does not mean unpredictable: nine of these twelve products peak in December. A known season is handled by ordering earlier; safety stock covers what remains unforeseen.

The thresholds of the coefficient of variation (here 0.45 and 0.60) are chosen **from the observed distribution**: the "classic" thresholds separate nothing when all the products share the same seasonality, as they do here. Crossing the two classifications gives **nine cells**, each calling for a policy: an AX product needs excellent **availability** and lean stock; an AZ product needs safety stock or fast replenishment; a CZ product is a candidate for being dropped or made to order.

### 8.1.7 The pitfalls of ABC analysis

**The period.** A class is a **snapshot**. A product launched during the year, or a seasonal one, is badly classified over twelve months. At the very least, you need to check the **stability** of the classes from one year to the next before deciding.

```python
abc_24 = O.abc_classes(lg[lg["year"] == 2024].groupby("product_id")["amount"].sum())
moves = pd.crosstab(abc_24.rename("2024 class"), abc.reindex(abc_24.index).rename("2025 class"))
print(moves.to_string())
still_a = abc_24[abc_24 == "A"].index.isin(abc[abc == "A"].index)
print(f"A products in 2024 still A in 2025: {still_a.mean():.1%}")
```
<!--output-->
```text
2025 class   A   B   C
2024 class            
A           54   1   0
B            2  30   1
C            0   1  31
A products in 2024 still A in 2025: 98.2%
```

**Reading the result.** Of the 55 A products of 2024, 54 were still A in 2025 (98.2%); two B products move up to A, and one A moves down to B.

Here, the classes are very stable, because the popularity of the products was built to be constant in the simulated data. In real life, changes of class are frequent, and **their number is information in itself** (a fast-moving product range, fashions).

**The thresholds.** The number of products in class A depends on the threshold, sometimes a great deal.

```python
for s in ((70, 90), (80, 95), (90, 98)):
    c = O.abc_classes(product_rev, thresholds=s)
    print("thresholds", s, "->", c.value_counts().sort_index().to_dict())
```
<!--output-->
```text
thresholds (70, 90) -> {'A': 43, 'B': 31, 'C': 46}
thresholds (80, 95) -> {'A': 56, 'B': 32, 'C': 32}
thresholds (90, 98) -> {'A': 74, 'B': 28, 'C': 18}
```

**Reading the result.** The number of products in class A goes from **43** (thresholds 70/90) to **74** (thresholds 90/98): the threshold is a **choice that changes the numbers**, not a detail.

**Products with no history, and ties.** A product with no sales does not appear in the ranking: add it explicitly to class C, unless it has just been launched (in that case, track it separately until it has a history). Two products of equal value on the border between two classes may be treated differently because of the sort order: know it, and write it down.

**Revenue is not value.** We saw it in 8.1.5: a class A in revenue is not always a class A in margin, and the **margin net of costs** (storage, returns, discounts) can change the ranking again. The right criterion depends on the decision to be made.

### 8.1.8 A single number for concentration: the Gini coefficient

Saying "the top 20% make 51%" is telling, but it depends on the 20% threshold. A single number sums up the **whole** curve: the **Gini coefficient**. It compares the cumulative curve with a perfectly equal distribution: it is 0 when all the items weigh the same, and gets closer to 1 when a single item weighs almost everything. (It is twice the area between the diagonal and the Lorenz curve, the "increasing" version of the Pareto curve.)

```python
print("Gini: products (revenue)", round(O.gini(product_rev), 2), "| customers (revenue)",
      round(O.gini(customer_rev), 2), "| products (refunds)", round(O.gini(refunded), 2))
print("landmark: 4 items weighing 1, 1, 1, 1 ->", round(O.gini([1, 1, 1, 1]), 2),
      "| weighing 0, 0, 0, 4 ->", round(O.gini([0, 0, 0, 4]), 2))
```
<!--output-->
```text
Gini: products (revenue) 0.48 | customers (revenue) 0.49 | products (refunds) 0.5
landmark: 4 items weighing 1, 1, 1, 1 -> 0.0 | weighing 0, 0, 0, 4 -> 0.75
```

**Reading the result.** The three concentrations are almost identical (Gini of 0.48, 0.49, and 0.50): moderate, far from the theoretical maximum ($1-1/n$, that is, 0.75 for four items of which only one weighs everything). The four-item landmark helps to read the scale: 0 for an equal distribution, 0.75 when a single item out of four weighs everything.

The Gini coefficient lets you **compare concentrations** between periods, categories, or companies without choosing a threshold. A Gini that climbs from one year to the next signals a growing dependence on a few products or a few customers: a **risk**, not just a statistic.

### 8.1.9 Who are the A customers?

The same analysis applies to customers. Once the classes are built, we look at what sets the A customers apart: purchase frequency, order value, channel.

```python
customer_abc = O.abc_classes(customer_rev)
cl = l25.assign(abc=l25["customer_id"].map(customer_abc))
o25 = orders[orders["year"] == 2025]
n_orders = o25.assign(abc=o25["customer_id"].map(customer_abc)).groupby("abc").size()
by_class = cl.groupby("abc").agg(customers=("customer_id", "nunique"), revenue=("amount", "sum"))
by_class["share of customers %"] = (by_class["customers"] / by_class["customers"].sum() * 100).round(1)
by_class["share of revenue %"] = (by_class["revenue"] / by_class["revenue"].sum() * 100).round(1)
by_class["orders per customer"] = (n_orders / by_class["customers"]).round(2)
by_class["average order value"] = (by_class["revenue"] / n_orders).round(1)
website = cl[cl["channel"] == "Website"].groupby("abc")["amount"].sum()
by_class["website share %"] = (website / by_class["revenue"] * 100).round(1)
print(by_class[["customers", "share of customers %", "share of revenue %"]].to_string())
print(by_class[["orders per customer", "average order value", "website share %"]].to_string())
```
<!--output-->
```text
     customers  share of customers %  share of revenue %
abc                                                     
A         1753                  45.2                80.0
B         1060                  27.4                15.0
C         1062                  27.4                 5.0
     orders per customer  average order value  website share %
abc                                                           
A                   5.38                112.3             46.3
B                   2.08                 90.3             48.7
C                   1.23                 50.5             45.0
```

**Reading the result.** The 1,753 class A customers (45.2% of customers) make 80.0% of revenue, with **5.4 orders per customer** against 2.1 for the B and 1.2 for the C, and an average order value of \$112 against \$90 and \$51. They hardly differ in **channel** (the Website's share ranges from 45% to 49% depending on the class): what makes an A customer is first of all **purchase frequency**, then order value. Building loyalty among those who already order often is therefore an idea to test before trying to draw them to a particular channel. It is not proof: the class is built on the year's spending, and an A customer of 2025 will not necessarily remain one.

### 8.1.10 The long tail: what is the bottom of the catalog worth?

Class C products make **5%** of revenue: should they be dropped? The answer is not in the class, it is in the **basket**. A C product may be bought **with** A products (it completes the order) or **alone**. If you drop a product that customers buy with others, you risk losing the other sales too.

```python
baskets = l25.assign(abc=l25["product_id"].map(abc)).groupby("order_id")["abc"].agg(lambda s: set(s))
with_c = baskets[baskets.map(lambda e: "C" in e)]
amounts = l25.groupby("order_id")["amount"].sum()
print(f"orders with at least one C product: {len(with_c)} out of {len(baskets)} "
      f"({len(with_c) / len(baskets):.1%})")
print(f"among them, also with an A product: {with_c.map(lambda e: 'A' in e).mean():.1%} | "
      f"revenue of these orders: {amounts[with_c.index].sum() / amounts.sum():.1%} of the total")
```
<!--output-->
```text
orders with at least one C product: 4425 out of 12946 (34.2%)
among them, also with an A product: 70.7% | revenue of these orders: 31.7% of the total
```

**Reading the result.** A third of the orders (34.2%) contain at least one C product, and 70.7% of those also contain an A product. These orders represent **31.7%** of total revenue, more than six times the 4.8% that C products weigh themselves: this is the **most** that would be put at stake by dropping the whole of class C, not a forecast, since many customers would still buy the rest. And 70.7% does not prove that C products attract A products: 81.2% of all orders contain an A product.

```python hide
assert round(baskets.map(lambda e: "A" in e).mean() * 100, 1) == 81.2
assert (monthly.loc[abc[(abc == "A") & (xyz == "Z")].index].idxmax(axis=1) == 12).sum() == 9
```

So a C product weighs little **in itself**, but the orders that contain it weigh much more: the decision criterion is not the product's revenue, it is what the shop **would lose** if it disappeared, which a basket analysis (or a test) can measure.

### 8.1.11 From classes to decisions

The following table links each decision to the classes, with the precaution it needs.

| Decision | What the classes say | Precaution |
|---|---|---|
| **Stock** | A: maximum availability, close monitoring; C: minimal stock | Cross with regularity (XYZ) and supplier lead times |
| **Product range** | C (especially CZ): candidates for being dropped | A C product may **attract** or **complete** A products (check the baskets) |
| **Sales effort** | A products and A customers: build loyalty, protect | Do not neglect the B, which can become A |
| **Quality** | Pareto of returns: deal first with the products that concentrate the refunds | Distinguish avoidable returns from returns of convenience |

> ✅ **Key takeaways.** Pareto is something you **measure**: here the 20% best-selling products do not make 80% of revenue. ABC analysis turns it into classes for action; you cross them with **margin** and **regularity**; you check their **stability**; and you do not drop a C product without having looked at what it brings to the basket.

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.4 and exercises 8.1 to 8.6.
