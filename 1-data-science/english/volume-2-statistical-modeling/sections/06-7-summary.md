## Chapter 6 summary

You can now:

- **reason like a Bayesian**: posterior $\propto$ likelihood $\times$ prior; use **conjugate distributions** (beta-binomial, gamma-Poisson, normal-normal) to get exact results by simple addition; read and interpret a **credible interval**; make statements such as "*the probability that the offer helps is…*";
- **choose and justify a prior**, measure its influence with a **sensitivity analysis**, and know that it fades away when data are plentiful (Bernstein-von Mises);
- **estimate by simulation** (Monte Carlo): an expectation, a probability, an integral; know the $1/\sqrt n$ rate; produce draws by **inversion** or **rejection**; use **importance sampling** for rare events, with its **ESS**, and **variance reduction techniques**;
- **simulate a non-conjugate posterior** with a Markov chain: **Metropolis-Hastings** (detailed balance, tuning the step, acceptance rate) and **Gibbs** (full conditional distributions), then compute *everything* (odds ratios, effects on probabilities, predictions) with simple averages;
- **check your models**: several dispersed chains, traces, $\widehat R$, ESS; **prior** and **posterior** predictive checks; comparison with the Bayes factor (and its limits: sensitivity to the prior, Lindley's paradox) and with WAIC;
- (optional) **model extremes** with the GEV distribution and excesses over a threshold (GPD), and estimate **return levels** with their uncertainty;
- (optional) **model dependence** with **copulas**, understand the difference between correlation and tail dependence, and why the choice of the copula decides the risk of **simultaneous disasters**.

The two threads running through this chapter are **uncertainty** (which you must quantify and carry through to the decision) and **checking** (a model, a prior or an algorithm is never taken at its word). These two ideas do not stop at Bayesian methods: they guide all the rest of the job.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.14.

The next chapter, which is optional, tackles **causal inference**: how to go from "*two variables vary together*" to "*acting on one will change the other*", and what it takes for that inference to be legitimate. Sections 6.1 and 6.4 (priors, model checking) will be a valuable tool there.
