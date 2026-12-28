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

```python hide
mu, sd = L.mean(), L.std()
T3.num("mu_L", mu, ".3f")
T3.num("sd_L", sd, ".2f")
T3.num("worst", L.max(), ".2f")
T3.num("best_gain", -L.min(), ".2f")
T3.num("kurt", pd.Series(L).kurt(), ".1f")
T3.num("n_above_3sd", int((L > mu + 3 * sd).sum()), "d")
T3.num("n_above_3sd_norm", 4000 * (1 - stats.norm.cdf(3)), ".1f")
```
<!--output-->
```text
NUM mu_L -0.016
NUM sd_L 0.69
NUM worst 5.98
NUM best_gain 10.45
NUM kurt 20.3
NUM n_above_3sd 40
NUM n_above_3sd_norm 5.4
```

Let us count the days when the loss exceeds the mean by more than three standard deviations: there are 40 of them in our data, against 5.4 expected if the distribution were normal. This is our starting point: we are going to look for numbers that summarize **those** days well.

### 3.1.2 Value at risk: a quantile of the loss

> 📐 **Definition.** Let $L$ be the loss over a given horizon and $\alpha\in(0,1)$ a confidence level (95%, 99%…). The **value at risk** at level $\alpha$ is
> $$\mathrm{VaR}_\alpha(L)=\inf\{x:\ P(L\le x)\ge\alpha\},$$
> that is, the **quantile** of order $\alpha$ of the loss: the loss exceeds it only with probability $1-\alpha$.

So a VaR only has meaning when it comes with **three details**: the level $\alpha$, the **horizon** (one day, ten days, one year) and the **sign convention** (here: a loss is positive). "One-day VaR at 99% of \$2M" means: *on 99 days out of 100, the loss of the day does not exceed \$2M*. It means **neither** "the maximum loss" **nor** "what we lose on bad days": the days when the VaR is exceeded may cost barely more, or three times more, and the VaR will never know.

Here is an example by hand, on ten fictional daily losses (in \$ million), sorted from smallest to largest: $-0.7$; $-0.4$; $-0.1$; $0.2$; $0.3$; $0.5$; $0.9$; $1.4$; $2.6$; $4.1$. For $\alpha=90\%$ and ten observations, the smallest $x$ such that at least 90% of the losses are less than or equal to $x$ is the **ninth** value: the VaR at 90% is \$2.6M. For $\alpha=80\%$, it is the eighth: \$1.4M. Remember the rule: with $n$ observations, the empirical VaR is the value of rank $\lceil\alpha n\rceil$.

```python hide
x = np.array([-0.4, 0.3, 0.9, -0.1, 1.4, 0.2, -0.7, 2.6, 0.5, 4.1])
T3.num("ex_var90", T3.hist_var(x, 0.9), ".1f")
T3.num("ex_var80", T3.hist_var(x, 0.8), ".1f")
T3.num("ex_es90", T3.hist_es(x, 0.9), ".2f")
```
<!--output-->
```text
NUM ex_var90 2.6
NUM ex_var80 1.4
NUM ex_es90 3.35
```

On our 4,000 days, the historical VaR takes one line. The option `method="inverted_cdf"` gives exactly the definition above.

```python
levels = [0.95, 0.99, 0.999]
print(dict(zip(levels, np.quantile(L, levels, method="inverted_cdf").round(2).tolist())))
```
<!--output-->
```text
{0.95: 0.92, 0.99: 2.04, 0.999: 3.87}
```

```python hide
T3.num("var_h95", T3.hist_var(L, 0.95), ".2f")
T3.num("var_h99", T3.hist_var(L, 0.99), ".2f")
T3.num("var_h999", T3.hist_var(L, 0.999), ".2f")
assert abs(T3.hist_var(L, 0.99) - np.quantile(L, 0.99, method="inverted_cdf")) < 1e-12
```
<!--output-->
```text
NUM var_h95 0.92
NUM var_h99 2.04
NUM var_h999 3.87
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

```python hide
for a, k in ((0.95, "95"), (0.99, "99"), (0.999, "999")):
    T3.num("var_n" + k, T3.normal_var(mu, sd, a), ".2f")
```
<!--output-->
```text
NUM var_n95 1.12
NUM var_n99 1.59
NUM var_n999 2.12
```

The verdict is clear, and central to the whole chapter: **at 95%, the normal distribution is a little cautious; at 99%, it clearly underestimates the historical VaR; and at 99.9%, it cuts it almost in half.** A bell curve fitted to the standard deviation does not see that our portfolio has heavy tails: the standard deviation is mostly made by ordinary days, whereas the VaR at 99.9% looks only at exceptional ones.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.2, application 3.1.

### 3.1.4 Historical VaR and VaR by simulation

The **historical VaR** invents no distribution: it takes the last $N$ observed market moves, applies them to today's portfolio and reads the empirical quantile, as we did above. Its strengths: no assumption about shape, and the real correlations and tails are preserved. Its weaknesses: it only knows the past (a type of crisis never seen before is not in it), and it depends on the **choice of the window**. On our data, the VaR at 99% computed on the last 250 days is \$2.04M, on the last 500 days \$2.23M, on the last 1,000 days \$1.84M and on all 4,000 days \$2.04M. A short window reacts quickly but forgets crises; a long window remembers but reacts late.

It also has a quieter flaw, the **ghost effect**: when an extreme day leaves the window, the VaR drops all at once although the risk has not changed. On a rolling window of 500 days, the VaR at 99% has fallen by as much as \$0.52M from one day to the next while the portfolio was unchanged.

```python hide
v = {}
for f in (250, 500, 1000):
    v[f] = T3.hist_var(L[-f:], 0.99)
T3.num("w_250", 250, "d")
T3.num("var_w250", v[250], ".2f")
T3.num("var_w500", v[500], ".2f")
T3.num("var_w1000", v[1000], ".2f")
roll = np.array([T3.hist_var(L[t - 500:t], 0.99) for t in range(500, len(L))])
T3.num("max_drop", -np.diff(roll).min(), ".2f")
```
<!--output-->
```text
NUM w_250 250
NUM var_w250 2.04
NUM var_w500 2.23
NUM var_w1000 1.84
NUM max_drop 0.52
```

**VaR by Monte Carlo simulation** chooses a model, draws many scenarios of returns from that model, revalues the portfolio in each of them and reads the quantile. Its advantage is that it adapts to nonlinear portfolios (options, complex products) that the covariance matrix cannot handle. But its result is **never better than the model**: with a multivariate normal distribution that has the same means and covariances, our 200,000 scenarios give back the VaR at 99% of the closed-form formula, \$1.59M; with a multivariate Student distribution with 4 degrees of freedom and the same covariance matrix, we get \$1.81M. The gap between the two does not come from the simulation, it comes from the **choice of the distribution**.

```python hide
Sigma = np.cov(r[T3.ASSETS].values.T)
mu_v = r[T3.ASSETS].values.mean(axis=0)
rng = np.random.default_rng(7)
N = 200000
Zn = rng.multivariate_normal(mu_v, Sigma, N)
nu = 4
W = rng.chisquare(nu, N) / nu
Zt = mu_v + (rng.multivariate_normal(np.zeros(5), Sigma, N) * np.sqrt((nu - 2) / nu)) / np.sqrt(W)[:, None]
loss_n = -(Zn @ T3.WEIGHTS) * T3.VALUE
loss_t = -(Zt @ T3.WEIGHTS) * T3.VALUE
T3.num("mc_n99", T3.hist_var(loss_n, 0.99), ".2f")
T3.num("mc_t99", T3.hist_var(loss_t, 0.99), ".2f")
T3.num("nu_mc", nu, "d")
T3.num("mc_t999", T3.hist_var(loss_t, 0.999), ".2f")
```
<!--output-->
```text
NUM mc_n99 1.59
NUM mc_t99 1.81
NUM nu_mc 4
NUM mc_t999 3.40
```

> 💡 **Intuition.** The three methods do not compete, they complete each other: the closed-form formula is fast and readable, the historical method is honest about what happened, the simulation is flexible. A risk manager compares them: a large gap between them is a piece of **information** (the tail is not normal, or the window is too short), not an error to correct.

> 📒 **Practice.** Workbook, chapter 3: application 3.3.

### 3.1.5 When volatility changes: EWMA and GARCH

So far we have assumed that the standard deviation was constant. Yet what we observed at the start of the chapter showed the opposite: bad days come **in clusters**. The next chart shows the rolling volatility over 60 days; the shaded areas are the market's stress periods (which the simulator knows, but which the analyst does not see).

![Rolling 60-day volatility of the portfolio loss (\$ million). The shaded bands are the periods of stress regime; volatility soars there, then falls back.](figures/ch03-volatility-regimes.png)

```python hide
sig60 = pd.Series(L, index=r.index).rolling(60).std()
fig, ax = plt.subplots(figsize=(8.4, 3.4))
ax.plot(sig60.index, sig60.values, color=BLUE, lw=1.4)
st = (rg == "stress").astype(int)
start = np.where(np.diff(np.r_[0, st]) == 1)[0]
end = np.where(np.diff(np.r_[st, 0]) == -1)[0]
for a, b in zip(start, end):
    ax.axvspan(r.index[a], r.index[b], color=MUTED, alpha=0.25, lw=0)
ax.set_ylabel("60-day standard deviation ($ million)")
ax.set_xlabel("date")
style.save(fig, "ch03-volatility-regimes.png")
T3.num("n_episodes", len(start), "d")
T3.num("mean_duration", np.mean(end - start + 1), ".0f")
```
<!--output-->
```text
figure: ch03-volatility-regimes.png
NUM n_episodes 8
NUM mean_duration 35
```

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

```python hide
T3.num("g_alpha", model.params["alpha[1]"], ".3f")
T3.num("g_beta", model.params["beta[1]"], ".3f")
T3.num("g_pers", model.params["alpha[1]"] + model.params["beta[1]"], ".3f")
T3.num("g_nu", model.params["nu"], ".1f")
```
<!--output-->
```text
NUM g_alpha 0.099
NUM g_beta 0.870
NUM g_pers 0.969
NUM g_nu 5.1
```

We read $\hat\alpha$ = 0.099 and $\hat\beta$ = 0.870, hence a persistence of 0.969 (very close to 1: volatility shocks die out slowly), and $\hat\nu$ = 5.1 degrees of freedom (much heavier tails than the normal distribution; the simulator used 5). To keep the comparison fair, **the parameters are frozen on the first 2,000 days** and we then *filter* the volatility over the next 2,000 days: each morning, the model only knows what happened up to the day before. Three one-day VaRs at 99% are compared: the historical VaR and the normal VaR, calibrated once and for all on the first 2,000 days, and the GARCH-Student VaR, which adjusts every day. The table gives the **exception rate** (days when the loss exceeds the VaR); it should be 1%.

| Method | All days | Calm regime | Stress regime |
|---|---|---|---|
| Historical (fixed) | 1.7% | 0.6% | 10.4% |
| Normal (fixed) | 2.2% | 1.0% | 12.8% |
| GARCH-Student (filtered) | 1.1% | 0.9% | 3.3% |

```python hide
rt = rg[2000:]
sig_g, nu_g, _ = T3.filtered_garch(training, test)
v_h = np.full(len(test), T3.hist_var(training, 0.99))
v_n = np.full(len(test), T3.normal_var(training.mean(), training.std(), 0.99))
v_g = np.array([T3.student_var(0, s, nu_g, 0.99) for s in sig_g])
for name, v in (("hist", v_h), ("norm", v_n), ("garch", v_g)):
    e = test > v
    T3.num(f"exc_{name}_all", 100 * e.mean(), ".1f")
    T3.num(f"exc_{name}_calm", 100 * e[rt == "calm"].mean(), ".1f")
    T3.num(f"exc_{name}_stress", 100 * e[rt == "stress"].mean(), ".1f")
T3.num("n_stress_test", int((rt == "stress").sum()), "d")
```
<!--output-->
```text
NUM exc_hist_all 1.7
NUM exc_hist_calm 0.6
NUM exc_hist_stress 10.4
NUM exc_norm_all 2.2
NUM exc_norm_calm 1.0
NUM exc_norm_stress 12.8
NUM exc_garch_all 1.1
NUM exc_garch_calm 0.9
NUM exc_garch_stress 3.3
NUM n_stress_test 211
```

The two fixed methods are exceeded too often, and **most of the exceptions fall in the stress regime** (211 days out of 2,000), where the rate climbs above 10%: on the day you need the VaR most, it is wrong by a factor of ten. The GARCH VaR, which adapts, stays much closer to 1%, without reaching it under stress (3.3% on 211 stress days): the model reacts after the fact, it does not **predict** the regime switches. A volatility model greatly improves the coverage, it does not make it perfect.

> ⚠️ **Pitfall.** A "historical" VaR on a calm window is the VaR of a calm era. Computing over a period without a crisis and then announcing that "the risk is low" is the most frequent mistake, and the most expensive one.

> 📒 **Practice.** Workbook, chapter 3: application 3.2.

### 3.1.6 From one day to ten: the square-root rule

Regulatory frameworks often ask for a horizon of several days (the period during which positions cannot be unwound). Rather than estimating again, we **scale up** with the square-root-of-time rule.

> 📐 **Proof.** If the daily losses $L_1,\dots,L_h$ are independent and identically distributed, with mean zero and standard deviation $\sigma$, then $\mathrm{Var}(L_1+\dots+L_h)=h\sigma^2$, so the standard deviation over $h$ days is $\sigma\sqrt h$. If in addition the distribution is normal, the sum is normal too and $\mathrm{VaR}_\alpha^{(h)}=\sqrt h\ \mathrm{VaR}_\alpha^{(1)}$. With a nonzero mean $\mu$, the mean term grows like $h$, not like $\sqrt h$.

For ten days, the daily historical VaR at 99% of \$2.04M gives \$6.46M. Now let us measure the VaR on the **sums of ten consecutive losses, without overlap** (400 observations): \$6.56M, a gap of only 2%. On our data, **the rule works remarkably well**, and for a good reason: losses have no memory from one day to the next (their correlation is −0.005), which is the central condition of the proof. It also works inside each regime: the ratio between the observed ten-day VaR and $\sqrt{10}$ times the one-day VaR is 0.93 for the windows that start in a calm regime and 1.09 for those that start under stress.

This good result should not reassure you too much: it is due to our simulation, where returns have no autocorrelation. The rule breaks down as soon as losses have a **memory**: portfolios of illiquid products whose valuations are smoothed (losses spread over several days, the correlation is positive and the ten-day risk is well above $\sqrt{10}$ times the one-day risk), or markets that change regime *during* the window (the correlation between the squared losses of two consecutive days is 0.11 here: this is the signature of volatility clusters).

```python hide
v1 = T3.hist_var(L, 0.99)
S10 = L[: (len(L) // 10) * 10].reshape(-1, 10).sum(axis=1)
v10 = T3.hist_var(S10, 0.99)
T3.num("var10_root", np.sqrt(10) * v1, ".2f")
T3.num("var10_emp", v10, ".2f")
T3.num("gap10", 100 * abs(v10 / (np.sqrt(10) * v1) - 1), ".0f")
T3.num("acf_L", np.corrcoef(L[:-1], L[1:])[0, 1], ".3f")
x2 = L ** 2
T3.num("acf_sq", np.corrcoef(x2[:-1], x2[1:])[0, 1], ".2f")
win10 = pd.Series(L).rolling(10).sum().shift(-9).values
for name, g in (("calm", "calm"), ("stress", "stress")):
    m = ~np.isnan(win10) & (rg == g)
    v1g = T3.hist_var(L[rg == g], 0.99)
    T3.num(f"ratio_{name}10", T3.hist_var(win10[m], 0.99) / (np.sqrt(10) * v1g), ".2f")
```
<!--output-->
```text
NUM var10_root 6.46
NUM var10_emp 6.56
NUM gap10 2
NUM acf_L -0.005
NUM acf_sq 0.11
NUM ratio_calm10 0.93
NUM ratio_stress10 1.09
```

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

```python hide
for a, k in ((0.95, "95"), (0.99, "99"), (0.999, "999")):
    T3.num("es_h" + k, T3.hist_es(L, a), ".2f")
T3.num("es_n99", T3.normal_es(mu, sd, 0.99), ".2f")
T3.num("ratio_es", T3.hist_es(L, 0.99) / T3.hist_var(L, 0.99), ".2f")
assert abs(stats.norm.pdf(stats.norm.ppf(0.975)) / 0.025 - 2.338) < 0.001
assert abs(stats.norm.pdf(stats.norm.ppf(0.99)) / 0.01 - 2.665) < 0.001
```
<!--output-->
```text
NUM es_h95 1.60
NUM es_h99 2.94
NUM es_h999 4.67
NUM es_n99 1.82
NUM ratio_es 1.44
```

> 📒 **Practice.** Workbook, chapter 3: exercise 3.3.

### 3.1.8 Coherence: why the VaR does not always diversify

In 1999, Artzner, Delbaen, Eber and Heath proposed four properties that a "reasonable" risk measure $\rho$ should have, and called **coherent** the measures that satisfy them all: **monotonicity** (a position that always loses more has a higher risk), **translation invariance** (adding cash reduces the risk by the same amount), **positive homogeneity** (doubling the position doubles the risk) and **subadditivity**, $\rho(L_1+L_2)\le\rho(L_1)+\rho(L_2)$: *merging two portfolios does not create risk*, which is the mathematical translation of diversification. The ES satisfies all four. The VaR satisfies the first three but, in general, **not subadditivity**.

One counterexample by hand is enough. Two independent loans of \$1M each have a default probability of 4% and a loss of \$1M in case of default (no loss otherwise). We work at the 95% level.

- **Each loan alone.** The loss is 1 with probability 0.04 and 0 with probability 0.96. Since $P(L\le0)=0.96\ge0.95$, we have $\mathrm{VaR}_{95\%}=0$. The sum of the two VaRs is therefore **0**.
- **The two loans together.** The probability that neither defaults is $0.96^2=0.9216<0.95$. So the total loss is 1 or more with probability $1-0.9216=7.84\%>5\%$: the $\mathrm{VaR}_{95\%}$ is \$1M.

The VaR of the portfolio (1) **exceeds** the sum of the VaRs (0): according to the VaR, putting two loans together *increases* the risk, which contradicts any intuition of diversification. Now take the ES at 95%. For one loan alone, $\mathrm{VaR}_u=0$ for $u\le0.96$ and 1 beyond, so $\mathrm{ES}=(0.04\times1)/0.05$, that is, \$0.80M for each loan and \$1.60M for both. For the two together, $P(L=0)=0.9216$, $P(L=1)=0.0768$ and $P(L=2)=0.0016$, and the ES is
$$\frac{(0.9984-0.95)\times1+(1-0.9984)\times2}{0.05}=1.032,$$
that is, \$1.032M, **less** than \$1.60M: the ES respects diversification.

```python hide
p = 0.04
tot = {0: (1 - p) ** 2, 1: 2 * p * (1 - p), 2: p ** 2}
T3.num("p_one_default", 100 * (1 - (1 - p) ** 2), ".2f")
T3.num("es_each", (p * 1) / 0.05, ".2f")
T3.num("es_sum", 2 * (p * 1) / 0.05, ".2f")
T3.num("es_comb", ((0.9984 - 0.95) * 1 + (1 - 0.9984) * 2) / 0.05, ".3f")
# check by simulation
rng2 = np.random.default_rng(3)
d = rng2.random((1_000_000, 2)) < p
Ls = d.sum(axis=1)
assert T3.hist_var(Ls, 0.95) == 1 and T3.hist_var(d[:, 0].astype(int), 0.95) == 0
assert abs(T3.hist_es(Ls, 0.95) - 1.032) < 0.02
```
<!--output-->
```text
NUM p_one_default 7.84
NUM es_each 0.80
NUM es_sum 1.60
NUM es_comb 1.032
```

> ⚠️ **Pitfall.** The VaR is perfectly acceptable for normally distributed losses (it is then subadditive), and that is precisely what makes it dangerous: the counterexample mostly occurs when losses are **discontinuous and concentrated**, as in credit, where you lose all or nothing. In a loan portfolio, the VaR can discourage diversification; the ES cannot.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.4.

### 3.1.9 How much is a tail figure worth?

A VaR at 99% on 4,000 days rests on the **40 worst days**; at 99.9%, on **four**. Before discussing the method, let us ask how *stable* the figure is. The **bootstrap** estimates the VaR again on many samples drawn with replacement from the 4,000 losses, and the quantiles of these estimates give a confidence interval. (It assumes independent losses, which is false here because of the volatility clusters: the interval is therefore *optimistic*.)

| Measure | Estimate | 95% interval | Relative width |
|---|---|---|---|
| VaR 99% | \$2.04M | [1.74, 2.38] | 31% |
| ES 99% | \$2.94M | [2.57, 3.33] | 26% |
| VaR 99.9% | \$3.87M | [3.36, 4.84] | 38% |

```python hide
rng3 = np.random.default_rng(11)
B = 1000
idx = rng3.integers(0, len(L), (B, len(L)))
bv99 = np.array([T3.hist_var(L[i], 0.99) for i in idx])
bes99 = np.array([T3.hist_es(L[i], 0.99) for i in idx])
bv999 = np.array([T3.hist_var(L[i], 0.999) for i in idx])
for name, b, est in (("var99", bv99, T3.hist_var(L, 0.99)), ("es99", bes99, T3.hist_es(L, 0.99)), ("var999", bv999, T3.hist_var(L, 0.999))):
    lo, hi = np.quantile(b, [0.025, 0.975])
    T3.num(f"b_{name}_lo", lo, ".2f")
    T3.num(f"b_{name}_hi", hi, ".2f")
    T3.num(f"b_{name}_w", 100 * (hi - lo) / est, ".0f")
```
<!--output-->
```text
NUM b_var99_lo 1.74
NUM b_var99_hi 2.38
NUM b_var99_w 31
NUM b_es99_lo 2.57
NUM b_es99_hi 3.33
NUM b_es99_w 26
NUM b_var999_lo 3.36
NUM b_var999_hi 4.84
NUM b_var999_w 38
```

Even with this optimistic interval, the VaR at 99% is only known to within ±15%, and the VaR at 99.9% to within ±19%: in absolute terms, the interval is 2.3 times wider at the 99.9% level. The ES at 99% is a little more stable here than the VaR at the same level, because it averages the 40 worst days instead of reading a single rank, but it remains sensitive to the few largest losses of the sample. **A tail figure given without an interval is a figure whose precision is unknown.** The techniques of extreme value theory (Volume II, section 6.5) fit a distribution to the tail in order to extrapolate beyond the data, at the price of extra assumptions; we will meet them again in 3.3 for operational losses.

> 📒 **Practice.** Workbook, chapter 3: application 3.4.

```python hide
w99 = np.quantile(bv99, 0.975) - np.quantile(bv99, 0.025)
w999 = np.quantile(bv999, 0.975) - np.quantile(bv999, 0.025)
T3.num("ratio_wabs", w999 / w99, ".1f")
T3.num("b_var99_half", 50 * w99 / T3.hist_var(L, 0.99), ".0f")
T3.num("b_var999_half", 50 * w999 / T3.hist_var(L, 0.999), ".0f")
```
<!--output-->
```text
NUM ratio_wabs 2.3
NUM b_var99_half 15
NUM b_var999_half 19
```

> ✅ **Key takeaways.**
> - The **VaR** at level $\alpha$ is the $\alpha$-quantile of the loss; it is read with its level, its horizon and its sign convention, and it says nothing about what happens beyond.
> - The **normal VaR** $\mu+\sigma z_\alpha$ is fast but underestimates heavy tails; the **historical** VaR is honest but depends on the window; the simulation is never better than its model.
> - Changing volatility (EWMA, GARCH) greatly improves the coverage, especially under stress, without predicting the switches.
> - The square-root rule assumes independent, normal losses; it holds well here, but underestimates the risk as soon as losses have a positive memory.
> - The **ES** is the average loss beyond the VaR; it is **coherent** (subadditive), whereas the VaR is not in general.
> - A tail figure without an interval is a figure whose precision is unknown.
