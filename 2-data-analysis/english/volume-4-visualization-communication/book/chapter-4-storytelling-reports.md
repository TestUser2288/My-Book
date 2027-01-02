# Chapter 4: Storytelling and Report Writing

> "An analysis is worth something only from the day someone knows what to do with it."


One Tuesday morning, the owner puts back on your desk the report you gave her the week before: twelve pages, seventeen figures, a regression table in the appendix. She has read it. She smiles politely, then asks the question every analyst ends up hearing: "This is very thorough. **So, what do I do?**"

In the previous chapters, you did the hardest part: ask the question, clean the data, estimate an effect, measure its uncertainty. You know that promotions add about 19% more orders and that, in spite of this, they lose margin. But that knowledge is **in your head and in your notebook**. Until it is **in the owner's head**, in a form that lets her **decide**, it has produced no value. That is the subject of this chapter: turning an analysis into a **story** (4.1), into a **report** (4.2), into a **one-page summary** (4.3), and into a **report that writes itself** every week (4.4).

> 💡 **Intuition.** An analysis answers a question; a story answers a question **for someone who has to act**. The story does not add a number: it **selects**, **orders**, and **concludes**. So it is part of the analysis, not its packaging.

This chapter is above all a chapter about **writing**. You will see little code and a lot of text: paragraphs **before** and **after** rewriting, with comments, because we learn to write by comparing. The numbers quoted come from the calculation, as everywhere in this book: an honest story is one in which every number can be traced.

## The path through this chapter

The chapter follows the owner's question, from the raw analysis to the automation of a report.

- **4.1 Structuring a data story.** A story has an **arc** (context, tension, evidence, resolution), starts with the **answer** (Minto's pyramid), and carries **one message per figure and per title**. We build the five-page storyboard of the promotion analysis, we decide what goes into the **appendix**, and we see how a story can become **dishonest** (cherry-picking, implied causality).
- **4.2 Writing clear analysis reports.** The **structure** of a report (summary, question, data, method, results, limitations, recommendations, appendices), the art of writing for a **busy reader**, **numbers** (rounded, compared, with their unit), **tables** and **captions**, a **proofreading checklist**, and the **reproducibility** of the report itself.
- **4.3 ➕ Executive summaries, one-pagers, presentations.** The five-line summary, the single page, and the eight-slide presentation: what we keep and what we cut.
- **4.4 ➕ Automated recurring reports.** A script that produces the week's report every Monday, with **checks before sending** and generated text **that does not dare to conclude when the data do not allow it**.

## The chapter's data

> 📦 **The data.** The shop's files from the previous volumes, **simulated** and clean: `daily_activity.csv` (1,096 days: orders, revenue, weather, promotion, advertising), `orders.csv`, `order_lines.csv`, `products.csv`, and `deliveries.csv`. The analysis we tell is that of the **Volume III project**: the effect of promotions on orders and on margin. The numbers in this chapter are recomputed here by `build/tools_ch04.py`, and we know the **built-in truth**: the promotion increases orders by **18%**.

A word on what we do not do: no presentation or word-processing software is run in this chapter. The mock-ups of pages and slides are **drawn with matplotlib**; the tools (PowerPoint, Keynote, Word, LibreOffice Impress, and so on) are mentioned without reproducing their screens.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.6 and exercises 4.1 to 4.12; each one points to the section of the book that sheds light on it.


## 4.1 Structuring a data story

A data story is not a fairy tale: it is a **sequence of statements ordered so that the reader arrives at the right decision**, each one backed by evidence. This section gives the framework (the arc, the pyramid, the headline title), applies it to the promotion analysis, then shows where a story stops being honest.

### 4.1.1 The report we wrote, and the one we should write

An analyst's reflex is to write in the order of the **work**: the data, the cleaning, the exploration, the model, the result, and at the end, perhaps, a recommendation. This is the order of the **logbook**. It is natural, it is honest, and it is almost unusable for a reader who did not take part in the work: they have to cross ten pages before they learn what is wanted of them.

The order of the **story** is the reverse: we start from what the reader needs (a decision to make), we give the answer, and only then the reasons to believe it. Not everything you did deserves the same space: past effort is not a reason to show it.

| | Logbook | Data story |
|---|---|---|
| **Order** | that of the work | that of the reader's need |
| **Beginning** | the data | the answer |
| **End** | the result, sometimes the recommendation | the recommendation and what comes next |
| **Content** | everything that was done | what proves the answer, the rest in an appendix |
| **Ideal reader** | a colleague redoing the work | a person who decides |

> 💡 **Intuition.** The logbook speaks to **the person who checks**; the story, to **the person who decides**. You need both, but not in the same document or in the same order: the logbook goes into the appendices, the notebook, and the code repository.

### 4.1.2 The arc: context, tension, evidence, resolution

Stories that work, from the novel to the office memo, share the same four-part skeleton.

1. **The context**: what the reader already knows and agrees with. "The shop runs three promotions a year."
2. **The tension**: the awkward question, the gap between what we believe and what is. "Sales go up during promotions: but are we making money?"
3. **The evidence**: the numbers that settle it, in the order in which they remove the reader's doubts.
4. **The resolution**: what we do, who does it, and by when.


![The four parts of a data story: we start from what we know, we ask the awkward question, we bring the evidence, and we end with the action.](figures/ch04-arc.png)

In an analysis, the tension is almost always the same: **the obvious number is misleading**. If the obvious number answered the question, the owner would not need you. In our example, the obvious number is the raw comparison (we sell more on promotion days), and the job of the analysis is to show what hides behind it.

> ⚠️ **Pitfall.** A story with no tension is an **inventory** ("here are our numbers"). A story whose tension is fake ("disaster!") is a **show**. The right tension is the one already in the reader's mind: a question they are asking, or should be asking.

### 4.1.3 Starting with the answer: the pyramid

The principle, made popular under the name of **Minto's pyramid**, is simple: write **the answer first**, then the two or three arguments that support it, then the evidence for each argument. Readers can stop at any level and know enough for the degree of detail they need.


![The pyramid: the answer at the top, three arguments in the middle, the evidence at the bottom. Each level sums up the one below it.](figures/ch04-pyramid.png)

Here is the same analysis told in two ways. First, in the order of the work.

> "We first explored the data from 2023 to 2025, and we then found that promotion days have on average 7.8% more orders than the other days. We then built a regression with month and day-of-week effects, a trend, the rain, and the advertising spend of the last seven days, with standard errors that are robust to autocorrelation. The coefficient of the promotion corresponds to an effect of 19.2%, with a confidence interval from 13.5% to 25.1%. Finally, we calculated the counterfactual margin. It turns out that the margin is \$17,884 lower than it would have been without the promotions."

Then in the order of the pyramid.

> "Promotions lose money: about \$18,000 of margin over the 153 promotion days. They do add orders (about 19%), but each order earns \$24 instead of \$32, and the gain in volume does not make up for the discounts. We would need 36% more orders to break even. We recommend cutting the discount and testing the next promotion on some of the days."

Both texts say the same thing, but not to the same reader. Let us measure it, without claiming that these measures replace judgment.


```python
t = pd.DataFrame({"logbook": O.readability(before), "pyramid": O.readability(after)})
print(t.to_string())
print("the answer comes at word no.", O.words(before).index("lower") + 1,
      "versus", O.words(after).index("lose") + 1)
```
<!--output-->
```text
                    logbook  pyramid
sentences               5.0      4.0
words                  99.0     62.0
words_per_sentence     19.8     15.5
technical_terms         5.0      0.0
numbers                 7.0      6.0
the answer comes at word no. 91 versus 2
```

The second text is shorter by more than a third, contains no technical term, and gives the answer from the **second word**, instead of the 91st. This is not a matter of style: it is the order in which the owner needs the information.

> 🧭 **In practice: the elevator test.** You meet the owner in the elevator and you have thirty seconds. What do you say? The answer, the main reason, what you propose. Keep the rest for the meeting.

The pyramid text quotes numbers: let us check that none of them was typed from memory. Section 4.2.6 will build the tool that does this systematically; here is the idea.

```python
allowed = [a["inc"], a["e"] * 100, a["mo_reg"], a["mo_promo"], a["tipping"] * 100, a["days"]]
print("numbers without a source:", O.check_numbers(after, allowed))
```
<!--output-->
```text
numbers without a source: []
```

The list is empty: every number in the text is the rounding of a computed value (18,000 for 17,884, 36 for 35.8).

### 4.1.4 One message per figure, a title that concludes

A well-made figure with a title that describes ("Revenue by month in 2025") forces the reader to **search** for the message. A title that **concludes**, a headline title, hands it over; the figure then serves as evidence, not as a riddle.


![The same chart, with two titles. On the left, the title describes what we see; on the right, it states the conclusion that the figure must let us check. The share of November and December is computed from the data.](figures/ch04-titles.png)

Three rules follow.

1. **One message per figure.** If you need two sentences to say what the figure shows, you need two figures.
2. **The title is a full sentence with a verb**, which states the message and not the variable. "Discounts eat up the gain in volume" rather than "Margin by promotion status".
3. **The figure must prove the title unaided.** Color and annotations guide the eye toward what matters (in orange on the figure: the two months named in the title), and everything else fades into the background.

This last rule is a **design** rule: it is covered in detail in chapter 1 (choosing and building a chart) and chapter 3 (doing it with matplotlib and plotly). Here, let us simply remember that **the title is the first text of the story**, and often the only one the reader reads.

> 💡 **Intuition.** Read only the titles of your figures, in order. If they form a coherent story that leads to the recommendation, the story holds. If they look like a list of variable names, a story is missing.

### 4.1.5 The promotion analysis told in four figures

Let us apply all this to the analysis of Volume III. The starting point: the owner asks whether the shop's promotions "work". The answer fits in four figures, each with a single message. The calculation is that of the previous volume, gathered in the function `promo_analysis` (regression of orders with season, day of the week, trend, rain, and advertising, robust standard errors; counterfactual margin; tipping point).


#### First figure: the obvious number

![The obvious number: on promotion days, the shop takes slightly more orders per day than on the other days.](figures/ch04-story-1-raw.png)

This is the **tension**: on average, +7.8% orders on promotion days, yet revenue per day **falls** slightly (−1.2%). This raises a first doubt for the owner: "we sell more and take in less?" This number misleads for a reason you know: promotions fall in particular **seasons** (January, July, late November), and the raw comparison mixes the effect of the promotion with that of the period.

```python
print("orders per day:", O.fmt(a["raw_orders"] * 100, 1, True) + "%",
      "| revenue per day:", O.fmt(a["raw_revenue"] * 100, 1, True) + "%")
```
<!--output-->
```text
orders per day: +7.8% | revenue per day: −1.2%
```

#### Second figure: the real effect

![The real effect of promotions on orders, once the season, the day of the week, the trend, the rain, and the advertising are taken into account, with its confidence interval.](figures/ch04-story-2-effect.png)

On comparable days, the promotion adds about **19%** more orders (confidence interval from 14% to 25%). The effect is **stronger** than the obvious number. The story first reassures: yes, promotions do work at attracting orders. We place this good news **before** the bad: it is more honest, and more convincing.

#### Third figure: the cost

![The margin of the 153 promotion days. Without promotions, it would have been \$146 thousand; the extra orders bring in \$28 thousand, but the discounts granted on all orders take away \$46 thousand.](figures/ch04-story-3-margin.png)

Each order sold outside promotions earns **\$32** of gross margin; during a promotion, **\$24**. The extra orders do not make up for the discount granted on **all** orders, including those that would have taken place anyway. The waterfall chart above breaks this down, and we check that its pieces do add up.

```python
without, gain, discounts = wf["without"], wf["gain"], wf["discounts"]
print("margin without promotions:", O.usd(without), "| extra orders:", O.usd(gain, 0, True),
      "| discounts:", O.usd(discounts, 0, True))
print("sum:", O.usd(without + gain + discounts), "= actual margin:", O.usd(a["actual_margin"]),
      "| increment:", O.usd(a["inc"]))
```
<!--output-->
```text
margin without promotions: $145,861 | extra orders: +$27,969 | discounts: −$45,854
sum: $127,977 = actual margin: $127,977 | increment: −$17,884
```

#### Fourth figure: the tipping point

![Margin increment of the promotions according to the real effect on orders. The curve crosses zero at the tipping point, well beyond the confidence interval of the estimated effect.](figures/ch04-story-4-tipping.png)

A skeptical reader asks: "what if the effect were larger than you say?" The fourth figure answers **in advance**: even at the high end of the interval (25%), the promotions lose margin; it would take **over 35% more orders** for them to pay off. This is a stronger argument than a point estimate, because it survives the uncertainty.

```python
print("margin increment: high end of the effect", O.usd(a["inc_if_high"]),
      "| estimate", O.usd(a["inc"]), "| low end", O.usd(a["inc_if_low"]))
print("tipping point:", O.fmt(a["tipping"] * 100, 1, True) + "% orders")
```
<!--output-->
```text
margin increment: high end of the effect −$10,986 | estimate −$17,884 | low end −$25,125
tipping point: +35.8% orders
```

These four figures are not yet a story: the **resolution** is missing. The fifth page is the recommendation, and it also appears in the summary at the top of the report.

> ✅ **Key takeaways.** A good data story often puts **the good news before the bad**, **the obvious number before the true number**, and **the reader's objection before they raise it**. Each figure answers the question that the previous one brought up.

### 4.1.6 The storyboard: deciding before drawing

Before producing a single final figure, we sketch the story on a sheet of paper: **one box per page, one headline title per box, and the evidence we will put in it**. This is the **storyboard**, borrowed from the movies. It is quicker to change than a finished report, and it lets you get feedback ("does this sequence of messages convince you?") before investing hours.


![The storyboard of the promotion analysis: five pages, one message per page, the recommendation last.](figures/ch04-storyboard.png)

Written as a table, it becomes a checklist for the story.

| Page | Headline title | Evidence | Reader's question it answers |
|---|---|---|---|
| 1 | Three promotions a year, 153 days, and sales go up | calendar of the promotions | "What are we talking about?" |
| 2 | In the raw comparison, +8% orders but flat revenue | figure 1 | "Why ask the question?" |
| 3 | On comparable days, +19% orders | figure 2 and its interval | "Do promotions work?" |
| 4 | But each order earns \$8 less: \$18 thousand of margin lost | figure 3 | "What about the money?" |
| 5 | Cut the discount, target it, test it | tipping point (figure 4) and measurement plan | "What do we do?" |

#### What goes into the story, what goes into the appendix

You did many more calculations than the story shows: this is normal, and desirable. To sort them, ask of each result: **"if I remove it, does the reader change their conclusion or their confidence?"**

| Result of the analysis | In the story? | Why |
|---|---|---|
| Effect of the promotion and its interval | yes | it is the answer |
| Margin per order with and without a promotion | yes | it is the argument |
| Tipping point | yes | it answers the objection |
| The choice of control variables | appendix | useful to anyone redoing the work |
| The model diagnostics (residuals, autocorrelation) | appendix | gives confidence, does not give the message |
| The other models tried | appendix, briefly | honesty requires mentioning them |
| The details of the data cleaning | appendix or repository | already covered (Volume II) |
| An interesting correlation that is off topic | no | it distracts from the message |

> ⚠️ **Pitfall.** "The appendix" must not become **the place where we hide what is awkward**. A result that weakens the conclusion (an alternative model that gives a different effect) should not be banished to the appendix: it is stated in the limitations. The appendix contains detail, not surprises.

### 4.1.7 When a story becomes dishonest

A story **selects**, and that is precisely what makes it dangerous: each choice can steer the reader without their knowing. Four lapses come up again and again.

#### Cherry-picking

We choose the time window, the segment, or the indicator that gives the best picture. Here is how "one could" write that orders are skyrocketing.


![On the left, a well-chosen window, from October to late December: orders seem to skyrocket. On the right, the same series over three years: the year-end rise comes back every year.](figures/ch04-cherry.png)

```python
for y in (2023, 2024, 2025):
    print(f"{y}: orders per week, October {c[y]['october']:.0f} → "
          f"late November-December {c[y]['december']:.0f} ({c[y]['rise'] * 100:+.0f}%)")
print(f"December 2024 versus December 2023: {c['dec_over_dec_2024'] * 100:+.1f}%")
```
<!--output-->
```text
2023: orders per week, October 238 → late November-December 351 (+48%)
2024: orders per week, October 230 → late November-December 392 (+71%)
2025: orders per week, October 259 → late November-December 424 (+64%)
December 2024 versus December 2023: +11.7%
```

Between October and December 2024, weekly orders rise by 71%: an alarming headline ("Orders up 71% in two months!") would be **accurate**. But it is the **season**: the same rise, more or less strong, comes back every year, and the real comparison (December 2024 versus December 2023) gives **+12%** (weeks do not fall on the same dates from one year to the next: if we shift 2023 by one week, we find +8%, and the message is the same). Cherry-picking is not a lie about the numbers; it is a lie through the **choice of comparison**.

> 🧭 **In practice: the antidote.** Before writing about a change, ask yourself: "compared with what, and who chose it?" Comparing with the **same time last year**, or with a period fixed **before** seeing the data, keeps you from fooling yourself.

#### Implied causality

"Since the launch of the new home page, conversion has risen by 12%." The sentence does not say that the page is the cause; readers work that out on their own. To stay in control of what readers understand, choose your verbs from a scale.

| What you have established | Honest verbs and phrases | To avoid |
|---|---|---|
| Two things vary together | "goes with", "is associated with" | "caused", "thanks to" |
| A difference that persists when all else is equal (regression) | "on comparable days, we observe…" | "proves that" |
| A plausible explanation, not tested | "is probably due to", "likely cause" | "is due to" |
| A randomized experiment (A/B test) | "caused", "increased by … (interval)" | (you may assert it) |

Our promotion analysis is a **regression with controls**: it allows "on comparable days, promotion days have about 19% more orders", and it does not allow "the promotion causes 19% more orders" without reservation. In the note to the owner, the shortcut "promotions add about 19% more orders" remains acceptable if the limitation is written next to it (section 4.2.5). Volume III (chapters 2 and 3) explained why in detail.

#### Removing the uncertainty

A confidence interval gets in the way of a punchy title. The temptation is to keep only the estimate ("+19%"). This is an acceptable simplification **if** the interval is stated somewhere and if using it does not change the conclusion. In our case, it does not: the whole interval gives a loss of margin (figure 4). But if the conclusion changed from one end to the other, leaving the interval out would be wrong.

#### The chart that exaggerates

A truncated axis, different scales on two charts side by side, an area whose size does not match the value: these are the **design** errors of chapter 1. In a story, they have a particular effect: readers rarely notice them, and they remember the impression.

> ⚠️ **Pitfall: the honesty rule.** Ask yourself this question before sending: **"if the owner saw all the calculations I did, would she agree with my sentence?"** If not, it is the sentence that needs fixing, not the reader who needs convincing.

> ✅ **Key takeaways.** A good story **simplifies without distorting**: it chooses what it shows, but it does not choose what is true. The safeguards (appendix, limitations, intervals) are there precisely to make those choices visible.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 and 4.2, exercises 4.1 to 4.4.


## 4.2 Writing clear analysis reports

The story sets the order of the messages; the report is the **document** that carries them. Writing a clear report is a craft in its own right: this section gives its structure, the rules of writing for a busy reader, those for numbers and tables, a proofreading checklist, and the way to make the report **reproducible**.

### 4.2.1 The structure of an analysis report

An analysis report has eight parts, in an order that serves two readers at once: the decision maker, who reads the beginning, and the colleague who checks, who reads the middle and the end.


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


## 4.3 ➕ Going further: executive summaries, one-pagers, and presentations

The full report is a reference document; most decisions are made with **less**: five lines in an email, one printed page, ten minutes in front of a team. This section shows how to cut down without betraying the content, with the same analysis (the promotions) as a common thread.

### 4.3.1 The five-line executive summary

When you only have five lines, each one must play a part. Here is a reliable structure, taken from the pyramid:

| Line | Role | For the promotions |
|---|---|---|
| 1. **Context** | what the reader already knows | The shop runs three promotions a year (153 days). |
| 2. **Finding** | the answer | They add orders but lose margin. |
| 3. **Why** | the number that explains it | Each order earns \$8 less; the gain in volume does not make up for it. |
| 4. **Recommendation** | what we propose | Cut the discount and test the next promotion on some of the days. |
| 5. **Decision requested** | what we expect from the reader, and by when | Approval of the test by November 15. |

We can produce these lines from the computed numbers, which guarantees that they agree with the report.

```python
five = [f"Context: the shop runs three promotions a year, "
        f"that is, {a['days']} days in three years.",
        f"Finding: they add {O.fmt(a['e'] * 100, 0)}% more orders "
        f"but lose about {O.usd(sig(-a['inc'], 2))} of margin.",
        f"Why: each order earns {O.usd(a['mo_promo'])} instead of {O.usd(a['mo_reg'])}; "
        f"it would take {O.fmt(a['tipping'] * 100, 0)}% more orders.",
        "Recommendation: cut the discount and test the next promotion on some of the days.",
        "Decision requested: approval of the test by November 15."]
print("\n".join(five))
```
<!--output-->
```text
Context: the shop runs three promotions a year, that is, 153 days in three years.
Finding: they add 19% more orders but lose about $18,000 of margin.
Why: each order earns $24 instead of $32; it would take 36% more orders.
Recommendation: cut the discount and test the next promotion on some of the days.
Decision requested: approval of the test by November 15.
```

One last check: does the text fit in an email window, and does every number have a source?

```python
text = " ".join(five)
print(O.readability(text))
print("numbers without a source:", O.check_numbers(text, allowed + [15]))
```
<!--output-->
```text
{'sentences': 5, 'words': 64, 'words_per_sentence': 12.8, 'technical_terms': 0, 'numbers': 7}
numbers without a source: []
```

> 🧭 **In practice: the email subject line is the first summary.** "Promotions: \$18,000 of margin lost, test proposed, decision by November 15" says more than "Promotion analysis". Readers who do not open the message already know the essentials.

### 4.3.2 The single page

The **one-page** note is one of the most powerful formats, and one of the hardest: the constraint forces you to choose. It follows an almost universal template.


![A one-page note (drawn mock-up): the title states the message, the recommendation is at the top in a box, three numbers to remember, one figure that proves the title, and the limitations at the bottom of the page.](figures/ch04-one-pager.png)

The layout reads from top to bottom, in order of importance, and follows these rules.

1. **The title is a conclusion.** "Promotions: selling more, earning less."
2. **The recommendation is at the top**, in a box: a reader who stops there already has the essentials.
3. **Three numbers, not ten.** Each with its comparison. Beyond that, the reader remembers none of them.
4. **A single figure**, which proves the title. If two figures are needed, the note has two messages.
5. **The limitations at the bottom of the page**, brief, mentioning what is not measured.
6. **No jargon**, no detail on the method: a pointer to the full report is enough.

How do you make one? The tool hardly matters, as long as the page is **reproducible**: a word processor or document editor (Word, LibreOffice Writer) for a one-time document; an HTML or Markdown template converted to PDF for a recurring document (section 4.4); or a composed figure, like the one above, for a very short note. Whatever the tool, **keep the source** (the table and the code that produced the numbers).

> 💡 **Intuition.** The one-page constraint is an **exercise in deciding**: for each element, "if I remove it, does the reader change their conclusion?" Whatever changes nothing goes, and the note is stronger for it.

### 4.3.3 The eight-slide presentation

For a ten-minute meeting, count **one to two minutes per slide**, that is, seven or eight slides plus the appendices. The story of section 4.1 carries over almost directly.


![Eight slides for ten minutes (drawn mock-up). Each title is a conclusion; the figures prove, the bullets sum up, and the method is in the appendix.](figures/ch04-slides.png)

| Slide | Content | Time |
|---|---|---|
| 1 | **Headline title** and the decision expected | 30 s |
| 2 | The obvious number, which misleads (tension) | 1 min |
| 3 | The real effect, with its interval | 1 min 30 s |
| 4 | The cost: why each order earns less | 1 min 30 s |
| 5 | The result: \$18 thousand of margin lost | 1 min |
| 6 | Robustness: even in the best case, margin falls | 1 min |
| 7 | **The recommendation**: what we do, who, when | 2 min |
| 8 | Appendix: method and limitations (**not presented**, for questions) | |

Some practical rules:

- **one message per slide**, stated in the title (the rule of 4.1.4);
- **three bullets at most**, each under ten words; if a slide needs a long explanation, it belongs in the report;
- **the figure fills the space**: one readable figure is worth more than three bullets;
- **do not read the slide's text aloud**: the audience reads faster than you speak;
- **the speaker notes** hold what you say in addition, not what you display;
- **the recommendation comes second to last**, never buried: the last slide of the presentation is usually the one for questions and appendices.

The common presentation programs (PowerPoint, Keynote, LibreOffice Impress, Google Slides) are all suitable; what counts is **command of the template** (one grid, two fonts, one palette), not the tool. For recurring presentations whose numbers change, you can also write the slides as text and produce them with a tool such as Marp or Quarto. Here is what the beginning of a presentation looks like in Marp, not run here.

```markdown
---
marp: true
---
# Promotions: selling more, earning less
Decision expected: approve a test of the next edition by November 15

---
# On comparable days, promotions add 19% more orders
![w:700](figures/ch04-story-2-effect.png)
```

> ⚠️ **Pitfall: the slide that doubles as a document.** A slide sent by email without a presentation must make sense on its own; a slide on a screen must be understood in five seconds. These two demands are incompatible: choose, or make two documents (the one-page note is the right one to send).

### 4.3.4 Anticipating questions

A presentation is often won or lost in the **questions**. The most frequent ones can be prepared, with numbers already computed, on a sheet of paper or an appendix slide.

| Likely question | Prepared answer |
|---|---|
| "What if the effect were stronger than you say?" | Even at the high end of the interval (+25%), margin falls by \$11 thousand. |
| "Did you count the advertising?" | On promotion days, advertising spend is higher by about \$7 thousand in total: the loss rises to \$25 thousand. |
| "How many more orders would it take?" | Over 35%: nearly twice the estimated effect. |
| "What if we halved the discount?" | See below: if the effect on orders held, margin would turn positive again once the discount was cut by about 40%. That is an assumption, hence the test. |
| "What about the customers it attracts?" | Not measured: it is the first limitation in the report. |

The fourth answer is a **scenario**, not a result: we make an assumption (the effect on orders stays the same with a smaller discount) and look at what it implies. We calculate it without presenting it as a forecast.

```python
N, gap = a["n_orders"], a["mo_reg"] - a["mo_promo"]
without = N / (1 + a["e"]) * a["mo_reg"]
for share in (1.0, 0.75, 0.5, 0.25):
    margin = N * (a["mo_reg"] - gap * share)
    print(f"discount at {share * 100:3.0f}% of the current one: "
          f"margin {O.usd(margin / 1000)} thousand, "
          f"increment {O.usd((margin - without) / 1000, 0, True)} thousand")
```
<!--output-->
```text
discount at 100% of the current one: margin $128 thousand, increment −$18 thousand
discount at  75% of the current one: margin $139 thousand, increment −$6 thousand
discount at  50% of the current one: margin $151 thousand, increment +$5 thousand
discount at  25% of the current one: margin $162 thousand, increment +$17 thousand
```

The output shows that the **break-even point** is at around 60% of the current discount (that is, a discount cut by about 40%), and it must be read with the assumption that makes it possible: the smaller the discount, the less likely the effect on orders is to stay at 19%. This is precisely what the proposed test will measure.

> ✅ **Key takeaways.** Preparing for questions means **continuing the analysis after the report**. Each answer has a status: a result (drawn from the data), a scenario (a named assumption), or an unknown (to be admitted frankly). Not confusing them is half of honesty.

### 4.3.5 Choosing the format for the reader and the moment

The same analysis takes a different form depending on who reads it, and when.

| Reader and moment | Format | Length |
|---|---|---|
| The owner, between two appointments | five-line email | 100 words |
| The owner, before a decision | one-page note | 1 page + report attached |
| The team, in a meeting | presentation | 7 to 8 slides + appendices |
| A fellow analyst taking over | full report and notebook | as long as necessary |
| A future reader (archives) | full dated report, with the fingerprint of the data | same |

Chapter 5 returns to **knowing your audience**: how to gather their needs, adapt the level of detail, and prepare the oral presentation. Let us remember here that **the same content changes form with the situation**, and that the analyst's job is to have the three short forms ready.

> 📒 **Practice.** Workbook, chapter 4: application 4.5, exercises 4.9 and 4.10.


## 4.4 ➕ Going further: automated recurring reports

Every Monday, the owner wants the same numbers for the past week. Calculating them by hand takes an hour, invites copying mistakes, and nobody feels like doing it on the forty-seventh Monday. This section shows how to **have a program produce the report**, while watching out for two dangers: an automatic report that **sends out errors without warning**, and generated text that **describes chance as if it were an event**.

### 4.4.1 When to automate, and when not to

Automating costs time (writing, testing, maintaining) and pays off only if certain conditions are met.

| Condition | Why |
|---|---|
| The report is **recurring** (weekly, monthly) | the gain repeats, the cost is paid once |
| The **definitions are stable** and written down | a program does not understand that we have changed our minds |
| The **format is stable** | we do not spend our time patching the program |
| The **data arrive clean** (Volume II) | a program quickly passes on the errors of a dirty source |
| **Someone is responsible** for it | a program without an owner breaks in silence |

If one of them is missing, start with a notebook that you rerun by hand: it is already a reproducible report (section 4.2.7). Automation comes when the notebook no longer changes.

> ⚠️ **Pitfall: automating an analysis you do not yet understand.** An automated report freezes choices of method. If those choices are not settled, you automate mistakes, and you give them the authority of the machine as a bonus.

### 4.4.2 The weekly report

Our weekly report fits on one page: the five indicators the owner follows (revenue, orders, average order value, margin, on-time deliveries), each compared with the **previous week** and with the **same week last year**, a one-sentence summary, and the ordinary variation at the bottom of the page. The shop's weeks run from Monday to Sunday. The whole chain is in one function: load the data, calculate, write.

```python
md, k, noise = O.report_md(d, "2025-11-10")
lines = [l for l in md.splitlines() if l.strip()]
print("\n".join(lines))
```
<!--output-->
```text
# Weekly report: Monday, November 10, 2025, to Sunday, November 16, 2025
**In one sentence.** Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
| Indicator | This week | Previous week | Same week last year |
|---|---:|---:|---:|
| Revenue ($) | 31,312 | 30,240 | 27,320 |
| Orders | 332 | 312 | 286 |
| Average order value ($) | 94.3 | 96.9 | 95.5 |
| Gross margin before tax ($) | 10,216 | 9,815 | 8,583 |
| On-time deliveries (%) | 77.7 | 77.6 | 80.9 |
**Reading the result.** Week-over-week revenue: no unusual change from the previous week (+3.5%, within the ordinary variation of ±20%).
*Ordinary variation = 1.5 times the standard deviation of the last 26 changes: ±20% from week to week, ±21% from year to year.*
```


We can turn it into a document that anyone can read: here, the Markdown is converted into an HTML page (with the free tool pandoc) and opened in a browser.

![The weekly report for the week of November 10, 2025, produced by the program: one sentence, a table of five indicators, and the ordinary variation at the bottom of the page. Real screenshot of an HTML page generated locally.](figures/ch04-weekly-report.png)

The conversion takes one command, which can also be launched from a program.

```bash
pandoc report.md --from gfm --to html --standalone --output report.html
```

### 4.4.3 Text that knows when to keep quiet

The delicate part of an automatic report is the **sentence**: "revenue is up 3.5%". A naive program writes it every week, for any change at all, and readers learn to stop reading: what they are told changes every week without ever meaning anything.

Recall the principle (Volume III, chapter 6): a change is a signal only if it **goes beyond the ordinary variation**. Our generator applies a simple rule: it comments on a change only if it exceeds **one and a half times** the standard deviation of past changes (the last 26 weeks); otherwise, the sentence says "no unusual change" and gives the number in parentheses. It does not say "stable": +14.6% is not nothing, it is only too little to stand out from the usual ups and downs. Let us compare the two generators over the 51 complete weeks of 2025.

```python
res = []
for monday in pd.date_range("2025-01-06", "2025-12-22", freq="7D"):
    s = O.week_kpis(d, monday)
    v = s["cur"]["revenue"] / s["year"]["revenue"] - 1
    res.append((monday.date(), v, abs(v) >= 1.5 * O.weekly_noise(d, monday, yearly=True)))
r = pd.DataFrame(res, columns=["monday", "change", "commented"])
print("weeks:", len(r), "| commented on by the naive generator:", len(r),
      "| by the cautious generator:", int(r["commented"].sum()))
print(f"median yearly change: {r['change'].median() * 100:+.1f}% | "
      f"range: {O.fmt(r['change'].min() * 100, 0, True)}% to {O.fmt(r['change'].max() * 100, 0, True)}%")
```
<!--output-->
```text
weeks: 51 | commented on by the naive generator: 51 | by the cautious generator: 10
median yearly change: +12.0% | range: −14% to +44%
```

Over 51 weeks, the naive generator would have issued 51 comments, the cautious one **ten**. Here are its two sentences, for an ordinary week and then for a week worth examining.

```python
for monday in ("2025-11-10", "2025-12-01"):
    sentence = O.report_md(d, monday)[0].splitlines()[2]
    print(monday + ":", sentence.replace("**In one sentence.** ", ""))
```
<!--output-->
```text
2025-11-10: Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
2025-12-01: Revenue of $46,088: up 29.3% from the same week last year (beyond the ordinary variation of ±20%).
```

Two remarks on these results, which show the limits of a text generator.

1. **The ten weeks flagged are all up**, while the median yearly change over the 51 weeks is +12%: the shop grows from one year to the next, so the baseline "same week last year" is on average lower. A finer version would remove this overall growth (exercise 4.11). Even so, the report now says **few things, and mostly the right ones**.
2. **The text says what happened, never why.** The week of December 1 is flagged (+29%), but the program cannot explain it. A reader will think of the late-November promotion; yet last year too, it ended on November 30, just before the week used as the baseline: so that is not the reason. The explanation is left to the reader or to the analyst, who can add a two-line comment. A good setup therefore combines **automatic numbers and a human word when something is flagged**.

> 💡 **Intuition.** An automatic report that comments on everything is a report people stop reading. A report that **keeps quiet** when there is nothing to say makes every sentence count.

The text here covers only revenue, but the table shows something else: in the week of December 1, on-time deliveries fall to 46%, versus 78% the week before. An attentive reader gets worried. The "Same week last year" column is reassuring: last year, it was 40%. The table **gives the context** that the text leaves out, which is why it matters to keep the comparison with the previous year next to each indicator.


### 4.4.4 Checks before sending

A manual report has a safeguard: the person who prepares it sees when something is off ("hold on, Tuesday is missing"). An automatic report has **none**, except those we give it. Before sending, the program checks that the data are complete, fresh, and consistent; at the slightest doubt, it **does not send**, and it raises the alarm.

```python
for name, ok in O.checks_before_sending(d, "2025-11-10").items():
    print("OK    " if ok else "FAILED", name)
```
<!--output-->
```text
OK     seven days present
OK     latest date in the data covers the week
OK     daily file revenue = order lines revenue (within $1)
OK     daily file orders = distinct orders
OK     no missing value in the week
```

Let us put these checks to the test by damaging the data: a day missing from the daily file, then a file that stops too early.

```python
def send(d, monday):
    failures = [name for name, ok in O.checks_before_sending(d, monday).items() if not ok]
    if failures:
        raise RuntimeError("report NOT sent, failed checks: " + "; ".join(failures))
    return "report sent"

j = d["days"]
cases = {"intact data": d,
         "one missing day": {**d, "days": j[j["date"] != "2025-11-12"]},
         "file stopped on November 14": {**d, "days": j[j["date"] <= "2025-11-14"]}}
for name, dd in cases.items():
    try:
        print(name, "→", send(dd, "2025-11-10"))
    except RuntimeError as e:
        print(name, "→", e)
```
<!--output-->
```text
intact data → report sent
one missing day → report NOT sent, failed checks: seven days present; daily file revenue = order lines revenue (within $1); daily file orders = distinct orders
file stopped on November 14 → report NOT sent, failed checks: seven days present; latest date in the data covers the week; daily file revenue = order lines revenue (within $1); daily file orders = distinct orders
```

With the damaged data, the program refuses to send and says why. A single missing day makes three checks fail at once: it is the **accumulation** of different checks (completeness, freshness, matching totals) that makes the error hard to miss.

> 🧭 **In practice: some useful checks.** All seven days of the week are present; the latest date in the data covers the week; the totals of two sources match (revenue in the daily file and in the order lines); there are no missing values; no number changes by more than a factor of ten (probably a unit error). The same ideas are developed in Volume II, chapter 3.

### 4.4.5 Parameterized notebooks

A simple way to automate is to write a **notebook** whose first cell contains the parameters (here, the Monday of the week), then to run it for each value. Specialized tools (papermill, Quarto) do this; the mechanics are in any case available through the libraries `nbformat` and `nbclient`, which we use here on a notebook built on the fly.

```python
import nbformat, nbclient
def run(start):
    nb = nbformat.v4.new_notebook()
    code = ("import sys, os; sys.path.insert(0, 'build'); import tools_ch04 as O\n"
            "d = O.load(os.environ['DATA'])\n"
            "print(O.report_md(d, start)[0].splitlines()[2])")
    nb.cells = [nbformat.v4.new_code_cell(f'start = "{start}"'), nbformat.v4.new_code_cell(code)]
    nbclient.NotebookClient(nb, timeout=120, resources={"metadata": {"path": "."}}).execute()
    return nb.cells[1].outputs[0].text.strip().replace("**In one sentence.** ", "")
for monday in ("2025-11-10", "2025-12-01"):
    print(monday + ":", run(monday))
```
<!--output-->
```text
2025-11-10: Revenue of $31,312: no unusual change from the same week last year (+14.6%, within the ordinary variation of ±21%).
2025-12-01: Revenue of $46,088: up 29.3% from the same week last year (beyond the ordinary variation of ±20%).
```

The notebook produces the same text as the direct function: that is the point. Its advantage is that it **keeps the outputs** (figures, tables) and can be turned into an HTML page or a PDF; its drawback is that it is harder to test than a function. In practice, we choose **a tested function** for the calculation, and a notebook (or a template) for the formatting.

### 4.4.6 Scheduling the run

A program that must run every Monday at seven o'clock is not launched by a person. On Linux, this is the job of **cron** (or of a systemd timer); there are equivalents on Windows (Task Scheduler) and in data tools (the schedulers of business intelligence platforms, the scheduled jobs of a code repository). The principle is the same: one line that says **when** and **what**.

```bash
# crontab -e: every Monday at 7:00 a.m., produce the report and keep a record of the run
0 7 * * 1  cd /srv/reports && ./make_report.sh >> run.log 2>&1
```

The script itself must behave properly: stop at the first error, never send a report if a check fails, and **say so** when it fails.

```bash
#!/usr/bin/env bash
set -euo pipefail                         # stop at the first error
# the Monday of the last complete week, whatever day we rerun the script
monday=$(date -d "last sunday - 6 days" +%F)
python make_report.py --monday "$monday" --output "reports/$monday.html"
python send.py "reports/$monday.html"     # reached only if the checks passed
echo "$(date -Is) report $monday sent"
```

That leaves the opposite problem: a program that **crashes in silence** is worse than a program that does not exist, because nobody knows they should look at it. Two safeguards.

1. **Warn on failure**: the scheduler or the script sends a message to the person in charge when it ends badly.
2. **Warn on silence**: a "heartbeat check" verifies every Monday that the report did arrive; its absence is itself an alert.

Here is what to expect over the life of such a report.

| What can go wrong | Safeguard |
|---|---|
| The data arrive late | freshness check, retry later, alert |
| A source changes format | checks on columns and totals (Volume II) |
| The definition of an indicator changes | versioned KPI sheet; the program reads the sheet |
| Sending fails | log, alert to the person in charge |
| The generated text becomes absurd | cautious rules (4.4.3), quarterly review |
| The person in charge leaves | documentation, named owner, shared repository |
| Nobody reads it anymore | a question to the owner: "is this report still useful to you?" |

### 4.4.7 What an automatic report does not replace

An automatic report gives **the week's numbers**; it gives neither the decision nor the analysis of a new problem. Three habits keep it from becoming a blind routine.

1. **A field for a human comment**, optional, filled in when a change is flagged: "week of December 1: the late-November promotion explains nothing (same dates last year); cause under review".
2. **A quarterly review**: are the indicators still the right ones, the thresholds still fair, the layout still clear?
3. **A way to say "stop"**: any reader must be able to ask for a report to end, change, or be extended.

> ✅ **Key takeaways.** Automating a report means **writing its rules once and for all**: which numbers, which comparison, which threshold for commenting, which checks before sending. The rules are the real deliverable; the run is only a repetition.

> 📒 **Practice.** Workbook, chapter 4: application 4.6, exercises 4.11 and 4.12.


## Chapter 4 summary


You can now:

- **tell the logbook from the story**: the first follows the order of the work and speaks to the person who checks, the second follows the order of the reader's need and speaks to the person who decides;
- **structure a story in four parts** (context, tension, evidence, resolution), **start with the answer** (Minto's pyramid), and **give one message per figure** with a title that concludes;
- **tell the promotion analysis in four figures and a storyboard**: the obvious number (+7.8% orders, flat revenue), the real effect (+19%, interval from 14% to 25%), the cost (\$24 of margin per order instead of \$32, that is, \$18 thousand lost over 153 days), the tipping point (+36% orders), then the recommendation;
- **sort what goes into the story and what goes into the appendix** (the question to ask: "if I remove it, does the reader change their conclusion?");
- **recognize a dishonest story**: cherry-picking (+71% orders between October and December 2024, but +12% from December to December), implied causality, uncertainty removed, a chart that exaggerates; and **choose your verbs** according to what is established;
- **structure a report in eight parts** and **write for a busy reader** (short sentences, active verbs, one term for one thing, jargon translated, the answer at word 2 and not at word 91);
- **write numbers**: round to the precision you have, name the unit, compare, tell percent from points, follow your readers' conventions;
- **state uncertainty and limitations** without losing the reader (what we know, what we do not know, what it would take to settle it);
- **proofread with a checklist and a tool** that compares the numbers in the text with the computed numbers, and **let the code produce the text** so that the two cannot diverge;
- ➕ **cut down without betraying**: five-line summary, one-page note, eight-slide presentation, anticipated questions (even at the high end of the effect, \$11 thousand lost; with advertising, \$25 thousand);
- ➕ **automate a recurring report** with text that keeps quiet when the change stays within the ordinary (10 weeks commented on out of 51 instead of 51), **checks before sending** that block a report built on damaged data, a parameterized notebook, and a schedule that warns you when it fails.

The following table sums up what we measured in this chapter.

| Question | Result |
|---|---|
| Effect of promotions on orders (raw, then on comparable days) | +7.8%, then +19% (interval from 14% to 25%) |
| Margin per order, outside and during promotions | \$32 and \$24 (−26%) |
| Margin increment of the 153 promotion days | −\$18 thousand (−\$11 thousand at the high end of the effect, −\$25 thousand with advertising) |
| Effect needed not to lose margin | +36% orders |
| Rise from October to December 2024, then December versus December | +71%, then +12% |
| "Story" summary versus "logbook" summary | 62 words versus 99, 0 technical terms versus 5, answer at word 2 versus word 91 |
| Weeks of 2025 flagged by the automatic report | 10 out of 51 (all up) |

The thread running through the chapter fits in one sentence: **an analysis is worth only what its reader understands and does with it**, and this can be prepared: we choose what we show, in the order the reader needs it, with numbers that can be traced. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **The answer first, the evidence next, the detail in the appendix.** Each level of the document must make sense on its own.
> 2. **Never a number copied by hand.** The text is produced by the code, or checked against it.
> 3. **An automatic report must know when to keep quiet and when to stop.** Keep quiet when the change is ordinary, stop when the data are doubtful.

> ⚠️ **An honest reminder.** The data are **simulated**: the "built-in truth" (+18% orders) is known only because we wrote the simulator. In real life, the effect of promotions is **estimated**, and the analysis is not an experiment: this is exactly what section 4.2.5 teaches you to say. The mock-ups of pages and slides are drawn; no presentation software was run.

Chapter 5 deals with **presenting to decision makers**: understanding your audience, gathering their needs, presenting results and recommendations. There you will find again, from the angle of speaking and relationships, what this chapter set out from the angle of writing.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.6 (arc and storyboard, titles and figures, checking the numbers, reproducible report, one-page note, automatic report) and exercises 4.1 to 4.12.
