## 5.4 ➕ Going further: fairness, bias and ethics

> 🧭 **Optional section.** It assumes sections 5.1 (metrics) and 5.2 (calibration).

A model can be excellent "on average" and treat two groups of people very differently. When its decisions affect people (granting a loan, picking customers to follow up with, sorting job applications), this difference is no longer just a technical defect: it is a question of justice, and sometimes of law. This section does not claim to settle it. It teaches you to **measure** it, to understand why **no single measure is enough**, and to discuss the remedies honestly.

### 5.4.1 A real dataset, and a warning

For once, we leave the shop: the subject calls for **real** data, with sensitive attributes. We use the public dataset "Default of Credit Card Clients" (Yeh and Lien, 2009; CC0 license): **30,000 customers of a bank in Taiwan in 2005**, 22.1% of whom defaulted the following month. For each customer: the credit limit, **sex**, education level, marital status, **age**, six months of repayment history (delays, bills, payments) and the target (default). We train a gradient boosting model on 70% of the customers and evaluate it on the other 9,000.

> ⚠️ **What this study is, and is not.** It is a methodological illustration on an old and particular sample. The results describe *this model on these data*. They say nothing about the practices of a real institution, or about what should be done elsewhere. In several countries, using sex or age in a credit decision is restricted or forbidden: the legal framework varies by place and by field, and this is not legal advice.

The model reaches an AUC of **0.777** on the test set. To go from scores to decisions, we set a threshold that **flags 25% of the cases** (the riskiest), that is, a score above 0.271: for example, cases to be examined more closely.

```python hide
cr = pd.read_csv("data/credit_default.csv")
cr["age_group"] = pd.cut(cr["age"], [0, 29, 44, 200], labels=["under 30", "30 to 44", "45 and over"])
cr["sex_label"] = cr["sex"].map({1: "male", 2: "female"})
cr["marital_status"] = cr["marriage"].map({1: "married", 2: "single", 3: "other", 0: "other"})
vars_with = [k for k in cr.columns if k not in ("default", "age_group", "sex_label", "marital_status")]
vars_without = [k for k in vars_with if k != "sex"]
cr_tr, cr_te = train_test_split(cr, test_size=0.3, random_state=0, stratify=cr["default"])
m_with = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(cr_tr[vars_with], cr_tr["default"])
m_without = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(cr_tr[vars_without], cr_tr["default"])
y5 = cr_te["default"].to_numpy(); s_with = m_with.predict_proba(cr_te[vars_with])[:, 1]; s_without = m_without.predict_proba(cr_te[vars_without])[:, 1]
print("real dataset:", cr.shape, "| default rate", round(cr["default"].mean(), 4), "| test:", len(cr_te))
print("AUC with sex", round(M.roc_auc_score(y5, s_with), 4), "| without sex", round(M.roc_auc_score(y5, s_without), 4))
t_alert = float(np.quantile(s_with, 0.75))              # flag 25% of the cases (the riskiest)
print("alert threshold (25% of the cases flagged):", round(t_alert, 3))

def by_group(score, y, g, t):
    rows = []
    for name in pd.Series(g).dropna().unique():
        m = (g == name).to_numpy(); yy, ss = y[m], score[m]; al = ss >= t
        tp_ = int((al & (yy == 1)).sum()); fp_ = int((al & (yy == 0)).sum()); fn_ = int((~al & (yy == 1)).sum()); tn_ = int((~al & (yy == 0)).sum())
        rows.append(dict(group=name, size=int(m.sum()), default_rate=yy.mean(), alert_rate=al.mean(), recall=tp_ / max(tp_ + fn_, 1), false_alarms=fp_ / max(fp_ + tn_, 1),
                         precision=tp_ / max(tp_ + fp_, 1), mean_proba=ss.mean(), auc=M.roc_auc_score(yy, ss)))
    return pd.DataFrame(rows).set_index("group")
for var in ["sex_label", "age_group", "marital_status"]:
    print("\n---", var); print(by_group(s_with, y5, cr_te[var].reset_index(drop=True), t_alert).round(3).to_string())
```
<!--output-->
```text
real dataset: (30000, 27) | default rate 0.2212 | test: 9000
AUC with sex 0.7765 | without sex 0.7741
alert threshold (25% of the cases flagged): 0.271

--- sex_label
        size  default_rate  alert_rate  recall  false_alarms  precision  mean_proba    auc
group                                                                                     
female  5353         0.206       0.234   0.571         0.147      0.502       0.213  0.780
male    3647         0.244       0.273   0.574         0.176      0.513       0.230  0.771

--- age_group
             size  default_rate  alert_rate  recall  false_alarms  precision  mean_proba    auc
group                                                                                          
30 to 44     4497         0.212       0.234   0.533         0.154      0.483       0.208  0.770
under 30     2885         0.216       0.258   0.608         0.162      0.509       0.229  0.785
45 and over  1618         0.255       0.279   0.610         0.165      0.559       0.238  0.781

--- marital_status
         size  default_rate  alert_rate  recall  false_alarms  precision  mean_proba    auc
group                                                                                      
married  4098         0.241       0.268   0.578         0.169      0.520       0.229  0.773
single   4780         0.205       0.235   0.569         0.149      0.495       0.213  0.779
other     122         0.197       0.221   0.500         0.153      0.444       0.217  0.753
```

### 5.4.2 Measuring: the fairness criteria

Let us split the test set into groups. Here is what the model gives by **sex** (1 = men, 2 = women in the original data):

| Group | Size | Default rate | Alert rate | Recall | False alarms | Precision | Mean predicted probability | AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Women | 5,353 | 0.206 | 0.234 | 0.571 | 0.147 | 0.502 | 0.213 | 0.780 |
| Men | 3,647 | 0.244 | 0.273 | 0.574 | 0.176 | 0.513 | 0.230 | 0.771 |

```python hide
# --- fairness criteria on sex and age, with and without the sex variable
def gaps(tab):
    return dict(demographic_parity=float(tab["alert_rate"].max() - tab["alert_rate"].min()), equal_opportunity=float(tab["recall"].max() - tab["recall"].min()),
                false_alarms=float(tab["false_alarms"].max() - tab["false_alarms"].min()), predictive_parity=float(tab["precision"].max() - tab["precision"].min()))
g_sex = cr_te["sex_label"].reset_index(drop=True); g_age = cr_te["age_group"].astype(str).reset_index(drop=True)
for name, s_ in [("with sex", s_with), ("without sex", s_without)]:
    print(name, "| sex:", {k: round(v, 4) for k, v in gaps(by_group(s_, y5, g_sex, np.quantile(s_, 0.75))).items()},
          "| age:", {k: round(v, 4) for k, v in gaps(by_group(s_, y5, g_age, np.quantile(s_, 0.75))).items()})
# --- can sex be recovered from the other variables? (proxies)
from sklearn.model_selection import cross_val_predict
ps = cross_val_predict(HistGradientBoostingClassifier(max_iter=100, random_state=0), cr[vars_without], (cr["sex"] == 2).astype(int), cv=3, method="predict_proba")[:, 1]
print("AUC for recovering sex from the other variables:", round(M.roc_auc_score((cr["sex"] == 2).astype(int), ps), 4))
# --- impossibility: FPR = p/(1-p) * (1-PPV)/PPV * (1-FNR)
tab = by_group(s_with, y5, g_sex, t_alert)
for g_, r in tab.iterrows():
    p_, ppv_, fnr_ = r["default_rate"], r["precision"], 1 - r["recall"]
    print(g_, "| p", round(p_, 4), "PPV", round(ppv_, 4), "FNR", round(fnr_, 4), "| observed FPR", round(r["false_alarms"], 4), "| FPR from the formula", round(p_ / (1 - p_) * (1 - ppv_) / ppv_ * (1 - fnr_), 4))
f_, h_ = tab.loc["female"], tab.loc["male"]
ppv_c = 0.5 * (f_["precision"] + h_["precision"]); fnr_c = 1 - 0.5 * (f_["recall"] + h_["recall"])
print("if both groups had exactly the same precision", round(ppv_c, 4), "and the same recall", round(1 - fnr_c, 4), ": FPR female", round(f_["default_rate"] / (1 - f_["default_rate"]) * (1 - ppv_c) / ppv_c * (1 - fnr_c), 4), "FPR male", round(h_["default_rate"] / (1 - h_["default_rate"]) * (1 - ppv_c) / ppv_c * (1 - fnr_c), 4))
```
<!--output-->
```text
with sex | sex: {'demographic_parity': 0.0393, 'equal_opportunity': 0.0029, 'false_alarms': 0.0295, 'predictive_parity': 0.0105} | age: {'demographic_parity': 0.0444, 'equal_opportunity': 0.0772, 'false_alarms': 0.0113, 'predictive_parity': 0.0758}
without sex | sex: {'demographic_parity': 0.0301, 'equal_opportunity': 0.0009, 'false_alarms': 0.0189, 'predictive_parity': 0.0254} | age: {'demographic_parity': 0.0522, 'equal_opportunity': 0.0915, 'false_alarms': 0.0174, 'predictive_parity': 0.0729}
AUC for recovering sex from the other variables: 0.6441
female | p 0.2057 PPV 0.502 FNR 0.4287 | observed FPR 0.1468 | FPR from the formula 0.1468
male | p 0.244 PPV 0.5125 FNR 0.4258 | observed FPR 0.1763 | FPR from the formula 0.1763
if both groups had exactly the same precision 0.5073 and the same recall 0.5727 : FPR female 0.1441 FPR male 0.1796
```

```python
alert = s_with >= t_alert                                  # the 25% of cases judged the riskiest
audit = pd.DataFrame({"sex": g_sex, "default": y5, "alert": alert})
print(audit.groupby("sex").mean().round(3))                # default rate and alert rate, by group
```
<!--output-->
```text
        default  alert
sex                   
female    0.206  0.234
male      0.244  0.273
```

And by **age** (three classes):

| Group | Size | Default rate | Alert rate | Recall | False alarms | Precision | AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Under 30 | 2,885 | 0.216 | 0.258 | 0.608 | 0.162 | 0.509 | 0.785 |
| 30 to 44 | 4,497 | 0.212 | 0.234 | 0.533 | 0.154 | 0.483 | 0.770 |
| 45 and over | 1,618 | 0.255 | 0.279 | 0.610 | 0.165 | 0.559 | 0.781 |

Several definitions of fairness are in circulation. Each one compares a quantity between the groups:

- **Demographic parity**: the **alert rate** is the same in all groups. It does not look at reality: it only compares the decisions.
- **Equal opportunity**: the **recall** (true positive rate) is the same. Among the customers who will default, each group is detected in the same proportion.
- **Equalized odds**: the recall **and** the false alarm rate are the same. Among those who will not default, each group is wrongly flagged in the same proportion.
- **Predictive parity**: the **precision** is the same. An alert has the same probability of being justified in all groups.
- **Calibration by group**: $P(Y=1\mid \hat p=p,\text{group})=p$ for each group.

Let us measure the largest gaps between groups. By **sex**, the recall is almost identical (0.571 against 0.574: a gap of **0.003**), so equal opportunity is almost achieved; but the alert rate differs by **0.039** (23.4% against 27.3%), and the false alarm rate by **0.030** (14.7% against 17.6%). By **age**, the picture is different: the gap in **recall** is **0.077** (the 30 to 44 group is detected less well: 53.3% against 61% for the others), and the gap in precision is **0.076**.

> 💡 **The same model looks fair or unfair depending on the criterion.** For sex, it almost passes equal opportunity and fails demographic parity; for age, it fails equal opportunity. No single criterion says whether "the model is fair". Choosing the criterion is a choice **of values**, not of statistics.

Part of the gap in alert rate between men and women has a simple explanation: **the default rates differ in the data** (24.4% against 20.6%). A well-calibrated model flags more often the group where default is more frequent; the gap in alert rate (0.039) is of the same order as the gap in default rate (0.038). Calibration by group is in fact good: the ECE is 0.0205 for men and 0.0144 for women; it is slightly worse for the 45 and over (0.039, on only 1,618 customers), while it is 0.016 and 0.020 for the other two age classes.

### 5.4.3 Removing the sensitive variable is not enough

The most common reaction is: "*let us remove sex from the variables, and the model will no longer be able to discriminate*". This is **fairness through unawareness**. Let us try it.

The AUC goes from 0.777 to 0.774: sex adds almost nothing to the predictive power. The gaps between groups shrink a little, without disappearing: the gap in alert rate by sex goes from 0.039 to **0.030**, that in false alarms from 0.030 to 0.019, but the gap in **precision** *increases*, from 0.011 to 0.025. And above all, the information about sex **has not disappeared from the other variables**: a model trained to recover sex from the remaining variables (education level, marital status, credit limit, payment habits…) reaches an AUC of **0.644**, well above 0.5. The variables that remain are **proxies** (substitutes) for sex.

> ⚠️ **Removing a sensitive variable erases neither the bias nor the information.** It only stops you from measuring it: without the "sex" column, you can no longer audit the gaps between groups. As a rule, you should **keep** the attribute for the audit, even if the model does not use it to decide.

### 5.4.4 Why you cannot have everything

Can we require **at the same time** equal opportunity (same recall), predictive parity (same precision) and equal false alarm rates? In general, **no**, as soon as the default rates differ between groups. This is a mathematical result, not a flaw of the model.

> 📐 **The identity that forbids equalizing everything.** For a group with default rate $p$, precision $\mathrm{PPV}$, recall $1-\mathrm{FNR}$ and false alarm rate $\mathrm{FPR}$, since these four quantities are functions of the same four counts (TP, FP, FN, TN), we have:
> $$\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR}).$$
> Indeed, $\mathrm{PPV}=\dfrac{TP}{TP+FP}$ gives $FP=TP\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}$; with $TP=(1-\mathrm{FNR})\cdot pn$ and $\mathrm{FPR}=FP/((1-p)n)$, we get the formula. **If two groups have the same precision and the same recall but different default rates $p$, they cannot have the same false alarm rate** (unless the model makes no mistakes at all).

Let us check on our data: for women ($p=0.2057$, precision 0.502, false negative rate 0.4287), the formula gives a false alarm rate of 0.1468, exactly the observed value; for men ($p=0.244$, precision 0.5125, false negative rate 0.4258), 0.1763, again exactly the observed value. Now imagine the two groups with the **same precision** (0.507) and the **same recall** (0.573), the means of the observed values: the formula imposes false alarm rates of 0.144 for women and 0.180 for men. This gap of 0.036 is required by the gap between the default rates.

> 💡 **What this means.** There is no imperfect model that is "fair" for every criterion when the base rates differ (this is the result known as the *impossibility theorem* of Alexandra Chouldechova and of Jon Kleinberg and his coauthors, 2016-2017). You must **choose** which type of error should be equalized, and own that choice.

### 5.4.5 Correcting: thresholds by group

One of the simplest corrections is a **post-processing** step: using a **different threshold for each group**. Let us compare three policies for sex, then for age, with costs where missing a default costs 5 units and flagging a case wrongly costs 1 unit:

| Policy | Variable | Thresholds by group | Alerts | Cost per 1,000 cases | Alert gap | Recall gap | Precision gap | False alarm gap |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Single threshold | sex | 0.271 / 0.271 | 25.0% | 596.1 | 0.039 | 0.003 | 0.011 | 0.030 |
| Equal opportunity | sex | 0.267 (W) / 0.272 (M) | 25.1% | 597.0 | 0.036 | 0.001 | 0.016 | 0.025 |
| Demographic parity | sex | 0.256 (W) / 0.291 (M) | 25.0% | 594.9 | 0.000 | 0.040 | 0.052 | 0.009 |
| Single threshold | age | 0.271 for all | 25.0% | 596.1 | 0.044 | 0.077 | 0.076 | 0.011 |
| Equal opportunity | age | 0.235 / 0.294 / 0.307 | 25.5% | 601.1 | 0.036 | 0.002 | 0.143 | 0.054 |
| Demographic parity | age | 0.255 / 0.277 / 0.302 | 25.0% | 598.3 | 0.000 | 0.051 | 0.121 | 0.031 |

(For age, the thresholds are in the order 30 to 44, under 30, 45 and over.)

We can read three things. **Each policy equalizes what it aims at**: demographic parity cancels the gap in alert rate, equal opportunity brings the recall gap from 0.077 down to 0.002 for age. **Each policy damages something else**: when recall is equalized between age classes, the *precision* gap climbs from 0.076 to 0.143 and the false alarm gap from 0.011 to 0.054: this is the identity of 5.4.4 in action. Finally, **the average cost varies little** (between 595 and 601 units per 1,000 cases): here, correcting the gaps costs almost nothing in overall performance. This is not a general rule.

![Left: ROC curves by sex on the real dataset; right: calibration by age class. The gaps are small but not zero.](figures/ch05-fairness.png)

### 5.4.6 Ethics begins where the calculation stops

The figures above do not answer the questions that matter most.

- **Is the target neutral?** Here, the target is "defaulted". But default depends on past credit decisions (who got credit, and how much), which may themselves have been biased. A model trained on history sometimes reproduces what it inherited, with an appearance of objectivity.
- **Who is in the data?** The customers who were refused in the past do not appear in them: we do not know whether they would have repaid. The model is evaluated only on the cases it has seen.
- **Which criterion, and who chooses it?** The criteria of 5.4.2 correspond to different ideas of justice, which become incompatible as soon as the base rates differ. Arbitrating between them is not a decision the data scientist should make alone.
- **What about the people concerned?** Explaining the decision, the right to contest it, human intervention, monitoring over time: these belong to the **governance** of the model, not to its statistics.
- **Feedback loops.** A model that refuses loans changes tomorrow's data. Monitor the gaps between groups **after** deployment, not only before.

> ✅ **Key takeaways**
> - Audit the model **by group**: alert rate, recall, false alarms, precision, calibration. Keep the sensitive attribute for the audit.
> - The criteria (demographic parity, equal opportunity, equalized odds, predictive parity) measure **different** things; the same model can satisfy one and not another.
> - When the base rates differ, you **cannot** equalize everything: $\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR})$.
> - **Removing** the sensitive variable is not enough: proxies remain.
> - **Thresholds by group** equalize one quantity at the expense of another. The choice of the criterion is a choice of values, to be discussed with everyone concerned.

> 📒 **Practice.** Workbook, chapter 5: applications 5.8 and 5.9, exercises 5.11 and 5.12.

```python hide
# --- post-processing: thresholds by group (sex)
def policy(score, y, g, mode):
    g = g.to_numpy() if hasattr(g, "to_numpy") else g; res = np.zeros(len(y), dtype=bool); thresholds = {}
    target_recall = ((score >= t_alert) & (y == 1)).sum() / (y == 1).sum()
    for name in np.unique(g):
        m = g == name
        if mode == "single": t = t_alert
        elif mode == "opportunity": t = float(np.quantile(score[m & (y == 1)], 1 - target_recall))    # same recall in each group
        else: t = float(np.quantile(score[m], 0.75))                                                  # same alert rate (25%) in each group
        thresholds[name] = t; res[m] = score[m] >= t
    return res, thresholds
c_fn, c_fp = 5.0, 1.0
for var, g in [("sex", g_sex), ("age_group", g_age)]:
    print("\n====", var)
    for mode in ["single", "opportunity", "parity"]:
        al, th = policy(s_with, y5, g, mode)
        fn_ = int((~al & (y5 == 1)).sum()); fp_ = int((al & (y5 == 0)).sum())
        tab = by_group(np.where(al, 1.0, 0.0), y5, g, 0.5)
        print(mode, "| thresholds", {k: round(v, 3) for k, v in th.items()}, "| alerts", round(al.mean(), 3), "| cost per 1000 cases", round((c_fn * fn_ + c_fp * fp_) / len(y5) * 1000, 1),
              "| gaps: alert", round(float(tab["alert_rate"].max() - tab["alert_rate"].min()), 3), "recall", round(float(tab["recall"].max() - tab["recall"].min()), 3),
              "precision", round(float(tab["precision"].max() - tab["precision"].min()), 3), "false alarms", round(float(tab["false_alarms"].max() - tab["false_alarms"].min()), 3))
# --- calibration by group
def ece_(yv, pv, nb=10):
    o = np.argsort(pv); gs = np.array_split(o, nb); return float(sum(len(g) * abs(pv[g].mean() - yv[g].mean()) for g in gs) / len(yv))
print("ECE by sex:", {name: round(ece_(y5[(g_sex == name).to_numpy()], s_with[(g_sex == name).to_numpy()]), 4) for name in ["male", "female"]},
      "| by age:", {name: round(ece_(y5[(g_age == name).to_numpy()], s_with[(g_age == name).to_numpy()]), 4) for name in g_age.unique()})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
for name, text, col in [("male", "men", "#2a78d6"), ("female", "women", "#eb6834")]:
    m = (g_sex == name).to_numpy(); fpr, tpr, _ = M.roc_curve(y5[m], s_with[m]); ax[0].plot(fpr, tpr, color=col, lw=1.8); ax[0].text(0.5, 0.35 if name == "male" else 0.28, text, color=col, fontsize=9)
ax[0].plot([0, 1], [0, 1], color="#898781", ls="--", lw=1); ax[0].set_xlabel("false alarm rate"); ax[0].set_ylabel("recall"); ax[0].set_title("ROC by sex (real dataset)")
for name, col in [("under 30", "#1baf7a"), ("30 to 44", "#2a78d6"), ("45 and over", "#4a3aa7")]:
    m = (g_age == name).to_numpy(); o = np.argsort(s_with[m]); gs = np.array_split(o, 8)
    ax[1].plot([s_with[m][g].mean() for g in gs], [y5[m][g].mean() for g in gs], "o-", color=col, lw=1.5, ms=3.5, label=name)
ax[1].plot([0, 0.8], [0, 0.8], color="#898781", ls="--", lw=1); ax[1].legend(frameon=False, fontsize=8); ax[1].set_xlabel("mean predicted probability"); ax[1].set_ylabel("observed default rate"); ax[1].set_title("Calibration by age group")
plt.tight_layout(); plt.savefig("figures/ch05-fairness.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text

==== sex
single | thresholds {'female': 0.271, 'male': 0.271} | alerts 0.25 | cost per 1000 cases 596.1 | gaps: alert 0.039 recall 0.003 precision 0.011 false alarms 0.03
opportunity | thresholds {'female': 0.267, 'male': 0.272} | alerts 0.251 | cost per 1000 cases 597.0 | gaps: alert 0.036 recall 0.001 precision 0.016 false alarms 0.025
parity | thresholds {'female': 0.256, 'male': 0.291} | alerts 0.25 | cost per 1000 cases 594.9 | gaps: alert 0.0 recall 0.04 precision 0.052 false alarms 0.009

==== age_group
single | thresholds {'30 to 44': 0.271, '45 and over': 0.271, 'under 30': 0.271} | alerts 0.25 | cost per 1000 cases 596.1 | gaps: alert 0.044 recall 0.077 precision 0.076 false alarms 0.011
opportunity | thresholds {'30 to 44': 0.235, '45 and over': 0.307, 'under 30': 0.294} | alerts 0.255 | cost per 1000 cases 601.1 | gaps: alert 0.036 recall 0.002 precision 0.143 false alarms 0.054
parity | thresholds {'30 to 44': 0.255, '45 and over': 0.302, 'under 30': 0.277} | alerts 0.25 | cost per 1000 cases 598.3 | gaps: alert 0.0 recall 0.051 precision 0.121 false alarms 0.031
ECE by sex: {'male': 0.0205, 'female': 0.0144} | by age: {'30 to 44': 0.0163, 'under 30': 0.0202, '45 and over': 0.0392}
```
