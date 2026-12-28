## 1.5 ➕ PD, LGD, EAD and expected credit losses (IFRS 9)

> 🧭 **Optional section.** It extends the score toward what accounting requires: an **amount in dollars**, the loss the portfolio should suffer. The example parameters (stage thresholds, scenario weights) are **illustrative**; the IFRS 9 standard is quoted according to our state of knowledge at the time of writing (2026), and its exact requirements are to be checked in the text in force. Nothing here is accounting advice.

A score gives a probability. A bank must set aside **dollars** as provisions. Going from one to the other is a multiplication of three quantities, which we model **separately** because they do not have the same causes: the **probability of default** (PD), the **loss given default** (LGD) and the **exposure at default** (EAD). The **expected credit loss** (ECL) of a loan is

$$\text{ECL}=\text{PD}\times\text{LGD}\times\text{EAD}.$$

For a loan of \$10,000 with a PD of 3%, an LGD of 45% and an EAD of \$10,000, the expected loss is $0.03\times0.45\times10{,}000=135$ dollars. This loss is not a risk, it is a **predictable cost**: the bank covers it through the interest rate and through its provisions. **Risk** proper (the deviation around this average) is the business of capital (chapter 4).

```python hide
import statsmodels.api as sm
from scipy.stats import binomtest
lg = pd.read_csv("data/recoveries.csv")
rv = pd.read_csv("data/revolving_defaults.csv")
pf = pd.read_csv("data/ifrs9_portfolio.csv")
```

### 1.5.1 The PD: twelve months or a lifetime

Two horizons coexist. The **12-month PD** is the probability of default in the coming year, the one our scorecard gives. The **lifetime PD** is the probability of default before the loan matures, necessarily larger. If the yearly risk is constant and equal to $h$, the probability of **surviving** $t$ years is $(1-h)^t$, hence

$$\text{PD}_{\text{cumulative}}(T)=1-(1-h)^T,\qquad \text{marginal PD of year } t=(1-h)^{t-1}\,h.$$

For $h=3\%$: $1-0.97^3=8.7\%$ over three years, $1-0.97^5=14.1\%$ over five years, with marginal probabilities of default of 3.00%, 2.91%, 2.82%… that decrease a little because fewer survivors remain. The assumption of a constant risk is a simplification: in reality, the risk depends on the age of the loan, on the economy and on the rating, which migrates (section 1.6 gives the "transition matrix" version of the same idea).

> 💡 **Why two PDs?** Because the IFRS 9 standard asks for provisions sometimes over one year, sometimes over the whole lifetime, depending on the state of the loan (1.5.4). The scorecard's 12-month PD is not always enough.

### 1.5.2 The LGD: what is really lost

The LGD is the **share of the exposure that we do not recover** after default: $\text{LGD}=1-\dfrac{\text{discounted recoveries}}{\text{EAD}}$. It depends on the **security** (a personal guarantee, a pledge), on the **recovery process** (costs, delays) and on the timing. The file `recoveries.csv` gives, for 6,000 defaulted loans, the loss actually suffered as a share of the exposure, assumed to be **already discounted** (this is the convention of this chapter); it also gives the recovery time, nineteen and a half months on average, for a dollar recovered in nearly twenty months is worth less than a dollar today (at 6% a year, about \$0.91).

Let us look first at the **distribution**, which is nothing like a bell:

```python hide
fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.4))
axs[0].hist(lg["realized_lgd"], bins=40, color=BLUE, alpha=0.85)
axs[0].set_xlabel("realized LGD (share of the exposure lost)"); axs[0].set_ylabel("defaulted loans"); axs[0].set_title("Distribution of the LGD")
for g_, lab_, col in [("none", "no security", RED), ("pledge", "pledge", ORANGE), ("personal_guarantee", "personal guarantee", AQUA)]:
    axs[1].hist(lg.loc[lg["security"] == g_, "realized_lgd"], bins=25, density=True, histtype="step", lw=1.8, color=col, label=f"{lab_} (mean {lg.loc[lg['security'] == g_, 'realized_lgd'].mean():.2f})")
axs[1].set_xlabel("realized LGD"); axs[1].set_ylabel("density"); axs[1].set_title("By type of security"); axs[1].legend(frameon=False, fontsize=8.5, loc="upper center")
fig.tight_layout(); fig.savefig("figures/ch01-lgd.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM lgd_mean", round(float(lg["realized_lgd"].mean()), 3)); print("NUM lgd_zero", round(float((lg["realized_lgd"] == 0).mean()), 3))
print("NUM lgd_one", round(float((lg["realized_lgd"] > 0.95).mean()), 3)); print("NUM recovery_time", round(float(lg["recovery_months"].mean()), 1))
print("NUM pv_6", round(float(1.06 ** (-lg["recovery_months"].mean() / 12)), 3))
for g_ in ("none", "personal_guarantee", "pledge"): print("NUM lgd", g_, round(float(lg.loc[lg["security"] == g_, "realized_lgd"].mean()), 3), int((lg["security"] == g_).sum()))
```
<!--output-->
```text
NUM lgd_mean 0.459
NUM lgd_zero 0.119
NUM lgd_one 0.091
NUM recovery_time 19.5
NUM pv_6 0.91
NUM lgd none 0.609 2993
NUM lgd personal_guarantee 0.269 1852
NUM lgd pledge 0.373 1155
```

![Distribution of the loss given default: U-shaped (many losses near zero or near total), and very different depending on the security.](figures/ch01-lgd.png)

The mean LGD is 46%. The shape is a **U**: 12% of the loans are fully recovered (zero loss), 9% are hardly recovered at all (loss above 95%), and the rest is spread between the two. The mean by type of security varies widely: **61%** with no security (2,993 loans), **37%** with a pledge (1,155 loans), **27%** with a personal guarantee (1,852 loans).

How do we model a quantity bounded between 0 and 1, with a U shape? Four candidates, compared on 30% of test loans (with security, purpose and amount as features):

- the **overall mean** (the naive baseline);
- **linear regression**, which can go outside $[0,1]$;
- **"fractional" regression**: a binomial GLM with a logit link, applied to the LGD taken as a proportion (Volume II, section 2.2 for the logit link), which stays within $[0,1]$;
- a **two-step model**: the probability of a zero loss (logistic regression), then the mean LGD among the nonzero losses (fractional regression).

```python hide-code
from sklearn.model_selection import train_test_split
ltr, lte = train_test_split(lg, test_size=0.3, random_state=1)
def design(d): return pd.get_dummies(d[["security", "purpose"]], drop_first=True).astype(float).assign(ead=np.log(d["ead"]) - 9)
Xl = sm.add_constant(design(ltr)); Xt = sm.add_constant(design(lte)).reindex(columns=Xl.columns)
p_ols = np.clip(sm.OLS(ltr["realized_lgd"], Xl).fit().predict(Xt), 0, 1)
p_fr = sm.GLM(ltr["realized_lgd"], Xl, family=sm.families.Binomial()).fit().predict(Xt)
zero = (ltr["realized_lgd"] == 0).astype(int); pz = sm.Logit(zero, Xl).fit(disp=0).predict(Xt)
pos = ltr[ltr["realized_lgd"] > 0]; pm = sm.GLM(pos["realized_lgd"], Xl.loc[pos.index], family=sm.families.Binomial()).fit().predict(Xt)
p_2 = (1 - pz) * pm
naive = np.full(len(lte), ltr["realized_lgd"].mean())
# ceiling: the true expected value of the LGD, known by construction (programmed truth)
mu_true = 1 / (1 + np.exp(-(-0.2 + 1.0 * (lte["security"] == "none") - 0.7 * (lte["security"] == "personal_guarantee") - 0.2 * (lte["security"] == "pledge") + 0.25 * (lte["purpose"] == "personal"))))
p_true_l = 0.88 * mu_true
yl = lte["realized_lgd"].values
def r2(p): return 1 - np.sum((p - yl) ** 2) / np.sum((yl - yl.mean()) ** 2)
tl = pd.DataFrame({m: [np.mean(np.abs(p - yl)), np.sqrt(np.mean((p - yl) ** 2)), r2(np.asarray(p))] for m, p in
                   [("overall mean", naive), ("linear regression", p_ols), ("fractional regression", p_fr), ("two steps", p_2), ("true expected value (ceiling)", p_true_l.values)]},
                  index=["absolute error", "RMSE", "R²"]).T.round(4)
print(tl.to_string())
```
<!--output-->
```text
                               absolute error    RMSE      R²
overall mean                           0.3063  0.3443 -0.0003
linear regression                      0.2591  0.3047  0.2165
fractional regression                  0.2591  0.3048  0.2163
two steps                              0.2591  0.3048  0.2163
true expected value (ceiling)          0.2577  0.3049  0.2158
```

```python hide
for k, v in tl.iterrows(): print("NUM lgd_mod", k, v["absolute error"], v["R²"])
```
<!--output-->
```text
NUM lgd_mod overall mean 0.3063 -0.0003
NUM lgd_mod linear regression 0.2591 0.2165
NUM lgd_mod fractional regression 0.2591 0.2163
NUM lgd_mod two steps 0.2591 0.2163
NUM lgd_mod true expected value (ceiling) 0.2577 0.2158
```

The three models do **exactly as well as one another** (absolute error 0.259, $R^2=0.216$) and clearly beat the overall mean (0.306, zero $R^2$). The ceiling itself, the true conditional expected value known by construction, is no higher: **what we can predict of an individual loan's LGD is very limited**. The security explains the **mean** of a segment but, within a segment, the losses stay scattered between 0 and 1. The accuracy of an LGD is therefore judged **by segment**, and the individual error matters little for a portfolio provision (where only the mean counts).

⚠️ Three precautions. First, recovery is **slow and censored**: recent defaults have not finished recovering, and their observed LGD is too high (we exclude them, or we project). Next, LGDs are **higher in a crisis** (security worth less, slower recoveries): regulatory approaches ask for a *downturn* LGD, which our file does not allow us to estimate. Finally, linear regression can go outside $[0,1]$ with other features; here, with two categorical features and the amount, it does not, and the difference does not show.

### 1.5.3 The EAD: what will have been lent at the time of default

For an amortizing loan, the exposure on a given date is known (an amortization schedule). For a **revolving credit line** (overdraft, card), the customer can **draw** more before defaulting. We model the exposure at default as

$$\text{EAD}=\text{drawn}+\text{CCF}\times(\text{limit}-\text{drawn}),$$

where the **credit conversion factor** (CCF) is the share of the **undrawn** amount that will be drawn before default. In `revolving_defaults.csv`, we have 8,000 lines that defaulted, with the amount drawn one year before:

```python hide-code
rv["utilization"] = rv["drawn_12m_before"] / rv["limit"]
ccf_q = rv.groupby(pd.qcut(rv["utilization"], 5)).agg(mean_utilization=("utilization", "mean"), mean_ccf=("observed_ccf", "mean")).round(3)
ccf_q.index = [f"quintile {i}" for i in range(1, 6)]
print(ccf_q.to_string())
ols_c = sm.OLS(rv["observed_ccf"], sm.add_constant(rv[["utilization"]])).fit()
ead_naive = rv["drawn_12m_before"].sum(); ead_true = rv["ead"].sum()
ead_ccf = (rv["drawn_12m_before"] + rv["observed_ccf"].mean() * (rv["limit"] - rv["drawn_12m_before"])).sum()
print(f"total actual EAD ${ead_true / 1e6:.1f}M; drawn one year before ${ead_naive / 1e6:.1f}M; EAD with the mean CCF ${ead_ccf / 1e6:.1f}M")
```
<!--output-->
```text
            mean_utilization  mean_ccf
quintile 1             0.137     0.495
quintile 2             0.272     0.443
quintile 3             0.383     0.414
quintile 4             0.506     0.357
quintile 5             0.691     0.299
total actual EAD $23.8M; drawn one year before $14.5M; EAD with the mean CCF $23.4M
```

```python hide
print("NUM ccf_mean", round(float(rv["observed_ccf"].mean()), 3)); print("NUM ccf_slope", round(float(ols_c.params["utilization"]), 3)); print("NUM ccf_r2", round(float(ols_c.rsquared), 3))
print("NUM ead_true", round(ead_true / 1e6, 1)); print("NUM ead_naive", round(ead_naive / 1e6, 1)); print("NUM ead_ccf", round(ead_ccf / 1e6, 1))
print("NUM ccf_q1", float(ccf_q.iloc[0, 1])); print("NUM ccf_q5", float(ccf_q.iloc[4, 1]))
```
<!--output-->
```text
NUM ccf_mean 0.402
NUM ccf_slope -0.348
NUM ccf_r2 0.105
NUM ead_true 23.8
NUM ead_naive 14.5
NUM ead_ccf 23.4
NUM ccf_q1 0.495
NUM ccf_q5 0.299
```

The mean CCF is 0.40: on average, **40% of what was undrawn is drawn before default**. It is higher for **little-used** lines (0.50 in the first quintile of utilization, 0.30 in the last): a customer in difficulty empties their reserve. Using the amount drawn one year before as the EAD would give \$14.5M for \$23.8M actually exposed: the exposure would be **underestimated by 39%**. Applying the mean CCF gives \$23.4M, within 2% of reality; a regression of the CCF on utilization (slope −0.35, $R^2$ of 0.10) is a modest improvement. As with the LGD, the mean is well estimated, the individual detail much less so.

### 1.5.4 IFRS 9: three stages

The **IFRS 9** standard (in force since 2018, according to our state of knowledge; to be checked) replaces provisioning for **incurred** losses with provisioning for **expected** losses. The principle is to sort loans into **three stages**:

| Stage | Situation of the loan | Provision |
|---|---|---|
| **1** | credit risk **not significantly increased** since origination | **12-month** expected loss |
| **2** | credit risk **significantly increased** since origination, no default | **lifetime** expected loss |
| **3** | **actual default** | lifetime expected loss, on a defaulted loan (PD = 1) |

The idea is **forward-looking**: we do not wait for default before setting money aside, we do it as soon as the risk clearly worsens. The standard leaves each institution to define precisely the "significant increase"; it only supplies presumptions (more than 30 days past due generally signals a significant increase, more than 90 days past due a default). Our **example rules**, on the 20,000 loans of `ifrs9_portfolio.csv`, are:

- stage **3**: 90 days past due or more;
- stage **2**: 30 days past due or more, **or** a current PD more than 2.5 times the origination PD, **or** a restructured loan;
- stage **1**: all the others.

```python hide-code
stages = T.ifrs9_stage(pf)
pf["stage"] = stages
pf["ecl"] = T.ifrs9_ecl(pf, stages)
tg = pf.groupby("stage").agg(loans=("ead", "size"), ead_M=("ead", lambda s: s.sum() / 1e6), ecl_M=("ecl", lambda s: s.sum() / 1e6))
tg["coverage_%"] = 100 * tg["ecl_M"] / tg["ead_M"]
tg.loc["total"] = [tg["loans"].sum(), tg["ead_M"].sum(), tg["ecl_M"].sum(), 100 * tg["ecl_M"].sum() / tg["ead_M"].sum()]
print(tg.round(2).to_string())
```
<!--output-->
```text
         loans   ead_M  ecl_M  coverage_%
stage                                    
1      16607.0  251.65   2.92        1.16
2       2923.0   43.43   1.78        4.09
3        470.0    7.32   2.89       39.48
total  20000.0  302.41   7.59        2.51
```

```python hide
print("NUM stages", [int(x) for x in tg.loc[[1, 2, 3], "loans"]]); print("NUM ecl_stages", [round(float(x), 2) for x in tg.loc[[1, 2, 3], "ecl_M"]])
print("NUM ecl_tot", round(float(tg.loc["total", "ecl_M"]), 2)); print("NUM cover", [round(float(x), 2) for x in tg["coverage_%"]])
all1 = T.ifrs9_ecl(pf, np.ones(len(pf), int)).sum(); allv = T.ifrs9_ecl(pf, np.full(len(pf), 2)).sum()
print("NUM all1", round(all1 / 1e6, 2)); print("NUM allv", round(allv / 1e6, 2)); print("NUM pd_mean_pf", round(float(pf["current_pd"].mean()), 4))
print("NUM ratio_life_12m", round(allv / all1, 2))
```
<!--output-->
```text
NUM stages [16607, 2923, 470]
NUM ecl_stages [2.92, 1.78, 2.89]
NUM ecl_tot 7.59
NUM cover [1.16, 4.09, 39.48, 2.51]
NUM all1 4.14
NUM allv 6.66
NUM pd_mean_pf 0.0352
NUM ratio_life_12m 1.61
```

The portfolio has 16,607 loans in stage 1, 2,923 in stage 2 and 470 in stage 3, for an exposure of \$302M and a **total expected loss of \$7.6M** (2.5% of the exposure). The **coverage** (expected loss divided by exposure) rises sharply from one stage to the next: 1.2% for stage 1, 4.1% for stage 2, 39% for stage 3. Moving from one stage to another is a **threshold effect**: if we provisioned **the whole portfolio over 12 months**, the expected loss would be \$4.1M; **all of it over the lifetime**, \$6.7M, that is, 1.6 times more, for an average residual maturity of 3.7 years. So a loan that tips into stage 2 sees its provision **jump all at once**, which makes the bank's earnings **sensitive to the transfer rules**, a point that regulators and auditors examine closely.

The expected loss of a stage 2 loan is the **sum over the years** of its residual life: probability of default in year $t$ ($(1-h)^{t-1}h$, with $h$ the annual PD), loss given default, and exposure at that date (which falls with amortization), **discounted** at the loan's effective interest rate. The details are in the workbook (application 1.7).

### 1.5.5 Looking ahead: the scenarios

IFRS 9 asks for the expected loss to reflect **forward-looking information**, hence the expected economy and not only yesterday's. Institutions compute the loss under **several macroeconomic scenarios** and take an **average weighted by their probability**. To translate a scenario into a PD, we rely on the historical relationship between the economy and defaults, that of `macro_default_rates.csv`: a regression of the logit of the quarterly default rate on growth, unemployment and the change in housing prices.

```python hide-code
mac = pd.read_csv("data/macro_default_rates.csv")
mac["logit"] = np.log(mac["default_rate"] / (1 - mac["default_rate"]))
mod = sm.OLS(mac["logit"], sm.add_constant(mac[["gdp_growth", "unemployment", "housing_change"]])).fit()
print(mod.params.round(3).to_string()); print(f"R² = {mod.rsquared:.3f}")
sc = {"central": (1.4, 8.2, 0.6), "adverse": (-1.0, 9.5, -2.5), "favorable": (2.4, 7.4, 2.5)}
weights = {"central": 0.5, "adverse": 0.3, "favorable": 0.2}
def rate(v): return float(1 / (1 + np.exp(-(mod.params["const"] + mod.params["gdp_growth"] * v[0] + mod.params["unemployment"] * v[1] + mod.params["housing_change"] * v[2]))))
tx = {k: rate(v) for k, v in sc.items()}
ecl_sc = {k: T.ifrs9_ecl(pf, stages, mult=tx[k] / tx["central"]).sum() / 1e6 for k in sc}
tsc = pd.DataFrame({"growth": [v[0] for v in sc.values()], "unemployment": [v[1] for v in sc.values()], "housing": [v[2] for v in sc.values()],
                    "modeled default (%)": [100 * tx[k] for k in sc], "weight": [weights[k] for k in sc], "ECL ($M)": [ecl_sc[k] for k in sc]}, index=list(sc)).round(2)
print(tsc.to_string())
```
<!--output-->
```text
const            -5.030
gdp_growth       -0.401
unemployment      0.245
housing_change   -0.063
R² = 0.989
           growth  unemployment  housing  modeled default (%)  weight  ECL ($M)
central       1.4           8.2      0.6                 2.61     0.5      7.59
adverse      -1.0           9.5     -2.5                10.51     0.3     19.89
favorable     2.4           7.4      2.5                 1.29     0.2      5.27
```

```python hide
ecl_weighted = sum(weights[k] * ecl_sc[k] for k in sc)
v_mean = sum(weights[k] * np.array(sc[k]) for k in sc); ecl_mean = T.ifrs9_ecl(pf, stages, mult=rate(v_mean) / tx["central"]).sum() / 1e6
print("NUM mac_r2", round(float(mod.rsquared), 3)); print("NUM mac_coef", [round(float(mod.params[k]), 3) for k in mod.params.index])
print("NUM tx_sc", {k: round(100 * v, 2) for k, v in tx.items()}); print("NUM ecl_sc", {k: round(v, 2) for k, v in ecl_sc.items()})
print("NUM ecl_weighted", round(ecl_weighted, 2)); print("NUM ecl_macro_mean", round(ecl_mean, 2)); print("NUM convexity_premium", round(ecl_weighted - ecl_mean, 2))
print("NUM ecl_x", {m_: round(T.ifrs9_ecl(pf, stages, mult=m_).sum() / 1e6, 2) for m_ in (0.5, 1.0, 1.5, 2.0, 3.0)})
```
<!--output-->
```text
NUM mac_r2 0.989
NUM mac_coef [-5.03, -0.401, 0.245, -0.063]
NUM tx_sc {'central': 2.61, 'adverse': 10.51, 'favorable': 1.29}
NUM ecl_sc {'central': np.float64(7.59), 'adverse': np.float64(19.89), 'favorable': np.float64(5.27)}
NUM ecl_weighted 10.82
NUM ecl_macro_mean 9.09
NUM convexity_premium 1.73
NUM ecl_x {0.5: np.float64(5.29), 1.0: np.float64(7.59), 1.5: np.float64(9.8), 2.0: np.float64(11.91), 3.0: np.float64(15.97)}
```

The regression explains most of the variations in the logit of the default rate ($R^2=0.99$ on the historical data): one point less of growth multiplies the odds of default by 1.5 (+49%), one more point of unemployment raises them by 28%. The **central** scenario (the average economy of the historical data) gives 2.6% defaults; the **adverse** one (a moderate recession, unemployment at 9.5%, falling housing prices), 10.5%; the **favorable** one, 1.3%. We multiply the PD of each loan by the ratio between the scenario's rate and the central one (the stages stay fixed for simplicity: in reality, an adverse scenario also makes loans **tip** into stage 2).

The expected loss is \$7.6M in the central scenario, \$19.9M in the adverse one (multiplied by 2.6) and \$5.3M in the favorable one. Weighted 50 / 30 / 20%, they give a **weighted expected loss of \$10.8M**, that is, about **43% more than the central one**. One point deserves to be understood: the loss under the **average scenario** (the weighted economy: growth 0.9%, unemployment 8.4%) would be \$9.1M, **less** than the weighted loss of the three scenarios: the loss is a **convex** function of the economy (a bad scenario costs more than a good one gains), so that averaging the economy **underestimates** the average loss by \$1.7M. This is why the standard asks for several scenarios and not one "average" scenario.

Finally, the **sensitivity** of the provision to the PD is almost linear for stages 1 and 2: a PD multiplied by 2 gives \$11.9M (1.6 times the central loss, not 2 times, mainly because stage 3, \$2.9M, is insensitive to the PD) and multiplied by 3, \$16.0M.

⚠️ **Limits.** The scenarios and their weights are **judgments**, which auditors examine; the macro-default relationship is estimated on 80 quarters of **a single portfolio**; the PDs of `ifrs9_portfolio.csv` are assumed to be already "point in time"; the LGD of this file is not a downturn LGD.

> ✅ **Key takeaways.**
> - $\text{ECL}=\text{PD}\times\text{LGD}\times\text{EAD}$: three quantities modeled separately. The expected loss is a **predictable cost**, not a risk.
> - **PD**: over 12 months or over the lifetime ($1-(1-h)^T$ if the risk is constant). **LGD**: U-shaped, closely tied to the security, **hard to predict individually** (the three models tested have the same $R^2$ of 0.22, ceiling included) but well estimated by segment. **EAD**: the CCF captures the share drawn before default (0.40 on average); ignoring future draws underestimates the exposure by 39%.
> - **IFRS 9**: stage 1 (12 months), stage 2 (lifetime, after a significant increase in risk), stage 3 (default). Moving from 1 to 2 multiplies the provision (by 1.6 on average here).
> - Weighted **scenarios** replace an average scenario: the loss is **convex** in the economy, and averaging the economy underestimates the loss.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercises 1.11 and 1.12.
