# Chapter 8: ➕ Pareto, ABC Analysis, and Benchmarking

> "Counting everything is pointless: you need to know what counts, and compared with whom."

> 🧭 **Supplementary chapter.** It is optional: the rest of the volume does not rely on it. It presents two **prioritization** tools that are widely used in business: ranking what weighs the most (Pareto, ABC), and seeing where you stand relative to reference points (benchmarking).

The owner comes back with a two-headed question: "*Which products really matter to the shop, and where should I put my energy and my stock? And, deep down, am I doing well compared with the other shops in my industry?*"

The first question is a matter of **concentration**: do a few products, a few customers, make up most of the revenue? The second is a matter of **comparison**: a number is neither good nor bad in itself, only relative to a reference. Both have the same trap: giving a clear-cut, reassuring answer that is **simpler than what the data allow**.

## The path through this chapter

- **8.1 Pareto and ABC analysis**: draw a Pareto curve, test the "80/20" rule on products, customers, and returns, build classes A, B, and C, cross them with margin and with the regularity of demand, and avoid the pitfalls.
- **8.2 Internal and external benchmarking**: compare channels, categories, and months with one another, then the shop with its industry (with **fictitious** data), read a positioning, and decide what to do about a gap.

## The chapter's data

We use the shop's orders, order lines, products, returns, and customers (2023–2025), as well as the website's sessions, the income statement and the balance sheet, the deliveries, and the daily stock to calculate indicators. The file `industry_benchmark.csv` gives, for twelve indicators, a **median** and two **quartiles** for an industry: these numbers are **fictitious**, made up for the exercise, and describe no real industry. All the data are **simulated**; the built-in truth is in the docstring of `build/analysis_data_a3.py`.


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


## 8.2 Internal and external benchmarking

### 8.2.1 Compare yourself, with whom?

An isolated number says almost nothing: is a return rate of 6.3% good? You only know **by comparing it**. *Benchmarking* means seeing where you stand relative to reference points. There are three kinds.

- **Internal**: compare parts of the company with one another (channels, categories, periods). The definitions are the same and the data are close at hand: it is the most **reliable** comparison.
- **External, by industry**: compare with industry statistics (median, quartiles). It places the company in its market, but the definitions and the scopes are rarely identical.
- **Competitive or functional**: compare with a specific competitor, or with the best practice for a function (logistics, for example), even outside the industry. It is richer and harder: the data are missing.

### 8.2.2 Internal benchmarking

Comparing the **channels** with one another reveals differences in behavior without any assumption about the outside world.

```python
a = l25.copy()
orders25 = orders[orders["year"] == 2025]
internal = a.groupby("channel").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                                    lines=("line_id", "size"), returns=("returned", "sum"))
internal["orders"] = orders25.groupby("channel").size()
internal["average order value"] = (internal["revenue"] / internal["orders"]).round(1)
internal["margin rate %"] = (internal["margin"] / (internal["revenue"] / 1.2) * 100).round(1)
internal["return rate %"] = (internal["returns"] / internal["lines"] * 100).round(1)
print(internal[["average order value", "margin rate %", "return rate %"]].to_string())
```
<!--output-->
```text
         average order value  margin rate %  return rate %
channel                                                   
Shop                   103.1           38.0            3.3
Social                 102.4           38.1            6.9
Website                101.6           37.9            8.8
```

**Reading the result.** The three channels have almost the same average order value (from \$101.6 to \$103.1) and the same margin rate (from 37.9% to 38.1%), but **very different return rates**: 3.3% in the Shop, 6.9% on Social, 8.8% on the Website. The internal comparison points straight to the place to look.

In the same way, you can compare **categories** (margin rate, return rate) or **months** (a seasonal index). The rule is to compare what is **comparable**: the average order value of one channel with another, yes; December's revenue with February's, not without correcting for seasonality (chapter 5).

```python
cat = a.groupby("category").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                                lines=("line_id", "size"), returns=("returned", "sum"))
cat["margin rate %"] = (cat["margin"] / (cat["revenue"] / 1.2) * 100).round(1)
cat["return rate %"] = (cat["returns"] / cat["lines"] * 100).round(1)
print(cat[["margin rate %", "return rate %"]].sort_values("return rate %").to_string())
```
<!--output-->
```text
            margin rate %  return rate %
category                                
Stationery           36.9            6.0
Cookware             37.3            6.2
Décor                39.7            6.3
Bath                 35.1            6.3
Home                 37.9            6.3
Garden               38.3            6.6
```

**Reading the result.** The margin rate varies from 35.1% (Bath) to 39.7% (Décor), whereas the return rates of the categories are almost identical (from 6.0% to 6.6%): the difference in returns comes from the **channel**, not from the category.

### 8.2.3 External benchmarking: the industry's numbers

The file `industry_benchmark.csv` gives, for twelve indicators, the industry **median** and its two **quartiles**: a quarter of the companies are below the first quartile, a quarter above the third, half in between. **These numbers are fictitious.** We calculate the shop's indicators for 2025 with the same definition as the file (the chapter's `shop_indicators` function), then we **position** them.

```python
ind = O.shop_indicators(D, 2025)
pos = O.position(ind, industry)
view = pos[["indicator", "value", "industry_median", "quartile_1", "quartile_3", "std_gap",
            "verdict"]].copy()
view[["value", "std_gap"]] = view[["value", "std_gap"]].round(2)
print(view.to_string(index=False))
```
<!--output-->
```text
                        indicator  value  industry_median  quartile_1  quartile_3  std_gap             verdict
   Gross margin rate (before tax)  37.96             38.0        33.0        42.0    -0.01 close to the median
              Return rate (lines)   6.29              5.5         3.5         8.5     0.21 close to the median
              Average order value 102.33             92.0        70.0       118.0     0.29           favorable
          Website conversion rate   4.78              2.6         1.8         3.8     1.47           favorable
         Website share of revenue  46.63             35.0        20.0        50.0     0.52             neutral
    Inventory turnover (per year)   4.23              4.2         3.0         5.8     0.01 close to the median
                    Stockout rate   7.36              4.0         2.0         7.0     0.91         unfavorable
               On-time deliveries  73.47             92.0        86.0        96.0    -2.50         unfavorable
        Customer acquisition cost 115.37             18.0        11.0        27.0     8.21         unfavorable
    Customers active at 12 months  64.58             42.0        30.0        55.0     1.22           favorable
Staff costs as a share of revenue  12.78             24.0        19.0        29.0    -1.51           favorable
```

**Reading the result.** Four indicators are favorable (average order value, website conversion, active customers, staff costs), three are close to the median (margin, returns, turnover), one is neutral (Website share), and three are unfavorable: the stockout rate, on-time deliveries, and the acquisition cost. The largest gaps are those of the **acquisition cost** (+8.2 standard deviations) and **on-time deliveries** (−2.5), then, tied, the **staff costs** (−1.5) and **conversion** (+1.5): values this extreme are suspicious before they are spectacular (8.2.5).

For each indicator, we read three things: **where** the shop stands (below the first quartile, within the range, above the third), **by how much** (the **standardized gap**: the gap to the median divided by a robust standard deviation, estimated by the interquartile range divided by 1.349; a gap of 1 means "one standard deviation above the median"), and **in which direction** it is good or bad. The direction is essential: a return rate **lower** than the median is favorable, a **lower** conversion is unfavorable, and the Website's share of revenue is a matter of **strategy**, neither good nor bad.

The missing indicator is the **email unsubscribe rate**: we have no data on unsubscribes, and this is a good example of a comparison that is **impossible** for want of a measurement. We do not make it up.

### 8.2.4 Reading a positioning

A table of a dozen rows is hard to read; a figure helps. The "radar" chart (spider web) is popular but misleading: the order of the axes changes the shape, and the areas have no meaning. We prefer an **interquartile band** per indicator, with the shop's value as a dot.


![Positioning of the shop relative to the industry: for each indicator, the blue band is the industry's interquartile range (from the first to the third quartile), the gray line is the median, and the dot is the shop's value, green if favorable, red if unfavorable, orange if neutral, blue if close to the median. The acquisition cost, far too large for the scale, is brought back to the edge of the figure: its real gap is given in the table.](figures/ch08-positioning.png)

### 8.2.5 Comparability: three "gaps" that are gaps in definition

Before concluding that the shop is "very good" or "very bad" on an indicator, you must check that you are **comparing the same thing**. Three indicators in the table above are suspicious.

- The **customer acquisition cost**: the shop calculated it by dividing the **whole** marketing budget (including loyalty actions and emails to existing customers) by the number of **new** customers who signed up during the year. The industry may calculate it by paid channel, or on the customers **actually acquired** through advertising. The numerator and the denominator are not the same. (Exercise 8.8 in the workbook shows that a narrower definition does not, for all that, bring the number closer to the median: a gap can be **both** partly artificial and partly real.)
- **On-time deliveries**: the proportion depends on the **promised time**. The shop promises six days; a competitor that promises ten days will be "on time" more often, without delivering any faster.
- **Staff costs as a share of revenue**: the shop's income statement contains only its own salaries, whereas an industry number generally includes all of a company's staff costs, warehouse and head office included.

```python
view2 = pos.set_index("indicator")[["value", "industry_median"]].round(1)
view2["ratio to the median"] = (view2["value"] / view2["industry_median"]).round(2)
print(view2.loc[["Customer acquisition cost", "On-time deliveries",
                 "Staff costs as a share of revenue"]].to_string())
```
<!--output-->
```text
                                   value  industry_median  ratio to the median
indicator                                                                     
Customer acquisition cost          115.4             18.0                 6.41
On-time deliveries                  73.5             92.0                 0.80
Staff costs as a share of revenue   12.8             24.0                 0.53
```

**Reading the result.** The acquisition cost is **6.4 times** the industry median, on-time deliveries 80% of the median, staff costs 53%. These are the three indicators furthest from it, and they are also three indicators whose **definition** differs: before concluding that there is a problem (or a feat), the definition has to be aligned.

Other checks are systematic: the **period** (twelve rolling months or a calendar year?), the **size** (a shop with a few hundred thousand dollars of revenue compares poorly with a chain), the **scope** (all channels or only the web?), and the **source** (who produced the industry's numbers, on which sample?).

### 8.2.6 What should you do about a gap with the industry?

A gap with the industry is a **question**, not a verdict. Three filters, in order.

1. **Is it comparable?** If the definition differs, correct the definition before worrying.
2. **Does it matter, and in which direction?** An unfavorable gap of a fraction of a standard deviation on a secondary indicator does not deserve an action. An unfavorable gap of more than one standard deviation on a central indicator does.
3. **Can you act on it?** Then move on to the tools of chapter 7: break down, form hypotheses, test.

```python
priority = pos[pos["verdict"] == "unfavorable"].assign(size=lambda d: d["std_gap"].abs())
priority = priority.sort_values("size", ascending=False)
print(priority[["indicator", "std_gap", "position"]].round(2).to_string(index=False))
```
<!--output-->
```text
                indicator  std_gap               position
Customer acquisition cost     8.21 above the 3rd quartile
       On-time deliveries    -2.50 below the 1st quartile
            Stockout rate     0.91 above the 3rd quartile
```

**Reading the result.** The three unfavorable gaps are the acquisition cost (8.21 standard deviations), on-time deliveries (−2.50), and the stockout rate (0.91). The first two are the ones whose definition is suspicious (8.2.5); the third, **7.4%** of product-days out of stock against a median of 4.0% and a third quartile of 7.0%, is the least suspicious (even though it is measured only on the twenty products whose stock is tracked), and it agrees with the finding of chapter 7 (stockouts concentrated in November and December). It is the natural candidate for a deeper analysis.

This list ranks the **unfavorable** gaps, but it does not take comparability into account: it is up to you to set aside those that come from a different definition (8.2.5) before turning them into an action plan.

> ⚠️ **Pitfall.** "Being at the median" is not a goal. A shop may have good strategic reasons to be **above** the industry on one indicator (faster delivery that costs more) and **below** it on another. Benchmarking **informs** choices, it does not **replace** them.

### 8.2.7 Comparing yourself with yourself over time

The most honest reference is still **yourself last year**: same definition, same scope. We compare the 2025 indicators with those of 2024 (when the data exist for both years).

```python
i24, i25 = O.shop_indicators(D, 2024), O.shop_indicators(D, 2025)
evo = i24.merge(i25, on=["indicator", "direction"], suffixes=(" 2024", " 2025")).dropna()
evo["change %"] = (evo["value 2025"] / evo["value 2024"] - 1).mul(100).round(1)
evo["reading"] = np.where(evo["direction"] == 0, "neutral",
                          np.where(np.sign(evo["change %"]) * evo["direction"] > 0, "favorable",
                                   "unfavorable"))
print(evo[["indicator", "value 2024", "value 2025", "change %",
           "reading"]].round(1).to_string(index=False))
```
<!--output-->
```text
                        indicator  value 2024  value 2025  change %     reading
   Gross margin rate (before tax)        36.2        38.0       4.9   favorable
              Return rate (lines)         5.8         6.3       7.8 unfavorable
              Average order value        98.9       102.3       3.5   favorable
         Website share of revenue        42.2        46.6      10.4     neutral
    Inventory turnover (per year)         4.3         4.2      -1.9 unfavorable
               On-time deliveries        73.6        73.5      -0.1 unfavorable
        Customer acquisition cost        90.1       115.4      28.1 unfavorable
    Customers active at 12 months        64.8        64.6      -0.4 unfavorable
Staff costs as a share of revenue        13.1        12.8      -2.4   favorable
```

**Reading the result.** The margin rate improves from 36.2% to 38.0% (+1.8 points, that is, +4.9% in relative terms) and the average order value from \$98.9 to \$102.3 (+3.5%); the Website's share gains more than four points. But the return rate **gets worse** (from 5.8% to 6.3%, and more than half of this rise comes from the growing weight of the Website, where returns are more frequent), the **acquisition cost** rises by 28% (from \$90 to \$115), and on-time deliveries **stagnate** (73.6%, then 73.5%). The table labels the slightest decline "unfavorable": changes of −0.1% or −0.4% are only noise. Unlike the gap with the industry, this rise in the acquisition cost is a comparison with **the same definition**: it is a signal to take seriously, far more than the difference in level with an industry median.


An indicator that **gets worse** while it is "good" relative to the industry calls for vigilance; an indicator that is "bad" but **improving** calls for monitoring rather than an emergency plan. Position (the industry) and trajectory (yourself) are read **together**.

### 8.2.8 A benchmark dashboard

A comparison that is never repeated is useless. Turn it into a simple **dashboard**, updated every quarter, with **five columns**: the indicator (and its written definition), the shop's value, the reference (industry, previous year), the verdict (favorable, unfavorable, close, neutral), and the **owner** of the indicator, the person who answers for it. Two rules keep it useful: **few** indicators (eight to twelve, as here) so that people really read them, and a periodic **review** of the definitions, because an indicator whose definition drifts silently makes every comparison wrong.

### 8.2.9 Best practices and limits

- **Write down the definitions** of each indicator (numerator, denominator, period, scope) before comparing.
- **Compare distributions**, not just averages: the median and the quartiles tell you where you stand among the others.
- **Keep the internal comparison** as the main reference: it is the most reliable and the most actionable.
- **Date** the external numbers and cite their source; when in doubt, ask for the definition.
- **Limits**: industry statistics lump together very different companies; a comparison at one point in time says nothing about the **trajectory**; and a "better" indicator is not always a **cause** of better results.

> ✅ **Key takeaways.** Compare **internally** first, then with the **industry** and its quartiles. Read the position, the **standardized gap**, and the **direction**. Before concluding, check that you are comparing the **same definition**, the same period, and the same scope: several "gaps" come from the definition, not from performance.

> 📒 **Practice.** Workbook, chapter 8: application 8.5 and exercises 8.7 to 8.9.


## Chapter 8 summary

You can now:

- **draw and read** a Pareto curve, and **test** the 80/20 rule on products, customers, and returns instead of assuming it;
- **build** an ABC analysis (classes at 80% and 95% of the value), characterize the classes, **cross** them with margin and with the regularity of demand (ABC-XYZ), and check their **stability** and their sensitivity to the thresholds;
- **link** the classes to decisions (stock, product range, sales effort, quality), knowing the precautions each one needs;
- **compare internally** (channels, categories, months), then **with the industry** (median, quartiles, standardized gap, favorable or unfavorable direction), and **check comparability** (definitions, promised time, scope) before concluding;
- **turn** a gap with the industry into a question, then into an action plan with the tools of chapter 7.

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.5 and exercises 8.1 to 8.9.

The common thread fits in one sentence: **prioritizing means measuring concentration and knowing where you stand, but with definitions and thresholds that you write down**. A rule like "80/20" or an industry median is only worth something if you know what it measures.
