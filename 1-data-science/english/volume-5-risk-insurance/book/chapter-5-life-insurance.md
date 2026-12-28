# Chapter 5: ➕ Life Insurance

> "To insure a life is to put a price on a date that nobody knows, relying on what we know about all the others."

> 🧭 **Optional chapter.** The rest of the volume does not depend on it. It shows how the tools of the previous chapters (Poisson count model, likelihood, out-of-time validation, quantiles of a simulated distribution) serve another branch of actuarial work: the one where we promise to pay **in twenty, forty or sixty years**. It is best read after chapter 2 (frequency, severity, pricing) and chapter 3 (risk measures).

In non-life insurance (chapter 2), a contract lasts one year and we can correct ourselves every year: if the claims experience worsens, we raise the premium at renewal. In **life** insurance, the promise is a long-term one: an annuity paid until death, a sum guaranteed at a distant age, a premium set **today** for decades. The price of such a contract therefore rests on three ingredients: **a life table** (what is the probability of dying at each age?), **a discount rate** (what is a dollar paid in thirty years worth today?) and **a projection** (will tomorrow's mortality look like today's?). This chapter follows exactly that order.

## The path of this chapter

- **5.1 Life tables.** We go from observed deaths and exposures to rates, then to death probabilities, then to the table ($\ell_x$, $d_x$, $e_x$). We compare period tables and cohort tables, smooth with the Gompertz–Makeham law, and use an **actual-to-expected ratio** to measure whether insured people die less than the population.
- **5.2 Life insurance mathematics.** We discount: death benefit $A_x$, life annuity $\ddot a_x$, the relation $A_x = 1 - d\,\ddot a_x$, level premiums from the equivalence principle, policy reserves, and the sensitivity to the technical interest rate and to the table.
- **5.3 The Lee–Carter model.** We model the **trend**: $\ln m_{x,t} = a_x + b_x k_t$. We fit it by singular value decomposition, project the index $k_t$, **compare with the programmed truth**, and quantify the **longevity risk** of an annuity portfolio.

The common thread is that of the volume: **put a number on a risk, then prove that the number holds**. Here the answer has a fortunate feature: the data are simulated from a known model, so that every estimate can be compared with the truth, which reality never allows.

## The chapter's data

> 📦 **Data.** Two datasets, both **simulated** (fixed seeds; generator `build/risk_data5.py`).
> - `population_mortality.csv`: the deaths and the exposures to risk of a **fictional population**, by sex (F, M), age (0 to 99) and year (1980 to 2019), that is, 8,000 rows. Its mortality follows a Lee–Carter model **exactly** (section 5.3), with a known truth: `mortality_truth.csv` ($a_x$, $b_x$) and `mortality_true_kt.csv` ($k_t$).
> - `life_portfolio.csv`: 20,000 contracts of a fictional mutual insurer (10-year or 20-year term, whole life), observed from 2015 to 2019, each with its issue age, sum insured, observed exposure and death indicator. The mortality of the insured was programmed at **75% of that of the population**.
>
> None of the data are real: the orders of magnitude are plausible, but the life expectancy at birth (about 74 years for the women of this fictional population) is not that of any given country.


A glance at a few rows of the population dataset is enough to fix the vocabulary: one row per year, age and sex, with the **exposure** (the number of person-years lived in the cell) and the observed **deaths**.

```python
print(pop[(pop["year"] == 2019) & (pop["sex"] == "F")].iloc[[0, 30, 60, 90]].to_string(index=False))
```
<!--output-->
```text
 year  age sex  exposure  deaths        m
 2019    0   F   98750.0     332 0.003362
 2019   30   F   51759.3      37 0.000715
 2019   60   F   25642.5     340 0.013259
 2019   90   F   14196.2    4154 0.292614
```

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (period tables, smoothing and graduation, actual-to-expected ratio, actuarial values, reserves, Lee–Carter, longevity risk, out-of-time validation) and exercises 5.1 to 5.12.


## 5.1 Life tables

This section builds the central object of life insurance: the **life table**. We start from what we observe (deaths and person-years lived), and derive rates, then probabilities, then a table; we ask whether the table of one year describes well the future of those who live through it; we smooth it with a parametric law; finally, we check whether the insured of a portfolio die less than the general population.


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


The actual-to-expected ratio is **0.765**, with a 95% interval of [0.713, 0.818]: the insured die about **24% less** than the population, and the programmed value (0.75) does lie in the interval. The interval rests on the assumption that the number of deaths follows a Poisson distribution whose expected value is $\text{A/E}_{\text{true}}\times$ expected, with the expected number assumed known (that is, we ignore the fact that the reference table is itself estimated with uncertainty).

> 📐 **How many deaths do we need?** For a ratio estimated to within ±10% (half-width of the 95% interval), we need $1.96/\sqrt{D}\le0.10$, that is, $D \ge 385$ deaths. For ±5%, we need 1,537. A portfolio of 20,000 contracts is enough here (832 deaths), but **not to compare subgroups**: the analysis by age or by contract is done with far fewer deaths per cell and wide intervals.

The same measure, broken down by age band, seems to show that the ratio is not constant:

```text
age band  deaths  expected   A/E  lower bound  upper bound
   25–40      18      31.0 0.580        0.344        0.917
   41–50      55      77.4 0.710        0.535        0.925
   51–60     162     209.8 0.772        0.658        0.901
   61–70     375     496.2 0.756        0.681        0.836
     71+     222     273.7 0.811        0.708        0.925
```

The table seems to show a ratio that **grows with age** (from 0.58 to 0.81): we might recognize the classic pattern of medical selection wearing off with age. But **the programmed selection is the same at every age** (a factor of 0.75 on the rate), and the intervals say so: each of them contains the value 0.75. The differences between bands are **sampling noise**, all the stronger when a band has few deaths (the first has only 18). Reading a trend into this table would be a mistake: it is exactly what happens when a portfolio is cut too finely.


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


## 5.2 Life insurance mathematics

A life table gives probabilities; a life insurance contract gives **cash flows** that depend on the insured being alive or dead. This section connects the two: we compute what a sum paid on death and an annuity paid as long as the insured lives are worth today, we derive the **premium** from the equivalence principle, then the **reserve** that the insurer must hold during the contract, and we measure how sensitive these figures are to two assumptions that change from one year to the next: the discount rate and the table.


### 5.2.1 Discounting: what a future dollar is worth

A dollar paid in one year is worth less today than a dollar paid right away, because the money could be invested. With an annual interest rate $i$, the **present value** of a dollar paid in $n$ years is $v^n$, where $v = 1/(1+i)$ is the **discount factor**. We also define the rate of discount $d = 1 - v = i\,v$ and the force of interest $\delta = \ln(1+i)$. With $i=2\%$, we have $v=0.980392$ and $d=0.019608$: these are **rates for illustration**, chosen to keep the calculations readable, not market rates (the technical rate of a real contract is set by prudential rules and by the financial environment).

In life insurance, a cash flow is also **random**: we pay it only if the insured is alive (annuity) or only if they die (death benefit). The **actuarial present value** is the expected value of the present value of these flows: for each possible flow, we multiply its discounted amount by its probability.

Here is the simplest calculation by hand: a **3-year term insurance** taken out at age 60, which pays a sum of \$100,000 at the end of the year of death if death occurs within 3 years, with the rounded probabilities $q_{60}=0.013$, $q_{61}=0.014$, $q_{62}=0.015$ and $i=2\%$. There are three ways to pay: dying at 60, at 61 or at 62. The probabilities of these three events are $q_{60}$, $p_{60}q_{61}$ and $p_{60}p_{61}q_{62}$ (one must survive until the year of death), and the sums are paid in 1, 2 and 3 years respectively:

$$
A^{1}_{60:\overline{3}|} = v\,q_{60} + v^2\,p_{60}q_{61} + v^3\,p_{60}p_{61}q_{62}
= 0.012745 + 0.013281 + 0.013756 = 0.039782 .
$$

The \$100,000 benefit therefore has an actuarial value of **\$3,978.2**: this is the **pure single premium** of the contract, the sum which, paid today, would be enough to pay the claims on average. If the customer prefers to pay every year, in advance and for as long as they are alive, we first compute the present value of a **temporary annuity** of \$1 per year paid at the start of each year while the insured is alive:

$$
\ddot a_{60:\overline{3}|} = 1 + v\,p_{60} + v^2\,p_{60}p_{61} = 1 + 0.96765 + 0.93539 = 2.90304 .
$$

The annual premium $P$ must satisfy the **equivalence** "present value of premiums = present value of benefits", that is, $P\times 2.90304 = 3{,}978.2$ and $P = 3{,}978.2/2.90304 = $ **\$1,370.4 per year**. The calculation is checked in hidden code. That is the whole principle: the rest of the section applies it to longer horizons, replacing the three hand-picked probabilities with the table.

> 💡 **Intuition.** A premium is an **average price**, computed as if we knew the probabilities. Each individual customer will pay more or less than their actual cost; it is pooling (the law of large numbers) that makes the operation sustainable for the insurer. What the law of large numbers does not solve is the error on the probabilities themselves (section 5.3.4).

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.5.

### 5.2.2 Death benefit and life annuity

Let us extend the calculation of the previous section to the whole life of the insured. Write ${}_kp_x$ for the probability of surviving $k$ years from age $x$; the benefit of \$1 paid at the end of the year of death (**whole life insurance**) and the annuity of \$1 per year paid in advance while the insured is alive (**life annuity**) have the actuarial values

$$
A_x = \sum_{k\ge 0} v^{k+1}\; {}_kp_x\, q_{x+k},
\qquad
\ddot a_x = \sum_{k\ge 0} v^{k}\; {}_kp_x .
$$

These sums are computed backward along the table, since each value can be written from that of the next age:

$$
A_x = v\,q_x + v\,p_x\,A_{x+1},
\qquad
\ddot a_x = 1 + v\,p_x\,\ddot a_{x+1},
$$

with, at the closing age $\omega$ where $q_\omega = 1$, $A_\omega = v$ and $\ddot a_\omega = 1$ (the last payment is made once, then nothing more). The first recursion reads: "either I die this year, and the benefit is paid (discounted); or I survive, and I start again from $A_{x+1}$".

> 📐 **Relation between death benefit and annuity: $A_x = 1 - d\,\ddot a_x$.** Write $p_k = {}_kp_x$ for short, with $p_0=1$ and $q_{x+k}\,p_k = p_k - p_{k+1}$. Then
> $$A_x=\sum_{k\ge0}v^{k+1}(p_k-p_{k+1}) = v\sum_{k\ge0}v^kp_k - \sum_{k\ge0}v^{k+1}p_{k+1}.$$
> The first term equals $v\,\ddot a_x$. The second, setting $j=k+1$, equals $\sum_{j\ge1}v^jp_j=\ddot a_x - 1$. Hence $A_x = v\,\ddot a_x - \ddot a_x + 1 = 1-(1-v)\ddot a_x = 1 - d\,\ddot a_x$. $\square$
> The interpretation: a sum paid on death and a life annuity are two sides of the same thing. Knowing one gives the other, and the premiums of a portfolio of death insurance and annuities can be computed from a single quantity.

Let us apply this to the 2019 table for women, closed at age 120, with $i=2\%$:

```python
A, a = actuarial_values(qF19, I)                # A_x and ä_x for all ages, by backward recursion
for x in (30, 40, 50, 60, 65):
    print(f"age {x}:  A_x = {A[x]:.4f}   ä_x = {a[x]:.3f}   1 - d·ä_x = {1 - D_ * a[x]:.4f}")
```
<!--output-->
```text
age 30:  A_x = 0.4150   ä_x = 29.833   1 - d·ä_x = 0.4150
age 40:  A_x = 0.5001   ä_x = 25.494   1 - d·ä_x = 0.5001
age 50:  A_x = 0.5964   ä_x = 20.586   1 - d·ä_x = 0.5964
age 60:  A_x = 0.7001   ä_x = 15.297   1 - d·ä_x = 0.7001
age 65:  A_x = 0.7519   ä_x = 12.653   1 - d·ä_x = 0.7519
```

At age 65, a sum of \$1 paid on death is worth \$0.7519 today and an annuity of \$1 per year paid in advance is worth \$12.653: in other words, the annuity is worth about twelve and a half years of payments, once discounted and weighted by survival. The last column, computed from the annuity, **recovers** $A_x$ up to rounding (the gap is below $10^{-10}$ at every age: this is the identity proved above).

The two quantities move in opposite directions with age: the older the insured, the closer the death benefit is to 1 (death is near) and the less the annuity costs (few years are left to pay). The figure shows both curves for the two sexes; the gap between men and women is that of their tables: the annuity of a man aged 65 costs less than that of a woman, his death benefit more.


![Actuarial value of a death benefit of \$1 (left) and of a life annuity of \$1 per year paid in advance (right), by age, at 2% and with the 2019 table: women in blue, men in orange. Simulated data.](figures/ch05-actuarial-values.png)

At age 65, a woman's annuity is worth 12.653 and a man's 11.353 (for \$1 per year); the death benefit is worth 0.7519 for a woman and 0.7774 for a man.

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.6.

### 5.2.3 Premiums: the equivalence principle

**Equivalence principle.** At issue, the actuarial value of the premiums the customer will pay must equal that of the benefits the insurer will pay:

$$
\mathbb E[\text{PV of premiums}] = \mathbb E[\text{PV of benefits}] .
$$

If the premium is paid all at once (**single premium**), it is simply the actuarial value of the benefits: $\Pi = C\,A_x$ for a sum insured $C$ in whole life insurance. If it is paid every year, in advance, as long as the insured is alive and the contract runs (**level premium**), it is the actuarial value of the benefits divided by that of the premium annuity:

$$
P = \frac{C\,A^{1}_{x:\overline{n}|}}{\ddot a_{x:\overline{n}|}} \quad\text{(} n \text{-year term)}, \qquad
P = \frac{C\,A_x}{\ddot a_x} \quad\text{(whole life)} .
$$

The premium obtained this way is the **pure premium**: it covers the average cost of mortality, nothing else. The **gross premium** adds the loadings (acquisition and administration expenses, safety and profit margin), often expressed as a percentage of the premium or of the sum insured.

The next table gives, for a sum insured of \$1,000, the annual pure premium of a 20-year term insurance and of a whole life insurance, at ages 30, 40, 50 and 60, for both sexes (2019 population table, $i=2\%$).

```text
 age  20-year term F  20-year term M  whole life F  whole life M
  30            1.74            2.26         13.91         15.19
  40            4.59            5.90         19.62         21.58
  50           12.31           16.04         28.97         32.43
  60           32.46           40.82         45.76         52.26
```


The table is instructive. For women, the 20-year term insurance costs \$1.74 per year for \$1,000 at age 30 and \$32.46 at age 60: **19 times more**, because mortality grows exponentially. Whole life insurance, which is certain to pay one day, is much more expensive at age 30 than term insurance (since the premium finances a sum that will actually be paid), but the relative gap narrows with age. Men pay more than women: at age 60, their term premium is 1.26 times that of a woman.

> ⚠️ **Pricing by sex: a regulatory point.** The figures above price men and women differently because **their tables differ**. In some jurisdictions, the use of sex as a rating factor is prohibited or restricted: pricing then uses a single table, which shifts a cost from one population to the other. This is a matter of local rules, which this volume does not settle: always check the law in force.

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.5.

### 5.2.4 Policy reserves

With a level premium, the customer pays **too much** at the beginning (since mortality is still low) and **not enough** at the end (since it has become high): the surplus of the early years is set aside to cover the deficit of the later ones. This reserve, which the insurer must build up and keep on its balance sheet at every moment of the contract, is the **policy reserve**. With the **prospective method**, it is the difference between what remains to be paid to the insured and what remains to be received from them:

$$
{}_tV = C\,A^{1}_{x+t:\overline{n-t}|} - P\,\ddot a_{x+t:\overline{n-t}|} \qquad (\text{at age } x+t, \text{ just before the premium due at } t).
$$

With the **retrospective method**, it is the accumulation of the past: the premiums received, accumulated at rate $i$ and with survival ("spread over the insured who are still there"), minus the claims paid, accumulated in the same way:

$$
{}_tV = \frac{1}{{}_tp_x}\left[P\sum_{k=0}^{t-1}(1+i)^{t-k}\,{}_kp_x \;-\; C\sum_{k=0}^{t-1}(1+i)^{t-k-1}\,{}_kp_x\,q_{x+k}\right].
$$

> 📐 **The two methods agree (sketch).** By construction (equivalence), the actuarial value of the benefits minus that of the premiums, over the whole term of the contract, is zero. Cut this term in two at time $t$. The future part, seen from $t$ for an insured still alive, equals ${}_tV$ (this is the prospective definition). The past part, seen from $t$ (accumulated at rate $i$ and with survival, that is, divided by ${}_tp_x$), equals "claims paid minus premiums received", which is the opposite of the retrospective expression; since the two parts add up to zero, the two expressions are equal. They remain so only **if the technical basis (table, rate) is the same from start to finish**: if we change the table during the contract, the two methods diverge.

For a 20-year term insurance taken out at age 40 for a sum insured of \$100,000, the annual pure premium is 100 × the premium per thousand, that is, about \$459.5, and the reserve follows a hump-shaped curve: positive, growing at first, then brought back to zero at maturity (the contract leaves nothing more to pay).


![Policy reserve of a 20-year term insurance taken out at age 40, sum insured of \$100,000 and pure level premium, as a function of the number of years elapsed (2019 table, i = 2%).](figures/ch05-reserve.png)

The reserve reaches \$2,214 in year 11, about 2.2% of the sum insured, then falls back toward zero. This is not an accounting detail: it is money that, **at every moment**, belongs in practice to the insured and that the insurer must be able to back with assets (chapter 7 on asset-liability matching). The hidden code checks that the two methods give the same values (maximum gap of the order of 8.1e-12), that the reserve is zero at the start and at the end, and that **Thiele's recursion** in discrete time, $(\,{}_tV+P)(1+i) = q_{x+t}\,C + p_{x+t}\,{}_{t+1}V$, holds at every step: "what I hold at the start of the year, plus the premium, with interest, pays the possible claim and funds next year's reserve for the survivors".

> 🧭 **Going further: Thiele in continuous time.** In continuous time, the same relation becomes Thiele's differential equation, $\dfrac{d\,{}_tV}{dt} = \delta\,{}_tV + P - \mu_{x+t}\,\big(C - {}_tV\big)$: the reserve grows with interest and premiums and shrinks by the **sum at risk** $C - {}_tV$ multiplied by the force of mortality. The way it reads, "the reserve is funded by the gap between the premium and the cost of risk", helps to understand savings contracts, which we do not cover.

> ⚠️ **What this reserve leaves out.** We assumed that all the insured stay until the end of the contract. In practice, **surrenders** and **lapses** (choices of the customer) play a central role in life insurance savings products, and future expenses were not counted. A real reserve includes the best estimate of the cash flows, with these elements, and a risk margin (chapter 4, section 4.2).

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercise 5.8.

### 5.2.5 Sensitivity: technical rate, table and longevity

A premium or a reserve depends on two assumptions **that age**. Let us measure their influence on two opposite contracts: a 20-year term insurance at age 40 (the risk is that the insured dies) and a life annuity at age 65 (the risk is that they live a long time).

```text
                       20-year term at age 40 ($)  annuity at age 65 ($)
1980 table                                    8.2                10947.6
2019 table                                    4.6                12652.9
insured (0.75 × 2019)                         3.5                14079.7
```


The table is read in two steps. **From one table to the other**, the two contracts move in **opposite directions**. Between 1980 and 2019 mortality fell: the term insurance became 44% cheaper, while the annuity costs 15.6% more, because it will be paid for longer. Using the 1980 table to price an annuity in 2019 would therefore have **underestimated** its cost by 13.5% (\$1,705 missing out of \$12,653): that is longevity risk in one sentence.

**From the population to the insured**, moving to the mortality of people with death cover (0.75 × the 2019 table, section 5.1.5) lowers the term premium by 25% and **raises** the cost of the annuity by 11.3%: the same selection that makes death insurance cheaper makes annuities more expensive. This is why insurers use **separate** tables for the two types of contract, and why medical selection makes no sense for annuities (we tend to see the opposite: customers who know they are in good health buy annuities).

**The technical rate** acts differently, because the flows are far away. When it goes from 1% to 2% and then to 3%, the cost of an annuity of \$1,000 per year at age 65 goes from \$13,720 to \$12,653 and then to \$11,723, and the annual premium per thousand of the term insurance from \$4.78 to \$4.59 and then to \$4.42. Between 1% and 3%, the annuity falls by 15% and the term insurance by 8%: **the more distant the flow, the more discounting matters**.

> 🧪 **A natural hedge.** A mutual insurer that holds both death contracts and annuities enjoys a partial hedge: if mortality falls faster than expected, it loses on the annuities and gains on the death contracts. The hedge remains imperfect, because the ages and the amounts do not match. Chapters 6 (reinsurance) and 7 (asset-liability) discuss how such a balance is managed.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercise 5.7.

> ✅ **Key takeaways (5.2).**
> - The actuarial value of a flow is its discounted amount, weighted by its probability. $A_x = \sum v^{k+1}{}_kp_x q_{x+k}$ and $\ddot a_x=\sum v^k {}_kp_x$ are computed by backward recursion, and $A_x = 1-d\,\ddot a_x$.
> - The **equivalence principle** sets the pure premium: $P = C\,A/\ddot a$. The gross premium adds the loadings.
> - The **policy reserve** is ${}_tV = $ future benefits − future premiums (prospective method); it equals the retrospective method as long as the technical basis does not change.
> - The table and the technical rate are **assumptions**: a table that is too old underprices annuities, selection makes death cover cheaper but annuities more expensive, and discounting weighs more on distant flows.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.5 to 5.8.


## 5.3 The Lee–Carter model

Section 5.1 showed that the table of one year is not that of the insured's lifetime: mortality **falls**, and it must be projected. The **Lee–Carter** model (1992) is the historical reference for doing so: it fits in one equation, is estimated by a singular value decomposition, and sums up the evolution of mortality at all ages in **a single time index**, which we extend like a time series. This section fits it to our data, compares it with the **programmed truth**, projects it, tests it out of time, then puts a number on the **longevity risk** of an annuity portfolio.


### 5.3.1 The model

The Lee–Carter model describes the logarithm of the death rate at age $x$ in year $t$ by

$$
\ln m_{x,t} = a_x + b_x\,k_t + \varepsilon_{x,t}.
$$

Each term has a precise role:

- $a_x$ is the **average profile**: the logarithm of the rate at age $x$, averaged over the period (the J-shaped curve of the rates in section 5.1.1).
- $k_t$ is the **time index**: one number per year, which sums up the general level of mortality. When $k_t$ falls, mortality falls at every age.
- $b_x$ is the **sensitivity of age $x$** to this index. If $k$ changes by $\Delta k$, the rate at age $x$ is multiplied by $e^{b_x\Delta k}$.

A few figures help to read $b_x$: in this population, $b_{20}=0.0129$, $b_{35}=0.0145$, $b_{60}=0.0106$ and $b_{90}=0.0042$ (true values). With a drift of $-1.2$ per year for $k_t$, mortality falls each year by about 1.3% at age 60 and 1.5% at age 20. The improvement is therefore **uneven** across ages, and this is precisely what the term $b_x$ can represent (with the same $b_x$ at every age, the decline would instead be the same everywhere).

> 📐 **Identification: why two constraints.** The model is not identifiable as it stands: if $(a_x, b_x, k_t)$ fits, then $(a_x + c\,b_x,\; b_x,\; k_t - c)$ gives exactly the same rates (we move a constant from $k$ to $a$), and so does $(a_x,\; \lambda b_x,\; k_t/\lambda)$ (we trade a scale between $b$ and $k$). We therefore fix these two degrees of freedom with
> $$\sum_t k_t = 0, \qquad \sum_x b_x = 1 .$$
> The first makes $a_x$ equal to the average over time of $\ln m_{x,t}$ (this is what we compute first); the second gives $k_t$ the unit of a change in the "average rate" and makes the $b_x$ comparable to shares. **This convention is arbitrary**: changing the normalization changes the value of $k_t$ without changing the fitted rates. When we compare estimates with the truth, we must therefore use the same conventions: that is the case here, since the programmed truth satisfies $\sum_t k_t = 0$ and $\sum_x b_x = 1$.

> 📒 **Practice.** Workbook, chapter 5: exercise 5.9.

### 5.3.2 Fitting by singular value decomposition

Once $a_x$ is estimated by the row mean of the matrix of $\ln m_{x,t}$ (ages in rows, years in columns), the centered matrix $Z_{x,t} = \ln m_{x,t} - \hat a_x$ should factor as $b_x k_t$: this is a **rank-1** approximation. The Eckart–Young theorem says that the best rank-1 approximation in the least squares sense is given by the first term of the **singular value decomposition** (SVD): $Z \approx s_1\,u_1 v_1^{\top}$. We then set $b_x \propto u_{1,x}$ and $k_t \propto s_1\,v_{1,t}$, normalized by the two constraints.

```python
ax_hat, bx_hat, kt_hat, sv = lc_fit(M["F"])           # SVD of ln m − a_x, normalized (Σb = 1, Σk = 0)
share = sv ** 2 / (sv ** 2).sum()                      # share of variation of each component
print(f"first component: {100 * share[0]:.1f}%;  Σ b = {bx_hat.sum():.3f};  Σ k = {kt_hat.sum():.0e}")
```
<!--output-->
```text
first component: 64.1%;  Σ b = 1.000;  Σ k = 2e-13
```

The first component explains 64.1% of the variation of $Z$. It is not more because the rest is **noise**, not structure: each cell has Poisson deaths, whose relative noise is large at the ages where deaths are rare. This 64.1% therefore does not measure the quality of the model (which is exactly true here), but the share of noise in the data. In the literature, on far larger national populations, the first component usually explains a markedly higher share of the variation (of the order of 90% or more, a value to be checked for each dataset).

**Second step: readjusting $k_t$.** The SVD minimizes errors on the *logarithms* of the rates, and gives ages with few deaths as much weight as ages with many. Lee and Carter therefore add a step: for each year, we **re-estimate $k_t$** so that the predicted number of deaths equals the observed number, that is, we solve for $k$ the equation $\sum_x E_{x,t}\,e^{\hat a_x+\hat b_x k}=\sum_x D_{x,t}$. The readjustment reduces the error: the root mean square gap between the estimated and the true $k_t$ goes from 1.36 (SVD alone) to 0.89 (readjusted).

The figure compares the three components with the programmed truth. The $a_x$ are recovered (maximum gap of 0.09 on the logarithm of the rate), the $b_x$ have the right shape (correlation of 0.931 with the true $b_x$) and the readjusted $k_t$ follows the truth, including the **2018 spike**, which we discuss in 5.3.3.


![Lee–Carter model fitted to women: estimated $a_x$, $b_x$ and $k_t$ (blue) against the programmed truth (thick gray); in orange, $k_t$ from the SVD alone, before readjustment. Simulated data.](figures/ch05-lee-carter.png)

> 🧪 **An advantage of simulated data: honesty.** With real data, we cannot check whether $\hat b_x$ is "the true $b_x$": there is no such thing. Here we see that the estimate is **good but not exact**: the relative error on $b_x$ has a median of 6% between ages 20 and 90 (maximum 44%), and it carries over to $k_t$: the error of $k_t$ has a correlation of 0.61 with $k_t$ itself, the sign of a scale error. This estimation error will play a role in the projection.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.9 and 5.10.

### 5.3.3 Projecting the index $k_t$

The merit of the model is that it turns a problem of dimension 100 (one series per age) into a problem of **dimension 1**: the series $k_t$. Lee and Carter model it as a **random walk with drift**:

$$
k_{t+1} = k_t + \delta + \sigma\,\eta_{t+1}, \qquad \eta_t \sim \mathcal N(0,1) \text{ independent}.
$$

The natural estimator of the drift is the average slope, $\hat\delta = (k_T - k_1)/(T-1)$ (the intermediate increments cancel out), and that of $\sigma$ is the standard deviation of the increments $\Delta k_t = k_{t}-k_{t-1}$. The forecast $h$ years ahead is $k_T + h\,\hat\delta$, with a standard deviation $\sigma\sqrt{h}$ that **grows** with the horizon.

```python
delta, sigma = drift_sigma(KTe)                            # drift and standard deviation of the increments of k_t
print(f"estimated drift δ = {delta:.3f}   standard deviation σ = {sigma:.3f}")
```
<!--output-->
```text
estimated drift δ = -1.286   standard deviation σ = 1.895
```

The estimated drift is -1.286 per year, **very close to the programmed truth** ($-1.2$): the slope estimator, which depends only on the two endpoints, withstands the noise well. The estimated standard deviation is 1.90, **markedly higher** than the programmed truth ($\sigma=1$). Two causes combine, and each is instructive.

**First cause: the 2018 shock.** The dataset contains a transitory mortality spike in 2018 (an episode of excess mortality lasting a single year, of $+4$ on $k$). It adds about $+4$ to the increment of the shock year, then about $-4$ to that of the following year. The drift, which depends only on the endpoints, ignores it, but the standard deviation is strongly inflated by it. If we replace the 2018 value with the interpolation of its neighbors, we get 1.57. The right treatment depends on the nature of the shock: if it is **transitory** (epidemic, heat wave), we leave it out of the estimation of $\sigma$; if it is **permanent** (a structural break in the trend), we keep it and question the drift.

**Second cause: the estimation error of $k_t$.** The $\hat k_t$ are not the true $k_t$: each is estimated with an error of standard deviation $\tau\approx0.64$ according to the Fisher information of the Poisson model ($\tau_t^2 = 1/\sum_x D_{x,t}\,\hat b_x^2$). The estimated increments therefore have a variance of $\sigma^2 + 2\tau^2$ (two errors, each counted once, and independent from one year to the next), which gives a corrected $\sigma$ of $\sqrt{\hat\sigma^2 - 2\tau^2}\approx1.28$, closer to the truth (the variability actually realized by the true $k_t$ is 1.00 outside the shock). **Ignoring this correction makes the projection intervals too wide**: a caution that is sometimes intended, but better chosen than accidental.

Let us now project $k_t$ over 30 years (to 2049) by simulating 2,000 paths, with the estimated drift and the standard deviation after interpolation. Life expectancy at age 65 follows from $k$ through the table built with $a_x+b_x k$: we compute it for each level of $k$. The figure shows the fan of paths of $k_t$ and the corresponding life expectancy at age 65.


![Lee–Carter projection for women: index $k_t$ (left) and corresponding life expectancy at age 65 (right). The solid line is the estimated history, the dashed line the projected median, the dark and light areas the 50% and 90% intervals (2,000 paths). Simulated data.](figures/ch05-projection.png)

Life expectancy at age 65 goes from 14.47 years in 2019 (value smoothed by the model) to a median of 16.17 years in 2049 (90% interval: from 15.52 to 16.78 years), a median gain of 1.7 years over thirty years. The model **keeps adding time at the same pace as before**: if the past pace has stopped, the projection does not know it.

**Parameter uncertainty.** The interval above contains only the uncertainty of the **path** (the noise $\sigma\eta$). It ignores the fact that the drift itself is estimated: its standard deviation is about $\sigma/\sqrt{T-1}$, that is, 0.25 for a drift of -1.286, a relative imprecision of about 19%. We can take it into account by drawing the drift of each path from its estimation distribution (5.3.4).

> ⚠️ **A projection interval is just one more model.** The fan in the figure rests on the assumption of a random walk with **constant** drift, the same $b_x$ forever, and independent Gaussian errors. Nothing guarantees that the regularity of the past will continue: **model** uncertainty lies outside the interval.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercise 5.11.

### 5.3.4 Testing the model out of time, then putting a number on longevity risk

**A forecast is judged on data it has not seen.** Let us repeat the exercise showing the model only the years 1980 to 2009, project ten years ahead, and compare with what actually happened up to 2019.


The model fitted on 1980–2009 predicts a median index of -30.3 for 2019 (90% interval: from -39.3 to -21.7); the value given by the deaths actually observed in 2019, computed with the same $a_x$ and $b_x$ and the same normalization, is -32.6, **inside the interval**. For life expectancy at age 65 in 2019, the forecast is 14.34 years against 14.45 in reality, an error of 0.11 year; the **naive** method (keeping the 2009 table as it is) would have given 13.79 years, an error of 0.66 year: **6 times more**. The projection does better than standing still, which is what we expected.

> ⚠️ **A flattering validation.** The data were simulated with exactly the Lee–Carter model: the fit can only be good. On real data, we expect a less well specified model (cohort effects, breaks) and larger forecast errors. The **protocol** (fit on the past, project, compare) is what to remember, not the score.

**The longevity risk of an annuity portfolio.** An insurer pays life annuities to people who are 65 in 2019. The cost of an annuity of one dollar per year paid in advance, discounted at 2%, can be computed in three ways:

1. **2019 period table**: we assume that the mortality of 2019 no longer changes;
2. **projected cohort table**: we follow the cohort, the mortality of each future year being the one the model projects (average value of the simulations);
3. **full distribution**: for each simulated path of $k_t$, we recompute the cost of the annuity, which gives a **distribution** of the cost.

The simulated paths each include a drift drawn from the estimation distribution (parameter uncertainty). The **99.5% quantile** of this distribution, compared with the mean, gives the **trend risk capital**: the amount to add to the reserves to cover a longevity scenario as unfavorable as one case in 200 (the 99.5% threshold is that of Solvency II, section 4.2; this is a teaching order of magnitude, not a regulatory calculation).


The results: the annuity costs \$12.65 per dollar of annuity with the 2019 period table, **\$13.03** with the projected cohort table (3.0% more: the price of ignoring future improvement), and the 99.5% quantile of the distribution is \$13.40, that is, 2.8% above the mean. The coefficient of variation of the cost due to the trend is 1.0%.

This figure of 2.8% is **small**, and we should be wary of it for two reasons. First, it depends on the assumption of a random walk with constant drift, which leaves no room for a break in the trend. Second, it is far below the jolt we would get by simply assuming that death rates are **20% lower** than expected forever: that would raise the cost of the annuity by 9.1%. Prudential frameworks use flat shocks of this order (a parameter to be checked in the texts in force) precisely because the **true** model uncertainty is greater than that of a model fitted on a recent past: this is the meaning of regulatory prudence, which does not measure the same risk as the statistical interval of the figure.

![Longevity risk of an annuity portfolio at age 65 (women, 2019, i = 2%). Left: cost of an annuity of \$1 per year over 2,000 paths of the trend, with the period table (violet), the mean (gray) and the 99.5% quantile (red). Right: relative standard deviation of the average cost per annuitant by number of annuitants, individual risk (blue) and trend risk (red). Simulated data.](figures/ch05-longevity.png)

The right-hand figure shows how different in nature the two risks are. **Individual risk** (an annuitant lives more or less long) has a coefficient of variation of 45% for a single annuitant; it **is diluted** as the number grows: 4.5% for 100 annuitants, 1.4% for 1,000, 0.45% for 10,000. **Trend risk** (the whole cohort lives longer than expected) hits the entire portfolio at the same time: it **cannot be pooled away**, and the remaining risk does not go below about 1.0%, whatever the number of annuitants. Beyond about 1,900 annuitants, it is the one that dominates.

> 💡 **Intuition.** The law of large numbers makes **chance** disappear (who dies this year), not **model or trend errors** (how mortality evolves for everyone). It is the same principle as in chapter 3 for market risk: diversification protects against idiosyncratic noise, not against a common factor. Reinsurance and longevity risk transfer (chapter 6) target precisely this common factor.

> 📒 **Practice.** Workbook, chapter 5: applications 5.7 and 5.8, exercise 5.12.

### 5.3.5 Limits of the model

The Lee–Carter model is a **reference**, not a truth. Here are its limits, to keep in mind when reading a projection:

- **A single factor.** A single $k_t$ forces all ages to move in a perfectly correlated way, at the pace $b_x$. Models with several factors, or models that separate age, period and **cohort** effects (for example Cairns–Blake–Dowd, Renshaw–Haberman, age-period-cohort), correct this flaw by adding parameters.
- **Noise that is poorly accounted for.** Fitting by SVD assumes errors of equal variance on the logarithms, which is false (Poisson noise is much stronger at ages with few deaths). The formulation of **Brouhns, Denuit and Vermunt** fits the Poisson likelihood directly and corrects this flaw; the readjustment of the second step is an approximation of it.
- **A constant drift.** Nothing in the data proves that the pace of improvement will stay that of the past. Several countries have experienced slowdowns, and accelerations in waves (depending on the cause of death), which neither the constant drift nor the fan in the figure contains.
- **Shocks of different kinds.** A transitory spike (2018 here) is not a break, but we had to identify it **by hand**. Epidemics and heat waves are handled with separate event terms.
- **The truth is not known.** On real data, we cannot compare the estimates with the truth: out-of-time validation (5.3.4) is the best safeguard, and it is never final.

> ✅ **Key takeaways (5.3).**
> - $\ln m_{x,t}=a_x+b_xk_t$: average profile, sensitivity by age, time index; constraints $\sum k_t=0$ and $\sum b_x=1$. Fitted by SVD (best rank-1 approximation), then $k_t$ is readjusted to the deaths.
> - We project $k_t$ with a random walk with drift: the drift is well estimated by the endpoints, but $\sigma$ is **inflated** by the estimation error of $k_t$ and by transitory shocks.
> - **Validate out of time**: on these data, the projection does much better than freezing the table.
> - **Longevity risk** has two components: an individual risk, which can be pooled, and a trend risk, which cannot. The latter caps the precision of an annuity portfolio.
> - Capital figures are **conditional** on the model: flat regulatory shocks are wider than the statistical interval because they also cover model uncertainty.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 to 5.8, exercises 5.9 to 5.12.


## Chapter 5 summary

You can now:

- **go from deaths to rates and probabilities**: $m_x=D_x/E_x$ (Poisson estimator, relative precision $1/\sqrt{D}$), $q_x=1-e^{-m_x}$, and build a **table** ($\ell_x$, $d_x$, $L_x$, $e_x$); tell a **period table** from a **cohort table**, and say why the former underestimates lifetimes when mortality is falling;
- **smooth and extend** a table with the **Gompertz–Makeham** law (mortality doubles every $\ln 2/c$ years), knowing that extrapolation is an assumption;
- **measure selection** with an **actual-to-expected ratio** and its exact Poisson interval (0.765 with [0.713, 0.818] on this portfolio, for a programmed value of 0.75), and know that cutting too finely produces nothing but noise;
- **discount** uncertain cash flows: death benefit $A_x$, life annuity $\ddot a_x$, relation $A_x=1-d\,\ddot a_x$, **pure premium** from the equivalence principle, prospective and retrospective **policy reserve**, Thiele's recursion;
- **measure the sensitivity** of a contract to the table and to the technical rate, and understand that **falling mortality helps death contracts and hurts annuities**;
- **fit a Lee–Carter model** ($\ln m_{x,t}=a_x+b_xk_t$) by SVD, readjust $k_t$, **project** $k_t$ with a random walk with drift, **validate it out of time**, and recognize what inflates the estimated standard deviation (transitory shocks, estimation error);
- **put a number on longevity risk**: cost of an annuity under the period table or the cohort table, 99.5% quantile, and the difference between **individual risk** (which can be pooled) and **trend risk** (which cannot).

The next table sums up **what we measured** on the women of the simulated population (simulated data, technical rate of 2% taken for illustration):

| Question | Result |
|---|---|
| Life expectancy at birth / at age 65, 2019 table | 74.39 years / 14.45 years |
| Years lived from 60 to 100 (counting years begun): 1980 period, 1920 cohort, 2019 period | 15.90 / 16.71 / 18.71 |
| Mortality of the insured relative to the population (A/E) | 0.765 |
| Annual premium for \$1,000: 20-year term at age 40 | \$4.59 |
| Cost of an annuity of \$1 per year at age 65: period, projected cohort | \$12.65, \$13.03 |
| Annuity at age 65: effect of mortality 20% lower | +9.1% |
| Drift of $k_t$, estimated / true | -1.286 / -1.2 |
| Life expectancy at age 65 in 2049 (projected median) | 16.17 years |

The common thread of the chapter fits in one sentence: **a life table is an assumption about the future disguised as a table of figures**. We can estimate the level of mortality with remarkable precision (a population of several million people), but the price of a long-term contract depends on **the trend**, which no observation guarantees, and the resulting risk cannot be diversified away. Chapter 6 presents the transfer of such a risk (reinsurance) and chapter 7 the way an insurer adjusts its investments to its commitments.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (period table, smoothing and graduation, actual-to-expected ratio, actuarial values, reserves, Lee–Carter, longevity risk, out-of-time validation) and exercises 5.1 to 5.12.
