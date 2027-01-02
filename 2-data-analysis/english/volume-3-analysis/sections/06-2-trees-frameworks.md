## 6.2 Metric trees and frameworks

An overall number (revenue, margin) moves for **several reasons at once**. A **metric tree** breaks it down into simpler factors: when the number changes, the tree shows **which branch to search**. This section builds the shop's trees, then reviews the best-known frameworks, which are ways of organizing several trees.

### 6.2.1 A multiplicative tree: sessions × conversion × order value

The first classic breakdown in e-commerce: website revenue is the **product** of three factors.

$$\text{website revenue}=\underbrace{\text{sessions}}_{\text{traffic}}\times\underbrace{\frac{\text{orders}}{\text{sessions}}}_{\text{conversion}}\times\underbrace{\frac{\text{revenue}}{\text{orders}}}_{\text{average order value}}.$$

It is an **identity**: cancel the fractions, and the product gives back revenue, to the dollar. Let us check it on the 2025 data.

```python
site = x25[x25["channel"] == "Website"]
sessions, orders, revenue = len(d["sess"]), site["order_id"].nunique(), site["amount"].sum()
conversion, order_value = orders / sessions, revenue / orders
print("sessions:", sessions, "| conversion:", round(conversion * 100, 3), "% | average order value: $",
      round(order_value, 2))
print("product: $", round(sessions * conversion * order_value, 2), "| website revenue: $",
      round(revenue, 2))
```
<!--output-->
```text
sessions: 127022 | conversion: 4.785 % | average order value: $ 101.63
product: $ 617715.45 | website revenue: $ 617715.45
```

The equality is exact, as it must be. Each factor corresponds to **a family of actions** and to **a team**: traffic is a matter of acquisition (advertising, search ranking, email), conversion of the website's usability and of the offer, and the average order value of the product range, prices, and add-on sales. When revenue falls, you no longer ask "why?" but **"which of the three factors fell?"**.

![The tree of website revenue in 2025: three factors whose product gives back revenue exactly. Traffic is itself a sum (an additive tree) of sources.](figures/ch06-revenue-tree.png)

```python hide
O.fig_tree(d)
assert sessions == 127022 and round(conversion * 100, 3) == 4.785 and round(order_value, 2) == 101.63 and round(revenue, 2) == 617715.45
assert abs(sessions * conversion * order_value - revenue) < 1e-6
```
<!--output-->
```text
figure: ch06-revenue-tree.png
```

The "sessions" factor breaks down in turn, but **additively**: total traffic is the sum of its sources (organic 34%, direct 28%, paid 14%, social 12%, email 7%, referral 5%). Trees therefore mix **products** (read as percentage changes) and **sums** (read as contributions in dollars).

### 6.2.2 Additive trees, and the margin tree

An **additive** tree cuts a total into parts that add up: revenue by channel, by category, by month. Its reading rule is simple: the change in the total is the **sum of the changes** in the branches. Here is the change from 2024 to 2025 by channel.

```python
x24 = d["x"][d["x"]["year"] == 2024]
t = pd.concat([x24.groupby("channel")["amount"].sum().rename("2024"),
               x25.groupby("channel")["amount"].sum().rename("2025")], axis=1)
t["change ($)"] = t["2025"] - t["2024"]
t["share of change"] = (t["change ($)"] / t["change ($)"].sum() * 100).round(0)
print(t.round(0).astype(int).to_string())
print("total: $", round(t["change ($)"].sum()))
```
<!--output-->
```text
           2024    2025  change ($)  share of change
channel                                             
Shop     558143  560974        2831                2
Social   128787  146074       17287               13
Website  502531  617715      115184               85
total: $ 135303
```

(The rows are rounded to the dollar, hence the one-dollar gap with the total. The table reads without any calculation: the **website** explains 85% of the rise in revenue, the shop almost none of it.)

```python hide
assert round(t["change ($)"].sum()) == 135303
assert list(t["share of change"].astype(int)) == [2, 13, 85]
cat = pd.concat([x24.groupby("category")["amount"].sum().rename("a"), x25.groupby("category")["amount"].sum().rename("b")], axis=1)
cat["e"] = cat["b"] - cat["a"]
assert cat["e"].round(0).astype(int).to_dict() == {"Bath": 10193, "Cookware": 16127, "Décor": 23669, "Garden": 44245, "Home": 36014, "Stationery": 5054}
```

By category, the rise comes mainly from **Garden** (+\$44,245) and **Home** (+\$36,014), then from Décor (+\$23,669), Cookware (+\$16,127), Bath (+\$10,193), and Stationery (+\$5,054).

The same exercise works for **margin**: a margin is a product of three factors, like revenue.

$$\text{gross margin}=\text{orders}\times\underbrace{\text{average order value before tax}}_{\text{items}\times\text{average price}}\times\text{margin rate}.$$

In 2025, the 12,946 orders, an average order value before tax of \$85.27, and a margin rate of 37.96% give back the gross margin of \$419,017 (an identity to check in the workbook, application 6.3). As with the website, we now know that margin can move because we sell **more often** (orders), **more each time** (order value), or **better** (margin rate: prices, purchase costs, discounts, and the **mix**, meaning how sales are spread across products).

Let us apply the same logic to the **change in margin** between 2024 and 2025. Three factors, three effects: we value each effect by replacing the factors one by one, from their 2024 value to their 2025 value, in order (orders, then order value before tax, then margin rate).

```python
m24, m25 = x24["margin_bt"].sum(), x25["margin_bt"].sum()
n24, n25 = x24["order_id"].nunique(), x25["order_id"].nunique()
h24, h25 = x24["amount"].sum() / 1.2 / n24, x25["amount"].sum() / 1.2 / n25
t24, t25 = m24 / (x24["amount"].sum() / 1.2), m25 / (x25["amount"].sum() / 1.2)
e_volume, e_value, e_rate = (n25 - n24) * h24 * t24, n25 * (h25 - h24) * t24, n25 * h25 * (t25 - t24)
print("change in margin: $", round(m25 - m24), "= volume", round(e_volume), "+ order value",
      round(e_value), "+ margin rate", round(e_rate))
```
<!--output-->
```text
change in margin: $ 60450 = volume 27270 + order value 13517 + margin rate 19662
```

Gross margin gains **\$60,450**: \$27,270 thanks to volume, \$13,517 thanks to order value, and **\$19,662 thanks to the margin rate** (from 36.2% to 38.0%). The last effect is the most interesting: is the shop selling better products, with fewer discounts? Check before you believe it. Catalog prices went up by 3% on January 1, 2025, and our table gives only one purchase cost per product, the same for both years. At 2024 prices, the margin rate of 2025 would have been 36.1%: the gain comes **from the price increase**, not from the mix or the discounts. The tree **located** the change; it took one more calculation to understand it, and chapter 7 gives the method.

```python hide
assert [round(v) for v in (m25 - m24, e_volume, e_value, e_rate)] == [60450, 27270, 13517, 19662]
assert abs(m25 - m24 - e_volume - e_value - e_rate) < 1e-6 and (round(t24 * 100, 1), round(t25 * 100, 1)) == (36.2, 38.0)
assert round((1 - (1 - t25) * 1.03) * 100, 1) == 36.1     # margin rate of 2025 at 2024 prices (costs unchanged)
```

### 6.2.3 Reading the tree to locate a change

When a number moves, the tree lets you **split the change** between the factors. For a product of two factors, $\text{revenue}=n\times p$, the change between two years splits as follows:

$$\Delta\text{revenue}=\underbrace{(n_{25}-n_{24})\,p_{24}}_{\text{volume effect}}+\underbrace{n_{25}\,(p_{25}-p_{24})}_{\text{order value effect}}.$$

(We chose to value the volume effect at the previous year's average order value, and the order value effect at the new year's volume: the sum gives back the change exactly, with nothing left over.)

```python
n24, n25 = x24["order_id"].nunique(), x25["order_id"].nunique()
p24, p25 = x24["amount"].sum() / n24, x25["amount"].sum() / n25
volume, value = (n25 - n24) * p24, n25 * (p25 - p24)
print("change in revenue: $", round(x25["amount"].sum() - x24["amount"].sum()), "= volume",
      round(volume), "+ order value", round(value))
```
<!--output-->
```text
change in revenue: $ 135303 = volume 90463 + order value 44840
```

Of the \$135,303 of growth, **two thirds** (\$90,463) come from more orders, **one third** (\$44,840) from larger orders. This is the starting point of a **variance analysis** (the subject of supplementary chapter 7): the tree tells you **where** the change is; it does not yet tell you **why**. For the *why*, you need hypotheses and tests (chapters 2 and 3).

> 🧪 **Remark.** There are several ways to split a change between two factors: valuing the volume effect at the new year's order value would give a slightly different split. What matters is to **choose a convention, write it down**, and stick to it; the tree is there to **locate**, not to attribute to the dollar.

### 6.2.4 The frameworks

A complete dashboard covers several trees: a framework helps you **forget nothing** and **balance** the points of view. Here are four widely used frameworks, summarized and then applied to the shop; none of them is "the right one": they are **lenses for reading** a business.

| Framework | Principle | Applied to the shop |
|---|---|---|
| **Balanced scorecard** | four points of view: finance, customers, internal processes, learning | margin; active customers; on-time deliveries, stockouts; training of the sales team |
| **AARRR** ("pirate metrics") | five stages of the customer journey: acquisition, activation, retention, revenue, referral | sessions; addition to cart; active customers; revenue; (referral: not measured in this volume's data) |
| **OKR** (objectives and key results) | one qualitative objective, 2 to 4 measurable results, over a quarter | "Deliver on time"; on-time deliveries from 73% to 85%… |
| **North Star** | a single metric that sums up the value delivered to customers | "orders delivered on time and with no return" |

#### The AARRR journey in our data

The AARRR framework reads well as a **funnel**: at each step, you count how many sessions continue. (The funnel of a single visit covers acquisition, activation, and revenue; retention is read in the cohorts of chapter 4.)

```python
s = d["sess"]
steps = {"sessions": len(s), "add to cart": s["add_to_cart"].sum(),
         "checkout started": s["checkout_started"].sum(), "order": s["ordered"].sum()}
funnel = pd.Series(steps).to_frame("n")
funnel["pct_of_sessions"] = (funnel["n"] / len(s) * 100).round(1)
print(funnel.to_string())
```
<!--output-->
```text
                       n  pct_of_sessions
sessions          127022            100.0
add to cart        18116             14.3
checkout started   10358              8.2
order               6078              4.8
```

Of 127,022 sessions, 14.3% add a product to the cart, 8.2% start the checkout, and 4.8% place an order: **12,038 sessions with a filled cart end without an order**. The right action depends on the step where you lose the most.

The same funnel, **by traffic source**, shows where to act: an "email" session converts at 8.7%, a "social" session at 2.2%.

```python
f = s.groupby("source")[["add_to_cart", "checkout_started", "ordered"]].mean().mul(100).round(1)
print(f.sort_values("ordered", ascending=False).to_string())
```
<!--output-->
```text
          add_to_cart  checkout_started  ordered
source                                          
email            17.8              12.2      8.7
direct           16.5              10.3      6.9
organic          13.4               7.4      4.0
referral         12.6               7.1      3.8
paid             12.6               6.3      3.0
social           11.9               5.5      2.2
```

The gaps between sources exist **at every step**: from the addition to the cart (17.8% for email, 11.9% for social) through to the completed payment. The share of started checkouts that end in an order runs from **71% for email to 40% for social**. "Social" traffic is therefore less ready to buy **all along** the journey: the action is not to improve one particular step, it is to **target** this traffic better (or to judge it on something other than immediate conversion).

```python hide
fin = (f["ordered"] / f["checkout_started"] * 100).round(0)
assert fin["email"] == 71 and fin["social"] == 40
assert f.loc["email", "ordered"] == 8.7 and f.loc["social", "ordered"] == 2.2 and f.loc["email", "add_to_cart"] == 17.8 and f.loc["social", "add_to_cart"] == 11.9
```

#### An objective and its key results (OKR)

The OKR method separates the **qualitative** ("what is the objective?") from the **measurable** ("how will we see that it has been met?"). Here is an example for the shop, with starting values taken from the data:

> **Objective of the quarter: "Deliver on time, with no nasty surprises".**
> - Key result 1: on-time deliveries from **73.5%** to **85%**.
> - Key result 2: damaged parcels from **1.8%** to **1.0%**.
> - Key result 3: "late delivery" returns down by a third.

An OKR is a **target** with a measured starting point: we will see in 6.3 how to set the "85%" without being arbitrary.

#### The North Star: one number that sums up the value

The idea of the North Star is to choose **one metric that improves only if the customer is really well served**. For the shop, one candidate: the share of shipped orders (website and social media) delivered **on time and with no return**. It combines logistics (lateness) and quality (returns), two dimensions that separate indicators look at in isolation.

```python
l = d["deliv"][d["deliv"]["order_date"] >= "2025-01-01"].copy()
l["returned"] = l["order_id"].map(x25.groupby("order_id")["returned"].max()).fillna(False).astype(bool)
ok = (l["late"] == 0) & ~l["returned"]
print("delivered on time:", round((1 - l["late"].mean()) * 100, 1), "% | no return:",
      round((~l["returned"]).mean() * 100, 1), "% | both:", round(ok.mean() * 100, 1), "%")
```
<!--output-->
```text
delivered on time: 73.5 % | no return: 81.9 % | both: 59.9 %
```

Two indicators at 73% and 82% combine into **60%**: only six orders out of ten are delivered on time **and** kept in full. This number, lower and more telling, is the one you can share with the whole team.

```python hide
assert [round(v * 100, 1) for v in (s["add_to_cart"].mean(), s["checkout_started"].mean(), s["ordered"].mean())] == [14.3, 8.2, 4.8]
assert int(s["add_to_cart"].sum() - s["ordered"].sum()) == 12038
assert round((1 - l["late"].mean()) * 100, 1) == 73.5 and round(l["damaged"].mean() * 100, 1) == 1.8
assert round((~l["returned"]).mean() * 100, 1) == 81.9 and round(ok.mean() * 100, 1) == 59.9
assert round(O.kpis(d, 2025)["On-time deliveries (%)"], 1) == 73.5
assert round(x25["margin_bt"].sum()) == 419017 and round(n25 * (p25 / 1.2) * (x25["margin_bt"].sum() / (x25["amount"].sum() / 1.2))) == 419017
assert round(p25 / 1.2, 2) == 85.27 and round(x25["margin_bt"].sum() / (x25["amount"].sum() / 1.2) * 100, 2) == 37.96
```

### 6.2.5 The limits of a framework

No framework chooses for you. Three reservations.

- **A framework is a checklist, not an analysis.** It makes sure you do not forget a dimension (referral, for example, which we do not measure); it does not tell you exactly what to measure, or which value is good.
- **A framework can hide the context.** AARRR was designed for digital products; a business with a physical channel (42% of revenue in 2025) does not fit into it without some adaptation.
- **Too many indicators kill the indicator.** Every framework tempts you to add boxes; the practical rule is to **keep only what triggers a decision** (section 6.1.1) and to stay under about ten indicators per dashboard.

> ✅ **Key takeaways.** Break the overall number down into a **tree**: products (conversion, order value) give percentage changes, sums (channels, categories) give contributions in dollars. The tree **locates** a change without explaining it. Frameworks help you cover every angle, never to decide; keep the **smallest number of indicators** that still trigger an action.

> 📒 **Practice.** Workbook, chapter 6: applications 6.3 and 6.4, exercises 6.6 to 6.8.
