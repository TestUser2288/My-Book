## Chapter 4 summary

```python hide
fc, cb = O.compare_reserves(d)
cc_ = O.cohort_curves(d)
n_, p_ = O.transition_matrix(d)
h_ = O.default_probability(n_)
ev_ = O.evaluate_topk(te)
print(round(by_year.loc[2021, "reported_lr"] * 100), round(by_year.loc[2025, "reported_lr"] * 100), np.round(fc, 2), (cb["cl_gap"] * 100).round(1).to_dict())
assert round(by_year.loc[2021, "reported_lr"] * 100) == 60 and round(by_year.loc[2025, "reported_lr"] * 100) == 82
assert np.round(fc, 2).tolist() == [2.22, 1.2, 1.1, 1.07] and round(cb.loc[2022, "cl_gap"] * 100, 1) == 5.1 and round(cb.loc[2025, "cl_gap"] * 100, 1) == -6.9
assert round(cc_.loc[18, "2024 H1"] * 100, 1) == 11.4 and round(h_.loc["0", 6] * 100, 1) == 1.6 and round(h_.loc["30-59", 6] * 100, 1) == 41.6
assert round(ev_.loc[100, "precision"] * 100) == 88 and round(ev_.loc[100, "recall"] * 100) == 54
```
<!--output-->
```text
60 82 [2.22 1.2  1.1  1.07] {2021: 0.0, 2022: 5.1, 2023: 0.2, 2024: -1.7, 2025: -6.9}
```

You can now:

- **measure an insurance portfolio**: exposure in policy-years, frequency, average cost, pure premium, **loss ratio**, and **combined ratio** (loss ratio + expenses), and **explain why the latest year is incomplete** (late reporting and late payments);
- **build a development triangle**, compute **factors** and an **ultimate** with the **chain ladder** method, and **judge the estimate against the truth** (from +5.1% for 2022 to −6.9% for 2025), knowing that a tail factor based on a single year is fragile;
- **be wary of large claims**: 1% of the claims carry 28.6% of the cost, and a segment's loss ratio without an interval can wrongly name "the worst zone" (85% raw, 65% capped);
- **read the mix and the profitability by segment** (drivers under 25: frequency ×4.4, loss ratio of 102%, combined ratio of 130%) and **monitor a loan portfolio** by delinquency buckets, nonperforming loans, and coverage ratio, while looking at **the denominator**;
- **compare origination cohorts at equal age** (the 2024 H1 vintage at 11.4% default at 18 months against 7.6% to 8.3%), **build a transition matrix** and derive default probabilities over a horizon, **measure concentration** (HHI), and **spot a sector drift** (Commerce and Restaurants, from 5.5 to 8.5 defaults per year per 100 loans);
- **produce a reliable report**: one indicator, one definition, one owner; a **reconciliation** with accounting (a gap of \$79,620 explained by six adjustments); checks **tested by injecting errors**; a four-eyes review, a log, and a fingerprint;
- ➕ **explain** frequency with a **Poisson GLM with exposure** (2.84 times as many claims for drivers under 25, for the same characteristics), recognize that severity is **not** explained with these data, and **quantify inadequate rates** (+42% for drivers under 25);
- ➕ **build an early warning without the future** (trained on 2023, tested on 2024-2025), evaluate it **against the committee's workload** (88% precision and 54% recall for a hundred files a month, against 61% and 25% for the "30 days past due" rule), measure its **lead time** (4 months) and its **ceiling** (29% of defaults are sudden, hence a recall of about 70% at best);
- ➕ **justify a gap** by separating the fact, the established cause, the likely cause, and the follow-up.

The following table sums up what we measured in this chapter.

| Question | Result |
|--------------------------------------|----------------------------------------------|
| Reported loss ratio in 2021 and 2025 | 60% then 82% (2025 combined ratio above 100%, even once completed: loss ratio of 77% to 83%) |
| Development factors of the payments | 2.22; 1.20; 1.10; 1.07 (32% of the final cost is paid in the first year) |
| Gap between the chain ladder and the truth | +5.1% (2022), +0.2% (2023), −1.7% (2024), −6.9% (2025) |
| Share of the 1% most expensive claims | 28.6% of the total cost |
| Loss ratio of zone A, raw then capped at \$50,000 | 85% then 65% (raw interval from 70% to 102%) |
| Drivers under 25: frequency, loss ratio, combined ratio | ×4.4; 102%; 130% (required rate increase: 42%) |
| Poisson GLM: under 25 against 40-59 | 2.84 (from 2.56 to 3.16) |
| Nonperforming loan ratio | 3.9% (Dec. 2024), 5.4% (June 2025) |
| Cumulative default at 18 months, 2024 H1 vintage against the others | 11.4% against 7.6% to 8.3% |
| Probability of default within 6 months, by bucket | 1.6% (current), 4.5% (1-29 days), 41.6% (30-59 days) |
| Commerce and Restaurants, defaults per year per 100 loans | 5.5 then 8.5 (p = 0.03) |
| Early warning, 100 files a month | precision 88%, recall 54%, median lead time 4 months (recall of 69% with 400 files) |
| Reconciliation of 2024 premium | gap of \$79,620 (0.91%), explained |

The thread running through the chapter fits in one sentence: **we do not know yet the cost of what we have already sold, and the analyst's job is to estimate it honestly, to monitor it, and to say what we do not know**. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **Compare equal periods, at equal age.** Never put a complete year next to an incomplete one, or a twenty-four-month cohort next to a six-month one.
> 2. **Give an interval and a count.** A segment ratio, a reserve, a default rate without an interval are numbers without humility.
> 3. **Check, test the checks, keep a record.** A report is not reliable because it looks right, but because it reconciles with another source, its checks can fail, and it can be redone identically.

> ⚠️ **An honest reminder.** Everything is **simulated**, and the "truths" (final costs, default months, sudden defaults, the looser vintage, the sector shock) are known only because we wrote the simulator. Several numbers rest on **simplifying assumptions** that we have stated: a loan in default stays "nonperforming" for twelve months, the provision rates are **fictional**, expenses are a uniform 28%, no loan 60 to 89 days past due ever recovers, and the loan portfolio runs off after June 2025. No calculation in this chapter is a regulatory calculation: official rules and formats are not reproduced.

Chapter 5, a supplementary chapter, deals with a tool that many analysts have already tried: **large language models** (LLMs). We will see what they can do for an analysis (write a SQL query, draft a comment, make up test data) and, above all, **how to check** what they produce, with the same spirit of verification as in this chapter.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.7 (frequency and combined ratio, a triangle by hand, cohorts at equal age, transition matrix, reconciliation, GLM and rating plan, alert threshold) and exercises 4.1 to 4.12.
