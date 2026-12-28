## 5.1 Life tables

This section builds the central object of life insurance: the **life table**. We start from what we observe (deaths and person-years lived), and derive rates, then probabilities, then a table; we ask whether the table of one year describes well the future of those who live through it; we smooth it with a parametric law; finally, we check whether the insured of a portfolio die less than the general population.

```python hide
ages = np.arange(100)
tab = {}
for s in "FM":
    for yr in (1980, 2019):
        tab[(s, yr)] = M[s][yr].to_numpy()
a_fit = np.arange(30, 100)
P_GM = gm_fit(a_fit, D["F"][2019].loc[a_fit].to_numpy(), E["F"][2019].loc[a_fit].to_numpy())
qF19 = extend(q_from_m(tab[("F", 2019)]), P_GM)
TF19 = life_table(qF19)
qM19 = extend(q_from_m(tab[("M", 2019)]), P_GM)
TM19 = life_table(qM19)
qV19 = extend(q_from_m(true_m("F", 2019)), P_GM)
TV19 = life_table(qV19)
# example cell: women aged 60 in 2019
d60, e60 = int(D["F"].loc[60, 2019]), float(E["F"].loc[60, 2019])
m60 = d60 / e60
NUM("d60", d60); NUM("e60", round(e60)); NUM("m60", round(m60, 5)); NUM("q60", round(1 - np.exp(-m60), 5))
NUM("sd_rel60", round(100 / np.sqrt(d60), 1))
NUM("m60_true", round(true_m("F", 2019)[60], 5))
NUM("q_exp_03", round(1 - np.exp(-0.3), 4)); NUM("q_act_03", round(0.3 / 1.15, 4))
NUM("e0F", round(TF19.e[0], 2)); NUM("e65F", round(TF19.e[65], 2)); NUM("e0M", round(TM19.e[0], 2)); NUM("e65M", round(TM19.e[65], 2))
NUM("e0V", round(TV19.e[0], 2)); NUM("e65V", round(TV19.e[65], 2))
NUM("l65F", round(TF19.l[65])); NUM("l100F", round(TF19.l[100], 1))
NUM("e60_i", round(e60)); NUM("m60_m", str(round(m60, 5))); NUM("q60_m", str(round(1 - np.exp(-m60), 5)))
NUM("q_exp_03_m", str(round(1 - np.exp(-0.3), 4))); NUM("q_act_03_m", str(round(0.3 / 1.15, 4)))
NUM("m60_pct", round(100 * m60, 2))
# checks of the statements made in the prose
assert abs(TF19.e[0] - TV19.e[0]) < 0.05 and abs(TF19.e[65] - TV19.e[65]) < 0.08
lt = np.array([100000.0]); qq = np.array([0.013, 0.014, 0.015, 0.016])
ll = 100000 * np.concatenate([[1], np.cumprod(1 - qq)])
assert np.allclose(ll, [100000, 98700, 97318.2, 95858.427, 94324.69], atol=0.1) and abs(np.prod(1 - qq) - 0.94325) < 1e-5
NUM("surv4", round(np.prod(1 - qq), 5))
```
<!--output-->
```text
NUM d60 340
NUM e60 25642
NUM m60 0.01326
NUM q60 0.01317
NUM sd_rel60 5.4
NUM m60_true 0.01253
NUM q_exp_03 0.2592
NUM q_act_03 0.2609
NUM e0F 74.39
NUM e65F 14.45
NUM e0M 71.54
NUM e65M 12.68
NUM e0V 74.37
NUM e65V 14.5
NUM l65F 81580
NUM l100F 78.6
NUM e60_i 25642
NUM m60_m 0.01326
NUM q60_m 0.01317
NUM q_exp_03_m 0.2592
NUM q_act_03_m 0.2609
NUM m60_pct 1.33
NUM surv4 0.94325
```

### 5.1.1 From observed deaths to the death rate

Take the cell "women aged 60 in 2019" of the population dataset. It contains an **exposure** of 25,642 person-years (each person aged 60 present all year counts for 1; a person who enters or leaves during the year counts for the fraction lived) and 340 deaths. The **central death rate** is the ratio

$$
m_{x} = \frac{D_x}{E_x} = \frac{ 340 }{ 25642 } \approx 0.01326 .
$$

This is a **rate per person-year**, not a probability: it reads "about 1.33 deaths per year per 100 people aged 60".

> 📐 **Why this ratio is the right estimator.** If the deaths of a cell follow a Poisson distribution, $D_x \sim \text{Poisson}(E_x\, m_x)$ (assumption: each person-year is exposed to a constant force of mortality $m_x$ and deaths are independent), the log-likelihood is $\ell(m) = D\ln m - E\,m + \text{const}$. Its derivative $D/m - E$ vanishes at $\hat m = D/E$, and the second derivative $-D/m^2$ gives the variance $\widehat{\text{Var}}(\hat m)= \hat m/E$. The relative error is therefore $1/\sqrt{D}$: with 340 deaths, about 5.4%. **It is the number of deaths, not the number of inhabitants, that sets the precision.**

The central rate is not yet the **probability of dying within the year**, $q_x$, which is what we expect from a table. If the force of mortality is constant over the year, the survival over the year is $e^{-m_x}$ and

$$
q_x = 1 - e^{-m_x}.
$$

Another common convention assumes that deaths are spread uniformly over the year, which gives $q_x = m_x/(1+m_x/2)$. At ordinary ages, the two formulas are indistinguishable (at age 60, $q_{60}\approx0.01317$); they diverge only where $m$ is large: for $m=0.3$, the first gives 0.2592 and the second 0.2609. The dataset of this chapter was simulated with the first one, which we adopt.

> 🧪 **What the programmed truth says here.** The true rate of this cell is 0.01253, against 0.01326 observed: the gap is of the order of the expected error (5.4%). From cell to cell there remains a Poisson noise, which tables smooth out and which hits small portfolios head-on (section 5.1.5).

The next figure shows death rates by age, in 1980 and in 2019, for both sexes. On a logarithmic scale, the adult part is almost **a straight line**: this is the Gompertz law (section 5.1.4). The high mortality of the very first ages and the higher level for men are features of the simulated dataset, inspired by real tables without copying them.

```python hide
fig, ax = plt.subplots(figsize=(8.2, 4.2))
for (s, yr), col, ls, name in [(("F", 1980), BLUE, "--", "women 1980"), (("F", 2019), BLUE, "-", "women 2019"), (("M", 1980), ORANGE, "--", "men 1980"), (("M", 2019), ORANGE, "-", "men 2019")]:
    ax.plot(ages, tab[(s, yr)], color=col, ls=ls, lw=1.6, label=name)
ax.set_yscale("log"); ax.set_xlabel("age"); ax.set_ylabel("central death rate $m_x$ (log scale)")
ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=2)
fig.savefig("figures/ch05-death-rates.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Death rates by age (logarithmic scale), women in blue and men in orange, in 1980 (dashed) and in 2019 (solid). Simulated data.](figures/ch05-death-rates.png)

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 and 5.2.

### 5.1.2 The life table

A **life table** follows a fictional cohort of $\ell_0 = 100{,}000$ births (the *radix*), applying the death probabilities $q_x$ to it age after age:

$$
\ell_{x+1} = \ell_x\,(1-q_x), \qquad d_x = \ell_x\,q_x = \ell_x-\ell_{x+1}.
$$

$\ell_x$ is the number of survivors at exact age $x$, $d_x$ the number of deaths between $x$ and $x+1$. From these we derive the **years lived** in the interval, $L_x \approx (\ell_x+\ell_{x+1})/2$, and the **life expectancy** at age $x$:

$$
e_x = \frac{\sum_{k\ge x} L_k}{\ell_x}.
$$

Here is an example by hand with rounded probabilities, $q_{60}=0.013$, $q_{61}=0.014$, $q_{62}=0.015$, $q_{63}=0.016$:

| Age $x$ | $q_x$ | $\ell_x$ | $d_x = \ell_x q_x$ |
|---|---|---|---|
| 60 | 0.013 | 100,000.0 | 1,300.0 |
| 61 | 0.014 | 98,700.0 | 1,381.8 |
| 62 | 0.015 | 97,318.2 | 1,459.8 |
| 63 | 0.016 | 95,858.4 | 1,533.7 |
| 64 | | 94,324.7 | |

We read, for example, that of a cohort of 100,000 people aged 60, 94,325 are still alive at 64: a 4-year survival probability of ${}_4p_{60} = 0.987 \times 0.986 \times 0.985 \times 0.984 = 0.94325$. The probability of surviving several years is **the product** of the yearly survival probabilities.

With the 100 "women, 2019" cells of the dataset (one per age), we build the table in three steps: rates, probabilities, table. Beyond age 99 the table is **extended to age 120** by a parametric law (section 5.1.4), and the last $q$ equals 1: without this closure, the table would stop and leave survivors with no fate.

```python
q = extend(q_from_m(M["F"][2019].to_numpy()), P_GM)       # death probabilities, closed at age 120
table = life_table(q)                                      # l_x, d_x, L_x, e_x
print(table.loc[[0, 30, 60, 65, 90], ["age", "q", "l", "e"]].round({"q": 4, "l": 0, "e": 2}).to_string(index=False))
```
<!--output-->
```text
 age      q        l     e
   0 0.0034 100000.0 74.39
  30 0.0007  98438.0 45.37
  60 0.0132  88055.0 18.22
  65 0.0209  81580.0 14.45
  90 0.2537   6897.0  2.81
```

In this fictional population, life expectancy at birth is 74.39 years for the women of 2019 (71.54 for men) and life expectancy at age 65 is 14.45 years (12.68 for men). Out of 100,000 female births, 81,580 reach age 65.

> 🧪 **Comparison with the truth.** The table built from the **true** rates gives 74.37 years at birth and 14.50 years at age 65, that is, gaps of about 0.02 year and 0.05 year: at this scale (tens of thousands of people at most ages), the Poisson noise is negligible. That will change with an insured portfolio (section 5.1.5).

> ⚠️ **Life expectancy at birth is an average over all mortalities.** It depends heavily on infant mortality and says nothing about the duration of a contract taken out at age 40. For life insurance, the useful quantities are the $q_x$ and the $e_x$ at issue ages, not $e_0$.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 and 5.2.

### 5.1.3 Period table or cohort table?

The table above is a **period table**: it combines the rates observed **in the same year** at all ages. It is a snapshot of 2019. It does not describe the life of a real person, who grows older while the rates change: a person aged 60 in 2019 will be 70 in 2029 and will then face the mortality of 2029 at age 70, which will probably be lower than the one the 2019 table assigns to them.

A **cohort table** (or generation table) instead follows a birth cohort $g$ along the diagonal: $q_x^{(g)}$ is the death probability at age $x$ during the year $g+x$. When mortality is falling, the cohort table is more favorable than the period table of the year of birth.

The dataset allows a clean experiment: the cohort born in 1920 is 60 in 1980 and 99 in 2019, so **its whole life from 60 to 100 is observed** in the 1980–2019 window. Let us compare the average number of years lived between 60 and 100 (a **partial** expectancy, truncated at age 100, in which every year begun counts as a full year: about half a year more than with the convention of $e_x$) according to three tables: the period table of 1980, that of 2019, and the 1920 cohort.

```python hide
def partial_60(m_seq):
    """partial life expectancy at age 60, truncated at age 100: sum of the survival probabilities over 0 to 39 years (convention: survival at the start of the year)"""
    surv = np.concatenate([[1.0], np.cumprod(np.exp(-np.asarray(m_seq)))])[:-1]
    return surv.sum(), np.concatenate([[1.0], np.cumprod(np.exp(-np.asarray(m_seq)))])
m_coh = np.array([D["F"].loc[60 + i, 1980 + i] / E["F"].loc[60 + i, 1980 + i] for i in range(40)])
e_coh, S_coh = partial_60(m_coh)
e_p80, S_p80 = partial_60(tab[("F", 1980)][60:100])
e_p19, S_p19 = partial_60(tab[("F", 2019)][60:100])
NUM("e_coh", round(e_coh, 2)); NUM("e_p80", round(e_p80, 2)); NUM("e_p19", round(e_p19, 2))
NUM("gap_coh_p80", round(round(e_coh, 2) - round(e_p80, 2), 2)); NUM("gap_p19_coh", round(round(e_p19, 2) - round(e_coh, 2), 2))
NUM("s80_coh", round(100 * S_coh[20], 1)); NUM("s80_p80", round(100 * S_p80[20], 1)); NUM("s80_p19", round(100 * S_p19[20], 1))
fig, ax = plt.subplots(figsize=(8.2, 4.0))
x = np.arange(60, 101)
ax.plot(x, 100 * S_p80, color=ORANGE, lw=1.8, label="1980 period table"); ax.plot(x, 100 * S_coh, color=VIOLET, lw=2.0, label="cohort born in 1920"); ax.plot(x, 100 * S_p19, color=BLUE, lw=1.8, label="2019 period table")
ax.set_xlabel("age"); ax.set_ylabel("survivors at age $x$ (% of those aged 60)"); ax.legend(frameon=False, fontsize=9, loc="upper right")
fig.savefig("figures/ch05-survival-tables.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM e_coh 16.71
NUM e_p80 15.9
NUM e_p19 18.71
NUM gap_coh_p80 0.81
NUM gap_p19_coh 2.0
NUM s80_coh 34.9
NUM s80_p80 30.9
NUM s80_p19 44.0
```

The results: 15.90 years lived between 60 and 100 with the 1980 period table, 16.71 with the actual 1920 cohort and 18.71 with the 2019 period table. The cohort lived **0.81 year longer** than the 1980 snapshot promised, because its mortality fell while it was growing older; and it lived **2.00 years less** than the 2019 snapshot would suggest, because it went through less favorable years. At age 80, 30.9% of the people aged 60 survive according to the 1980 table, 34.9% for the cohort, 44.0% according to the 2019 table.

![Survival curves from age 60: 1980 period table (orange), cohort born in 1920 (violet, observed from 1980 to 2019) and 2019 period table (blue). Simulated data.](figures/ch05-survival-tables.png)

> ⚠️ **The annuity actuary's pitfall.** Valuing a life annuity with today's period table **underestimates** its duration as soon as mortality is falling: the annuity will be paid for longer than expected and the reserves will be insufficient. This is **longevity risk** (section 5.3.4). The standard answer is to project mortality (a prospective cohort table): that is the purpose of the Lee–Carter model.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 and 5.2.

### 5.1.4 Smoothing: the Gompertz–Makeham law

There are two reasons to smooth. The first is **closure**: at very old ages the numbers dwindle and the observed rates are erratic, yet we need a complete table up to the limiting age. The second is **small numbers**: in an insured portfolio, deaths at each age are counted in tens, and the Poisson noise hides the structure.

The **Gompertz–Makeham** law describes the adult force of mortality by

$$
\mu(x) = A + B\,e^{c\,x}, \qquad A,\,B,\,c>0 .
$$

The constant term $A$ (Makeham) stands for a mortality that does not depend on age (accidents); the exponential term (Gompertz) describes **wear and tear**: mortality is multiplied by the same constant $e^{c}$ with each additional year of age, and **doubles every $\ln 2/c$ years**. The parameters are fitted by Poisson maximum likelihood, maximizing $\sum_x \left(D_x\ln m_x - E_x m_x\right)$ with $m_x \approx \mu(x+\tfrac12)$.

```python
a = np.arange(30, 100)                                        # fitted on adult ages
p = gm_fit(a, D["F"][2019].loc[a].to_numpy(), E["F"][2019].loc[a].to_numpy())
A_, B_, c_ = np.exp(p)                                         # parameters (we optimize their logarithms)
print(f"A = {A_:.1e}   B = {B_:.2e}   c = {c_:.4f}   doubling every {np.log(2) / c_:.2f} years")
```
<!--output-->
```text
A = 2.0e-15   B = 2.91e-05   c = 0.1013   doubling every 6.84 years
```

For the women of 2019, mortality doubles about every 6.84 years (the value programmed in the dataset is $c=0.1$, that is, 6.93 years). The estimated Makeham constant is zero to within the precision of the optimizer: ages 30 to 99 leave no room for a constant term. The fitted law stays close to the truth between ages 40 and 90 (within 10%) and departs from it at the ends: a three-parameter law does not replace a whole table, but **it extends one reasonably**. This is the law that closes our table at age 120.

> ⚠️ **Extrapolation is an assumption, not a measurement.** Beyond age 100, no death is observed in the table: it is extended by the Gompertz–Makeham law. Here the stakes are low: closing the table at 100 rather than 120 would change life expectancy at 65 by only 0.002 year, because only 79 survivors out of 100,000 births remain at age 100. The extrapolation would weigh much more for an older population, for lower mortality at very old ages, or for a joint annuity paid to the last survivor of a couple.

Smoothing is most useful for **insured portfolios**. The next figure compares, for the contracts observed from 2015 to 2019, the raw rates by age (with their 95% interval), the population table multiplied by 0.75 (the programmed level) and a Gompertz–Makeham law fitted directly to the portfolio. The raw rates are so scattered that no single age can be read on its own, whereas the smoothed form tells a coherent story.

```python hide
L = policy_year_rows(pf)
L["m_ref"] = [M[s].loc[ag, yr] for s, ag, yr in zip(L["sex"], L["age"], L["year"])]
by_age = L.groupby("age").apply(lambda g: pd.Series({"D": g["deaths"].sum(), "E": g["expo"].sum(), "Eref": (g["expo"] * g["m_ref"]).sum()}))
by_age = by_age[by_age["E"] > 0]
a_pf = by_age.index.to_numpy()
p_pf = gm_fit(a_pf, by_age["D"].to_numpy(), by_age["E"].to_numpy(), p0=(-8.0, -10.0, -2.3))
raw_rates = by_age["D"] / by_age["E"]
# exact Poisson interval of each raw rate
from scipy.stats import chi2
low = np.array([chi2.ppf(0.025, 2 * d) / 2 if d > 0 else 0 for d in by_age["D"]]) / by_age["E"].to_numpy()
high = np.array([chi2.ppf(0.975, 2 * (d + 1)) / 2 for d in by_age["D"]]) / by_age["E"].to_numpy()
ref075 = 0.75 * np.array([M["F"][2019].loc[x] * 0.5 + M["M"][2019].loc[x] * 0.5 for x in a_pf])
fig, ax = plt.subplots(figsize=(8.2, 4.2))
ax.errorbar(a_pf, raw_rates, yerr=[raw_rates - low, high - raw_rates], fmt="o", ms=3.2, color=MUTED, ecolor="#c3c2b7", lw=0.9, label="raw rates of the portfolio")
ax.plot(a_pf, ref075, color=BLUE, lw=1.6, label="0.75 × population (men and women in equal shares)")
ax.plot(a_pf, gm_mu(a_pf + 0.5, p_pf), color=ORANGE, lw=1.8, label="Gompertz–Makeham fitted to the portfolio")
ax.set_yscale("log"); ax.set_ylim(1e-4, 0.5); ax.set_xlabel("age"); ax.set_ylabel("death rate (log scale)")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.savefig("figures/ch05-portfolio-rates.png", dpi=200, bbox_inches="tight"); plt.close(fig)
NUM("dbl", round(np.log(2) / c_, 2)); NUM("dbl_true", round(np.log(2) / 0.1, 2))
qcut = qF19[:100].copy(); qcut[99] = 1.0
NUM("de65_cut", round(TF19.e[65] - life_table(qcut).e[65], 3))
NUM("n_ages_pf", len(a_pf)); NUM("median_deaths_age", int(by_age["D"].median()))
NUM("c_pf", round(float(np.exp(p_pf[2])), 4)); NUM("dbl_pf", round(np.log(2) / float(np.exp(p_pf[2])), 2))
NUM("sd_med", round(100 / np.sqrt(by_age["D"].median()), 0))
r_gm = gm_mu(np.arange(40, 91) + 0.5, P_GM) / true_m("F", 2019)[40:91]
assert r_gm.min() > 0.9 and r_gm.max() < 1.1, (r_gm.min(), r_gm.max())
assert abs(np.exp(p_pf[2]) - c_) < 0.01
```
<!--output-->
```text
NUM dbl 6.84
NUM dbl_true 6.93
NUM de65_cut 0.002
NUM n_ages_pf 55
NUM median_deaths_age 9
NUM c_pf 0.1069
NUM dbl_pf 6.48
NUM sd_med 33.0
```

![Mortality of the insured by age: raw rates with a 95% Poisson interval (gray), population table × 0.75 (blue) and Gompertz–Makeham law fitted to the portfolio (orange). Simulated data.](figures/ch05-portfolio-rates.png)

Over the 55 ages of the portfolio, the median is 9 deaths per age: each raw rate is known to within $1/\sqrt{D}$, that is, about 33% at the median age. The law fitted on these data alone doubles every 6.48 years, almost exactly like the population; the portfolio stands out by a lower **level**, not by a different slope.

> 🧭 **Going further: graduation methods.** Instead of a parametric law, we can smooth with the **Whittaker–Henderson** method: we look for the rates $\hat g$ that minimize $\sum_x w_x(m_x-\hat g_x)^2+\lambda\sum_x(\Delta^3\hat g_x)^2$, a compromise between fidelity to the data (weights $w_x$ equal to the exposures) and smoothness (small third differences). It is practiced in application 5.2 of the workbook.

> 📒 **Practice.** Workbook, chapter 5: application 5.2, exercise 5.3.

### 5.1.5 Do the insured die less than the population? The actual-to-expected ratio

An insurer does not price with the mortality of the general population: insured people are **selected** (a medical questionnaire screens out substandard risks), better off, and more careful about their health. The **actual-to-expected ratio** (A/E) measures this gap:

$$
\text{A/E} = \frac{\text{observed deaths}}{\text{expected deaths}} = \frac{\sum_i \delta_i}{\sum_i E_i\, m^{\text{ref}}(x_i,t_i)} ,
$$

where $\delta_i$ equals 1 if contract $i$ ended by death, $E_i$ is its exposure for the year and $m^{\text{ref}}$ the rate of the **reference table** for its sex, age and year. In the denominator, we sum over all contract-years **in force**: a contract issued in 2017 contributes exposure only from 2017 on, and that of an insured who died in 2016 is no longer counted afterwards.

On the 20,000 contracts of the portfolio, rebuilding the contract-year rows gives 85,325 rows, 84,909 years of exposure and 832 deaths. The reference table is the population of the same year and the same sex.

```python
L = policy_year_rows(pf)                                                 # one row per contract-year in force
L["expected"] = L["expo"] * np.array([M[s].loc[a, t] for s, a, t in zip(L["sex"], L["age"], L["year"])])
ae, low, high = ae_ci(L["deaths"].sum(), L["expected"].sum())            # exact 95% Poisson interval
print(f"actual {L['deaths'].sum()}  expected {L['expected'].sum():.1f}  A/E = {ae:.3f}  [{low:.3f}, {high:.3f}]")
```
<!--output-->
```text
actual 832  expected 1088.2  A/E = 0.765  [0.713, 0.818]
```

```python hide
NUM("n_rows", len(L)); NUM("expo_L", round(L["expo"].sum())); NUM("ae", round(ae, 3)); NUM("ae_low", round(low, 3)); NUM("ae_high", round(high, 3))
NUM("gain_pct", round(100 * (1 - ae))); NUM("expected", round(L["expected"].sum(), 1))
assert low < 0.75 < high
```
<!--output-->
```text
NUM n_rows 85325
NUM expo_L 84909
NUM ae 0.765
NUM ae_low 0.713
NUM ae_high 0.818
NUM gain_pct 24
NUM expected 1088.2
```

The actual-to-expected ratio is **0.765**, with a 95% interval of [0.713, 0.818]: the insured die about **24% less** than the population, and the programmed value (0.75) does lie in the interval. The interval rests on the assumption that the number of deaths follows a Poisson distribution whose expected value is $\text{A/E}_{\text{true}}\times$ expected, with the expected number assumed known (that is, we ignore the fact that the reference table is itself estimated with uncertainty).

> 📐 **How many deaths do we need?** For a ratio estimated to within ±10% (half-width of the 95% interval), we need $1.96/\sqrt{D}\le0.10$, that is, $D \ge 385$ deaths. For ±5%, we need 1,537. A portfolio of 20,000 contracts is enough here (832 deaths), but **not to compare subgroups**: the analysis by age or by contract is done with far fewer deaths per cell and wide intervals.

The same measure, broken down by age band, seems to show that the ratio is not constant:

```python hide-code
L["band"] = pd.cut(L["age"], [24, 40, 50, 60, 70, 100], labels=["25–40", "41–50", "51–60", "61–70", "71+"])
tab_ae = []
for t, g in L.groupby("band", observed=True):
    r, b, h = ae_ci(int(g["deaths"].sum()), g["expected"].sum())
    tab_ae.append((t, int(g["deaths"].sum()), round(g["expected"].sum(), 1), round(r, 3), round(b, 3), round(h, 3)))
print(pd.DataFrame(tab_ae, columns=["age band", "deaths", "expected", "A/E", "lower bound", "upper bound"]).to_string(index=False))
```
<!--output-->
```text
age band  deaths  expected   A/E  lower bound  upper bound
   25–40      18      31.0 0.580        0.344        0.917
   41–50      55      77.4 0.710        0.535        0.925
   51–60     162     209.8 0.772        0.658        0.901
   61–70     375     496.2 0.756        0.681        0.836
     71+     222     273.7 0.811        0.708        0.925
```

The table seems to show a ratio that **grows with age** (from 0.58 to 0.81): we might recognize the classic pattern of medical selection wearing off with age. But **the programmed selection is the same at every age** (a factor of 0.75 on the rate), and the intervals say so: each of them contains the value 0.75. The differences between bands are **sampling noise**, all the stronger when a band has few deaths (the first has only 18). Reading a trend into this table would be a mistake: it is exactly what happens when a portfolio is cut too finely.

```python hide
NUM("ae_min", round(min(r[3] for r in tab_ae), 2)); NUM("ae_max", round(max(r[3] for r in tab_ae), 2)); NUM("d_band1", tab_ae[0][1])
assert all(r[4] < 0.75 < r[5] for r in tab_ae)
```
<!--output-->
```text
NUM ae_min 0.58
NUM ae_max 0.81
NUM d_band1 18
```

```python hide
ae_i = pd.DataFrame(tab_ae, columns=["t", "D", "E", "r", "b", "h"])
fig, ax = plt.subplots(figsize=(7.6, 3.6))
y = np.arange(len(ae_i))[::-1]
ax.errorbar(ae_i["r"], y, xerr=[ae_i["r"] - ae_i["b"], ae_i["h"] - ae_i["r"]], fmt="o", color=BLUE, ecolor=BLUE, capsize=3, lw=1.4)
ax.axvline(0.75, color=ORANGE, lw=1.4, ls="--"); ax.axvline(1.0, color=MUTED, lw=1.0, ls=":")
ax.text(0.755, y[0] + 0.45, "programmed truth: 0.75", color=ORANGE, fontsize=8.5, ha="left", va="bottom")
ax.text(1.005, y[-1] - 0.45, "population", color=MUTED, fontsize=8.5, ha="left", va="top")
ax.set_yticks(y); ax.set_yticklabels(ae_i["t"]); ax.set_xlabel("actual-to-expected ratio (95% interval)"); ax.set_ylabel("age band")
ax.set_xlim(0.3, 1.25); ax.set_ylim(y[-1] - 0.9, y[0] + 0.9)
fig.savefig("figures/ch05-ae-bands.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Actual-to-expected ratio by age band with its 95% Poisson interval. The dashed orange line is the programmed value (0.75) and the dotted gray line the mortality of the population (1). Simulated data.](figures/ch05-ae-bands.png)

What do we do with such a ratio? There are two classic uses: **pricing with a reference table multiplied by a coefficient** ($q^{\text{insured}}\approx 0.75\,q^{\text{pop.}}$, in practice applied to the rate $m$ rather than to $q$), as long as the portfolio's data do not justify an experience table of its own; and **monitoring** the ratio over time (a drift toward 1 signals a selection that is deteriorating or a population that is changing). The corresponding price, and its sensitivity to the table, are the subject of section 5.2.

> ⚠️ **Pitfalls of the actual-to-expected ratio.** (1) The reference table must match the sex, the period and the **definition of age** (age last birthday, or nearest age): a definition shifted by half a year changes the ratio by several percent. (2) An overall ratio can hide very different subpopulations (by contract, by sum insured): large sums insured weigh more in the cost than in the number of deaths, and we then compute an A/E **weighted by the sum insured**. (3) It says nothing about the **cause**: medical selection, effect of the contract, underwriting method.

> ✅ **Key takeaways (5.1).**
> - The central rate is $m_x=D_x/E_x$ (maximum likelihood estimator of a Poisson model); the death probability is $q_x=1-e^{-m_x}$ if the force is constant over the year; the relative precision is $1/\sqrt{D}$.
> - A table gives $\ell_x$, $d_x$, $L_x$, $e_x$; survival over several years is a **product** of yearly survival probabilities.
> - A **period table** is a snapshot; a **cohort table** follows a generation. With falling mortality, the former underestimates the lifetime of the living: this is longevity risk.
> - Gompertz–Makeham smooths and extends, but extrapolation remains an assumption.
> - The **actual-to-expected ratio** measures the gap from a reference table, with a Poisson interval: it takes nearly 400 deaths to reach ±10%.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.3, exercises 5.1 to 5.4.
