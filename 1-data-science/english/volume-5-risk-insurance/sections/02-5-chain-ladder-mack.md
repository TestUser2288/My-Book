## 2.5 ➕ Going further: chain ladder, Bornhuetter–Ferguson, Mack and bootstrap

> 🧭 **Optional section.** It extends section 2.3: we are now looking not for *a* reserve, but for **a reserve with its uncertainty**; we complete it with prior information, and we examine what makes the chain ladder fail. It assumes section 2.3.

### 2.5.1 The assumptions to check

Mack's chain ladder rests on three assumptions (section 2.3.3), of which the second, a **stable development pattern**, is the most exposed: the factors $f_j$ must be the same for all accident years and all calendar years. In reality, three kinds of events break it:

- a **change in claims handling** (the insurer settles its files faster: all the payments of a diagonal are brought forward);
- a **sudden revaluation** (a court decision or a reform increases the compensation for all the years not yet settled);
- a **change in the portfolio** (a new distribution channel, a new coverage: recent years no longer look like the old ones).

The first two affect **a diagonal** (a calendar year); the third affects **the last rows**. The diagnosis therefore consists in looking, in the residuals, for a structure along a diagonal or a row. We will do so in 2.5.5.

### 2.5.2 Cape Cod and Bornhuetter–Ferguson: adding prior information

The chain ladder has a flaw: it **extrapolates** the last observed cumulative payment of each year. For the last accident year (\$9M paid after a single delay), the reserve is $(\prod_j\hat f_j-1)$ times \$9M: everything rests on a single noisy figure, multiplied by 8.6. If the first payment of the year is exceptionally low or high, so is the reserve, in the same proportion.

The **Bornhuetter–Ferguson** (BF) method replaces this extrapolation with **prior information**: an expected loss ratio $\rho_i$ (from pricing, experience, judgment), applied to the earned premium $P_i$. The expected ultimate is $P_i\rho_i$, and we keep only the **part not yet paid**:
$$\widehat R_i^{\text{BF}}=P_i\,\rho_i\,\bigl(1-\hat p_i\bigr),\qquad \hat p_i=\frac{1}{\prod_{j\ge I-i}\hat f_j},$$
where $\hat p_i$ is the **expected share already paid** at the delay reached by year $i$. The BF reserve does not depend on the payment observed for year $i$: that payment is simply added to the reserve to give the ultimate. The chain ladder, on the other hand, estimates the ultimate by $C_{i,I-i}/\hat p_i$.

> 📐 **BF as a weighted average (credibility).** The BF ultimate is $\hat U^{\text{BF}}_i=C_i+P_i\rho_i(1-\hat p_i)$, and the CL ultimate $\hat U^{\text{CL}}_i=C_i/\hat p_i$. We deduce
> $$\hat U_i^{\text{BF}}=\hat p_i\,\hat U^{\text{CL}}_i+(1-\hat p_i)\,P_i\rho_i.$$
> **The more developed the year ($\hat p_i$ close to 1), the more BF believes the data; the younger the year ($\hat p_i$ close to 0), the more it believes the prior.** This is credibility (section 2.4.4) with the share paid as the weight. The choice of the prior ratio therefore matters mostly for recent years, the ones that carry the reserve.

The **Cape Cod** variant estimates the prior **from the data** instead of fixing it: $\hat\rho=\sum_iC_i\big/\sum_iP_i\hat p_i$ (the mean loss ratio, brought to ultimate), then applies BF.

```python hide
tri_sh = pd.read_csv("data/triangle_shock.csv"); tru_sh = pd.read_csv("data/triangle_shock_truth.csv")
C_sh = cumulative_triangle(tri_sh).values; I_sh = cumulative_triangle(tri_sh, "incremental_payment").values
V_sh = tru_sh.pivot(index="accident_year", columns="delay", values="cumulative_payment").values
prem_li = tri_li.groupby("accident_year")["earned_premium"].first().values
prem_pr = tri_pr.groupby("accident_year")["earned_premium"].first().values
prem_sh = tri_sh.groupby("accident_year")["earned_premium"].first().values

def methods(C, V, premium, prior, with_tail):
    """Total reserves ($ million) of several methods, and actual reserve; also returns the detail by year of CL, BF, CC."""
    f_ = chain_ladder_factors(C); pay = latest_cumulative(C)
    ft_ = tail_factor(f_)[0] if with_tail else 1.0
    _, u_cl0 = project(C, f_); _, u_cl1 = project(C, f_, ft_)
    last = [int(np.max(np.where(~np.isnan(C[i]))[0])) for i in range(C.shape[0])]
    pct = np.array([1 / (np.prod(f_[d:]) * ft_) for d in last])
    rho_cc = pay.sum() / (premium * pct).sum()
    u_bf = bornhuetter_ferguson(C, f_, premium, prior, ft_)
    u_cc = bornhuetter_ferguson(C, f_, premium, rho_cc, ft_)
    actual = V[:, -1] - pay
    out = {"CL without tail": (u_cl0 - pay), "CL with tail": (u_cl1 - pay), "Bornhuetter-Ferguson": (u_bf - pay), "Cape Cod": (u_cc - pay), "actual": actual}
    return out, ft_, rho_cc, pay, pct

res_li, ft_li, rho_cc_li, pay_li, pct_li = methods(C_li, V_li, prem_li, 0.80, True)
res_pr, ft_pr, rho_cc_pr, pay_pr, pct_pr = methods(C_pr, V_pr, prem_pr, 0.80, False)
res_sh, ft_sh, rho_cc_sh, pay_sh, pct_sh = methods(C_sh, V_sh, prem_sh, 0.80, True)
rho_true_li = V_li[:, -1].sum() / prem_li.sum(); rho_true_pr = V_pr[:, -1].sum() / prem_pr.sum()
tot = lambda d: {k: v.sum() / 1e6 for k, v in d.items()}
t_li, t_pr, t_sh = tot(res_li), tot(res_pr), tot(res_sh)
NUM("bf_li", t_li["Bornhuetter-Ferguson"]); NUM("cc_li", t_li["Cape Cod"]); NUM("rho_cc_li", rho_cc_li); NUM("rho_true_li", rho_true_li)
NUM("bf_pr", t_pr["Bornhuetter-Ferguson"]); NUM("cc_pr", t_pr["Cape Cod"]); NUM("rho_cc_pr", rho_cc_pr); NUM("rho_true_pr", rho_true_pr)
NUM("true_li2", t_li["actual"]); NUM("true_pr2", t_pr["actual"])
NUM("gap_bf_li", t_li["Bornhuetter-Ferguson"] / t_li["actual"] - 1); NUM("gap_cc_li", t_li["Cape Cod"] / t_li["actual"] - 1)
NUM("gap_bf_pr", t_pr["Bornhuetter-Ferguson"] / t_pr["actual"] - 1); NUM("gap_cc_pr", t_pr["Cape Cod"] / t_pr["actual"] - 1)
NUM("pct_9", pct_li[9]); NUM("bf_9", res_li["Bornhuetter-Ferguson"][9] / 1e6); NUM("cl_9", res_li["CL with tail"][9] / 1e6); NUM("true_9", res_li["actual"][9] / 1e6)
```
<!--output-->
```text
NUM bf_li 207.4370502094817
NUM cc_li 238.26888397266484
NUM rho_cc_li 0.9189057932786739
NUM rho_true_li 0.9242518447847489
NUM bf_pr 41.639013408615305
NUM cc_pr 31.96206701916462
NUM rho_cc_pr 0.6140792377669835
NUM rho_true_pr 0.6145483503848128
NUM true_li2 242.12
NUM true_pr2 32.3
NUM gap_bf_li -0.14324694279910088
NUM gap_cc_li -0.01590581541109848
NUM gap_bf_pr 0.2891335420623935
NUM gap_cc_pr -0.01046232138809211
NUM pct_9 0.11256977598941682
NUM bf_9 60.628316366467686
NUM cl_9 71.8964177714755
NUM true_9 72.12
```

Let us take a **planning** prior of 80% for both coverages, a value that is reasonable *a priori* but has never been checked against actual results. The ratios actually programmed are, on average, 92% for liability (the inflation of compensation pulls it above the pricing assumption) and 61% for property. Cape Cod finds them: 92% and 61%.

The result, compared with the actual payments:

- **Liability** (actual reserve: \$242.1M): BF with the 80% prior gives \$207.4M (−14%), Cape Cod \$238.3M (−2%). The prior, which is too low, **drags BF down**, especially on recent years: for 2024, BF gives \$60.6M against \$71.9M for the chain ladder (and \$72.1M actually paid).
- **Property** (actual reserve: \$32.3M): BF with 80% gives \$41.6M (+29%), because the prior is **too high** here; Cape Cod, which learns the ratio from the data, gives \$32.0M (−1.0%).

**So BF is not "better" than the chain ladder: it is better when the prior is good and the data are noisy, worse when the prior is wrong.** Its advantage is that it is **stable**: a drift in the first payment does not carry the reserve away with it. Cape Cod keeps this stability while getting rid of the risk of a badly chosen prior, at the cost of an assumption (the same ratio for all years, which is not strictly true here because of inflation).

### 2.5.3 Mack's prediction error

A reserve is the **mean** of a distribution; its uncertainty is what the **mean squared error of prediction** (MSEP) measures, and the square root of the MSEP is the standard error of the reserve. Under his assumptions, Mack (1993) obtained an explicit formula for the MSEP of the ultimate of an accident year $i$ that has reached delay $d_i$:
$$\widehat{\mathrm{MSEP}}(\hat U_i)=\hat U_i^{\,2}\sum_{k=d_i}^{J-1}\frac{\hat\sigma_k^2}{\hat f_k^{\,2}}\Bigl(\frac{1}{\hat C_{i,k}}+\frac{1}{\sum_{j}C_{j,k}}\Bigr),$$
$$\hat\sigma_k^2=\frac{1}{n_k-1}\sum_jC_{j,k}\Bigl(\frac{C_{j,k+1}}{C_{j,k}}-\hat f_k\Bigr)^2,$$
where $n_k$ is the number of years available at delay $k$ and the sums over $j$ run over the years used to estimate $\hat f_k$. Two terms, two sources of uncertainty: $1/\hat C_{i,k}$ is the **process variance** (the pure chance of the future payments, stronger when the amount is small) and $1/\sum_jC_{j,k}$ the **estimation variance** (the factors are estimated with limited precision). For the **total** of all years, we must add the covariances between years, which exist because **the same estimated factors** are used for all the rows.

```python hide
mk, se_tot, sig2 = mack(C_li)
NUM("mack_se", se_tot / 1e6); NUM("mack_cv", se_tot / res_cl.sum())
NUM("mack_2024", mk["std_error"].iloc[9] / 1e6)
cvs = (mk["std_error"] / mk["reserve"]).iloc[2:]
NUM("cv_min", cvs.min()); NUM("cv_max", cvs.max())
gap_true = (res_true.sum() - res_cl.sum()) / se_tot
gap_true_ft = (res_true.sum() - (ult_ft - paid).sum()) / se_tot
NUM("z_true_nt", gap_true); NUM("z_true_ft", abs(gap_true_ft))
mk_pr, se_pr, _ = mack(C_pr)
NUM("mack_se_pr", se_pr / 1e6); NUM("mack_cv_pr", se_pr / (np.nansum(res_pr["CL without tail"])))
tab_mk = pd.DataFrame({"reserve": mk["reserve"].values / 1e6, "standard error": mk["std_error"].values / 1e6,
                       "coefficient of variation": mk["std_error"].values / np.where(mk["reserve"].values == 0, np.nan, mk["reserve"].values)}, index=years)
tab_mk.loc["total"] = [mk["reserve"].sum() / 1e6, se_tot / 1e6, se_tot / mk["reserve"].sum()]
```
<!--output-->
```text
NUM mack_se 5.359439991549322
NUM mack_cv 0.023285797925957023
NUM mack_2024 3.5536239340922924
NUM cv_min 0.03465413968646598
NUM cv_max 0.0739837442853817
NUM z_true_nt 2.2317307579389474
NUM z_true_ft 1.344320261010464
NUM mack_se_pr 1.2914188908092041
NUM mack_cv_pr 0.040461322814681504
```

```python hide-code
print(tab_mk.iloc[2:].to_string(float_format=lambda v: f"{v:.3f}"))
```
<!--output-->
```text
       reserve  standard error  coefficient of variation
2017     3.063           0.203                     0.066
2018     5.022           0.372                     0.074
2019    10.042           0.587                     0.058
2020    19.522           0.824                     0.042
2021    27.200           0.972                     0.036
2022    36.233           1.256                     0.035
2023    58.579           2.103                     0.036
2024    69.589           3.554                     0.051
total  230.159           5.359                     0.023
```

(Amounts in millions of dollars. The years 2015 and 2016, whose reserve is almost zero, are left out of the table.) For liability, the standard error of the total reserve is **\$5.4M**, or 2.3% of the reserve: a reassuring figure. By year, the coefficient of variation goes from 3% to 7% (years 2017 to 2024); the last year alone has a standard error of \$3.6M. For the coverage that develops quickly, the standard error is \$1.3M for a reserve of \$31.9M (4%).

Now for the comparison with reality, which gives this figure its proper meaning: the actual reserve exceeds that of the chain ladder without a tail by **2.2 Mack standard errors**. In other words, **the error actually made is well beyond what the stated standard error suggests**, because Mack's formula covers only the randomness of the payments and the estimation of the factors **under the assumption that the observed pattern continues**: it covers neither the tail nor breaks in the pattern. With the extrapolated tail, the gap falls to 1.3 standard errors.

> ⚠️ **Mack's error is a floor.** It measures the *statistical uncertainty conditional on the model*. The **model** uncertainty (tail, break in the pattern, choice of method) is generally much larger. Risk departments take it into account by widening these intervals or by comparing several methods (section 2.5.6).

### 2.5.4 The "overdispersed Poisson" bootstrap

Mack gives a standard deviation, not a distribution. To obtain **all the quantiles** (the 75th percentile for a prudent reserve, the 99.5th for the regulation, chapter 4), we simulate. The **England and Verrall bootstrap** rests on the fact that the chain ladder is exactly the estimation of an overdispersed Poisson (ODP) model for the **incremental** payments: $E[Y_{ij}]=\exp(a_i+b_j)=\mu_{ij}$, $\mathrm{Var}(Y_{ij})=\phi\,\mu_{ij}$. The Poisson GLM with a row effect and a column effect gives the same reserve as the chain ladder.

The algorithm has five steps: (1) fit the GLM on the observed triangle and get the $\hat\mu_{ij}$; (2) compute the **Pearson residuals** $r_{ij}=(y_{ij}-\hat\mu_{ij})/\sqrt{\hat\mu_{ij}}$, corrected for the number of parameters; (3) **resample** these residuals with replacement and deduce a pseudo-observed triangle $y^*_{ij}=\hat\mu_{ij}+r^*_{ij}\sqrt{\hat\mu_{ij}}$; (4) **refit** the model on $y^*$ (estimation uncertainty); (5) **simulate** the future payments from an overdispersed Poisson distribution with mean $\hat\mu^*_{ij}$ (process uncertainty), and add them up. We repeat 1,000 times.

```python hide
sims, central, phi_odp = odp_bootstrap(I_li, n_boot=1000, seed=1)
q = np.percentile(sims, [5, 50, 75, 95, 99.5]) / 1e6
NUM("odp_central", central / 1e6); NUM("odp_gap_cl", abs(central - res_cl.sum()) / res_cl.sum()); NUM("odp_phi", phi_odp)
NUM("odp_sd", sims.std() / 1e6); NUM("odp_q5", q[0]); NUM("odp_q50", q[1]); NUM("odp_q75", q[2]); NUM("odp_q95", q[3]); NUM("odp_q995", q[4])
NUM("odp_ptrue", (sims < res_true.sum()).mean())
fig, ax = plt.subplots(figsize=(6.6, 3.9))
ax.hist(sims / 1e6, bins=40, color=BLUE, alpha=0.75)
ymax = ax.get_ylim()[1]
for val, c, txt, ha in ((res_cl.sum() / 1e6, INK, "chain ladder", "right"), (q[4], RED, "99.5%", "left"), (res_true.sum() / 1e6, ORANGE, "actual", "left")):
    ax.axvline(val, color=c, lw=1.5, ls="--" if txt == "actual" else "-"); ax.text(val, ymax * (0.95 if txt != "99.5%" else 0.8), (" " if ha == "left" else "") + txt + (" " if ha == "right" else ""), color=c, fontsize=9, ha=ha, va="top")
ax.set_xlabel("simulated total reserve ($ million)"); ax.set_ylabel("number of simulations"); ax.set_title("ODP bootstrap: distribution of the reserve (liability)")
fig.tight_layout(); fig.savefig("figures/ch02-bootstrap.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM odp_central 230.1591729255373
NUM odp_gap_cl 2.589714066911245e-14
NUM odp_phi 17905.953537868845
NUM odp_sd 5.624389026936706
NUM odp_q5 220.4491469814723
NUM odp_q50 230.36904524145166
NUM odp_q75 234.08453060055942
NUM odp_q95 239.36768219190765
NUM odp_q995 245.32955895210875
NUM odp_ptrue 0.983
```

![Distribution of the total liability reserve obtained with the overdispersed Poisson bootstrap (1,000 simulations); black line: chain ladder reserve; red line: 99.5% quantile; dashed orange line: reserve actually paid later.](figures/ch02-bootstrap.png)

The central reserve of the ODP model is \$230.2M, **identical to that of the chain ladder** (a gap of 0.000%), which confirms the equivalence announced above. The standard deviation of the simulated distribution is \$5.6M (against \$5.4M for Mack: the two methods measure the same thing and agree). The estimated dispersion is $\hat\phi\approx17{,}906$ dollars (the program had set it at \$20,000). The quantiles are: median \$230.4M, 75th percentile \$234.1M, 95th \$239.4M, 99.5th \$245.3M. The **reserve actually paid** (\$242.1M) sits at the 98th percentile of this distribution: it is within the range, but far from the center, which is consistent with what we know (the tail is not in the triangle).

```python hide
NUM("res_true_m", res_true.sum() / 1e6)
```
<!--output-->
```text
NUM res_true_m 242.12
```

> 🧪 **What are the quantiles of a reserve for?** Three things: (1) setting a **prudent** reserve (at the 75th percentile, for example); (2) measuring the **reserving risk** that Solvency II requires insurers to cover with capital (the difference between the 99.5th percentile and the mean, chapter 4, section 4.2); (3) comparing coverages or methods. A well-made bootstrap on a ten-year triangle remains a **rough** tool: a single pattern of residuals, years assumed independent, a fixed tail.

### 2.5.5 When the calendar assumption fails: the "shock" triangle

The third triangle was made with a **shock of +12%** on all the payments of calendar year 2022 (an entire diagonal), on top of the usual inflation. This is exactly the type of event that violates Mack's assumption. How can we detect it?

**Residuals by calendar year.** We fit the ODP model, compute the Pearson residuals of each cell, and arrange them **by diagonal**. If the pattern is stable, the residuals of a diagonal have no reason to share the same sign.

```python hide
def residuals(I):
    n, m = I.shape
    ii, jj = np.indices((n, m)); obs = ~np.isnan(I)
    X = np.zeros((obs.sum(), n + m - 1))
    X[np.arange(obs.sum()), ii[obs]] = 1
    mc = jj[obs] > 0
    X[np.arange(obs.sum())[mc], n + jj[obs][mc] - 1] = 1
    y = I[obs]; mod = sm.GLM(y, X, family=sm.families.Poisson()).fit()
    mu_ = mod.fittedvalues; phi_ = float(np.sum((y - mu_) ** 2 / mu_) / (len(y) - len(mod.params)))
    R = np.full((n, m), np.nan); R[obs] = (y - mu_) / np.sqrt(phi_ * mu_)
    return R
R_li, R_sh = residuals(I_li), residuals(I_sh)
def by_diag(R):
    n, m = R.shape
    return np.array([np.nanmean([R[i, d - i] for i in range(n) if 0 <= d - i < m and not np.isnan(R[i, d - i])]) for d in range(n)])
d_li, d_sh = by_diag(R_li), by_diag(R_sh)
NUM("res_diag_shock", d_sh[7]); NUM("res_diag_li_max", np.max(np.abs(d_li[1:])))
NUM("res_diag_shock_others", np.max(np.abs(np.delete(d_sh, 7)[1:])))
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9), sharey=True)
for a_, R_, tit in ((ax[0], R_li, "Liability triangle (stable)"), (ax[1], R_sh, "\"Shock\" triangle")):
    im = a_.imshow(R_, cmap=style.DIV, vmin=-3, vmax=3, aspect="auto")
    a_.set_xticks(range(R_.shape[1])); a_.set_yticks(range(R_.shape[0])); a_.set_yticklabels([str(a) for a in years])
    a_.set_xlabel("development delay"); a_.set_title(tit)
ax[0].set_ylabel("accident year")
for i in range(10):
    if 0 <= 7 - i <= 9:
        ax[1].plot(7 - i, i, ".", color=INK, ms=4)          # cells of the shock diagonal
fig.colorbar(im, ax=ax, shrink=0.8, label="Pearson residual")
fig.savefig("figures/ch02-residuals.png", dpi=200, bbox_inches="tight"); plt.close(fig)
mk_sh, se_sh, _ = mack(C_sh)
NUM("mack_se_sh", se_sh / 1e6); NUM("res_sh_cl", t_sh["CL without tail"]); NUM("res_sh_ft", t_sh["CL with tail"]); NUM("res_sh_true", t_sh["actual"])
err_ay = (res_sh["CL with tail"] - res_sh["actual"]) / np.maximum(res_sh["actual"], 1)
NUM("sh_err_max", np.max(np.abs(err_ay[3:]))); NUM("sh_ft_excess", t_sh["CL with tail"] / t_sh["actual"] - 1)
```
<!--output-->
```text
NUM res_diag_shock 1.4095507590710437
NUM res_diag_li_max 0.7302432014141081
NUM res_diag_shock_others 0.6049038355378633
NUM mack_se_sh 8.193940304940588
NUM res_sh_cl 242.20034027234587
NUM res_sh_ft 262.5898734590658
NUM res_sh_true 243.52
NUM sh_err_max 0.26182128277004063
NUM sh_ft_excess 0.07830927011771438
```

![Pearson residuals of the ODP model, cell by cell, for the stable triangle (left) and for the triangle with a calendar shock (right); red: payment above the model, blue: below. The shock diagonal (calendar year 2022, marked with black dots) appears as a reddish band.](figures/ch02-residuals.png)

On the stable triangle, the mean residual of a diagonal does not exceed 0.73 in absolute value; on the "shock" triangle, the 2022 diagonal has a mean residual of **1.41**, and no other exceeds 0.60. **The shock can be seen in one picture, well before it shows in the reserve.** Second symptom: Mack's error for the total goes from \$5.4M (stable triangle) to \$8.2M (shock triangle): the model perceives a disorder in the factors without locating it.

**And the reserve?** Without a tail, the chain ladder gives \$242.2M against \$243.5M actually paid: almost right. This is a **compensation** effect: the 2022 shock inflated the factors and the cumulative payments, which pushes the reserve up, while the missing tail pulls it down; the two effects almost cancel out. The proof that the method is not what is good here: as soon as we add the extrapolated tail, which amplifies the inflated factors, the reserve rises to \$262.6M, 8% too much (against 3% on the stable triangle). And, year by year, the gaps reach 26%. A compensation of this kind is **luck**, not a property of the method.

To see the damage when the luck runs out, let us move the shock to **the last diagonal** of the stable triangle (the payments of the current year are increased by 12%, and nothing happens afterwards):

```python hide
I_alt = I_li.copy()
n_, m_ = I_alt.shape
for i in range(n_):
    j = n_ - 1 - i
    I_alt[i, j] *= 1.12
C_alt = np.cumsum(np.where(np.isnan(I_alt), 0, I_alt), axis=1); C_alt[np.isnan(I_alt)] = np.nan
f_alt = chain_ladder_factors(C_alt); ft_alt = tail_factor(f_alt)[0]
_, u_alt = project(C_alt, f_alt, ft_alt); pay_alt = latest_cumulative(C_alt)
res_alt = (u_alt - pay_alt).sum()
NUM("alt_res", res_alt / 1e6); NUM("alt_excess", res_alt / res_true.sum() - 1)
# correction: we deflate the known shock diagonal
I_fix = I_alt.copy()
for i in range(n_):
    I_fix[i, n_ - 1 - i] /= 1.12
C_fix = np.cumsum(np.where(np.isnan(I_fix), 0, I_fix), axis=1); C_fix[np.isnan(I_fix)] = np.nan
f_fix = chain_ladder_factors(C_fix); ft_fix = tail_factor(f_fix)[0]
_, u_fix = project(C_fix, f_fix, ft_fix); res_fix = (u_fix - latest_cumulative(C_fix)).sum()
NUM("fix_res", res_fix / 1e6); NUM("fix_excess", res_fix / res_true.sum() - 1)
```
<!--output-->
```text
NUM alt_res 280.0406017094257
NUM alt_excess 0.1566190389452573
NUM fix_res 249.3248037683095
NUM fix_excess 0.029757160781056946
```

The chain ladder reserve goes to \$280.0M, 16% **more** than the reserve actually paid: the model took a calendar accident for a trend and spread it over the whole reserve. Corrected for the shock (if we know about it and deflate the diagonal), it comes back to \$249.3M (a gap of 3%). **What is at stake is not the method but knowledge of the portfolio**: knowing that a diagonal is abnormal is worth more than any amount of sophistication. The remedies all belong to the same family: excluding or deflating the doubtful diagonal in the factors, adding a **calendar effect** to the GLM (and accepting that it must be extended), or changing method (BF, which is less sensitive because it relies less on the last cumulative payment).

### 2.5.6 Comparing the methods with the actual payments

Let us sum up what each method gives, for the three triangles, with the gap to the reserve actually paid (in %):

```python hide
names = ["CL without tail", "CL with tail", "Bornhuetter-Ferguson", "Cape Cod"]
rows = []
for name in names:
    rows.append((name, f"{t_li[name]:.1f} ({100 * (t_li[name] / t_li['actual'] - 1):+.0f}%)", f"{t_pr[name]:.1f} ({100 * (t_pr[name] / t_pr['actual'] - 1):+.0f}%)", f"{t_sh[name]:.1f} ({100 * (t_sh[name] / t_sh['actual'] - 1):+.0f}%)"))
rows.append(("ODP bootstrap median (liability)", f"{q[1]:.1f} ({100 * (q[1] / t_li['actual'] - 1):+.0f}%)", "", ""))
rows.append(("reserve actually paid", f"{t_li['actual']:.1f}", f"{t_pr['actual']:.1f}", f"{t_sh['actual']:.1f}"))
tab_cmp = pd.DataFrame(rows, columns=["method ($ million)", "liability", "property", "shock"]).set_index("method ($ million)")
ec = lambda t, name: t[name] / t["actual"] - 1
for key, t_, name in (("ec_cc_li", t_li, "Cape Cod"), ("ec_cc_pr", t_pr, "Cape Cod"), ("ec_cc_sh", t_sh, "Cape Cod"), ("ec_cl0_pr", t_pr, "CL without tail"),
                      ("ec_cl0_li", t_li, "CL without tail"), ("ec_clt_li", t_li, "CL with tail"), ("ec_clt_sh", t_sh, "CL with tail"),
                      ("ec_bf_li", t_li, "Bornhuetter-Ferguson"), ("ec_bf_pr", t_pr, "Bornhuetter-Ferguson"), ("ec_bf_sh", t_sh, "Bornhuetter-Ferguson")):
    NUM(key, ec(t_, name))
```
<!--output-->
```text
NUM ec_cc_li -0.01590581541109848
NUM ec_cc_pr -0.01046232138809211
NUM ec_cc_sh 0.023849740192774638
NUM ec_cl0_pr -0.011846221970939652
NUM ec_cl0_li -0.04940040919572397
NUM ec_clt_li 0.029757160781056946
NUM ec_clt_sh 0.07830927011771438
NUM ec_bf_li -0.14324694279910088
NUM ec_bf_pr 0.2891335420623935
NUM ec_bf_sh -0.12869442301138057
```

```python hide-code
print(tab_cmp.to_string())
```
<!--output-->
```text
                                     liability     property         shock
method ($ million)                                                       
CL without tail                    230.2 (-5%)   31.9 (-1%)   242.2 (-1%)
CL with tail                       249.3 (+3%)   31.9 (-1%)   262.6 (+8%)
Bornhuetter-Ferguson              207.4 (-14%)  41.6 (+29%)  212.2 (-13%)
Cape Cod                           238.3 (-2%)   32.0 (-1%)   249.3 (+2%)
ODP bootstrap median (liability)   230.4 (-5%)                           
reserve actually paid                    242.1         32.3         243.5
```

Three lessons. **Cape Cod is the most consistent here** (gaps of −2%, −1% and +2%): its assumption (the same loss ratio for all years) is almost true in these data, and although it uses the same extrapolated tail as the chain ladder, it does not simply multiply the last cumulative payment of each year; in a portfolio whose ratio changes from one year to the next, it would lose this advantage. **The chain ladder** is excellent when the tail is short (property: −1%) and depends entirely on the tail when it is not: from −5% without a tail to +3% with the extrapolated tail for liability, and +8% on the shock triangle. **BF with a wrong prior is the worst of the methods** (−14%, +29% and −13%): it is stable, but it is stable around the wrong figure.

The practical conclusion is not "use Cape Cod": it is that **the largest gaps come from the assumptions (tail, prior, stability of the calendar), not from the estimators**. Hence the discipline: apply **several methods**, explain their differences, look at the residuals, then set the reserve with documented judgment. This is what actuaries call a *best estimate*, and it is also what Solvency II asks for (chapter 4, section 4.2).

> ✅ **Key takeaways.**
> - **BF** replaces the extrapolation of the last cumulative payment with a prior; it is an average of the chain ladder and the prior, weighted by the share paid. A wrong prior gives a wrong reserve; **Cape Cod** learns the prior from the data.
> - **Mack's** formula gives the prediction error of the chain ladder (process + estimation); it is a **floor**: it ignores the tail and breaks in the pattern.
> - The **ODP bootstrap** gives back the chain ladder reserve and its full **distribution**; its quantiles serve prudence and capital.
> - A **calendar shock** (diagonal) shows up in the residuals by diagonal; it can cancel out in the total and be paid for elsewhere. Knowledge of the portfolio comes before the method.
> - Good practice is to compare several methods and explain their differences, not to choose a single one.

> 📒 **Practice.** Workbook, chapter 2: application 2.8 and exercises 2.11 to 2.13 (Bornhuetter–Ferguson, Mack's error, bootstrap, diagnosis of a calendar shock).
