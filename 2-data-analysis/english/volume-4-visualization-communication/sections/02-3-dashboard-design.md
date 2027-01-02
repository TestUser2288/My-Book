## 2.3 Designing a dashboard around user needs

The previous sections showed **how** a tool makes a dashboard. This one answers the question that decides its success: **for whom, and for what**? A dashboard designed from the available data ("let's show everything we have") is almost always abandoned; a dashboard designed from the **decisions** of the person who reads it becomes a Monday morning ritual. We follow the method from end to end and build the owner's page, with every number recomputed here.

### 2.3.1 Start from the decision, not from the data

The first mistake is to start from the data: "we have sales, stock, deliveries, let's make a chart of each". The reverse method is a chain of questions that you ask **the owner before opening the tool**:

1. Which **decisions** do you make regularly? (reorder, chase a carrier, start or stop a promotion…)
2. Which **question** does each of these decisions raise? ("Are we going to run out of products?")
3. Which **metric** answers it, with which definition, and compared with which reference?
4. From what value do you **act**?
5. How **often** do you look, and on which screen?

For the shop, a half-hour interview with the owner gives the following table.

| Decision | Question | Metric | Act if… |
|---|---|---|---|
| Chase the carrier | Do customers receive their orders on time? | On-time deliveries (%) | below the **lower limit** of the usual range |
| Reorder stock | Are we going to run out of products? | Stockouts on the 20 tracked products (%) | above the **upper limit** of the usual range |
| Adjust the sales effort | Are sales keeping up? | Revenue, orders | below last year for several weeks |
| Correct the range or the prices | Are we still making money? | Gross margin rate, average order value | clearly declining |
| Work on the website | Does the website convert? | Conversion rate | outside the usual range |

Notice what the table does not contain: no metric "because we can compute it". Each row is **tied to a decision**, which is the rule of Volume III (section 6.1.1); each metric has a written definition (6.1.2) and, for the two alerts, a threshold based on the observed variability (6.3.5). What we add here is a **screen**: alerts are useful only if the owner sees them at the moment of deciding.

![The process of designing a dashboard: interview, sketch, prototype, test in five seconds, publish, measure usage; go back as long as the user does not understand. Drawn mock-up.](figures/ch02-process.png)

```python hide
O.fig_process()
```
<!--output-->
```text
figure: ch02-process.png
```

The process is **iterative**: you interview, you **sketch** the page on paper (five minutes, no tool), you build a **prototype** with real data, you have it **tested** (show the page for five seconds to someone who does not know it, then ask what they remember), you publish, then you **measure usage** and correct. The five-second test is deliberately harsh: if the person does not say "deliveries are not going well", the page has not done its job, however good it looks.

> 💡 **Intuition.** To find out what a dashboard should contain, ask its reader **what they will do on Monday morning** depending on what they see. A number that changes no decision is decoration.

### 2.3.2 Three levels: overview, analysis, detail

A user does not always have the same need: sometimes to **know whether all is well**, sometimes to **understand why** something is not, sometimes to **find a particular row**. A dashboard that tries to do everything on one page is unreadable; the classic structure spreads these three needs over **three levels**, connected by navigation links.

![The three levels of a dashboard: an overview (a few numbers and alerts), analysis pages (compare, break down, filter), a detail level (table of rows). Each level answers a finer question than the one before. Drawn mock-up.](figures/ch02-levels.png)

```python hide
O.fig_levels()
```
<!--output-->
```text
figure: ch02-levels.png
```

- **Level 1, the overview**: five to eight numbers, a few charts, an alert area. It is read in **five seconds** and requires no click. This is the owner's page.
- **Level 2, analysis**: pages by theme (sales, deliveries, stock), with filters (period, channel, category) and comparisons. It answers "**where** and **why**?" The metric trees of Volume III (section 6.2) are its blueprint: if revenue falls, you go down to traffic, conversion, or order value.
- **Level 3, detail**: the **table of rows** (the late orders, the products out of stock), which can be exported. It answers "**which ones**?" and serves to act (call the carrier about these twelve parcels).

The rule of navigation is to **drill down by clicking** (from the card to the analysis, from the analysis to the detail) and to be able to **go back up** in one click. Each page has a title that says **what it shows** and the date of the data; the active filters are written out in full, so that no reader takes a filtered number for an overall one (see 2.1.4).

### 2.3.3 The owner's page

Let us now build the level 1 page. It presents six numbers, a trend chart, a breakdown by channel, a control chart, and an alert area. First the numbers: the week of December 22 to 28, 2025, compared with the **same week a year earlier** (364 days before, so as to compare a Monday with a Monday).

```python
k, _ = O.week_kpis(d, "2025-12-22")
tw, ly = k["this_week"], k["last_year"]
print(f"revenue ${tw['revenue']:,.0f} ({tw['revenue'] / ly['revenue'] - 1:+.1%})"
      f" | orders {tw['orders']:.0f} ({tw['orders'] / ly['orders'] - 1:+.1%})")
print(f"average order ${tw['order_value']:.2f} ({tw['order_value'] / ly['order_value'] - 1:+.1%})"
      f" | margin {tw['margin_rate']:.1%} ({(tw['margin_rate'] - ly['margin_rate']) * 100:+.1f} points)")
```
<!--output-->
```text
revenue $44,168 (+34.9%) | orders 441 (+19.2%)
average order $100.15 (+13.2%) | margin 39.4% (+2.2 points)
```

On these four numbers, the week is **excellent**: \$44,168 in revenue (+34.9% on last year), 441 orders (+19.2%), an average order value of \$100.15 (+13.2%), and a gross margin rate of 39.4% (+2.2 points). It is the **second-best week of 2025**. But the owner asked to be told **when something is wrong**, and two metrics are not doing well at all. The alerts use the rule of 6.3.5: compare the week with the **mean of the previous 26 weeks**, with a **limit at three standard deviations**.

```python
t0 = pd.Timestamp("2025-12-22")
mean, low, _ = O.limits(weekly["on_time"], t0)
mean_s, _, high_s = O.limits(weekly["stockout"], t0)
print(f"on-time deliveries: {tw['on_time']:.1%} | usual {mean:.1%} | lower limit {low:.1%}")
print(f"stockouts: {tw['stockout']:.1%} | usual {mean_s:.1%} | upper limit {high_s:.1%}")
```
<!--output-->
```text
on-time deliveries: 44.5% | usual 76.3% | lower limit 48.5%
stockouts: 35.0% | usual 8.4% | upper limit 28.3%
```

**On-time deliveries** are at **44.5%** while the usual level is **76.3%** (the lower limit is 48.5%): the week is **below the limit**. **Stockouts** affect **35.0%** of the tracked products, against 8.4% usually (upper limit: 28.3%): they are **above the limit**. The two alerts point the same way, which is consistent with the story of Volume III: in December, demand rises, stock runs down, and deliveries slow down with every carrier.

One detail deserves attention. The on-time rate for **the same week, a year ago**, was 40.2%: the metric is therefore **up 4.3 points** on last year, even though it is **32 points below its usual level**. If the page showed only the comparison with last year, it would display a small +4.3 in green: **last year is not always the right reference**. For deliveries, it is the **usual** level; for seasonal sales, it is the same period last year. So the page displays, for each card, **the reference that suits its decision**, and says which one it is.

```python hide
assert round(tw["revenue"] / ly["revenue"] * 100 - 100, 1) == 34.9 and round(tw["order_value"], 1) == 100.2 and round(tw["margin_rate"] * 100, 1) == 39.4
assert round(ly["on_time"] * 100, 1) == 40.2 and round((tw["on_time"] - ly["on_time"]) * 100, 1) == 4.3 and round((mean - tw["on_time"]) * 100) == 32
assert int(weekly.loc[weekly.index >= "2025-01-01", "revenue"].rank(ascending=False).iloc[-1]) == 2
res = O.fig_owner_page(d)
```
<!--output-->
```text
figure: ch02-dashboard.png
```

![One week's page for the owner: six numbers with their reference, the revenue trend against last year, the breakdown by channel, the control chart of deliveries, and the alert area. Simulated data; mock-up computed with matplotlib, not a screenshot of a dashboard tool.](figures/ch02-dashboard.png)

The page follows the four rules of chapter 1: **one message per chart** (the title says what you are looking at), **a single alert color** (red is used only for the two alerts), **the same color for the same thing** (gray is always the reference, last year or the usual level, and blue is always "this year"), and **visible references** ("usual: 76%", "vs last year"). The numbers on the cards come from this chapter's functions, and those of the trend chart are the same as in section 2.1: the **same model** feeds them all.

### 2.3.4 Layout and reading: the five-second test

A reader does not **read** a page: they **scan** it. On a page in English, or in any language read from left to right, the eye starts at the top left corner, runs along the first line, comes back down diagonally to the left, then scans the next line: this is the **Z-shaped path**. So place there, in order, what matters most: the title and the context, the **key numbers**, the **trend**, then the **detail** or the alerts.

![The "Z" reading path: title and context at the top left, key numbers on the first line, trend and breakdown in the middle, alerts and notes at the bottom. Drawn mock-up.](figures/ch02-layout.png)

```python hide
O.fig_layout()
```
<!--output-->
```text
figure: ch02-layout.png
```

**Density** matters as much as order. The following mock-ups deal with the **same subject**: on the left, fourteen items and nine colors; on the right, six numbers, three charts, and a single alert color.

![The same subject, cluttered then ordered: on the left, a dashboard that shows everything; on the right, the essentials, arranged by importance. Mock-ups drawn to compare how they read.](figures/ch02-cluttered-ordered.png)

```python hide
O.fig_cluttered_vs_ordered()
```
<!--output-->
```text
figure: ch02-cluttered-ordered.png
```

A practical rule: **between five and eight numbers** on the main page, and no more than three charts. Beyond that, you have a document, not a dashboard. If the owner needs more, the answer is a second page (level 2), not a more crowded one.

#### The checklist, applied to our own page

A checklist is a tool for rereading, not a recitation. Let us go through our page with five questions.

1. **The five-second test.** What do you read in five seconds? The large numbers, then the red area "To look at this week". That is the goal.
2. **Does every number have its reference?** Yes, except the website's conversion: there is no comparison with last year, because the sessions exist only for 2025 (Volume III, section 6.1.4). The page **says so** ("no history before 2025") instead of leaving a blank.
3. **Does color carry the message alone?** No: the direction of each change is written out ("+34.9%", "usual: 76%"), and red is never the only information. A color-blind reader understands the same thing.
4. **Are the texts readable?** This is the point people forget most. The contrast of a text can be measured: the ratio between the luminance of the text and that of the background must reach **4.5:1** for small text (3:1 for large text or graphical elements), according to the usual accessibility guidelines. Let us compute it for the colors of the book's palette on a white background.

```python
def contrast(a, b="#ffffff"):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)
palette = {"blue": "#2a78d6", "green": "#1baf7a", "red": "#e34948",
           "mid gray": "#898781", "text gray": "#52514e"}
for name, c in palette.items():
    print(f"{name:<11} {contrast(c):.2f}:1")
```
<!--output-->
```text
blue        4.42:1
green       2.82:1
red         3.95:1
mid gray    3.59:1
text gray   7.94:1
```

The **blue** (4.42:1) is used for lines and bars: that is enough for graphical elements (3:1). The **text gray** (7.94:1) suits every text. But the **green** (2.82:1), the **red** (3.95:1), and the **mid gray** (3.59:1) are **below the 4.5:1 threshold** for small text. So our page does not write with them: the changes and the alerts are in a **darkened** green and red (application 2.5 of the workbook computes them), the axes are in text gray, and the original red and gray are used only for fills and lines. A check like this takes a minute and keeps the page from being unreadable on a meeting room screen.

5. **Will the dashboard survive next week?** In other words: does the page **recalculate by itself**, with the date as a parameter, and does it stay readable when the numbers change (a seven-digit value, a target of zero, a week without data)? This is the question of automation, which chapter 4 deals with (section 4.4).

> ⚠️ **Reading traps to look for.** Green or red cards **without** text; an axis that does not start at zero for bars; colors that change meaning from one chart to the next; a comparison period that is not stated; an active filter that nobody can see. Each of these defects is in the list of chapter 1 (section 1.4): look for them **on your own page**.

### 2.3.5 Validate, document, get it adopted

A page that is pretty and wrong is more dangerous than a page that is ugly and right. Three actions protect the owner.

**Acceptance testing: the same number by two routes.** Before going live, recompute the key numbers **independently of the tool** and compare. For the shop, two checks are enough: the total of a year computed in SQL and in pandas, and the week on the page recomputed directly from the fact table.

```python
import sqlite3
con = sqlite3.connect(":memory:")
facts.to_sql("fact_sales", con, index=False)
sql = "SELECT ROUND(SUM(amount), 2) FROM fact_sales WHERE date >= '2025-01-01'"
print("2025 revenue: SQL", con.execute(sql).fetchone()[0], "| pandas", round(v25["amount"].sum(), 2))
wk = facts[(facts["date"] >= "2025-12-22") & (facts["date"] <= "2025-12-28")]
print("week of 12/22: fact table", round(wk["amount"].sum(), 2),
      "| page", round(weekly.loc["2025-12-22", "revenue"], 2))
```
<!--output-->
```text
2025 revenue: SQL 1324763.72 | pandas 1324763.72
week of 12/22: fact table 44167.99 | page 44167.99
```

The two calculations of 2025 revenue give **\$1,324,763.72** (SQL and pandas), and the week of December 22 gives **\$44,167.99** both ways: the page does display what the table contains. Add a **reconciliation with an independent source** when there is one (the accounts, the cash register records), and **explain** the gap to the cent, as in Volume II (section 3.3).

> 🧭 **In practice.** Keep a small **acceptance workbook**: one page per metric, with the value displayed by the dashboard, the value recomputed separately, the gap, the date, and the person who checked. Use it at **every** change to the model or to a measure.

**The KPI dictionary.** Each number on the page has an entry: name, one-sentence definition, formula, source, refresh frequency, owner (designated by their **role**). Here is the one for the owner's page.

| Metric | Definition | Source | Refresh |
|----------------|----------------------------------|--------------|------------|
| Revenue | sum of the amounts, tax included, of the week's order lines (Monday to Sunday) | fact table | every night |
| Orders | number of **distinct** orders in the week | fact table | every night |
| Average order value | revenue ÷ orders | measure | every night |
| Gross margin rate | margin before tax ÷ revenue before tax (sales tax of 20% for illustration) | measure | every night |
| On-time deliveries | share of the parcels **delivered** in the week that were not late | deliveries | every night |
| Stockouts | share of product-days out of stock, on 20 tracked products | daily stock | every night |
| Website conversion | share of the website's sessions that lead to an order | web sessions | every night |

The important definitions are discussed **beforehand**: "on-time deliveries" is computed on the parcels **delivered** this week (you know that a parcel is late only once it is delivered); another definition (parcels **ordered** this week) would give another number, and the dictionary says which one is used.

**Adoption.** A dashboard wins its place through use, not through the decision to deploy it. Four habits help: a **standing appointment** (five minutes on Monday, with the page on the screen), a named **owner** who answers questions, a **measurement of usage** (the tools say who opens what: a visual that nobody looks at is removed), and a **change log** ("the definition of on-time deliveries changed on…"). Five things kill a dashboard: too many numbers, numbers that contradict those of another document, data that are no longer up to date, no action that follows from it, and a slow page.

> ✅ **Key takeaways.**
> - Start from the user's **decisions**: decision, question, metric, action threshold, frequency. A number that changes no decision is decoration.
> - **Three levels**: overview (five to eight numbers, readable in five seconds), analysis (where, why), detail (which ones). **Drill down by clicking**, and be able to go back up.
> - Each number carries the **reference that suits its decision** (the usual level for deliveries, last year for sales); alerts come from **limits based on variability**.
> - The five-second test, the Z-shaped path, and the checklist (references, colors, contrast, readability) apply **to your own page**; contrast can be **computed**.
> - **Validate** by two independent routes, **document** in a dictionary, **track usage**, and keep a change log.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 and 2.5, exercises 2.6 to 2.9.
