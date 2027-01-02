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
