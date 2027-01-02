## 5.2 Presenting results and recommendations

You know who you are talking to; what remains is to build ten minutes that **serve** the decision. This section follows the preparation of Thursday's meeting: the order of ideas, the way to talk about uncertainty, the writing of a recommendation that can be carried out, then everything that happens **during** the meeting (questions, objections, bad news, a mistake discovered on the spot) and **after** it (the recap).

### 5.2.1 The answer first

In an analysis, you start from the data, test, and conclude. In a presentation, you **reverse** the order: you begin with the conclusion, then give the evidence, as in a newspaper article. The reason is simple: a person who has ten minutes and three other matters on their mind will not follow you to the end if the answer comes at the end.

Compare two openings for the same meeting:

> **The analyst's opening (order of discovery).** "I started by looking at the order data, I noticed a strong seasonality, so I built a regression model with month and day-of-week variables…"

> **The answer-first opening.** "As they stand, our promotions have cost us about \$18,000 of margin in three years. Here is why in three numbers, then what I propose."

The second hides nothing (the method is in the appendix), but it puts the decision at the center and **makes people want to hear the rest**. A good test: if your audience leaves after the first sentence, do they still have the answer?

> 💡 **Intuition.** The **title of each slide is a sentence that states the conclusion** of the slide, not its topic. "Margin, promotions, 2023-2025" is a topic; "Promotions cost us \$18,000 of margin in three years" is a conclusion. Reading only the titles, you should find the whole story.

### 5.2.2 Ten minutes, three pieces of evidence

Ten minutes are not divided up at random. Here is a proven plan, in seven blocks.

![A ten-minute presentation in seven blocks: answer (1 minute), three pieces of evidence (2 minutes each), proposed action (1.2 minutes), decision requested (1 minute), and next steps (0.8 minute). Diagram drawn with matplotlib.](figures/ch05-structure-10min.png)

This plan puts the questions after the ten minutes. If they have to fit **within** the ten minutes, cut each piece of evidence to a minute and a half (workbook, application 5.5).

For the promotions example, here is the **skeleton** you would present, with one sentence-title per block:

1. **Answer**: "As they stand, our promotions have cost us about \$18,000 of margin in three years."
2. **Evidence 1**: "On comparable days, promotions add about 19% more orders." *(the apparent success: we acknowledge it)*
3. **Evidence 2**: "But each order brings in over a quarter less margin." *(\$32.1 against \$23.6: the discounts)*
4. **Evidence 3**: "It would take 36% more orders to lose nothing, and the loss is confirmed in 99% of the simulations." *(the threshold and the robustness)*
5. **Proposed action**: "Reduce the depth of the discounts, narrow the promotion, test the next one."
6. **Decision requested**: "I am asking you to approve the test of the next promotion before November 15."
7. **Next steps**: "The test lasts the nine days of Black Friday week; I will give you the results two weeks after it ends."

Three ideas to remember. **Three pieces of evidence, not ten**: people remember three points, not seven; choose the three that answer the skeptic. **One idea per block**, each resting on **a single chart** that can be read in five seconds. And **an explicit request for a decision**: "for information" is a meeting phrase that leads nowhere.

Here is the **central evidence**, as you would show it on screen: two bars, one gap, one amount.

![The gross margin before tax of the 153 promotion days (\$128,000, actual) compared with the one they would have made without promotions (\$146,000, estimated): a loss of about \$18,000. Matplotlib chart.](figures/ch05-recommendation-chart.png)

The chart shows **only one** message, its title says it, the loss is marked in red, and the word "estimated" is an honest reminder that the counterfactual is not observed.

```python hide
assert round(F["actual_margin"] / 1000) == 128 and round((F["actual_margin"] - F["incr"]) / 1000) == 146 and round(-F["incr"] / 1000) == 18
assert round((1 - F["mo_p"] / F["mo_np"]) * 100, 1) == 26.4
print("evidence checked: actual margin $128,000, without promotions $146,000, loss $18,000, margin per order -26.4%")
```
<!--output-->
```text
evidence checked: actual margin $128,000, without promotions $146,000, loss $18,000, margin per order -26.4%
```

> ⚠️ **Pitfall.** Making the **method** your first piece of evidence. The method is not evidence for a decision maker; it is a **guarantee** that you keep in the appendix for the expert and the skeptic. Say "I compared days in the same season and on the same day of the week" in one sentence, not in one slide.

### 5.2.3 Talking about uncertainty without losing the room

Stating the uncertainty is a duty of honesty; stating it badly makes people think you know nothing. Two principles.

**Separate what you know from what you do not.** A useful phrase: "**we are sure of the direction, less sure of the size**". Here: promotions lose margin (the direction: 99% of the simulations), by an amount between \$3,400 and \$32,500 over the three years (the size: a wide range, which holds 90% of the simulations). That gives the audience enough to decide ("we should not repeat them as they are") without making them believe in an exact number.

**Choose the representation that suits the room.** The same effect of promotions on orders, shown in three ways:

![Three ways to show the effect of promotions on orders: a single number (19%), a range (from 14% to 25%), a range compared with the break-even point (36%). Matplotlib chart.](figures/ch05-uncertainty.png)

- **A single number** (19%) is clear but promises a precision we do not have.
- **A range** (from 14% to 25%) expresses caution without drowning people.
- **A range set against a threshold** (36%) is the most useful to a decision maker: it answers the real question, "is it enough?". Even the top of the range (25%) is far below the threshold: the conclusion does not depend on this uncertainty.

Some **phrasings** to avoid, and what to say instead:

| Avoid | Say |
|---|---|
| "There is some uncertainty." (vague, worrying) | "Our best estimate is 19%, and it is very probably between 14% and 25%." |
| "The result is significant." (jargon) | "The gap is clear enough that we do not put it down to chance." |
| "We cannot conclude anything." (overstated) | "We cannot tell whether it is +1% or +5%; we know it is less than 10%." |
| "It is 99% certain." (confuses the two) | "In 99 simulations out of 100, the result is a loss; the estimate is still uncertain about its size." |

Finally, **announce what you have not measured**: here, the long-term value of the customers acquired during the promotions. Say, too, that the promotion days were not drawn at random: the simulations count only the uncertainty we modeled. Honesty about the limits **strengthens** trust in the rest.

```python hide
assert round(np.percentile(SIM, 5), -2) == -32500 and round(np.percentile(SIM, 95), -2) == -3400
assert round(F["incr_high"], -3) == -11000 and round(F["e_high"] * 100) == 25
print("range of the loss checked")
```
<!--output-->
```text
range of the loss checked
```

### 5.2.4 A recommendation that can be carried out

A recommendation such as "we should review our promotion policy" makes nobody do anything. A good recommendation answers **five questions**: **who** acts, **what** they do, **when**, **how much** (cost, expected effect), and **how we will know** whether it worked.

| Question | Answer for the promotions |
|---|---|
| **Who?** | The owner decides; the purchasing manager chooses the products; you measure. |
| **What?** | For the next promotion, a 10% discount instead of 20% on half of the products (drawn at random), 20% on the other half, to measure the real effect of the depth of the discount. |
| **When?** | Decision before November 15, for Black Friday; results two weeks after the promotion ends. |
| **How much?** | Cost of the experiment: a few sales lost on the products with the smaller discount; the risk is limited to half of the products. |
| **How will we know?** | Total margin and quantities sold, one group of products against the other, over the whole promotion; criterion set in advance: we keep the smaller discount if its total margin is not lower. |

This proposal is not arbitrary: it follows from the fact that **the effect of promotions was estimated without randomization** (by comparing days); an experiment will give firmer evidence. Its length can be worked out too: to detect +10% orders by comparing days, you need about 57 days per group (Volume III, section 2.5), which is long; by randomizing by **product** rather than by day, you get many more comparisons in a single promotion. One reservation to announce: some customers may switch from a product at −10% to a similar one at −20%, which exaggerates the gap between the two groups.

```python hide
from statsmodels.stats.power import TTestIndPower
sigma = float(np.sqrt(F["mod"].scale))
n10 = int(np.ceil(TTestIndPower().solve_power(effect_size=np.log(1.10) / sigma, alpha=0.05, power=0.8)))
assert n10 == 57
print("days per group to detect +10%:", n10)
```
<!--output-->
```text
days per group to detect +10%: 57
```

> ⚠️ **Pitfall.** A recommendation that **you** cannot carry out is not yours to impose. Say so: "this needs a decision from the owner", "this depends on the logistics manager". A recommendation without an owner is an opinion.

### 5.2.5 Questions and objections

Questions are **the most useful part** of the meeting: they show what the audience did not understand, or does not believe. Prepare for them as you prepare the presentation. Here are the most likely objections after the talk on promotions, with **model answers**.

| Objection | Model answer |
|---|---|
| "Promotions attract new customers who will come back." | "That is possible, and it is not measured here: my number only counts the margin of the promotion days. I can measure how many of the customers acquired during promotions buy again within six months." |
| "What if the effect on orders were stronger than you say?" | "Even at the top of the range (+25%), promotions still lose about \$11,000; it would take +36% to lose nothing." |
| "The accountant has a different number." | "I will check the definitions with them: before or with tax, discounts deducted or not, same period. I will come back to you tomorrow with the reconciliation." |
| "We have always run promotions." | "I am not saying stop, I am saying **change the depth** of the discount and test it; today, an order placed during a promotion brings in a quarter less margin than an ordinary one." |
| "I do not understand your method." | "I compared promotion days with days without a promotion **in the same season and on the same day of the week**, so as not to confuse the promotion with the season." |
| "Why not simply compare with last year?" | "Last year, the promotions fell on the same dates: comparing the two years measures the growth of the shop, not the effect of the promotions. I controlled for the trend and the season." |

Two rules. **A short answer** (two sentences), then stop: silence is a tool. And **"I don't know, I will check"** is a **professional** answer: "I don't know, I will check and get back to you tomorrow" is better than an improvisation you will have to correct. Write down the question, the date, and who asked it.

### 5.2.6 The unwelcome number

The owner believed the promotions were a success; the number says the opposite. A few principles.

- **Do not make it personal.** "Promotions lose margin" is about an **operation**, not about the owner's decision. Never write "you were wrong".
- **Acknowledge what is true in the other point of view.** Promotions **did** raise orders by 19%, as people believed: it is the margin that is the problem.
- **Always offer a way out.** A bad number with no option is an accusation; with a test to run, it is a plan.
- **Do not hide, do not dramatize.** The same tone for good and bad news, the same numbers in the same place.

For logistics, the exercise is the same, with numbers that are less pleasant for the logistics manager: more than one parcel in two is late in December (55.5%), against a little over one in five the rest of the year (21.6%); and over the three years, one carrier concentrates the problem, with 51% late parcels (against 16% for the most reliable) and 4.1% damaged parcels (against 0.9%). Say it without looking for a culprit: "Carrier C is late three times as often; here are three options, with their cost."

```python hide
assert round(F["late_carrier"]["Carrier C"] * 100) == 51 and round(F["late_carrier"]["Carrier A"] * 100) == 16
assert round(F["late_carrier"]["Carrier C"] / F["late_carrier"]["Carrier A"]) == 3
assert round(F["damaged_carrier"]["Carrier C"] * 100, 1) == 4.1 and round(F["damaged_carrier"]["Carrier A"] * 100, 1) == 0.9
print("logistics numbers checked")
```
<!--output-->
```text
logistics numbers checked
```

### 5.2.7 The mistake discovered during the meeting

It happens: in the middle of the meeting, the accountant points out that the margin you quote is **before tax**, while the revenue on the screen includes tax. Or you notice yourself that you have shown the wrong figure. Four moves.

1. **Stop and say so simply**: "You are right, this line mixes amounts before tax and with tax."
2. **Assess the impact without making anything up**: "Let me check whether it changes the conclusion." If you can do it on the spot (a simple calculation), do it; otherwise say when you will answer.
3. **Do not over-apologize**: one sentence, then move on. Three apologies do more harm than the mistake.
4. **Correct it in writing after the meeting**: send the corrected number, what changed, and what did **not** change (often, the conclusion).

Trust is lost when you **hide** a mistake, not when you correct it cleanly. An analyst who announces their own mistakes is an analyst people believe the rest of the time.

### 5.2.8 Materials, rehearsal, timing, follow-up

**Which format?** It depends on the situation:

| Format | When | Precaution |
|---|---|---|
| **One page** (executive summary) | decision to make, busy readers, written record | title that gives the answer, three numbers, one figure, the decision requested; see section 4.3 |
| **A few slides** | meeting, live discussion | one idea per slide, sentence-titles, appendix for the method |
| **Demonstration** (a dashboard, a tool) | users who are going to use it | frozen script and demo data, plan B if it crashes |

**Rehearse, and time yourself.** A ten-minute presentation has to be spoken in ten **real** minutes. We speak at about 130 words a minute (it varies from person to person): a text of 1,300 words roughly fits. A short script lets you check.

```python
script = " ".join(["word"] * 1150)           # replace with your own text
minutes = len(script.split()) / 130
print(f"{len(script.split())} words: about {minutes:.1f} minutes")
```
<!--output-->
```text
1150 words: about 8.8 minutes
```

Rehearse out loud in front of someone who does not know the subject: if they cannot repeat your conclusion, the presentation needs reworking. Allow **two minutes of slack** for the unexpected, which means a text of about 1,000 words.

**After the meeting: the five-line recap.** Send a short message the same day: the **decision** made, **who** does **what**, **by when**, how we will **measure**, and what is still **open**. Example:

> **Subject: promotions, decisions made on Thursday**
>
> 1. Decision: we will not repeat the promotions as they are; we will test a 10% discount on half of the products.
> 2. Responsible: the owner approves the list of products by November 15.
> 3. Measure: total margin and quantities sold, one group of products against the other; criterion set before the promotion.
> 4. Results: presented two weeks after the promotion ends.
> 5. Open: long-term value of the customers acquired during promotions (to be measured at six months).

> ✅ **Key takeaways.** Start with the answer; three pieces of evidence, not ten; one idea and one chart per block; state uncertainty by separating the direction from the size and by comparing it with a threshold; a recommendation answers who, what, when, how much, how to measure; "I don't know, I will check" is a good answer; a mistake admitted is better than a mistake hidden; finish with a five-line recap.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.5 to 5.9.
