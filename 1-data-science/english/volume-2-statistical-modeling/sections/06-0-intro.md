# Chapter 6: Bayesian Statistics and Simulation

> "All knowledge is a belief that we have promised to revise in the light of the facts."

In volume I, we measured uncertainty with **confidence intervals** and **p-values**. This way of working, called *frequentist*, answers the question: "*if I repeated my study thousands of times, how often would my method make this or that error?*" It is a rigorous answer… but it is not the one the owner is waiting for. The owner asks instead: "*given what I have observed, what is the probability that the welcome offer works?*" That is a **probability about the parameter itself**.

**Bayesian** statistics answers this question directly, by applying Bayes' theorem (volume I, section 2.1) no longer to events, but to **unknown parameters**. It adds an ingredient that frequentism refuses: **what we know before looking at the data** (the *prior* distribution). In return, it often requires integrals that nobody can compute by hand. This is where **simulation** (Monte Carlo, MCMC) comes in, and it has become the central tool of modern modeling, Bayesian or not.

## The path through this chapter

- **6.1 Bayesian inference and priors**: Bayes' theorem for a parameter, examples worked by hand, conjugate distributions, the choice of the prior, the predictive distribution.
- **6.2 Monte Carlo methods**: estimate an expected value or a probability by **simulating**, convergence at rate $1/\sqrt n$, importance sampling, variance reduction.
- **6.3 MCMC**: when we cannot simulate directly, we build a **Markov chain** whose limiting distribution is the one we want. Metropolis-Hastings and Gibbs, whose cores fit in a few lines of NumPy.
- **6.4 Checking Bayesian models**: find out whether the chain has converged, whether the model is plausible, and how to compare two models.
- ➕ **Going further**: **extreme value** theory (6.5) and **copulas** (6.6), which model rare events and dependence.

> 🧭 **How to read this chapter.** Sections 6.1 and 6.2 are almost independent of each other (only 6.2.3 reuses the result of 6.1.4) and each reads well in one sitting. Section 6.3 assumes 6.1 (for the meaning of the *posterior* distribution) and 6.2 (for the meaning of "simulated sample"). Section 6.4 assumes 6.3. The ➕ sections 6.5 and 6.6 only require chapter 2 of volume I (and, for simulation by inversion, section 6.2.4); they can be read on their own.

> 📦 **The data we use.** Mainly `data/customers.csv` (2,000 customers of the shop, simulated; see the introduction to this volume). We are interested above all in `repurchase_12m` (did the customer order again within 12 months?), `welcome_offer` (an offer given **at random** to half of the customers), `acquisition_channel` and `orders_per_year`. Since the data are **simulated**, we will know the true value of several parameters at the end: a good opportunity to check that the method recovers them.

> ⚠️ **Honesty about the tools.** The professional Bayesian libraries (PyMC, Stan) **are not installed** in the environment used to produce this book. Their code is shown in section 6.3.7, marked "not run". All the algorithms whose results we report are **written by hand in NumPy**: it is also the best way to understand what these libraries do for you.

> 📒 **The code and the exercises.** In this book, code appears only when the algorithm is the subject (the Metropolis walk, the Gibbs sampler, the log-posterior). Yet all the simulations, all the charts and all the figures quoted are produced by code that was actually run, with fixed seeds. The **Exercises and Applications Workbook** (chapter 6) gives this code step by step, with six guided applications and fourteen solved exercises. Since the seeds are fixed, you will find the same numbers, apart from very small variations between library versions.
