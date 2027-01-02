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

```python hide
assert round(F["e"] * 100) == 19 and round(F["e_low"] * 100) == 14 and round(F["e_high"] * 100) == 25
assert round(F["mo_np"], 1) == 32.1 and round(F["mo_p"], 1) == 23.6
assert round(-F["incr"], -2) == 17900 and round(F["threshold"] * 100) == 36
assert round((SIM > 0).mean() * 100) == 1 and round((SIM < 0).mean() * 100) == 99
print("numbers of the three sentences checked")
```
<!--output-->
```text
numbers of the three sentences checked
```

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

```python hide
assert round(F["conv"]["email"] * 100, 1) == 8.7 and round(F["conv"]["social"] * 100, 1) == 2.2
assert round((F["conv"]["email"] - F["conv"]["social"]) * 100, 1) == 6.5 and round(F["conv"]["email"] / F["conv"]["social"]) == 4
assert round(F["conv_overall"] * 100, 2) == 4.78 and round(F["conv_overall"] * 1000) == 48 and round(1 / F["conv_overall"]) == 21
assert round(F["late"] * 100, 1) == 26.6 and round(1 / F["late"]) == 4
assert round(F["late_dec"] * 100, 1) == 55.5 and round(F["late_not_dec"] * 100, 1) == 21.6
print("points, per thousand, and bases: checked")
```
<!--output-->
```text
points, per thousand, and bases: checked
```

### 5.1.6 Making your material readable: color blindness, contrast, projection

A result that people cannot **see** is a result they will not remember. Three practical constraints.

**Color blindness.** Up to about one man in twelve, depending on the population (and far fewer women), confuses certain colors, above all red and green, but also, depending on the case, orange, red, and olive green. This is how the book's palette behaves for three forms of color blindness.

![The five colors of the book's palette as seen with normal vision, then with protanopia, deuteranopia, and tritanopia (simulation). Diagram computed with matplotlib.](figures/ch05-color-blindness.png)

You can see that orange, red, and aqua move closer together in the first two forms: if your chart tells series apart by these colors alone, part of the room cannot tell them apart. **Remedy**: back up the color with a **direct label** (the name of the series written at the end of the line), a **shape**, or a **pattern**.

**Contrast.** Light text on a light background is hard to read, especially when projected. The **contrast ratio** between two colors (from 1 to 21) can be computed; the usual accessibility guidelines (WCAG 2.2, level AA) ask for at least 4.5 for body text, and 3 for large text (18 points, or 14 points in bold) and for graphical elements. For the book's palette on a white background:

```python hide-code
print(O.contrast_table().to_string(index=False))
```
<!--output-->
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
