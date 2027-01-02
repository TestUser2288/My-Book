## 4.2 Writing clear analysis reports

The story sets the order of the messages; the report is the **document** that carries them. Writing a clear report is a craft in its own right: this section gives its structure, the rules of writing for a busy reader, those for numbers and tables, a proofreading checklist, and the way to make the report **reproducible**.

### 4.2.1 The structure of an analysis report

An analysis report has eight parts, in an order that serves two readers at once: the decision maker, who reads the beginning, and the colleague who checks, who reads the middle and the end.

```python hide
O.fig_structure()
```
<!--output-->
```text
figure: ch04-structure.png
```

![The eight parts of an analysis report. The decision maker reads the summary and the recommendations (in green); the colleague redoing the work reads the data, the method, and the appendices (data and method in blue, appendices in gray).](figures/ch04-structure.png)

| Part | Role | Typical length | Content |
|---|---|---|---|
| **Summary** | the answer and the recommendation | 5 to 8 lines | what we found, what we propose; **written last** |
| **Question** | why this analysis | 3 to 5 lines | the decision to make, the precise question, the scope |
| **Data** | what we rely on | half a page | sources, period, volume, known limitations |
| **Method** | how we answered | half a page | in plain language; technical detail goes into an appendix |
| **Results** | what we found | 1 to 3 pages | figures and tables, one message each (section 4.1) |
| **Limitations** | what the analysis does not say | a quarter of a page | assumptions, possible biases, what is not measured |
| **Recommendations** | what we do | half a page | action, owner, deadline, indicator to track |
| **Appendices** | the detail for whoever checks | no limit | code, diagnostics, full tables, data dictionary |

Two pieces of advice on structure.

1. **The summary is written last**, once we know what the report says, but it is **read first**. It must make sense on its own, even when copied into an email.
2. **Recommendations are not hidden in the results.** A result describes what we observe; a recommendation says **who does what**. Mixing the two leaves the reader to guess the action.

> 💡 **Intuition.** The report is a **funnel of attention**: the first page is read by everyone, the third by half, the appendices by one person. Place the information according to how many people need it.

### 4.2.2 Writing for a busy reader

Your readers read between two meetings, on a screen, and do not know your methods. They have no time to guess. Here are the rules that matter most, and their effect.

| Rule | Before | After |
|---|---|---|
| **Short sentences**, one idea each | "It emerges from the analysis, which covered three years of data, and taking into account the control variables selected, that a positive effect is observed." | "Over three years, promotions add about 19% more orders." |
| **Active verbs**, a clear subject | "A reduction in margin was observed." | "Promotions reduce margin by \$18,000." |
| **One term for one thing** | "effect", "impact", "influence", "coefficient" for the same quantity | "effect" everywhere |
| **Jargon defined once or avoided** | "The coefficient in the log-linear regression is significant." | "On comparable days, promotion days have 19% more orders." |
| **The number with its comparison** | "The margin is \$24." | "The margin is \$24 per order during a promotion, versus \$32 otherwise." |
| **The conclusion before the evidence** | "We calculated… As a result, it appears that…" | "Promotions lose money. Here is why." |

Sentences that are too long can be spotted mechanically: beyond about 25 words, a sentence usually needs to be cut. The first text of section 4.1.3 has some.

```python
for s in O.sentences(before):
    n = len(O.words(s))
    if n > 25:
        print(n, "words:", s[:70], "…")
```
<!--output-->
```text
26 words: We first explored the data from 2023 to 2025, and we then found that p …
31 words: We then built a regression with month and day-of-week effects, a trend …
```

This check does not replace proofreading, but it is objective and quick. The readability measures of section 4.1.3 (words per sentence, technical terms, numbers) work the same way: they tell you **where to look**, not whether the text is good.

#### Jargon: who is the reader?

A technical term is not bad in itself: it is **bad for this particular reader**. "Confidence interval" is a working term for an analyst, and noise for the owner. The rule: **translate for management, keep the exact term for the colleague** (appendix, notes). For the same idea:

| Fellow analyst | Owner |
|---|---|
| "Estimated effect of 19.2% (95% CI: 13.5% to 25.1%)" | "About 19% more orders; the estimate is good to within a few points: between 14% and 25%." |
| "The effect is significant at the 5% level" | "A gap this clear would be very surprising if the promotion changed nothing." |
| "Estimate robust to autocorrelation" | (not mentioned; in the appendix) |

> ⚠️ **Pitfall: false simplicity.** Simplifying does not mean asserting what we do not know. "Between 14% and 25%" is just as simple as "exactly 19%", and far more honest. Jargon gets translated; uncertainty does not get removed.

### 4.2.3 Numbers: round, compare, name

A badly written number costs the reader time and trust. Five habits settle most of it.

1. **Round to the precision you actually have.** An effect estimated at 19.17538% with an interval of about ±6 points becomes "about 19%". The extra decimals are **false knowledge**, and they suggest an accuracy that does not exist.
2. **Write the unit** and do not change it along the way (dollars, thousands of dollars, %, points).
3. **Give a comparison**: without a reference (last year, outside promotions, the budget), a number does not say whether it is good or bad.
4. **Tell percent from percentage points.** Going from 80.9% to 77.7% of deliveries on time is a drop of **3.2 points**, or 4% in relative terms: both can be said, but not one in place of the other.
5. **Follow your readers' conventions.** In American English: a comma between thousands (17,884), a period for decimals (19.2), the dollar sign before the amount and the percent sign right after the number, with no space (\$18,000, 19%), and a true minus sign rather than a hyphen (−18).

One function is enough to round to a chosen number of **significant digits**.

```python
def sig(x, n=2):
    return round(x, n - 1 - int(np.floor(np.log10(abs(x)))))

print("margin lost:", O.usd(a["inc"]), "→", O.usd(sig(a["inc"])),
      "| with advertising:", O.usd(a["inc_ads"]), "→", O.usd(sig(a["inc_ads"])))
pct = lambda v, digits=0: O.fmt(v, digits) + "%"
print("effect:", pct(a["e"] * 100, 2), "→", pct(sig(a["e"] * 100)),
      "| interval:", pct(a["e_low"] * 100, 1), "to", pct(a["e_high"] * 100, 1),
      "→", pct(sig(a["e_low"] * 100)), "to", pct(sig(a["e_high"] * 100)))
```
<!--output-->
```text
margin lost: −$17,884 → −$18,000 | with advertising: −$25,016 → −$25,000
effect: 19.18% → 19% | interval: 13.5% to 25.1% → 14% to 25%
```

For a number to present to the owner, "\$18,000" is better than "\$17,884": the second suggests an accuracy that the model does not have. The opposite is true in an **appendix table**, where the exact number makes checking possible. So we adapt the precision **to the role of the number**.

#### Absolute and relative, together

A percentage alone can hide a trifle (+50% of something tiny); an amount alone can hide a proportion (\$18,000: is that a lot?). Give both.

```python
gap = a["mo_promo"] - a["mo_reg"]
print("margin per order:", O.usd(a["mo_reg"], 2), "outside promotions,",
      O.usd(a["mo_promo"], 2), "during promotions")
print("gap:", O.usd(gap, 2, True), "per order, that is,",
      O.fmt(gap / a["mo_reg"] * 100, 0, True) + "%")
```
<!--output-->
```text
margin per order: $32.08 outside promotions, $23.62 during promotions
gap: −$8.46 per order, that is, −26%
```

The resulting sentence fits on one line: "each order earns \$8 less during a promotion, that is, 26% less".

### 4.2.4 Tables, figures, and captions

A table, like a figure, carries **one message**. If it carries three, it needs to be split. Some rules for easy reading:

- **fewer than seven rows** in the body of the report (the full table goes into an appendix);
- **numeric columns aligned on the right**, with the same number of decimals within a column;
- **the unit in the header**, not in every cell;
- **an order that means something** (by value, by date), not alphabetical order by default;
- **the row that matters highlighted** (bold, or a color **and** a mark, for readers who cannot tell the colors apart).

Here is the table that goes with figure 3: it sets promotion days against the others.

```python
j = d["days"]
g = j.groupby("promo_active")
t = g.agg(days=("date", "count"), orders_day=("order_count", "mean"),
          revenue_day=("revenue", "mean"), margin_day=("margin", "mean"))
t["margin_per_order"] = g["margin"].sum() / g["order_count"].sum()
t.index = ["no promotion", "promotion"]
print(t.round(1).to_string())
```
<!--output-->
```text
              days  orders_day  revenue_day  margin_day  margin_per_order
no promotion   943        32.8       3338.5      1053.9              32.1
promotion      153        35.4       3300.1       836.4              23.6
```

In the report, we would prefer a cleaner version: three rows (orders per day, margin per order, margin per day), the two columns, and the **difference** in the last column. The other numbers are in the appendix.

#### The caption: describe or conclude

Under a figure or a table, the caption answers three questions: **what it is** (variable, period, unit), **how to read it** (what the color or the band means), and **where it comes from** (source, date). It can add the message if the title has not stated it.

> 🧭 **In practice: the minimal caption.** "*Gross margin of the 153 promotion days, in thousands of dollars (2023-2025). Extra orders bring in \$28 thousand, discounts take away \$46 thousand. Source: the shop's order lines, 20% sales tax removed.*" One sentence for the variable and the period, one for how to read it, one for the source.

### 4.2.5 Stating uncertainty and limitations without losing the reader

This is the hardest part of the report: being **honest** about what we do not know without drowning the message. Three principles help.

1. **Sort the limitations**, separating those that **could change the conclusion** from those that change nothing. Detail the first; list the second in an appendix.
2. **Write limitations in the present tense and in positive terms**: what we know, what we do not know, what it would take to settle it.
3. **Do not hide behind them**: a page of precautions is not honesty, it is fear. One precise limitation ("the long-term value of the customers attracted by the promotion is not counted") is worth more than ten vague ones ("the results should be interpreted with caution").

For the promotions, this three-step formula gives a paragraph of limitations that the owner can use.

| What we know | What we do not know | What it would take to settle it |
|---|---|---|
| On comparable days, promotions add about 19% more orders (14% to 25%). | Whether the customers attracted come back afterward: their long-term value is not counted. | Follow the customers gained during promotions for twelve months (cohorts, Volume III, chapter 4). |
| Each order earns \$24 versus \$32, discounts included. | Whether some of the purchases are simply **brought forward**: sales after the promotions are not studied. | Compare the weeks that follow the promotions with a baseline. |
| Even at the high end of the effect, margin falls. | Whether the estimated effect is biased: the analysis is not an experiment. | Test the next edition on half of the days, drawn at random. |

The last cell describes a test on **days**: half of the days of the edition with the promotion, half without, which measures the effect of the promotion itself. Chapter 5 (section 5.2) proposes another test, on **products**: a smaller discount on half of them, drawn at random, which measures the effect of the **depth** of the discount. Both are valid; choose according to the question the owner wants to settle.

Words change the message. "The effect may be different" says nothing; "the estimated effect is 19%, and we cannot rule out that it is 14% or 25%" says precisely what we do not know.

> ✅ **Key takeaways.** A useful limitation is **precise**, **stated once**, and followed by **what we would do to remove it**. It gives the reader a way to act, not only a reason to doubt.

### 4.2.6 Proofreading: a checklist and a tool

Before sending, we proofread with a list, not with an impression. Here are the checks that catch most problems.

| Check | Question |
|---|---|
| **Answer** | Does the answer appear in the first three lines? |
| **Decision** | Does the reader know what they are asked to decide, and by when? |
| **Titles** | Do the figure titles, read on their own, tell the story? |
| **Numbers** | Does every number come from a calculation, with the right unit and the right precision? |
| **Comparisons** | Is every number compared with something? |
| **Uncertainty** | Do the estimates have their intervals, or are they said to be approximate? |
| **Limitations** | Are the limitations that could change the conclusion stated? |
| **Jargon** | Does a nontechnical reader understand every sentence of the summary? |
| **Length** | Does the summary fit in half a page? |
| **Reproduction** | Can a colleague trace every number from the appendix? |

Some checks can be automated. The one on **numbers** is the most valuable: it compares the numbers written in the text with those the code computed, and flags the orphans. Let us take a draft into which a mistake has slipped.

```python
draft = ("Promotions add about 22% more orders and lose $18,000 of margin over 153 days. "
         "Each order earns $24 versus $32. We would need 36% more orders to break even.")
allowed = [a["e"] * 100, a["e_low"] * 100, a["e_high"] * 100, -a["inc"],
           a["days"], a["mo_promo"], a["mo_reg"], a["tipping"] * 100]
print("numbers without a source:", O.check_numbers(draft, allowed))
```
<!--output-->
```text
numbers without a source: [22.0]
```

The "22%" is flagged: it matches no computed value (the effect is 19%, and its high end 25%). We have caught a copying mistake that no quick read would have noticed. The check accepts the roundings of a computed number ("\$18,000" for 17,884, "\$24" for 23.62) but not a value that is the rounding of none of them. It does not say whether the text is **true**, only whether it is **sourced**; that is already a lot.

> ⚠️ **Pitfall.** A number that passes the check can be misused (a low end presented as the estimate, for example). And a number spelled out in words ("one in four", "twice as many") is not checked at all. The tool rules out copying mistakes, not mistakes in reasoning.

### 4.2.7 A reproducible report

The surest way to avoid copying mistakes is to **never copy**: the text of the report is produced by the same code as the numbers. We write a sentence with blanks, and the code fills them in.

```python
summary = (f"Promotions lose about {O.usd(sig(-a['inc'], 2))} of margin over {a['days']} days: "
           f"they add {O.fmt(a['e'] * 100, 0)}% more orders, "
           f"but each order earns {O.usd(a['mo_promo'])} instead of {O.usd(a['mo_reg'])}. "
           f"We would need {O.fmt(a['tipping'] * 100, 0)}% more orders to break even.")
print(summary)
print("numbers without a source:", O.check_numbers(summary, allowed))
```
<!--output-->
```text
Promotions lose about $18,000 of margin over 153 days: they add 19% more orders, but each order earns $24 instead of $32. We would need 36% more orders to break even.
numbers without a source: []
```

If the data or the method change, **the text changes with them**, and the check on the numbers keeps passing. This is the principle of any reproducible report, whether it is written with a notebook (Jupyter), a document with embedded code (Quarto, R Markdown), or a simple script that fills in a template.

Four habits complete the setup.

1. **A single command** to rebuild the report from the raw data.
2. **The date, the code version, and the identity of the data** written on the report (a fingerprint of the file is enough, as in Volume II).
3. **Random seeds fixed** whenever a simulation is involved.
4. **The report and its code kept together**, in a versioned repository, with the decisions made about the method.

```python
import hashlib
content = open(os.path.join(D, "daily_activity.csv"), "rb").read()
fingerprint = hashlib.sha256(content).hexdigest()[:12]
print("report produced on 2025-12-31 from daily_activity.csv, fingerprint", fingerprint)
```
<!--output-->
```text
report produced on 2025-12-31 from daily_activity.csv, fingerprint 80aa9da40143
```

> 🧭 **In practice.** A report that cannot be rebuilt in six months is not a report: it is a snapshot. If your reader asks "what if we took out December?", you should be able to answer in ten minutes, not in two days.

> 📒 **Practice.** Workbook, chapter 4: applications 4.3 and 4.4, exercises 4.5 to 4.8.
