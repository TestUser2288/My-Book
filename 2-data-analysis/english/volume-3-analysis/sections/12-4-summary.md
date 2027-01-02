## Chapter 12 summary

You can now:

- **count** turnover, relate it to headcount, attach an **exact Poisson interval** to it, and resist the temptation to comment on variations that are just noise;
- **separate** resignations from other departures, **compute** an absenteeism rate, and **estimate** length of stay with a **survival curve** that takes into account the people who are still there;
- **measure** a raw and then an adjusted pay gap (regression of log salary, errors grouped by person), **read** a compa-ratio, and **say** what an adjusted gap means and does not mean;
- **protect** people: written definitions, intervals communicated, groups of fewer than five people hidden;
- **fit** a departure model, **measure** its performance by cross-validation, **put a figure** on the missing power by simulation, and **ask** the ethical questions before using a score on people.

The following table sums up what we **measured** on the shop's data.

| Question | Measurement |
|-----|---------|
| Annual turnover | 8.2% (5.0% to 12.6%); from 4.0% in 2023 to 10.6% in 2021, all intervals overlapping |
| Resignations | 14 departures out of 20 (70%) |
| Absenteeism | 8.2 days a year (a rate of 3.7%); about 0.47 more days per monthly overtime hour |
| Length of stay | 90% stay one year, 53% five years (35% to 68%) |
| Pay gap between women and men | raw 2.9% in 2025, 3.9% over five years; adjusted 3.8% (3.0% to 4.5%) over five years; always to the disadvantage of women |
| Departure model | cross-validated AUC of 0.53 (0.30 to 0.73 depending on the split): cannot be told apart from chance |
| Power | the effect of overtime is detected in 18 draws out of 100 |

The thread running through the chapter fits in one sentence: **in HR, headcounts are small, the stakes are high, and caution is an analyst's skill**. A wide interval is not a weakness of the analysis, it is its message; an adjusted gap is not a verdict; an individual score is not a decision.

> 🧭 **In practice: before publishing an HR figure.**
> 1. What is the **number of events** behind this rate, and what is its **interval**?
> 2. Does the **group** have at least five people?
> 3. Is the **definition** (headcount, departure, salary) written down and the same from one year to the next?
> 4. Do we say what we **did not control for**?
> 5. Could a reader **recognize someone** in the table?
> 6. Who **decides**, and on what basis, in place of the analyst?

Chapter 13 closes the volume with another kind of question, turned toward the future: *what would happen if…?* Sensitivity analysis, simulations, and scenarios.

> 📒 **Practice.** Workbook, chapter 12: applications 12.1 to 12.5 (turnover and intervals, absenteeism, survival, adjusted gap, power of a departure model) and exercises 12.1 to 12.9.
