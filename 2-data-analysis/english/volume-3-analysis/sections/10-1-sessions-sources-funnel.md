## 10.1 Sessions, sources, and the conversion funnel

Before talking about money, we need to know **who comes to the website, by which path, and what they do there**. This section sets out the vocabulary, measures conversion by source with its uncertainty, follows the funnel step by step, then warns against a few classic traps.

### 10.1.1 The vocabulary: visitor, session, source, conversion

Web analytics tools share a small vocabulary, which you will find (under similar names) in Google Analytics and its competitors:

- A **visitor** (or *user*) is a browser identified by a small file (a *cookie*). It is **not** a person: the same person on a phone and on a computer makes two visitors, and two people in front of the same computer make only one.
- A **session** is a series of actions by one visitor, which ends after a period of inactivity (30 minutes in many tools). A loyal visitor produces **several** sessions.
- The **source** (or *channel*) says where the session comes from: `direct` (typed address, bookmark, or unknown origin), `organic` (search engine, excluding ads), `paid` (paid advertising), `email`, `social` (social media), `referral` (a link from another site).
- The **device**: mobile, desktop, tablet.
- A **new visitor** is a browser never seen before.
- A **conversion** is an action we have decided to count (here: an **order**). The **conversion rate** is the number of conversions divided by the number of sessions (or of visitors: you have to say which).

> ⚠️ **The denominator pitfall.** "Conversion rate" means nothing without its denominator. In this chapter, it is **orders ÷ sessions**. A tool may also compute it per user, and the two numbers differ: a visitor who comes three times before buying counts as three sessions and one conversion.

The chapter's file has one row per session. Let us see what it describes.

```python
print(s.head(4).to_string(index=False))
print(s.groupby("source").size().sort_values(ascending=False).to_string())
```
<!--output-->
```text
 session_id       date  source  device  new_visitor  page_views  duration_s  add_to_cart  checkout_started  ordered  order_id
          1 2025-01-01  social  tablet            0           3          73            0                 0        0       NaN
          2 2025-01-01 organic desktop            0           5          39            0                 0        0       NaN
          3 2025-01-01    paid  mobile            1           3          51            0                 0        0       NaN
          4 2025-01-01  social  mobile            1           3          26            0                 0        0       NaN
source
organic     43187
direct      35566
paid        17783
social      15243
email        8892
referral     6351
```

The website mainly receives **organic** and **direct** traffic; paid traffic makes up only about one seventh of the sessions.

### 10.1.2 Traffic and conversion by source

The first reading of a traffic report is a table: sessions, orders, conversion rate. It takes one statement to compute, but the rate alone is misleading if we forget that it is **estimated on a finite number of sessions**: we attach a **confidence interval** to it (Volume I, section 1.3). For a proportion, we use the Wilson interval here, more reliable than the normal approximation when the proportion is small.

```python
g = s.groupby("source").agg(sessions=("ordered", "size"), orders=("ordered", "sum"))
g["conversion_%"] = (g["orders"] / g["sessions"] * 100).round(2)
ci = [O.wilson(k, n) for k, n in zip(g["orders"], g["sessions"])]
g["ci_low_%"] = [round(a * 100, 2) for a, b in ci]
g["ci_high_%"] = [round(b * 100, 2) for a, b in ci]
print(g.sort_values("conversion_%", ascending=False).to_string())
```
<!--output-->
```text
          sessions  orders  conversion_%  ci_low_%  ci_high_%
source                                                       
email         8892     772          8.68      8.11       9.29
direct       35566    2467          6.94      6.68       7.21
organic      43187    1736          4.02      3.84       4.21
referral      6351     239          3.76      3.32       4.26
paid         17783     535          3.01      2.77       3.27
social       15243     329          2.16      1.94       2.40
```

Reading the result: conversion goes from **8.68% for email** to **2.16% for social media**, a ratio of four. The intervals of email, direct, and paid do not overlap: these differences are not noise. On the other hand, **referral** (from 3.32% to 4.26%) and **organic** (from 3.84% to 4.21%) do overlap: we cannot conclude that one converts better than the other (an overlap is not a test; the one in the workbook, application 10.1, confirms it). The smaller the source, the wider the interval: referral has only 6,351 sessions.

![Conversion rate by source, with the 95% confidence interval. Email and direct convert best; social and paid convert least.](figures/ch10-conversion-source.png)

```python hide
g2 = g.sort_values("conversion_%")
fig, ax = plt.subplots(figsize=(6.4, 3.3))
y = np.arange(len(g2))
ax.hlines(y, g2["ci_low_%"], g2["ci_high_%"], color=MUTED, lw=2.2)
ax.plot(g2["conversion_%"], y, "o", color=BLUE, ms=7)
for yi, (v, hi, n) in enumerate(zip(g2["conversion_%"], g2["ci_high_%"], g2["sessions"])):
    ax.text(hi + 0.3, yi, f"{v:.2f}%  ({n:,} sessions)", va="center", fontsize=8, color="#52514e")
ax.set_yticks(y); ax.set_yticklabels(g2.index); ax.set_xlim(0, 13.5)
ax.set_xlabel("Conversion rate (% of sessions)")
ax.set_title("Conversion by source, 95% confidence interval", loc="left")
save(fig, "ch10-conversion-source.png")
```
<!--output-->
```text
figure: ch10-conversion-source.png
```

> 💡 **A source is read with two numbers.** Its conversion (the rate) and its **volume** (the sessions). Email converts three times better than paid, but it brings in only 7% of sessions: developing it takes more than a click.

The device, for its part, changes almost nothing: we find **4.81%** on mobile, **4.73%** on desktop, and **4.84%** on tablet, with intervals that overlap widely (from 4.66% to 4.97% on mobile, from 4.54% to 4.93% on desktop). In these data, a "mobile first" website is neither better nor worse than another; on a real website, the difference is often large, and that is the reason to look.

```python hide
ci_dev = {a: O.wilson(r["sum"], r["count"]) for a, r in s.groupby("device")["ordered"].agg(["sum", "count"]).iterrows()}
assert round(s[s.device == "mobile"].ordered.mean() * 100, 2) == 4.81 and round(ci_dev["mobile"][0] * 100, 2) == 4.66 and round(ci_dev["desktop"][1] * 100, 2) == 4.93
assert round(g.loc["email", "conversion_%"], 2) == 8.68 and g.loc["social", "conversion_%"] == 2.16
assert round(100 * g.loc["email", "sessions"] / len(s)) == 7
```

### 10.1.3 The funnel: where do we lose visitors?

The overall conversion rate sums up a **path**: see a product, add it to the cart, start the checkout, order. At each step, some of the visitors leave. A **funnel** counts how many sessions get through each step, and the **pass-through rate** from one step to the next says where we lose the most.

```python
n = len(s)
steps = {"sessions": n, "add to cart": int(s["add_to_cart"].sum()),
         "checkout started": int(s["checkout_started"].sum()), "order": int(s["ordered"].sum())}
values = list(steps.values())
for (name, v), prev in zip(steps.items(), [None] + values[:-1]):
    print(f"{name:20s} {v:>7,d}", "" if prev is None
          else f"  pass-through from the previous step: {v / prev * 100:.1f}%")
```
<!--output-->
```text
sessions             127,022 
add to cart           18,116   pass-through from the previous step: 14.3%
checkout started      10,358   pass-through from the previous step: 57.2%
order                  6,078   pass-through from the previous step: 58.7%
```

Out of 127,022 sessions, **14.3%** add an item to the cart; of these, **57.2%** start the checkout; and of those, **58.7%** end up ordering. The most **massive** loss is the first one (85.7% of sessions add nothing), but the most **actionable** is often the last: a session that started the checkout showed an intention to buy, and 41.3% of them stop before the end.

Let us look at the same thing **by source**: one channel's funnel may break at a different place from another's.

```python
f = s.groupby("source")[["add_to_cart", "checkout_started", "ordered"]].sum()
f["sessions"] = s.groupby("source").size()
tab = pd.DataFrame({"cart_%": f["add_to_cart"] / f["sessions"] * 100,
                    "checkout_%": f["checkout_started"] / f["add_to_cart"] * 100,
                    "order_%": f["ordered"] / f["checkout_started"] * 100}).round(1)
print(tab.loc[["email", "direct", "organic", "referral", "paid", "social"]].to_string())
```
<!--output-->
```text
          cart_%  checkout_%  order_%
source                               
email       17.8        68.6     71.0
direct      16.5        62.5     67.0
organic     13.4        55.0     54.4
referral    12.6        56.1     53.2
paid        12.6        49.8     48.0
social      11.9        46.3     39.3
```

The three columns show that the weak sources lose people **at every step**: sessions from social media add to the cart less often (11.9% against 17.8% for email), start the checkout less often (46.3% against 68.6%), and finish it much less often (39.3% against 71.0%). The conversion gap is therefore not an accident at one step: this is probably a less determined audience, from start to finish.

![Funnel by source: share of sessions reaching each step. Social and paid lose more at each step than email and direct.](figures/ch10-funnel.png)

```python hide
fig, ax = plt.subplots(figsize=(6.4, 3.4))
order_src = ["email", "direct", "organic", "referral", "paid", "social"]
colors = [AQUA, BLUE, VIOLET, MUTED, ORANGE, RED]
for src, col in zip(order_src, colors):
    r = f.loc[src]
    vals = [100, r["add_to_cart"] / r["sessions"] * 100, r["checkout_started"] / r["sessions"] * 100, r["ordered"] / r["sessions"] * 100]
    ax.plot(range(4), vals, "-o", color=col, lw=1.6, ms=4)
    ax.text(3.06, vals[-1] * {"organic": 1.12, "referral": 1.0, "paid": 0.95}.get(src, 1.0), src, va="center", fontsize=8, color=col)
ax.set_yscale("log"); ax.set_yticks([2, 5, 10, 20, 50, 100]); ax.yaxis.set_major_formatter("{x:.0f}"); ax.minorticks_off(); ax.set_xticks(range(4)); ax.set_xticklabels(["sessions", "add to cart", "checkout started", "order"])
ax.set_xlim(-0.1, 3.7); ax.set_ylabel("% of sessions (log scale)")
ax.set_title("Funnel by source", loc="left")
save(fig, "ch10-funnel.png")
```
<!--output-->
```text
figure: ch10-funnel.png
```

```python hide
assert [int(v) for v in steps.values()] == [127022, 18116, 10358, 6078]
assert tab.loc["social", "order_%"] == 39.3 and tab.loc["email", "checkout_%"] == 68.6 and tab.loc["social", "cart_%"] == 11.9 and tab.loc["email", "cart_%"] == 17.8 and tab.loc["social", "checkout_%"] == 46.3 and tab.loc["email", "order_%"] == 71.0
```

### 10.1.4 The season: traffic and conversion vary over the year

One month's numbers cannot be compared with another's without care. Website traffic goes from about 9,000 to 10,000 sessions a month from January to October, then to **14,524 in November and 14,838 in December** (+50%). Conversion varies too, but less clearly.

```python
monthly = s.assign(month=s["date"].dt.month).groupby("month").agg(sessions=("ordered", "size"),
                                                                  conversion=("ordered", "mean"))
monthly["conversion_%"] = (monthly["conversion"] * 100).round(2)
print(monthly[["sessions", "conversion_%"]].to_string())
```
<!--output-->
```text
       sessions  conversion_%
month                        
1          9903          4.55
2          9020          3.79
3          9886          4.03
4          9582          4.64
5          9775          4.95
6          9789          4.78
7         10159          4.51
8          9929          3.54
9          9627          5.46
10         9990          5.31
11        14524          4.92
12        14838          6.13
```

Conversion goes from **3.54% in August to 6.13% in December**, or 2.6 points between the lowest and the highest month; between two neighboring months, the difference is most often below one point. Two readings are called for. First, the **change from one month to the next mixes chance and season**: with 10,000 sessions and a conversion rate close to 5%, a confidence interval of ±0.4 point is normal, so a 0.5-point difference between two neighboring months proves nothing. Second, the relevant comparison is **with the same month of the previous year**, not with the month before: we do not compare December with November, we compare December 2025 with December 2024 (our file covers only 2025: we would have to ask for the 2024 sessions).

```python hide
assert [int(x) for x in monthly["sessions"].values][-2:] == [14524, 14838] and monthly.loc[8, "conversion_%"] == 3.54 and monthly.loc[12, "conversion_%"] == 6.13 and monthly.loc[1, "sessions"] == 9903
```

### 10.1.5 Traffic quality versus volume: the paradox

An owner who wants "more visitors" often gets **more traffic and a lower overall conversion rate**. This is not a paradox: it is a **mix** effect. The overall conversion rate is the **average of the conversion rates by source, weighted by the number of sessions** (Volume I, section 1.5.3). Adding sessions from a source that converts less than average brings the average down, even if orders increase.

Let us measure it. Imagine that the shop gets 10,000 additional sessions, either from social media (conversion 2.16%) or from email (8.68%), assuming that these sessions convert like those of their source.

```python
base = s["ordered"].sum() / len(s) * 100
for src in ["social", "email"]:
    cv = s.loc[s["source"] == src, "ordered"].mean()
    new = (s["ordered"].sum() + 10000 * cv) / (len(s) + 10000) * 100
    print(f"+10,000 {src:6s} sessions: +{10000 * cv:.0f} orders, overall conversion {base:.2f}% -> {new:.2f}%")
```
<!--output-->
```text
+10,000 social sessions: +216 orders, overall conversion 4.78% -> 4.59%
+10,000 email  sessions: +868 orders, overall conversion 4.78% -> 5.07%
```

The 10,000 social media sessions add **216 orders** and **lower** the overall conversion rate from 4.78% to 4.59%; the 10,000 email sessions add 868 orders and raise it to 5.07%. A dashboard that shows only the overall conversion rate therefore makes the social media campaign look like a deterioration, when in fact it adds sales. The reverse is also true: we can "improve" the overall conversion rate by **removing** weak traffic, while losing orders. The right measure of each source is its **contribution** (orders, margin) compared with its **cost** (section 10.2), not the overall conversion rate.

A second mix effect concerns **new visitors**. Overall, they convert less (4.55%) than known visitors (5.04%). But source by source, the gap becomes tiny or changes direction: 7.00% against 6.86% for direct, 3.95% against 4.11% for organic. The reason is that **email** mostly reaches known visitors (only 15% new, against 55% in the other sources) and converts a lot. The overall gap is therefore due to the **composition** by source, not to a "new visitor" effect: this is the mechanism of Simpson's paradox from Volume I, applied to the web.

```python hide
assert round(base, 2) == 4.78
assert round((s.ordered.sum() + 10000 * s[s.source == "social"].ordered.mean()) / (len(s) + 10000) * 100, 2) == 4.59
assert round((s.ordered.sum() + 10000 * s[s.source == "email"].ordered.mean()) / (len(s) + 10000) * 100, 2) == 5.07
nv = s.groupby("new_visitor")["ordered"].mean() * 100
assert round(nv[1], 2) == 4.55 and round(nv[0], 2) == 5.04
sn = s.groupby(["source", "new_visitor"])["ordered"].mean().unstack() * 100
assert round(sn.loc["direct", 1], 2) == 7.00 and round(sn.loc["direct", 0], 2) == 6.86 and round(sn.loc["organic", 1], 2) == 3.95 and round(sn.loc["organic", 0], 2) == 4.11
assert round(s[s.source == "email"].new_visitor.mean() * 100) == 15
```

### 10.1.6 Four pitfalls of traffic reports

Traffic reports are easy to produce and easy to misread. Here are four pitfalls you will meet all the time.

**"Direct" traffic is a catch-all.** Here it makes up **28%** of sessions and **40.6%** of orders. It is not an acquisition channel: these are sessions whose origin is **unknown or erased** (typed address, bookmark, messaging app, a link whose origin was lost…). Part of this traffic is **mislabeled** email or social media traffic. When you see direct converting at 7%, do not conclude "my customers type in my address": ask **how much of it comes from elsewhere**. The remedy is to label the links of every campaign systematically (campaign parameters in the addresses).

**A session is not a user.** A visitor who comes three times before buying generates three sessions, two of them without a purchase: conversion **per session** is lower than conversion **per user**. Only compare numbers computed in the same way.

**Bots and nonhuman traffic** inflate sessions and deflate conversion. Here, 10.5% of sessions see only one page (the same rate, between 10.4% and 10.8%, whatever the source): the absence of any difference by source shows that the simple "bounce" distinguishes nothing in these data, and that a metric is informative only if it varies.

**A conversion is not a person.** An order is linked to a session, but we do not know whether the customer was already known. In our database, 345 of the 6,078 orders of 2025 are the customer's **first observed order** (over our three years of data); the other 5,733 come from customers who had already ordered. This will matter for the acquisition cost (section 10.2).

```python hide
s2 = s.assign(bounce=(s["page_views"] == 1))
assert round(s["page_views"].eq(1).mean() * 100, 1) == 10.5
rb = s2.groupby("source")["bounce"].mean() * 100
assert round(rb.min(), 1) == 10.4 and round(rb.max(), 1) == 10.8
assert round((s.source == "direct").mean() * 100) == 28 and round(s[s.source == "direct"].ordered.sum() / s.ordered.sum() * 100, 1) == 40.6
w = s[s["order_id"].notna()].merge(m, on="order_id")
assert int(w["first_order"].sum()) == 345 and len(w) == 6078
```

> ✅ **Key takeaways.**
> - The **conversion rate** is a ratio: always say **what you divide by what**, and give it a **confidence interval**.
> - Conversion varies a lot from one source to another (from 2.2% to 8.7% here), and the **funnel** shows at which step we lose visitors.
> - Compare with the **same month** of the previous year, not with the month before.
> - The **overall** conversion rate is a weighted average: more weak traffic lowers the average while adding sales. Judge each source on its **contribution** and its **cost**.
> - "Direct" traffic is a catch-all, a session is not a user, and an order is not a new customer.

> 📒 **Practice.** Workbook, chapter 10: applications 10.1 and 10.2, exercises 10.1 to 10.4.
