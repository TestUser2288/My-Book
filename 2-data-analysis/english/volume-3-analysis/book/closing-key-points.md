# Key Points

> "An analysis is not finished when you have a result, but when you know what it allows you to conclude."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (answer the question "do our promotions make us money?" from end to end) and a forty-question **self-assessment** are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: seven steps, from exploration to a recommendation backed by numbers, a variant on an email test, then forty questions with solutions.

## The key points, chapter by chapter

Each row sums up one chapter; the symbol ⊕ marks the supplementary chapters.

| Chapter | What you should take away |
|--------------|------------------------------------------------------|
| **1. Exploration** | Look before you model: each variable alone (distribution, skewness: **median** rather than mean), then in twos and threes (scatter plots, groups, crosstabs). **Simpson's paradox** exists in real data: compare within the same period. An **anomaly** is not the same thing as an **error** or an **event**; a global rule mistakes the season for an anomaly, a **local baseline** does not. ➕ A reusable checklist. |
| **2. Tests, A/B, correlation** | The **p-value** is neither the probability that the hypothesis is true nor the size of the effect; prefer the **confidence interval**. An A/B test is designed **beforehand**: random assignment, metric, duration; check the **sample ratio** first, and be wary of subgroups, multiple comparisons, and early stopping (27% false positives if you look every day). A correlation is not a cause: the season explains most of the one between advertising and orders. ➕ **Power**: detecting an effect of 0.4 points takes tens of thousands of people. |
| **3. Regression** | "All else being equal": multiple regression **separates** the effects that a raw comparison confuses; the logarithm gives effects in **percent**. Diagnose (residuals, autocorrelation, collinearity) and tell **explaining** from **predicting**. For a non-specialist, a coefficient becomes one sentence with its interval, never a "cause". ➕ Logistic regression: **odds ratios**, a decision threshold that depends on the costs. |
| **4. Segmentation and cohorts** | A segment is useful if you act **differently** on it; start with business rules, which are readable and stable; k-means needs standardized variables and has to be validated (stability, behavior). Read a **cohort** at **equal age**; observation is **right-censored**, and small counts mislead. ➕ RFM, customer lifetime value (a range, not a number), churn, funnels. |
| **5. Time series** | Trend, **season**, residual; compare with the **same month last year**; seasonal indexes can be calculated by hand. Judge a forecast **out of sample** against the **seasonal naive baseline**, with an interval, and remember that there is a floor of randomness that no model gets below. ➕ Regression with dummy variables, seasonal ARIMA, scenarios, stock and staffing. |
| **6. KPIs** | A good KPI informs **one decision**, has a **written definition**, and is calculated **only once**. The **metric tree** (sessions × conversion × order value) locates a gap. A target needs a baseline; **noise or signal?** is judged by variability (control charts). A KPI that becomes a target gets distorted (**Goodhart's law**). |
| **➕ 7. Variances and causes** | Budget versus actual: break the variance down into **volume, price, mix** (the effects add up to the variance); work back to the causes with **testable hypotheses**, and write "likely cause" when you have not proved it. |
| **➕ 8. Pareto, ABC, benchmarking** | The 80/20 rule is an order of magnitude (here, 51%); ABC analysis helps you manage each class differently; a gap with the industry is first of all a **question of definition**. |
| **➕ 9. Financial analysis** | Income statement and balance sheet (consistent with the database), ratios, **break-even point**: each extra dollar of revenue brings in only a fraction of a dollar of operating income. |
| **➕ 10. Marketing and web** | Conversion by **source** (the mix changes the overall conversion), **CAC**, **ROAS**, and margin: a ROAS below the break-even level loses money; a web analytics tool sees only part of the orders (consent). |
| **➕ 11. Operations** | Lead times and delays by **percentile** and by carrier, safety stock and reorder point, supplier **reliability** with intervals. |
| **➕ 12. HR** | Turnover and absenteeism with wide intervals, **raw and adjusted pay gap** handled with care, predicting departures and **not monitoring** individuals. |
| **➕ 13. Sensitivity and scenarios** | A simple calibrated model, a **tornado chart**, a **Monte Carlo** simulation (median, interval, probability of a loss), **scenarios**, and a **tipping point**: you compare options under uncertainty. |
| **Project (workbook)** | Rephrase ("making money" is not "selling more") → explore → regression with controls (+19% orders) → **margin** counterfactual (a loss) → uncertainty → **tipping point** (+36% needed) → measurement plan → recommendation and limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **The question before the method.** "Making money" is not "selling more": rephrase it as a testable question before you calculate anything.
> 2. **Like with like.** Season, day, trend, channel: almost every error comes from comparing things that are not comparable.
> 3. **A number without an interval is a number without humility.** Write an estimate with its uncertainty; a test that is not significant does not prove that there is no effect.
> 4. **The counterfactual cannot be observed.** When you cannot experiment, you estimate it and you say so; when you can, you experiment.
> 5. **A metric is defined, calculated once, and read with its noise.** Without a definition, two people give two numbers; without the noise, you react to chance.
> 6. **Deciding also means knowing the threshold.** The tipping point, the pessimistic scenario, and the probability of a loss serve a decision better than an average does.

## What now?

You can now **explore, test, model, segment, forecast, measure, and simulate**, and above all say **what can be concluded**. **Volume IV** is devoted to **visualization and communication**: choosing a chart, building a dashboard, telling the story of an analysis, and presenting it. To practice until then, redo the project with the summer sales only, or with Black Friday.

> ✅ **Key takeaways, quite simply.** A good analyst does not deliver a result: they deliver a **conditional answer** ("here is what the data show, here is the uncertainty, here is what it would take to settle the question").
