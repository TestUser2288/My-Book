## 6.6 ➕ Going further: copulas and modeling dependence

> 🧭 **Optional section.** It assumes joint distributions and correlation (volume I, chapter 2), simulation by inversion (6.2.4) and, for the end, maximum likelihood estimation. It does not depend on sections 6.3 to 6.5.

> 💡 **Intuition.** Two carriers deliver the shop's parcels. Each has its own delays, sometimes very long ones. But the real risk for the owner is not that *one* carrier has a bad day: it is that **both have a very bad day at the same time** (a strike, a storm, the eve of a holiday), because then she has no fallback left. This risk does not depend only on the distribution of each carrier (the "marginal distributions"), but on how they are **linked**: on the **dependence structure**. Correlation does not sum it up: two pairs of variables can have the same correlation and opposite behavior in the extremes. A **copula** isolates this dependence structure, separately from the marginals, and lets you model it.

### 6.6.1 Correlation does not tell the whole story

Recall (volume I, section 3.1.7) that Pearson's correlation coefficient measures only **linear** dependence, and that it is sensitive to the marginals. **Rank** measures are often preferred, because they do not change when you apply an increasing transformation to one of the variables:

- **Kendall's tau** $\tau$: the probability that two observations are "concordant" (one of them is larger on both variables) minus the probability that they are "discordant";
- **Spearman's rho**: the Pearson correlation of the **ranks**.

*Worked by hand.* Four customers, given as pairs (order value, number of orders): $(10,1)$, $(20,3)$, $(30,2)$ and $(40,4)$. There are $\binom42=6$ pairs. Concordant pairs (both variables move in the same direction): $\{1,2\},\{1,3\},\{1,4\},\{2,4\},\{3,4\}$, so 5. Discordant pair: $\{2,3\}$ (the order value goes up from 20 to 30 but the orders go from 3 to 2), so 1. Hence $\tau=(5-1)/6=0.667$. Spearman's rho for these four customers is 0.8. And if you replace the order values by their logarithm and the numbers of orders by their square (two increasing transformations), tau stays exactly $0.667$, while the Pearson correlation goes from 0.8 to 0.7592.

```python hide
import numpy as np
import pandas as pd
from scipy import stats

order_value = [10, 20, 30, 40]
orders = [1, 3, 2, 4]
print("Kendall's tau:", round(stats.kendalltau(order_value, orders).statistic, 4), "(by hand: 4/6 =", round(4 / 6, 4), ")")
print("Spearman's rho:", round(stats.spearmanr(order_value, orders).statistic, 4))
# invariance under increasing transformations: take the logarithm and the square
print("tau after log and square:", round(stats.kendalltau(np.log(order_value), np.square(orders)).statistic, 4), "(unchanged)")
print("Pearson before:", round(np.corrcoef(order_value, orders)[0, 1], 4), "| after:", round(np.corrcoef(np.log(order_value), np.square(orders))[0, 1], 4), "(changes)")
```
<!--output-->
```text
Kendall's tau: 0.6667 (by hand: 4/6 = 0.6667 )
Spearman's rho: 0.8
tau after log and square: 0.6667 (unchanged)
Pearson before: 0.8 | after: 0.7592 (changes)
```

Kendall's tau is unchanged by any increasing transformation of the variables; the Pearson correlation does change. **What does not move when you transform the marginals is precisely the dependence structure.** The copula is the mathematical object that captures it.

### 6.6.2 Sklar's theorem

> 📐 **The principle: the probability integral transform.** If $X$ has a continuous distribution function $F$, then $U=F(X)$ follows the uniform distribution on $[0,1]$.
>
> *Proof.* For $u\in[0,1]$, $P(F(X)\le u)=P(X\le F^{-1}(u))=F(F^{-1}(u))=u$. This is the converse of the inversion theorem of 6.2.4. $\square$

Going from $X$ to $U=F(X)$ erases the marginal (every continuous variable becomes uniform) but **keeps the rank**, and therefore the dependence.

> 📐 **Definition.** A **copula** is the joint distribution function of a pair $(U,V)$ whose two marginals are uniform on $[0,1]$: $C(u,v)=P(U\le u,\,V\le v)$.
>
> **Sklar's theorem.** For every pair $(X,Y)$ with joint distribution function $H$ and marginals $F,G$, there is a copula $C$ such that
> $$H(x,y)=C\bigl(F(x),\,G(y)\bigr),$$
> unique if $F$ and $G$ are continuous. Conversely, any copula $C$ combined with any marginals $F,G$ defines a joint distribution.

The theorem splits the statement "joint distribution" in two: **(1) the marginals** (how each variable behaves on its own) and **(2) the copula** (the dependence). You can model the two **separately**, then put them together. This is what makes the tool so convenient: you choose a realistic marginal for each variable (for example, a generalized Pareto distribution for delays, as in 6.5) and a copula to link them.

**Three reference copulas (and the Fréchet bounds).** *Independence*: $C(u,v)=uv$. *Perfect positive dependence* (comonotonicity: $V=U$): $C(u,v)=\min(u,v)$. *Perfect negative dependence* ($V=1-U$): $C(u,v)=\max(u+v-1,\,0)$. Every copula is squeezed between the last two: $\max(u+v-1,0)\le C(u,v)\le\min(u,v)$.

### 6.6.3 The Gaussian copula

The idea: take the bivariate normal pair, **erase its normal marginals** (by turning them into uniforms), **keep its dependence**. Let $(Z_1,Z_2)$ be standard normal with correlation $\rho$, and let $\Phi$ be the distribution function of $\mathcal N(0,1)$. Then $(U,V)=(\Phi(Z_1),\Phi(Z_2))$ has uniform marginals; its distribution function is the **Gaussian copula**
$$C_\rho(u,v)=\Phi_2\bigl(\Phi^{-1}(u),\Phi^{-1}(v);\,\rho\bigr).$$
To simulate a pair $(X,Y)$ with marginals $F$ and $G$ and Gaussian dependence: draw $(Z_1,Z_2)$, set $U_i=\Phi(Z_i)$, then $X=F^{-1}(U_1)$ and $Y=G^{-1}(U_2)$ (**inversion**, 6.2.4). Kendall's tau for a Gaussian copula is
$$\tau=\frac2\pi\arcsin\rho\qquad\Longleftrightarrow\qquad\rho=\sin\!\left(\frac{\pi\tau}2\right)\quad(\text{stated without proof}).$$

The Gaussian copula is simple and very widely used, but it has a major flaw: it has **no tail dependence**. When $\rho<1$, the probability that one variable is extreme *given that the other one is* tends to 0 as you go further into the tail. In a nutshell: a Gaussian model assumes that "when things go very badly, they go very badly *separately*".

### 6.6.4 The Clayton copula: dependence in the tails

The **Clayton copula** with parameter $\theta>0$ is
$$C_\theta(u,v)=\bigl(u^{-\theta}+v^{-\theta}-1\bigr)^{-1/\theta}.$$
It satisfies $\tau=\dfrac{\theta}{\theta+2}$ (stated without proof): $\theta\to0$ gives independence, $\theta\to\infty$ perfect dependence. Its special feature is **lower tail dependence**: $\lambda_L=\lim_{q\to0}P(V\le q\mid U\le q)=2^{-1/\theta}>0$. When one of the variables is very small, the other is very small too with a non-negligible probability, even in the far extreme.

> 📐 **How do you simulate it? The Marshall-Olkin algorithm.** Let $V\sim\mathrm{Gamma}(1/\theta,\,\text{rate }1)$ and let $E_1,E_2\sim\mathrm{Exp}(1)$ be independent of $V$ and of each other. Then
> $$U_i=\Bigl(1+\frac{E_i}{V}\Bigr)^{-1/\theta},\quad i=1,2,$$
> is a pair that follows the Clayton copula.
>
> *Proof.* Set $\psi(t)=(1+t)^{-1/\theta}$. This is the Laplace transform of the $\mathrm{Gamma}(1/\theta,1)$ distribution: $\mathbb E[e^{-tV}]=\psi(t)$. Its inverse is $\psi^{-1}(u)=u^{-\theta}-1$. We have $U_i=\psi(E_i/V)$ and $\psi$ is decreasing, so $U_i\le u\iff E_i\ge V\,\psi^{-1}(u)$, and therefore, **given $V$**, $P(U_i\le u\mid V)=\exp(-V\psi^{-1}(u))$. Since the $E_i$ are independent given $V$,
> $$P(U_1\le u_1,U_2\le u_2)=\mathbb E\Bigl[e^{-V\psi^{-1}(u_1)}\,e^{-V\psi^{-1}(u_2)}\Bigr]=\psi\bigl(\psi^{-1}(u_1)+\psi^{-1}(u_2)\bigr)$$
>
> $$=\bigl(u_1^{-\theta}+u_2^{-\theta}-1\bigr)^{-1/\theta}.\ \square$$
> (The factor $V$ is a "common factor": when $V$ is small, both $U_i$ are small **together**. This is exactly the idea of an event that hits both carriers at once.)

To get dependence in the **upper** tail (both variables are large together), we **flip** the copula: if $(U,V)$ follows Clayton, then $(1-U,\,1-V)$ follows the **flipped Clayton copula** (or "survival" Clayton copula), with upper tail dependence $\lambda_U=2^{-1/\theta}$.

### 6.6.5 Two copulas, same tau, opposite behavior in the extremes

Let us fix $\tau=0.5$ (a moderately strong dependence). Then $\rho=\sin(\pi/4)=0.7071$ for the Gaussian copula and $\theta=2\tau/(1-\tau)=2$ for Clayton. We simulate 200,000 pairs from each. The first generator is the very definition of the Gaussian copula (take correlated normals, pass them through $\Phi$); the second is the Marshall-Olkin algorithm above (a common gamma factor $V$, two exponentials):

```python hide
from scipy.stats import norm, kendalltau, multivariate_normal
```

```python
def sim_gauss(rho, n, rng):
    z = rng.multivariate_normal([0, 0], [[1, rho], [rho, 1]], n)
    return norm.cdf(z)

def sim_clayton(theta, n, rng):
    v = rng.gamma(1 / theta, 1.0, n)                      # common factor
    e = rng.exponential(size=(n, 2))
    return (1 + e / v[:, None]) ** (-1 / theta)
```

```python hide
tau = 0.5
rho = np.sin(np.pi * tau / 2)
theta = 2 * tau / (1 - tau)
rng = np.random.default_rng(680)
n = 200_000
ug, uc = sim_gauss(rho, n, rng), sim_clayton(theta, n, rng)
print(f"rho = {rho:.4f}, theta = {theta:.1f}")
print(f"simulated Kendall's tau (on 5,000 points): Gaussian {kendalltau(ug[:5000, 0], ug[:5000, 1]).statistic:.3f} | Clayton {kendalltau(uc[:5000, 0], uc[:5000, 1]).statistic:.3f}")

rows = []
for q in (0.10, 0.05, 0.01):
    z = norm.ppf(q)
    exact_g = multivariate_normal([0, 0], [[1, rho], [rho, 1]]).cdf([z, z])         # C_rho(q, q)
    exact_c = (2 * q ** (-theta) - 1) ** (-1 / theta)                                # C_theta(q, q)
    rows.append({"q": q, "independence q²": f"{q**2:.5f}",
                 "Gaussian: exact": f"{exact_g:.5f}", "Gaussian: simulated": f"{np.mean((ug < q).all(axis=1)):.5f}",
                 "Clayton: exact": f"{exact_c:.5f}", "Clayton: simulated": f"{np.mean((uc < q).all(axis=1)):.5f}",
                 "Clayton / Gaussian": round(exact_c / exact_g, 2)})
print(pd.DataFrame(rows).to_string(index=False))
print(f"\ntail dependence: lambda_L of Clayton = 2^(-1/theta) = {2 ** (-1 / theta):.3f}; that of the Gaussian = 0")
```
<!--output-->
```text
rho = 0.7071, theta = 2.0
simulated Kendall's tau (on 5,000 points): Gaussian 0.500 | Clayton 0.506
   q independence q² Gaussian: exact Gaussian: simulated Clayton: exact Clayton: simulated  Clayton / Gaussian
0.10         0.01000         0.04739             0.04682        0.07089            0.07184                1.50
0.05         0.00250         0.01992             0.01959        0.03538            0.03565                1.78
0.01         0.00010         0.00273             0.00281        0.00707            0.00681                2.59

tail dependence: lambda_L of Clayton = 2^(-1/theta) = 0.707; that of the Gaussian = 0
```

We compare the probability that both variables are simultaneously among the **smallest** 1%, 5% or 10% with the exact formula (the simulated Kendall's tau is 0.500 for the Gaussian and 0.506 for Clayton; $\lambda_L=2^{-1/\theta}=0.707$ for Clayton, 0 for the Gaussian):

| $q$ | independence $q^2$ | Gaussian: exact | Gaussian: simulated | Clayton: exact | Clayton: simulated | Clayton / Gaussian |
|---:|---:|---:|---:|---:|---:|---:|
| 0.10 | 0.01000 | 0.04739 | 0.04682 | 0.07089 | 0.07184 | 1.50 |
| 0.05 | 0.00250 | 0.01992 | 0.01959 | 0.03538 | 0.03565 | 1.78 |
| 0.01 | 0.00010 | 0.00273 | 0.00281 | 0.00707 | 0.00681 | 2.59 |

The exact formulas and the simulations agree. How to read it: with the **same tau** of 0.5, the probability that both variables are *simultaneously* among the smallest 1% is 0.71% with Clayton versus 0.27% with the Gaussian, that is, **2.6 times more** (last column), and the ratio **grows as the event becomes rarer** (1.5 at 10%, 1.8 at 5%, 2.6 at 1%). For reference, under independence this probability would be 0.01%. Here is the picture of the two point clouds: same "average" dependence, very different tails.

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.facecolor": "#fcfcfb",
                     "figure.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
                     "legend.frameon": False, "font.size": 10})

fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.6))
for ax, u_, title, color in zip(axes, (ug[:2500], uc[:2500]), ("Gaussian copula ($\\rho=0.71$)", "Clayton copula ($\\theta=2$)"), (BLUE, ORANGE)):
    ax.scatter(u_[:, 0], u_[:, 1], s=5, color=color, alpha=0.55)
    corner = (u_ < 0.05).all(axis=1)
    ax.scatter(u_[corner, 0], u_[corner, 1], s=11, color=RED)
    ax.plot([0.05, 0.05, 0], [0, 0.05, 0.05], color=RED, lw=0.8)
    ax.set_title(f"{title}\n{corner.sum()} points in the lower corner (red)", fontsize=10)
    ax.set_xlabel("$U$ (rank of the first variable)")
    ax.set_aspect("equal")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.grid(False)
axes[0].set_ylabel("$V$ (rank of the second)")
plt.tight_layout()
plt.savefig("figures/ch06-copulas-gauss-clayton.png", dpi=200, bbox_inches="tight")
plt.close()
```

![Two copulas with the same Kendall's tau (0.5), 2,500 points each, on the rank scale. Left: the Gaussian copula. Right: the Clayton copula, whose points gather in the lower left corner (both variables very small together). The red points are those with both coordinates below 5%.](figures/ch06-copulas-gauss-clayton.png)

> ⚠️ **The lesson of the 2008 crisis.** Before 2008, many financial products (the "CDOs") assessed the risk that many borrowers would default at the same time with a **Gaussian copula**, calibrated on correlations. During the crisis, defaults happened **together** (tail dependence) far more often than the model predicted. The choice of the copula is not a technical detail: it is an assumption about dependence **in the extremes**, precisely where the data are scarcest.

### 6.6.6 Estimating a copula from data

The standard ("semiparametric") procedure:

1. turn each variable into **pseudo-observations** $\hat U_i=\mathrm{rank}(X_i)/(n+1)$ (an estimate of $F(X_i)$ from the rank, which erases the marginal without modeling it);
2. estimate the parameter of the copula, either by **inverting Kendall's tau** (compute $\hat\tau$, then solve $\tau(\theta)=\hat\tau$: $\hat\rho=\sin(\pi\hat\tau/2)$, $\hat\theta=2\hat\tau/(1-\hat\tau)$), or by **maximum likelihood** on the pseudo-observations;
3. **choose** between families with the likelihood (as in 1.4, the AIC counts the parameters; here one one-parameter family faces another, so comparing the log-likelihoods directly is enough).

The likelihood uses the **copula density** $c(u,v)=\partial^2C/\partial u\,\partial v$. For Clayton, it is
$$c_\theta(u,v)=(1+\theta)(uv)^{-\theta-1}(u^{-\theta}+v^{-\theta}-1)^{-2-1/\theta};$$
for the Gaussian, with $x=\Phi^{-1}(u)$ and $y=\Phi^{-1}(v)$, it is
$$c_\rho(u,v)=\dfrac1{\sqrt{1-\rho^2}}\exp\!\Bigl(-\dfrac{\rho^2(x^2+y^2)-2\rho xy}{2(1-\rho^2)}\Bigr).$$
Before tackling a concrete case, let us **test the procedure on simulated data whose copula we know**: we simulate 500 Gaussian pairs, then 500 Clayton pairs (with arbitrary marginals, exponential and log-normal: the ranks erase them), and we ask the procedure to find the right copula:

| data | $\hat\tau$ | $\hat\rho$ | $\hat\theta$ (inversion) | $\hat\theta$ (max. likelihood) | Gaussian log-likelihood | Clayton log-likelihood |
|---|---:|---:|---:|---:|---:|---:|
| Gaussian ($\rho=0.71$) | 0.452 | 0.652 | 1.65 | 1.08 | **137.0** | 85.6 |
| Clayton ($\theta=2$) | 0.564 | 0.774 | 2.58 | 2.34 | 203.4 | **251.5** |

```python hide
from scipy.optimize import minimize_scalar

def pseudo_obs(x, y):
    n_ = len(x)
    return stats.rankdata(x) / (n_ + 1), stats.rankdata(y) / (n_ + 1)

def ll_gauss(u, v, rho_):
    x, y = norm.ppf(u), norm.ppf(v)
    return np.sum(-0.5 * np.log(1 - rho_**2) - (rho_**2 * (x**2 + y**2) - 2 * rho_ * x * y) / (2 * (1 - rho_**2)))

def ll_clayton(u, v, th):
    return np.sum(np.log1p(th) - (th + 1) * (np.log(u) + np.log(v)) - (2 + 1 / th) * np.log(u**-th + v**-th - 1))

def fit_copulas(x, y):
    u, v = pseudo_obs(x, y)
    tau_ = kendalltau(x, y).statistic
    rho_h, th_h = np.sin(np.pi * tau_ / 2), 2 * tau_ / (1 - tau_)
    th_ml = minimize_scalar(lambda t: -ll_clayton(u, v, t), bounds=(0.01, 30), method="bounded").x       # maximum likelihood
    return {"tau": tau_, "rho (inversion)": rho_h, "theta (inversion)": th_h, "theta (max. likelihood)": th_ml,
            "loglik Gaussian": ll_gauss(u, v, rho_h), "loglik Clayton": ll_clayton(u, v, th_h)}

rng = np.random.default_rng(681)
rows = []
for name, u_ in (("Gaussian data (rho = 0.71)", sim_gauss(rho, 500, rng)), ("Clayton data (theta = 2)", sim_clayton(theta, 500, rng))):
    x = -np.log(1 - u_[:, 0])                         # exponential marginal
    y = np.exp(0.5 * norm.ppf(u_[:, 1]))              # log-normal marginal
    r = fit_copulas(x, y)
    rows.append({"data": name, "estimated tau": round(r["tau"], 3), "rho": round(r["rho (inversion)"], 3),
                 "theta (inversion)": round(r["theta (inversion)"], 2), "theta (ML)": round(r["theta (max. likelihood)"], 2),
                 "loglik Gaussian": round(r["loglik Gaussian"], 1), "loglik Clayton": round(r["loglik Clayton"], 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
                      data  estimated tau   rho  theta (inversion)  theta (ML)  loglik Gaussian  loglik Clayton
Gaussian data (rho = 0.71)          0.452 0.652               1.65        1.08            137.0            85.6
  Clayton data (theta = 2)          0.564 0.774               2.58        2.34            203.4           251.5
```

In each case, the family that generated the data gets the **largest log-likelihood**, computed here at the parameters obtained by inverting tau (137.0 versus 85.6 for the Gaussian data; 251.5 versus 203.4 for the Clayton data): the procedure can tell them apart. For the Clayton data, the two estimates of $\theta$ (2.58 by inverting tau, 2.34 by maximum likelihood) are close to the true $\theta=2$, up to sampling error (this sample of 500 points has an empirical tau of 0.56 instead of 0.50). Notice that with the wrong family (Clayton fitted to Gaussian data) the two ways of estimating $\theta$ diverge (1.65 versus 1.08): this is a sign of misspecification. (With 500 points, the difference in log-likelihood is clear; with 50, it would not be.)

### 6.6.7 Two case studies

**A case of weak dependence.** In the file `customers.csv`, are the average order value and the number of orders per year of the buyers linked? Are the customers who buy often also the ones who spend more per order? The number of orders is an integer: many ties make the ranks ambiguous (the copula is not unique for discrete marginals). We **break the ties at random**, a simple and standard trick. Over the 1,740 buyers, Kendall's tau is 0.079 and Spearman's rho 0.118; the log-likelihood is 12.8 for the Gaussian and 3.4 for Clayton. The observed share of customers in the top decile of **both** variables at once is 0.0121, versus 0.0100 under independence and 0.0142 under the fitted Gaussian copula.

```python hide
customers = pd.read_csv("data/customers.csv")
buyers = customers[customers["orders_per_year"] > 0]
rng = np.random.default_rng(682)
x = buyers["average_order"].to_numpy()
y = buyers["orders_per_year"].to_numpy() + rng.uniform(-0.5, 0.5, len(buyers))      # random tie-breaking (integer variable)
u, v = pseudo_obs(x, y)
r = fit_copulas(x, y)
print(f"{len(buyers)} buyers; Kendall's tau = {r['tau']:.3f}; Spearman's rho = {stats.spearmanr(x, y).statistic:.3f}")
print(f"log-likelihood: Gaussian {r['loglik Gaussian']:.1f}, Clayton {r['loglik Clayton']:.1f}")
q = 0.9
obs = np.mean((u > q) & (v > q))
rho_h = r["rho (inversion)"]
model = multivariate_normal([0, 0], [[1, rho_h], [rho_h, 1]]).cdf([-norm.ppf(q), -norm.ppf(q)])   # P(U > q, V > q), by symmetry
print(f"share of customers in the top 10% on BOTH variables: observed {obs:.4f} | independence {(1 - q)**2:.4f} | Gaussian copula {model:.4f}")
```
<!--output-->
```text
1740 buyers; Kendall's tau = 0.079; Spearman's rho = 0.118
log-likelihood: Gaussian 12.8, Clayton 3.4
share of customers in the top 10% on BOTH variables: observed 0.0121 | independence 0.0100 | Gaussian copula 0.0142
```

The dependence is **real but weak** (Kendall's tau of 0.079): the Gaussian copula predicts 1.42% of customers in the top decile of both variables at once, versus 1.00% under independence; the observed frequency (1.21%, or 21 customers out of 1,740) lies between the two, and such a small count cannot settle the matter. Nothing alarming and nothing to exploit: knowing when a dependence is **negligible** is just as important. (In the data generator, the taste for the products, a latent factor, slightly influences both variables.)

**The real problem: two carriers at the same time.** Back to our worry. For 1,500 days, the owner has been recording the average delays of her two carriers (simulated here; seed 683). Carrier A has delays (in days) with a generalized Pareto marginal shifted by 1, $\xi=0.25$, $\sigma=1.5$; carrier B has $\xi=0.20$, $\sigma=2$. **The true dependence** (which the owner does not know) is a **flipped** Clayton copula with $\theta=1.5$: the two carriers are **very late simultaneously** far more often than a Gaussian dependence would suggest. She fits both families and computes the probability that *on the same day* both delays exceed their own 99th percentile. Over the 1,500 simulated days, the mean delays are 2.94 days for A and 3.39 for B (maxima: 23.1 and 31.4). The estimated Kendall's tau is 0.416, hence $\hat\rho=0.608$ for the Gaussian and $\hat\theta=1.42$ for Clayton; the log-likelihoods are 332.6 (Gaussian), 11.0 (Clayton, lower tail) and 431.7 (flipped Clayton, upper tail).

```python hide
def gpd_inv(u_, xi_, sg):                                  # inverse distribution function of the GPD shifted by 1 (6.5)
    return 1 + sg / xi_ * ((1 - u_) ** (-xi_) - 1)

theta_v = 1.5
rng = np.random.default_rng(683)
n_d = 1500
u_true = 1 - sim_clayton(theta_v, n_d, rng)                 # flipped Clayton: dependence in the upper tail
A = gpd_inv(u_true[:, 0], 0.25, 1.5)
B = gpd_inv(u_true[:, 1], 0.20, 2.0)
print(f"{n_d} days; mean delay A: {A.mean():.2f} d, B: {B.mean():.2f} d; maximum delay A: {A.max():.1f} d, B: {B.max():.1f} d")

u, v = pseudo_obs(A, B)
tau_h = kendalltau(A, B).statistic
rho_h, th_h = np.sin(np.pi * tau_h / 2), 2 * tau_h / (1 - tau_h)
ll_g = ll_gauss(u, v, rho_h)
ll_cf = ll_clayton(1 - u, 1 - v, th_h)                     # flipped Clayton: apply the Clayton density to (1 - u, 1 - v)
ll_c = ll_clayton(u, v, th_h)                               # Clayton not flipped, for comparison
print(f"estimated Kendall's tau: {tau_h:.3f}  ->  rho = {rho_h:.3f} (Gaussian); theta = {th_h:.2f} (Clayton)")
print(f"log-likelihood: Gaussian {ll_g:.1f} | Clayton (lower tail) {ll_c:.1f} | flipped Clayton (upper tail) {ll_cf:.1f}")
```
<!--output-->
```text
1500 days; mean delay A: 2.94 d, B: 3.39 d; maximum delay A: 23.1 d, B: 31.4 d
estimated Kendall's tau: 0.416  ->  rho = 0.608 (Gaussian); theta = 1.42 (Clayton)
log-likelihood: Gaussian 332.6 | Clayton (lower tail) 11.0 | flipped Clayton (upper tail) 431.7
```

Comparing the log-likelihoods points unambiguously to the **flipped Clayton**, the right family: it beats the Gaussian by about a hundred units of log-likelihood (431.7 versus 332.6), while the "classic" Clayton (dependence in the lower tail, which is the wrong side) is by far the worst of the three (11.0). The resulting $\hat\theta=1.42$ is close to the true 1.5. Now for the calculation that matters, the probability that both delays exceed their 99th percentile on the same day, under each model (same marginals, only the copulas differ):

| model | probability | times more than independence | once every… (days) |
|---|---:|---:|---:|
| independence | 0.00010 | 1.0 | 10,000 |
| fitted Gaussian copula | 0.00193 | 19.3 | 518 |
| fitted flipped Clayton | 0.00615 | 61.5 | 163 |
| **truth** ($\theta=1.5$) | 0.00630 | 63.0 | 159 |
| observed over the 1,500 days | 0.00533 | 53.3 | 188 |

```python hide
qq = 0.99
# P(both delays exceed their 99th percentile) under each model (identical marginals: only the copulas differ)
p_indep = (1 - qq) ** 2
p_gauss = multivariate_normal([0, 0], [[1, rho_h], [rho_h, 1]]).cdf([-norm.ppf(qq), -norm.ppf(qq)])
p_clay_flip = (2 * (1 - qq) ** (-th_h) - 1) ** (-1 / th_h)              # fitted model: P(U>q,V>q) = C_theta(1-q, 1-q) for the flipped Clayton
p_true = (2 * (1 - qq) ** (-theta_v) - 1) ** (-1 / theta_v)             # truth
p_emp = np.mean((u > qq) & (v > qq))

rows = [("independence", p_indep), ("fitted Gaussian copula", p_gauss), ("fitted flipped Clayton", p_clay_flip),
        ("TRUTH (theta = 1.5)", p_true), ("observed over the 1,500 days", p_emp)]
tab = pd.DataFrame({"model": [r_[0] for r_ in rows], "P(2 extreme delays same day)": [f"{r_[1]:.5f}" for r_ in rows],
                    "times independence": [round(r_[1] / p_indep, 1) for r_ in rows],
                    "once every… (days)": [round(1 / r_[1]) for r_ in rows]})
print(tab.to_string(index=False))
```
<!--output-->
```text
                       model P(2 extreme delays same day)  times independence  once every… (days)
                independence                      0.00010                 1.0               10000
      fitted Gaussian copula                      0.00193                19.3                 518
      fitted flipped Clayton                      0.00615                61.5                 163
         TRUTH (theta = 1.5)                      0.00630                63.0                 159
observed over the 1,500 days                      0.00533                53.3                 188
```

This is the central lesson of the section. With identical marginals and identical **overall** dependence (same tau), the fitted Gaussian copula predicts double extreme delays **3.3 times less often** than the truth: one day in 518 versus one day in 159. For the owner, this is the difference between "a day like that every 17 months" and "a day like that every 5 months". And compared with independence (one day in 10,000), the two dependence models announce a risk 19 to 62 times larger: ignoring the dependence would be far worse still. The fitted flipped Clayton (one day in 163) is almost on top of the truth (one day in 159). This calculation is essentially a **joint tail** calculation, and it depends only on the **copula**, not on the marginals (each threshold is a percentile of its own marginal). (Direct observation over 1,500 days contains only 8 such days, a frequency of 0.53%: the Clayton model predicted 9.2 of them, the Gaussian copula 2.9. Eight events are enough to cast doubt on the Gaussian copula, but too few to estimate the probability precisely, which illustrates why we **model** the dependence rather than only counting rare events.)

> ⚠️ **Limits.** (1) **Tail dependence is very hard to estimate**: it rests on the few extreme points. Choosing a family by its overall likelihood (which is dominated by the center of the data) is no guarantee about the tails. (2) One-parameter copulas have a rigid form of dependence; for **more than two variables**, people use "vines" (chains of two-variable copulas) and richer models. (3) The dependence can **change over time** (crisis periods have their own structure): a model estimated on a calm period says nothing about the crisis. (4) Copulas describe an **association**, not causation (chapter 7).

> ✅ **Key takeaways (6.6).**
> - Pearson's correlation captures only linear dependence; **Kendall's tau** and **Spearman's rho** are **rank** measures, invariant under increasing transformations.
> - **Sklar's theorem**: every joint distribution $=$ **marginals** $+$ a **copula** ($H=C(F,G)$). The two are modeled separately.
> - The copula is the joint distribution of the **normalized ranks** $U=F(X)$ (probability integral transform).
> - **Gaussian**: no tail dependence. **Clayton**: lower tail dependence ($\lambda_L=2^{-1/\theta}$); its **flipped** version gives upper tail dependence.
> - A copula is estimated on **pseudo-observations** (ranks divided by $n+1$), by inverting tau or by maximum likelihood; **validate the procedure on simulated data** whose copula is known.
> - **With the same tau, different copulas behave very differently in the extremes**: the probability of simultaneously rare events depends almost entirely on the copula. This is the main risk of a default (Gaussian) choice.

> 📒 **Practice.** Workbook, chapter 6: application 6.6, exercise 6.14.
