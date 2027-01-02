## 4.4 ➕ Going further: frequency, severity, loss ratio, and combined ratio

> 🧭 **Optional section.**

Section 4.2 showed that drivers under 25 lose money. It did not say **why**, or **by how much** the rates should change. To answer, we split the cost into two pieces (**frequency** and **severity**), explain each one with a **generalized linear model** (GLM) that takes several characteristics into account at once, and compare what the model says about the risk with what the rating plan charges.

### 4.4.1 Why separate frequency and average cost

A segment's loss ratio follows from three quantities.

> 📐 **Loss ratio = frequency × average cost ÷ average premium.**
> Comparing two segments means comparing three ratios: that of the frequencies, that of the average costs, that of the premiums.

Let us apply this to the under-25 and 40-59 bands (2021-2024).

```python
t = O.loss_ratio_table(d, "age_class")
t["avg_premium"] = t["premiums"] / t["exposure"]
j, r = t.loc["< 25"], t.loc["40-59"]
q = {c: j[c] / r[c] for c in ["frequency", "avg_cost", "avg_premium", "loss_ratio"]}
print("frequency x", round(q["frequency"], 2), "| average cost x", round(q["avg_cost"], 2),
      "| premium x", round(q["avg_premium"], 2))
print("loss ratio: x", round(q["loss_ratio"], 2), "=",
      round(q["frequency"] * q["avg_cost"] / q["avg_premium"], 2))
```
<!--output-->
```text
frequency x 4.39 | average cost x 1.31 | premium x 3.23
loss ratio: x 1.78 = 1.78
```

A young driver has **4.4 times as many claims** as a driver aged 40-59, each claim costs **1.3 times as much** on average, and their premium is only **3.2 times** as high: the loss ratio is therefore **1.8 times** that of the other segment (102% against 57.5%). Frequency explains most of the gap; average cost adds a little (mostly through a few large claims: section 4.4.3 finds no effect of age on property damage claims); **the premium does not make up** for enough of it.

### 4.4.2 The Poisson GLM with exposure

A number of claims is a **count** (0, 1, 2…): we model it with a **Poisson distribution**. The Poisson GLM links the expected frequency to the characteristics of the policy through an **exponential**: each characteristic **multiplies** the frequency by a coefficient. This is exactly what a rating plan does: a base price multiplied by coefficients for age, zone, and power.

> 📐 **For those who want the formula.** For a policy-year $i$ with exposure $e_i$ and characteristics $x_i$, we assume that the number of claims $N_i$ follows a Poisson distribution with mean $e_i \exp(\beta_0 + \beta \cdot x_i)$. In other words, $\ln E[N_i] = \ln(e_i) + \beta_0 + \beta \cdot x_i$: the term $\ln(e_i)$, which has no coefficient to estimate, is called an ***offset***. It says that **at equal risk, twice the exposure gives twice the claims**. The value $\exp(\beta)$ for a level is a **frequency ratio**, with all the other characteristics held fixed.

An example by hand. If the base frequency (40-59, zone A, personal use, power 1) is 4.0% per policy-year, and if the coefficients are 2.8 for drivers under 25 and 1.5 for zone C, the frequency of a young driver in zone C is 4.0% × 2.8 × 1.5 = **16.8%**: one claim every six years on average.

The library call takes a few lines. The starting table has **one row per policy and per year** (2021-2024, which leaves out the incomplete year 2025) with the number of reported claims.

```python
import statsmodels.api as sm, statsmodels.formula.api as smf
base = O.policy_years(d)
f = ("n_claims ~ C(age_class, Treatment('40-59')) + C(zone, Treatment('A')) + C(power)"
     " + C(use, Treatment('Personal')) + np.log(bonus_malus)")
mod = smf.glm(f, data=base, family=sm.families.Poisson(), offset=np.log(base["exposure"])).fit()
print(O.relativities(mod, "age_class", "40-59").round(2).to_string())
print(O.relativities(mod, "zone", "A").round(2).to_string())
```
<!--output-->
```text
       ratio   low  high
25-39   1.20  1.10  1.31
60+     1.16  1.05  1.29
< 25    2.84  2.56  3.16
40-59   1.00  1.00  1.00
   ratio   low  high
B   1.19  1.08  1.30
C   1.51  1.38  1.66
D   1.80  1.63  1.99
A   1.00  1.00  1.00
```

```python hide
O.fig_glm(d)
disp = float((mod.resid_pearson ** 2).sum() / mod.df_resid)
print(round(disp, 3), round(float(mod.params["np.log(bonus_malus)"]), 2))
```
<!--output-->
```text
figure: ch04-glm-age.png
1.021 1.36
```

![Frequency ratio of each age band to the 40-59 band (Poisson GLM, 95% interval) and the corresponding price difference in the rating plan.](figures/ch04-glm-age.png)

Drivers under 25 have a frequency **2.84 times** that of the 40-59 band (interval from 2.56 to 3.16), for the same zone, power, use, and bonus-malus; the simulator programs 2.3 ÷ 0.8 = 2.9. The 25-39 band is at 1.20 and the 60+ band at 1.16. As for the zones, zone D has 1.80 times the frequency of zone A, zone C 1.51 times, and zone B 1.19 times. The bonus-malus is a coefficient that rises after claims and falls after claim-free years; its elasticity (the coefficient of its logarithm) is estimated at 1.36, while the simulator programs 1.5. The **dispersion statistic** (Pearson's statistic divided by the degrees of freedom is 1.02) shows that a Poisson distribution is a good choice here: had it been well above 1, the model would have understated the uncertainty, and a more flexible distribution would have been needed (negative binomial, for example).

> 💡 **Why "all else being equal" matters.** Young drivers also have a higher bonus-malus coefficient (fewer years of driving without an accident): the raw comparison of frequencies mixes the effect of age with that of the bonus-malus. The GLM separates the two, like the multiple regression of Volume III, chapter 3.

### 4.4.3 Severity: a Gamma model

The **cost of a claim** is a positive number, skewed, with a long tail: we model it with a **Gamma distribution** and a logarithmic link function, which gives, as for frequency, **multiplicative coefficients**. So that the large bodily injury claims do not dominate the estimate, we limit ourselves here to **property damage claims**, which are more homogeneous, and we test whether zone or age changes their cost, along with a yearly trend (inflation).

```python
mod_s = O.severity_glm(d)
ci = np.exp(mod_s.conf_int()).round(2)
ci.columns = ["low", "high"]
res = pd.concat([np.exp(mod_s.params).round(3).rename("ratio"), ci], axis=1).iloc[1:]
res.index = [i.split("[T.")[-1].rstrip("]") for i in res.index]
print(res.to_string())
```
<!--output-->
```text
          ratio   low  high
B         0.987  0.91  1.07
C         0.998  0.92  1.08
D         1.024  0.94  1.12
25-39     0.962  0.89  1.04
60+       0.990  0.91  1.08
< 25      0.980  0.91  1.06
rel_year  1.024  0.99  1.05
```

**No effect is detectable**: all the intervals contain 1. Zone D is estimated at +2% (from −6% to +12%), while the simulator programs +5% for zones C and D: the interval contains this value, but **also zero**. The yearly trend is **+2.4%** a year (from −1% to +5%), which is compatible with the programmed inflation of 4% a year, and with zero. With about 3,300 property damage claims and a wide spread, **the data do not let us draw a conclusion about severity**, whereas frequency reads very clearly. It is a general lesson: the cost of a claim is much harder to explain than its frequency, and a model that claims otherwise with little data is suspect.

> ⚠️ **Pitfall: concluding that there is no effect.** An interval that contains 1 does not say "there is no effect": it says "the data cannot settle the question". Here, a 4% rise in cost per year is perfectly compatible with the estimate, and it is precisely a gap of this kind that makes the loss ratio slip from year to year.

### 4.4.4 Are the rates adequate?

Let us compare, age band by age band, **what a policy-year costs** (the observed pure premium) and **what the rating plan charges**.

```python
t = O.loss_ratio_table(d, "age_class").loc[["< 25", "25-39", "40-59", "60+"]]
t["avg_premium"] = t["premiums"] / t["exposure"]
t["pure_premium"] = t["loss_ratio"] * t["avg_premium"]
t["required_change"] = t["loss_ratio"] / (1 - O.EXPENSES) - 1
print(t[["avg_premium", "pure_premium"]].round(0).join((t["required_change"] * 100).round(0)).to_string())
```
<!--output-->
```text
           avg_premium  pure_premium  required_change
age_class                                            
< 25            1159.0        1183.0             42.0
25-39            524.0         329.0            -13.0
40-59            359.0         206.0            -20.0
60+              426.0         256.0            -16.0
```

The last column is in percent. For drivers under 25, the average premium (\$1,159) is almost **equal** to the pure premium (\$1,183): **nothing** is left for expenses, which are 28% of the premium. To bring the combined ratio to 100%, the loss ratio would have to be 72%, hence an increase of **42%** in their premium (if expenses stay proportional to the premium). Conversely, the premium of the 25-39 band could fall by about **13%** without dropping below break-even, that of the 40-59 band by **20%**, and that of the 60+ band by **16%**: they **subsidize** drivers under 25.

> ⚠️ **Pitfall: turning this into a raw recommendation.** Raising a segment's premium by 42% drives customers away, and it is **often the best risks in the segment that leave first** (this is **adverse selection**): the loss ratio of those who stay may even **get worse**. A serious recommendation therefore presents several scenarios (a gradual increase, a partial increase combined with a deductible, action on the bonus-malus), with their likely effect on volume, and acknowledges that **the analysis shows the need**, not the **market's reaction**.

As for the overall drift, it can be read in the ratio of the whole portfolio. The ultimate loss ratio estimated by the chain ladder goes from 72.4% (2024) to **77.3%** (2025); to bring the combined ratio back to 100% for 2025, premiums would have to rise by about **7%** on average (**14%** with the case estimate), **if** costs stop rising. But cost inflation of 4% a year, against a 2% yearly rate increase, pushes the loss ratio up by about **2% a year in relative terms** (nearly one and a half points of loss ratio).

This drift explains only part of the rise, though: over four years, it would take the loss ratio from 60% to 65%, not to 82%. A good part of the rest comes from **large claims**: 4 files above \$50,000 for 2021, 24 for 2025, in a portfolio four times as large. When each claim is capped at \$50,000, the reported loss ratio only rises from 52% to 62%. Another signal deserves watching: in **zone C**, the frequency goes from 8.3% in 2024 to 9.9% in 2025, while it moves little elsewhere (the simulator programs +25% there in 2025).

```python hide
f_, cmp_ = O.compare_reserves(d)
lr25 = float(cmp_.loc[2025, "cl_ultimate"] / by_year.loc[2025, "premiums"])
print(round(lr25 * 100, 1), round((lr25 / (1 - O.EXPENSES) - 1) * 100, 1), int(mod_s.nobs))
assert round(lr25 * 100, 1) == 77.3
s_, pr_ = d["claims"], by_year["premiums"]
capped_ = s_["incurred"].clip(upper=50000).groupby(s_["acc_year"]).sum() / pr_
large_ = s_[s_["incurred"] > 50000].groupby("acc_year").size()
fz_ = s_.groupby(["acc_year", "zone"]).size() / d["ex"].rename(columns={"year": "acc_year"}).groupby(["acc_year", "zone"])["exposure"].sum()
print(round((by_year.loc[2025, "reported_lr"] / (1 - O.EXPENSES) - 1) * 100, 1), round(by_year.loc[2021, "reported_lr"] * (1.04 / 1.02) ** 4 * 100, 1), (capped_ * 100).round(1).to_dict(), large_.to_dict())
print((fz_.unstack().loc[[2024, 2025]] * 100).round(1).to_string())
```
<!--output-->
```text
77.3 7.4 3262
14.4 65.1 {2021: 52.2, 2022: 54.8, 2023: 57.4, 2024: 56.8, 2025: 62.0} {2021: 4, 2022: 8, 2023: 12, 2024: 22, 2025: 24}
zone        A    B    C    D
acc_year                    
2024      5.1  6.6  8.3  9.7
2025      5.4  6.2  9.9  9.6
```

### 4.4.5 The combined ratio by segment, with caution

A segment's combined ratio is computed like that of the whole (loss ratio + expenses). But **expenses are not spread evenly**: a policy sold by a broker does not cost the same to acquire as a policy sold in an agency, and a young driver requires more claims handling. Our dataset assumes a **uniform** expense ratio of 28%, which is a simplification: a combined ratio by segment is therefore only an **order of magnitude**. The three precautions of section 4.1.6 apply: counts, intervals, large claims.

> ✅ **Key takeaways.** (1) A segment's loss ratio breaks down into **frequency × average cost ÷ average premium**; (2) a **Poisson GLM with an exposure offset** gives frequency ratios **all else being equal**; the Gamma GLM does the same for cost, but cost is much harder to estimate; (3) an interval that contains 1 means "we do not know", not "no effect"; (4) comparing the pure premium with the premium charged shows **which segments are underpriced**, but says nothing about the **market's reaction**; (5) a combined ratio by segment depends on an **allocation of expenses** that is itself an assumption.

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (a frequency GLM and reading a rating plan), exercises 4.9 and 4.10.
