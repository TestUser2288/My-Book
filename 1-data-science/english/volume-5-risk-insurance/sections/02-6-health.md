## 2.6 ➕ Going further: health insurance

> 🧭 **Optional section.** Health insurance reuses the pricing toolbox (GLM, Gamma/Tweedie, out-of-time validation), but it raises problems of another kind: the cost is **continuous and almost always positive** (we all use some health care), it is **concentrated** on a minority of sick people, and **the choice of the coverage level depends on the health of the member**. The data are those of `health_members.csv` (simulated).

### 2.6.1 What does health care cost?

The file has 39,112 *member-year* rows (2022 to 2024) for 15,884 different people, that is 35,792 years of exposure. The mean annual cost is \$1,412 per year of exposure. It is made up of four items.

```python hide
health["cpe"] = health["total_cost"] / health["exposure"]
health["band"] = pd.cut(health["age"], [-1, 17, 29, 44, 59, 74, 120], labels=["0-17", "18-29", "30-44", "45-59", "60-74", "75+"])
items = {"consultations": "consultation_cost", "hospital": "hospital_cost", "pharmacy": "pharmacy_cost", "dental": "dental_cost"}
shares = {k: health[v].sum() / health["total_cost"].sum() for k, v in items.items()}
NUM("n_members", health["member_id"].nunique()); NUM("expo_h", health["exposure"].sum()); NUM("cpe_mean", health["total_cost"].sum() / health["exposure"].sum())
for k, key in (("consultations", "p_cons"), ("hospital", "p_hosp"), ("pharmacy", "p_pharma"), ("dental", "p_dent")):
    NUM(key, shares[k])
cs = np.sort(health["total_cost"].values)[::-1]; cum = np.cumsum(cs) / cs.sum()
for frac, key in ((0.01, "top1"), (0.05, "top5"), (0.10, "top10"), (0.20, "top20")):
    NUM(key, cum[int(frac * len(cs)) - 1])
NUM("zero_share", (health["total_cost"] == 0).mean())
by_age = health.groupby(["band", "chronic"], observed=True).apply(lambda g: g["total_cost"].sum() / g["exposure"].sum()).unstack()
NUM("chronic_x", (health.loc[health["chronic"] == 1, "total_cost"].sum() / health.loc[health["chronic"] == 1, "exposure"].sum()) / (health.loc[health["chronic"] == 0, "total_cost"].sum() / health.loc[health["chronic"] == 0, "exposure"].sum()))
NUM("chronic_share", health["chronic"].mean())
NUM("cpe_young", health.loc[health["band"] == "18-29", "total_cost"].sum() / health.loc[health["band"] == "18-29", "exposure"].sum())
NUM("cpe_old", health.loc[health["band"] == "75+", "total_cost"].sum() / health.loc[health["band"] == "75+", "exposure"].sum())
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
xs = np.arange(1, len(cs) + 1) / len(cs); asc = np.cumsum(cs[::-1]) / cs.sum()
ax[0].plot(xs, asc, color=BLUE, lw=2); ax[0].plot([0, 1], [0, 1], color=style.AXIS, ls=":", lw=1)
ax[0].set_xlabel("cumulative share of member-years (least costly first)"); ax[0].set_ylabel("cumulative share of the cost")
ax[0].set_title("A minority carries most of the cost")
for state, col, name in ((0, BLUE, "no chronic condition"), (1, ORANGE, "chronic condition")):
    ax[1].plot(range(len(by_age)), by_age[state], "o-", color=col, lw=1.8, ms=4, label=name)
ax[1].set_xticks(range(len(by_age))); ax[1].set_xticklabels(by_age.index.astype(str)); ax[1].set_xlabel("age band"); ax[1].set_ylabel("cost per year of exposure ($)")
ax[1].set_title("Cost by age and chronic condition"); ax[1].legend(frameon=False)
fig.tight_layout(); fig.savefig("figures/ch02-health.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM n_members 15884
NUM expo_h 35792.01
NUM cpe_mean 1411.9439187684625
NUM p_cons 0.2176790169839477
NUM p_hosp 0.5895405757364379
NUM p_pharma 0.11423804610497443
NUM p_dent 0.0785423475210909
NUM top1 0.17377874741053048
NUM top5 0.4557562718380025
NUM top10 0.6165238045632822
NUM top20 0.7404137617733497
NUM zero_share 2.5567600736346902e-05
NUM chronic_x 3.528101060137636
NUM chronic_share 0.17342503579464102
NUM cpe_young 904.4724306543967
NUM cpe_old 2280.490898454835
```

```python hide-code
print(pd.Series({k: f"{100 * v:.0f}%" for k, v in shares.items()}, name="share of the cost").to_string())
```
<!--output-->
```text
consultations    22%
hospital         59%
pharmacy         11%
dental            8%
```

**Hospital care** accounts for 59% of the cost, consultations 22%, pharmacy 11%, dental care 8%. Above all, the cost is **highly concentrated**: the costliest 5% of member-years represent 46% of the total cost, the costliest 10% represent 62%, and the costliest 1% alone 17%. This concentration is less extreme than that of auto claims (section 2.1.5), but it dominates risk management: **the cost of a health portfolio is decided by a few sick people**.

![Left: concentration curve of the cost (the further it is from the diagonal, the more the cost is concentrated on few members). Right: annual cost per year of exposure by age band, with and without a chronic condition; the points with a chronic condition at the extreme ages rest on few members.](figures/ch02-health.png)

Two factors dominate. **Age**: from \$904 for ages 18 to 29 to \$2,280 for ages 75 and over. And a **chronic condition** (a long-term illness): it affects 17% of the rows and multiplies the cost by about 3.5. Unlike in auto insurance, **the share of members without any cost is almost zero** (0.003% of the rows): everyone uses at least some pharmacy products. "Zero-inflated" or "two-part" models (the probability of having a cost, then the amount) are therefore of no use here.

### 2.6.2 Modeling the annual cost

Since the cost per year of exposure is positive and asymmetric, we model it with a **Gamma GLM with a log link**, weighted by the exposure (a row covering three months weighs a quarter of a one-year row). We compare four tariffs, from the simplest to the finest, on 2022–2023 for estimation and on 2024 for judgment:

```python
tr_h = health[health["year"] <= 2023]
model = smf.glm("cpe ~ age + I(age ** 2) + chronic + C(level) + C(sex)", tr_h,
                family=sm.families.Gamma(sm.families.links.Log()), freq_weights=tr_h["exposure"]).fit()
```

```python hide
te_h = health[health["year"] == 2024].copy()
def gamma_fit(fo):
    return smf.glm(fo, tr_h, family=sm.families.Gamma(sm.families.links.Log()), freq_weights=tr_h["exposure"]).fit()
mods = {"flat": None, "age": gamma_fit("cpe ~ age + I(age ** 2)"), "age + chronic": gamma_fit("cpe ~ age + I(age ** 2) + chronic"),
        "age + chronic + level + sex": model}
yh = te_h["total_cost"].values; eh = te_h["exposure"].values
flat_h = tr_h["total_cost"].sum() / tr_h["exposure"].sum()
res_h = []
for name, m_ in mods.items():
    pred = np.full(len(te_h), flat_h) if m_ is None else m_.predict(te_h).values
    res_h.append((name, lorenz_gini(pred * eh, yh, eh)[2], (pred * eh).sum() / yh.sum()))
tab_h = pd.DataFrame(res_h, columns=["tariff", "2024 Gini", "predicted / observed"]).set_index("tariff")
NUM("gh_age", tab_h.loc["age", "2024 Gini"]); NUM("gh_chronic", tab_h.loc["age + chronic", "2024 Gini"]); NUM("gh_all", tab_h.loc["age + chronic + level + sex", "2024 Gini"])
NUM("gh_flat", tab_h.loc["flat", "2024 Gini"]); NUM("cal_all", tab_h.loc["age + chronic + level + sex", "predicted / observed"])
rng = np.random.default_rng(3)
rand_h = [lorenz_gini(rng.random(len(yh)) * eh, yh, eh)[2] for _ in range(100)]
NUM("gh_rand", np.std(rand_h))
```
<!--output-->
```text
NUM gh_age 0.14256458639758962
NUM gh_chronic 0.3037448024169175
NUM gh_all 0.3208117799986473
NUM gh_flat -0.001720215562778904
NUM cal_all 0.9993267561716873
NUM gh_rand 0.011482453172228799
```

```python hide-code
print(tab_h.round(3).to_string())
```
<!--output-->
```text
                             2024 Gini  predicted / observed
tariff                                                      
flat                            -0.002                 0.974
age                              0.143                 0.997
age + chronic                    0.304                 0.998
age + chronic + level + sex      0.321                 0.999
```

The Gini index goes from about 0 for the flat tariff to 0.14 with age alone, 0.30 when we add the chronic condition and 0.32 with the coverage level and sex (noise of a random tariff: 0.011). The **chronic condition** brings the largest gain: it is information that the insurer knows (from declarations and past reimbursements) and that separates the costs sharply. The coverage level still adds something, but for a reason that is not at all the one people think of: this is the subject of the next section. The full tariff is calibrated at 100% of the cost observed in 2024 (predicted over observed).

### 2.6.3 Adverse selection and moral hazard

Let us look at the cost by coverage level (basic, comfort, premium):

```python hide
lv = health.groupby("level").apply(lambda g: pd.Series({"cost per year of exposure": g["total_cost"].sum() / g["exposure"].sum(), "chronic share": g["chronic"].mean(), "mean age": g["age"].mean()}))
lv = lv.loc[["basic", "comfort", "premium"]]
raw_comf = lv.loc["comfort", "cost per year of exposure"] / lv.loc["basic", "cost per year of exposure"]
raw_prem = lv.loc["premium", "cost per year of exposure"] / lv.loc["basic", "cost per year of exposure"]
NUM("raw_comf", raw_comf); NUM("raw_prem", raw_prem)
NUM("chronic_basic", lv.loc["basic", "chronic share"]); NUM("chronic_prem", lv.loc["premium", "chronic share"])
NUM("age_basic", lv.loc["basic", "mean age"]); NUM("age_prem", lv.loc["premium", "mean age"])
mfull = smf.glm("cpe ~ age + I(age ** 2) + chronic + C(level, Treatment('basic')) + C(sex)", health, family=sm.families.Gamma(sm.families.links.Log()), freq_weights=health["exposure"]).fit()
ci_f = np.exp(mfull.conf_int())
cn = "C(level, Treatment('basic'))[T.comfort]"; pn = "C(level, Treatment('basic'))[T.premium]"
NUM("adj_comf", np.exp(mfull.params[cn])); NUM("adj_prem", np.exp(mfull.params[pn])); NUM("adj_prem_low", ci_f.loc[pn, 0]); NUM("adj_prem_high", ci_f.loc[pn, 1])
prem = health[health["level"] == "premium"].copy()
prem_basic = prem.assign(level="basic")
A = (mfull.predict(prem_basic) * prem["exposure"]).sum() / prem["exposure"].sum()          # premium members, if they had the "basic" behavior
B = (mfull.predict(prem) * prem["exposure"]).sum() / prem["exposure"].sum()                # the same members, at the premium level
Cb = lv.loc["basic", "cost per year of exposure"]
NUM("selection", A / Cb); NUM("behavior", B / A); NUM("total_sel", B / Cb)
tab_lv = lv.copy(); tab_lv["cost per year of exposure"] = tab_lv["cost per year of exposure"].round(0)
tab_lv["chronic share"] = (100 * tab_lv["chronic share"]).round(1); tab_lv["mean age"] = tab_lv["mean age"].round(1)
tab_lv = tab_lv.rename(columns={"chronic share": "chronic share (%)"})
```
<!--output-->
```text
NUM raw_comf 1.353370530981277
NUM raw_prem 2.1359131690982736
NUM chronic_basic 0.09502743868294322
NUM chronic_prem 0.3592798517341806
NUM age_basic 44.43269123082092
NUM age_prem 46.20161503839026
NUM adj_comf 1.184997900250579
NUM adj_prem 1.481760099796721
NUM adj_prem_low 1.38184647653754
NUM adj_prem_high 1.588897920737971
NUM selection 1.4849832633071094
NUM behavior 1.481760099796721
NUM total_sel 2.200388948434403
```

```python hide-code
print(tab_lv.to_string())
```
<!--output-->
```text
         cost per year of exposure  chronic share (%)  mean age
level                                                          
basic                       1052.0                9.5      44.4
comfort                     1423.0               17.3      45.0
premium                     2246.0               35.9      46.2
```

The "premium" level costs 2.1 times as much as the "basic" level (1.35 times for "comfort"). It would be wrong to see this as the consequence of better coverage alone. Two very different mechanisms are mixed together here:

- **adverse selection**: sick people choose the best coverage more often (the share of members with a chronic condition goes from 10% in basic to 36% in premium); the mean age, on the other hand, is almost the same (44.4 and 46.2 years);
- **moral hazard**: more generous coverage **changes behavior** (people see the doctor more often, they use dental care).

To separate them, we fit a model on age, the chronic condition and sex: the adjusted "level" effect is then **1.48** for premium (95% interval from 1.38 to 1.59) and 1.18 for comfort. The decomposition is multiplicative: the ratio of 2.20 (close to the raw ratio, but computed with the fitted values of the model) equals 1.48 of **selection** (what they would cost with the "basic" behavior, relative to the cost of the basic members) times 1.48 of **moral hazard**. The two effects carry equal weight.

> ⚠️ **Why this is a pricing problem.** If we price the difference between levels on the raw ratio (2.1), we charge the member for a difference in behavior that is in reality, for half of it, a difference in health: the price of the premium level becomes prohibitive for those who have no chronic condition, who then leave that level, which raises the mean cost of those who remain even further. This is the classic **adverse selection spiral**. The insurer must price the level on the **actual composition** of its members (and monitor it), and protect itself with waiting periods, medical underwriting or an openly accepted **pooling** of risks.

### 2.6.4 Morbidity table and risk pooling

A **morbidity table** gives, by age, the frequency and the mean cost of health events. Here we read it by age band: the number of hospital stays per 1,000 years of exposure, the mean cost of a stay, the annual number of consultations and the annual cost.

```python hide
tm = health.groupby("band", observed=True).apply(lambda g: pd.Series({
    "stays / 1000 years": 1000 * g["n_hospital_stays"].sum() / g["exposure"].sum(),
    "mean cost of a stay ($)": g["hospital_cost"].sum() / max(g["n_hospital_stays"].sum(), 1),
    "consultations / year": g["n_consultations"].sum() / g["exposure"].sum(),
    "annual cost ($)": g["total_cost"].sum() / g["exposure"].sum(),
    "exposure (years)": g["exposure"].sum()}))
NUM("hosp_young", tm.loc["0-17", "stays / 1000 years"]); NUM("hosp_old", tm.loc["75+", "stays / 1000 years"])
NUM("stay_min", tm["mean cost of a stay ($)"].min()); NUM("stay_max", tm["mean cost of a stay ($)"].max())
NUM("cons_young", tm.loc["0-17", "consultations / year"]); NUM("cons_old", tm.loc["75+", "consultations / year"])
e_tot = health["exposure"].sum(); c_tot = health["total_cost"].sum()
young = health["band"].isin(["0-17", "18-29"])
e_y = health.loc[young, "exposure"].sum(); c_y = health.loc[young, "total_cost"].sum()
NUM("share_young_h", e_y / e_tot); NUM("cpe_under30", c_y / e_y); NUM("overcharge", (c_tot / e_tot) / (c_y / e_y) - 1)
leave = 0.30
c_after = (c_tot - leave * c_y) / (e_tot - leave * e_y)
NUM("premium_after", c_after); NUM("rise_after", c_after / (c_tot / e_tot) - 1)
```
<!--output-->
```text
NUM hosp_young 83.95171329042468
NUM hosp_old 278.37172711502
NUM stay_min 4692.890631229236
NUM stay_max 5775.363103448275
NUM cons_young 4.058631104592256
NUM cons_old 11.795295921249043
NUM share_young_h 0.1993391821247256
NUM cpe_under30 896.9757244472476
NUM overcharge 0.5741160884131609
NUM premium_after 1444.6987146370668
NUM rise_after 0.023198368882224374
```

```python hide-code
print(tm.round(1).to_string())
```
<!--output-->
```text
       stays / 1000 years  mean cost of a stay ($)  consultations / year  annual cost ($)  exposure (years)
band                                                                                                       
0-17                 84.0                   5775.4                   4.1            852.9            1036.3
18-29                98.7                   4692.9                   5.2            904.5            6098.4
30-44               142.3                   4944.1                   6.5           1227.7           12162.4
45-59               195.3                   5080.9                   8.2           1617.9            9356.8
60-74               218.7                   5010.1                   9.8           1805.7            4659.3
75+                 278.4                   5100.5                  11.8           2280.5            2478.7
```

Three regularities. Hospital stays increase with age: from 84 per 1,000 years of exposure for ages 0 to 17 to 278 for ages 75 and over. So do consultations (from 4.1 to 11.8 per year). By contrast, **the mean cost of a stay varies little and without a clear trend** (\$4,693 to \$5,775 depending on the age band): it is the *frequency*, not the severity, that increases with age. We find again the frequency × severity decomposition of section 2.2.

**Pool the risk, or price by age?** A mutual insurer can apply a **single premium** (pooling) or a premium by age. With a single premium equal to the mean cost (\$1,412), members under 30 (who represent 20% of the exposure) pay 57% **more** than their cost (\$897 per year), and subsidize the others. This is a choice of solidarity, and it has a price: if 30% of the under-30s leave (because a competitor offers them a lower price), the break-even premium of those who remain rises to \$1,445, or **2.3% more**, which encourages other good risks to leave in turn. Solidarity is sustainable only if it is **regulated** (compulsory insurance, pricing rules common to the whole market) or compensated (risk adjustment between insurers).

### 2.6.5 Medical inflation, large risks and risk adjustment

**Trend.** Health costs grow with prices, but also with how often people use care. A model that controls for age, chronic condition, level and sex, and adds the year, estimates the annual trend of the cost per unit of exposure.

```python hide
mt = smf.glm("cpe ~ age + I(age ** 2) + chronic + C(level) + C(sex) + I(year - 2022)", health, family=sm.families.Gamma(sm.families.links.Log()), freq_weights=health["exposure"]).fit()
NUM("trend_h", np.exp(mt.params["I(year - 2022)"]) - 1)
NUM("trend_low", np.exp(mt.conf_int().loc["I(year - 2022)", 0]) - 1); NUM("trend_high", np.exp(mt.conf_int().loc["I(year - 2022)", 1]) - 1)
big = health[health["total_cost"] > 10000]
NUM("big_share", big["total_cost"].sum() / health["total_cost"].sum()); NUM("big_n", len(big) / len(health))
NUM("big_count", len(big))
```
<!--output-->
```text
NUM trend_h 0.02023093398416065
NUM trend_low -0.010187915848111961
NUM trend_high 0.05158461421498428
NUM big_share 0.2961769760255112
NUM big_n 0.022985273061975862
NUM big_count 899
```

The estimate is 2.0% per year (95% interval from −1.0% to 5.2%). The programmed truth is an inflation of 3% on the unit cost of consultations and hospital stays, and zero on the other items: the overall result therefore naturally sits a little below 3%. **A trend must be projected to the year being priced**: without an adjustment, a tariff built on past years is late from the start.

**Large risks.** The 899 rows with an annual cost above \$10,000 are only 2.3% of the rows, but 30% of the cost. As in auto insurance (section 2.1.5), we treat them separately: we **cap** the individual cost in the tariff and share the cost beyond the cap (a **pooling of large risks** between insurers, or reinsurance: chapter 6).

**Risk adjustment.** When several insurers share the same compulsory market with a common premium, the one that attracts the sick is penalized. This is corrected by a **risk adjustment**: each insurer pays or receives a compensation that depends on the profile of its members (age, sex, chronic condition), computed from a cost model like that of section 2.6.2. It is the most direct application of what we have done, with a political stake: what is compensated (age, chronic condition) and what is not (behavior) is decided by law.

> ✅ **Key takeaways.**
> - Health cost is **almost always positive** (a Gamma GLM is suitable, no zero-inflated model needed) and **highly concentrated** on a few members.
> - The dominant factors are **age** and a **chronic condition**; the cost of a stay varies little with age, it is the **frequency** that grows.
> - The raw effect of the coverage level mixes **adverse selection** and **moral hazard**; an adjusted model lets us separate them (here, in equal parts).
> - A **single** premium subsidizes older members at the expense of the young; if the young leave, the break-even premium of those who remain rises (adverse selection spiral): solidarity needs a framework.
> - Large risks are capped and pooled; **risk adjustment** compensates for differences in profile between insurers.

> 📒 **Practice.** Workbook, chapter 2: application 2.9 and exercise 2.14 (health cost, adverse selection and moral hazard, morbidity table).
