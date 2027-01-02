# Chapter 5: Presenting to Nontechnical Audiences — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 5 of the book: you will **prepare** a meeting (who decides, what to say to whom), **translate** numbers and jargon, **check** that your material is readable, and **write** a recommendation that can be carried out, a ten-minute plan, a scoping sheet, and a meeting recap. There is little calculation and a lot of **sentences**: really write them, and say them out loud if you can. The workbook stands alone: it reloads its data.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch05 as O
D = os.environ["DATA"]
F = O.facts(D)
SIM = O.incremental_simulation(F)
print("promotion days:", F["promo_days"], "| sessions:", F["n_sessions"])
```
<!--output-->
```text
promotion days: 153 | sessions: 127022
```

The code blocks use the dictionary `F` (the numbers of the analyses, already computed), the table `SIM` (the 5,000 simulated margin gaps), and the module `O` (the chapter's tools): all three come from the file `build/tools_ch05.py`, where `D` is the data folder.

```python noexec
import tools_ch05 as O
F = O.facts(D)                        # the numbers of the analyses
SIM = O.incremental_simulation(F)     # 5,000 simulated margin gaps
```

## Applications

### Application 5.1 — One result, three audiences (section 5.1.3)

**Goal.** Start from the numbers of the promotion analysis and write the same conclusion for three people: the owner (the money), the logistics manager (the workload), the lender (the risk).

**Step 1: the facts.** We gather the numbers, **rounded**; you will round them further when you say them.

```python
facts = {"additional orders (%)": F["e"] * 100, "low end of the range (%)": F["e_low"] * 100,
         "high end of the range (%)": F["e_high"] * 100,
         "margin per order, no promotion ($)": F["mo_np"], "margin per order, promotion ($)": F["mo_p"],
         "margin lost in three years ($)": -F["incr"], "tipping point (%)": F["threshold"] * 100,
         "negative simulations (%)": (SIM < 0).mean() * 100}
print(pd.Series(facts).round(1).to_string())
```
<!--output-->
```text
additional orders (%)                    19.2
low end of the range (%)                 13.5
high end of the range (%)                25.1
margin per order, no promotion ($)       32.1
margin per order, promotion ($)          23.6
margin lost in three years ($)        17884.4
tipping point (%)                        35.8
negative simulations (%)                 99.0
```

**Step 2: three sentences.** Complete each one with **a single main number**.

| Audience | Their question | Your sentence (to write) |
|---|---|---|
| Owner | How much does this cost me? | "As they stand, our promotions have cost us about \$… of margin in three years." |
| Logistics manager | How many more parcels? | "Promotions add about …% more orders to prepare." |
| Lender | What is the risk? | "In …% of the simulations, …; it would take …% more orders." |

**Step 3: check.** Each sentence must take less than twenty seconds to say out loud and contain **no jargon** (p-value, confidence interval, log, residual).

**Your turn.** Write a fourth sentence for a new employee in the sales department, who has never heard of the analysis.

### Application 5.2 — Points, percent, and "out of 100" (sections 5.1.4 and 5.1.5)

**Goal.** Say the same gaps in three ways, then choose the most honest one.

**Step 1: the table of rates.** Conversion by traffic source.

```python
c = pd.Series(F["conv"]).mul(100).round(2).sort_values(ascending=False)
t = pd.DataFrame({"conversion (%)": c, "per 1,000 visits": (c * 10).round(0),
                  "one visit in": (100 / c).round(0)})
print(t.to_string())
```
<!--output-->
```text
          conversion (%)  per 1,000 visits  one visit in
email               8.68              87.0          12.0
direct              6.94              69.0          14.0
organic             4.02              40.0          25.0
referral            3.76              38.0          27.0
paid                3.01              30.0          33.0
social              2.16              22.0          46.0
```

**Step 2: points or percent?** Between the best source (email) and the weakest (social media), compute the gap **in percentage points** and the **ratio**.

```python
high, low = c.iloc[0], c.iloc[-1]
print("gap:", round(high - low, 1), "points | ratio:", round(high / low, 1), "times")
```
<!--output-->
```text
gap: 6.5 points | ratio: 4.0 times
```

**Step 3: the right sentence.** For the owner: "Email converts … times as well as social media; out of 1,000 visits, that makes … more orders." For a technical audit: "The gap is … percentage points."

**Your turn.** Do the same for the late delivery rate of the three carriers (`F["late_carrier"]`): write a sentence that gives **the basis for comparison**.

### Application 5.3 — Contrast and color blindness (section 5.1.6)

**Goal.** Check that your material is readable before you project it.

**Step 1: the contrast of the palette.** Contrast ratio of each color on a white background, with the verdict for body text (threshold 4.5) and for large elements (threshold 3).

```python
t = O.contrast_table()
t["body text (≥ 4.5)"] = np.where(t["on white"] >= 4.5, "yes", "no")
t["large elements (≥ 3)"] = np.where(t["on white"] >= 3, "yes", "no")
print(t.to_string(index=False))
```
<!--output-->
```text
     color  on white body text (≥ 4.5) large elements (≥ 3)
      blue       4.4                no                  yes
    orange       3.2                no                  yes
      aqua       2.8                no                   no
    violet       8.6               yes                  yes
       red       4.0                no                  yes
 text gray       7.9               yes                  yes
muted gray       3.6                no                  yes
```

**Step 2: a dark background.** Are the same colors easier to read on the midnight blue background `#14213d`?

```python
for name, c in {"orange": O.S.ORANGE, "aqua": O.S.AQUA, "white": "#ffffff", "muted gray": O.S.MUTED}.items():
    print(f"{name:10s} on #14213d: {O.contrast(c, '#14213d'):.1f}")
```
<!--output-->
```text
orange     on #14213d: 5.0
aqua       on #14213d: 5.7
white      on #14213d: 16.0
muted gray on #14213d: 4.4
```

**Step 3: decision.** For each color, write down **where to use it**: body text, title, line, background.

**Your turn.** Choose two colors to tell "Shop" and "Website" apart in a projected chart, so that they can also be told apart with protanopia (figure in section 5.1.6 of the book): which ones, and **which other sign** do you add (direct label, dashed line)?

### Application 5.4 — Stating the uncertainty, writing the recommendation (sections 5.2.3 and 5.2.4)

**Goal.** Go from the simulation to an honest sentence, then to a recommendation that can be carried out.

**Step 1: what the simulation says.** The direction (the sign) and the size (the range).

```python
low, med, high = np.percentile(SIM, [5, 50, 95])
print(f"share of negative simulations: {(SIM < 0).mean() * 100:.0f}%")
print(f"90% range: {low:,.0f} to {high:,.0f} dollars | median: {med:,.0f} dollars")
```
<!--output-->
```text
share of negative simulations: 99%
90% range: -32,456 to -3,416 dollars | median: -17,864 dollars
```

**Step 2: the sentence.** Complete it, rounding to the nearest hundred dollars: "We are sure of the …: …. We are less sure of the …: from … to … dollars over three years."

**Step 3: the recommendation in five fields.** Fill in the sheet for the decision "test a 10% discount".

| Field | Content |
|---|---|
| **Who** | … |
| **What** | … |
| **When** | … |
| **How much** (cost, maximum risk) | … |
| **How to measure** (metric, threshold, review date) | … |

**Your turn.** Imagine that the owner replies: "I cannot wait for the review." Which **short version** of the recommendation do you propose?

### Application 5.5 — A ten-minute plan, timed (sections 5.2.2 and 5.2.8)

**Goal.** Build the timing, then check that it holds. Here the questions are **included** in the ten minutes, so each piece of evidence is shorter than in the book's plan.

**Step 1: the plan.** We put it in a table with the length of each block.

```python
plan = pd.DataFrame({"block": ["Answer", "Evidence 1", "Evidence 2", "Evidence 3",
                               "Recommendation", "Decision requested", "Questions"],
                     "minutes": [1, 1.5, 1.5, 1.5, 1.5, 0.5, 2.5]})
print(plan.to_string(index=False), "\ntotal:", plan["minutes"].sum(), "minutes")
```
<!--output-->
```text
             block  minutes
            Answer      1.0
        Evidence 1      1.5
        Evidence 2      1.5
        Evidence 3      1.5
    Recommendation      1.5
Decision requested      0.5
         Questions      2.5 
total: 10.0 minutes
```

**Step 2: the word budget.** When we speak, we say about 120 to 140 words a minute. Compute the **maximum** number of words for the spoken part (without the questions).

```python
spoken = plan.loc[plan["block"] != "Questions", "minutes"].sum()
print("maximum words:", int(spoken * 120), "to", int(spoken * 140))
```
<!--output-->
```text
maximum words: 900 to 1050
```

**Step 3: your draft.** Write the text of the "Answer" (one minute), then count its words with `len(text.split())`.

**Your turn.** Add a safety margin of two minutes: which block do you cut first if the meeting is shortened, and why?

### Application 5.6 — A scoping sheet (section 5.3.5)

**Goal.** Turn a vague request ("deliveries are a problem in December") into a testable question.

**Step 1: what the data already say.** Before the interview, we take a look.

```python
t = pd.DataFrame({"late (%)": {"December": F["late_dec"] * 100, "other months": F["late_not_dec"] * 100,
                               "whole year": F["late"] * 100}}).round(1)
print(t.to_string())
```
<!--output-->
```text
              late (%)
December          55.5
other months      21.6
whole year        26.6
```

**Step 2: the carriers.** The late delivery rate by carrier, and the share of damaged parcels.

```python
tr = pd.DataFrame({"late (%)": F["late_carrier"],
                   "damaged parcels (%)": F["damaged_carrier"]}).mul(100).round(1)
print(tr.to_string())
```
<!--output-->
```text
           late (%)  damaged parcels (%)
Carrier A      16.0                  0.9
Carrier B      26.6                  1.4
Carrier C      51.0                  4.1
```

**Step 3: the sheet.** Fill it in, one sentence per field.

```python
sheet = {"original request": "…", "testable question": "…",
         "decision the answer informs": "…", "metric and definition": "…",
         "scope and period": "…", "data and limits": "…",
         "success criterion": "…", "deadline": "…", "approved by": "…"}
print(len(sheet), "fields to fill in")
```
<!--output-->
```text
9 fields to fill in
```

**Your turn.** Write the **six questions** of the interview with the logistics manager (open questions, none that suggests the answer).

### Application 5.7 — Recap and disagreement over numbers (sections 5.2.8 and 5.4.4)

**Goal.** Reconcile two revenue numbers, then write a five-line recap.

**Step 1: two numbers.** The owner talks about **gross** revenue, the accountant about revenue **net of returns**.

```python
orders = pd.read_csv(os.path.join(D, "orders.csv")); lines = pd.read_csv(os.path.join(D, "order_lines.csv"))
ret = pd.read_csv(os.path.join(D, "returns.csv"))
x = lines.merge(orders[["order_id", "order_date", "channel"]], on="order_id")
x = x[x["order_date"] >= "2025-01-01"]
x = x.merge(ret[["line_id", "refund_amount"]], on="line_id", how="left").fillna({"refund_amount": 0})
t = x.groupby("channel")[["amount", "refund_amount"]].sum()
t.loc["Total"] = t.sum(); t["net"] = t["amount"] - t["refund_amount"]
print(t.round(0).rename(columns={"amount": "gross", "refund_amount": "refunded"}).to_string())
```
<!--output-->
```text
             gross  refunded        net
channel                                
Shop      560974.0   18456.0   542518.0
Social    146074.0    9429.0   136645.0
Website   617715.0   56583.0   561132.0
Total    1324764.0   84469.0  1240295.0
```

**Step 2: the gap explained.** Check that "gross − refunded = net" holds on every row of the table, then write a sentence that names the two definitions.

**Step 3: the recap.** Five lines: **decision made**, **person responsible**, **deadline**, **metric to follow**, **open point**. Write it for Thursday's meeting.

**Your turn.** Write the **correction** message you would send if, the next day, you discovered that the gross number had been presented as if it were net.

## Exercises

### Exercise 5.1 ⭐ — Who decides? (section 5.1.1)

A meeting is about the decision to **open a second pickup point** in another city. Present are the owner, the accountant, the logistics manager, someone from marketing, and an outside adviser who does not like numbers. Put each of them in one of the four roles (decision maker, expert, user, skeptic) and say, for each one, **what they will want to know first**.

### Exercise 5.2 ⭐ — Points or percent? (section 5.1.5)

Over the year, the conversion rate goes from 4.8% to 5.3%. Write the change **in percentage points**, **in percent**, and **"out of 1,000"**, then say which one you choose for a presentation to the owner, and why.

### Exercise 5.3 ⭐⭐ — Translating jargon (section 5.1.4)

Translate each of these into one sentence for the owner, with no technical term:
1. "The coefficient of the promotion variable is 0.175, with a 95% confidence interval of [0.127, 0.224]." (The model explains the logarithm of the number of orders: a coefficient $b$ means a change of $e^b-1$.)
2. "The regression is adjusted for the season, the day of the week, and the trend."
3. "The test did not reject the null hypothesis, the p-value is 0.31."

### Exercise 5.4 ⭐⭐ — The right text on the right background (section 5.1.6)

A slide has a white background and three pieces of text: a title in orange, a caption in muted gray, a number in dark gray. Compute the contrast of each with `O.contrast` and correct what does not pass. Same question on a very light gray background, `#f2f2f2`.

### Exercise 5.5 ⭐ — The answer first (section 5.2.1)

Here is the opening of a presentation: "I am going to present the method, then the data, then the results." Rewrite it as **one sentence** that gives the answer, and add the sentence that announces what you are asking of the room.

### Exercise 5.6 ⭐⭐ — Titles that say something (section 5.2.2)

For each of the three figures, replace the label-title with a sentence-title that is **true** (check the number against the data):
1. "Late deliveries by carrier" (bars for the three carriers).
2. "Conversion by source" (bars for the six sources).
3. "Margin per order, promotion or not" (two bars).

### Exercise 5.7 ⭐⭐ — A sentence that states the uncertainty (section 5.2.3)

The effect of promotions on orders is estimated at +19%, with a range from 14% to 25%. Write three sentences: one for the owner, one for a critical auditor, and a **wrong** one (which promises a precision we do not have). Use `F` and `SIM` to compute the three numbers you need.

### Exercise 5.8 ⭐⭐ — Making a recommendation that can be carried out (section 5.2.4)

Someone suggests: "We should improve deliveries in December." Rewrite it in five fields (who, what, when, how much, how to measure), using the carriers and the month of December.

### Exercise 5.9 ⭐⭐⭐ — A mistake discovered during the meeting (sections 5.2.6 and 5.2.7)

During the meeting, the accountant asks: "This +19%, is that 19 more points of conversion?" You see that the sentence on your slide can be misread. 1) Compute what +19% would really give on a conversion rate of 4.78%. 2) Write the **spoken answer** (three sentences) and the **correction of the slide**.

### Exercise 5.10 ⭐ — A question that can be tested (section 5.3.1)

Turn each of these requests into a testable question, with the metric:
1. "I want a dashboard."
2. "We need to understand why we are losing customers."
3. "Can you look at whether the advertising works?"
4. "There are too many returns."

### Exercise 5.11 ⭐⭐ — Interview and stakeholder map (sections 5.3.2 and 5.3.3)

You have to scope an analysis of late deliveries. 1) Place on a power-interest grid: the owner, the logistics manager, Carrier C, customer service, the accountant. 2) Write five questions for the owner, including one that begins with "If you had the answer tomorrow, what would you do differently?".

### Exercise 5.12 ⭐⭐ — Negotiating a deadline (section 5.4.2)

One Monday, the owner asks: "Can you do me a full analysis of the late deliveries, with the causes, for Wednesday?" You need a week for the full analysis. Write your answer following the formula: **acknowledge, state the cost, offer, ask for a choice**, with two options.

### Exercise 5.13 ⭐⭐⭐ — Two conversion numbers (section 5.4.4)

One colleague announces a conversion rate of 4.8%, another one of 3.4%. Both used `web_sessions.csv`, and neither made a calculation error. Compute the conversion **by source**, recover the overall number as a **weighted average**, find which subset of sources gives 3.4%, and write the **reconciliation sentence** to send to both.

## Solutions

### Solution 5.1

A possible classification (another is acceptable if you can justify it):

| Person | Role | What they will want to know first |
|---|---|---|
| Owner | Decision maker | How much does it cost, and when does it pay off? |
| Accountant | Expert (numbers) | Where do the numbers come from, and on what assumptions? |
| Logistics manager | User | How will the pickup point be supplied, and by whom? |
| Marketing | User | Which customers, which communication? |
| Outside adviser | Skeptic | Why trust these numbers? What happens if they are wrong? |

A table will not convince the skeptic: you need **a concrete example**, and a word about what you do not know.

### Solution 5.2

```python
a, b = 4.8, 5.3
print(f"points: {b - a:.1f} | relative: {(b / a - 1) * 100:.1f}% | out of 1,000: {a * 10:.0f} → {b * 10:.0f}")
```
<!--output-->
```text
points: 0.5 | relative: 10.4% | out of 1,000: 48 → 53
```

Conversion rises by **0.5 percentage point**, that is **+10%** in relative terms, that is **5 more orders per 1,000 visits** (from 48 to 53). For the owner, choose "**five more orders per 1,000 visits**": concrete, with no ambiguity about the base. Avoid "+10%" on its own (people imagine a jump of ten points); "0.5 point" on its own looks tiny.

### Solution 5.3

1. "On promotion days, the shop receives about **19% more orders**; allowing for the margin of error, between 14% and 25%."
2. "We compared promotion days with **comparable** days (same season, same day of the week, same trend), not with the whole year."
3. "With these data, **we cannot claim** that there is a difference; that does not mean there is none, only that the test is not precise enough to tell."

The first one converts the coefficient: $e^{0.175}-1\approx 0.19$, and the bounds give $0.14$ and $0.25$. The third is the trickiest: "there is no difference" would be **wrong**.

### Solution 5.4

```python
for name, c in {"orange": O.S.ORANGE, "muted gray": O.S.MUTED, "dark gray": O.S.INK2}.items():
    print(f"{name:10s} on white: {O.contrast(c):.1f} | on #f2f2f2: {O.contrast(c, '#f2f2f2'):.1f}")
```
<!--output-->
```text
orange     on white: 3.2 | on #f2f2f2: 2.9
muted gray on white: 3.6 | on #f2f2f2: 3.2
dark gray  on white: 7.9 | on #f2f2f2: 7.1
```

Orange (3.2) does not pass for body text; for a large title it only just clears the threshold of 3, and it falls below it on light gray. Muted gray (3.6) is enough only for large text, which a caption rarely is. **Dark gray** passes everywhere. Correction: title in dark gray or dark blue, orange kept for a **line** or a **large highlighted number** on a white background, caption in dark gray. On light gray, every ratio falls: avoid putting gray on gray.

### Solution 5.5

"**As they stand, our promotions have cost us about \$18,000 of margin in three years; I propose to test a smaller discount at the next one.**" Then: "**I am asking you today to approve this test on half of the products.**" The first sentence gives the answer and the proposal, the second the decision you expect; the method will come **afterward**, if someone asks for it.

### Solution 5.6

```python
print({k: round(v * 100) for k, v in F["late_carrier"].items()})
print({k: round(v * 100, 1) for k, v in F["conv"].items()})
print(round(F["mo_np"], 1), round(F["mo_p"], 1), round((F["mo_p"] / F["mo_np"] - 1) * 100))
```
<!--output-->
```text
{'Carrier A': 16, 'Carrier B': 27, 'Carrier C': 51}
{'direct': 6.9, 'email': 8.7, 'organic': 4.0, 'paid': 3.0, 'referral': 3.8, 'social': 2.2}
32.1 23.6 -26
```

1. "**One in two parcels delivered by Carrier C arrives late**, against one in six for Carrier A." (51% against 16%.)
2. "**Email converts four times as well as social media**: 8.7% of visits against 2.2%."
3. "**During promotions, each order brings in \$24 of margin instead of \$32**" (a quarter less).

### Solution 5.7

```python
low, high = np.percentile(SIM, [5, 95])
print(f"direction: {(SIM < 0).mean() * 100:.0f}% losses | size: {low:,.0f} to {high:,.0f} dollars")
print(f"effect on orders: {F['e'] * 100:.0f}% ({F['e_low'] * 100:.0f}% to {F['e_high'] * 100:.0f}%)")
```
<!--output-->
```text
direction: 99% losses | size: -32,456 to -3,416 dollars
effect on orders: 19% (14% to 25%)
```

*For the owner*: "**We are sure of the direction**: promotions lose margin, in 99 simulations out of 100. **We are less sure of the size**: over three years, the loss is between \$3,400 and \$32,500, and our best estimate is about \$18,000."

*For the auditor*: "The estimated effect on orders is +19% (95% interval: 14% to 25%); the margin lost is \$18,000 (90% range: \$3,400 to \$32,500), and only 1% of the simulations show a gain. The effect comes from a regression, not from an experiment."

*The wrong sentence*: "Promotions bring in exactly **19.2%** more orders." (False precision: the number is an estimate, never exact.) The three numbers: 19%, the range from 14% to 25%, and the percentage of negative simulations.

### Solution 5.8

One possible version:

| Field | Content |
|---|---|
| **Who** | The logistics manager, with Carrier C and one other carrier. |
| **What** | For half of the parcels that would go to Carrier C, drawn at random, use another carrier instead. |
| **When** | Decision before October 15; trial from November 15 to December 31. |
| **How much** | Extra cost to be worked out before the decision; maximum risk: a month and a half of extra cost on half of these parcels. |
| **How to measure** | Late delivery rate (delivery after the promised date), compared with Carrier C over the same period; review on January 20, once the last parcels have arrived. |

Late deliveries in December (55.5%) are about two and a half times as frequent as in the rest of the year (21.6%), and Carrier C is the worst (51% over the whole period): the trial **checks** that the carrier really is the cause, rather than the month.

### Solution 5.9

```python
c = F["conv_overall"] * 100
print(f"conversion: {c:.2f}% → with +19%: {c * (1 + F['e']):.2f}% (+{c * F['e']:.2f} point)")
```
<!--output-->
```text
conversion: 4.78% → with +19%: 5.70% (+0.92 point)
```

"No, it is **19% more orders**, not 19 points of conversion: if the number of visits does not change, a conversion rate of about 4.8% would go up to 5.7%, **a little under one point** more. Your question is the right one: my slide is confusing. I am correcting it right now." Correction of the slide: "**+19% orders on promotion days, compared with similar days (119 orders instead of 100)**". Say thank you, correct it **in front of everyone**, and send the corrected version with the recap.

### Solution 5.10

1. "Which three decisions will the owner make every Monday, and which numbers do they need for each?" → start from the decisions, not from the dashboard. (Metric: one per decision, for example the number of products at risk of a stockout within 15 days.)
2. "Among the customers of 2024, what share did not order again in 2025, and does this rate vary with the acquisition channel?" (Metric: share of customers with no new order within twelve months.)
3. "In the same season, do the weeks with higher advertising spend have more orders?" (Metric: daily orders adjusted for the season. Only an experiment would prove that the advertising is the cause.)
4. "Is the return rate above the usual level of the category, and in which category?" (Metric: returns / lines sold, by category.)

### Solution 5.11

1\) The grid, for this question:

| | High power | Low power |
|---|---|---|
| **High interest** | Owner, logistics manager (involve closely) | Customer service (update regularly) |
| **Low interest** | Accountant (keep informed) | Carrier C (monitor, without inviting them into the room) |

The logistics manager moves up compared with the map in section 5.3.3: on deliveries, they make part of the decisions. A map is valid for **one** question.

2\) Questions for the owner: (1) "What made you ask the question?" (2) "Which decision depends on the answer?" (3) "What do you call a late delivery?" (4) "What would make you change carriers?" (5) "**If you had the answer tomorrow, what would you do differently?**" The last one is the most useful: it separates a curiosity from a decision.

### Solution 5.12

"I understand that you need this quickly. A full analysis of the causes takes **a week**, because I have to cross-check the deliveries, the carriers, and the months. I can offer you two things: **(a)** for Wednesday, a **first reading** of what we can already see (late deliveries in December, by carrier), without the causes; **(b)** the full analysis for next Monday. Which do you prefer, or would you like both?" The answer acknowledges, puts a number on the cost, **offers**, and asks for a **choice**. It does not say no, and it does not promise what you could not deliver.

### Solution 5.13

```python
sess = pd.read_csv(os.path.join(D, "web_sessions.csv"))
g = sess.groupby("source")["ordered"].agg(["mean", "size"])
t = g.assign(mean=(g["mean"] * 100).round(2)).rename(columns={"mean": "conversion (%)", "size": "sessions"})
print(t.to_string())
print(f"overall: {(g['mean'] * g['size']).sum() / g['size'].sum() * 100:.2f}%")
rest = sess[~sess["source"].isin(["direct", "email"])]
print(f"without direct and email: {rest['ordered'].mean() * 100:.2f}% of {len(rest):,} sessions")
```
<!--output-->
```text
          conversion (%)  sessions
source                            
direct              6.94     35566
email               8.68      8892
organic             4.02     43187
paid                3.01     17783
referral            3.76      6351
social              2.16     15243
overall: 4.78%
without direct and email: 3.44% of 82,564 sessions
```

Both numbers are **right**: the first is the conversion of **all** sessions (4.8%), the second that of the sessions that come neither from direct access nor from email (3.4%), that is, of traffic "to be won", less inclined to buy than people who already know the shop (email converts at 8.7%, direct access at 6.9%). Reconciliation sentence: "**Both our numbers are right**: 4.8% is the conversion of all visits; 3.4% is that of visits outside direct access and email. I suggest we write both definitions in the dictionary ("overall conversion" and "conversion excluding direct and email") and always say which one we are quoting." We are not looking for who is wrong: we are looking for **the definition**.

## Hints for the applications

A few hints for the "Your turn" parts of the applications.

**Application 5.1 (new employee).** One short sentence, with no technical word: "During a promotion we get about a fifth more orders, but each one brings in less: in the end, we earn less money."

**Application 5.2 (late deliveries by carrier).** "One parcel in six is late with Carrier A, about one in four with Carrier B, **one in two with Carrier C**." The basis: all the parcels delivered by each carrier over the three years.

**Application 5.3 (palette).** Blue and violet separate the two channels well and stay distinct with protanopia (violet is much darker); **add the direct label** at the end of each line rather than a legend, and a dashed line for one of the two.

**Application 5.4 (short version).** "If we cannot wait for the review: **go down to 10% on half of the products from the next promotion on**, which reduces the discounts we give away, and decide on the rest two weeks after it ends." Do not promise a verdict after the first few days: with so few sales, chance could decide.

**Application 5.5 (safety margin).** First cut **evidence 3** (the most technical: the threshold and the simulation), which stays in the appendix, because the first two pieces of evidence already support the decision. It frees a minute and a half; take the remaining thirty seconds from the questions.

**Application 5.6 (logistics interview).** (1) When did you notice the problem? (2) Which orders are affected? (3) What do you call a late delivery? (4) What have you already tried? (5) What would change for you if late deliveries were cut in half? (6) Who else should I talk to?

**Application 5.7 (correction).** "**Correction**: the number of \$1,324,764 presented yesterday was **gross** revenue. Net of returns, it is \$1,240,295. The gap (\$84,469) corresponds to the refunds. This does not change the recommendation. I am updating slide 4 and the dictionary."
