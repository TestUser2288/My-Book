## 12.3 Predicting departures, and what we are entitled to do with it

This section asks the question that comes up in every management team: *can we predict who will leave?* It builds a logistic model on our data, measures its performance honestly, explains why a model built on twenty departures can say almost nothing, **simulates** what would have been detected with more data, and then turns to the questions to ask before using such a model on people.

### 12.3.1 Setting up the problem

The unit of analysis is the **employee-year row** (245 rows), and the target is the flag "leaves during the year" (20 departures). The explanatory variables are those we can reasonably expect to play a part: **overtime hours** per month, the **compa-ratio** (salary relative to the median of the job, section 12.2.5), a **promotion** in the last three years, the year's **rating**, and **tenure**.

Before fitting anything, a common-sense calculation: we have **20 events** for **5 variables**, that is, **4 events per variable**. A rule of thumb from medical statistics, often quoted and much debated, asks for at least ten events per variable for a logistic regression to be stable. We are far below it: the coefficients will be imprecise, and a model that is too complex will learn noise.

```python hide
NUM("epv", int(ey["left_during_year"].sum()) / 5, 0)
NUM("dep_rate", ey["left_during_year"].mean() * 100, 1)
```
<!--output-->
```text
NUM epv 4
NUM dep_rate 8.2
```

### 12.3.2 A logistic model

Logistic regression (section 3.3) models the **logarithm of the odds** of leaving as a linear combination of the variables. We read the coefficients as **odds ratios**: an odds ratio of 1.10 means that the odds of leaving are multiplied by 1.10 when the variable increases by one unit, all else being equal.

```python
ey["compa_10"] = (ey["compa_ratio"] - 1) * 10          # one unit = 10 points of compa-ratio
X = ey[["monthly_overtime_hours", "compa_10", "promo_3y", "rating", "tenure"]]
y = ey["left_during_year"]
res = sm.Logit(y, sm.add_constant(X)).fit(disp=0)
ci = np.exp(res.conf_int())
tab = pd.DataFrame({"odds ratio": np.exp(res.params), "low": ci[0], "high": ci[1],
                    "p": res.pvalues}).drop("const")
print(tab.round(3))
```
<!--output-->
```text
                        odds ratio    low   high      p
monthly_overtime_hours       0.963  0.822  1.129  0.644
compa_10                     0.338  0.096  1.187  0.090
promo_3y                     1.257  0.260  6.069  0.776
rating                       0.765  0.397  1.474  0.423
tenure                       0.964  0.782  1.188  0.731
```

```python hide
tab = tab.copy()
NUM("or_ot", tab.loc["monthly_overtime_hours", "odds ratio"], 2); NUM("or_ot_low", tab.loc["monthly_overtime_hours", "low"], 2); NUM("or_ot_high", tab.loc["monthly_overtime_hours", "high"], 2)
NUM("p_min", tab["p"].min(), 2)
NUM("n_signif", int((tab["p"] < 0.05).sum()))
NUM("or_cr", tab.loc["compa_10", "odds ratio"], 2); NUM("or_cr_low", tab.loc["compa_10", "low"], 2); NUM("or_cr_high", tab.loc["compa_10", "high"], 2)
NUM("or_promo", tab.loc["promo_3y", "odds ratio"], 2); NUM("or_promo_low", tab.loc["promo_3y", "low"], 2); NUM("or_promo_high", tab.loc["promo_3y", "high"], 2)
NUM("n_promo", int(ey["promo_3y"].sum())); NUM("n_promo_left", int(ey.loc[ey["promo_3y"] == 1, "left_during_year"].sum()))
```
<!--output-->
```text
NUM or_ot 0.96
NUM or_ot_low 0.82
NUM or_ot_high 1.13
NUM p_min 0.09
NUM n_signif 0
NUM or_cr 0.34
NUM or_cr_low 0.10
NUM or_cr_high 1.19
NUM or_promo 1.26
NUM or_promo_low 0.26
NUM or_promo_high 6.07
NUM n_promo 27
NUM n_promo_left 2
```

**None of the five variables is significant** (0 out of 5; the smallest p-value is 0.09). The odds ratio for overtime, per monthly hour, is 0.96 with an interval from 0.82 to 1.13: it contains 1 (no effect), but also values that would matter. For relative salary (per 10 points of compa-ratio), the odds ratio of 0.34 runs from 0.10 to 1.19: the direction is plausible (a lower salary goes with more departures), but the interval contains 1. For a recent promotion, the odds ratio of 1.26 comes with an interval from 0.26 to 6.07, **extremely wide** because only 27 rows follow a recent promotion, with 2 departures among them. An interval this wide says: "**we do not know**".

### 12.3.3 Performance measured honestly

A prediction model is judged by its performance **on cases it has not seen**. Since data are scarce, we use **repeated cross-validation** (the data are cut into five pieces, twenty times over, each time keeping the proportion of departures; to go further, see Series 1, Volume III, section 1.2). The metric is the **AUC** (Series 1, Volume III, section 5.1): the probability that the model gives a higher risk to a case that ends in a departure than to one that does not (0.5 = chance, 1 = perfect).

```python
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
model = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000))
folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=0)
auc = cross_val_score(model, X, y, cv=folds, scoring="roc_auc")
print(round(auc.mean(), 2), round(auc.std(), 2), np.percentile(auc, [2.5, 97.5]).round(2))
```
<!--output-->
```text
0.53 0.11 [0.3  0.73]
```

```python hide
NUM("auc_mean", auc.mean(), 2); NUM("auc_sd", auc.std(), 2)
NUM("auc_low", np.percentile(auc, 2.5), 2); NUM("auc_high", np.percentile(auc, 97.5), 2)
rng = np.random.default_rng(5)
perm = [cross_val_score(model, X, rng.permutation(y.values), cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=i), scoring="roc_auc").mean() for i in range(60)]
NUM("p_perm", (np.array(perm) >= auc.mean()).mean() * 100, 0); NUM("perm_mean", np.mean(perm), 2)
from sklearn.model_selection import StratifiedGroupKFold
auc_g = np.concatenate([cross_val_score(model, X, y, groups=ey["employee_id"], cv=StratifiedGroupKFold(5, shuffle=True, random_state=s), scoring="roc_auc") for s in range(20)])
NUM("auc_group", auc_g.mean(), 2)
```
<!--output-->
```text
NUM auc_mean 0.53
NUM auc_sd 0.11
NUM auc_low 0.30
NUM auc_high 0.73
NUM p_perm 33
NUM perm_mean 0.49
NUM auc_group 0.54
```

The mean cross-validated AUC is **0.53**, very close to chance (0.5). From one split to another it varies a great deal (standard deviation 0.11; 95% of the values lie between 0.30 and 0.73), because each test piece contains only four departures. To find out whether this score can be told apart from chance, we compare it with what we would get with departures **shuffled at random** (a permutation test): the mean under chance is 0.49, and 33% of the random draws do at least as well as our model. **Nothing shows that this model predicts better than chance**. One more check: the same employee can have rows on both sides of a split; keeping all of a person's rows together gives an AUC of 0.54, hence the same conclusion.

> 🧭 **In practice.** This result is not a failure on the analyst's part: it is **useful information for management**. It tells them that, with these data, an individual "departure risk score" would be a **lottery dressed up as statistics**. Not building it is an analyst's decision.

### 12.3.4 What the built-in truth says: the missing power

The departures were generated by a known rule: the **risk increases** with overtime (a coefficient of 0.07 per monthly hour, that is, an odds ratio of 1.07), **decreases** after a recent promotion (a coefficient of −0.8), decreases with a better rating and with tenure, and decreases when the relative salary is higher. These effects **exist**, and our analysis does not see them. Why? Because with 20 events, statistical **power** is too low. We can measure it: we simulate a hundred other companies of the same size, with the same rule, and look at how many times the analysis would detect the effect of overtime.

```python
import analysis_data_a3 as G

def prepare(panel):
    panel = panel.sort_values(["employee_id", "year"])
    median = panel.groupby(["job", "year"])["monthly_gross_salary"].transform("median")
    panel["compa_10"] = (panel["monthly_gross_salary"] / median - 1) * 10
    promo = panel.groupby("employee_id")["promotion"]
    panel["promo_3y"] = promo.transform(lambda s: s.rolling(3, min_periods=1).max())
    return panel

ot, detected, coefs = "monthly_overtime_hours", 0, []
for seed in range(100):
    panel = prepare(G.hr(seed=9000 + seed)[1])
    r = sm.Logit(panel["left_during_year"], sm.add_constant(panel[X.columns])).fit(disp=0)
    coefs.append(r.params[ot])
    detected += int(r.pvalues[ot] < 0.05 and r.params[ot] > 0)
print(detected, "detections out of 100 | mean coefficient:", round(np.mean(coefs), 3))
```
<!--output-->
```text
18 detections out of 100 | mean coefficient: 0.068
```

```python hide
NUM("detected", detected); NUM("coef_mean", np.mean(coefs), 3); NUM("coef_sd", np.std(coefs), 3)
fig, ax = plt.subplots(figsize=(6.6, 3.3))
ax.hist(coefs, bins=18, color=BLUE, alpha=0.85)
ax.axvline(0.07, color=ORANGE, lw=2); ax.text(0.074, ax.get_ylim()[1] * 0.9, "truth: 0.07", color=ORANGE, fontsize=9)
ax.axvline(0, color=MUTED, lw=1, ls=":")
ax.set_xlabel("Estimated overtime coefficient (one simulated company = one draw)"); ax.set_ylabel("Number of draws")
ax.set_title("The effect exists, but each sample estimates it very poorly", loc="left")
fig.savefig("figures/ch12-power.png", dpi=200, bbox_inches="tight"); plt.close(fig)
panels = [prepare(G.hr(seed=9000 + i)[1]) for i in range(40)]
big = pd.concat(panels)
rg = sm.Logit(big["left_during_year"], sm.add_constant(big[X.columns])).fit(disp=0)
NUM("n_big", len(big)); NUM("ev_big", int(big["left_during_year"].sum()))
assert rg.pvalues["monthly_overtime_hours"] < 0.001
NUM("g_ot", rg.params["monthly_overtime_hours"], 3)
NUM("g_promo", rg.params["promo_3y"], 2); NUM("g_rating", rg.params["rating"], 2); NUM("g_ten", rg.params["tenure"], 3)
```
<!--output-->
```text
NUM detected 18
NUM coef_mean 0.068
NUM coef_sd 0.094
NUM n_big 9,839
NUM ev_big 707
NUM g_ot 0.066
NUM g_promo −0.69
NUM g_rating −0.37
NUM g_ten −0.055
```

![Distribution of the estimated overtime coefficient in one hundred simulated companies of the same size: the mean is close to the truth (0.07), but the spread is such that most draws do not detect the effect.](figures/ch12-power.png)

The analysis detects the effect of overtime in only **18 draws out of 100**. The estimated coefficient averages **0.068**, very close to the truth (0.07): the estimator has practically no **bias**, but it is **so spread out** (a standard deviation of 0.094 from one draw to another, more than the effect itself) that a single sample drowns it. (If you run this code, about twenty fits warn that they did not converge: in those small companies, nobody left after a recent promotion, so the promotion coefficient cannot be estimated. The overtime coefficient is not affected.) The **power** is low: it is the same phenomenon as for the A/B test in section 2.5, applied to regression.

Look at what happens with much more data. Stacking 40 simulated companies (9,839 employee-years, 707 departures), the effect of overtime is estimated at **0.066** (p-value below 0.001), a recent promotion at −0.69, the rating at −0.37, and tenure at −0.055: the programmed effects reappear, with the right signs. The method was suitable, then; what was missing was **data**.

> ⚠️ **Pitfall.** A regression that finds "nothing" has not shown that **nothing** exists. When headcounts are small, "not significant" means "cannot be settled", not "zero". The only honest way to put it to the owner is: *with fifty people, we cannot identify what makes people leave; at most, we can rule out very large effects.*

> 📒 **Practice.** Workbook, chapter 12: application 12.5, exercises 12.7 and 12.8.

### 12.3.5 The ethical limits of a departure score

Suppose we had **much** more data and a model that works. Should we use it on people for all that? Five questions must come before any use.

**What exactly will it be used for?** A departure risk score can guide positive actions (offering a conversation, reviewing a workload or a salary) or negative ones (passing someone over for promotion "because they are going to leave", watching them more closely). The same statistic serves two opposite policies: **building the score is never neutral, and its use must be decided, and limited, before it is computed**.

**What does the person know?** Data protection frameworks generally require that people be **informed** of the processing that concerns them, its purpose, and their rights (Volume II, section 5.1), and several of them also limit decisions made by an algorithm alone (in the European Union, Article 22 of the General Data Protection Regulation, with some exceptions). A score computed in secret is hard to justify.

**Is the model fair?** Even without using gender or age, a model can **reconstruct** them through related variables (job, overtime, part-time work) and produce scores that are systematically higher for one group. The score must be **audited** by group, as we do below. This check is necessary, not sufficient.

**What do we do about an error?** With modest performance, most of the people at "high risk" will not leave, and some of the people at "low risk" will. Treating the former as "future leavers" is an injustice to individuals, which only transparency and **non-punitive** action can avoid.

**Is there a less intrusive alternative?** Almost always: an anonymous **engagement survey**, **exit interviews** and mid-career interviews, **team statistics** (never individual ones, and with the same small-group rule): they answer the owner's question ("why do they leave?") without scoring anyone.

```python hide
model.fit(X, y)
ey["risk"] = model.predict_proba(X)[:, 1]
rg_ = ey.groupby("gender")["risk"].mean() * 100
NUM("risk_f", rg_["F"], 1); NUM("risk_m", rg_["M"], 1); NUM("risk_mean", ey["risk"].mean() * 100, 1)
rp = ey.groupby("job")["risk"].mean() * 100
NUM("risk_job_min", rp.min(), 1); NUM("risk_job_max", rp.max(), 1)
top = ey.nlargest(int(len(ey) * 0.1), "risk")
NUM("top_rate", top["left_during_year"].mean() * 100, 1); NUM("top_n", len(top)); NUM("top_ev", int(top["left_during_year"].sum()))
without = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=1000)).fit(X.drop(columns="compa_10"), y)
ey["risk_without"] = without.predict_proba(X.drop(columns="compa_10"))[:, 1]
rs = ey.groupby("gender")["risk_without"].mean() * 100
NUM("risk_f_without", rs["F"], 1); NUM("risk_m_without", rs["M"], 1)
```
<!--output-->
```text
NUM risk_f 9.2
NUM risk_m 6.9
NUM risk_mean 8.2
NUM risk_job_min 7.5
NUM risk_job_max 8.4
NUM top_rate 16.7
NUM top_n 24
NUM top_ev 4
NUM risk_f_without 8.1
NUM risk_m_without 8.2
```

To make this concrete, here is a quick **audit** of the fitted model. The mean predicted risk is 8.2%; it is 9.2% for women and 6.9% for men, and ranges from 7.5% to 8.4% depending on the job. Among the 10% of rows with the highest score (24 employee-years), the actual departure rate is **16.7%**, against 8.2% overall: that is **twice** the overall rate, but it rests on only 4 departures, and it is measured on the very data used to fit the model, which flatters it. Such a result is too fragile to guide a decision.

One point deserves attention: the model does not use gender, and yet the predicted risk is higher for women. The likely reason is their **lower compa-ratio** (section 12.2.5): without this variable, the predicted risk is 8.1% for women and 8.2% for men. A score based on relative salary therefore **reproduces** the pay gap. Above all, remember the principle: **audit by group, look at the actual gap between score and outcome, and do not stop at the AUC**.

> ✅ **Key takeaways.**
> - With **20 events**, a logistic model can only identify enormous effects; look at the **interval** of the coefficients and the **cross-validated AUC**.
> - "Not significant" means "cannot be settled" when **power** is low; a simulation puts a figure on that power.
> - An **individual departure score** raises questions of **use**, of **informing** people, of **fairness**, and of **error** before any technical question.
> - The **alternatives** (engagement survey, interviews, team statistics) answer the real question better, without scoring anyone.
> - The **built-in truth** (real but small effects) shows what a sample that is too small misses.
