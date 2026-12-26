# Chapter 7: ➕ Causal Inference

> "The data tell you what *goes along with* what. To know what *causes* what, you also need an idea of how the data were made."

> 🧭 **Optional chapter.** This whole chapter is optional: chapters 1 to 6 can be read and understood without it. But if you keep only one "on the job" chapter from this volume, it may well be this one: it is what turns a correct statistical model into a **correct decision**.

Throughout the previous chapters, we asked questions about **prediction** and **association**: "do customers who come from social media spend less?", "how are age and repurchase related?". Linear and generalized linear models answer them very well. But the question the owner is really asking, most of the time, is of another kind:

- "If I send a customer a welcome offer, **will it make them** more likely to buy again?"
- "If I launch an advertising campaign in a given city, **will it increase** orders?"
- "If my customers follow the shop's account on social media, **do they spend more because of it**, or is it simply that my best customers are the ones who follow me?"

These are **causal** questions: they are about what would happen if we **acted**. And the most important lesson of this chapter is this: **no model, however sophisticated, answers a causal question from the data alone. You have to add assumptions about how those data were produced**. The chapter teaches you to state these assumptions (with graphs), to justify them (with randomization, when you can) and to put them to work (when you cannot).

## The path of this chapter

- **7.1 Thinking in causes**: potential outcomes (the "fundamental problem"), why **randomization** solves everything, a real experiment on the welcome offer, then **causal graphs** (DAGs) and their three basic structures (fork, chain, collider), Simpson's paradox, and the back-door criterion.
- **7.2 Propensity scores**: when we cannot randomize but we do observe the reasons behind the choice: matching, weighting, the doubly robust estimator.
- **7.3 Difference-in-differences**: a campaign launched in some cities only; comparing the change in the treated cities with the change in the control cities.
- **7.4 Instrumental variables**: when the confounding is **not observed**, a random "nudge" can save the analysis; with an honest overview of the limits of all these methods.
- **The workbook**: each section ends with a `📒` pointer to applications and solved exercises, gathered in the volume's *Workbook of exercises and applications*.

> 🧭 **How to work with this chapter.** It relies on a very particular device: **we simulate the data ourselves**. The great advantage is that we know the **true** value of every effect, so we can check honestly whether each method recovers it. In real life this will never be the case: that is precisely why causal reasoning is hard. For each method, we will therefore start by pretending that we do not know the truth, and then we will **reveal** it. Keep in mind that this simulation is a magnifying glass for learning, not a guarantee: a method that recovers the truth in a clean simulation is not infallible on real data.

> 📦 **The data of this chapter.**
>
> - `data/customers.csv` (2,000 customers, presented in the introduction to the volume): it contains the variable `welcome_offer`, **assigned at random**. This is a genuine randomized experiment (section 7.1.4).
> - `data/ch07-observational.csv` (4,000 customers): a **non-randomized** version of the same story, in which the owner chose who would receive the offer (sections 7.1.3, 7.1.9 and 7.2). The file `ch07-observational-truth.csv` contains the "potential outcomes" that nobody can observe in practice; we will open it only to check our answers.
> - `data/ch07-city-panel.csv`: 20 cities followed for 24 months around an advertising campaign (section 7.3).
> - `data/ch07-iv.csv` (5,000 customers): a study of the link between following the shop's social media account and spending (section 7.4).
>
> The `ch07-*` files are produced by `build/sim_ch07.py` (fixed seeds). The complete analyses, with their code, are in the workbook (applications 7.1 to 7.9); this chapter gives their results and the reasoning.

> 💡 **A notation convention.** Throughout the chapter, $T$ denotes the **treatment** (what we decide: 1 = offer received, 0 = no offer), $Y$ the **observed outcome** (what we measure: spend, repurchase…) and $X$ the **covariates** (what we know about the customer before the treatment: age, channel, engagement…). In Volume I, sections 3.3 to 3.5 (confidence intervals, tests, multiple testing) are the statistical prerequisites; chapter 2 of this volume (section 2.2, logistic regression) is used for propensity scores.
