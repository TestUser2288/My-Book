## Chapter 3 summary

You can now:

- **define** a portfolio loss, a **VaR** (quantile at level $\alpha$, with its horizon and its sign convention) and an **expected shortfall** (average loss beyond the VaR), and **compute** them with the normal distribution ($\mu+\sigma z_\alpha$, proved), from history, by simulation and with changing volatility (EWMA, GARCH);
- **prove** that the VaR is not subadditive (two loans with a 4% default probability) whereas the ES is, and **measure the uncertainty** of a tail figure with the bootstrap;
- **scale** a horizon with the square-root rule, knowing its conditions (independent losses);
- **design** a stress test: sensitivities, historical and hypothetical scenarios, a macroeconomic scenario linked to defaults by a logit model, a rate shock (duration, convexity, full revaluation), a **reverse** stress test, and **explain** why correlations rise in a crisis;
- (optionally) **measure** an operational risk by frequency × severity, recognize the instability of a quantile at 99.9%, **allocate** the risk of a portfolio (Euler contributions), and read a **liquidity cushion**;
- (optionally) **backtest** a VaR (Kupiec, Christoffersen, traffic light), know the low power of these tests, roughly check an ES, and place the backtest within **validation** and **model risk**.

The following table summarizes **what we measured** on the simulated data of this chapter, for the \$100M portfolio:

| Question | Result | What to remember |
|---|---|---|
| One-day VaR at 99% | historical \$2.04M; normal \$1.59M; historical ES \$2.94M | the normal distribution underestimates the tail; the ES is 1.44 times the VaR |
| Exception rate under stress (fixed methods) | historical 10.4%, normal 12.8% | on the day we need the VaR, it is wrong by a factor of ten |
| Diversification | correlation of equities A–B 0.57 (calm), then 0.89 (stress) | it wears away when we need it most |
| Adverse macro scenario | credit loss of \$26.8M against \$6.5M in the baseline | a factor of 4.1 for a recession comparable to the one already observed |
| Reverse stress test | \$25M cushion used up by a growth of −1.1% | barely harsher than the worst recession of the sample (a \$23.0M loss) |
| Operational (➕) | VaR at 99.9% from \$206M to \$365M depending on the seed | a tail with $\xi$ close to 1 makes the extreme unstable |
| Backtest (➕) | only GARCH-Student passes Kupiec (36 exceptions for 30 expected) | still 3.8% of exceptions under stress |

The common thread of the chapter fits in one sentence: **a risk number is a conditional answer**, conditional on a level, a horizon, a method and an estimation period, and it comes with an uncertainty that must stay attached to it. The VaR describes ordinary days, the stress test the days that are not, the backtest checks that the model holds, validation asks whether we can rely on it; **none of these four approaches is enough on its own**.

> 🧭 **In practice: a list of questions to ask of any risk figure.**
> 1. At what level, over what horizon, with what sign convention?
> 2. Computed how (distribution, window, volatility) and over what period: calm, or crisis included?
> 3. With what uncertainty (interval, range between two methods)?
> 4. What does a stress scenario say about it, including a reverse one?
> 5. Does the backtest have enough power to say that it is good?
> 6. Who validated the model, with what limits of use?

> ⚠️ **An honest reminder.** The data of this chapter are **simulated**: the simulator knows the market regime, the macro-default relation and the loss distributions, which allowed us to judge the methods; in reality, this truth is never available. The macro model of 3.2 is stable by construction, the regulatory thresholds quoted (traffic light zones, ES level) are to be checked in the texts in force, and nothing here is financial or regulatory advice.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8 (VaR and ES of the portfolio, EWMA and filtered GARCH, simulation and Student distribution, uncertainty by bootstrap, macro stress, rate shock, aggregate operational loss, complete backtest) and exercises 3.1 to 3.12.

Chapter 4 changes the point of view: these risk measures are no longer only management tools, they are **imposed** by regulatory frameworks (Basel for banks, Solvency for insurers). We will see how these texts turn a PD, an LGD or a VaR into a **capital requirement**, and what these conventions are worth.
