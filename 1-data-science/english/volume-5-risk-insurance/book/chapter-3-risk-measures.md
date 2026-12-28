# Chapter 3: Risk Measures and Stress Tests

> "A risk figure is an answer to a question. Before reading it, you have to find the question."

The first two chapters put numbers on *individual* risks: the probability that a borrower does not repay, the claims cost of an insurance contract. But neither the bank nor the mutual insurer lives contract by contract. They live **as a portfolio**, with thousands of risks that offset each other one day and add up the next, and it is the **loss of the whole portfolio** that decides whether they stay solvent. This chapter teaches you to summarize that loss in a few numbers, to compute them in several ways, to **put them to the test** with extreme scenarios, and then to check that they hold up against reality.

One sentence runs through the chapter: **a risk number only has meaning with its definition, its horizon, its confidence level… and its uncertainty**. The one-day *value at risk* (VaR) at 99% and the ten-day VaR at 99% do not answer the same question; the VaR and the average loss beyond the VaR (the *expected shortfall*) do not say the same thing about the tail of the distribution; a model calibrated on a calm period goes wrong precisely when the period stops being calm. We will see this on simulated data whose truth we know: so we will be able to do what real life almost never allows, **judge each method against what really happened**.

## The path of this chapter

- **3.1 VaR and expected shortfall.** Define a loss, a quantile, a horizon. Compute the VaR with the normal distribution (the formula is proved), from history, by simulation, and with a model of changing volatility (EWMA, GARCH). Understand expected shortfall, prove why the VaR is not a *coherent* measure, and measure the uncertainty of a tail figure.
- **3.2 Stress tests and scenarios.** Answer the question "what if?": sensitivities, historical and hypothetical scenarios, a *macroeconomic* scenario linked to credit defaults by a statistical model, an interest rate shock, a *reverse* stress test, and why correlations rise when everything goes wrong.
- **➕ 3.3 Operational, market, and liquidity risk.** The loss distribution approach (frequency × severity) applied to operational incidents, the risk contributions of a market portfolio, and a first look at liquidity.
- **➕ 3.4 Backtesting and model validation.** The Kupiec and Christoffersen tests, the "traffic light", checking the expected shortfall, and the independent validation of a model, with a risk of its own: **model risk**.
- **Chapter summary**, then, in the **workbook**, eight applications and twelve exercises with solutions.

This chapter builds on Volume II (logistic regression, section 2.2; GARCH models, section 4.4; extreme values, section 6.5) and on Volume III (validation, chapter 1; metrics and calibration, chapter 5). It prepares chapter 4: the Basel and Solvency regulatory frameworks *require* risk measures, and we will know what they are worth.

## The chapter's data

> 📦 **Data (simulated, fixed seeds).** Four datasets, all made by `build/risk_data5.py`, which therefore knows the truth.
> - `market_returns.csv`: 4,000 business days of daily returns for five assets (two equity baskets, bonds, listed real estate, commodities). Volatility changes over time (GARCH model) and the market alternates between a **calm** regime and a **stress** regime (volatility doubled, correlations up); `market_truth.csv` gives the true regime of each day.
> - `macro_default_rates.csv`: 80 quarters of macroeconomic variables (growth, unemployment, change in house prices) and the annualized default rate of a credit portfolio, with a recession in quarters 49 to 55.
> - `yield_curve.csv`: 120 months of a yield curve with nine maturities, with a cycle of rising rates between months 60 and 90.
> - `operational_losses.csv`: ten years of operational incidents (fraud, execution errors, IT failures, sales practices) with gross loss, recovery and net loss.
>
> The example portfolio belongs to a fictional institutional investor: **\$100M** split into 35% equities A, 15% equities B, 30% bonds, 10% real estate and 10% commodities. All losses are expressed in **millions of dollars** and counted as **positive** (a loss of 2 means that the portfolio lost \$2M).


A first look is enough to see what is at stake: the standard deviation of the portfolio's daily loss is \$0.57M in the calm regime and \$1.56M in the stress regime, 2.7 times more, although stress days are only 7.0% of the 4,000 days observed. Almost all the difficulty of the chapter lies in this asymmetry: **the tail of the distribution is made by a minority of days that do not look like the others**.


## 3.1 VaR and expected shortfall

This section answers a question that looks simple: *how much can we lose?* It will show that there is not **one** figure but a family of figures, each with a precise definition, assumptions and an uncertainty. We start from the loss of a portfolio, summarize it with the **value at risk** (VaR) and the **expected shortfall** (ES), compute these two measures in four different ways, then prove that the VaR has a fundamental flaw that the ES does not have.

### 3.1.1 From the position to the loss

Market or portfolio risk is measured on a **loss**: the change in value, with its sign reversed so that a loss is positive. If the value of the portfolio is $V$ and its return over the period is $R$, the loss is $L=-V\,R$. A portfolio of $n$ assets with weights $w_1,\dots,w_n$ (positive, summing to 1) has the return $R=\sum_i w_iR_i$: **the loss of the portfolio is a linear combination of the losses of the assets**, which will give us a simple formula for its variance later on.

Our example portfolio is worth \$100M and is split as follows.

| Asset | Weight | Amount |
|---|---|---|
| Equities A | 35% | \$35M |
| Equities B | 15% | \$15M |
| Bonds | 30% | \$30M |
| Listed real estate | 10% | \$10M |
| Commodities | 10% | \$10M |

Over the 4,000 days observed, the mean daily loss is −0.016 million dollars (on average, the portfolio made money), its standard deviation is \$0.69M, the worst day cost \$5.98M and the best one earned \$10.45M. The excess *kurtosis* is 20.3, whereas it would be zero for a normal distribution: extreme days are **far more frequent** than a bell curve with the same standard deviation would predict. (The largest move observed is in fact a *gain*; it pulls the kurtosis up, but the VaR only looks at the loss side, where the tail is heavy too, as we are about to see.)


Let us count the days when the loss exceeds the mean by more than three standard deviations: there are 40 of them in our data, against 5.4 expected if the distribution were normal. This is our starting point: we are going to look for numbers that summarize **those** days well.

### 3.1.2 Value at risk: a quantile of the loss

> 📐 **Definition.** Let $L$ be the loss over a given horizon and $\alpha\in(0,1)$ a confidence level (95%, 99%…). The **value at risk** at level $\alpha$ is
> $$\mathrm{VaR}_\alpha(L)=\inf\{x:\ P(L\le x)\ge\alpha\},$$
> that is, the **quantile** of order $\alpha$ of the loss: the loss exceeds it only with probability $1-\alpha$.

So a VaR only has meaning when it comes with **three details**: the level $\alpha$, the **horizon** (one day, ten days, one year) and the **sign convention** (here: a loss is positive). "One-day VaR at 99% of \$2M" means: *on 99 days out of 100, the loss of the day does not exceed \$2M*. It means **neither** "the maximum loss" **nor** "what we lose on bad days": the days when the VaR is exceeded may cost barely more, or three times more, and the VaR will never know.

Here is an example by hand, on ten fictional daily losses (in \$ million), sorted from smallest to largest: $-0.7$; $-0.4$; $-0.1$; $0.2$; $0.3$; $0.5$; $0.9$; $1.4$; $2.6$; $4.1$. For $\alpha=90\%$ and ten observations, the smallest $x$ such that at least 90% of the losses are less than or equal to $x$ is the **ninth** value: the VaR at 90% is \$2.6M. For $\alpha=80\%$, it is the eighth: \$1.4M. Remember the rule: with $n$ observations, the empirical VaR is the value of rank $\lceil\alpha n\rceil$.


On our 4,000 days, the historical VaR takes one line. The option `method="inverted_cdf"` gives exactly the definition above.

```python
levels = [0.95, 0.99, 0.999]
print(dict(zip(levels, np.quantile(L, levels, method="inverted_cdf").round(2).tolist())))
```
<!--output-->
```text
{0.95: 0.92, 0.99: 2.04, 0.999: 3.87}
```


So the \$100M portfolio lost more than \$0.92M one day in twenty, more than \$2.04M one day in a hundred and more than \$3.87M one day in a thousand. These three numbers are **measurements**: they depend on the observation period, on the portfolio and on the level chosen.

> 🧭 **In practice.** The confidence level is a convention, not a law of nature: regulatory frameworks use high levels (99%, 99.9%) because they aim at survival, whereas internal management often uses 95% to follow day-to-day risk. The higher the level, **the fewer observations there are to estimate it**: at 99.9% on 4,000 days, there are only four (section 3.1.9).

> 📒 **Practice.** Workbook, chapter 3: exercise 3.1.

### 3.1.3 The normal VaR in closed form

If we assume that the loss follows a normal distribution $\mathcal N(\mu,\sigma^2)$, the VaR can be written without any simulation.

> 📐 **Proof.** $P(L\le x)=\Phi\!\left(\dfrac{x-\mu}{\sigma}\right)$, where $\Phi$ is the cumulative distribution function of the standard normal distribution. It is greater than or equal to $\alpha$ if and only if $\dfrac{x-\mu}{\sigma}\ge z_\alpha:=\Phi^{-1}(\alpha)$. The smallest value of $x$ is therefore
> $$\boxed{\mathrm{VaR}_\alpha=\mu+\sigma\,z_\alpha}.$$
> The useful quantiles are $z_{95\%}\approx1.645$, $z_{99\%}\approx2.326$ and $z_{99.9\%}\approx3.090$.

For a portfolio, with $\mu_i$ now denoting the mean loss of asset $i$ per dollar invested, $\mu=V\sum_iw_i\mu_i$ and the variance is that of a linear combination: $\sigma^2=V^2\,w^\top\Sigma w$, where $\Sigma$ is the covariance matrix of the returns. This is the **variance-covariance method**, historically the first one used on trading floors because all it asks for is an $n\times n$ matrix. It also brings out the diversification effect: $\sigma\le V\sum_iw_i\sigma_i$, with equality if and only if all the assets are perfectly correlated.

Let us apply it to our portfolio with the observed mean and standard deviation (−0.016 and 0.69 million dollars). At 95%, we find \$1.12M (historical: 0.92); at 99%, \$1.59M (historical: 2.04); at 99.9%, \$2.12M (historical: 3.87).


The verdict is clear, and central to the whole chapter: **at 95%, the normal distribution is a little cautious; at 99%, it clearly underestimates the historical VaR; and at 99.9%, it cuts it almost in half.** A bell curve fitted to the standard deviation does not see that our portfolio has heavy tails: the standard deviation is mostly made by ordinary days, whereas the VaR at 99.9% looks only at exceptional ones.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.2, application 3.1.

### 3.1.4 Historical VaR and VaR by simulation

The **historical VaR** invents no distribution: it takes the last $N$ observed market moves, applies them to today's portfolio and reads the empirical quantile, as we did above. Its strengths: no assumption about shape, and the real correlations and tails are preserved. Its weaknesses: it only knows the past (a type of crisis never seen before is not in it), and it depends on the **choice of the window**. On our data, the VaR at 99% computed on the last 250 days is \$2.04M, on the last 500 days \$2.23M, on the last 1,000 days \$1.84M and on all 4,000 days \$2.04M. A short window reacts quickly but forgets crises; a long window remembers but reacts late.

It also has a quieter flaw, the **ghost effect**: when an extreme day leaves the window, the VaR drops all at once although the risk has not changed. On a rolling window of 500 days, the VaR at 99% has fallen by as much as \$0.52M from one day to the next while the portfolio was unchanged.


**VaR by Monte Carlo simulation** chooses a model, draws many scenarios of returns from that model, revalues the portfolio in each of them and reads the quantile. Its advantage is that it adapts to nonlinear portfolios (options, complex products) that the covariance matrix cannot handle. But its result is **never better than the model**: with a multivariate normal distribution that has the same means and covariances, our 200,000 scenarios give back the VaR at 99% of the closed-form formula, \$1.59M; with a multivariate Student distribution with 4 degrees of freedom and the same covariance matrix, we get \$1.81M. The gap between the two does not come from the simulation, it comes from the **choice of the distribution**.


> 💡 **Intuition.** The three methods do not compete, they complete each other: the closed-form formula is fast and readable, the historical method is honest about what happened, the simulation is flexible. A risk manager compares them: a large gap between them is a piece of **information** (the tail is not normal, or the window is too short), not an error to correct.

> 📒 **Practice.** Workbook, chapter 3: application 3.3.

### 3.1.5 When volatility changes: EWMA and GARCH

So far we have assumed that the standard deviation was constant. Yet what we observed at the start of the chapter showed the opposite: bad days come **in clusters**. The next chart shows the rolling volatility over 60 days; the shaded areas are the market's stress periods (which the simulator knows, but which the analyst does not see).

![Rolling 60-day volatility of the portfolio loss (\$ million). The shaded bands are the periods of stress regime; volatility soars there, then falls back.](figures/ch03-volatility-regimes.png)


The market went through 8 stress episodes, lasting 35 days on average. Notice that volatility keeps rising, or falls back slowly, after an episode, and that it also has peaks outside any stress regime: this is the signature of a GARCH-type volatility model, in which one shock calls for others. A VaR calibrated on the whole history is too low during these episodes and too high the rest of the time: it measures an average risk that never exists. Two families of models follow the volatility of the moment.

**EWMA** (*exponentially weighted moving average*) updates the variance every day by giving more weight to the recent past:
$$\sigma_t^2=\lambda\,\sigma_{t-1}^2+(1-\lambda)\,L_{t-1}^2 ,$$
with $\lambda=0.94$ for daily data, a value made popular by the RiskMetrics methodology. It has a single parameter, set by convention, and a memory of about $1/(1-\lambda)\approx17$ days.

**GARCH(1,1)** (Volume II, section 4.4) estimates its parameters by maximum likelihood:
$$\sigma_t^2=\omega+\alpha\,L_{t-1}^2+\beta\,\sigma_{t-1}^2 .$$
It is stationary if $\alpha+\beta<1$, and its long-run variance is $\omega/(1-\alpha-\beta)$. The sum $\alpha+\beta$, called the **persistence**, tells us how long a volatility shock lasts. Fitted on the first 2,000 days with Student innovations (for the heavy tails), it gives the following result.

```python
from arch import arch_model
training, test = L[:2000], L[2000:]
model = arch_model(training, mean="Zero", vol="GARCH", p=1, q=1, dist="t").fit(disp="off")
print(model.params.round(3))
```
<!--output-->
```text
omega       0.012
alpha[1]    0.099
beta[1]     0.870
nu          5.054
Name: params, dtype: float64
```


We read $\hat\alpha$ = 0.099 and $\hat\beta$ = 0.870, hence a persistence of 0.969 (very close to 1: volatility shocks die out slowly), and $\hat\nu$ = 5.1 degrees of freedom (much heavier tails than the normal distribution; the simulator used 5). To keep the comparison fair, **the parameters are frozen on the first 2,000 days** and we then *filter* the volatility over the next 2,000 days: each morning, the model only knows what happened up to the day before. Three one-day VaRs at 99% are compared: the historical VaR and the normal VaR, calibrated once and for all on the first 2,000 days, and the GARCH-Student VaR, which adjusts every day. The table gives the **exception rate** (days when the loss exceeds the VaR); it should be 1%.

| Method | All days | Calm regime | Stress regime |
|---|---|---|---|
| Historical (fixed) | 1.7% | 0.6% | 10.4% |
| Normal (fixed) | 2.2% | 1.0% | 12.8% |
| GARCH-Student (filtered) | 1.1% | 0.9% | 3.3% |


The two fixed methods are exceeded too often, and **most of the exceptions fall in the stress regime** (211 days out of 2,000), where the rate climbs above 10%: on the day you need the VaR most, it is wrong by a factor of ten. The GARCH VaR, which adapts, stays much closer to 1%, without reaching it under stress (3.3% on 211 stress days): the model reacts after the fact, it does not **predict** the regime switches. A volatility model greatly improves the coverage, it does not make it perfect.

> ⚠️ **Pitfall.** A "historical" VaR on a calm window is the VaR of a calm era. Computing over a period without a crisis and then announcing that "the risk is low" is the most frequent mistake, and the most expensive one.

> 📒 **Practice.** Workbook, chapter 3: application 3.2.

### 3.1.6 From one day to ten: the square-root rule

Regulatory frameworks often ask for a horizon of several days (the period during which positions cannot be unwound). Rather than estimating again, we **scale up** with the square-root-of-time rule.

> 📐 **Proof.** If the daily losses $L_1,\dots,L_h$ are independent and identically distributed, with mean zero and standard deviation $\sigma$, then $\mathrm{Var}(L_1+\dots+L_h)=h\sigma^2$, so the standard deviation over $h$ days is $\sigma\sqrt h$. If in addition the distribution is normal, the sum is normal too and $\mathrm{VaR}_\alpha^{(h)}=\sqrt h\ \mathrm{VaR}_\alpha^{(1)}$. With a nonzero mean $\mu$, the mean term grows like $h$, not like $\sqrt h$.

For ten days, the daily historical VaR at 99% of \$2.04M gives \$6.46M. Now let us measure the VaR on the **sums of ten consecutive losses, without overlap** (400 observations): \$6.56M, a gap of only 2%. On our data, **the rule works remarkably well**, and for a good reason: losses have no memory from one day to the next (their correlation is −0.005), which is the central condition of the proof. It also works inside each regime: the ratio between the observed ten-day VaR and $\sqrt{10}$ times the one-day VaR is 0.93 for the windows that start in a calm regime and 1.09 for those that start under stress.

This good result should not reassure you too much: it is due to our simulation, where returns have no autocorrelation. The rule breaks down as soon as losses have a **memory**: portfolios of illiquid products whose valuations are smoothed (losses spread over several days, the correlation is positive and the ten-day risk is well above $\sqrt{10}$ times the one-day risk), or markets that change regime *during* the window (the correlation between the squared losses of two consecutive days is 0.11 here: this is the signature of volatility clusters).


> ⚠️ **Pitfall.** The square-root rule is a convenient approximation, not a theorem about your data: it assumes that losses are **independent** (and, to move on to the VaR, normal). Check the autocorrelation before applying it, and remember that the horizon is an **economic assumption** (the time it takes to get out of a position) before it is a statistical parameter: regulatory frameworks do in fact use different horizons depending on the liquidity of the positions (values to be checked in the texts in force).

> 📒 **Practice.** Workbook, chapter 3: exercise 3.5.

### 3.1.7 Expected shortfall

The VaR tells us *from which loss* we enter the tail, but not *how much* we lose there. **Expected shortfall** (ES, also called *conditional tail expectation*, or CVaR) answers the second question.

> 📐 **Definition.** For a loss $L$ with a finite mean,
> $$\mathrm{ES}_\alpha(L)=\frac{1}{1-\alpha}\int_\alpha^1\mathrm{VaR}_u(L)\,du ,$$
> and when the distribution is continuous, $\mathrm{ES}_\alpha=\mathbb E\,[L\mid L\ge\mathrm{VaR}_\alpha]$: the **average loss on the days when the VaR is exceeded**.

On our ten fictional losses, at 90%, the VaR is \$2.6M and the ES is the mean of the losses greater than or equal to it, $(2.6+4.1)/2$, that is, \$3.35M. On the example portfolio, the historical ES at 99% is \$2.94M, against a VaR of \$2.04M: the ES/VaR ratio is 1.44. For a normal distribution, the ES at 99% is only 1.15 times the VaR; a clearly higher ratio reveals a **heavy tail**: when the VaR is crossed, it is crossed by a wide margin.

> 📐 **ES of a normal distribution.** If $L\sim\mathcal N(\mu,\sigma^2)$, then $L=\mu+\sigma Z$ with $Z$ standard normal, and $\mathrm{VaR}_\alpha=\mu+\sigma z_\alpha$. Since $\int_z^\infty u\,\varphi(u)\,du=\varphi(z)$ (because $\varphi'(u)=-u\varphi(u)$),
> $$\mathrm{ES}_\alpha=\mu+\sigma\,\mathbb E[Z\mid Z\ge z_\alpha]=\mu+\sigma\,\frac{\varphi(z_\alpha)}{1-\alpha}.$$
> For $\alpha=99\%$: $\varphi(2.326)/0.01\approx2.665$, so $\mathrm{ES}_{99\%}\approx\mu+2.665\,\sigma$, to be compared with $\mu+2.326\,\sigma$ for the VaR.

With the observed parameters, the normal ES at 99% is \$1.82M, far below the historical ES (\$2.94M): like the VaR, it is fooled by the tail. A useful property links the two measures: for a normal distribution, the ES at **97.5%** is $\mu+2.338\,\sigma$, almost the VaR at 99% ($\mu+2.326\,\sigma$). This is one of the reasons why some regulatory frameworks for market risk have replaced the VaR at 99% with the ES at 97.5% (level to be checked in the texts in force): on normal data this changes almost nothing; with heavy tails, the ES takes into account what the VaR ignores.


> 📒 **Practice.** Workbook, chapter 3: exercise 3.3.

### 3.1.8 Coherence: why the VaR does not always diversify

In 1999, Artzner, Delbaen, Eber and Heath proposed four properties that a "reasonable" risk measure $\rho$ should have, and called **coherent** the measures that satisfy them all: **monotonicity** (a position that always loses more has a higher risk), **translation invariance** (adding cash reduces the risk by the same amount), **positive homogeneity** (doubling the position doubles the risk) and **subadditivity**, $\rho(L_1+L_2)\le\rho(L_1)+\rho(L_2)$: *merging two portfolios does not create risk*, which is the mathematical translation of diversification. The ES satisfies all four. The VaR satisfies the first three but, in general, **not subadditivity**.

One counterexample by hand is enough. Two independent loans of \$1M each have a default probability of 4% and a loss of \$1M in case of default (no loss otherwise). We work at the 95% level.

- **Each loan alone.** The loss is 1 with probability 0.04 and 0 with probability 0.96. Since $P(L\le0)=0.96\ge0.95$, we have $\mathrm{VaR}_{95\%}=0$. The sum of the two VaRs is therefore **0**.
- **The two loans together.** The probability that neither defaults is $0.96^2=0.9216<0.95$. So the total loss is 1 or more with probability $1-0.9216=7.84\%>5\%$: the $\mathrm{VaR}_{95\%}$ is \$1M.

The VaR of the portfolio (1) **exceeds** the sum of the VaRs (0): according to the VaR, putting two loans together *increases* the risk, which contradicts any intuition of diversification. Now take the ES at 95%. For one loan alone, $\mathrm{VaR}_u=0$ for $u\le0.96$ and 1 beyond, so $\mathrm{ES}=(0.04\times1)/0.05$, that is, \$0.80M for each loan and \$1.60M for both. For the two together, $P(L=0)=0.9216$, $P(L=1)=0.0768$ and $P(L=2)=0.0016$, and the ES is
$$\frac{(0.9984-0.95)\times1+(1-0.9984)\times2}{0.05}=1.032,$$
that is, \$1.032M, **less** than \$1.60M: the ES respects diversification.


> ⚠️ **Pitfall.** The VaR is perfectly acceptable for normally distributed losses (it is then subadditive), and that is precisely what makes it dangerous: the counterexample mostly occurs when losses are **discontinuous and concentrated**, as in credit, where you lose all or nothing. In a loan portfolio, the VaR can discourage diversification; the ES cannot.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.4.

### 3.1.9 How much is a tail figure worth?

A VaR at 99% on 4,000 days rests on the **40 worst days**; at 99.9%, on **four**. Before discussing the method, let us ask how *stable* the figure is. The **bootstrap** estimates the VaR again on many samples drawn with replacement from the 4,000 losses, and the quantiles of these estimates give a confidence interval. (It assumes independent losses, which is false here because of the volatility clusters: the interval is therefore *optimistic*.)

| Measure | Estimate | 95% interval | Relative width |
|---|---|---|---|
| VaR 99% | \$2.04M | [1.74, 2.38] | 31% |
| ES 99% | \$2.94M | [2.57, 3.33] | 26% |
| VaR 99.9% | \$3.87M | [3.36, 4.84] | 38% |


Even with this optimistic interval, the VaR at 99% is only known to within ±15%, and the VaR at 99.9% to within ±19%: in absolute terms, the interval is 2.3 times wider at the 99.9% level. The ES at 99% is a little more stable here than the VaR at the same level, because it averages the 40 worst days instead of reading a single rank, but it remains sensitive to the few largest losses of the sample. **A tail figure given without an interval is a figure whose precision is unknown.** The techniques of extreme value theory (Volume II, section 6.5) fit a distribution to the tail in order to extrapolate beyond the data, at the price of extra assumptions; we will meet them again in 3.3 for operational losses.

> 📒 **Practice.** Workbook, chapter 3: application 3.4.


> ✅ **Key takeaways.**
> - The **VaR** at level $\alpha$ is the $\alpha$-quantile of the loss; it is read with its level, its horizon and its sign convention, and it says nothing about what happens beyond.
> - The **normal VaR** $\mu+\sigma z_\alpha$ is fast but underestimates heavy tails; the **historical** VaR is honest but depends on the window; the simulation is never better than its model.
> - Changing volatility (EWMA, GARCH) greatly improves the coverage, especially under stress, without predicting the switches.
> - The square-root rule assumes independent, normal losses; it holds well here, but underestimates the risk as soon as losses have a positive memory.
> - The **ES** is the average loss beyond the VaR; it is **coherent** (subadditive), whereas the VaR is not in general.
> - A tail figure without an interval is a figure whose precision is unknown.


## 3.2 Stress tests and scenarios

The previous section measured risk **from the observed distribution** of losses. A stress test asks another question: *what happens if… ?* If unemployment rises by two points, if rates gain two points, if markets behave as they did during the worst episode on record. A stress test gives **no probability**: it describes a plausible but severe situation and puts numbers on its consequences. The VaR answers "what is the loss on an ordinary bad day?"; the stress test answers "what would be the loss on a day that is not ordinary?".

### 3.2.1 Why stress, when we have a VaR?

There are three reasons, all of which we have already glimpsed. First, the historical VaR **only knows what has happened**: an event that is absent from the window does not exist for it. Second, the VaR is a quantile: it measures nothing beyond, whereas the survival of an institution is decided precisely beyond. Third, the relations estimated in calm periods (volatilities, correlations) **change** in a crisis, as the volatility chart of the previous section shows. Supervisors and risk departments therefore ask for both: a statistical measure for day-to-day monitoring, scenarios for resistance to shocks.

A good scenario meets four criteria: it is **plausible** (we can tell the story of how it would happen), **severe** (it hurts), **coherent** (its variables move together in a realistic way: a stock market crash with no effect on credit is suspicious), and **relevant** for the portfolio being tested (a shock to a commodity that we do not hold tells us nothing).

### 3.2.2 Sensitivities: one shock, one factor

The simplest form of stress is **sensitivity analysis**: we move **a single** risk factor and measure the loss. For our \$100M portfolio, the loss for a 10% fall in each asset taken alone is proportional to its weight: \$3.5M for equities A, \$1.5M for equities B, \$3M for bonds, \$1M for real estate and \$1M for commodities. The result can be read in a second, which is its appeal, but it is **not coherent**: in reality, assets do not move one by one.

A *hypothetical* scenario built by hand moves all the factors together. Let us take an "equity crash": equities A −30%, equities B −35%, listed real estate −20%, commodities −25%, and bonds that **rise** by 3% (flight to quality). The loss is the weighted sum of the shocks:

| Asset | Amount | Shock | Loss (\$ million) |
|---|---|---|---|
| Equities A | \$35M | −30% | 10.50 |
| Equities B | \$15M | −35% | 5.25 |
| Bonds | \$30M | +3% | −0.90 |
| Listed real estate | \$10M | −20% | 2.00 |
| Commodities | \$10M | −25% | 2.50 |
| **Total** | **\$100M** | | **19.35** |

The total loss is \$19.35M, or 19.4% of the portfolio: about 9 times the one-day historical VaR at 99% (\$2.04M). This ratio is neither alarming nor reassuring in itself: it reminds us that the VaR and the scenario do not measure the same thing, one being a severe but ordinary day, the other a crisis.


### 3.2.3 Historical scenarios

A **historical scenario** replays a real episode on the current portfolio. It has the immense advantage of coherence (the shocks really did happen together) and of credibility ("this has happened"). In our data, the worst episode is the window of **ten consecutive days** with the largest cumulative loss: \$17.8M, reached in the window that ends on June 30, 2020. For comparison, the ten-day VaR at 99% obtained with the square-root rule (section 3.1.6) is \$6.46M: the worst episode observed costs **2.8 times** more. There is nothing abnormal here: this episode falls in the stress regime, which the VaR calibrated on the whole history dilutes.


A historical scenario has two limits. It assumes that **today's portfolio** reacts like yesterday's (although its composition has changed), and it is a **prisoner of the past**: the next crisis will not look like the last one. Hence the need to combine it with hypothetical scenarios, which explore situations never observed.

### 3.2.4 From macroeconomic variables to credit defaults

For the bank, the most important stress test links the **economy** to the **defaults** in its loan portfolio. The standard approach has three steps: estimate a statistical model between the macroeconomic variables and the default rate, build macroeconomic paths (baseline, adverse, severe), then deduce the losses.

Our data give 80 quarters of GDP growth, unemployment, change in house prices and the annualized default rate of the portfolio, with a recession between quarters 49 and 55. A default rate is a proportion, between 0 and 1: so we model its **logit transform**, $\ln\dfrac{p}{1-p}$, with a linear regression on the three variables (as in logistic regression, Volume II, section 2.2). One call is enough.

```python
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
X = sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])
macro = sm.OLS(y, X).fit()
print(macro.params.round(3).to_dict(), round(macro.rsquared, 3))
```
<!--output-->
```text
{'const': -5.03, 'gdp_growth': -0.401, 'unemployment': 0.245, 'housing_change': -0.063} 0.989
```


Each extra point of growth **multiplies** the odds of default by 0.67 (so it reduces them), each extra point of unemployment multiplies them by 1.28, and the model explains a share of 0.989 of the variance of the logit. The fit is spectacular, too good to be true: it comes from the fact that the data are simulated with a relation of this type. So we must put the model through the test that reality would impose: **did it predict the crisis before seeing it?** Let us estimate the model again on the first 44 quarters only (calm ones) and compare its prediction with the rate actually observed during the recession.

![Default rate observed (solid curve) and predicted by the model estimated on the first 44 quarters only (dashed). The shaded area is the recession.](figures/ch03-macro-model.png)


The model learned **before** the crisis announces a peak of 12.0% against 12.8% observed, with a root mean squared error of 0.23 points over the following 36 quarters. This is a very good result, and it must be read with suspicion: in our data, the macro-default relation is **stable** by construction. In reality, three obstacles stand in the way: the sample is short (a few dozen quarters, one or two recessions), the macroeconomic variables are correlated with each other (the individual coefficients are unstable), and above all the relation **changes** when the behavior of borrowers or the lending policy changes. A model that "predicted" a past crisis well has not proved that it will predict the next one.

> ⚠️ **Pitfall.** An excellent $R^2$ on 80 points and three explanatory variables that sound economic is proof of neither causality nor stability. Stress test models are often estimated on very few crises: we test their **robustness** (change the period, remove a variable) more than we celebrate their fit.

### 3.2.5 From the scenario to credit losses

It remains to define the scenarios and to turn default rates into losses. We take a loan portfolio with **\$500M** outstanding (EAD) and a loss given default (LGD) equal to the mean of the losses observed on our past defaults, 45.9% (file `recoveries.csv`, chapter 1). The expected annual loss is the mean default rate of the year multiplied by the exposure and by the LGD. We compare three paths of four quarters. The **baseline scenario** extends the mean of the last four quarters (growth of 1.3%, unemployment of 8.2%). The **adverse scenario** reproduces a recession comparable to the worst one observed (growth of −1.5%, unemployment rising to 9.5%, house prices −3% per quarter). The **severe scenario** goes beyond anything our 80 quarters have known (growth of −3%, unemployment at 11%, house prices −6%).

| Scenario | Growth | Unemployment (end) | House prices | Mean default rate | Annual loss | As % of exposure |
|---|---|---|---|---|---|---|
| Baseline | 1.3% | 8.2% | −0.2% | 2.8% | \$6.5M | 1.3% |
| Adverse | −1.5% | 9.5% | −3.0% | 11.7% | \$26.8M | 5.4% |
| Severe | −3.0% | 11.0% | −6.0% | 27.0% | \$61.8M | 12.4% |


The annual loss goes from \$6.5M in the baseline to \$26.8M in the adverse scenario (a factor of 4.1), then to \$61.8M in the severe one. Two remarks. First, the **nonlinearity**: a recession on the scale of the worst one observed multiplies the loss by 4.1, because the logit turns a sum of small effects into an explosion of the rate. Second, the severe scenario leads to a default rate of 27.0%, more than twice the maximum ever observed in the sample (12.8%): the model **extrapolates** far from its data, and its result is no longer as reliable as that of the adverse scenario. The more extreme a stress figure is, the less certain it is. Supervisors know this, and it is why results are always presented with their assumptions.

Finally, the credit loss is only part of the picture. A real stress test also moves the **interest margins**, the **collateral values** (hence the LGD, which increases when house prices fall), the **provisions** and the **cost of risk**, then consolidates everything into a path for the **capital ratio** (chapter 4). Let us keep the principle in mind: we chain *macro scenario → risk variables → losses → capital*.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.6.

### 3.2.6 The interest rate shock

A bank, and even more so a mutual insurer, holds many bonds: their value depends on the yield curve. A bond with coupon $c$, face value 100 and maturity $T$ has the price $P=\sum_{t=1}^{T}\dfrac{\text{flow}_t}{(1+y_t)^t}$, where $y_t$ is the discount rate for maturity $t$ read on the curve. When rates rise, the price falls, and the longer the maturity, the more it falls.

> 📐 **Duration and convexity.** By a Taylor expansion of the price as a function of a parallel shift $\Delta y$ of the curve,
> $$\dfrac{\Delta P}{P}\approx-D\,\Delta y+\dfrac12\,C\,(\Delta y)^2,$$
> where $D=-\dfrac{1}{P}\dfrac{dP}{dy}$ is the **modified duration** and $C=\dfrac1P\dfrac{d^2P}{dy^2}$ the **convexity**. Duration is the first-order sensitivity; convexity corrects for the curvature (the price falls less than the straight line predicts when rates rise, and rises more when they fall).

Let us take three bonds (2 years at 2%, 5 years at 3%, 10 years at 3.5%) discounted on the curve of the last month of our data, and measure the effect of a parallel shock of +100, +200 and +300 basis points (bp) on the 10-year bond, whose duration is 8.5 and convexity 86.

| Shock | Exact price | Duration only | Duration + convexity |
|---|---|---|---|
| +100 bp | −8.1% | −8.5% | −8.0% |
| +200 bp | −15.3% | −16.9% | −15.2% |
| +300 bp | −21.9% | −25.4% | −21.5% |

Duration alone overestimates the fall (it does not see that the price curve flattens out) and the error grows with the shock; adding convexity brings the gap down to 0.4 points at +300 bp. For a small shock, the approximation is excellent; for a stress, we **fully revalue** the portfolio (this is what the "exact price" column does).

![Change in the price of the 10-year bond with the parallel rate shock: exact revaluation (solid line), approximation by duration (dashed) and by duration and convexity (dotted).](figures/ch03-rates-duration.png)


A parallel shock is too simple: real curves **change shape** (steepening, flattening). A *historical rate scenario* applies to the current curve the deformation observed between two dates. Between months 60 and 90 of our data (the cycle of rising rates), rates rose by 120 bp at 3 months, by 127 bp at 1 year and by as much as 177 bp at 30 years. Applied to three bonds of \$10M each, this deformation costs \$2.19M (7.3% of the bond portfolio), against \$1.44M for a parallel shock of +100 bp: the shock is larger, and it is largest at the long maturities, the most sensitive ones. The shape of the shock counts, not only its size.


> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.7.

### 3.2.7 The reverse stress test

An ordinary stress test starts from a scenario and computes the loss. The **reverse stress test** goes the other way: it starts from an **unacceptable outcome** (the capital is used up, the ratio falls below the threshold) and looks for *the scenario that leads there*, then asks whether it is plausible. The exercise is healthy because it forces us to look at the vulnerabilities that "reasonable" scenarios never touch.

Suppose that the capital available to absorb credit losses is **\$25M** (5% of the exposure). Let us parametrize a family of scenarios that goes continuously from the baseline scenario ($s=0$) to the severe scenario ($s=1$), and look for the intensity $s$ at which the annual loss reaches \$25M. We find $s$ = 56% of the distance between baseline and severe, which corresponds to a growth of −1.1% and an unemployment rate of 9.8% at the end of the year. Neither of these two values goes beyond **the extremes already observed** in the sample (minimum growth of −1.6%, maximum unemployment of 10.2%). What makes the scenario harsher than the past recession is its length: growth stays negative for four quarters in a row. The four worst consecutive quarters of the sample have a mean default rate of 10.0%, which is a loss of \$23.0M: the \$25M cushion would have withstood them, but only just, and a recession barely longer would use it up. Neither the VaR nor a "reasonable" scenario would have brought out this conclusion.


Reverse reasoning is valuable precisely because it avoids the trap of the "comfortable" scenario: it does not say whether the bank is sound, it says **what it would take for it not to be**, and lets management judge whether that is credible.

### 3.2.8 When correlations rise

One last point, and an essential one: diversification **disappears when we need it most**. The chart compares the correlations estimated on the calm days and on the stress days of our data.

![Correlations of daily returns between assets, estimated on calm days (left) and on stress days (right). Equities, real estate and commodities move closer together; bonds stay almost independent.](figures/ch03-correlations-regimes.png)


The correlation between equities A and equities B goes from 0.57 to 0.89, the one between equities A and real estate from 0.43 to 0.87, while the one with bonds stays close to zero (−0.08, then 0.01). Let us measure the diversification effect by the ratio between the standard deviation of the portfolio and the weighted sum of the standard deviations of the assets (1 = no diversification, 0 = total diversification): it is 0.70 on calm days, but 0.83 on stress days. **Diversification lost a large part of its effect at the very moment it was needed.** The normal VaR at 99% is \$1.33M with the characteristics of calm days and \$3.63M with those of stress days: the change of regime alone multiplies the risk by 2.7.


This is why stress scenarios **do not use average correlations**: they apply crisis correlations (often close to 1 for risky assets) or, as in our "crash" scenario of 3.2.2, simultaneous shocks.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.8 (on the reverse stress test).

### 3.2.9 Governance and limits of stress tests

A stress test is only useful if it leads to a decision. Three precautions sum up the practice. **Governance**: the scenarios are proposed by the risk management function, **discussed** by management, **revised** regularly, and the results are linked to **actions** (reduce an exposure, raise capital, prepare a funding plan). **Limits**: a scenario is one story among others; there is a risk of focusing on the past crisis (the "last war"), of ignoring second-round effects (a forced sale pushes prices down, which triggers other sales), and of believing in the precision of the figures (see the macro model, which extrapolates). **Complementarity**: the stress test does not replace the VaR, it completes it. The VaR says how day-to-day risk is spread, the stress says where we break.

> ✅ **Key takeaways.**
> - A stress test answers "what if?"; it gives **no probability**, but a loss conditional on a plausible and severe scenario.
> - We distinguish sensitivities (one factor), historical scenarios (coherent, but prisoners of the past) and hypothetical scenarios (constructed, freer).
> - A macroeconomic scenario links the economy to defaults through a statistical model: *macro → default rate → loss → capital*. Relations extrapolated beyond the data are less reliable.
> - A rate shock is measured with duration and convexity for small shocks, by full revaluation for large ones; the **shape** of the shock counts.
> - The **reverse** stress test starts from an unacceptable outcome and looks for the scenario that leads to it.
> - Correlations rise in a crisis: the diversification measured in a calm period is a mirage at the moment we need it.


## 3.3 ➕ Going further: operational, market, and liquidity risk

> 🧭 **Optional section.** Sections 3.1 and 3.2 are enough for the rest of the volume. This one applies the same ideas to three other families of risks: **operational incidents** (where heavy tails dominate everything), the **risk contributions** of a market portfolio, and **liquidity** (where what we lack is not value, but time).

### 3.3.1 Operational risk and the loss distribution

**Operational risk** is the risk of loss resulting from inadequate or failed processes, people or systems, or from external events: a fraud, an execution error, an IT failure, a faulty sales practice. Regulatory frameworks traditionally divide it into seven event categories; our dataset keeps five of them. One feature sets it apart from market and credit risk: we do not **take** it to earn a return. We suffer it.

The reference method for measuring it is the **loss distribution approach** (LDA). The annual loss is the sum of a random number of incidents, each with a random amount:
$$S=\sum_{i=1}^{N}X_i ,\qquad N\sim\text{Poisson}(\lambda),\quad X_i\ \text{independent, identically distributed}.$$
So we model the **frequency** $N$ and the **severity** $X$ separately, as in insurance (chapter 2), then combine the two by simulation. From it we get the **expected loss** $\mathbb E[S]$ and the **unexpected loss** $\mathrm{VaR}_\alpha(S)-\mathbb E[S]$, the one that capital is supposed to cover.

### 3.3.2 Fitting the frequency and the severity

Our file contains 1,802 incidents over ten years. Their annual number ranges from 158 to 214, with a mean of 180.2. For a Poisson distribution, the variance equals the mean; here the variance-to-mean ratio is 2.4. The gap comes mostly from a **trend**: the number of incidents grows by 3.1% a year on average. In what follows we keep a constant frequency of 180.2 incidents a year so as not to overload the example, knowing that a serious estimate would let it grow.

The **severity** is the real issue. The median net loss is \$2,358 and the mean is \$14,238: the mean is several times the median, the sign of a heavy tail. The largest incident cost \$1.8M. A single model does not fit the whole well: we cut it in two. The **body** (losses below \$100,000) is fitted with a lognormal distribution. The **tail** (the 53 incidents above \$100,000, 2.9% of the cases) is fitted with a **generalized Pareto distribution** (GPD), which extreme value theory (Volume II, section 6.5) singles out as the limit distribution of the excesses over a high threshold. Its parameter $\xi$ decides everything: it measures how heavy the tail is. If $\xi<1$, the mean loss is finite; if $\xi\ge1$, the mean **does not exist** (it is infinite), and the more data we collect, the larger the observed mean becomes.

```python
from scipy import stats
net = pd.read_csv("data/operational_losses.csv")["net_loss"].values
excess = net[net > 100000] - 100000
xi, _, scale = stats.genpareto.fit(excess, floc=0)
print(len(excess), round(xi, 2), round(scale))
```
<!--output-->
```text
53 0.99 57811
```


We read $\hat\xi$ = 0.99 with a scale of about \$58,000, from only 53 observations. A $\hat\xi$ close to 1 means an extremely heavy tail; but **53 points are not enough to decide**: we will measure the uncertainty of this estimate below. Notice also a subtlety of method: the **net** losses (after recoveries and insurance) are 5.7% lower than the **gross** losses (per year: \$2.57M net against \$2.72M gross). Depending on the approach, we model gross or net losses; the difference reflects what insurance and legal recourse cover, which is never guaranteed in advance.

### 3.3.3 The aggregate loss and the instability of the 99.9% level

We simulate 20,000 years: for each one, we draw the number of incidents (Poisson distribution with mean 180.2), then the loss of each incident in the fitted model (truncated lognormal body, GPD tail), and we add them up. Here is what the same simulation gives with three different seeds.

| Seed | Mean annual loss | VaR 99% | VaR 99.9% |
|---|---|---|---|
| 1 | \$10.6M | \$32M | \$264M |
| 2 | \$4.8M | \$29M | \$206M |
| 3 | \$6.6M | \$33M | \$365M |
| *Observed over ten years* | *\$2.57M* | *worst year \$6.7M* | |

There are three lessons, from the mildest to the most serious. **The VaR at 99%** is fairly stable from one seed to another (\$29M to \$33M) but stays far above the worst year observed in ten years (\$6.7M): a model fitted on ten years cannot be contradicted by ten years of data at the 99% level. **The simulated mean loss** is on the order of \$5M to \$11M depending on the seed, against \$2.57M observed: with $\hat\xi$ close to 1, the mean is unstable because a single colossal loss tips the whole year. **The VaR at 99.9%** ranges from \$206M to \$365M depending on the seed: a factor of 1.8 between the smallest and the largest, although nothing has changed except the random generator. This is not a flaw of the simulation (we already have 20,000 years): it is the signature of a tail with infinite variance.

There remains the uncertainty about the **parameter** itself. Let us resample the 1,802 incidents with replacement, refit the GPD and recompute the VaR at 99.9% (100 resamples, 5,000 simulated years each). The parameter $\hat\xi$ ranges from 0.49 to 1.55 (95% interval) and exceeds 1 in 31% of the cases; the median VaR at 99.9% is \$179M, and its lower bound \$10M. **The upper bound makes no economic sense** (several billion dollars): when $\hat\xi$ exceeds 1, the model predicts losses that no institution could suffer without disappearing.

![Left: probability that an incident exceeds an amount (logarithmic scales), observed (dots) and fitted by the GPD above \$100,000 (line). Right: VaR at 99.9% (logarithmic scale) for 100 resamples of the data; the vertical line marks the worst annual total observed in ten years.](figures/ch03-operational.png)


> ⚠️ **Pitfall.** A VaR at 99.9% computed on ten years of operational data is an extrapolation to *a thousand* years. It requires a modeled tail, a chosen threshold, a parameter estimated on a few dozen points: each of these choices can multiply the result by ten. Practitioners therefore bound the losses (a maximum plausible loss per event), combine internal data with external data and **expert scenarios**, and present the figure with its range of uncertainty. With a cap of \$50M per incident, the VaR at 99.9% of the same model falls to \$55M: the cap *is* the assumption that decides.


> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.10.

### 3.3.4 Market risk: sensitivities and contributions

Market risk is the one we dealt with in 3.1 and 3.2: the loss comes from changes in asset prices, interest rates, exchange rates. Two notions and one tool complete the VaR for day-to-day management.

The **sensitivity** to a factor is the loss for a given change in that factor (1 basis point of rates, 1% of an index). For a linear position, it is the amount multiplied by the change; for an option, we need the "Greeks" (*delta*, *gamma*, *vega*), which are outside the scope of this volume.

The **holding period** is the time needed to unwind or hedge a position; it sets the horizon of the measure (section 3.1.6). Illiquid assets (unlisted real estate, bonds from thinly traded issuers) have a longer period, hence a higher risk *for the same measure*.

The **risk contribution** answers the question "who, in my portfolio, makes the risk?". The answer is not the weight: the standard deviation of the portfolio $\sigma_p=\sqrt{w^\top\Sigma w}$ is a homogeneous function of degree 1 of the weights, so, by Euler's theorem,
$$\sigma_p=\sum_i w_i\,\frac{\partial\sigma_p}{\partial w_i},\qquad \frac{\partial\sigma_p}{\partial w_i}=\frac{(\Sigma w)_i}{\sigma_p},$$
and the **contribution** of asset $i$ is $w_i(\Sigma w)_i/\sigma_p$, whose sum over the assets gives back $\sigma_p$. The share of each asset in the total risk is then its weight multiplied by its covariance with the portfolio, divided by the variance of the portfolio.

| Asset | Weight | Share of risk (calm days) | Share of risk (stress days) |
|---|---|---|---|
| Equities A | 35% | 57.2% | 51.8% |
| Equities B | 15% | 25.7% | 25.6% |
| Bonds | 30% | 0.5% | 1.0% |
| Listed real estate | 10% | 7.5% | 8.6% |
| Commodities | 10% | 9.0% | 12.9% |

Bonds make up 30% of the portfolio and contribute almost nothing to the risk (0.5% on calm days): they are not very volatile and hardly correlated with the rest. Conversely, equities A (35% of the capital) supply more than half of the risk. In the stress regime, the share of commodities goes from 9.0% to 12.9%, because their correlation with equities increases: **the structure of the risk, not only its level, depends on the regime**. A manager who cuts a position to "reduce the risk" must look at its contribution, not its weight.


> 📒 **Practice.** Workbook, chapter 3: exercise 3.9.

### 3.3.5 Liquidity risk: the cushion and the clock

**Liquidity risk** is the risk of not being able to meet one's commitments on time, even when solvent. A bank funds long-term loans with demand deposits: **maturity transformation** is its business and its fragility. We distinguish **funding liquidity** risk (lenders no longer roll over) from **market liquidity** risk (an asset can only be sold at a steep discount).

Here is an example with numbers. A fictional bank has the following balance sheet (in \$ million). Assets: 60 of reserves at the central bank, 90 of government securities, 700 of loans, 50 of other assets. Liabilities: 540 of retail deposits, 220 of short-term market funding, 80 of long-term debt, 60 of equity. A **simplified liquidity ratio** compares the cushion of liquid assets with the cash outflows over thirty days in a stress scenario:
$$\text{ratio}=\dfrac{\text{high-quality liquid assets}}{\text{net outflows over 30 days}}.$$
(Regulatory ratios exist in this form, with withdrawal rates and haircuts set by the texts; the values below are **illustrative**.)

- **Cushion**: 60 of reserves plus 90 of government securities with a 10% haircut if sold, that is, \$141M.
- **Moderate scenario**: 8% of retail deposits and 40% of market funding leave. The outflows are $540\times8\%+220\times40\%=131.2$ million dollars and the ratio is 107%: the cushion only just covers them.
- **Severe scenario**: 15% and 70%. The outflows reach \$235M and the ratio falls to 60%: the bank would have to sell loans (which cannot be sold in thirty days) or turn to the central bank.

Reverse reasoning applies here too: if the same fraction $f$ of all the unstable funding ($540+220=760$ million dollars) ran away, the cushion would be used up at $f=141/760$, that is, 18.6%. This figure says **how fast confidence can vanish** before the bank can no longer pay: a perfectly solvent bank can thus fail for lack of liquidity, which the market VaR does not see.


> ✅ **Key takeaways.**
> - **Operational** risk is measured by frequency × severity (LDA); its tail is heavy, and a parameter $\xi$ close to or above 1 makes the mean and the extreme quantiles **unstable**.
> - A quantile at 99.9% on ten years of data is an extrapolation: we bound it, complete it with expert scenarios, and publish it with its range of uncertainty.
> - The **contribution** of an asset to the risk (Euler) is not its weight; it changes with the regime.
> - A solvent bank can run out of **liquidity**: we compare a cushion with stressed outflows, and look for the withdrawal rate that uses it up.


## 3.4 ➕ Going further: backtesting and model validation

> 🧭 **Optional section.** A risk model is a promise ("the loss will exceed this amount one day in a hundred") that we can **check**: every day, reality answers. This section teaches you to read the answer with the Kupiec and Christoffersen tests, to see their limits, and then to place the backtest within the broader process of model **validation**.

### 3.4.1 The principle of the backtest

A **backtest** compares, day after day, the forecast VaR with the realized loss. On date $t$, we know the forecast $\mathrm{VaR}_t$ (computed with the information of the day before) and we observe the loss $L_t$. The **exception** (also called *breach* or *violation*) is the indicator $I_t=\mathbf 1\{L_t>\mathrm{VaR}_t\}$. If the model is good at level $\alpha$, the sequence of the $I_t$ must have two properties:

1. **Unconditional coverage**: the probability of an exception is $p=1-\alpha$ (1% for a VaR at 99%). If the exceptions are also independent, their number over $n$ days follows a binomial distribution with parameters $n$ and $p$.
2. **Independence**: an exception today does not make an exception tomorrow more likely. **Clustered** exceptions point to a model that reacts too slowly to regime changes: even if their total number is right, they fall precisely on the days when caution was needed.

Each of the two tests that follow checks one of these properties. Together, they form **conditional coverage**.

> 💡 **Intuition.** This is not a test of the size of the losses but of the **frequency and spread of the surprises**. A VaR can almost never be exceeded and still be useless: one that always announces a huge loss costs capital for nothing. The backtest measures honesty, not usefulness.

### 3.4.2 The Kupiec test

If $x$ is the number of exceptions over $n$ days, the natural estimate of the probability of an exception is $\hat\pi=x/n$. **Kupiec's likelihood ratio test** (the proportion of failures test, POF) compares the binomial likelihood under the hypothesis $\pi=p$ with the one obtained with $\hat\pi$.

> 📐 **Kupiec's statistic.** The likelihood of a series of $n$ Bernoulli trials containing $x$ successes is $\pi^x(1-\pi)^{n-x}$. The statistic
> $$\mathrm{LR}_{\mathrm{POF}}=-2\ln\frac{(1-p)^{\,n-x}\,p^{\,x}}{(1-x/n)^{\,n-x}\,(x/n)^{\,x}}$$
> asymptotically follows, under the null hypothesis, a $\chi^2$ distribution with **one** degree of freedom; we reject at the 5% level if it exceeds 3.84.

An example by hand: for $n=250$ days, a level of 99% ($p=0.01$) and $x=6$ exceptions (when 2.5 are expected), the statistic is 3.56, which gives a p-value of 0.059: at 5%, we do not reject, but only just. With 7 exceptions, the statistic would climb to 5.50 and we would reject. The border is thin: one day more or less changes the verdict.


### 3.4.3 The Christoffersen test

Christoffersen's **independence** test looks at the sequence: after a day without an exception, what is the probability $\pi_{01}$ of having one the next day? After a day with an exception, what is the probability $\pi_{11}$ of having another? Under independence, $\pi_{01}=\pi_{11}$. We count the four types of transitions $n_{00},n_{01},n_{10},n_{11}$, we estimate $\hat\pi_{01}=\dfrac{n_{01}}{n_{00}+n_{01}}$ and $\hat\pi_{11}=\dfrac{n_{11}}{n_{10}+n_{11}}$, and the likelihood ratio statistic follows a $\chi^2$ with one degree of freedom. Adding the two statistics gives a **joint** test of conditional coverage, with a $\chi^2$ distribution with two degrees of freedom:
$$\mathrm{LR}_{\mathrm{CC}}=\mathrm{LR}_{\mathrm{POF}}+\mathrm{LR}_{\mathrm{IND}}.$$

### 3.4.4 The backtest of four methods

Let us move on to data. For each day from the 1,001st on, four methods forecast the VaR at 99% from the information of the day before: the **historical** method (500-day window), the **normal** method (mean and standard deviation of the same window), **EWMA** ($\lambda=0.94$) and **GARCH-Student** (parameters estimated again every 250 days on the last 1,000 days). The 3,000 test days give, for each method, the number of exceptions (1% expected, that is, 30), the p-values of the two tests, the exception rate by regime (invisible to the analyst but known to the simulator) and the mean **pinball loss** (multiplied by 100 in the table): it scores the forecast of a quantile, and the lower it is, the better the forecast.

| Method | Exceptions | Rate | Kupiec (p) | Christoffersen (p) | Calm rate | Stress rate | Pinball loss |
|-----------------|--------------|---------|----------|----------------|----------|----------|-------------|
| Historical (500 d) | 44 | 1.47% | 0.016 | 0.029 | 0.7% | 9.8% | 3.25 |
| Normal (500 d) | 62 | 2.07% | < 0.001 | 0.184 | 1.1% | 12.1% | 3.20 |
| EWMA | 56 | 1.87% | < 0.001 | 0.144 | 1.6% | 4.5% | 2.59 |
| GARCH-Student | 36 | 1.20% | 0.286 | 0.350 | 1.0% | 3.8% | 2.50 |

![Daily loss of the portfolio (gray dots), VaR at 99% from the historical method (orange) and from GARCH-Student (blue), with the exceptions of each method marked (crosses) over the 3,000 test days. The shaded bands are the stress periods.](figures/ch03-backtest.png)

This table has a lot to teach. The **normal** method and **EWMA** are exceeded far too often (62 and 56 exceptions for 30 expected): the Kupiec test rejects them without hesitation. The **historical** method comes closer but is still rejected (44 exceptions, Kupiec p-value of 0.016), and it is exceeded almost 15 times more often under stress than in calm periods. **GARCH-Student** is the only one of the four whose overall rate (1.20%) is compatible with 1% in the sense of the test (p-value of 0.286), and it is also the one with the lowest pinball loss. But look at the stress column: even the best model is exceeded **3.8%** of the time in the stress regime (instead of 1%). Under stress, most of the GARCH exceptions fall at the beginning of the episodes: the model follows volatility, it does not **predict** that it is about to change.

As for independence, no method is rejected at the 1% level; the historical method is at 5% (p-value of 0.029): its exceptions come in clusters, as we might expect from a window that is slow to take in recent volatility.


> ⚠️ **Pitfall.** "The model passed the backtest" does not mean "the model is right". It means "over this period, at this level, we could not prove that it was wrong". The next section shows how short-sighted a 250-day test is.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercise 3.11.

### 3.4.5 A test with poor eyesight: power

A statistical test has a **significance level** (the probability of wrongly rejecting a good model) and a **power** (the probability of rejecting a bad model). Let us compute it exactly for the Kupiec test, by summing the binomial distribution over the numbers of exceptions that lead to rejection. Suppose a model whose true exception rate is 2% instead of 1%, that is, a VaR that **underestimates the probability of the tail by a factor of two**.

| Sample size | Power for a true rate of 1.5% | Power for 2% |
|---|---|---|
| 250 days (one year) | 11% | 24% |
| 1,000 days | 34% | 78% |
| 3,000 days | 69% | 99% |

Over one year, a model whose true exception rate is **double** the one announced is detected only 24 times in 100. Even after 3,000 days, about twelve years, a rate of 1.5% is spotted only about 69 times in 100. **A 250-day backtest can tell almost nothing apart**: this is why regulatory frameworks settle for broad thresholds (the "traffic light" below) and why a model is not validated by the backtest alone.


### 3.4.6 The traffic light

Rather than testing, we can **classify**. The zone in which the number of exceptions over 250 days falls, for a VaR at 99%, is determined by the binomial distribution $B(250,\,0.01)$: we are in the **green** zone as long as the cumulative probability of the observed number stays below 95%, in the **yellow** (or orange) zone up to 99.99%, and in the **red** zone beyond. Computing these probabilities gives back the usual thresholds: at most 4 exceptions for green, 5 to 9 for yellow, 10 or more for red.

| Exceptions over 250 days | 0 | 2 | 4 | 5 | 7 | 9 | 10 |
|---|---|---|---|---|---|---|---|
| Cumulative probability (%) | 8.11 | 54.32 | 89.22 | 95.88 | 99.60 | 99.97 | 99.99 |
| Zone | green | green | green | yellow | yellow | yellow | red |

In the market risk regulatory framework of the late 1990s, the yellow or red zone leads to an increase in the multiplier applied to the VaR to determine the capital (from a few tenths to a full point, values **to be checked in the texts in force**). Over the last 250 days of our sample, the historical VaR had 2 exceptions and the GARCH VaR 4: both are in the green zone, although the historical VaR was rejected by the Kupiec test over the 3,000 days. **Over a one-year window, nothing separates the good model from the bad one.**


### 3.4.7 Backtesting the expected shortfall

A VaR backtest looks only at the **frequency** of the exceptions; it ignores their **size**. Yet the role of the ES is to say how far beyond we go. Checking an ES is harder than checking a VaR: there are few exceptions (30 expected over 3,000 days), and the quantity to compare is a conditional mean. Several tests exist (the principle is due, among others, to Acerbi and Székely); here we settle for a **common-sense check**: on the days when the VaR is exceeded, compare the **mean realized** loss with the **mean forecast** ES on those days.

| Method | ES forecast on exception days (\$ million) | Mean realized loss (\$ million) | Gap |
|---|---|---|---|
| Historical | 2.22 | 2.49 | 11% |
| Normal | 1.69 | 2.24 | 25% |
| EWMA | 1.48 | 1.88 | 21% |
| GARCH-Student | 2.11 | 2.27 | 7% |

All the methods **underestimate** the mean loss on hard days, but not in the same way: the normal method and EWMA are far from reality (by construction, a normal tail does not see extreme losses), while GARCH-Student comes within 7% of it. This check is approximate (the number of exceptions differs from one method to another, and a small number of very large losses dominates the mean), but it illustrates the essential idea: **we can validate the frequency while ignoring the size**.


> 📒 **Practice.** Workbook, chapter 3: exercise 3.12.

### 3.4.8 Validating a model

The backtest is only one part of **validation**, the independent assessment of a model before and during its use. Institutions entrust it to a team **separate** from the one that built it, for the same reason that we do not grade our own exam. Five classic questions structure the review.

| Question | What we check | Example in this chapter |
|---|---|---|
| **Is the concept sound?** | Are the assumptions defensible, is the theory suited to the use? | Is normality reasonable for a portfolio whose kurtosis is 20.3? |
| **Are the data reliable?** | Quality, representativeness, estimation period | A calm window underestimates the VaR; a single recession in the macroeconomic data (3.2.4) |
| **Is the implementation correct?** | Does the code do what the documentation says? We run it again independently. | Sign convention, definition of the quantile (rank $\lceil\alpha n\rceil$), unit (\$ million) |
| **Do the results hold?** | Backtest, comparison with a competing model (*challenger*), sensitivity analysis | The table in 3.4.4, the power in 3.4.5 |
| **Is the use controlled?** | Domain of validity, limits, monitoring plan, periodic review | Figures beyond 99% are extrapolations (3.1.9, 3.3.3) |

A validation concludes with a **level of confidence** and with **limitations** or **conditions of use** (a prudence coefficient, a more frequent review, a ban on using it for a given product), never with a simple "validated" or "rejected".

### 3.4.9 Model risk

Every model simplifies, so every model is wrong. **Model risk** is the risk of losses or bad decisions caused by using a model that is wrong or wrongly used. This chapter has shown four of its faces. **Specification**: with the same data, the four methods give mean VaRs at 99% that differ by 30% between the lowest and the highest (the gap divided by their average). **Estimation**: a tail figure comes with a wide confidence interval (3.1.9), and a parameter such as $\xi$ can overturn the conclusion (3.3.3). **Implementation**: a reversed sign, a confused unit, a misaligned window give a figure that is wrong but plausible. **Use**: a default model estimated on calm periods and used for a severe scenario (3.2.4).

We do not eliminate model risk, we **manage** it: with an **inventory** of all the models, with their owner, their purpose and their level of importance; with a deeper validation for high-stakes models; with **competing** models (if two reasonable models diverge, the gap is a measure of model risk); with explicit **prudence margins**; and with documentation that allows a third party to redo the calculation. The first defense against model risk is still a clear head: **a risk figure is always conditional on a model**.

> ✅ **Key takeaways.**
> - The VaR backtest checks two properties of the exceptions: their **frequency** (Kupiec) and their **independence** (Christoffersen).
> - On our data, only GARCH-Student passes both tests; even it fails under stress (it is exceeded too often when the regime switches).
> - The **power** of the tests is low: one year of data cannot tell 1% from 2%; the traffic light classifies, it does not prove.
> - Backtesting the ES is more delicate than backtesting the VaR; a basic check shows that all the methods underestimate extreme losses.
> - **Validation** is an independent process in five questions (concept, data, implementation, results, use); **model risk** is managed with an inventory, competing models, prudence margins and documentation.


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
