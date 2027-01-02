# Chapter 4: Storytelling and Report Writing — exercises and applications

> 🧭 This workbook chapter extends chapter 4: you **build** storyboards and titles that conclude, you **proofread** texts with a tool that checks the numbers, you **generate** summaries with code, you **measure** how sensitive a recommendation is, and you **test** the rules of an automatic report. The workbook stands alone: it reloads its data. The data are **simulated**; most of the answers are texts, which the code helps to check.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch04 as O
D = os.environ["DATA"]
d = O.load(D)
a = O.promo_analysis(d)
j, x, deliveries = d["days"], d["lines"], d["deliveries"]

def sig(v, n=2):
    return round(v, n - 1 - int(np.floor(np.log10(abs(v)))))

print("days:", len(j), "| order lines:", len(x), "| deliveries:", len(deliveries))
print(f"effect of the promotions: {a['e'] * 100:+.1f}% | margin increment: {O.usd(a['inc'])}")
```
<!--output-->
```text
days: 1096 | order lines: 83905 | deliveries: 19420
effect of the promotions: +19.2% | margin increment: −$17,884
```

## Applications

### Application 4.1 — The storyboard of the deliveries (section 4.1)

**Goal.** Go from numbers to a five-page storyboard in which every title is a conclusion, on a subject other than promotions: **late deliveries**.

**Step 1: the facts.** We first compute what will be said: the late rate of 2025, the season, the carriers.

```python
l = deliveries[deliveries["order_date"].dt.year == 2025]
l = l.assign(dec=l["order_date"].dt.month == 12)
g, h = l[l["dec"]]["late"].mean() * 100, l[~l["dec"]]["late"].mean() * 100   # December, rest
print(f"late in 2025: {l['late'].mean() * 100:.1f}% | "
      f"outside December: {h:.1f}% | December: {g:.1f}%")
t = l.groupby(["carrier", "dec"])["late"].mean().unstack().mul(100).round(0)
t.columns = ["outside December (%)", "December (%)"]
print(t.to_string())
```
<!--output-->
```text
late in 2025: 26.5% | outside December: 21.7% | December: 54.0%
           outside December (%)  December (%)
carrier                                      
Carrier A                  11.0          38.0
Carrier B                  21.0          56.0
Carrier C                  46.0          85.0
```

**Step 2: the storyboard.** A table: one row per page, a title that concludes, the evidence that backs it. The numbers in the titles come from the calculations above.

```python
rate_c = l[l["carrier"] == "Carrier C"]["late"].mean() * 100
titles = [f"More than one parcel in four arrives late ({l['late'].mean() * 100:.0f}%)",
          f"In December, the late rate more than doubles ({g:.0f}% versus {h:.0f}%)",
          "Every carrier gets worse in December",
          f"Carrier C is late one time in two ({rate_c:.0f}%)",
          "Plan for December and reduce carrier C's share"]
evidence = ["overall rate", "rate by month", "rate by carrier and season",
            "rate by carrier", "action plan"]
story = pd.DataFrame({"title": titles, "evidence": evidence}, index=range(1, 6))
print(story.to_string())
```
<!--output-->
```text
                                                           title                    evidence
1                More than one parcel in four arrives late (27%)                overall rate
2  In December, the late rate more than doubles (54% versus 22%)               rate by month
3                           Every carrier gets worse in December  rate by carrier and season
4                        Carrier C is late one time in two (52%)             rate by carrier
5                 Plan for December and reduce carrier C's share                 action plan
```

**Your turn.** Which part of the analysis would you place in the appendix? Which objection from the reader does page 3 forestall?

### Application 4.2 — Titles that conclude (section 4.1)

**Goal.** Compute the value a title asserts, then check that it is sourced.

**Step 1: the fact.** The share of November and December in each year's revenue.

```python
m = j.groupby(["year", "month"])["revenue"].sum().unstack(0)
share = m.loc[[11, 12]].sum() / m.sum() * 100
print(share.round(1).to_string())
```
<!--output-->
```text
year
2023    24.5
2024    24.3
2025    24.7
```

**Step 2: the title and its check.** The number check flags any figure that the calculation does not justify. The year is a number too: we declare it.

```python
for y in share.index:
    title = f"November and December bring in {share[y]:.0f}% of {y} revenue"
    print(title, "| without a source:", O.check_numbers(title, [share[y], y]))
wrong_title = "November and December bring in 35% of 2025 revenue"
print(wrong_title, "| without a source:", O.check_numbers(wrong_title, [share[2025], 2025]))
```
<!--output-->
```text
November and December bring in 25% of 2023 revenue | without a source: []
November and December bring in 24% of 2024 revenue | without a source: []
November and December bring in 25% of 2025 revenue | without a source: []
November and December bring in 35% of 2025 revenue | without a source: [35.0]
```

**Your turn.** Write a title that concludes on the **gap** between 2023 and 2025, then check it.

### Application 4.3 — Proofreading a draft (section 4.2)

**Goal.** Use the number check on a text that contains several mistakes, then correct it.

**Step 1: the computed values.** The pieces of the margin increment of the promotions.

```python
B = a["n_orders"] / (1 + a["e"])              # orders there would have been without promotions
without, gain = B * a["mo_reg"], (a["n_orders"] - B) * a["mo_reg"]
discounts = a["actual_margin"] - without - gain
print("without promotions:", O.usd(without), "| extra orders:", O.usd(gain, 0, True),
      "| discounts:", O.usd(discounts, 0, True), "| balance:", O.usd(gain + discounts, 0, True))
```
<!--output-->
```text
without promotions: $145,861 | extra orders: +$27,969 | discounts: −$45,854 | balance: −$17,884
```

**Step 2: the draft.** It contains two numbers that the calculation does not justify.

```python
draft = ("Over 153 promotion days, the extra orders bring in $28,000 of margin, "
         "but the discounts take away $47,000, for a balance of -$19,000. "
         "Each order earns $24 instead of $32.")
allowed = [a["days"], gain, discounts, gain + discounts, a["mo_promo"], a["mo_reg"]]
print("numbers without a source:", O.check_numbers(draft, allowed))
```
<!--output-->
```text
numbers without a source: [47000.0, 19000.0]
```

**Your turn.** Correct the two numbers, then add a sentence that quotes the interval of the effect (14% to 25%) and check it.

### Application 4.4 — One summary per edition (section 4.2)

**Goal.** Let the code produce one sentence per edition of the promotion, without copying a single number.

**Step 1: the margin per order of each edition.**

```python
editions = {1: "winter", 6: "summer", 7: "summer", 11: "late-November"}
pr = j[j["promo_active"] == 1].assign(edition=lambda t: t["month"].map(editions))
g = pr.groupby("edition", sort=False).agg(
    days=("date", "count"), margin=("margin", "sum"), orders=("order_count", "sum"))
g["margin_per_order"] = g["margin"] / g["orders"]
print(g.round(1).to_string())
```
<!--output-->
```text
               days   margin  orders  margin_per_order
edition                                               
winter           63  41116.8    1901              21.6
summer           63  53219.0    2033              26.2
late-November    27  33641.0    1484              22.7
```

**Step 2: the sentences, then the check.**

```python
sentences = [f"The {ed} edition runs for {int(r['days'])} days "
             f"and earns {O.usd(r['margin_per_order'])} of margin per order, "
             f"versus {O.usd(a['mo_reg'])} outside promotions." for ed, r in g.iterrows()]
print("\n".join(sentences))
allowed = list(g["days"]) + list(g["margin_per_order"]) + [a["mo_reg"]]
print("numbers without a source:", O.check_numbers(" ".join(sentences), allowed))
```
<!--output-->
```text
The winter edition runs for 63 days and earns $22 of margin per order, versus $32 outside promotions.
The summer edition runs for 63 days and earns $26 of margin per order, versus $32 outside promotions.
The late-November edition runs for 27 days and earns $23 of margin per order, versus $32 outside promotions.
numbers without a source: []
```

**Your turn.** Which edition is the least bad? What precaution should you take before drawing any conclusion?

### Application 4.5 — How sensitive is a recommendation? (section 4.3)

**Goal.** Answer "what if…?" with a table: the margin increment according to the effect on orders and the share of the current discount that we keep. This is a **scenario**, not a forecast: the effect is assumed to be independent of the discount.

```python
N, gap = a["n_orders"], a["mo_reg"] - a["mo_promo"]      # observed orders, gap in margin per order
def increment(effect, share):                         # margin obtained minus margin without promotions
    return N * (a["mo_reg"] - gap * share) - N / (1 + effect) * a["mo_reg"]
effects = {"low end": a["e_low"], "estimate": a["e"], "high end": a["e_high"]}
shares = {"100%": 1, "75%": 0.75, "50%": 0.5, "25%": 0.25}
t = pd.DataFrame({name: [increment(e, p) / 1000 for p in shares.values()] for name, e in effects.items()},
                 index=list(shares))
t.index.name = "discount kept"
print("margin increment, in thousands of dollars")
print(t.round(0).to_string())
```
<!--output-->
```text
margin increment, in thousands of dollars
               low end  estimate  high end
discount kept                             
100%             -25.0     -18.0     -11.0
75%              -14.0      -6.0       0.0
50%               -2.0       5.0      12.0
25%                9.0      17.0      23.0
```

**Your turn.** Which discount should be kept so that the increment is positive whatever the effect within the interval? Which hidden assumption makes this result fragile?

### Application 4.6 — A report that keeps quiet, for the average order value (section 4.4)

**Goal.** Apply the chapter's rule (comment only on what exceeds one and a half times the standard deviation of past changes) to another indicator: the **weekly average order value**.

```python
js = j.set_index("date")
weekly = js[["revenue", "order_count"]].resample("W-SUN").sum().iloc[1:-1]
order_value = weekly["revenue"] / weekly["order_count"]
v = (order_value / order_value.shift(52) - 1).dropna()       # change over one year
noise = v.shift(1).rolling(26).std()                         # standard deviation of the 26 previous changes
signal = (v.abs() >= 1.5 * noise)["2025-01-12":]
print("weeks of 2025:", len(signal), "| commented on by the cautious generator:", int(signal.sum()))
print(f"standard deviation of the yearly change in order value: {v.std() * 100:.1f}% | "
      f"median: {v.median() * 100:+.1f}%")
```
<!--output-->
```text
weeks of 2025: 51 | commented on by the cautious generator: 10
standard deviation of the yearly change in order value: 7.5% | median: +1.3%
```

**Your turn.** Are the flagged weeks up, down, or both? What should a human add to the report?

## Exercises

### Exercise 4.1 ⭐ — Logbook or story? (section 4.1.1)

Here are four openings of a report on deliveries. Classify them as "logbook" or "story", and rewrite the worst one in a single sentence that gives the answer. (a) "This report presents the results of the analysis of deliveries from 2023 to 2025." (b) "Late deliveries more than double in December: over one parcel in two arrives after the promised date." (c) "We began by cleaning the deliveries file, then we calculated the delivery times." (d) "Should we change carriers? Not because of December, which affects every carrier; but carrier C is late all year long."

### Exercise 4.2 ⭐ — Writing a title that concludes (section 4.1.4)

For each descriptive title, compute the fact, then write a headline title: (a) "Gross margin by category in 2025"; (b) "Late rate by month in 2025"; (c) "Late rate by carrier in 2025". Check your numbers with `O.check_numbers`.

### Exercise 4.3 ⭐⭐ — The verb test (section 4.1.7)

For each sentence, say what has been **established** and correct the verb: (a) "The new home page increased conversion by 12% compared with the previous month." (b) "A two-week randomized test shows that the free delivery message increases orders by 4% (interval from 1% to 7%)." (c) "Customers who receive the newsletter buy twice as much as the others." (d) "On comparable days, promotion days have 19% more orders."

### Exercise 4.4 ⭐⭐ — The January drop (section 4.1.7)

"Orders are collapsing in January!" For each of the winters 2023-2024 and 2024-2025, compute the change between the four weeks from November 25 to December 22 and the four weeks from January 8 to February 4 of the following year (weeks are assigned by their Sunday). What do you answer to the author of the sentence?

### Exercise 4.5 ⭐ — Writing numbers (section 4.2.3)

Write the following values for the owner, with the right rounding and unit: effect = 0.19175, low end = 0.13539, high end = 0.25091, margin lost = −\$17,884.35, tipping point = 0.35830, on-time deliveries = 77.7% (this week) and 80.9% (same week last year). For the deliveries, give the drop in **points** and in **relative terms**.

### Exercise 4.6 ⭐⭐ — Rewriting a paragraph (section 4.2.2)

Rewrite this paragraph in three sentences at most, with the answer first and no jargon, then compare the readability measures (`O.readability`): "Within the framework of the analysis of deliveries for the year 2025, a calculation was performed of the late rate, defined as the proportion of deliveries whose actual date exceeds the promised date, which stands at 26.5%, with a considerable disparity depending on the period of the year under consideration, the rate reaching 54.0% in December compared with 21.7% during the remainder of the year."

### Exercise 4.7 ⭐⭐ — Know, not know, settle (section 4.2.5)

For the conclusion "carrier C is late all year long", fill in the three-column table of section 4.2.5: what we know, what we do not know, what it would take to settle it. Name at least one limitation that **could change** the conclusion.

### Exercise 4.8 ⭐⭐⭐ — A generated summary for the deliveries (section 4.2.7)

Write a function `delivery_summary(deliveries, year)` that returns a two-sentence summary (the year's late rate, December's rate versus the rest) **produced entirely by the code**, then check with `O.check_numbers` that no number is an orphan. Call it for 2023, 2024, and 2025.

### Exercise 4.9 ⭐⭐ — The five-line summary on carrier C (section 4.3.1)

From the computed numbers, write the five-line summary (context, finding, why, recommendation, decision requested) that proposes reducing carrier C's share. Give an email subject line. Measure the readability of the summary.

### Exercise 4.10 ⭐⭐ — The break-even point of the discount (section 4.3.4)

If the effect on orders were independent of the level of the discount, what share of the current discount could we keep at most without the margin increment turning negative? Give the formula, then compute it for the estimated effect and for both ends of the interval. What do you think of the robustness of the assumption?

### Exercise 4.11 ⭐⭐ — A baseline that accounts for growth (section 4.4.3)

In the weekly report, the comparison with "the same week last year" flags almost only increases, because the shop is growing. Correct this bias: subtract from each yearly change the **median** of the yearly changes of the 26 previous weeks, then count the weeks of 2025 that are flagged. Are the flagged weeks the same as before?

### Exercise 4.12 ⭐⭐⭐ — An order-of-magnitude check (section 4.4.4)

Add a check before sending that detects a **unit** error: the week's revenue must stay between 0.3 and 3 times the median of the 26 previous weeks. Write the function `magnitude_check(d, monday)`, test it on the intact data, then on data where one day's revenue has been multiplied by 100 (an entry error).

## Solutions

### Solution 4.1

(a) **Logbook** (it announces the content without saying anything); (b) **story**: the answer is in the sentence; (c) **logbook** (the order of the work); (d) **story in pyramid form**: question, answer, nuance. The worst is (a): it takes up the first line and teaches nothing. Rewritten: "**More than one parcel in four arrives late, and in December it is one in two; carrier C is the worst offender.**"

### Solution 4.2

```python
lines_2025 = x[x["order_date"].dt.year == 2025]
l = deliveries[deliveries["order_date"].dt.year == 2025]
cat = lines_2025.groupby("category")["margin"].sum().sort_values(ascending=False)
cat_share = cat / cat.sum() * 100
month = l.groupby(l["order_date"].dt.month)["late"].mean() * 100
carrier = l.groupby("carrier")["late"].mean() * 100
t_a = (f"Two categories, {cat.index[0]} and {cat.index[1]}, "
       f"bring in {cat_share.iloc[:2].sum():.0f}% of the 2025 margin")
t_b = (f"The late rate goes from {month.drop(12).mean():.0f}% on average "
       f"to {month[12]:.0f}% in December")
t_c = (f"Carrier C is late {carrier['Carrier C']:.0f}% of the time, "
       f"versus {carrier['Carrier A']:.0f}% for carrier A")
for t_ in (t_a, t_b, t_c):
    print(t_)
allowed = [cat_share.iloc[:2].sum(), month.drop(12).mean(), month[12],
           carrier["Carrier C"], carrier["Carrier A"], 2025]
print("numbers without a source:", O.check_numbers(" ".join([t_a, t_b, t_c]), allowed))
```
<!--output-->
```text
Two categories, Garden and Home, bring in 50% of the 2025 margin
The late rate goes from 22% on average to 54% in December
Carrier C is late 52% of the time, versus 15% for carrier A
numbers without a source: []
```

Each title states a conclusion that can be checked on the corresponding figure. One trap: the average of the eleven months is an **average of monthly averages**, slightly different from the "outside December" rate of application 4.1 (weighted by the number of deliveries). For a title rounded to the nearest percent, the two are equivalent; for an appendix table, we would give the definition.

### Solution 4.3

(a) What has been established is a **before/after difference** (no control for the season or for other changes): "conversion has risen by 12% since the launch of the new home page"; do not write "thanks to". (b) A **randomized experiment**: we can write "increased", with the interval, and state the duration. (c) An **association** (customers who sign up are already more active): "customers who receive the newsletter buy twice as much, but they may already have been better customers". (d) A **comparison with all else equal** (regression with controls), which allows "on comparable days, we observe…" and does not allow "the promotion causes" without reservation.

### Solution 4.4

```python
s = j.set_index("date")["order_count"].resample("W-SUN").sum().iloc[1:-1]
for y in (2023, 2024):
    dec, jan = s[f"{y}-11-25":f"{y}-12-22"].mean(), s[f"{y + 1}-01-08":f"{y + 1}-02-04"].mean()
    print(f"winter {y}-{y + 1}: late November-December {dec:.0f} → January {jan:.0f} orders per week",
          f"({O.fmt((jan / dec - 1) * 100, 0, True)}%)")
```
<!--output-->
```text
winter 2023-2024: late November-December 351 → January 210 orders per week (−40%)
winter 2024-2025: late November-December 392 → January 215 orders per week (−45%)
```

The January "collapse" happens **every year**: it is the end of the holiday season. The sentence is accurate, but it says nothing unusual; the right comparison is **January versus January** of the previous year (the cherry-picking case, section 4.1.7).

### Solution 4.5

```python
print(f"effect: {sig(0.19175 * 100):.0f}% "
      f"(between {sig(0.13539 * 100):.0f}% and {sig(0.25091 * 100):.0f}%)")
print("margin lost:", O.usd(sig(-17884.35)),
      f"| tipping point: {sig(0.35830 * 100):.0f}% more orders")
pts, rel = 77.7 - 80.9, (77.7 / 80.9 - 1) * 100
print("on-time deliveries:", O.fmt(pts, 1, True), "points, that is,",
      O.fmt(rel, 0, True) + "% in relative terms")
```
<!--output-->
```text
effect: 19% (between 14% and 25%)
margin lost: −$18,000 | tipping point: 36% more orders
on-time deliveries: −3.2 points, that is, −4% in relative terms
```

We write: "about 19% more orders (between 14% and 25%), a loss of margin of about \$18,000, a tipping point of 36%; on-time deliveries fall by 3.2 points (4% in relative terms)". The extra decimals would only be false knowledge.

### Solution 4.6

One possible rewriting: "**One parcel in four arrived late in 2025 (26.5%). In December it was one in two (54%), versus one in five the rest of the year (22%).**" Let us measure both versions.

```python
before = ("Within the framework of the analysis of deliveries for the year 2025, "
          "a calculation was performed of the late rate, "
          "defined as the proportion of deliveries whose actual date exceeds the promised date, "
          "which stands at 26.5%, "
          "with a considerable disparity depending on the period of the year under consideration, "
          "the rate reaching 54.0% in December "
          "compared with 21.7% during the remainder of the year.")
after = ("One parcel in four arrived late in 2025 (26.5%). "
         "In December it was one in two (54%), versus one in five the rest of the year (22%).")
print(pd.DataFrame({"before": O.readability(before), "after": O.readability(after)}).to_string())
```
<!--output-->
```text
                    before  after
sentences              1.0    2.0
words                 65.0   27.0
words_per_sentence    65.0   13.5
technical_terms        0.0    0.0
numbers                4.0    4.0
```

The original sentence has 65 words, and its one idea is drowned; the rewrite says the same thing in 27 words and two short sentences, with the answer at the beginning and the three rates compared with one another. The details of the definition go into the "Data" section of the report.

### Solution 4.7

Here is one way to fill in the table.

| What we know | What we do not know | What it would take to settle it |
|---|---|---|
| Carrier C was late 52% of the time in 2025, versus 15% for carrier A; outside December, 46% versus 11%. | Whether the delays come from the carrier or from the **destinations** it is given (more distant areas, heavier parcels). | Compare at equal destination and weight, or send comparable parcels with both carriers. |
| The December delays affect all three carriers, and each one's share of the parcels is about the same as outside December. | Whether carrier C is cheaper, and whether the cost of a delay (complaints, refunds) exceeds the savings. | Put a number on the cost per parcel and the cost of a delay. |
| The mix of carriers does not explain the December increase. | Whether customers who receive a late parcel buy again less often. | Track repurchases according to lateness. |

The first limitation **could change the conclusion**: if carrier C serves the most difficult areas, replacing it would solve nothing. That is why the recommendation is a test, not an immediate switch.

### Solution 4.8

```python
def delivery_summary(deliveries, year):
    l = deliveries[deliveries["order_date"].dt.year == year]
    dec = l["order_date"].dt.month == 12
    t, td, tr = l["late"].mean() * 100, l[dec]["late"].mean() * 100, l[~dec]["late"].mean() * 100
    text = (f"In {year}, {t:.0f}% of deliveries arrived late. "
            f"In December, it was {td:.0f}% of deliveries, versus {tr:.0f}% the rest of the year.")
    return text, O.check_numbers(text, [year, t, td, tr])
for y in (2023, 2024, 2025):
    text, orphans = delivery_summary(deliveries, y)
    print(text, "| without a source:", orphans)
```
<!--output-->
```text
In 2023, 27% of deliveries arrived late. In December, it was 55% of deliveries, versus 22% the rest of the year. | without a source: []
In 2024, 26% of deliveries arrived late. In December, it was 58% of deliveries, versus 21% the rest of the year. | without a source: []
In 2025, 27% of deliveries arrived late. In December, it was 54% of deliveries, versus 22% the rest of the year. | without a source: []
```

A number is an orphan if it matches none of the values given to the check. Here, all of them are produced by the calculation: the list is empty, by construction.

### Solution 4.9

```python
lt = deliveries[deliveries["order_date"].dt.year == 2025]
is_c = lt["carrier"] == "Carrier C"
share_c = is_c.mean() * 100
late_c, late_ab = lt[is_c]["late"].mean() * 100, lt[~is_c]["late"].mean() * 100
five = [f"Context: carrier C delivers {share_c:.0f}% of the 2025 parcels.",
        f"Finding: it is late {late_c:.0f}% of the time, versus {late_ab:.0f}% for the other two.",
        "Why: the gap also exists outside December; it does not come from the season.",
        "Recommendation: give carrier C fewer parcels for three months and compare.",
        "Decision requested: approval of this test by November 15."]
print("Subject: Deliveries: carrier C late one time in two, test proposed")
print("\n".join(five)); print(O.readability(" ".join(five)))
```
<!--output-->
```text
Subject: Deliveries: carrier C late one time in two, test proposed
Context: carrier C delivers 20% of the 2025 parcels.
Finding: it is late 52% of the time, versus 20% for the other two.
Why: the gap also exists outside December; it does not come from the season.
Recommendation: give carrier C fewer parcels for three months and compare.
Decision requested: approval of this test by November 15.
{'sentences': 5, 'words': 57, 'words_per_sentence': 11.4, 'technical_terms': 0, 'numbers': 5}
```

### Solution 4.10

Take `N` orders observed during the promotion, an effect `x` (so `N / (1 + x)` orders without the promotion), and a margin per order `m₀` outside promotions. Let `Δ = m₀ − m₁` be the gap in margin per order (outside minus during promotions). If the discount is reduced to a share `p` of the current one, with the effect assumed unchanged, the promotion brings in `N (m₀ − p·Δ) − N m₀ / (1 + x)`. This is zero for

p* = m₀ · x / ((1 + x) · Δ).

```python
N, delta = a["n_orders"], a["mo_reg"] - a["mo_promo"]
for name, xx in {"low end": a["e_low"], "estimate": a["e"], "high end": a["e_high"]}.items():
    pstar = a["mo_reg"] * xx / ((1 + xx) * delta)
    inc100 = N * a["mo_promo"] - N / (1 + xx) * a["mo_reg"]
    print(f"{name:8s}: effect {xx * 100:+.1f}% → keep at most {pstar * 100:.0f}% of the discount; "
          f"increment at 100%: {O.usd(inc100 / 1000, 0, True)} thousand")
```
<!--output-->
```text
low end : effect +13.5% → keep at most 45% of the discount; increment at 100%: −$25 thousand
estimate: effect +19.2% → keep at most 61% of the discount; increment at 100%: −$18 thousand
high end: effect +25.1% → keep at most 76% of the discount; increment at 100%: −$11 thousand
```

Even at the low estimate, keeping less than half of the discount is enough to get back to break-even, if the effect holds. But the assumption is **fragile**: the smaller the discount, the fewer orders it attracts, and the effect is not the same at 100% and at 45% of the discount. Hence the recommended randomized test, which measures the effect at a given discount.

### Solution 4.11

```python
js = j.set_index("date")
revenue = js["revenue"].resample("W-SUN").sum().iloc[1:-1]
v = (revenue / revenue.shift(52) - 1).dropna()
growth = v.shift(1).rolling(26).median()               # overall growth over the 26 previous weeks
noise = (v - growth).shift(1).rolling(26).std()
before = (v.abs() >= 1.5 * v.shift(1).rolling(26).std())["2025-01-12":]
after = ((v - growth).abs() >= 1.5 * noise)["2025-01-12":]
print("weeks flagged before the correction:", int(before.sum()), "| after:", int(after.sum()),
      "| flagged in both cases:", int((before & after).sum()))
corrected = (v - growth)["2025-01-12":]
print("2025 changes corrected for growth:", O.fmt(corrected.min() * 100, 0, True) + "%",
      "to", O.fmt(corrected.max() * 100, 0, True) + "%")
```
<!--output-->
```text
weeks flagged before the correction: 10 | after: 5 | flagged in both cases: 5
2025 changes corrected for growth: −22% to +35%
```

The correction removes the overall growth and leaves the deviations from the trend. It halves the number of flagged weeks: the five that remain were already among the ten, and they are the most interesting ones. It adds some complexity (a second parameter, the 26-week window) that must be documented in the report's specification sheet.

### Solution 4.12

```python
def magnitude_check(d, monday):
    revenue = d["days"].set_index("date")["revenue"]
    weekly = revenue.resample("W-MON", label="left", closed="left").sum()       # weeks named by their Monday
    monday = pd.Timestamp(monday)
    ref = weekly[weekly.index < monday].tail(26).median()
    return 0.3 <= weekly.loc[monday] / ref <= 3

damaged = d["days"].copy(); damaged.loc[damaged["date"] == "2025-11-12", "revenue"] *= 100
for name, jj in {"intact data": d["days"], "one day × 100": damaged}.items():
    ok = magnitude_check({"days": jj}, "2025-11-10")
    print(name, "→ order-of-magnitude check:", "OK" if ok else "FAILED")
```
<!--output-->
```text
intact data → order-of-magnitude check: OK
one day × 100 → order-of-magnitude check: FAILED
```

The check catches the unit error that the completeness checks (days present, missing values) do not see: all the days are there and nothing is missing, but the week is worth nearly twenty times the usual amount. It must be tuned with care (a holiday week can double the revenue); the range from 0.3 to 3 is wide on purpose.

## Hints for the applications

Some hints for the "Your turn" questions of the applications.

**Application 4.1 (deliveries).** The definition of a late delivery (actual date later than the promised date) and the breakdown by delivery mode go into the appendix. Page 3 ("Every carrier gets worse in December") forestalls the objection "maybe it is just one carrier that falters in December": it shows that the decline is general, so the mix of carriers does not explain the December increase.

**Application 4.2 (titles).** For the gap between 2023 and 2025, we compute the change in annual revenue, then write it with its comparison.

```python
rev_y = j.groupby("year")["revenue"].sum()
growth_2y = (rev_y[2025] / rev_y[2023] - 1) * 100
title = (f"Revenue grew by {growth_2y:.0f}% in two years, "
         f"from {O.usd(rev_y[2023] / 1000)} thousand to {O.usd(rev_y[2025] / 1000)} thousand")
print(title, "| without a source:", O.check_numbers(title, [growth_2y, rev_y[2023], rev_y[2025]]))
```
<!--output-->
```text
Revenue grew by 16% in two years, from $1,139 thousand to $1,325 thousand | without a source: []
```

The tool reads "\$1,139 thousand" as 1,139,000: the allowed values are therefore given in dollars.

**Application 4.3 (draft).** The two orphans are "\$47,000" (the discounts are worth \$46 thousand) and "-\$19,000" (the balance is −\$18 thousand). To quote the interval: "the effect is 19%, between 14% and 25%"; these three numbers pass the check if they are in the list (`a["e"] * 100`, `a["e_low"] * 100`, `a["e_high"] * 100`).

**Application 4.4 (editions).** The summer edition is the least bad in margin per order, but each edition covers only a small number of days (63, 63, and 27): the difference may come from the season as much as from the discount. We conclude only after comparing with the margin per order **outside promotions in the same season**.

**Application 4.5 (sensitivity).** The increment is positive over the whole range of the interval as soon as we keep only 45% of the discount or less (the grid shows it at 25%). The hidden assumption is that the effect is independent of the discount.

**Application 4.6 (average order value).** Of the 10 flagged weeks, 8 are up (by 11% to 15%) and 2 are down (by 11% to 13%): both directions occur, because the average order value does not follow the growth in revenue. A human would add the reason when they know it (a large order, a new product range, a campaign) or "to be examined".
