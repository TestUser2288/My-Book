## 3.3 ➕ Going further: logistic regression for business outcomes

> 🧭 **Supplementary section.** It deals with the case where you no longer explain a number, but a **yes or no**: is an order line returned? Does a customer buy again? Is an email opened? It is not needed for the rest of the volume.

The owner has another worry: "Returns cost us a lot in shipping and handling. **Which lines come back the most?** Can we see it coming?" The quantity to explain is binary here (returned or not): an ordinary linear regression can predict "probabilities" that are negative or greater than 1. We use **logistic regression** instead.

### 3.3.1 Probabilities, odds, and odds ratios

Let us start with the simplest calculation, a table with two rows and two columns: the lines sold on the **Website** and in the **Shop**, returned or not.

```python hide-code
lg = O.load_lines()
t22 = pd.crosstab(lg["channel"], lg["returned"]).loc[["Website", "Shop"]]
t22.columns = ["kept", "returned"]; t22["total"] = t22.sum(axis=1); t22["return rate"] = (t22["returned"] / t22["total"]).map("{:.1%}".format)
print(t22.to_string())
```
<!--output-->
```text
          kept  returned  total return rate
channel                                    
Website  32286      3186  35472        9.0%
Shop     38151      1211  39362        3.1%
```

```python hide
nw_r, nw_k = int(t22.loc["Website", "returned"]), int(t22.loc["Website", "kept"]); ns_r, ns_k = int(t22.loc["Shop", "returned"]), int(t22.loc["Shop", "kept"])
p_web, p_shop = nw_r / (nw_r + nw_k), ns_r / (ns_r + ns_k)
odds_web, odds_shop = nw_r / nw_k, ns_r / ns_k
NUM("p_web", round(p_web * 100, 1)); NUM("p_shop", round(p_shop * 100, 1)); NUM("odds_web", round(odds_web, 4)); NUM("odds_shop", round(odds_shop, 4))
NUM("or_hand", round(odds_web / odds_shop, 2)); NUM("rr_hand", round(p_web / p_shop, 2)); NUM("n_lines", len(lg)); NUM("overall_rate", round(lg["returned"].mean() * 100, 1)); NUM("n_returns", int(lg["returned"].sum()))
```
<!--output-->
```text
NUM p_web 9.0
NUM p_shop 3.1
NUM odds_web 0.0987
NUM odds_shop 0.0317
NUM or_hand 3.11
NUM rr_hand 2.92
NUM n_lines 83905
NUM overall_rate 6.0
NUM n_returns 5002
```

There are three ways to compare the two channels:

- **Difference in probabilities**: 9.0% against 3.1%, a gap of 5.9 points.
- **Ratio of probabilities** (relative risk): 2.92: a Website line is about 2.9 times as likely to be returned.
- **Odds ratio**: the **odds** of an event with probability $p$ are $p/(1-p)$, the number of "yes" for one "no". Here, 0.0987 returns per line kept for the Website (about 1 to 10) and 0.0317 in the Shop (1 to 32). The odds ratio is 3.11.

```python hide
NUM("diff_pts", round((p_web - p_shop) * 100, 1)); NUM("inv_web", round(1 / odds_web, 0)); NUM("inv_shop", round(1 / odds_shop, 0))
```
<!--output-->
```text
NUM diff_pts 5.9
NUM inv_web 10.0
NUM inv_shop 32.0
```

Why bother with odds, which are less intuitive than probabilities? Because they have a property that probabilities lack: a probability is confined between 0 and 1, odds run from 0 to infinity, and the **logarithm of the odds** (the *logit*) runs from minus infinity to plus infinity, like any quantity you can model with a straight line. The logistic model is written:

$$\ln\frac{p}{1-p}=\beta_0+\beta_1x_1+\dots+\beta_px_p .$$

Each coefficient is therefore an effect on the **logarithm of the odds**, and $e^{\beta}$ is an **odds ratio**: the factor by which the odds are multiplied when $x$ increases by one unit, the other variables staying fixed. When the event is rare (less than 10%), the odds and the probability are almost equal, and the odds ratio resembles the ratio of probabilities (3.11 against 2.92 here); when the event is frequent, they move apart, and reading an odds ratio as "three times as likely" becomes wrong.

> ⚠️ **Pitfall.** "The odds ratio is 3" does not mean "three times as likely" unless the event is rare. To tell the owner something accurate, prefer the **difference in probabilities** (in points), or give both probabilities.

### 3.3.2 The logistic model

We explain the return of a line with several variables at once: the channel, the product's category, the price (as a logarithm), whether there is a discount, and the quantity. The formula is written as for linear regression, with `logit` in place of `ols`.

```python
fl = "returned ~ C(channel, Treatment('Shop')) + C(category) + np.log(unit_price) + promo + quantity"
mlog = smf.logit(fl, data=lg).fit(disp=0)
ratios = np.exp(pd.concat([mlog.params, mlog.conf_int()], axis=1))
ratios.columns = ["odds ratio", "low", "high"]
print(ratios.drop("Intercept").round(2))
```
<!--output-->
```text
                                          odds ratio   low  high
C(channel, Treatment('Shop'))[T.Social]         2.25  2.04  2.49
C(channel, Treatment('Shop'))[T.Website]        3.11  2.91  3.33
C(category)[T.Cookware]                         1.01  0.90  1.12
C(category)[T.Décor]                            0.99  0.89  1.10
C(category)[T.Garden]                           1.01  0.91  1.13
C(category)[T.Home]                             0.95  0.85  1.06
C(category)[T.Stationery]                       0.89  0.79  1.00
np.log(unit_price)                              1.01  0.96  1.05
promo                                           0.99  0.92  1.07
quantity                                        1.02  0.97  1.08
```

```python hide
WEB, SOC = "C(channel, Treatment('Shop'))[T.Website]", "C(channel, Treatment('Shop'))[T.Social]"
ci_l = np.exp(mlog.conf_int())
NUM("or_web", round(np.exp(mlog.params[WEB]), 2)); NUM("or_web_lo", round(ci_l.loc[WEB, 0], 2)); NUM("or_web_hi", round(ci_l.loc[WEB, 1], 2))
NUM("or_soc", round(np.exp(mlog.params[SOC]), 2)); NUM("or_soc_lo", round(ci_l.loc[SOC, 0], 2)); NUM("or_soc_hi", round(ci_l.loc[SOC, 1], 2))
NUM("or_promo", round(np.exp(mlog.params["promo"]), 2)); NUM("p_promo", round(mlog.pvalues["promo"], 2)); NUM("or_price", round(np.exp(mlog.params["np.log(unit_price)"]), 2)); NUM("p_price", round(mlog.pvalues["np.log(unit_price)"], 2))
NUM("or_qty", round(np.exp(mlog.params["quantity"]), 2)); NUM("p_qty", round(mlog.pvalues["quantity"], 2)); NUM("or_sta", round(np.exp(mlog.params["C(category)[T.Stationery]"]), 2)); NUM("p_sta", round(mlog.pvalues["C(category)[T.Stationery]"], 3))
mlog0 = smf.logit("returned ~ C(channel, Treatment('Shop')) + np.log(unit_price) + promo + quantity", data=lg).fit(disp=0)
from scipy.stats import chi2
lr_stat = 2 * (mlog.llf - mlog0.llf); dof = int(mlog.df_model - mlog0.df_model)
mgr = smf.logit(fl, data=lg).fit(disp=0, cov_type="cluster", cov_kwds={"groups": lg["order_id"]})
NUM("se_web", round(mlog.bse[WEB], 3)); NUM("se_web_gr", round(mgr.bse[WEB], 3))
NUM("p_cat_overall", round(chi2.sf(lr_stat, dof), 2)); NUM("dof_cat", dof)
```
<!--output-->
```text
NUM or_web 3.11
NUM or_web_lo 2.91
NUM or_web_hi 3.33
NUM or_soc 2.25
NUM or_soc_lo 2.04
NUM or_soc_hi 2.49
NUM or_promo 0.99
NUM p_promo 0.82
NUM or_price 1.01
NUM p_price 0.76
NUM or_qty 1.02
NUM p_qty 0.49
NUM or_sta 0.89
NUM p_sta 0.059
NUM se_web 0.035
NUM se_web_gr 0.035
NUM p_cat_overall 0.27
NUM dof_cat 5
```

### 3.3.3 Reading odds ratios

Let us read the table, row by row.

- **Website**: odds ratio of 3.11 (95% interval from 2.91 to 3.33). For the same category, price, discount, and quantity, the odds of a return for a Website line are about **3.1 times** those of a Shop line. The interval is far from 1: the effect is clear.
- **Social**: 2.25 (2.04 to 2.49): a clear effect too, weaker than the Website's.
- **Discount**: 0.99 (p-value 0.82); **price**: 1.01 (0.76); **quantity**: 1.02 (0.49). An odds ratio of 1 means "no effect": for these three variables, no effect is detected, and the intervals are narrow.
- **Categories**: all the ratios are close to 1. Only one strays a little: stationery (0.89, p-value of 0.059), close to the usual 5% level. Should we see it as a category that comes back less often? Not without caution: with five comparisons, **a p-value of 6% is expected by chance** about one time in four. The overall test (does the category, **taken as a whole**, improve the model?) gives a p-value of 0.27: nothing suggests it does.

These intervals assume independent lines, whereas several lines may belong to the same order. We checked: standard errors grouped by order are almost identical here (0.035 in both cases for the Website). With your own data, run the same check.

Odds ratios are read on a **logarithmic** scale (3 times more and 3 times less are symmetric), and the following figure shows them with their intervals.

![Odds ratios for the return of a line, with 95% confidence intervals (logarithmic scale). The vertical line at 1 means "no effect".](figures/ch03-odds-ratios.png)

```python hide
lab = {WEB: "Website (vs. Shop)", SOC: "Social (vs. Shop)", "promo": "Discount on the line", "np.log(unit_price)": "Price (logarithm)",
       "quantity": "Quantity", "C(category)[T.Cookware]": "Cookware (vs. Bath)", "C(category)[T.Décor]": "Décor (vs. Bath)", "C(category)[T.Garden]": "Garden (vs. Bath)", "C(category)[T.Home]": "Home (vs. Bath)", "C(category)[T.Stationery]": "Stationery (vs. Bath)"}
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for i, (key_, name) in enumerate(list(lab.items())[::-1]):
    est = np.exp(mlog.params[key_]); lo_, hi_ = ci_l.loc[key_, 0], ci_l.loc[key_, 1]
    clear = lo_ > 1 or hi_ < 1
    ax.plot([lo_, hi_], [i, i], color=BLUE if clear else MUTED, lw=2); ax.plot(est, i, "o", color=BLUE if clear else MUTED, ms=6)
ax.axvline(1, color=INK2, lw=0.9); ax.set_xscale("log"); ax.set_xticks([0.8, 1, 2, 3]); ax.set_xticklabels(["0.8", "1", "2", "3"])
ax.set_yticks(range(len(lab))); ax.set_yticklabels(list(lab.values())[::-1], fontsize=8); ax.set_xlabel("Odds ratio (logarithmic scale)")
ax.set_title("What makes a line come back?", loc="left")
fig.savefig("figures/ch03-odds-ratios.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

For the owner, an odds ratio is translated into **probabilities**. The **average marginal effects** directly give the average change in the probability when a variable changes: going from the Shop to the Website increases the probability of a return by about 5.9 points on average, all else being equal. To get it, we calculate two probabilities for **each** line, as if it came from the Website and then as if it came from the Shop, and we average the differences. It is also the raw gap (5.9 points), because the other variables play almost no role. And the probabilities predicted by the model are on average 3.1% in the Shop, 6.7% on Social, and 9.0% on the Website.

```python hide
# not get_margeff(dummy=True): for a Social line, it would set both dummies (Social and Website) to 1
NUM("ame_web", round((mlog.predict(lg.assign(channel="Website")) - mlog.predict(lg.assign(channel="Shop"))).mean() * 100, 1))
lg["p_hat"] = mlog.predict(lg)
NUM("pp_shop", round(lg.loc[lg["channel"] == "Shop", "p_hat"].mean() * 100, 1)); NUM("pp_soc", round(lg.loc[lg["channel"] == "Social", "p_hat"].mean() * 100, 1)); NUM("pp_web", round(lg.loc[lg["channel"] == "Website", "p_hat"].mean() * 100, 1))
```
<!--output-->
```text
NUM ame_web 5.9
NUM pp_shop 3.1
NUM pp_soc 6.7
NUM pp_web 9.0
```

#### What the built-in truth said

In the data generator, the probability that a line is returned depends **only on the channel**: 9% on the Website, 7% for Social, 3% in the Shop. Neither the price, nor the category, nor the discount, nor the quantity plays any part. The model recovers this: a clear effect of the channel, and no detected effect of the other variables. This is a useful example: a logistic regression that **finds nothing** where there is nothing is a result in its own right, and the false alarm about stationery shows why you should be wary of a single isolated p-value.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.13.

### 3.3.4 Measuring quality: accuracy misleads

A classification model is judged on a simple question: can it **separate** the lines that come back from those that stay? The first reflex, accuracy (the share of right answers), is misleading when the event is rare. Here, 6.0% of the lines are returned: a "model" that always answers "kept" is right 94.0% of the time, without knowing anything.

It is better to look at what happens when you **trigger an action** for the lines whose predicted probability exceeds a threshold. The **confusion matrix** counts the four cases: returns detected (true positives), needless alerts (false positives), returns missed (false negatives), lines rightly ignored (true negatives).

```python
from sklearn.metrics import confusion_matrix, roc_auc_score
threshold = 0.08              # flag the lines whose predicted probability exceeds 8%
tn, fp, fn, tp = confusion_matrix(lg["returned"], (lg["p_hat"] >= threshold).astype(int)).ravel()
print("detected:", tp, "| needless alerts:", fp, "| missed:", fn, "| rightly ignored:", tn)
print("AUC:", round(roc_auc_score(lg["returned"], lg["p_hat"]), 3))
```
<!--output-->
```text
detected: 3186 | needless alerts: 32286 | missed: 1816 | rightly ignored: 46617
AUC: 0.636
```

```python hide
NUM("tp", int(tp)); NUM("fp", int(fp)); NUM("fn", int(fn)); NUM("tn", int(tn)); NUM("auc", round(roc_auc_score(lg["returned"], lg["p_hat"]), 3))
NUM("acc_trivial", round((1 - lg["returned"].mean()) * 100, 1)); NUM("acc_threshold", round((tn + tp) / len(lg) * 100, 1)); NUM("recall", round(tp / (tp + fn) * 100, 1)); NUM("precision", round(tp / (tp + fp) * 100, 1))
year_l = lg["order_id"].map(pd.read_csv("data/orders.csv", usecols=["order_id", "order_date"]).set_index("order_id")["order_date"].str[:4].astype(int))
m_before = smf.logit(fl, data=lg[year_l <= 2024]).fit(disp=0)
NUM("auc_2025", round(roc_auc_score(lg.loc[year_l == 2025, "returned"], m_before.predict(lg[year_l == 2025])), 3))
assert set(lg.loc[lg["p_hat"] >= threshold, "channel"]) == {"Website"}
NUM("n_flagged", int(tp + fp)); NUM("share_flagged", round((tp + fp) / len(lg) * 100, 1))
```
<!--output-->
```text
NUM tp 3186
NUM fp 32286
NUM fn 1816
NUM tn 46617
NUM auc 0.636
NUM acc_trivial 94.0
NUM acc_threshold 59.4
NUM recall 63.7
NUM precision 9.0
NUM auc_2025 0.616
NUM n_flagged 35472
NUM share_flagged 42.3
```

At the 8% threshold, the model flags 35,472 lines (42% of the total), exactly those of the Website; among them, 3,186 are actually returned (**precision** of 9.0%, to be compared with the base rate of 6.0%), and it misses 1,816 (**recall** of 64%). Accuracy is 59.4%, **worse** than that of the model that does nothing (94.0%), even though the model brings real information. This is the flaw of accuracy for a rare event.

The **AUC** is the standard measure of separation: it is the probability that a returned line drawn at random has a higher predicted probability than a kept line drawn at random; 0.5 means "no information", 1 "perfect separation". Here, 0.636: the model separates a little, **only because it knows the channel**. It cannot sort the lines **within** a given channel, since nothing else sets them apart. An AUC of this order is typical of a model that has only one real signal. (This is measured on the data used for fitting; with the same model fitted on 2023-2024 and judged on 2025, the AUC is 0.62: same message.)

One last check is **calibration**: when the model announces 9%, do we observe 9%?

```python hide-code
cal = lg.groupby("channel").agg(lines=("returned", "size"), predicted=("p_hat", "mean"), observed=("returned", "mean")).round(4)
cal["predicted"] = (cal["predicted"] * 100).round(1); cal["observed"] = (cal["observed"] * 100).round(1)
print(cal.rename(columns={"predicted": "predicted (%)", "observed": "observed (%)"}).to_string())
```
<!--output-->
```text
         lines  predicted (%)  observed (%)
channel                                    
Shop     39362            3.1           3.1
Social    9071            6.7           6.7
Website  35472            9.0           9.0
```

Calibration is excellent, which is to be expected: a logistic model with the channel as a variable reproduces the average rate of each channel. But remember that good calibration **says nothing** about the ability to sort.

### 3.3.5 Choosing a threshold from the costs

Which threshold should you choose? There is **no** universally right threshold: the right one is the one that makes the action you trigger **profitable**. Suppose (assumptions for illustration) that a returned line costs the shop \$18 (two-way shipping, handling, loss on resale), that a check before shipping (inspecting the parcel, a message to the customer) costs \$0.50 per line, and that it prevents the return in 40% of the cases where it would have happened.

```python hide
RETURN_COST, ACTION_COST, SUCCESS = 18.0, 0.50, 0.40
NUM("return_cost", RETURN_COST); NUM("action_cost", ACTION_COST); NUM("success", SUCCESS)
NUM("cost_threshold", round(ACTION_COST / (SUCCESS * RETURN_COST), 4)); NUM("threshold_pct", round(ACTION_COST / (SUCCESS * RETURN_COST) * 100, 1))
above = (lg["p_hat"] >= ACTION_COST / (SUCCESS * RETURN_COST)).groupby(lg["channel"]).mean()
NUM("share_soc", round(above["Social"] * 100, 1)); assert above["Website"] == 1 and above["Shop"] == 0 and lg["p_hat"].max() < 0.10
NUM("low_success", 0.25); NUM("low_threshold_pct", round(ACTION_COST / (0.25 * RETURN_COST) * 100, 1))
```
<!--output-->
```text
NUM return_cost 18.0
NUM action_cost 0.5
NUM success 0.4
NUM cost_threshold 0.0694
NUM threshold_pct 6.9
NUM share_soc 7.8
NUM low_success 0.25
NUM low_threshold_pct 11.1
```

Flagging a line with probability $p$ costs \$0.50 and brings in, in expected value, $p\times q\times s$, where $q$ is the success rate and $s$ the cost of a return. With $c$ the cost of the action, it is profitable if $p\,q\,s\ge c$, that is, for a threshold of

$$p^{*}=\frac{c}{q\,s}=\frac{0.50}{0.4\times18}\approx 0.069 .$$

With these assumptions, the threshold is about 6.9%: you should flag the lines whose probability of return exceeds 6.9%. Here this comes down to flagging **the Website lines** (9.0%) but not those of the Shop (3.1%). Social (6.7% on average) is just below the threshold: about 8% of its lines exceed it, only because of the noise in the other variables; so we decide by channel. The following table gives the balance, by channel, over the three years.

```python hide-code
balance = lg.groupby("channel").agg(lines=("returned", "size"), returns=("returned", "sum"), p=("p_hat", "mean"))
balance["action cost ($)"] = (balance["lines"] * ACTION_COST).round(0)
balance["returns avoided ($)"] = (balance["returns"] * SUCCESS * RETURN_COST).round(0)
balance["net gain ($)"] = balance["returns avoided ($)"] - balance["action cost ($)"]
balance["flagged"] = np.where(balance["p"] >= ACTION_COST / (SUCCESS * RETURN_COST), "yes", "no")
print(balance[["lines", "returns", "action cost ($)", "returns avoided ($)", "net gain ($)", "flagged"]].to_string())
```
<!--output-->
```text
         lines  returns  action cost ($)  returns avoided ($)  net gain ($) flagged
channel                                                                            
Shop     39362     1211          19681.0               8719.0      -10962.0      no
Social    9071      605           4536.0               4356.0        -180.0      no
Website  35472     3186          17736.0              22939.0        5203.0     yes
```

The Website yields a positive net gain, Social is borderline, and the Shop would lose money. But the **number** depends entirely on the assumptions: if the action prevents the return in only 25% of cases, the threshold rises to 11.1% and nothing is profitable any more. This reasoning is the real conclusion: the threshold is derived **from a cost calculation**, which you show the owner with its assumptions, not from a "default" value of 0.5.

> ✅ **Key takeaways.**
> - Logistic regression explains a **yes/no**: it models the logarithm of the **odds**; $e^{\beta}$ is an **odds ratio**.
> - An odds ratio of 1 means "no effect"; for a **rare** event, it resembles the relative risk, otherwise **it exaggerates it**.
> - An isolated p-value among several comparisons may be due to chance: look at the **overall test**.
> - **Accuracy misleads** for a rare event; look at the confusion matrix, the AUC, and calibration.
> - The decision **threshold** is derived from a **cost calculation**, with its assumptions in writing.

> 📒 **Practice.** Workbook, chapter 3: application 3.7 and exercise 3.14.
