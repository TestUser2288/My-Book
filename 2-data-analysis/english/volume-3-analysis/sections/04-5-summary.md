## Chapter 4 summary

You can now:

- **tell apart** a segmentation ("who are they?", a snapshot on one date) and a cohort analysis ("what becomes of them?", a film), and choose the tool that fits the owner's question;
- **build** segments **from business rules** (readable, stable), then **with k-means**: variables chosen, transformed, and **standardized**, one iteration computed by hand, k chosen with the elbow, the silhouette, and your capacity to act, segments **named** to suggest the action;
- **put** a segmentation **to the test**: **stability** (resampling), **predictive power** on an outside criterion (the following half-year), and know that it **ages** (22.5% of customers change segment in six months);
- **build** an honest cohort matrix (only customers whose entry is known), **read** it in three directions (rows, columns, diagonals), **separate age, period, and cohort**, and avoid the pitfalls of **small counts** and **cut-off observation**;
- **measure** retention in number of customers, in revenue, and cumulatively, and compare new customers **with equal observation time** and between groups made up in the same way;
- (optionally) **score** customers with **RFM** and check the segments; estimate a **customer lifetime value** with the formula and with cohorts, stating the denominator, horizon, margin, and discounting; talk about **churn** as a probability that depends on the customer's silence and rhythm;
- (optionally) **read a funnel** (through counts, step rates, and comparisons) and **present** a cohort table (observed rectangle, sizes, averages, and three parts of text: the fact, the reading, the limit).

The following table sums up **what we measured** on the shop's data, with the built-in truth when it is known.

| Question | Measured result | What to remember |
|---|---|---|
| Regular customers (rule: ≥ 3 orders in 12 months) | 29% of customers, 74% of the year's revenue | the stakes are concentrated |
| K-means segmentation | 4 segments, silhouette 0.276; stability 0.91 to 0.99 | useful groups, but not separate islands |
| Prediction for the following half-year | 83% of steady buyers order again, 44 to 49% for the others | the segmentation predicts an outside criterion |
| "Deal hunters" label | 15.9% of their orders in the second half with a code, against 12.5 to 14.1% elsewhere | a name must be tested: it was a small-numbers effect |
| Segmenting without standardizing | agreement of only 0.35 with the correct version | the scale of the variables decides the result |
| Cohort retention | 36% of customers active per quarter, with no erosion with age | built-in truth: no disengagement |
| Period effect | 41–43% every fourth quarter, 32–34% otherwise (2024 and 2025) | the season, not a cohort effect |
| Right-hand column of the matrix (age 11) | 44%, but a single cohort, observed in Q4 | never read columns with a single cohort |
| Monthly cohorts | 42 to 66 customers; interval from 9% to 28% for a rate of 16% | group rather than read noise |
| New customers who come back within 180 days | 70% (2023), 62% (2024), 56% (2025); but 70, 69, and 68% among those who buy in the year they sign up | the fall came from the makeup of the groups |
| RFM | champions: 25% of customers, 55% of revenue, 90% order again; "at risk": 78% | the two ends are ordered as announced, the name "at risk" is misleading |
| Customer lifetime value | \$578 (without discounting) or \$437 (8%) per active customer; about \$69 of margin in the first year per registered customer | the denominator changes everything |
| Churn | 18.7% silent over one year; 36% back within six months after more than a year of silence | silence is not a departure |
| Website funnel | conversion 4.8%; email 8.7%, social media 2.2%; no gap by device | the source matters, the device does not |

The thread running through the chapter fits in one sentence: **a group is useful only if it changes a decision, and a table of groups is honest only if you say what it rests on**. A segmentation without a check is a pretty picture; a cohort matrix without sizes is a rumor; a retention figure without equal observation time is an artifact.

> ⚠️ **An honest reminder.** The customers, their orders, and their sessions are **simulated**. In particular, customer behavior does not change with age in these data (no disengagement was built in): do not look for a shop's "true" retention rate in these numbers. It is the **methods**, and their pitfalls, that apply to real data.

Chapter 5 moves from a view by customer to a view by **period**: **time series**, that is, how sales change over time, their trend and their seasonality, which we have already come across (the fourth-quarter effect) without measuring them.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 (rules and k-means, stability, cohorts, RFM, customer lifetime value, repurchase, funnel) and exercises 4.1 to 4.12.
