## 3.3 When to hand over to data science

An analyst's job is not to build every model. It is to **recognize the moment** when the problem goes beyond what simple, well-evaluated models can do, and to **prepare the handover** so that the data science team (or the service provider) starts from solid work rather than from scratch. This section answers three questions: *when* to hand over, *how* (the handover file), and *what becomes* of a model once it is in service.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
import figs_ch03 as F
from sklearn.metrics import roc_auc_score, brier_score_loss
```

### 3.3.1 The signs that a simple model is no longer enough

The temptation is to hand over **too early** ("it's AI, it's not my job") or **too late** ("let me add just one more variable"). Six signs help you decide.

| Sign | What it means | Example |
|---|---|---|
| **The expected gain is large** | one point of accuracy is worth a lot of money or avoided risk | a model that touches hundreds of thousands of customers a month |
| **The relationships are complicated** | interactions and thresholds that the regression does not capture | the risk depends on age **and** income **and** history in a nonlinear way |
| **The data are not tables** | text, images, sound, signals | classifying customer reviews, spotting a defect in a photo |
| **The volume or the frequency is high** | millions of rows, real-time decisions | scoring every online payment within a few milliseconds |
| **The control requirements are strong** | a model that is audited, validated by an independent team, documented | a model that decides on a loan or an insurance premium (chapter 4) |
| **The model must live a long time** | monitoring, retraining, versions, a designated person in charge | a forecast used every month by several teams |

And three signs that you should **not** hand over (or not yet): **the potential gain is small** compared with the baseline (section 3.3.2), **the decision cannot change** (section 3.1.3), or **the data are not reliable** (no algorithm repairs a badly defined target or a data leak).

> 💡 **Intuition.** Data science mostly adds **power** and **industrial rigor**. If your problem needs neither, the right model is the one you already have: a regression explained to the owner is worth more than a black box nobody can defend.

### 3.3.2 An honest test: the simple model against boosting

**Boosting** (for example LightGBM, a widely used library) is the family of models that often comes out on top in competitions on tabular data: it builds hundreds of small trees, each correcting the errors of the ones before. It captures thresholds and interactions by itself. The question: on our case B, **does it bring anything?** We compare it with logistic regression **on the same features, with the same split by time**, and we measure the gap with its uncertainty by a *bootstrap* (draws with replacement from the test customers).

```python
inst_tr, inst_te = O.snapshot(d, "2024-06-30"), O.snapshot(d, "2025-06-30")
y = inst_te["y"].values
fit_log = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])
fit_boo = O.boost_model().fit(inst_tr[O.VARS], inst_tr["y"])
p_log = fit_log.predict_proba(inst_te[O.VARS])[:, 1]
p_boo = fit_boo.predict_proba(inst_te[O.VARS])[:, 1]
rng = np.random.default_rng(0)
draws = (rng.integers(0, len(y), len(y)) for _ in range(500))
gaps = [roc_auc_score(y[i], p_log[i]) - roc_auc_score(y[i], p_boo[i]) for i in draws]
print(f"AUC logistic {roc_auc_score(y, p_log):.3f} | boosting {roc_auc_score(y, p_boo):.3f}")
print(f"gap (log − boost) {np.mean(gaps):+.3f}"
      f" [{np.percentile(gaps, 2.5):+.3f}, {np.percentile(gaps, 97.5):+.3f}]")
```
<!--output-->
```text
AUC logistic 0.724 | boosting 0.716
gap (log − boost) +0.008 [+0.001, +0.016]
```

```python hide
assert (round(roc_auc_score(y, p_log), 3), round(roc_auc_score(y, p_boo), 3)) == (0.724, 0.716)
assert (round(np.mean(gaps), 3), round(np.percentile(gaps, 2.5), 3), round(np.percentile(gaps, 97.5), 3)) == (0.008, 0.001, 0.016)
```

Boosting does **no better**: 0.716 against 0.724, with a gap of 0.008 in favor of the regression, whose interval only just excludes zero. There is no complex structure to learn here: the built-in truth makes buying depend on a propensity specific to each customer (mostly related to frequency), which ten well-chosen features capture almost entirely. Handing over would have brought nothing but a maintenance cost. **In another context, the result can be reversed.** Here is a simulated example where the relationship is an **interaction**: the risk is high when two variables have the same sign, low when they have opposite signs.

```python
rng = np.random.default_rng(1)
x = rng.normal(size=(8000, 2))
prob = 1 / (1 + np.exp(-2.5 * x[:, 0] * x[:, 1]))      # the effect of x1 depends on the sign of x2
y_sim = (rng.random(8000) < prob).astype(int)
a, b = slice(0, 5000), slice(5000, None)
auc_l = roc_auc_score(y_sim[b], O.log_model().fit(x[a], y_sim[a]).predict_proba(x[b])[:, 1])
auc_b = roc_auc_score(y_sim[b], O.boost_model().fit(x[a], y_sim[a]).predict_proba(x[b])[:, 1])
print(f"AUC logistic regression: {auc_l:.2f} | boosting: {auc_b:.2f}")
```
<!--output-->
```text
AUC logistic regression: 0.51 | boosting: 0.83
```

```python hide
assert 0.45 < auc_l < 0.55 and auc_b > 0.75
```

Logistic regression does no better than chance (it looks for an **additive** effect of each variable, and there is none), while boosting finds the structure. **This is exactly the kind of situation that justifies handing over**: not "the problem is important", but "there is a relationship that the simple model cannot represent, and an honest test shows it".

> 🧭 **In practice.** Before handing over, run this test: **one simple model, one powerful model, same features, same split by time, gap with its interval.** If the powerful one wins by **less than one point of AUC**, do not hand over for that: look instead for better **features** (new information), which almost always do more than better algorithms.

### 3.3.3 The handover file

When you hand over, you deliver a **file**, not a notebook. It allows someone who did not follow the work to take it up, to criticize it, and to avoid repeating the mistakes already avoided. Here is the file for case B, heading by heading.

| Heading | Content for the "repurchase within 90 days" case |
|----------------|--------------------------------------------------|
| **Question and decision** | Which customers should we write to? Decision made once a quarter, by the owner. |
| **Population** | Customers with at least one order up to the cutoff date (3,605 on June 30, 2024; 4,409 on June 30, 2025). |
| **Target and window** | `y` = at least one order in the 90 days after the cutoff. Rate: 40.8% in 2024, 37.4% in 2025. "No repurchase" does not mean "lost customer" (40% come back between day 91 and day 184). |
| **Cutoff and split** | Training June 30, 2024, test June 30, 2025, same season. This test has already been looked at (choice of the ten features, comparison of models): the final verdict must come from another cutoff. |
| **Features** | Ten stable features (recency, orders over 12 and 3 months, amount over 12 months, average order, website share, categories, return rate, loyalty card, order rate). **Excluded on purpose**: total number of orders and age of the account (they age), anything read after the cutoff (leakage). |
| **Baselines and metrics** | Baseline: sorting by recency (AUC 0.655). Model: AUC 0.724; Brier 0.1986; 37% of buyers reached by contacting 20% of customers. |
| **What was tried** | Tree of depth 3 (0.710), boosting (0.716): no better than the regression on these data. |
| **Constraints** | Respect for consent (61% of customers); scores recomputed every quarter; can be explained to the owner. |
| **Success criteria** | AUC ≥ 0.76 on the cutoff of September 30, 2025; average gap between predicted probability and observed repurchases below 2 points; and a positive net margin in a randomized experiment on the campaign. |
| **Risks and limits** | Effect of the message **not measured**; season (the share of repurchases goes from 37% to 49% from one cutoff to another); possible new information (customer reviews, website browsing) not used. |

This file contains what the next team will look for first: the **target**, the **cutoff**, what has **already failed**, and the **criterion** that will say whether the work has succeeded. The success criteria are set **before** the work: otherwise, people adjust them to the result.

> ⚠️ **Pitfall.** A file that does not say what was tried makes people repeat the same attempts. A file that does not say what was **excluded** (and why) lets the leak back in. The "Features" heading is the most useful of the ten.

### 3.3.4 After going into service: drift and recalibration

A model is not an answer, it is a **measuring instrument**, and an instrument has to be checked. The world changes (season, offers, customers); the model stays frozen in the past it was trained on. Let us measure what happens to the model of section 3.2, trained on the June 2024 cutoff, when it is used at the following cutoffs. We compare it with a version that knows the **quarter of the cutoff** (a variable known in advance, trained on the first four quarterly cutoffs).

```python
S = O.panel(d)                          # one snapshot per quarter, end of 2023 to September 2025
frozen = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])              # trained once, in June 2024
tr4 = pd.concat([S[c] for c in O.CUTOFFS[:4]])                         # cutoffs up to September 2024
season = O.log_model().fit(O.with_season(tr4), tr4["y"].values)        # knows the quarter
for c in ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30"]:
    s = S[c]
    pf = frozen.predict_proba(s[O.VARS])[:, 1]
    ps = season.predict_proba(O.with_season(s))[:, 1]
    print(c, f"| observed {s['y'].mean():.3f} | frozen {pf.mean():.3f}"
          f" | with season {ps.mean():.3f} | AUC of frozen {roc_auc_score(s['y'], pf):.3f}")
```
<!--output-->
```text
2024-12-31 | observed 0.379 | frozen 0.399 | with season 0.392 | AUC of frozen 0.727
2025-03-31 | observed 0.408 | frozen 0.396 | with season 0.420 | AUC of frozen 0.735
2025-06-30 | observed 0.374 | frozen 0.394 | with season 0.392 | AUC of frozen 0.724
2025-09-30 | observed 0.486 | frozen 0.392 | with season 0.504 | AUC of frozen 0.747
```

```python hide
_rows = []
for c in ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30"]:
    s = S[c]; pf = frozen.predict_proba(s[O.VARS])[:, 1]; ps = season.predict_proba(O.with_season(s))[:, 1]
    _rows.append({"observed": s["y"].mean(), "predicted_frozen": pf.mean(), "predicted_season": ps.mean(), "auc": roc_auc_score(s["y"], pf)})
_tab = pd.DataFrame(_rows)
_tab["label"] = ["Dec. 31, 2024\n(Jan.–Mar.)", "Mar. 31, 2025\n(Apr.–June)", "June 30, 2025\n(July–Sept.)", "Sept. 30, 2025\n(Oct.–Dec.)"]
assert [round(v, 3) for v in _tab["observed"]] == [0.379, 0.408, 0.374, 0.486] and [round(v, 3) for v in _tab["predicted_frozen"]] == [0.399, 0.396, 0.394, 0.392]
assert [round(v, 3) for v in _tab["predicted_season"]] == [0.392, 0.420, 0.392, 0.504] and [round(v, 3) for v in _tab["auc"]] == [0.727, 0.735, 0.724, 0.747]
F.fig_drift(_tab)
```
<!--output-->
```text
figure: ch03-drift.png
```

![Share of customers who buy again at each cutoff (observed), average probability announced by the frozen model, and by the model that knows the quarter. The AUC of the frozen model, shown at the bottom, stays stable.](figures/ch03-drift.png)

The frozen model announces about 39% or 40% of repurchases **on every date**, while reality swings between 37% and 49%: it misses the end-of-year rise (October to December), by nearly **ten points**. Yet its **AUC stays stable** (0.72 to 0.75): it still ranks customers just as well, but **it no longer states the right probability**. For a targeting campaign that uses only the order, this does no harm; for a cost calculation (which uses the probability, as in section 3.2.12), it is a direct error. The model that knows the quarter of the cutoff follows reality (50.4% announced for 48.6% observed from October to December).

Two remedies exist, and they can be combined. **Add the missing variable** (the season, here) when it is known in advance. **Recalibrate**: adjust the average level of the probabilities on the latest period whose results are known. But beware: **the results of a 90-day repurchase model are known only 90 days later**, so you can judge the model only with a quarter's delay. Hence a monitoring plan at two speeds.

| What | When | Alert threshold (to be set) | Action |
|---|---|---|---|
| **Distribution of the features** (mean, spread) compared with that of the training set | at each computation of the scores (right away) | a feature shifts by more than one standard deviation | look for the cause (new channel, change in the data) |
| **Average announced probability** against the observed share of repurchases | 90 days after each computation | gap of more than 3 points | recalibrate, or add a variable |
| **AUC** on the latest cutoff | same | drop of more than 0.03 | retrain |
| **Usefulness**: margin of the campaign (experiment) | after each campaign | net margin ≤ 0 | rethink the campaign, not the model |

> 🧭 **In practice.** Every model in service has **an owner** (a named person in charge), **a date of last training**, **a dashboard** of these four indicators, and **a rule** for switching it off. A model without an owner drifts in silence until the day someone notices that it has been making bad decisions for a year.

### 3.3.5 Model risk, ethics, and governance

Any model can **be wrong** and **be misused**: that is its **risk**. Three practices reduce it; they cost little, and they are a must as soon as the model touches important decisions (chapter 4).

1. **Document**: the handover file (section 3.3.3), kept up to date, with the date and version of the data.
2. **Have it validated by another pair of eyes**: someone else recomputes the AUC from the raw data and hunts for leaks. This "four-eyes" validation is the norm in banking and insurance.
3. **Limit its use**: write down what the model is for and what it is **not** for (here: choosing who receives a letter; not: refusing a service to a customer).

As soon as a model ranks **people**, an ethical question is added: *does the model treat some groups differently without a valid reason?* A simple audit, within an analyst's reach, is to compare, **group by group**, the repurchase rate, the announced probability, and the share of customers contacted. Let us do it by age band (a variable the model does **not** use):

```python
inst_te["band"] = pd.cut(inst_te["age"], [0, 34, 54, 120],
                         labels=["under 35", "35 to 54", "55 and over"])
inst_te["p"] = p_log
inst_te["contact"] = (0.10 * p_log * orders["margin"].mean() - 1.5 > 0)
g = inst_te.groupby("band", observed=True).agg(
    customers=("y", "size"), observed=("y", "mean"),
    announced=("p", "mean"), contacted=("contact", "mean"))
print(g.round(3).to_string())
```
<!--output-->
```text
             customers  observed  announced  contacted
band                                                  
under 35          1190     0.366      0.396      0.308
35 to 54          2301     0.383      0.395      0.296
55 and over        918     0.364      0.390      0.298
```

```python hide
assert list(g["customers"]) == [1190, 2301, 918]
assert 0.385 < g["announced"].min() and g["announced"].max() < 0.40 and 0.295 < g["contacted"].min() and g["contacted"].max() < 0.31 and 0.36 < g["observed"].min() and g["observed"].max() < 0.385
```

In all three bands, the model announces 39% to 40% of repurchases when 36% to 38% are observed: a slight overestimate, **the same everywhere**; and the share of customers contacted goes from 30% to 31%. We see no gap that would force us to revise the model. This check is **not a proof of fairness**: it looks at only one variable, through a few averages, and on simulated data. But it shows the right habit: **look at the groups before launching**, not after the first complaint. (The subject is treated in more depth in Series 1; chapter 12 of Volume III, on human resources, gives a case where it becomes delicate.)

> ⚠️ **Pitfall.** Removing a sensitive variable from the model is not enough to make it fair: other variables (the city, the buying channel) can carry a trace of it. This is why we **measure** the results by group, instead of assuming that "without the variable, there is no problem".

> ✅ **Key takeaways from section 3.3.** Hand over when the expected gain, the complexity of the relationships, the nature of the data, the volume, or the control requirements call for it, and when **an honest test** (simple model against boosting, with an interval) justifies it. Deliver a **handover file** (target, cutoff, excluded features, attempts, success criteria). A model in service is **monitored** at two speeds (inputs right away, results 90 days later), has **an owner**, and its effects on **groups** are looked at before launch.

> 📒 **Practice.** Workbook, chapter 3: applications 3.6 and 3.7, exercises 3.9 and 3.10.
