# Chapter 8: ➕ Design of Experiments

> "To consult the statistician after an experiment is finished is often merely to ask him to conduct a *post mortem* examination. He can perhaps say what the experiment died of."
> (R. A. Fisher)

> 🧭 **Supplementary chapter.** This chapter is **entirely optional**: the rest of the volume does not depend on it. It is for readers who do not just *analyze* data that already exist, but want to **produce** them: test a window display, a type of packaging, a price, a kiln setting. It extends the A/B test of volume I (section 3.4.5) to several factors at once, and it sheds light, by another route, on the question of causality discussed in chapter 7.

So far, the data fell from the sky: a customer file, a series of sales. But when we can **choose** what we measure, the way we measure it decides what we will be able to conclude. No amount of mathematics can rescue a badly designed experiment; a well-designed one can make do with very simple mathematics. That is the whole art of this chapter.

## The path through this chapter

- **8.1 The principles of a good design**: randomization, replication, blocking, and why changing **only one factor at a time** is a good idea that turns out to be bad.
- **8.2 Analysis of variance (ANOVA)**: compare several groups at once, prove the decomposition of the variance, check the assumptions, compare the groups two by two without cheating, use **blocks**, study **two factors** and their **interaction**, compute the **power**.
- **8.3 Factorial designs**: test $k$ factors simultaneously with $2^k$ runs, compute the effects **by hand**, spot the effects that matter on a half-normal plot.
- **8.4 Fractional designs and response surfaces**: do **fewer runs** by accepting that some effects will be confounded, then **search for the optimum** of a setting with a quadratic model; as an option, optimal designs.
- **8.5 Chapter summary.**

> 📒 **How to work with this chapter.** Every section follows the same thread: a small table **you can compute by hand**, the theory that explains it, then the results on simulated data. Do the hand calculation *before* reading the result: it is the best way to understand what the computer does. To practice, the **workbook** (chapter 8) contains the **guided applications**, with all the code (simulations, ANOVA, factorial designs, response surfaces), and the **solved exercises**. The book shows only what the reasoning needs; every number quoted is nevertheless computed by a program and reproducible.

> 📦 **The data of this chapter.** The data are **simulated** (fixed seeds, script `build/data_ch08.py`) and saved in `data/ch08-*.csv`. They tell the story of the owner's experiments: four window display layouts, three types of packaging, a "gift packaging × promotion × reminder channel" test ($2^3$ then $2^4$ designs), and a kiln setting for the shop's ceramics. Because they are simulated, **we know the truth**: at the end of each study, we will reveal it to see whether the method found it.
