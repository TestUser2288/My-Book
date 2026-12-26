## 5.5 ➕ Going further: competing risks

> 🧭 **Optional section.** It extends the chapter to the case where **several events** can end the duration and rule each other out. Sections 5.1 to 5.4 can be read without it.

> 💡 **Intuition.** So far, there was only one way to "exit": the customer left, or we had not yet seen them leave. But in the life of a shop, an account can also be **closed by force** (unpaid bills, suspected fraud, invalid address). Once an exit of this kind happens, the customer **can no longer leave voluntarily**: the two events are in **competition**, and the first to arrive eliminates the other. If we forget this competition, we overestimate the probability of each cause.

### 5.5.1 Two ways to exit

Back to the shop. A customer can:

- **cause 1: leave voluntarily** (they stop ordering and unsubscribe);
- **cause 2: have their account closed by force** (a payment incident, for example).

We observe only one of these events, **the first**. Let $T_1$ and $T_2$ be the "potential" durations until each cause (the second is never observed if the first happens before it); the observed duration is $T=\min(T_1,T_2)$ (or the censoring time, as before) and the **cause** is the one that wins.

The objects of 5.1 generalize:

- the **cause-specific hazard** of cause $k$, the rate of exit through cause $k$ among those still there:
$$h_k(t)=\lim_{\Delta t\to0}\frac{P(t\le T<t+\Delta t,\ \text{cause}=k\mid T\ge t)}{\Delta t};$$
- the total hazard $h(t)=h_1(t)+h_2(t)$: the hazards **add up**, and so the survival ("remaining a customer, whatever the cause of exit") is
$$S(t)=\exp\!\Big[-\int_0^t\big(h_1(u)+h_2(u)\big)du\Big]=\exp\big[-H_1(t)-H_2(t)\big];$$
- the **cumulative incidence function** (CIF) of cause $k$: the **probability** of having exited *through cause $k$* by time $t$,
$$\boxed{\ F_k(t)=P(T\le t,\ \text{cause}=k)=\int_0^t h_k(u)\,S(u)\,du\ }$$

> 📐 **Why this formula?** To exit through cause $k$ **between** $u$ and $u+du$, two things are needed: still being there at $u$ (probability $S(u)$), then exiting through cause $k$ at that moment (probability $h_k(u)\,du$). We add up over all moments. The crucial point is that **$S(u)$ is the *overall* survival**: it depends on *both* hazards. The probability of one cause therefore depends on the other. Moreover, since every customer is in one of three states (still there, exited through 1, exited through 2),
> $$S(t)+F_1(t)+F_2(t)=1\quad\text{at every moment.}$$

### 5.5.2 Why "1 − Kaplan-Meier" misleads

The temptation is to treat cause 2 as mere *censoring*: "to estimate voluntary departure, we count forced closures as customers lost to follow-up". And then to estimate the probability of leaving voluntarily by $1-\hat S_{KM}(t)$. This is **wrong**: it estimates the probability of voluntary departure *in an imaginary world where no forced closure would exist*, a world that we have never observed. Let us see it on ten customers.

| Customer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Month | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 |
| Outcome | left (1) | closed (2) | left (1) | censored | closed (2) | left (1) | censored | left (1) | closed (2) | censored |

**The Aalen-Johansen estimator** of the CIF of cause $k$ applies the previous formula in a "step" version:
$$\hat F_k(t)=\sum_{j:\,t_j\le t}\hat S(t_{j}^{-})\,\frac{d_{kj}}{n_j}$$
where $n_j$ is the size of the risk set at $t_j$, $d_{kj}$ the number of exits through cause $k$ at $t_j$, and $\hat S(t_j^-)$ the **overall** Kaplan-Meier survival (all causes combined) just before $t_j$. Let us compute it by hand:

| $t_j$ | $n_j$ | $d_{1j}$ | $d_{2j}$ | $\hat S(t_j^-)$ | added to $\hat F_1$ | $\hat F_1$ | added to $\hat F_2$ | $\hat F_2$ | $\hat S(t_j)$ |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 10 | 1 | 0 | 1.000 | $1/10=0.100$ | 0.100 | 0 | 0 | 0.900 |
| 3 | 9 | 0 | 1 | 0.900 | 0 | 0.100 | $0.9/9=0.100$ | 0.100 | 0.800 |
| 4 | 8 | 1 | 0 | 0.800 | $0.8/8=0.100$ | 0.200 | 0 | 0.100 | 0.700 |
| 6 | 6 | 0 | 1 | 0.700 | 0 | 0.200 | $0.7/6=0.117$ | 0.217 | 0.583 |
| 7 | 5 | 1 | 0 | 0.583 | $0.583/5=0.117$ | 0.317 | 0 | 0.217 | 0.467 |
| 9 | 3 | 1 | 0 | 0.467 | $0.467/3=0.156$ | 0.472 | 0 | 0.217 | 0.311 |
| 10 | 2 | 0 | 1 | 0.311 | 0 | 0.472 | $0.311/2=0.156$ | 0.372 | 0.156 |

(The censored customers of months 5, 8 and 12 reduce $n_j$ without producing a row.) At the end, $0.156+0.472+0.372=1$: the property $S+F_1+F_2=1$ holds. Let us compare with the "1 − KM" obtained by treating the closures as censoring.

```python hide
import numpy as np
import pandas as pd

def cumulative_incidence(t, cause):
    """Aalen-Johansen. t: durations, cause: 0 = censored, 1, 2, ... Returns (times, overall survival, [CIF of each cause])."""
    t, cause = np.asarray(t, float), np.asarray(cause, int)
    tj = np.unique(t[cause > 0])
    ys = np.sort(t)
    n_ = len(t) - np.searchsorted(ys, tj, side="left")                          # risk set
    causes = sorted(set(cause[cause > 0]))
    dk = [np.array([np.sum((t == u) & (cause == k)) for u in tj]) for k in causes]
    S = np.cumprod(1 - sum(dk) / n_)                                            # overall survival (all-cause Kaplan-Meier)
    S_before = np.concatenate([[1.0], S[:-1]])                                  # S(t_j^-)
    return tj, S, [np.cumsum(S_before * d_ / n_) for d_ in dk]

t10 = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 12.])
c10 = np.array([1, 2, 1, 0, 2, 1, 0, 1, 2, 0])
tj10, S10, (F1_10, F2_10) = cumulative_incidence(t10, c10)
print(pd.DataFrame({"t_j": tj10, "S": S10, "F1": F1_10, "F2": F2_10, "S + F1 + F2": S10 + F1_10 + F2_10}).round(3).to_string(index=False))

# naive "1 - KM": cause 2 is treated as censoring
tj_n, S_n, (F1_naive,) = cumulative_incidence(t10, np.where(c10 == 1, 1, 0))
print(f"\n1 - KM (cause 2 treated as censoring) at t = 9: {1 - S_n[-1]:.3f}   |   correct cumulative incidence F1(9) = {F1_10[5]:.3f}")
```
<!--output-->
```text
 t_j     S    F1    F2  S + F1 + F2
 2.0 0.900 0.100 0.000          1.0
 3.0 0.800 0.100 0.100          1.0
 4.0 0.700 0.200 0.100          1.0
 6.0 0.583 0.200 0.217          1.0
 7.0 0.467 0.317 0.217          1.0
 9.0 0.311 0.472 0.217          1.0
10.0 0.156 0.472 0.372          1.0

1 - KM (cause 2 treated as censoring) at t = 9: 0.580   |   correct cumulative incidence F1(9) = 0.472
```

The "1 − KM" gives 0.58 for the probability of voluntary departure by 9 months, whereas the correct cumulative incidence is 0.47. It is **too large**: it acts as if the customers whose accounts have already been closed (in months 3 and 6) had remained exposed to voluntary departure.

> ⚠️ **Competing risks do not add up like 1 − KM values.** With the wrong method, the sum of the two exit "probabilities" can exceed 1, which is absurd. With cumulative incidences, the sum $F_1+F_2$ is always $1-S\le1$.

### 5.5.3 A simulation with a known truth

To see all this at full scale, let us simulate 6,000 customers with two causes. We choose the hazards so that:

- **cause 1 (voluntary departure)**: the duration follows a Weibull distribution (shape 1.3), lengthened by the welcome offer (offer drawn at random);
- **cause 2 (forced closure)**: a **constant** hazard of 0.6% per month, multiplied by 2.2 for customers who arrived through Social, and with **no effect of the offer**;
- censoring is uniform between 12 and 72 months.

```python hide
rng = np.random.default_rng(55)
n = 6000
offer = rng.integers(0, 2, n)
social = (rng.random(n) < 0.45).astype(int)
k1 = 1.3
scale1 = 40 * np.exp(0.40 * offer)                         # the offer delays voluntary departure by 49% (exp(0.40))
T1 = scale1 * rng.weibull(k1, n)                           # potential duration until voluntary departure
rate2 = 0.006 * np.exp(0.8 * social)                         # forced closure: constant rate, x 2.2 for Social
T2 = rng.exponential(1 / rate2)
C = rng.uniform(12, 72, n)
t_obs = np.minimum.reduce([T1, T2, C])
cause = np.where(C <= np.minimum(T1, T2), 0, np.where(T1 <= T2, 1, 2))
rc = pd.DataFrame({"duration": t_obs, "cause": cause, "offer": offer, "social": social})
rc.to_csv("data/ch05-competing-risks.csv", index=False)          # file read again by R below
print("counts by outcome (0 = censored):", rc["cause"].value_counts().sort_index().to_dict())

tj, S, (F1, F2) = cumulative_incidence(rc["duration"], rc["cause"])
def a(t, tab): return tab[np.searchsorted(tj, t, side="right") - 1]
horizons = (12, 24, 36, 48)
tj_1, S_1, (F1_naive,) = cumulative_incidence(rc["duration"], np.where(rc["cause"] == 1, 1, 0))     # cause 2 treated as censoring
print(pd.DataFrame({"S (still a customer)": [a(t, S) for t in horizons],
                    "F1 (voluntary departure)": [a(t, F1) for t in horizons],
                    "F2 (forced closure)": [a(t, F2) for t in horizons],
                    "naive 1 - KM (cause 1)": [F1_naive[np.searchsorted(tj_1, t, side='right') - 1] for t in horizons]},
                   index=[f"{t} months" for t in horizons]).round(3).to_string())
```
<!--output-->
```text
counts by outcome (0 = censored): {0: 2079, 1: 2655, 2: 1266}
           S (still a customer)  F1 (voluntary departure)  F2 (forced closure)  naive 1 - KM (cause 1)
12 months                 0.762                     0.143                0.095                   0.151
24 months                 0.538                     0.299                0.163                   0.335
36 months                 0.367                     0.422                0.211                   0.494
48 months                 0.251                     0.514                0.235                   0.627
```

Counts by outcome: 2,079 censored customers, 2,655 voluntary departures, 1,266 forced closures.

| Horizon | $\hat S$ (still a customer) | $\hat F_1$ (voluntary departure) | $\hat F_2$ (forced closure) | naive "1 − KM" (cause 1) |
|---|---:|---:|---:|---:|
| 12 months | 0.762 | 0.143 | 0.095 | 0.151 |
| 24 months | 0.538 | 0.299 | 0.163 | 0.335 |
| 36 months | 0.367 | 0.422 | 0.211 | 0.494 |
| 48 months | 0.251 | 0.514 | 0.235 | 0.627 |


These estimates agree with those of **R** (`cmprsk::cuminc`, which reads the file `data/ch05-competing-risks.csv` written by the simulation) and of `lifelines`, called like this:

```r hide
library(cmprsk)
rc <- read.csv("data/ch05-competing-risks.csv")
ci <- cuminc(rc$duration, rc$cause)
print(round(timepoints(ci, c(12, 24, 36, 48))$est, 4))
```
<!--output-->
```text
        12     24     36     48
1 1 0.1428 0.2993 0.4217 0.5141
1 2 0.0948 0.1629 0.2109 0.2350
```

```python hide
from lifelines import AalenJohansenFitter

aj1 = AalenJohansenFitter(calculate_variance=False, seed=1).fit(rc["duration"], rc["cause"], event_of_interest=1)
print("lifelines, F1 at the horizons:", [round(float(aj1.cumulative_density_.loc[:t].iloc[-1, 0]), 4) for t in horizons])
print("by hand,   F1 at the horizons:", [round(float(a(t, F1)), 4) for t in horizons])
```
<!--output-->
```text
lifelines, F1 at the horizons: [0.1428, 0.2993, 0.4217, 0.5141]
by hand,   F1 at the horizons: [0.1428, 0.2993, 0.4217, 0.5141]
```

```python
from lifelines import AalenJohansenFitter

aj = AalenJohansenFitter(calculate_variance=False, seed=1).fit(rc["duration"], rc["cause"], event_of_interest=1)
print(round(float(aj.cumulative_density_.loc[:36].iloc[-1, 0]), 4))      # incidence of voluntary departure at 36 months
```
<!--output-->
```text
0.4217
```


The three methods give the same incidences (0.4217 at 36 months, for example). Look at the last column of the table: the naive "1 − KM" systematically **overestimates** the probability of voluntary departure (for example 0.49 against 0.42 at 36 months, and 0.63 against 0.51 at 48 months). The simulation even lets us compare with the **truth**: for a given group, $F_k(t)=\int_0^th_k(u)S(u)\,du$ is evaluated with a numerical integral, mixing the customers from Social (45%) and from the other channels.

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
u = np.linspace(0, 100, 20001)
du = u[1] - u[0]

def true_cif(off):
    """True CIFs of the two causes for the group 'off', averaged over the share of Social (45%)."""
    scale = 40 * np.exp(0.40 * off)
    h1 = (k1 / scale) * (u / scale) ** (k1 - 1)
    H1 = (u / scale) ** k1
    F1_v = np.zeros_like(u); F2_v = np.zeros_like(u)
    for soc, weight in ((0, 0.55), (1, 0.45)):
        l2 = 0.006 * np.exp(0.8 * soc)
        S_v = np.exp(-H1 - l2 * u)
        F1_v += weight * np.cumsum(h1 * S_v) * du
        F2_v += weight * np.cumsum(l2 * S_v) * du
    return F1_v, F2_v

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for off, color, name in [(0, VIOLET, "without offer"), (1, AQUA, "with offer")]:
    g = rc[rc["offer"] == off]
    tj_g, S_g, (F1_g, F2_g) = cumulative_incidence(g["duration"], g["cause"])
    v1, v2 = true_cif(off)
    for ax, F_g, v in ((axes[0], F1_g, v1), (axes[1], F2_g, v2)):
        ax.step(np.concatenate([[0], tj_g]), np.concatenate([[0], F_g]), where="post", color=color, lw=2, label=name + " (estimated)")
        ax.plot(u, v, color=color, lw=1.2, ls=":", label=name + " (true)")
axes[0].set_title("Cause 1: voluntary departure")
axes[1].set_title("Cause 2: forced closure")
for ax in axes:
    ax.set_xlim(0, 70); ax.set_xlabel("months since signup")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
axes[0].set_ylabel("cumulative probability (incidence)")
axes[0].set_ylim(0, 0.8)
plt.tight_layout()
plt.savefig("figures/ch05-competing-risks.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Estimated (solid lines) and true (dotted lines) cumulative incidences of the two causes of exit, by welcome offer: on the left voluntary departure, on the right forced closure.](figures/ch05-competing-risks.png)

Look at **cause 2**, on the right. The offer has *no effect on the hazard of closure* (we simulated it that way). And yet the two curves do not coincide: customers with the offer have a **higher** incidence of closure (Gray's test, below, rejects the equality of the two curves with $p\approx3\times10^{-4}$). Why? Because they leave voluntarily less often, and so **remain exposed longer** to the risk of closure. The probability of one cause depends on the other: this is competition.

### 5.5.4 Modeling: two questions, two models

We can run a regression on each cause in two ways, which answer **two different questions**.

**The cause-specific Cox model.** We fit a Cox model for cause $k$, treating the exits through the *other* causes as censoring. The coefficients are ratios of **cause-specific hazards**: *"among the customers still there, how does the variable change the rate of exit through cause $k$?"*. This is the right question for **understanding the mechanism** (does the offer reduce voluntary departure?).

**The Fine and Gray model.** It models the **subdistribution hazard** directly: the rate of exit through cause $k$ among those who *have not yet experienced cause $k$* (those who experienced the other cause stay in the risk set, with a weight that decreases). The coefficient then describes the effect of the variable **on the CIF** itself. This is the right question for **predicting probabilities** (what share of our customers will leave voluntarily within three years?).

```python hide
from statsmodels.duration.hazard_regression import PHReg

covariates = rc[["offer", "social"]]
for k in (1, 2):
    m = PHReg(rc["duration"], covariates, status=(rc["cause"] == k).astype(int), ties="efron").fit()
    tab = pd.DataFrame({"cause-specific HR": np.exp(m.params), "95% CI low": np.exp(m.params - 1.96 * m.bse),
                        "95% CI high": np.exp(m.params + 1.96 * m.bse), "p": m.pvalues}, index=["offer", "social"])
    print(f"Cause-specific Cox model: cause {k}")
    print(tab.round(3).to_string(), "\n")
```
<!--output-->
```text
Cause-specific Cox model: cause 1
        cause-specific HR  95% CI low  95% CI high      p
offer               0.584       0.540        0.631  0.000
social              0.974       0.901        1.053  0.504 

Cause-specific Cox model: cause 2
        cause-specific HR  95% CI low  95% CI high      p
offer               1.033       0.925        1.154  0.565
social              2.316       2.066        2.595  0.000 
```

```r hide
cov <- cbind(offer = rc$offer, social = rc$social)
for (k in 1:2) {
  f <- crr(rc$duration, rc$cause, cov, failcode = k, cencode = 0)
  cat("Fine-Gray, cause", k, "\n")
  print(round(summary(f)$conf.int[, c(1, 3, 4)], 3))      # exp(coef) and its 95% CI
  cat("\n")
}
print(cuminc(rc$duration, rc$cause, group = rc$offer)$Tests)
```
<!--output-->
```text
Fine-Gray, cause 1 
       exp(coef)  2.5% 97.5%
offer      0.604 0.560 0.652
social     0.792 0.733 0.855

Fine-Gray, cause 2 
       exp(coef)  2.5% 97.5%
offer      1.219 1.091 1.361
social     2.280 2.036 2.554

      stat           pv df
1 170.5141 0.0000000000  1
2  12.9234 0.0003244992  1
```

Let us read these two families of results together.

- **Cause 1 (voluntary departure).** The offer reduces the hazard specific to cause 1: $\widehat{\mathrm{HR}}\approx0.58$ (95% CI: 0.54 to 0.63), which recovers the programmed effect ($e^{-0.40\times1.3}\approx0.59$; see the AFT ↔ proportional hazards conversion in 5.4.2). The Fine and Gray model gives a subdistribution hazard ratio of the same order (about 0.60): the reduction in hazard translates into a reduction in incidence.
- **Cause 2 (forced closure).** Customers from **Social** have a cause-specific hazard multiplied by about **2.3** (95% CI: 2.07 to 2.60; the programmed value is $e^{0.8}\approx2.2$). And the **offer** has **no effect on the hazard** of closure: HR $=1.03$ (95% CI: 0.93 to 1.15). But in the Fine and Gray model, the offer **significantly increases the incidence** of cause 2: subdistribution hazard ratio of about **1.22** (95% CI: 1.09 to 1.36). This is exactly the competition effect shown by the figure: the offer does not change the hazard of closure but, by keeping customers longer, it exposes them longer to this risk.
- **Social and cause 1: the trap.** In the cause-specific model, Social has **no effect** on voluntary departure: HR $=0.97$ (95% CI: 0.90 to 1.05), and that is the truth. But in the Fine and Gray model, its subdistribution hazard ratio is **0.79** (95% CI: 0.73 to 0.86), **significantly below 1**: customers from Social have a *lower cumulative incidence of voluntary departure*. It is not that they are more loyal: they are **more often eliminated first** by forced closure, which prevents them from leaving voluntarily. The Fine and Gray coefficient mixes the direct effect on the cause with the effect of the competition.

> 💡 **Which question are you asking?**
> - *"Why do customers leave?"* (etiology, mechanism): **cause-specific models**. They show the effect of each variable on each cause, all else being equal.
> - *"How many customers will be lost through each cause?"* (prognosis, planning): **cumulative incidences** (Aalen-Johansen) and the **Fine and Gray model**.
> - When in doubt, present **both**, with their interpretations.

### 5.5.5 Pitfalls

> ⚠️ **The independence of the causes cannot be tested.** We can only observe the first of the two durations $T_1,T_2$: their **joint** distribution is not identifiable from the data. The cause-specific model does not need this assumption to estimate the *cause-specific hazards*; but any sentence of the kind "what would happen if we abolished forced closure?" does need it, and it is unverifiable. This is the deep reason why "$1-\mathrm{KM}$" makes no sense here.

> ⚠️ **Do not declare cause 2 "censored" to compute a probability.** This is valid for estimating a *hazard*, never for estimating a *cumulative probability*. If you want a probability, use the cumulative incidence.

> ⚠️ **Composite event.** Another option is to group the causes together ("any exit, voluntary or forced") and to apply the methods of sections 5.1 to 5.4: this is legitimate if the question is about "remaining a customer" and not about the mechanism. In that case, it is safer to **say so**.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercise 5.12.

> ✅ **Key takeaways**
> - With several **competing** causes of exit, we observe only the first. The cause-specific hazards $h_k$ add up; $S=e^{-H_1-H_2}$; the **CIF** of cause $k$ is $F_k(t)=\int_0^th_k(u)S(u)\,du$ and $S+F_1+F_2=1$.
> - **1 − Kaplan-Meier** (with the other causes treated as censoring) **overestimates** the probability of a cause. Use the **Aalen-Johansen** estimator $\hat F_k(t)=\sum_{t_j\le t}\hat S(t_j^-)\,d_{kj}/n_j$.
> - The **cause-specific Cox model** estimates the effect on the **hazard** (mechanism); the **Fine and Gray** model estimates the effect on the **cumulative incidence** (prognosis). The two can diverge: a variable with no direct effect on a cause can change its incidence through competition.
> - The dependence between causes is not identifiable: avoid sentences such as "if the other cause did not exist".
