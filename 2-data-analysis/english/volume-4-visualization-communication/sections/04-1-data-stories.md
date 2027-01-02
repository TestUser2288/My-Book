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

```python hide
O.fig_arc()
```
<!--output-->
```text
figure: ch04-arc.png
```

![The four parts of a data story: we start from what we know, we ask the awkward question, we bring the evidence, and we end with the action.](figures/ch04-arc.png)

In an analysis, the tension is almost always the same: **the obvious number is misleading**. If the obvious number answered the question, the owner would not need you. In our example, the obvious number is the raw comparison (we sell more on promotion days), and the job of the analysis is to show what hides behind it.

> ⚠️ **Pitfall.** A story with no tension is an **inventory** ("here are our numbers"). A story whose tension is fake ("disaster!") is a **show**. The right tension is the one already in the reader's mind: a question they are asking, or should be asking.

### 4.1.3 Starting with the answer: the pyramid

The principle, made popular under the name of **Minto's pyramid**, is simple: write **the answer first**, then the two or three arguments that support it, then the evidence for each argument. Readers can stop at any level and know enough for the degree of detail they need.

```python hide
O.fig_pyramid()
```
<!--output-->
```text
figure: ch04-pyramid.png
```

![The pyramid: the answer at the top, three arguments in the middle, the evidence at the bottom. Each level sums up the one below it.](figures/ch04-pyramid.png)

Here is the same analysis told in two ways. First, in the order of the work.

> "We first explored the data from 2023 to 2025, and we then found that promotion days have on average 7.8% more orders than the other days. We then built a regression with month and day-of-week effects, a trend, the rain, and the advertising spend of the last seven days, with standard errors that are robust to autocorrelation. The coefficient of the promotion corresponds to an effect of 19.2%, with a confidence interval from 13.5% to 25.1%. Finally, we calculated the counterfactual margin. It turns out that the margin is \$17,884 lower than it would have been without the promotions."

Then in the order of the pyramid.

> "Promotions lose money: about \$18,000 of margin over the 153 promotion days. They do add orders (about 19%), but each order earns \$24 instead of \$32, and the gain in volume does not make up for the discounts. We would need 36% more orders to break even. We recommend cutting the discount and testing the next promotion on some of the days."

Both texts say the same thing, but not to the same reader. Let us measure it, without claiming that these measures replace judgment.

```python hide
before = ("We first explored the data from 2023 to 2025, and we then found that promotion days have on average 7.8% more orders than the other days. We then built a regression with month and day-of-week effects, a trend, the rain, and the advertising spend of the last seven days, with standard errors that are robust to autocorrelation. The coefficient of the promotion corresponds to an effect of 19.2%, with a confidence interval from 13.5% to 25.1%. Finally, we calculated the counterfactual margin. It turns out that the margin is $17,884 lower than it would have been without the promotions.")
after = ("Promotions lose money: about $18,000 of margin over the 153 promotion days. They do add orders (about 19%), but each order earns $24 instead of $32, and the gain in volume does not make up for the discounts. We would need 36% more orders to break even. We recommend cutting the discount and testing the next promotion on some of the days.")
```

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

```python hide
O.fig_titles(d)
```
<!--output-->
```text
figure: ch04-titles.png
```

![The same chart, with two titles. On the left, the title describes what we see; on the right, it states the conclusion that the figure must let us check. The share of November and December is computed from the data.](figures/ch04-titles.png)

Three rules follow.

1. **One message per figure.** If you need two sentences to say what the figure shows, you need two figures.
2. **The title is a full sentence with a verb**, which states the message and not the variable. "Discounts eat up the gain in volume" rather than "Margin by promotion status".
3. **The figure must prove the title unaided.** Color and annotations guide the eye toward what matters (in orange on the figure: the two months named in the title), and everything else fades into the background.

This last rule is a **design** rule: it is covered in detail in chapter 1 (choosing and building a chart) and chapter 3 (doing it with matplotlib and plotly). Here, let us simply remember that **the title is the first text of the story**, and often the only one the reader reads.

> 💡 **Intuition.** Read only the titles of your figures, in order. If they form a coherent story that leads to the recommendation, the story holds. If they look like a list of variable names, a story is missing.

### 4.1.5 The promotion analysis told in four figures

Let us apply all this to the analysis of Volume III. The starting point: the owner asks whether the shop's promotions "work". The answer fits in four figures, each with a single message. The calculation is that of the previous volume, gathered in the function `promo_analysis` (regression of orders with season, day of the week, trend, rain, and advertising, robust standard errors; counterfactual margin; tipping point).

```python hide
wf = O.fig_story(d, a)
```
<!--output-->
```text
figure: ch04-story-1-raw.png
figure: ch04-story-2-effect.png
figure: ch04-story-3-margin.png
figure: ch04-story-4-tipping.png
```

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

```python hide
O.fig_storyboard()
```
<!--output-->
```text
figure: ch04-storyboard.png
```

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

```python hide
O.fig_cherry(d)
c = O.cherry_numbers(d)
```
<!--output-->
```text
figure: ch04-cherry.png
```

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
