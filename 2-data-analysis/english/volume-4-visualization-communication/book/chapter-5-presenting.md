# Chapter 5: Presenting to Nontechnical Audiences

> "What we found matters less than what the other person understood and decided."


One Tuesday morning, the owner puts their head around your office door. "The management meeting is **Thursday of next week**. I have put the promotions on the agenda. **You have ten minutes.** The logistics manager will be there, the accountant, and the representative of the bank that handles our account. Tell them what you found, and tell them what we should do."

You have done the hardest part: the analysis is finished, checked by several methods, and you are proud of it. It fills forty pages of results, with a regression, a margin counterfactual, a simulation, and a tipping point. And this is where many analysts **lose** what they have gained: they present **what they did** instead of what **the other person should take away**, they talk about the method when they are asked for a decision, or they mumble "there is some uncertainty" when people expect "here is what to do, and here is the margin of error".

This chapter contains almost no calculation: it is about **speaking**, **listening**, and **preparing**. The first two sections follow your week of preparation; the last two, which are optional, look upstream (understanding what you are being asked) and more widely (negotiating, collaborating, staying honest).

## The path through this chapter

- **5.1 Know your audience.** Who is in the room, what each person knows, wants, and fears; how to say **the same result** to three different people; how to translate jargon into plain sentences; how to make your material readable (color blindness, projection); what changes when you present remotely.
- **5.2 Presenting results and recommendations.** A ten-minute presentation: the **answer first**, three pieces of evidence, a recommendation that can be carried out, the decision you are asking for; how to talk about **uncertainty** without losing the room; how to handle questions, objections, the unwelcome number, and the mistake discovered during the meeting; the five-line meeting recap.
- **5.3 ➕ Gathering requirements, stakeholder interviews, framing the business question.** From "I want a dashboard" to a question you can test; the structured interview; the scoping sheet.
- **5.4 ➕ Cross-cutting skills.** Telling a story, negotiating (saying no without closing the door), collaborating with business teams, handling a disagreement over a number, professional ethics, feedback, career development.

> 💡 **Intuition.** Presenting is **translating**: from your language (the method, the uncertainty, the assumptions) into the other person's (the decision, the risk, the money, the time). A good translation loses nothing important, but it keeps only what is needed to decide.

## The chapter's data

This chapter does not produce a new analysis: it **presents** those of the previous volumes. The numbers used as examples come from the simulated shop (Volume III): the effect of promotions on orders and on margin (Volume III, volume project), late deliveries by carrier and by month (Volume III, chapter 11), website conversion by source (Volume III, chapter 10), and the 2025 budget (Volume III, chapter 7). Everything is **simulated**; the built-in truth is that of Volume III's generators. Every number quoted is recomputed by a block that is run, often a hidden one.

The "promotions" are the three the shop runs every year: the winter sales, the summer sales, and Black Friday week. The data cover three years, 2023 to 2025, that is nine promotions and 153 days.

In the dialogues and scenarios, people are referred to **by their role** (the owner, the logistics manager, the accountant, the lender, who is the bank's representative): no name and no real company appears.


## 5.1 Know your audience

Before you prepare a single slide, you need to know **who** you are talking to. The same analysis is not presented in the same way to the owner, to the logistics manager, or to a banker, because they do not decide the same things, do not speak the same language, and do not fear the same mistakes. This section gives a simple method: ask yourself three questions, prepare **one sentence per person**, translate the jargon, and take care of readability.

### 5.1.1 Who is in the room?

In almost every meeting you find four roles. One person can hold two of them, but it helps to tell them apart.

![Four roles in a room: the decision maker wants a decision and an order of magnitude, the expert the method and its limits, the user what changes in their work, the skeptic what could be wrong. Diagram drawn with matplotlib.](figures/ch05-room.png)

The following table spells out, for each role, what the person knows, expects, and fears. It fits Thursday's meeting: the owner decides, the logistics manager will use the results, the accountant is the expert on the numbers, and the bank's representative is the skeptic.

| Role | What they know | What they expect | What they fear |
|---|---|---|---|
| **Decision maker** (the owner) | the business, not statistics | an answer, an order of magnitude, an action to decide on | deciding on a shaky number |
| **Expert** (the accountant) | the company's numbers, sometimes the method | the definitions, the sources, agreement with their own numbers | a number that contradicts their books with no explanation |
| **User** (the logistics manager) | their day-to-day operations | what it changes for them, starting tomorrow | an instruction that is unrealistic or has no numbers |
| **Skeptic** (the bank's representative) | few details, many other cases | evidence, how solid the result is, the risk | being sold a good result that does not hold up |

> ⚠️ **Pitfall.** Preparing the presentation **for yourself** (or for your best fellow analyst). You put in everything you learned, in the order in which you learned it. But the order of discovery is almost never the order of understanding.

### 5.1.2 Three questions before you prepare anything

Ask yourself, and ask the person who invites you, these three questions:

1. **Who decides, and what?** A presentation with no decision to make is only information; a presentation with a decision has a direction.
2. **What will the person do with your answer?** If the owner has to sign off on next year's promotion plan, you need a number on the margin and a recommendation; if the logistics manager is planning the staff, you need a number of orders per day.
3. **How much time, and what level of detail?** Ten minutes with questions leaves no room for a walk through a regression.

A short conversation with the owner, before you prepare, changes everything:

> **The analyst.** For Thursday, what exactly do you expect from me?
>
> **The owner.** I want to know whether I should run the promotions again the way we did this year.
>
> **The analyst.** And if the answer is "not the way they are", do you want an alternative or only the diagnosis?
>
> **The owner.** An alternative. But if I have to cut the discounts, I need to know by how much.
>
> **The analyst.** Understood. And the bank's representative, what do they expect?
>
> **The owner.** That I am not losing money on something I presented to them as a success.

In three minutes you have learned that the **decision** is "repeat or not, and with how deep a discount", that the room includes a **skeptic** with something at stake, and that the sensitive subject is the **margin**: the presentation will be built around that, not around the regression.

### 5.1.3 One result, three audiences

Here is the result of the promotion analysis, as the previous volumes give it: on comparable days, promotions add about **19%** more orders (plausible range: 14% to 25%), but the margin per order falls from **\$32.1** to **\$23.6** because of the discounts; in total, over three years, the margin of the promotion days is about **\$17,900** lower than it would have been without the promotions; it would have taken about **36%** more orders to lose nothing, and in 99% of the simulations the promotions lose margin.

That is a single result. Yet we say it in **three different ways**.

![The same result told to the owner (the margin lost), to the logistics manager (the rise in the number of orders), and to the lender (the share of negative simulations and the break-even point). Diagram drawn with matplotlib.](figures/ch05-three-audiences.png)

- **To the owner**: "Promotions sell more, but they do not earn more: in three years, they cost us about \$18,000 of margin. We need to rethink them." This is a **decision** and an **amount**.
- **To the logistics manager**: "On promotion days, orders go up by about 19%: plan for the staff and the parcels." This is an **operational consequence**; the margin does not matter for what they have to do.
- **To the lender**: "The effect of promotions on the margin is negative in 99% of the simulations; it would take 36% more orders not to lose money." This is a **measure of risk** and a **threshold**.

None of these sentences lies, and none is complete. The art lies in choosing **the one that answers the question the person is asking**, while keeping the others in reserve for the questions.


### 5.1.4 Jargon, translated

An analyst's jargon is a shortcut between peers; in front of a nontechnical audience, it is a wall. The following table offers **translations** that you can adapt. The general rule: say **what it means for the decision**, not the name of the method.

| Jargon | Plain sentence |
|---|---|
| "The p-value is 0.02." | "If promotions had no effect, we would see a gap this large in only about 2 cases out of 100: chance alone is a poor explanation." |
| "95% confidence interval from 14% to 25%." | "We are almost certain that the effect is between 14% and 25%; our best estimate is 19%." |
| "Correlation of 0.53." | "When advertising goes up, orders go up too, but mostly because both rise at the end of the year: this does not prove that advertising makes them rise." |
| "All else being equal." | "Comparing days in the same season, on the same day of the week." |
| "Regression." | "A calculation that separates the effect of each factor (promotion, season, weather), so that we do not credit promotions with what comes from the season." |
| "Standard deviation." | "The usual gap between one day and an average day." |
| "Median." | "The middle value: half of the orders are below it, half above." |
| "Significant." | "Clear enough that we do not put it down to chance" (and, separately: "large enough to matter?"). |
| "Counterfactual." | "What would have happened without the promotions; we cannot observe it, we estimate it." |
| "Cohort." | "The customers who joined us in the same month." |
| "Conversion rate of 4.8%." | "About 5 visits out of 100 end with an order." |
| "Seasonality." | "The same highs and lows that come back every year (the January slump, the December peak)." |
| "80% prediction interval." | "A range in which we expect sales to fall, 4 times out of 5." |

> 💡 **Intuition.** A good translation does not replace rigor, it **moves** it: instead of announcing the method, you stand behind the sentence. Keep the exact definition within reach (a slide in the appendix) for the expert who asks for it.

### 5.1.5 Number sense: points, percent, per thousand

The most frequent trap is not jargon, it is the **number** itself: a percentage without a base, a change without a starting point, a probability misread. A few rules.

**Points or percent?** Between email (8.7% conversion) and social media (2.2%), the gap is **6.5 percentage points**; in relative terms, email converts **four times as well**. Both sentences are exact, they do not say the same thing, and an audience that hears "6.5%" believes the difference is small.

**Small rates are best said "out of 100" or "out of 1,000".** An overall conversion rate of 4.78% is "about 48 orders per 1,000 visits", or "one visit in twenty-one". A late delivery rate of 26.6% is "about one parcel in four". The mind remembers **one in four** better than a percentage.

**Always give the basis for comparison.** "55.5% of the parcels are late" says nothing; "in December, more than one parcel in two is late, against a little over one in five the rest of the year" says **what changed**.

**Round, but in the right place.** A management presentation does not need \$17,884: "about \$18,000" is enough, and says in passing that the number is an estimate. On the other hand, do not mix different roundings in the same sentence.

**An order of magnitude is better than false precision.** "19.2%" promises a precision that the interval (from 13.5% to 25.1%) contradicts; "about a fifth" or "between 14% and 25%" is more honest.


### 5.1.6 Making your material readable: color blindness, contrast, projection

A result that people cannot **see** is a result they will not remember. Three practical constraints.

**Color blindness.** Up to about one man in twelve, depending on the population (and far fewer women), confuses certain colors, above all red and green, but also, depending on the case, orange, red, and olive green. This is how the book's palette behaves for three forms of color blindness.

![The five colors of the book's palette as seen with normal vision, then with protanopia, deuteranopia, and tritanopia (simulation). Diagram computed with matplotlib.](figures/ch05-color-blindness.png)

You can see that orange, red, and aqua move closer together in the first two forms: if your chart tells series apart by these colors alone, part of the room cannot tell them apart. **Remedy**: back up the color with a **direct label** (the name of the series written at the end of the line), a **shape**, or a **pattern**.

**Contrast.** Light text on a light background is hard to read, especially when projected. The **contrast ratio** between two colors (from 1 to 21) can be computed; the usual accessibility guidelines (WCAG 2.2, level AA) ask for at least 4.5 for body text, and 3 for large text (18 points, or 14 points in bold) and for graphical elements. For the book's palette on a white background:

```text
     color  on white
      blue       4.4
    orange       3.2
      aqua       2.8
    violet       8.6
       red       4.0
 text gray       7.9
muted gray       3.6
```

Blue (4.4) is just below the threshold for body text: keep it for titles, lines, and large labels. Orange and aqua (3.2 and 2.8) are **never** used to write small text on a white background; aqua even falls below 3, so an aqua line needs a label beside it. **Body text** is written in dark gray (7.9) or in black.

**Projection.** A room, a shared screen, and tired eyes: **18 points at least** for text, **24 or more** for titles; no more than **one idea per slide**; one figure per slide, with a **title that is a sentence** ("Promotions cost us \$18,000 of margin in three years", not "Margin, promotions, 2023-2025"). Print in black and white to check that it still reads without the color.

### 5.1.7 Presenting remotely

Video meetings change three things. Attention is more **fragile**: announce the outline and the length at the start, split your talk into three-minute blocks, ask a question halfway through. **Visual feedback** disappears: you no longer see the faces, so ask explicitly "is this clear so far?" and leave a silence. **Screen sharing** is deceptive: the quality varies, small fonts vanish, and a figure with ten elements becomes unreadable: cut, enlarge, and send the material **before** the meeting. Finally, plan a **second route** (the material sent by message) in case the picture or the sound drops.

> ✅ **Key takeaways.** Before you present, ask three questions (who decides, what will they do with the answer, how much time do we have); prepare **one sentence per person**; translate the jargon; always give a basis for comparison; check readability (colors backed up, contrast, 18 points at least).

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.3, exercises 5.1 to 5.4.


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


## 5.3 ➕ Going further: gathering requirements, stakeholder interviews, framing the business question

> 🧭 **Supplementary section.** It goes **upstream** of the presentation: before presenting an answer, you must have understood the **question**. This is where many analysis projects fail: they answer very well a question that nobody had really asked.

Most requests arrive in the form of **solutions** ("I want a dashboard", "make me a segmentation", "I need a model") or **symptoms** ("sales are falling"). Your first job is to work back to the **need**, then to the **decision**, then to **a question that data can handle**.

### 5.3.1 From "I want a dashboard" to a question

Here is a typical request from the owner: "*I would like a dashboard for my stock.*" If you take it literally, you will deliver charts that nobody looks at. If you ask three questions, you will find out what really needed doing.

![From the vague request to the question: a request ("a dashboard"), a need (restocking every Monday), a decision (order or not, by product), and a testable question (which products risk running out within 15 days?). Diagram drawn with matplotlib.](figures/ch05-vague-request.png)

A short conversation is enough:

> **The analyst.** Why do you want this dashboard?
>
> **The owner.** Because I sometimes run out of a product that was selling well.
>
> **The analyst.** What would you do with it, if you saw it in time?
>
> **The owner.** I would order earlier. Every Monday, I decide what to restock.
>
> **The analyst.** And how will we know it worked?
>
> **The owner.** If I never run out of my twenty best-selling products again.

The three questions to remember are **"Why?"** (the need), **"What would you do with it?"** (the decision), and **"How will we know it worked?"** (the success criterion). They turn a request for a tool into a **question**: "*which products risk running out within the next fifteen days?*". The answer may not even be a dashboard: a message on Monday morning with five products to order may be enough.

### 5.3.2 The structured interview

A scoping interview lasts thirty to forty-five minutes; you prepare for it as you would for a meeting. Here is an outline, with what each question is looking for.

| Question to ask | What it is looking for |
|---|---|
| "Tell me about the last time this problem came up." | a **concrete case**, more reliable than a general description |
| "What made you ask for this now?" | the **trigger**, and so the real urgency |
| "What will you do with the answer? Which decision changes depending on the result?" | the **decision**: without a decision, no useful analysis |
| "What would a good result be? A bad one?" | the **success criteria** and the thresholds |
| "Who else will use this result, or challenge it?" | the **stakeholders** |
| "What data do you already have? What are its limits?" | the **feasibility** (Volume II) |
| "When do you need it? What happens if it is late?" | the real **deadline**, not the stated one |
| "What is off topic?" | the **scope** |

Some rules for listening. **Ask open questions** ("how", "why", "tell me about") rather than closed ones ("do you want a chart?"). **Leave silences**: people often add the most important thing after a pause. **Rephrase** ("if I understand correctly, you want…") to check, and **ask for examples with numbers** ("how many products? how many stockouts a month?"). **Do not suggest the solution during the interview**: listen first.

> 💡 **Intuition.** The best sign of a good interview is when the person says "that's true, I had not thought of it that way": you have added clarity, not just collected a request.

### 5.3.3 Mapping the stakeholders

An analysis project affects more people than the one who asks for it. A **power-interest map** sorts them along two axes: their **decision power** and their **interest in the topic**.

![Stakeholder map for the question "should we repeat the promotions?": the owner (high power, high interest) to be involved closely; the accountant and the bank (high power, lower interest) to be kept informed; the logistics manager and the shop assistants (high interest, lower power) to be updated regularly; the delivery provider to be monitored. Diagram drawn with matplotlib.](figures/ch05-power-interest.png)

It leads to a communication strategy: **involve closely** those with high power and high interest (they approve the scoping and receive the drafts); **keep informed** those who have power but little interest (a short summary, in advance); **update regularly** those who are very concerned but decide little (they know the field, and they will give you the counterexamples); **monitor** the others. This map is a **preparation** tool, never a document to show.

### 5.3.4 Success criteria, scope, deadlines, data

Scoping ends with four checks, which you write down.

- **Success criteria**: how will we know the analysis was useful? For example, "the decision is made on Thursday" or "the number of stockouts goes down".
- **Scope**: what is in (the twenty best-selling products, 2025) and what is **out** (seasonal products, the other channels). A scope that is not written down always grows.
- **Deadlines**: a real date, and the date of a **meeting** that justifies it.
- **Data**: where are they, are they reliable, complete, accessible? Honest scoping says "this question cannot be answered with the current data" when that is the case.

### 5.3.5 The scoping sheet

The scoping sheet fits on one page; it is the **contract** between the analyst and the person making the request. Here is the one for a request about logistics: customers are complaining about late deliveries in December.

| Item | Content |
|---|---|
| **Original request** | "Customers are complaining about late deliveries in December. Do something." |
| **Decision to inform** | Should we change carriers, add one, or move up the order deadlines before the holidays? |
| **Testable question** | What share of December's late deliveries is due to the carrier, and what share to the year-end workload? |
| **Success criterion** | A recommendation with numbers before the September meeting; the following December, fewer than one parcel in three late. |
| **Scope** | Website and Social orders, 2023 to 2025; sales made in the shop are excluded. |
| **Data** | `deliveries` (one row per parcel: dates, carrier, mode, late or not); limits: the promised time is fixed (6 days). |
| **Stakeholders** | The owner (decides), the logistics manager (carries out), the accountant (costs), the carrier (informed afterward). |
| **Deadline** | Results at the September management meeting; progress review in three weeks. |
| **Deliverable** | One page: answer, three numbers, one recommendation; methodological appendix. |
| **Out of scope** | Parcel returns, supplier lead times (another analysis). |

Before you sign such a sheet, check that the **data exist** and have the form you announced. A check of a few lines is enough.

```python
deliv = pd.read_csv(os.path.join(D, "deliveries.csv"))
print(len(deliv), "deliveries from", deliv["order_date"].min(), "to", deliv["order_date"].max())
print(sorted(deliv["channel"].unique()), "| carriers:", deliv["carrier"].nunique(),
      "| promised days:", deliv["promised_days"].unique().tolist())
```
<!--output-->
```text
19420 deliveries from 2023-01-01 to 2025-12-31
['Social', 'Website'] | carriers: 3 | promised days: [6]
```

The sheet says "2023 to 2025, shop sales excluded, fixed promised time": the data confirm it. **Have the sheet approved in writing** (a four-line message is enough: "here is what I understood; if it is correct, I will start"). That approval is your best protection against the final "this is not what I wanted".

### 5.3.6 Three pitfalls in gathering requirements

**The request that hides another request.** "Can you make me a chart of sales by city?" Behind it: "I want to decide where to open a pickup point." The first request takes an hour; the second calls for an analysis. Always ask "what is it for?".

**The solution disguised as a need.** "I want a forecasting model." But what the owner mostly wants to know is how much to order in November; last year's figure plus 10% may be enough. Do not build a tool you have not justified: see Volume III, section 5.2, on baseline forecasts.

**Conflicting needs.** The accountant wants revenue **before tax**; the sales manager wants it **with tax**, as customers pay it (the shop's prices include the tax, at our example rate of 20%); the owner says "just one number". Do not settle it alone: offer **both**, clearly labeled, explain the difference (here, a factor of 1.2), and ask the owner to name **the reference number**, which will go into the dictionary.

> ✅ **Key takeaways.** A request is a symptom; the need is behind it, and the decision is behind the need. Three questions (why, what will you do with it, how will we know it worked), a stakeholder map, a one-page scoping sheet **approved in writing**: that is proper scoping. If the data cannot answer the question, say so before you start.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.10 and 5.11.


## 5.4 ➕ Going further: cross-cutting skills

> 🧭 **Supplementary section.** What separates an analyst who is technically very good from one who is **useful** is rarely the tools: it is the skills of communication and collaboration, often called soft skills. This section brings together six of them: telling a story, negotiating, collaborating, handling a disagreement over a number, staying honest, and improving.

### 5.4.1 Telling a story

A data story (chapter 4 of this volume) is not only for written reports: when you speak, **a story in three sentences** is enough to make a result stick.

- **Situation**: "Promotions raise our orders every year."
- **Complication**: "But what we measured is that each order brings in less, and that overall we lose margin."
- **Resolution**: "I propose to reduce the discount and to test the next promotion."

This pattern (situation, complication, resolution) works for a ten-minute meeting as well as for a five-line message: it gives the context everyone shares, the **tension** that justifies their attention, and the **way out**. Practice saying it **with no slides**: if you cannot, you have not yet found your message.

### 5.4.2 Negotiating: priorities, deadlines, scope

Requests for analysis always exceed the time available. Negotiating is not saying no: it is **choosing together what to give up**. There are three levers, which can be drawn as a triangle.

![The triangle of scope, deadline, and reliability: you can keep two, rarely all three. Diagram drawn with matplotlib.](figures/ch05-negotiation.png)

If you are asked for **more** (a wider scope) **sooner** (a shorter deadline), **reliability** suffers. Your role is to **make that trade-off visible**. Here is how to **say no without closing the door**:

| Situation | Answer that keeps the relationship |
|---|---|
| An unrealistic deadline: "for tomorrow" | "For tomorrow, I can give you an order of magnitude based on last year's numbers; the full analysis, with the ranges, will be ready on Thursday. Which do you prefer?" |
| One more request: "add the other channels too" | "I can do it; it pushes delivery back by a week, or I drop the seasonal comparison. Which matters more?" |
| A hoped-for result: "I would like it to show that the promotions work" | "I will look at what the data say; if they do not show that, I will tell you, along with what could change the result." |
| A request outside your role | "It is not my place to settle between the two options; here are the numbers for each so that you can decide." |

The formula is always the same: **acknowledge the request, state the cost, offer an alternative, ask for a choice**. An analyst who says "yes" to everything delivers late and half right; one who says "yes, if…" delivers what they promised.

### 5.4.3 Collaborating with business teams

Your work depends on people who know the field better than you do. Three practices make collaboration easier.

![A short feedback loop: understand the need, show a draft, collect feedback, correct and deliver, then start again. Diagram drawn with matplotlib.](figures/ch05-loop.png)

**A common language.** Keep a shared **glossary** of ambiguous terms: "active customer", "order", "late", "revenue". The dictionaries of Volume II (section 4.2) are made for this. When two people use the same word for two things, a disagreement over the numbers is guaranteed.

**A short feedback loop.** Show a **draft** early: a raw table and a chart are better than a perfect report delivered a month later. Users discover what they want by seeing what they did not ask for.

**Light rituals.** A ten-minute meeting each week, a message channel for questions, a list of the decisions made: this keeps decisions from getting lost in conversations.

### 5.4.4 When two numbers disagree

The most common situation in a company: two people quote two numbers for the same thing. The **method** does not change; it follows the one for reconciliation in Volume II (section 3.3): (1) **same definitions?** (2) **same periods?** (3) **same data?** (4) **explain the gap** down to zero. Here is an example from the shop.


Revenue of **\$1,324,764** for the owner, of **\$1,240,295** for the accountant: the gap of **\$84,469** (6.4%) is exactly the amount of the refunds. Nobody made a mistake: there are **two definitions** of "revenue" (gross, or net of returns). The solution is to **name** both ("gross revenue", "revenue net of returns"), to say which one is the reference for which decision, and to write it in the dictionary. The same mechanism explains many other disagreements: is a parcel "late" when it arrives after the promised date, or when it ships after the announced shipping date? Do "orders" include canceled orders?

> ⚠️ **Pitfall.** Never say "your number is the wrong one". Say "our numbers differ; let us find out why". A disagreement treated as a shared problem is settled in an hour; treated as a trial, it lasts for weeks.

### 5.4.5 Professional ethics

Analysts have a quiet power: they choose **what they show**. A few principles, which are not optional.

- **Do not embellish.** The owner hopes that the promotions work; if the data say the opposite, you say so (tactfully: section 5.2.6). Choosing the scale, the period, or the chart to suit the message is professional misconduct, not a detail of style (see chapter 1, on misleading charts).
- **Disclose conflicts of interest.** If you have a personal stake in the result (your bonus depends on sales going up, for example), say so, and have someone review your work.
- **Respect confidentiality.** Data on customers or employees (Volume II, chapter 5) do not leave the framework of the analysis; small groups are not published; employee data call for even more caution (Volume III, chapter 12).
- **Say what you do not know**, and what you did not measure: it is a duty, and it is also what makes you credible.
- **Do not let a wrong number circulate.** If you discover a mistake after the meeting, correct it in writing, even if nobody noticed.

### 5.4.6 Giving and receiving feedback

Useful feedback is about a **specific fact**, not about the person: "the chart on slide 3 mixes amounts before tax and with tax" rather than "you are careless". Giving feedback: describe, explain the effect, suggest. Receiving feedback: listen without defending yourself, rephrase, say thank you, then decide what to do with it. Ask for it: after each presentation, two questions to someone you trust ("what was clear? where did I lose you?") are worth hours of training.

### 5.4.7 Your development, on one page

A development plan fits on one page. Three columns are enough: **technical** (a tool or a method to deepen this quarter), **business** (an area to understand better: logistics, finance), **communication** (a skill to work on: speaking in public, writing a one-pager). For each: a **measurable goal**, a **means** (a course, a project, a mentor), and a **deadline**. Keep a **portfolio**: each project, with the question, the method, the result, and what it changed. Reread this plan every three months.

> ✅ **Key takeaways.** A story in three sentences (situation, complication, resolution); negotiating means choosing together what to give up; a shared glossary and a short feedback loop prevent disagreements; two numbers that disagree almost always have two definitions; never embellish; feedback is about a fact; a development plan fits on one page.

> 📒 **Practice.** Workbook, chapter 5: application 5.7, exercises 5.12 and 5.13.


## Chapter 5 summary

You can now:

- **identify** the roles in a room (decision maker, expert, user, skeptic) and ask the **three questions** that steer a presentation: who decides, what will they do with the answer, how much time do we have;
- **say the same result** to three audiences, **translate jargon** into plain sentences, **handle points, percentages, and "out of 100"** with a basis for comparison;
- **make your material readable**: colors backed up (color blindness), contrast computed, 18 points at least, a title that is a sentence;
- **build ten minutes**: the answer first, three pieces of evidence, an action, a decision requested, next steps;
- **talk about uncertainty** without losing the room (the direction, then the size, set against a threshold);
- **write a recommendation that can be carried out** (who, what, when, how much, how to measure);
- **answer questions and objections**, announce **an unwelcome number**, correct **a mistake discovered during the meeting**, close with a **five-line recap**;
- (optionally) **work back from a vague request to a testable question** with a structured interview, a stakeholder map, and a scoping sheet approved in writing;
- (optionally) **tell a story, negotiate, collaborate**, settle a disagreement over a number with the reconciliation method, stay honest, and keep improving.

The following table sums up the **preparation of a meeting** in five questions that you can copy.

| Question | Your answer for Thursday's meeting |
|---|---|
| **Who decides, and what?** | The owner: whether to repeat the promotions, and with how deep a discount. |
| **Which sentence for each person?** | Owner: \$18,000 of margin lost in three years; logistics: 19% more orders; lender: 99% of simulations negative, 36% needed. |
| **What is my answer in one sentence?** | "As they stand, our promotions have cost us about \$18,000 of margin in three years." |
| **Which three pieces of evidence?** | +19% orders; margin per order down by over a quarter; threshold of 36%. |
| **Which decision am I asking for, and how will we measure it?** | Approve, before November 15, a test of a 10% discount on half of the products; compare the total margin of the two groups. |

The thread running through the chapter fits in one sentence: **what counts is not what you found, but what the other person understood and decided**. One step remains in the volume, putting it all together: the volume project (workbook) combines a dashboard and a presentation for a decision maker.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.7 (one result in three readings, points and percent, contrast and color blindness, an honest recommendation, a timed plan, a scoping sheet, a recap and a disagreement over numbers) and exercises 5.1 to 5.13.
