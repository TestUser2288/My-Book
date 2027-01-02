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

```python hide
import pandas as pd
orders = pd.read_csv(os.path.join(D, "orders.csv")); lines = pd.read_csv(os.path.join(D, "order_lines.csv"))
ret = pd.read_csv(os.path.join(D, "returns.csv"))
x = lines.merge(orders[["order_id", "order_date"]], on="order_id")
x = x[x["order_date"] >= "2025-01-01"]
gross = x["amount"].sum()
refunded = ret[ret["line_id"].isin(x["line_id"])]["refund_amount"].sum()
assert round(gross) == round(pd.read_csv(os.path.join(D, "budget_actual_2025.csv"))["revenue_actual"].sum())
print(f"2025 gross revenue: ${gross:,.0f} | refunds: ${refunded:,.0f} | revenue net of returns: ${gross - refunded:,.0f}")
```
<!--output-->
```text
2025 gross revenue: $1,324,764 | refunds: $84,469 | revenue net of returns: $1,240,295
```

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
