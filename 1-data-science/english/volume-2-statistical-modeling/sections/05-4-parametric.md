## 5.4 Parametric duration models

> 💡 **Intuition.** The Cox model is elegant because it says nothing about the shape of the baseline hazard. But this silence has a price: we can say nothing **beyond** what we observed. The owner would like to know how much a customer brings in *in total*, including during the years to come that nobody has lived through yet. To extrapolate, we have to **bet on a shape** for the distribution. Parametric models make this bet: they describe the duration with a known distribution (exponential, Weibull, log-normal…) whose parameters depend on the customer's characteristics. In exchange for the bet, we get smooth curves, mean durations, extrapolations, and more precise estimates *if the shape is right*.

### 5.4.1 The accelerated failure time model

Parametric models are most naturally written on the **logarithm of the duration** (the logarithm turns a positive, skewed quantity into a more symmetric one, as in the linear regression at the start of this volume):
$$\boxed{\ \ln T=\mu(x)+\sigma\,W,\qquad \mu(x)=x^\top\gamma\ }$$
where $W$ is a random variable with a **fixed** distribution (the "noise") and $\sigma>0$ a **scale** parameter. This is the **accelerated failure time** (AFT) model. The choice of the distribution of $W$ determines the family:

| Distribution of $W$ | Distribution of $T$ | $S(t\mid x)$, with $z=(\ln t-\mu)/\sigma$ | Shape of the hazard $h(t)$ |
|---|---|---|---|
| $\sigma=1$, extreme value | **exponential** | $\exp(-e^{z})$ | constant |
| extreme value (Gumbel for the minimum) | **Weibull** | $\exp(-e^{z})$ | monotonic: increasing if $\sigma<1$, decreasing if $\sigma>1$ |
| normal | **log-normal** | $1-\Phi(z)$ | rises then falls |
| logistic | **log-logistic** | $1/(1+e^{z})$ | rises then falls (or only falls if $\sigma\ge1$) |

(We recognize the Weibull form of 5.1.3, with **shape** $k=1/\sigma$ and **scale** $e^{\mu}$.)

**Interpretation: the "acceleration".** Write $T=e^{x^\top\gamma}\,T_0$, where $T_0=e^{\sigma W}$ is the duration of a "reference" customer ($x=0$). A customer with characteristics $x$ lives **$e^{x^\top\gamma}$ times as long**: the covariates **speed up or slow down the clock**:
$$S(t\mid x)=S_0\big(t\,e^{-x^\top\gamma}\big).$$
The factor $e^{\gamma_j}$ is the **acceleration factor**: if it is 1.37 for the welcome offer, everything happens as if time passed 1.37 times more slowly for a customer who received it; their **median** duration (and their mean duration) is 37% longer. This language speaks more clearly than the hazard ratio: *"the offer makes the relationship 37% longer"*.

> ⚠️ **Watch the direction of the coefficients.** In an AFT model, a **positive** coefficient means a **longer** duration (protective). In the Cox model, a **positive** coefficient means a **higher** hazard (harmful). The signs are opposite! To compare what Cox does with what an AFT model does, we have to convert (we will do so in 5.4.2).

### 5.4.2 The Weibull: both "proportional hazards" and "accelerated time"

Among all distributions, the Weibull has a unique property: it belongs to **both** families. Let us show it. With $k=1/\sigma$ and $\lambda(x)=e^{x^\top\gamma}$,
$$S(t\mid x)=\exp\!\Big[-\Big(\frac{t}{\lambda(x)}\Big)^{k}\Big],\qquad H(t\mid x)=\Big(\frac{t}{\lambda(x)}\Big)^{k}=t^{k}\,e^{-k\,x^\top\gamma}.$$
Differentiate to get the hazard:
$$h(t\mid x)=k\,t^{k-1}\,e^{-k\,x^\top\gamma}=\underbrace{k\,t^{k-1}}_{h_0(t)}\ \cdot\ e^{x^\top\beta}\qquad\text{with}\quad\boxed{\ \beta=-k\,\gamma=-\gamma/\sigma\ }.$$
This is exactly the form of the Cox model, with an **imposed** baseline hazard $h_0(t)=kt^{k-1}$. The coefficients of the two models can be deduced from each other. It makes an excellent consistency test: *if the data are really Weibull, a Cox model and a Weibull AFT model must give the same effects*.

### 5.4.3 Maximum likelihood, written by hand

For an AFT model, the likelihood with censoring (5.1.5) is written with $z_i=(\ln y_i-x_i^\top\gamma)/\sigma$, $f_W$ the density and $S_W$ the survival function of $W$:
$$\ell(\gamma,\sigma)=\sum_i\Big[\delta_i\big(\ln f_W(z_i)-\ln\sigma-\ln y_i\big)+(1-\delta_i)\ln S_W(z_i)\Big].$$
(The density of $T=e^{\mu+\sigma W}$ is $f_W(z)/(\sigma t)$: this is the usual change of variable.) For the Weibull, $\ln f_W(z)=z-e^z$ and $\ln S_W(z)=-e^z$; for the log-normal, $f_W=\varphi$ and $S_W=1-\Phi$; for the log-logistic, $\ln f_W(z)=z-2\ln(1+e^z)$ and $\ln S_W(z)=-\ln(1+e^z)$. We programmed these three likelihoods, maximized them numerically and computed the standard errors from the numerical **Hessian** of $-\ell$ (the inverse of the information, as in Volume I, section 3.2): the code is in the workbook, application 5.5. Here is the Weibull fit on the 2,000 customers.

```python hide
import numpy as np
import pandas as pd
from math import gamma as Gamma
from scipy import stats
from scipy.optimize import minimize
from statsmodels.tools.numdiff import approx_hess3

c = pd.read_csv("data/customers.csv")
y, d = c["tenure_months"].to_numpy(), c["churn"].to_numpy()
X = pd.get_dummies(c[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float)
Xc = np.column_stack([np.ones(len(c)), X.to_numpy()])            # first column: constant
names = ["(constant)"] + list(X.columns)

def aft_log_likelihood(theta, y, d, X, dist):
    """theta = (gamma_0..gamma_p, ln sigma). Returns the log-likelihood (with right censoring)."""
    gam, sigma = theta[:-1], np.exp(theta[-1])
    z = (np.log(y) - X @ gam) / sigma
    if dist == "weibull":
        lf, ls = z - np.exp(z), -np.exp(z)
    elif dist == "lognormal":
        lf, ls = stats.norm.logpdf(z), stats.norm.logsf(z)
    elif dist == "loglogistic":
        lf, ls = z - 2 * np.log1p(np.exp(z)), -np.log1p(np.exp(z))
    return np.sum(d * (lf - np.log(sigma) - np.log(y)) + (1 - d) * ls)

def fit_aft(dist, y, d, X, fixed_sigma=None):
    """Maximum likelihood. fixed_sigma=1 gives the exponential (Weibull with sigma = 1)."""
    p = X.shape[1]
    if fixed_sigma is None:
        f = lambda t: -aft_log_likelihood(t, y, d, X, dist)
        t0 = np.concatenate([[np.log(y.mean())], np.zeros(p - 1), [0.0]])
    else:
        f = lambda t: -aft_log_likelihood(np.concatenate([t, [np.log(fixed_sigma)]]), y, d, X, dist)
        t0 = np.concatenate([[np.log(y.mean())], np.zeros(p - 1)])
    r = minimize(f, t0, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 20000, "maxfev": 20000})
    r = minimize(f, r.x, method="BFGS")                                   # refinement
    H = approx_hess3(r.x, f)
    return {"theta": r.x, "cov": np.linalg.inv(H), "ll": -r.fun, "k": len(r.x)}

fits = {dist: fit_aft(dist, y, d, Xc) for dist in ("weibull", "lognormal", "loglogistic")}
fits["exponential"] = fit_aft("weibull", y, d, Xc, fixed_sigma=1.0)

wb = fits["weibull"]
se = np.sqrt(np.diag(wb["cov"]))
tab = pd.DataFrame({"gamma": wb["theta"][:-1], "SE": se[:-1], "acceleration factor e^gamma": np.exp(wb["theta"][:-1])}, index=names)
print(tab.round(4).to_string())
sigma = np.exp(wb["theta"][-1])
print(f"\nsigma = {sigma:.4f}  ->  shape k = 1/sigma = {1 / sigma:.4f}   (SE of ln sigma: {se[-1]:.4f})")
print(f"log-likelihood = {wb['ll']:.3f}")
```
<!--output-->
```text
                              gamma      SE  acceleration factor e^gamma
(constant)                   3.5257  0.0970                      33.9765
welcome_offer                0.3132  0.0489                       1.3678
age                          0.0102  0.0023                       1.0102
acquisition_channel_Social  -0.4799  0.0636                       0.6188
acquisition_channel_Website -0.2452  0.0671                       0.7825

sigma = 0.7563  ->  shape k = 1/sigma = 1.3223   (SE of ln sigma: 0.0253)
log-likelihood = -4657.378
```

| Parameter | $\gamma$ | Standard error | Acceleration factor $e^{\gamma}$ |
|---|---:|---:|---:|
| constant | 3.5257 | 0.0970 | 33.98 |
| welcome offer | 0.3132 | 0.0489 | 1.368 |
| age (per year) | 0.0102 | 0.0023 | 1.010 |
| Social channel (ref. Shop) | −0.4799 | 0.0636 | 0.619 |
| Website channel (ref. Shop) | −0.2452 | 0.0671 | 0.783 |

The estimated scale is $\hat\sigma=0.7563$, that is a shape $k=1/\hat\sigma=1.3223$ (log-likelihood: $-4{,}657.38$).


These results are identical to those of **R** (`survreg`, the reference) and `lifelines`: same coefficients, same scale, same log-likelihood.

```r hide
w_r <- survreg(Surv(tenure_months, churn) ~ welcome_offer + age + acquisition_channel, data = customers, dist = "weibull")
print(summary(w_r))
```
<!--output-->
```text

Call:
survreg(formula = Surv(tenure_months, churn) ~ welcome_offer + 
    age + acquisition_channel, data = customers, dist = "weibull")
                             Value Std. Error      z       p
(Intercept)                 3.5257     0.0970  36.34 < 2e-16
welcome_offer               0.3132     0.0489   6.40 1.5e-10
age                         0.0102     0.0023   4.43 9.3e-06
acquisition_channelSocial  -0.4799     0.0636  -7.55 4.4e-14
acquisition_channelWebsite -0.2452     0.0671  -3.66 0.00026
Log(scale)                 -0.2794     0.0253 -11.04 < 2e-16

Scale= 0.756 

Weibull distribution
Loglik(model)= -4657.4   Loglik(intercept only)= -4714.4
	Chisq= 114.02 on 4 degrees of freedom, p= 1e-23 
Number of Newton-Raphson Iterations: 6 
n= 2000 
```

```python hide
from lifelines import WeibullAFTFitter

df_ll = pd.concat([c[["tenure_months", "churn"]], X], axis=1)
ll_w = WeibullAFTFitter().fit(df_ll, "tenure_months", "churn")
print("lifelines: coefficients of lambda_:", ll_w.params_["lambda_"].round(4).to_dict())
print(f"lifelines: rho = ln k = {ll_w.params_[('rho_', 'Intercept')]:.4f} (by hand: -ln sigma = {-wb['theta'][-1]:.4f}); log-likelihood {ll_w.log_likelihood_:.3f}")
```
<!--output-->
```text
lifelines: coefficients of lambda_: {'acquisition_channel_Social': -0.4799, 'acquisition_channel_Website': -0.2452, 'age': 0.0102, 'welcome_offer': 0.3132, 'Intercept': 3.5257}
lifelines: rho = ln k = 0.2794 (by hand: -ln sigma = 0.2794); log-likelihood -4657.378
```

With `lifelines`, the fit takes three lines (`df_ll` gathers the duration, the observed departure and the explanatory variables):

```python
from lifelines import WeibullAFTFitter

aft = WeibullAFTFitter().fit(df_ll, "tenure_months", "churn")
print(aft.params_["lambda_"].round(3))                      # gamma coefficients of ln(duration)
```
<!--output-->
```text
covariate
acquisition_channel_Social    -0.480
acquisition_channel_Website   -0.245
age                            0.010
welcome_offer                  0.313
Intercept                      3.526
dtype: float64
```


How to read it:

- **Welcome offer**: acceleration factor $e^{0.313}\approx1.37$: the lifetime of a customer who received it is **37% longer** (at equal age and channel).
- **Channel**: compared with the shop, a customer who arrived through Social has a lifetime **38% shorter** ($e^{-0.48}\approx0.62$) and a customer who arrived through the website, **22% shorter** ($e^{-0.245}\approx0.78$).
- **Age**: each additional year lengthens the duration by about 1%.
- **Shape**: $k\approx1.32>1$: the hazard **increases** with tenure, which confirms what the comparison of Kaplan-Meier with the exponential showed (5.2.2).

**The cross-check with Cox.** Let us convert these AFT coefficients into hazard coefficients with $\beta=-\gamma/\sigma$ and compare them with the Cox model of section 5.3:

```python hide
beta_ph = -wb["theta"][1:-1] / sigma
cox_coef = np.array([-0.40612, -0.01363, 0.63508, 0.32580])          # section 5.3.3 (Breslow)
print(pd.DataFrame({"Converted Weibull (-gamma/sigma)": beta_ph, "Cox (5.3.3)": cox_coef}, index=names[1:]).round(4).to_string())
```
<!--output-->
```text
                             Converted Weibull (-gamma/sigma)  Cox (5.3.3)
welcome_offer                                         -0.4141      -0.4061
age                                                   -0.0135      -0.0136
acquisition_channel_Social                             0.6346       0.6351
acquisition_channel_Website                            0.3242       0.3258
```

| Variable | Converted Weibull ($-\gamma/\sigma$) | Cox (5.3.3) |
|---|---:|---:|
| welcome offer | −0.4141 | −0.4061 |
| age | −0.0135 | −0.0136 |
| Social channel | 0.6346 | 0.6351 |
| Website channel | 0.3242 | 0.3258 |


The two series are almost identical: the data are indeed compatible with a Weibull. The standard errors are close too (about 0.065 for the offer in both cases, converting the AFT one with $0.0489/0.756$). When the parametric shape is right, we might hope for a gain in precision over Cox; here it is negligible: with 977 departures, the baseline hazard is already estimated very precisely, and Cox loses almost nothing.

### 5.4.4 Choosing between several distributions

All these models have the same number of parameters except the exponential (one fewer); we can therefore compare them with the **likelihood** and the **Akaike criterion** (AIC $=2k-2\ell$, see section 1.4 of this volume; smaller = better).

```python hide
rows = []
for dist, r in fits.items():
    rows.append({"distribution": dist, "parameters": r["k"], "log-likelihood": round(r["ll"], 2), "AIC": round(2 * r["k"] - 2 * r["ll"], 2)})
print(pd.DataFrame(rows).sort_values("AIC").to_string(index=False))

# Likelihood ratio test: exponential (sigma = 1) versus Weibull
lr = 2 * (fits["weibull"]["ll"] - fits["exponential"]["ll"])
print(f"\nexponential versus Weibull: chi2 = {lr:.1f} (1 df), p = {stats.chi2.sf(lr, 1):.1e}")
```
<!--output-->
```text
distribution  parameters  log-likelihood     AIC
     weibull           6        -4657.38 9326.76
 loglogistic           6        -4663.73 9339.45
   lognormal           6        -4697.20 9406.40
 exponential           5        -4710.58 9431.17

exponential versus Weibull: chi2 = 106.4 (1 df), p = 6.0e-25
```

```r hide
for (dist in c("weibull", "lognormal", "loglogistic", "exponential")) {
  f <- survreg(Surv(tenure_months, churn) ~ welcome_offer + age + acquisition_channel, data = customers, dist = dist)
  cat(sprintf("%-12s log-likelihood = %.3f   AIC = %.2f\n", dist, f$loglik[2], AIC(f)))
}
```
<!--output-->
```text
weibull      log-likelihood = -4657.378   AIC = 9326.76
lognormal    log-likelihood = -4697.200   AIC = 9406.40
loglogistic  log-likelihood = -4663.725   AIC = 9339.45
exponential  log-likelihood = -4710.583   AIC = 9431.17
```

| Distribution | Parameters | Log-likelihood | AIC |
|---|---:|---:|---:|
| **Weibull** | 6 | −4,657.38 | **9,326.76** |
| log-logistic | 6 | −4,663.73 | 9,339.45 |
| log-normal | 6 | −4,697.20 | 9,406.40 |
| exponential | 5 | −4,710.58 | 9,431.17 |

The likelihood ratio test of the exponential against the Weibull gives $\chi^2=106.4$ (1 degree of freedom, $p=6\times10^{-25}$).


The **Weibull** is clearly the best; the log-logistic comes second (13 AIC points behind), the log-normal third, the exponential last. The likelihood ratio test rejects the exponential overwhelmingly: the hazard is not constant. The values agree with R's.

An AIC compares models **with each other**; it does not say whether the best one is *good*. To judge the fit, we use the **Cox-Snell residuals**.

> 📐 **Cox-Snell residuals.** If $T$ has survival function $S$, then $S(T)$ follows a uniform distribution (probability integral transform), and so $H(T)=-\ln S(T)$ follows an **exponential distribution with parameter 1**. For a correct model, the residuals $r_i=\hat H(y_i\mid x_i)$ behave like a **censored** sample from an exponential(1) distribution. We therefore estimate the cumulative hazard of these residuals with Kaplan-Meier (keeping the censoring, $\delta_i$): the plot of this cumulative hazard against $r$ must follow the **diagonal**.

Let us put side by side the overall comparison (marginal survival predicted by each model, against Kaplan-Meier) and the Cox-Snell residuals, for the Weibull and for the exponential:

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"

def aft_survival(t, mu, sigma, dist):
    z = (np.log(t) - mu) / sigma
    return {"weibull": lambda: np.exp(-np.exp(z)), "lognormal": lambda: stats.norm.sf(z), "loglogistic": lambda: 1 / (1 + np.exp(z))}[dist]()

def marginal_survival(t_grid, theta, dist, Xmat):
    mu, sg = Xmat @ theta[:-1], np.exp(theta[-1])
    return np.array([aft_survival(t, mu, sg, dist).mean() for t in t_grid])

def km_simple(t, dd):
    tj = np.unique(t[dd == 1])
    ys, ev = np.sort(t), np.sort(t[dd == 1])
    n_ = len(t) - np.searchsorted(ys, tj, side="left")
    dj_ = np.searchsorted(ev, tj, side="right") - np.searchsorted(ev, tj, side="left")
    return tj, np.cumprod(1 - dj_ / n_)

grid = np.linspace(0.5, 84, 150)
tj_km, S_km = km_simple(y, d)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
ax1.step(np.concatenate([[0], tj_km]), np.concatenate([[1], S_km]), where="post", color="#52514e", lw=2.2, label="Kaplan-Meier")
for dist, color, name in [("weibull", ORANGE, "Weibull"), ("loglogistic", AQUA, "log-logistic"),
                          ("lognormal", VIOLET, "log-normal")]:
    ax1.plot(grid, marginal_survival(grid, fits[dist]["theta"], dist, Xc), color=color, lw=1.6, label=name)
th_e = np.concatenate([fits["exponential"]["theta"], [0.0]])
ax1.plot(grid, marginal_survival(grid, th_e, "weibull", Xc), color=BLUE, lw=1.6, ls="--", label="exponential")
ax1.set_xlabel("months since signup")
ax1.set_ylabel("proportion of customers still there")
ax1.set_title("Predicted survival (mean over the 2,000 customers)")
ax1.legend(frameon=False, fontsize=9)
ax1.set_ylim(0, 1.02)

# Cox-Snell residuals
for dist, th, color, name in [("weibull", fits["weibull"]["theta"], ORANGE, "Weibull"), ("weibull", th_e, BLUE, "exponential")]:
    mu, sg = Xc @ th[:-1], np.exp(th[-1])
    r = -np.log(aft_survival(y, mu, sg, dist))                  # Cox-Snell residuals: H(y_i | x_i)
    tj_r, S_r = km_simple(r, d)
    ax2.step(tj_r, -np.log(S_r), where="post", color=color, lw=1.8, label=name)
ax2.plot([0, 3], [0, 3], color="#898781", lw=1, ls=":")
ax2.set_xlim(0, 2.6)
ax2.set_ylim(0, 2.6)
ax2.set_xlabel("Cox-Snell residual r")
ax2.set_ylabel("estimated cumulative hazard of the residuals")
ax2.set_title("Goodness of fit: follow the diagonal")
ax2.legend(frameon=False, fontsize=9, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch05-parametric-fit.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![On the left: Kaplan-Meier survival of the 2,000 customers and mean survival predicted by four parametric models. On the right: Cox-Snell residuals of the Weibull model and of the exponential model with covariates; the better model follows the diagonal.](figures/ch05-parametric-fit.png)

On the left, the four models are almost indistinguishable from Kaplan-Meier up to about 35 months, except the exponential, which predicts too many departures at the very beginning (the pattern of section 5.2.2). Beyond 40 months, the curves separate: the Weibull follows Kaplan-Meier until about 55 months, then runs **slightly below** it; the three other distributions stay **above** it. On the right, the Cox-Snell residuals of the Weibull model follow the diagonal up to $r\approx1.5$ (beyond that, there are only a few residuals and the line is unstable), while those of the exponential model move away from it as soon as $r$ exceeds about 0.7.

### 5.4.5 Extrapolating and putting a figure on it: customer lifetime value

The owner wants to know **how much a customer brings in on average over their whole life**. For this, she needs the survival *beyond* the observed window (84 months at most). Only a parametric model can provide this extrapolation.

The **mean lifetime** of a customer with profile $x$ in a Weibull model is $E[T\mid x]=\lambda(x)\,\Gamma(1+1/k)$ (section 5.1.3). The discounted **customer lifetime value** (CLV) combines this survival with an income:
$$\mathrm{CLV}(x)=m\sum_{t=0}^{T_{\max}}\frac{S(t\mid x)}{(1+r)^{t}}$$
where $m$ is the **monthly margin** per customer still active, $r$ the monthly discount rate (a dollar in a year is worth less than a dollar today), and $S(t\mid x)$ the probability of still being a customer in month $t$.

> 🧭 **Assumptions, not data.** Our files contain **neither margins nor costs**. The three figures below are assumptions that the owner should replace with her own: a margin of **\$6 per month** per active customer, a discount rate of **1% per month** (about 13% per year) and a horizon of 20 years (240 months). The aim is to show the **mechanics** of the calculation, not really to value the shop.

```python hide
monthly_margin, rate, horizon = 6.0, 0.01, 240
months = np.arange(0, horizon)
k_hat, th = 1 / sigma, wb["theta"]
lam = np.exp(Xc @ th[:-1])                                         # scale e^{x gamma} of each customer

def S_group(mask):
    """Mean survival of the group, from the fitted Weibull model, month by month."""
    return np.array([np.mean(np.exp(-(t / lam[mask]) ** k_hat)) for t in months])

groups = {"all customers": np.ones(len(c), bool),
          "without offer": (c["welcome_offer"] == 0).to_numpy(), "with offer": (c["welcome_offer"] == 1).to_numpy(),
          "Shop": (c["acquisition_channel"] == "Shop").to_numpy(), "Website": (c["acquisition_channel"] == "Website").to_numpy(),
          "Social": (c["acquisition_channel"] == "Social").to_numpy()}
rows = []
for name, mask in groups.items():
    S = S_group(mask)
    clv = monthly_margin * np.sum(S / (1 + rate) ** months)
    after_84 = monthly_margin * np.sum(S[84:] / (1 + rate) ** months[84:])
    rows.append({"group": name, "customers": int(mask.sum()), "mean duration (months)": np.mean(lam[mask]) * Gamma(1 + 1 / k_hat),
                 "survival at 36 months": S[36], "CLV ($)": clv, "share of CLV after 84 months (%)": 100 * after_84 / clv})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
        group  customers  mean duration (months)  survival at 36 months  CLV ($)  share of CLV after 84 months (%)
all customers       2000                  41.339                  0.453  186.096                             3.741
without offer        985                  35.167                  0.384  165.806                             2.156
   with offer       1015                  47.329                  0.521  205.785                             4.981
         Shop        504                  53.159                  0.574  223.468                             6.364
      Website        680                  42.068                  0.471  189.751                             3.545
       Social        816                  33.431                  0.364  159.967                             1.672
```

| Group | Customers | Mean duration (months) | Survival at 36 months | CLV (\$) | Share of the CLV after 84 months |
|---|---:|---:|---:|---:|---:|
| all customers | 2,000 | 41.3 | 0.453 | 186.1 | 3.7% |
| without offer | 985 | 35.2 | 0.384 | 165.8 | 2.2% |
| with offer | 1,015 | 47.3 | 0.521 | 205.8 | 5.0% |
| Shop | 504 | 53.2 | 0.574 | 223.5 | 6.4% |
| Website | 680 | 42.1 | 0.471 | 189.8 | 3.5% |
| Social | 816 | 33.4 | 0.364 | 160.0 | 1.7% |


A few common-sense checks. The model's mean survival at 36 months (0.453) recovers the Kaplan-Meier value of section 5.2 (0.453) to three decimal places, which confirms that the model sticks to the observed data. A customer's mean duration is **41 months**, whereas the Kaplan-Meier mean duration *restricted* to 60 months was 34 months: the gap (7 months) is the part of the lifetime *beyond 60 months*, which Kaplan-Meier cannot quantify and which the model extrapolates. And the **exponential** mean duration of section 5.1.5 (48 months) was too optimistic.

**Was the welcome offer worth it?** It raises the CLV from \$166 to \$206 per customer, a discounted gain of **\$40**. If the offer costs, by assumption, \$10 per customer, the net gain is \$30 per customer. Since the offer is randomized, this difference is an estimate of **the causal effect** of the offer on value. Let us see whether the result depends on the assumptions.

```python hide
S0, S1 = S_group(groups["without offer"]), S_group(groups["with offer"])
offer_cost = 10.0
print(f"CLV without offer: ${monthly_margin * np.sum(S0 / (1 + rate) ** months):.1f} | with offer: ${monthly_margin * np.sum(S1 / (1 + rate) ** months):.1f}\n")
print("net gain per customer (CLV with offer - CLV without offer - cost of $10), under different assumptions:")
results = pd.DataFrame(index=[f"rate {100 * r:.1f}%/month" for r in (0.005, 0.01, 0.02)],
                       columns=[f"margin ${m}/month" for m in (3, 6, 9)], dtype=float)
for r in (0.005, 0.01, 0.02):
    for m in (3, 6, 9):
        v = (1 + r) ** (-months)
        results.loc[f"rate {100 * r:.1f}%/month", f"margin ${m}/month"] = m * np.sum((S1 - S0) * v) - offer_cost
print(results.round(1).to_string())
```
<!--output-->
```text
CLV without offer: $165.8 | with offer: $205.8

net gain per customer (CLV with offer - CLV without offer - cost of $10), under different assumptions:
                 margin $3/month  margin $6/month  margin $9/month
rate 0.5%/month             16.5             42.9             69.4
rate 1.0%/month             10.0             30.0             50.0
rate 2.0%/month              2.4             14.7             27.1
```

Net gain per customer (CLV with offer $-$ CLV without offer $-$ cost of \$10), in dollars, under different assumptions:

| Discount rate | margin \$3/month | margin \$6/month | margin \$9/month |
|---|---:|---:|---:|
| 0.5% per month | 16.5 | 42.9 | 69.4 |
| 1.0% per month | 10.0 | 30.0 | 50.0 |
| 2.0% per month | 2.4 | 14.7 | 27.1 |


The net gain stays **positive in all nine cases tested**, but its size varies by a factor of 30: from \$69 per customer (margin of \$9, low discounting) to only \$2.40 (margin of \$3, discounting of 2% per month), which is almost nothing. The conclusion "the offer is profitable" is therefore **robust**; the conclusion "it brings in \$30 per customer" is not. This is exactly the kind of information that is useful: we can tell the owner that the offer does not lose money within this range of assumptions, and ask her for her true margin to put a figure on the gain.

> ⚠️ **The limits of extrapolation.** The CLV depends on the survival *beyond* the data, and so on the assumed shape of the distribution. The last column of the first table measures this dependence: the share of the value located **after 84 months** is only about 4% for all customers (6% for the shop), because **discounting** crushes the distant months and many customers have already left. The CLV is therefore not very sensitive to the extrapolation. This is not true of the **mean duration**, which is not discounted: that is the figure that demands extrapolation (7 months more than the RMST at 60 months). Two distributions that fit almost equally well over 84 months can extrapolate very differently: the figure in 5.4.4 shows it, with a Weibull that runs below Kaplan-Meier from month 55 and log-logistic and log-normal distributions that stay above it. The right reflex: redo the calculation with another distribution (log-logistic) and compare; and never read a CLV as a certainty.

### 5.4.6 A missing variable: the service

Our models know nothing about the quality of the service received, or about the customer's satisfaction. But the satisfaction survey (`data/satisfaction_survey.csv`) measures part of it: the ratings `q5` to `q8` are about service and delivery. About 60% of the customers answered. What happens if we add their **mean service rating** to the survival model, on the respondents?

```python hide
q = pd.read_csv("data/satisfaction_survey.csv")
q["service"] = q[["q5", "q6", "q7", "q8"]].mean(axis=1)
resp = c.merge(q[["customer_id", "service"]], on="customer_id")
resp["service_std"] = (resp["service"] - resp["service"].mean()) / resp["service"].std()
Xr_base = np.column_stack([np.ones(len(resp)), pd.get_dummies(resp[["welcome_offer", "age", "acquisition_channel"]], drop_first=True, dtype=float).to_numpy()])
Xr_serv = np.column_stack([Xr_base, resp["service_std"]])
yr, dr = resp["tenure_months"].to_numpy(), resp["churn"].to_numpy()
without = fit_aft("weibull", yr, dr, Xr_base)
with_s = fit_aft("weibull", yr, dr, Xr_serv)
se_a = np.sqrt(np.diag(with_s["cov"]))
print(f"respondents: {len(resp)}")
print(f"without service: log-likelihood {without['ll']:.1f}; shape k = {1 / np.exp(without['theta'][-1]):.3f}")
print(f"with service   : log-likelihood {with_s['ll']:.1f}; shape k = {1 / np.exp(with_s['theta'][-1]):.3f}")
print(f"service coefficient (per standard deviation of the rating): {with_s['theta'][-2]:.3f} (SE {se_a[-2]:.3f}) -> duration x {np.exp(with_s['theta'][-2]):.2f}")
lr_s = 2 * (with_s["ll"] - without["ll"])
print(f"likelihood ratio: chi2 = {lr_s:.1f} (1 df), p = {stats.chi2.sf(lr_s, 1):.1e}")
```
<!--output-->
```text
respondents: 1212
without service: log-likelihood -2785.8; shape k = 1.312
with service   : log-likelihood -2750.2; shape k = 1.368
service coefficient (per standard deviation of the rating): 0.262 (SE 0.031) -> duration x 1.30
likelihood ratio: chi2 = 71.2 (1 df), p = 3.2e-17
```

On the 1,212 respondents, adding the service rating raises the log-likelihood from $-2{,}785.8$ to $-2{,}750.2$ (likelihood ratio: $\chi^2=71.2$ with 1 degree of freedom, $p=3\times10^{-17}$); its coefficient is 0.262 (standard error 0.031) per standard deviation of the rating.

A customer whose service rating is **one standard deviation above the mean** stays on average about **30% longer** (factor 1.30): service matters, and the likelihood ratio test confirms it. This is a concrete example of what **relevant explanatory variables** bring (and of the work of building indicators in section 3.2 of this volume, factor analysis, which condenses eight ratings into two scores, one of them for service).

### 5.4.7 Revealing the truth

Since the data are simulated, we can now compare our estimates with the distribution that generated them (documented at the top of `build/shop_data2.py`). The durations follow a **Weibull distribution with shape 1.35**, with
$$\ln T=3.6+0.30\,F_2+0.35\,\mathrm{offer}+\big\{\text{Shop }{+}0.30,\ \text{Website }0,\ \text{Social }{-}0.15\big\}+0.008\,(\mathrm{age}-36)+\sigma W,$$
where $F_2$ is a factor of **sensitivity to service** (standard normal distribution) **that the file does not contain**, and where $\sigma=1/1.35\approx0.74$. We can even rebuild this missing factor with the data generator, and fit the "oracle" model that knows it:

```python hide
import sys
sys.path.insert(0, "build")
import shop_data2
_, F1, F2 = shop_data2.customers()
oracle = fit_aft("weibull", y, d, np.column_stack([Xc, F2]))
se_o = np.sqrt(np.diag(oracle["cov"]))

# True values, expressed in the same parametrization as our model (age centered at 36 in the generator,
# reference = Shop, so Social = -0.15 - 0.30 and Website = 0 - 0.30)
true = {"(constant)": 3.6 + 0.30 - 0.008 * 36, "welcome_offer": 0.35, "age": 0.008,
        "acquisition_channel_Social": -0.15 - 0.30, "acquisition_channel_Website": 0.0 - 0.30}
rows = []
for j, name in enumerate(names):
    rows.append({"parameter": name, "truth": true[name], "estimate (without F2)": wb["theta"][j], "SE": se[j],
                 "gap / SE": (wb["theta"][j] - true[name]) / se[j], "oracle (with F2)": oracle["theta"][j]})
rows.append({"parameter": "shape k = 1/sigma", "truth": 1.35, "estimate (without F2)": 1 / sigma, "SE": np.nan,
             "gap / SE": np.nan, "oracle (with F2)": 1 / np.exp(oracle["theta"][-1])})
rows.append({"parameter": "F2 (missing factor)", "truth": 0.30, "estimate (without F2)": np.nan, "SE": np.nan,
             "gap / SE": np.nan, "oracle (with F2)": oracle["theta"][len(names)]})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
                  parameter  truth  estimate (without F2)    SE  gap / SE  oracle (with F2)
                 (constant)  3.612                  3.526 0.097    -0.890             3.562
              welcome_offer  0.350                  0.313 0.049    -0.753             0.299
                        age  0.008                  0.010 0.002     0.955             0.009
 acquisition_channel_Social -0.450                 -0.480 0.064    -0.471            -0.486
acquisition_channel_Website -0.300                 -0.245 0.067     0.817            -0.242
          shape k = 1/sigma  1.350                  1.322   NaN       NaN             1.400
        F2 (missing factor)  0.300                    NaN   NaN       NaN             0.310
```

| Parameter | Truth | Estimate without $F_2$ | Standard error | Gap (in standard errors) | "Oracle" model (with $F_2$) |
|---|---:|---:|---:|---:|---:|
| constant | 3.612 | 3.526 | 0.097 | −0.89 | 3.562 |
| welcome offer | 0.350 | 0.313 | 0.049 | −0.75 | 0.299 |
| age | 0.008 | 0.010 | 0.002 | 0.96 | 0.009 |
| Social channel | −0.450 | −0.480 | 0.064 | −0.47 | −0.486 |
| Website channel | −0.300 | −0.245 | 0.067 | 0.82 | −0.242 |
| shape $k=1/\sigma$ | 1.350 | 1.322 | | | 1.400 |
| missing factor $F_2$ | 0.300 | | | | 0.310 |

What does this comparison show?

1. **All the coefficients of the realistic model are within one standard error of the truth** ("gap / SE" column): the method recovers what we programmed (effect of the offer: $+0.31$ estimated against $+0.35$; the channels and age as well).
2. The **oracle** model, which knows the missing factor, recovers **its coefficient** ($\approx0.31$ for a truth of 0.30). It also estimates a shape of $1.40$, against $1.32$ for the model without $F_2$: the true value (1.35) lies between the two, and the gap between the two estimates is in the direction that the next point predicts. (Similarly, on the survey respondents, the shape goes from 1.31 to 1.37 when we add the service rating.)
3. The **shift in the shape** is a classic phenomenon: when a variable that affects the hazard is **omitted**, the hazard observed for the whole population is a **mixture** of individual hazards; the most fragile customers leave first, so the survivors are more and more robust. The population seems to have a hazard that increases **more slowly** than that of each individual. In modeling terms, this is called **unobserved heterogeneity** (or *frailty*). It is inevitable: there are always variables that we do not measure.

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercises 5.9 and 5.11.

> ✅ **Key takeaways**
> - A **parametric** model bets on the distribution of the duration. It lets us **extrapolate**, compute mean durations and be more precise than Cox *if the shape is right*.
> - The **AFT** model is written $\ln T=x^\top\gamma+\sigma W$: the covariates **speed up or slow down time**; $e^{\gamma}$ is the acceleration factor (**opposite sign** to Cox).
> - The **Weibull** is both AFT and proportional hazards, with $\beta=-\gamma/\sigma$: an excellent consistency test against Cox.
> - The likelihood with censoring can be written by hand for each distribution; the result must agree with R's `survreg`. We choose between distributions with the **AIC** and check the **goodness of fit** with the **Cox-Snell residuals**.
> - The **customer lifetime value** $\sum_t S(t\mid x)\,m/(1+r)^t$ rests on explicit assumptions (margin, discounting, horizon) and on an extrapolation: present it with a sensitivity analysis, never as a certainty.
> - An **omitted** relevant variable (unobserved heterogeneity) shifts the apparent shape of the hazard; we can never rule out that there is one.
