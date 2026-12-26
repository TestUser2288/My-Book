## 5.1 Censoring and survival functions

> 💡 **Intuition.** A duration is a number like any other, except on one point: **we do not always have time to wait for the end**. When the study stops, some customers are still there. For them, we do not know the full duration, but we do know something precious: *it is longer than the one observed*. The whole of survival analysis consists in **using this partial information without distorting it**.

### 5.1.1 A problem that the mean cannot solve

Let us start small, with eight customers that the owner followed in her notebook. For each one, she wrote down the number of months during which she observed them, and whether she saw them **leave** (they never ordered again) or whether they were **still there** when she closed her notebook.

| Customer | Months observed | Situation |
|---|---|---|
| A | 3 | left |
| B | 5 | left |
| C | 6 | still there (**censored**) |
| D | 8 | left |
| E | 10 | still there (**censored**) |
| F | 12 | left |
| G | 14 | still there (**censored**) |
| H | 14 | still there (**censored**) |

How long does a "typical" customer stay loyal? Three answers come naturally, and **all three are wrong**.

```python hide
import numpy as np
import pandas as pd

customers8 = pd.DataFrame({
    "customer": list("ABCDEFGH"),
    "months":   [3, 5, 6, 8, 10, 12, 14, 14],
    "left":     [1, 1, 0, 1, 0, 1, 0, 0],      # 1 = departure observed, 0 = censored
})
print("(1) mean of all observed durations         :", customers8["months"].mean())
print("(2) mean of the customers who left only    :", customers8.loc[customers8["left"] == 1, "months"].mean())
print("(3) customers who left / customers observed:", customers8["left"].mean())
```
<!--output-->
```text
(1) mean of all observed durations         : 9.0
(2) mean of the customers who left only    : 7.0
(3) customers who left / customers observed: 0.5
```

- **(1) Average everything.** This treats C, E, G and H as if they had left at the moment we stopped watching them. But they are still there: their true duration is **longer** than the one written down. The mean of 9 months is therefore **too low**.
- **(2) Keep only the customers who left.** We throw away the censored customers, as if they had never existed. But these are precisely the ones who **stay the longest**. We keep only the early departures: the mean of 7 months is **even lower**.
- **(3) Count the proportion of departures.** Half of the customers left, but this proportion depends on **how long we watched**. With a notebook closed later, the proportion would be larger; it does not measure any property of the customer.

A drawing makes the situation crystal clear. Each row is a customer; the line stops when we stop observing them; a solid dot marks a departure, an open circle a customer **still present**, whose story continues outside the frame.

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
fig, ax = plt.subplots(figsize=(7.2, 3.4))
for i, (name, m, p) in enumerate(zip(customers8["customer"], customers8["months"], customers8["left"])):
    y = len(customers8) - i
    ax.plot([0, m], [y, y], color="#898781", lw=1.6, zorder=1)
    if p == 1:
        ax.scatter(m, y, s=70, color=ORANGE, zorder=3)
    else:
        ax.scatter(m, y, s=70, facecolor="white", edgecolor=BLUE, linewidth=2, zorder=3)
        ax.annotate("", xy=(m + 1.6, y), xytext=(m + 0.3, y), arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.4))
ax.set_yticks(range(1, 9))
ax.set_yticklabels(list("HGFEDCBA"))
ax.set_xlabel("months since signup")
ax.set_xlim(0, 17)
ax.text(1.0, 8.9, "● observed departure", color=ORANGE, fontsize=9, va="bottom")
ax.text(6.0, 8.9, "○ still a customer when the notebook closed: censored", color=BLUE, fontsize=9, va="bottom")
ax.set_ylim(0.3, 9.6)
ax.grid(axis="y", visible=False)
plt.tight_layout()
plt.savefig("figures/ch05-censored-customers.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Eight customers followed: one line per customer, a solid dot for an observed departure, an open circle and an arrow for a customer still present (censored duration).](figures/ch05-censored-customers.png)

> ⚠️ **A censored duration is not a missing value.** We do not delete it, and we do not treat the observed duration as the full one. It says: "*this person survived at least until then*". That is exactly the information that the methods of this chapter exploit.

**Measuring the error.** With eight customers, we cannot know what is "right". So let us run a **controlled experiment**, which is possible because we are simulating: we create 5,000 customers whose **true durations we know** (a Weibull distribution, which we will define in 5.1.3), then we "observe" them by cutting the study at some moment between 6 and 60 months after their signup (the experiment is detailed in the workbook, application 5.1).

```python hide
from math import gamma, log

rng = np.random.default_rng(51)
n, k, scale = 5000, 1.35, 36.0
T_true = scale * rng.weibull(k, n)                   # complete durations (unknown in practice)
C = rng.uniform(6, 60, n)                            # possible length of observation for each customer
y = np.minimum(T_true, C)                            # what we see
left = (T_true <= C).astype(int)

true_mean = scale * gamma(1 + 1 / k)
print(f"share of censored customers             : {100 * (1 - left.mean()):.1f}%")
print(f"TRUE mean duration (exact formula)      : {true_mean:.1f} months")
print(f"(1) mean of all observed durations      : {y.mean():.1f} months")
print(f"(2) mean of the customers who left only : {y[left == 1].mean():.1f} months")
```
<!--output-->
```text
share of censored customers             : 44.8%
TRUE mean duration (exact formula)      : 33.0 months
(1) mean of all observed durations      : 21.5 months
(2) mean of the customers who left only : 18.5 months
```

The truth is **33 months**; the two naive means give about 21.5 and 18.5, that is **between a third and almost a half too low**. Neither converges to the right value as we add data: they are **biased estimators**, in the sense of Volume I (section 3.2). The methods of this chapter correct this bias.

### 5.1.2 The vocabulary

Let us set the notation, which will serve until the end of the chapter. For each customer $i$:

- $T_i$ is the **true duration** (the time between the **origin** and the **event**), usually unknown;
- $C_i$ is the **censoring time**: the time between the origin and the moment we stop observing;
- what we **see** is the pair $(Y_i, \delta_i)$ with
$$Y_i=\min(T_i, C_i),\qquad \delta_i=\begin{cases}1&\text{if } T_i\le C_i\ \text{(event observed)}\\0&\text{if } T_i> C_i\ \text{(censored)}\end{cases}$$

In our file, `tenure_months` is $Y$ and `churn` is $\delta$. Three choices, often forgotten, properly define a survival study:

1. **The event**: here, "the customer stops buying". It must be defined precisely (in the simulated file, the column is given; in real life, we decide, for example, "no purchase for 6 months").
2. **The time origin**: here, the signup date. Each customer has *their own* clock, which starts at *their* signup; this is what lets us compare customers who arrived on different dates.
3. **The unit**: the month.

### 5.1.3 Three functions to describe a duration

Let $T$ be a (positive) duration with cumulative distribution function $F(t)=P(T\le t)$ and density $f(t)$. We define three objects. They are equivalent, but each one sheds light on a different aspect.

**The survival function.**
$$S(t)=P(T>t)=1-F(t)$$
This is the proportion of customers still there at time $t$. It equals 1 at $t=0$, decreases, and tends to 0 (if everyone eventually leaves).

**The hazard** (also called the *hazard rate*):
$$h(t)=\lim_{\Delta t\to 0}\frac{P(t\le T<t+\Delta t\mid T\ge t)}{\Delta t}=\frac{f(t)}{S(t)}$$
This is the **departure rate, at time $t$, among those who are still there**. It is not a probability (it can exceed 1, and it is measured "per month"): it is a speed. If $h(10)=0.03$ per month, a customer still present in the tenth month has about a 3% chance of leaving within the following month.

**The cumulative hazard**:
$$H(t)=\int_0^t h(u)\,du$$
This is the "total risk" accumulated since the origin.

> 📐 **The three functions are linked: $S(t)=e^{-H(t)}$.** Start from $f=-S'$, because $S=1-F$ and $F'=f$. Then
> $$h(t)=\frac{f(t)}{S(t)}=-\frac{S'(t)}{S(t)}=-\frac{d}{dt}\ln S(t).$$
> Integrate from 0 to $t$, using $S(0)=1$, so $\ln S(0)=0$:
> $$H(t)=\int_0^t h(u)\,du=-\ln S(t)+\ln S(0)=-\ln S(t),\qquad\text{hence}\qquad S(t)=e^{-H(t)}.$$
> Knowing one of the three functions is therefore enough to recover the other two: $f(t)=h(t)\,e^{-H(t)}$.

**Worked by hand: constant hazard.** Suppose that, every month, a customer who is still present has the same chance of leaving: $h(t)=\lambda=0.03$ per month. Then $H(t)=0.03\,t$ and $S(t)=e^{-0.03t}$: the **exponential** distribution of Volume I. After 12 months, $S(12)=e^{-0.36}\approx0.698$: 70% of the customers are still there. The median satisfies $S(t)=0.5$, that is $t=\ln 2/0.03\approx23.1$ months. The mean is $1/\lambda\approx33.3$ months.

```python hide
lam = 0.03
print("S(12)  =", round(np.exp(-lam * 12), 4))
print("median =", round(np.log(2) / lam, 2), "months")
print("mean   =", round(1 / lam, 2), "months")
```
<!--output-->
```text
S(12)  = 0.6977
median = 23.1 months
mean   = 33.33 months
```

A constant hazard has a remarkable (and very restrictive) property: the exponential distribution is **memoryless**. A customer who has been there for 30 months has *exactly* the same chance of leaving next month as a customer who arrived yesterday. Is that realistic? In practice, rarely: the first months of a commercial relationship are often the riskiest (people try, are disappointed, and leave), or, on the contrary, the hazard increases with time (weariness, wear). We need a more flexible family.

**The Weibull distribution** generalizes the exponential with a **shape** parameter $k>0$ and a **scale** parameter $\sigma>0$:
$$h(t)=\frac{k}{\sigma}\Big(\frac t\sigma\Big)^{k-1},\qquad H(t)=\Big(\frac t\sigma\Big)^{k},\qquad S(t)=\exp\!\Big[-\Big(\frac t\sigma\Big)^{k}\Big].$$
The hazard is **decreasing** if $k<1$, **constant** if $k=1$ (this is the exponential, with $\lambda=1/\sigma$), **increasing** if $k>1$. The median is $\sigma(\ln 2)^{1/k}$ and the mean $\sigma\,\Gamma(1+1/k)$.

```python hide
import matplotlib.pyplot as plt

t = np.linspace(0.01, 60, 400)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
shapes = [(0.7, AQUA, "k = 0.7: decreasing hazard"), (1.0, BLUE, "k = 1: constant hazard"),
          (1.35, ORANGE, "k = 1.35: increasing hazard"), (2.0, VIOLET, "k = 2: increasing faster")]
for kk, color, name in shapes:
    h = (kk / 36) * (t / 36) ** (kk - 1)
    S = np.exp(-(t / 36) ** kk)
    ax1.plot(t, h, color=color, label=name)
    ax2.plot(t, S, color=color)
ax1.set_ylim(0, 0.12)
ax1.set_xlabel("months since signup")
ax1.set_ylabel("hazard h(t), per month")
ax1.set_title("The hazard: four shapes")
ax1.legend(fontsize=8, loc="upper center")
ax2.set_xlabel("months since signup")
ax2.set_ylabel("survival S(t)")
ax2.set_title("The corresponding survival (σ = 36 months)")
ax2.axhline(0.5, color="#c3c2b7", lw=0.8, ls="--")
plt.tight_layout()
plt.savefig("figures/ch05-hazard-shapes.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Four Weibull distributions with the same scale (36 months): on the left the hazard, on the right the corresponding survival curve. The dashed line marks the median (S = 0.5).](figures/ch05-hazard-shapes.png)

Notice that the four survival curves cross at the same point, at $t=\sigma=36$ months, where they all equal $e^{-1}\approx0.37$: this follows from $S(\sigma)=\exp[-(\sigma/\sigma)^k]=e^{-1}$, whatever $k$ is. We can then read the effect of the shape: at equal scale, a hazard that **rises** (k > 1) lets almost all customers survive at the beginning, then makes them leave in large numbers later, whereas a hazard that **falls** (k < 1) eliminates many of them early and leaves a loyal core.

> 📐 **The mean duration is the area under the survival curve: $E[T]=\int_0^\infty S(t)\,dt$.** To see it, write $T=\int_0^\infty \mathbf 1_{\{T>t\}}\,dt$ (the integral of the function that equals 1 as long as $t<T$ is $T$). The expected value of the integral is the integral of the expected value (Fubini's theorem, valid here because everything is positive):
> $$E[T]=\int_0^\infty E\big[\mathbf 1_{\{T>t\}}\big]\,dt=\int_0^\infty P(T>t)\,dt=\int_0^\infty S(t)\,dt.$$
> This formula will be our compass: estimating the mean duration means estimating **the area under the survival curve**.

Numerical check for the Weibull ($k=1.35$, $\sigma=36$): the area under $S$ is 33.01 months, exactly the value of the formula $\sigma\,\Gamma(1+1/k)$; the median is $\sigma(\ln2)^{1/k}\approx27.4$ months.

```python hide
from scipy.integrate import quad

area, _ = quad(lambda s: np.exp(-(s / 36) ** 1.35), 0, np.inf)
print("area under S(t)        :", round(area, 3))
print("formula σ Γ(1 + 1/k)   :", round(36 * gamma(1 + 1 / 1.35), 3))
print("median σ (ln 2)^(1/k)  :", round(36 * log(2) ** (1 / 1.35), 2), "months")
```
<!--output-->
```text
area under S(t)        : 33.012
formula σ Γ(1 + 1/k)   : 33.012
median σ (ln 2)^(1/k)  : 27.44 months
```

### 5.1.4 The different kinds of censoring

We have talked about "right" censoring without defining it precisely. There are several kinds, and you need to recognize them because they are not handled in the same way.

| Type | What we know | Example for the shop |
|---|---|---|
| **Right** | $T > c$: the event had not happened by the end of the observation | a customer who signed up in March 2025, still active in December |
| **Left** | $T < c$: the event had *already* happened before the first observation | we discover in 2025 that a customer in the database has bought nothing since an unknown date, before the study |
| **Interval** | $a < T \le b$ | a yearly survey: "the customer was still there in 2023, gone in 2024" |

Do not confuse censoring with **truncation** (or **late entry**): a customer who joined the loyalty program in 2022, although they had been a customer since 2018, is observed only from 2022 on. Those who left *before* 2022 never appear in the database. Censoring keeps the individual in the sample; truncation makes them **disappear** if they did not "survive until entry". The risk sets must then be corrected (we will do this in section 5.2, with late entries). In our file, all customers are observed **from their signup**: there is no truncation, and the only censoring is on the right.

For right censoring, we also distinguish:

- **administrative** censoring (type I): the study stops on a date fixed in advance, here December 31, 2025;
- **random** censoring: individuals leave the study for a reason of their own (moving house, lost contact, death from another cause);
- **type II** censoring: we stop when a fixed number of events is reached (common in industrial testing).

> 📐 **The assumption of non-informative censoring.** All the theory that follows assumes that **censoring is independent of the duration**: knowing that a customer is censored at $c$ must say nothing about their risk of leaving just after $c$. In other words, the customers still under observation at time $c$ are **representative** of all those who would still be there at $c$. For administrative censoring, this is plausible (the date of December 31 does not depend on the customers). For a loss to follow-up, it is often **false**: a customer who stops answering may be precisely in the process of leaving. This assumption is **not testable** with the data alone; it has to be defended with knowledge of the field.

Let us look at what our file contains: what share of the censored durations is purely administrative?

```python hide
c = pd.read_csv("data/customers.csv")
c["signup_date"] = pd.to_datetime(c["signup_date"])
c["possible_followup"] = (pd.Timestamp("2025-12-31") - c["signup_date"]).dt.days / 30.4375

censored = c[c["churn"] == 0]
admin = (censored["tenure_months"] - censored["possible_followup"]).abs() < 0.01
print("customers:", len(c), "| observed departures:", int(c["churn"].sum()), "| censored:", len(censored))
print("administratively censored (observed until 2025-12-31):", int(admin.sum()))
print("censored before the end (lost to follow-up)          :", int((~admin).sum()))
print("possible follow-up: from", round(c["possible_followup"].min(), 1), "to", round(c["possible_followup"].max(), 1), "months")
```
<!--output-->
```text
customers: 2000 | observed departures: 977 | censored: 1023
administratively censored (observed until 2025-12-31): 660
censored before the end (lost to follow-up)          : 363
possible follow-up: from 6.0 to 84.0 months
```

About **two thirds** of the censored durations (660 out of 1,023) are purely administrative: these customers are still there on December 31, 2025. The remaining third (363) are **losses to follow-up**: customers who drop out of observation before the end without any departure being seen (change of address, account closed by mistake, lost contact…). So this is not a detail. The possible follow-up ranges from 6 months (signed up in June 2025) to 84 months (signed up in January 2019).

What should we do with these losses to follow-up? We will treat them, as any standard analysis does, as **non-informative** censoring. Here, this is justified by a reason that we know because we are simulating: they are independent of the duration by construction. In a real study, this would be **an assumption to discuss**: if the customers "lost to follow-up" were in fact customers who leave without telling us, treating them as censored would *overestimate* survival. A classic sensitivity analysis consists in recounting them as departures (the worst case) to bracket the truth.

### 5.1.5 The likelihood with censoring

How do we estimate parameters when some of the durations are censored? By **maximum likelihood** (Volume I, section 3.2), provided we write each customer's contribution correctly.

- A customer whose departure is **observed** at $y_i$ contributes the density $f(y_i)$: "the duration is exactly $y_i$".
- A customer **censored** at $y_i$ contributes $S(y_i)=P(T>y_i)$: "the duration is longer than $y_i$".

For independent durations, the likelihood of the parameter $\theta$ of the distribution of $T$ is therefore:
$$L(\theta)=\prod_{i=1}^{n} f(y_i;\theta)^{\delta_i}\;S(y_i;\theta)^{1-\delta_i}=\prod_{i=1}^n h(y_i;\theta)^{\delta_i}\,S(y_i;\theta),$$
since $f=h\,S$. Taking the logarithm and using $\ln S=-H$:
$$\boxed{\ \ell(\theta)=\sum_{i=1}^n\Big[\delta_i\ln h(y_i;\theta)-H(y_i;\theta)\Big]\ }$$
The distribution of the censoring time $C$ does not appear: under the independence assumption, it does not depend on $\theta$ and factors out of the likelihood. This is the form that we will use in sections 5.3 (Cox partial likelihood) and 5.4 (parametric models).

**A first calculation: the constant departure rate.** For the exponential distribution, $h=\lambda$ and $H(y)=\lambda y$:
$$\ell(\lambda)=D\ln\lambda-\lambda\sum_i y_i,\qquad D=\sum_i\delta_i\ \text{(number of departures)}.$$
Differentiating, $\ell'(\lambda)=D/\lambda-\sum y_i=0$, so
$$\hat\lambda=\frac{D}{\sum_i y_i}=\frac{\text{number of observed departures}}{\text{total months of exposure}}.$$
The denominator is the **exposure**, in "customer-months": each customer, whether they left or were censored, contributes **all** the time they spent under observation. The second derivative $-D/\lambda^2$ gives the standard error $\hat\lambda/\sqrt D$.

On our eight customers: $D=4$ departures and $\sum y_i=3+5+6+8+10+12+14+14=72$ customer-months, so $\hat\lambda=4/72\approx0.056$ per month. The estimated mean duration is $1/\hat\lambda=18$ months and the median $18\ln2\approx12.5$ months. A numerical optimizer finds the same $\hat\lambda$ for the eight customers; let us now apply the formula to the 2,000 customers.

```python hide
from scipy.optimize import minimize_scalar

def exp_log_likelihood(lam, y, d):
    return d.sum() * np.log(lam) - lam * y.sum()

y8, d8 = customers8["months"].to_numpy(float), customers8["left"].to_numpy()
opt = minimize_scalar(lambda l: -exp_log_likelihood(l, y8, d8), bounds=(1e-4, 1), method="bounded")
print(f"8 customers: λ̂ optimizer = {opt.x:.4f} | formula D/Σy = {d8.sum() / y8.sum():.4f}")

y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()
lam_hat = d.sum() / y.sum()
se = lam_hat / np.sqrt(d.sum())
print(f"2000 customers: D = {d.sum()}, exposure = {y.sum():,.0f} customer-months")
print(f"λ̂ = {lam_hat:.5f} per month  (95% CI: {lam_hat - 1.96 * se:.5f} to {lam_hat + 1.96 * se:.5f})")
print(f"estimated mean duration 1/λ̂ = {1 / lam_hat:.1f} months | median ln2/λ̂ = {np.log(2) / lam_hat:.1f} months")
print("for comparison: naive mean of all durations =", round(y.mean(), 1), "months")
```
<!--output-->
```text
8 customers: λ̂ optimizer = 0.0556 | formula D/Σy = 0.0556
2000 customers: D = 977, exposure = 46,761 customer-months
λ̂ = 0.02089 per month  (95% CI: 0.01958 to 0.02220)
estimated mean duration 1/λ̂ = 47.9 months | median ln2/λ̂ = 33.2 months
for comparison: naive mean of all durations = 23.4 months
```

On the 2,000 customers: $D=977$ departures for $46{,}761$ customer-months of exposure, so $\hat\lambda=0.0209$ per month (95% CI: 0.0196 to 0.0222), an estimated mean duration of $1/\hat\lambda=47.9$ months and a median of $\ln2/\hat\lambda=33.2$ months. For comparison, the naive mean of all durations is 23.4 months.

The exponential estimate gives a mean duration of about 48 months, more than double the naive mean (23 months). Does that make it reliable? It rests on a very strong assumption: a **constant** hazard. If the true hazard increases or decreases, the estimate is biased. So we need a method that **does not assume the shape of the hazard**: that is the subject of the next section.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 to 5.3.

> ✅ **Key takeaways**
> - A duration is **right-censored** when the event had not happened by the end of the observation: we only know that $T>y$. It is not a missing value.
> - Neither the mean of all durations, nor the mean of the events alone, nor the proportion of events measures the true mean duration: all three summaries are **biased** by censoring.
> - Three functions describe a duration: $S(t)=P(T>t)$, the hazard $h(t)=f/S$ and the cumulative hazard $H(t)$, linked by $S(t)=e^{-H(t)}$; and $E[T]=\int_0^\infty S(t)\,dt$.
> - The Weibull distribution offers a decreasing, constant or increasing hazard depending on its shape $k$; the exponential is the case $k=1$ (memoryless).
> - The likelihood with censoring is $\ell=\sum[\delta_i\ln h(y_i)-H(y_i)]$; for a constant hazard, $\hat\lambda=D/\sum y_i$ (events per month of exposure).
> - All the theory assumes **non-informative** censoring (independent of the duration): an assumption that can be defended, but not tested.
