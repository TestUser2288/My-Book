## Chapter 3 summary

The chapter started from two questions asked by the owner ("how many orders in January?", "which customers will probably never come back?") and built, for each of them, a simple model, judged honestly, and tied to a decision.

| Section | What you should take away |
|----------------|------------------------------------------------------------|
| **3.1 What predictive analytics brings** | There are four kinds of questions (describe, diagnose, **predict**, prescribe). **Predicting, explaining, deciding** are three separate uses. The **value** of a forecast is the decision it changes, **in dollars**; the decision is made with its **range**. Use only what is **known on the date of the forecast**, and beat a **seasonal naive baseline**. |
| **3.2 Simple predictive models** | **Case A**: baselines (naive, seasonal, seasonal × growth, Holt-Winters), then a **Poisson** regression that knows the calendar; evaluation by **rolling origin** (MAE, MAPE, bias, at several horizons); a forecast of January 2026 with a range and two scenarios. **Case B**: a **dated target**, features from **the past** that are **stable**, a split **by time**, logistic regression and decision tree; **AUC, calibration, gain**; **data leakage** (+7 points of AUC for nothing); choosing whom to contact **according to the costs** and **consent**, without confusing "who will buy again" with "who will buy again because of the message". |
| **3.3 When to hand over** | Six signs for handing over, three against; an **honest test** (simple model against boosting, with an interval); the **handover file**; **drift** (the AUC holds, the probabilities come loose with the season); monitoring at two speeds; **model risk**, **four-eyes validation**, the **audit by group**. |
| **3.4 ➕ AutoML and no-code** | AutoML automates the **tuning**, not the framing or the evaluation. A **mini-AutoML** in about ten lines; the leaders of the ranking are **tied**; **the more you try, the more the winner is flattered**; sealed test, temporal validation, one-standard-deviation rule; eight questions to ask of a tool. |

## Five ideas to keep

> 💡 **The five ideas.**
> 1. **The decision first.** A forecast is judged by what it changes, in dollars, with its range.
> 2. **Know only the past.** Features computed at the cutoff date, a split by time, the hunt for leaks: this is the discipline that makes a prediction credible.
> 3. **Always a baseline.** A model is worth only what it gains over a simple rule, with its uncertainty.
> 4. **Predicting is not deciding.** A score says who will buy again, not who will buy again because of a message: only an experiment measures the effect.
> 5. **A model is monitored.** It has an owner, a file, drift indicators; and when it touches people, their consent and a look at the results by group.

## On to chapter 4

Chapter 4 meets these ideas again in two industries that live by predicting risk, **insurance** and **lending**: claims to reserve for, loans to track, alerts to trigger. The same reflexes (dated target, baseline, split by time, calibration, monitoring, four-eyes validation) are **mandatory** there, rather than merely recommended.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8, exercises 3.1 to 3.12.
