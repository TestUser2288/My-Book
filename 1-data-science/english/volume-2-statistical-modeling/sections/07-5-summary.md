## Chapter 7 summary

You can now:

- **state** a causal question with **potential outcomes**, distinguish ATE, ATT and ATU, and explain why estimating an effect is a **missing data** problem (the fundamental problem);
- **decompose** an observed difference into a causal effect and **selection bias**, and explain why **randomization** removes the second;
- **analyze a randomized experiment**: balance table, average effect, confidence interval, adjustment for precision;
- **read a causal graph** (DAG): chain, fork, collider; know what to adjust for (common causes) and what **not** to adjust for (mediators, common effects); state the **back-door criterion**;
- **estimate** an effect from observational data with a **propensity score** (matching, IPW, doubly robust estimator), and **check** the overlap and the balance;
- **carry out a difference-in-differences analysis**: calculation by hand, fixed effects regression with clustered standard errors, **event study**, placebo test, and know its pitfalls (non-parallel trends, scale, few clusters, staggered launches);
- **use an instrumental variable**: Wald and 2SLS, validity conditions, interpretation as an **effect for the compliers**, the danger of weak instruments and of a violated exclusion restriction;
- **compare** these methods and **say honestly** what none of them can guarantee: they all replace missing information with an **assumption**.

> 💡 **If you remember only one sentence.** A causal result is always written in the form: "*if* (assumption), *then* (estimated effect, with its uncertainty)". This chapter has taught you to write honest assumptions, and to put them to the test.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.9 (complete analyses with their code) and the twelve solved exercises 7.1 to 7.12.
