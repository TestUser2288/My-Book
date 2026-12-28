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

```python hide
lr6, p6 = T3.kupiec(6, 250, 0.01)
lr7, p7 = T3.kupiec(7, 250, 0.01)
T3.num("kup_ex_lr", lr6, ".2f")
T3.num("kup_ex_p", p6, ".3f")
T3.num("kup_ex7_lr", lr7, ".2f")
```
<!--output-->
```text
NUM kup_ex_lr 3.56
NUM kup_ex_p 0.059
NUM kup_ex7_lr 5.50
```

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

```python hide
res = T3.rolling_vars(L)
te_bt = L[1000:]
rt_bt = rg[1000:]
n_bt = len(te_bt)
tags = {"historical": "hist", "normal": "norm", "EWMA": "ewma", "GARCH-Student": "garch"}
pf = lambda p: "< 0.001" if p < 0.001 else f"{p:.3f}"
for name, (v, es) in res.items():
    tg = tags[name]
    e = (te_bt > v).astype(int)
    k = int(e.sum())
    T3.num(f"bt_{tg}_k", k, "d")
    T3.num(f"bt_{tg}_rate", 100 * k / n_bt, ".2f")
    T3.num(f"bt_{tg}_kp", pf(T3.kupiec(k, n_bt, 0.01)[1]), "s")
    T3.num(f"bt_{tg}_ip", pf(T3.christoffersen_ind(e)[1]), "s")
    T3.num(f"bt_{tg}_cc", 100 * e[rt_bt == "calm"].mean(), ".1f")
    T3.num(f"bt_{tg}_cs", 100 * e[rt_bt == "stress"].mean(), ".1f")
    T3.num(f"bt_{tg}_pl", 100 * T3.pinball_loss(te_bt, v), ".2f")
    T3.num(f"bt_{tg}_espred", es[e == 1].mean(), ".2f")
    T3.num(f"bt_{tg}_esreal", te_bt[e == 1].mean(), ".2f")
    T3.num(f"bt_{tg}_meanvar", v.mean(), ".2f")
eh = (te_bt > res["historical"][0])
T3.num("ratio_hs_hc", eh[rt_bt == "stress"].mean() / eh[rt_bt == "calm"].mean(), ".0f")
vmean = np.array([res[k][0].mean() for k in res])
T3.num("spread_var", 100 * (vmean.max() - vmean.min()) / vmean.mean(), ".0f")
fig, ax = plt.subplots(figsize=(9, 3.8))
dates = r.index[1000:]
ax.plot(dates, te_bt, ".", color=MUTED, ms=1.6, alpha=0.7)
ax.plot(dates, res["historical"][0], color=ORANGE, lw=1.1, label="historical VaR")
ax.plot(dates, res["GARCH-Student"][0], color=BLUE, lw=1.1, label="GARCH-Student VaR")
for (name, color, marker) in (("historical", ORANGE, "x"), ("GARCH-Student", BLUE, "+")):
    v = res[name][0]
    ex = te_bt > v
    ax.plot(dates[ex], te_bt[ex], marker, color=color, ms=5)
st = (rt_bt == "stress").astype(int)
for a, b in zip(np.where(np.diff(np.r_[0, st]) == 1)[0], np.where(np.diff(np.r_[st, 0]) == -1)[0]):
    ax.axvspan(dates[a], dates[b], color=MUTED, alpha=0.18, lw=0)
ax.set_ylim(-3, 7)
ax.set_ylabel("daily loss ($ million)")
ax.legend(loc="upper left", ncol=2)
style.save(fig, "ch03-backtest.png")
```
<!--output-->
```text
NUM bt_hist_k 44
NUM bt_hist_rate 1.47
NUM bt_hist_kp 0.016
NUM bt_hist_ip 0.029
NUM bt_hist_cc 0.7
NUM bt_hist_cs 9.8
NUM bt_hist_pl 3.25
NUM bt_hist_espred 2.22
NUM bt_hist_esreal 2.49
NUM bt_hist_meanvar 1.97
NUM bt_norm_k 62
NUM bt_norm_rate 2.07
NUM bt_norm_kp < 0.001
NUM bt_norm_ip 0.184
NUM bt_norm_cc 1.1
NUM bt_norm_cs 12.1
NUM bt_norm_pl 3.20
NUM bt_norm_espred 1.69
NUM bt_norm_esreal 2.24
NUM bt_norm_meanvar 1.59
NUM bt_ewma_k 56
NUM bt_ewma_rate 1.87
NUM bt_ewma_kp < 0.001
NUM bt_ewma_ip 0.144
NUM bt_ewma_cc 1.6
NUM bt_ewma_cs 4.5
NUM bt_ewma_pl 2.59
NUM bt_ewma_espred 1.48
NUM bt_ewma_esreal 1.88
NUM bt_ewma_meanvar 1.47
NUM bt_garch_k 36
NUM bt_garch_rate 1.20
NUM bt_garch_kp 0.286
NUM bt_garch_ip 0.350
NUM bt_garch_cc 1.0
NUM bt_garch_cs 3.8
NUM bt_garch_pl 2.50
NUM bt_garch_espred 2.11
NUM bt_garch_esreal 2.27
NUM bt_garch_meanvar 1.66
NUM ratio_hs_hc 15
NUM spread_var 30
figure: ch03-backtest.png
```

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

```python hide
def power(n, p_true, p0=0.01):
    k = np.arange(n + 1)
    reject = np.array([T3.kupiec(int(x), n, p0)[0] for x in k]) > 3.841
    return stats.binom.pmf(k, n, p_true)[reject].sum()

for n_, tg in ((250, "250"), (1000, "1000"), (3000, "3000")):
    T3.num(f"pw_{tg}_15", 100 * power(n_, 0.015), ".0f")
    T3.num(f"pw_{tg}_20", 100 * power(n_, 0.02), ".0f")
```
<!--output-->
```text
NUM pw_250_15 11
NUM pw_250_20 24
NUM pw_1000_15 34
NUM pw_1000_20 78
NUM pw_3000_15 69
NUM pw_3000_20 99
```

### 3.4.6 The traffic light

Rather than testing, we can **classify**. The zone in which the number of exceptions over 250 days falls, for a VaR at 99%, is determined by the binomial distribution $B(250,\,0.01)$: we are in the **green** zone as long as the cumulative probability of the observed number stays below 95%, in the **yellow** (or orange) zone up to 99.99%, and in the **red** zone beyond. Computing these probabilities gives back the usual thresholds: at most 4 exceptions for green, 5 to 9 for yellow, 10 or more for red.

| Exceptions over 250 days | 0 | 2 | 4 | 5 | 7 | 9 | 10 |
|---|---|---|---|---|---|---|---|
| Cumulative probability (%) | 8.11 | 54.32 | 89.22 | 95.88 | 99.60 | 99.97 | 99.99 |
| Zone | green | green | green | yellow | yellow | yellow | red |

In the market risk regulatory framework of the late 1990s, the yellow or red zone leads to an increase in the multiplier applied to the VaR to determine the capital (from a few tenths to a full point, values **to be checked in the texts in force**). Over the last 250 days of our sample, the historical VaR had 2 exceptions and the GARCH VaR 4: both are in the green zone, although the historical VaR was rejected by the Kupiec test over the 3,000 days. **Over a one-year window, nothing separates the good model from the bad one.**

```python hide
zt = T3.traffic_light_zones()
for k in (0, 2, 4, 5, 7, 9, 10):
    T3.num(f"z_{k}", 100 * zt.loc[k, "cumulative_prob"], ".2f")
for tg, name in (("hist", "historical"), ("garch", "GARCH-Student")):
    T3.num(f"tl_{tg}", int((te_bt[-250:] > res[name][0][-250:]).sum()), "d")
assert list(zt.loc[[4, 5, 9, 10], "zone"]) == ["green", "yellow", "yellow", "red"]
```
<!--output-->
```text
NUM z_0 8.11
NUM z_2 54.32
NUM z_4 89.22
NUM z_5 95.88
NUM z_7 99.60
NUM z_9 99.97
NUM z_10 99.99
NUM tl_hist 2
NUM tl_garch 4
```

### 3.4.7 Backtesting the expected shortfall

A VaR backtest looks only at the **frequency** of the exceptions; it ignores their **size**. Yet the role of the ES is to say how far beyond we go. Checking an ES is harder than checking a VaR: there are few exceptions (30 expected over 3,000 days), and the quantity to compare is a conditional mean. Several tests exist (the principle is due, among others, to Acerbi and Székely); here we settle for a **common-sense check**: on the days when the VaR is exceeded, compare the **mean realized** loss with the **mean forecast** ES on those days.

| Method | ES forecast on exception days (\$ million) | Mean realized loss (\$ million) | Gap |
|---|---|---|---|
| Historical | 2.22 | 2.49 | 11% |
| Normal | 1.69 | 2.24 | 25% |
| EWMA | 1.48 | 1.88 | 21% |
| GARCH-Student | 2.11 | 2.27 | 7% |

All the methods **underestimate** the mean loss on hard days, but not in the same way: the normal method and EWMA are far from reality (by construction, a normal tail does not see extreme losses), while GARCH-Student comes within 7% of it. This check is approximate (the number of exceptions differs from one method to another, and a small number of very large losses dominates the mean), but it illustrates the essential idea: **we can validate the frequency while ignoring the size**.

```python hide
vals = {tg: (res[name][1][te_bt > res[name][0]].mean(), te_bt[te_bt > res[name][0]].mean()) for name, tg in tags.items()}
for tg, (pr, rl) in vals.items():
    T3.num(f"es_gap_{tg}", 100 * (rl - pr) / rl, ".0f")
```
<!--output-->
```text
NUM es_gap_hist 11
NUM es_gap_norm 25
NUM es_gap_ewma 21
NUM es_gap_garch 7
```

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
