## 5.3 Interpretability

A boosting model with 150 trees has no "formula" that anyone can read. Yet we must be able to answer simple questions: *which features matter? Why is this customer flagged? Has the model learned something reasonable, or a mistake?* This section presents the standard tools, from the simplest to the best founded, and above all their **limits**.

### 5.3.1 Explaining what, and to whom?

An "explanation" can answer several questions, which must be told apart.

- **Global or local.** A *global* explanation describes the general behavior of the model ("recency is the most decisive feature"). A *local* explanation describes **one** prediction ("this customer is flagged at 92% mainly because their last order was more than a year ago").
- **Intrinsic or post hoc.** Some models are *interpretable by construction*: a logistic regression (each coefficient is an effect on the odds, volume II, section 2.2), a shallow tree (section 2.2). For the others, we apply methods after the fact that query the model like a black box.
- **For whom?** The owner wants a sentence; the data scientist wants a diagnosis; the auditor wants traceability. The useful explanation depends on the use.

Throughout this section, the model being explained is a **LightGBM gradient boosting** model with 150 trees (AUC of 0.902 and Brier score of 0.0744 on the test set), trained on the 7,200 training customers.

> ⚠️ **An explanation explains the model, not the world.** If the model says "customers under 28 leave more often", the explanation will show it faithfully. It does not say that *age causes churn*: it says that *the model uses age*. Confusing the two is the most common mistake (see 5.3.7).

```python hide
import lightgbm as lgb
import shap, itertools
from sklearn.inspection import permutation_importance
mg = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                        random_state=0, verbose=-1, n_jobs=1).fit(Xtr, ytr)
pm = mg.predict_proba(Xte)[:, 1]
print("LightGBM: AUC", round(M.roc_auc_score(yte, pm), 4), "| Brier", round(M.brier_score_loss(yte, pm), 4))
pi_ = permutation_importance(mg, Xte, yte, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1)
imp = pd.DataFrame({"feature": Xte.columns, "AUC drop": pi_.importances_mean, "std dev": pi_.importances_std}).sort_values("AUC drop", ascending=False)
print(imp.head(10).round(4).to_string(index=False))
# --- two correlated features share the importance: add a noisy copy of recency_days (standard deviation 15 days)
rng_d = np.random.default_rng(0)
Xtr_d, Xte_d = Xtr.copy(), Xte.copy()
Xtr_d["recency_copy"] = Xtr_d["recency_days"] + rng_d.normal(0, 15, len(Xtr_d)); Xte_d["recency_copy"] = Xte_d["recency_days"] + rng_d.normal(0, 15, len(Xte_d))
print("correlation between recency_days and its noisy copy:", round(float(np.corrcoef(Xte_d["recency_days"], Xte_d["recency_copy"])[0, 1]), 3))
mg_d = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=0, verbose=-1, n_jobs=1).fit(Xtr_d, ytr)
pd_ = permutation_importance(mg_d, Xte_d, yte, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1)
imp_d = pd.Series(pd_.importances_mean, index=Xte_d.columns)
print("importance of recency_days: alone", round(float(imp.set_index("feature").loc["recency_days", "AUC drop"]), 4), "| with a noisy copy:", round(float(imp_d["recency_days"]), 4), "(original) and", round(float(imp_d["recency_copy"]), 4), "(copy), sum", round(float(imp_d["recency_days"] + imp_d["recency_copy"]), 4))
print("AUC with the noisy copy:", round(M.roc_auc_score(yte, mg_d.predict_proba(Xte_d)[:, 1]), 4))
```
<!--output-->
```text
LightGBM: AUC 0.9017 | Brier 0.0744
                 feature  AUC drop  std dev
                     age    0.0655   0.0049
            recency_days    0.0612   0.0073
    average_satisfaction    0.0409   0.0029
               spend_12m    0.0403   0.0047
             promo_share    0.0200   0.0022
         loyalty_program    0.0088   0.0034
              orders_12m    0.0072   0.0013
             city_City T    0.0025   0.0005
acquisition_channel_Shop    0.0024   0.0006
             city_City B    0.0019   0.0006
correlation between recency_days and its noisy copy: 0.993
importance of recency_days: alone 0.0612 | with a noisy copy: 0.0189 (original) and 0.0126 (copy), sum 0.0315
AUC with the noisy copy: 0.899
```

### 5.3.2 Permutation importance

The idea is disarmingly simple: **if a feature is useful, destroying its information must damage the model**. We measure the performance on the test set (here the AUC), then we **shuffle at random** the values of a single feature (which breaks its link with the target and with the other features) and measure again. The **drop in performance** is the importance of that feature. We repeat the shuffle several times (here 5) to get a standard deviation.

| Feature | AUC drop | Standard deviation |
|---|---:|---:|
| `age` | 0.0655 | 0.0049 |
| `recency_days` | 0.0612 | 0.0073 |
| `average_satisfaction` | 0.0409 | 0.0029 |
| `spend_12m` | 0.0403 | 0.0047 |
| `promo_share` | 0.0200 | 0.0022 |
| `loyalty_program` | 0.0088 | 0.0034 |
| `orders_12m` | 0.0072 | 0.0013 |

Seven features dominate; the other 40 (including the 20 cities) weigh less than 0.003 each. This is consistent with what was programmed: age (through a U-shaped effect), recency, satisfaction, spend and the share of purchases made on promotion play a central role in churn.

The method has two advantages: it works with **any model**, and it measures the effect on **performance** (which is what matters), not on the internal structure. It also has two serious limits.

> ⚠️ **Correlated features share the importance.** If two features carry the same information, shuffling one leaves the other to compensate: neither looks important, although their information is. An experiment: we add to the dataset a *noisy* copy of `recency_days` (correlation of about 0.99, noise with a standard deviation of 15 days). Recency alone was worth 0.0612 of AUC; with the copy, the importance is split between the two features (0.0189 for the original and 0.0126 for the copy, 0.0315 in total, half of the initial importance), while the AUC of the model is practically unchanged. Neither seems crucial, and yet their information is. **Never conclude "this feature is useless" from a low importance when there are similar features around.**

> ⚠️ **Importance is not an effect.** Importance says "the model loses 0.06 of AUC without recency", not "recency increases (or decreases) the risk". For the *direction* of the effect, we need the following tools.

### 5.3.3 Average and individual effects: PDP and ICE

The **partial dependence plot** (PDP) answers the question "*what does the model do when I vary this feature?*". We set the feature $x_j$ to a value $v$ for **all** customers, ask the model to predict, and take the mean of the probabilities; we repeat this over a grid of values $v$:
$$\mathrm{PDP}_j(v)=\frac1n\sum_{i=1}^n\hat f\bigl(x_{ij}\!:=v,\ x_{i,-j}\bigr).$$
If we do not average, we get one curve per customer: these are the **ICE** curves (*individual conditional expectation*). The PDP is their mean.

```python hide
# --- PDP and ICE by hand
def curves(model, Z, var, grid):
    out = np.empty((len(Z), len(grid)))
    for j, g in enumerate(grid):
        Zg = Z.copy(); Zg[var] = g; out[:, j] = model.predict_proba(Zg)[:, 1]
    return out
rng = np.random.default_rng(5)
sub = Xte.iloc[rng.choice(len(Xte), 600, replace=False)]
gr = np.linspace(0, 365, 74)
ice = curves(mg, sub, "recency_days", gr)
low = ((sub["average_satisfaction"] < 3.2) & (sub["satisfaction_missing"] == 0)).to_numpy()
print("PDP (recency_days) at 10, 100, 150, 200, 300 days:", [round(float(ice.mean(axis=0)[np.argmin(abs(gr - t))]), 3) for t in (10, 100, 150, 200, 300)])
print("share of customers with satisfaction < 3.2 in the sample:", round(low.mean(), 3))
for name, m_ in [("satisfaction < 3.2", low), ("satisfaction >= 3.2 or missing", ~low)]:
    pdp = ice[m_].mean(axis=0); print(name, "| PDP at 100 d:", round(float(pdp[np.argmin(abs(gr - 100))]), 3), "at 200 d:", round(float(pdp[np.argmin(abs(gr - 200))]), 3))
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
for i in range(40): ax[0].plot(gr, ice[i], color="#2a78d6", alpha=0.18, lw=0.9)
ax[0].plot(gr, ice.mean(axis=0), color="#eb6834", lw=2.4); ax[0].text(215, 0.27, "mean: PDP", color="#eb6834", fontsize=9, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax[0].set_xlabel("days since the last order"); ax[0].set_ylabel("predicted probability of churn"); ax[0].set_title("ICE (40 customers) and PDP")
ax[1].plot(gr, ice[low].mean(axis=0), color="#e34948", lw=2); ax[1].plot(gr, ice[~low].mean(axis=0), color="#2a78d6", lw=2)
ax[1].text(20, ice[low].mean(axis=0).max() * 0.9, "satisfaction < 3.2", color="#e34948", fontsize=9); ax[1].text(185, ice[~low].mean(axis=0).max() * 1.2, "satisfaction ≥ 3.2 or missing", color="#2a78d6", fontsize=9)
ax[1].set_xlabel("days since the last order"); ax[1].set_title("The same effect by satisfaction: an interaction")
plt.tight_layout(); plt.savefig("figures/ch05-pdp-ice.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
PDP (recency_days) at 10, 100, 150, 200, 300 days: [0.079, 0.087, 0.137, 0.189, 0.203]
share of customers with satisfaction < 3.2 in the sample: 0.168
satisfaction < 3.2 | PDP at 100 d: 0.135 at 200 d: 0.549
satisfaction >= 3.2 or missing | PDP at 100 d: 0.078 at 200 d: 0.116
```

![Left: ICE curves (40 customers, in blue) and their mean, the PDP (in orange), for recency. Right: the same PDP computed separately for the less satisfied customers and for the others.](figures/ch05-pdp-ice.png)

The PDP of recency is almost flat up to 100 days (mean probability of 0.079 at 10 days and 0.087 at 100 days), then rises sharply: 0.137 at 150 days, 0.189 at 200 days, 0.203 at 300 days. A quick reading would conclude that "the risk increases with recency, especially between 100 and 200 days".

The ICE curves say that **there is something more**. They are not parallel: the PDP averages very different behaviors. Let us split the customers into two groups by satisfaction. For customers with a satisfaction below 3.2 (17% of the sample), the mean probability goes from **0.135 at 100 days to 0.549 at 200 days**; for the others, from **0.078 to 0.116**. This is exactly what was programmed: recency becomes really dangerous only when combined with low satisfaction. An effect that depends on another feature is an **interaction**; the PDP alone would have hidden it, the ICE curves revealed it.

> ⚠️ **The limit of the PDP.** Setting recency to 365 days *for all* customers creates unrealistic customers (a customer who placed ten orders last month and whose last order was a year ago). The PDP assumes that the features are independent; when they are not, it evaluates the model where it has no data.

### 5.3.4 LIME: a simple model around one customer

**LIME** (*Local Interpretable Model-agnostic Explanations*) explains an individual prediction by **replacing the model locally with a simple one**. For a customer $x_0$:

1. we make up thousands of fictitious customers *around* $x_0$ (by perturbing its features);
2. we ask the complex model to predict on these fictitious customers;
3. we fit a **weighted linear regression** (customers close to $x_0$ count more) to approximate these predictions;
4. the coefficients of this regression are the explanation.

In other words, LIME minimizes $\sum_k w_k\,\bigl(\hat f(z_k)-g(z_k)\bigr)^2$ over points $z_k$ near $x_0$, with $g$ linear (and sparse).

```python hide
# --- LIME: one customer, several seeds
from lime.lime_tabular import LimeTabularExplainer
idx = int(np.argsort(np.abs(pm - 0.55))[0]); x0 = Xte.iloc[idx].to_numpy()
print("explained customer: index", idx, "| predicted probability", round(float(pm[idx]), 3), "| observed churn", int(yte.iloc[idx]))
tops = []
for seed in range(5):
    ex = LimeTabularExplainer(Xtr.to_numpy(), feature_names=list(Xtr.columns), mode="classification", random_state=seed, discretize_continuous=True)
    e = ex.explain_instance(x0, mg.predict_proba, num_features=5, num_samples=1500)
    tops.append([t for t, _ in e.as_list()])
    if seed < 2: print("seed", seed, ":", [(t, round(w, 3)) for t, w in e.as_list()])
def vars_(lst): return {max((v for v in Xtr.columns if v in t), key=len) for t in lst}          # longest match: "age" is also part of "average_order"
sets = [vars_(t) for t in tops]
jac = [len(sets[i] & sets[j]) / len(sets[i] | sets[j]) for i in range(5) for j in range(i + 1, 5)]
print("overlap (Jaccard) of the top 5 features between seeds: mean", round(float(np.mean(jac)), 2), "min", round(min(jac), 2), "max", round(max(jac), 2))
```
<!--output-->
```text
explained customer: index 961 | predicted probability 0.548 | observed churn 0
seed 0 : [('recency_days > 148.00', 0.147), ('age <= 28.00', 0.133), ('promo_share > 0.34', 0.051), ('spend_12m <= 40.13', 0.048), ('loyalty_program <= 0.00', 0.035)]
seed 1 : [('recency_days > 148.00', 0.145), ('age <= 28.00', 0.115), ('spend_12m <= 40.13', 0.054), ('promo_share > 0.34', 0.045), ('loyalty_program <= 0.00', 0.042)]
overlap (Jaccard) of the top 5 features between seeds: mean 0.8 min 0.67 max 1.0
```

Let us take a customer of the test set whose probability of churn is 0.548 (in the end, they stayed). With seed 0, LIME answers that this risk is explained by: a recency above 148 days (+0.147), an age of 28 or less (+0.133), a promotion share above 0.34 (+0.051), an annual spend of \$40 or less (+0.048), no loyalty program (+0.035). It is a readable explanation, in sentences.

But let us run LIME again with other seeds, on **the same customer and the same model**. The weights change (with seed 1, age goes from +0.133 to +0.115), and the features kept in the top five are not always the same: the mean overlap (Jaccard index) between the sets of five features of two seeds is 0.80, and it goes down to 0.67 for some pairs. **An explanation that varies with the random seed is not a stable explanation.** LIME is useful to *get an idea* of a case, not to *justify* it to a third party without further checks.

### 5.3.5 Shapley values

We would like a method that splits the prediction among the features in a **fair and unambiguous** way. Cooperative game theory has one, invented by Lloyd Shapley in 1953.

**The sharing problem.** Three players cooperate and win a sum together. How do we share the winnings fairly, knowing that each player contributes differently, and that some are useful only in the presence of others? Here, the "players" are *features* (recency R, satisfaction S and the number of support tickets T), and the "winnings" are the *probability of churn* predicted for a customer. We write $v(S)$ for the value obtained by the coalition $S$ of known features. Imagine, for a given customer, the following values:

| Coalition | $\varnothing$ | R | S | T | R, S | R, T | S, T | R, S, T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $v$ | 0.14 | 0.30 | 0.20 | 0.15 | 0.62 | 0.34 | 0.22 | 0.66 |

($v(\varnothing)=0.14$ is the prevalence: the risk without any information; $v(R,S,T)=0.66$ is the prediction of the model when everything is known.) Recency and satisfaction have a strong joint effect: $v(R,S)=0.62$, much more than $0.30+0.20-0.14=0.36$. How do we attribute the $0.66-0.14=0.52$ of risk?

**Shapley's idea.** Let the features arrive **in some order**, and count what each one adds when it arrives. So that the order favors nobody, take the mean over **all possible orders** (here $3!=6$). Here are the marginal contributions of each feature:

| Order of arrival | Contribution of R | Contribution of S | Contribution of T |
|---|---:|---:|---:|
| R, S, T | $0.30-0.14=0.16$ | $0.62-0.30=0.32$ | $0.66-0.62=0.04$ |
| R, T, S | $0.16$ | $0.66-0.34=0.32$ | $0.34-0.30=0.04$ |
| S, R, T | $0.62-0.20=0.42$ | $0.20-0.14=0.06$ | $0.04$ |
| S, T, R | $0.66-0.22=0.44$ | $0.06$ | $0.22-0.20=0.02$ |
| T, R, S | $0.34-0.15=0.19$ | $0.66-0.34=0.32$ | $0.15-0.14=0.01$ |
| T, S, R | $0.66-0.22=0.44$ | $0.22-0.15=0.07$ | $0.01$ |
| **Mean** | $\mathbf{1.81/6\approx0.302}$ | $\mathbf{1.15/6\approx0.192}$ | $\mathbf{0.16/6\approx0.027}$ |

Recency is responsible for 0.302 of the risk, satisfaction for 0.192 and the tickets for 0.027. Their sum is $(1.81+1.15+0.16)/6=0.52=v(R,S,T)-v(\varnothing)$: **the total is shared out exactly, with nothing left over.**

> 📐 **General definition.** For a game with $p$ players, the Shapley value of player $j$ is
> $$\varphi_j=\sum_{S\subseteq N\setminus\{j\}}\frac{|S|!\,(p-|S|-1)!}{p!}\Bigl[v(S\cup\{j\})-v(S)\Bigr],$$
> the mean of its marginal contribution over all orders of arrival. It is **the only** attribution that satisfies four reasonable properties: (1) **efficiency**: $\sum_j\varphi_j=v(N)-v(\varnothing)$; (2) **symmetry**: two players who bring the same thing to every coalition receive the same value; (3) **null player**: a player who never brings anything receives zero; (4) **additivity**: if two games are added, the values add up.

The exact calculation requires evaluating $2^p$ coalitions: impracticable for 47 features (more than $10^{14}$ coalitions). This is where SHAP comes in.

### 5.3.6 SHAP: Shapley applied to a model

**SHAP** (*SHapley Additive exPlanations*) applies this idea to a model: the "players" are the features, and $v(S)$ is the **mean prediction of the model when only the features in $S$ are known** (the others being averaged over their distribution). For **each customer and each feature**, we get a value $\varphi_{ij}$, with the efficiency property:
$$\hat f(x_i)=\varphi_0+\sum_{j=1}^p\varphi_{ij},$$
where $\varphi_0$ is the **base value** (the mean prediction of the model). For a tree-based classifier, the prediction is expressed in *log-odds*; a positive value increases the risk, a negative value decreases it.

The ingenious **TreeSHAP** algorithm computes these values **exactly** for trees, in polynomial time, instead of going through the $2^p$ coalitions. In practice, two lines are enough:

```python
import shap

explainer = shap.TreeExplainer(mg)                 # mg: the LightGBM model trained above
values = explainer.shap_values(Xte.iloc[:500])     # one Shapley value per customer and per feature
print(np.shape(values), "| base value (log-odds):", round(float(np.ravel(explainer.expected_value)[-1]), 3))
```
<!--output-->
```text
(500, 47) | base value (log-odds): -2.993
```

```python hide
# --- Shapley values: the example by hand (3 features) checked by enumeration
v = {(): 0.14, ("R",): 0.30, ("S",): 0.20, ("T",): 0.15, ("R", "S"): 0.62, ("R", "T"): 0.34, ("S", "T"): 0.22, ("R", "S", "T"): 0.66}
def val(S): return v[tuple(sorted(S, key="RST".index))]
players = ["R", "S", "T"]; phi = {j: 0.0 for j in players}
for order in itertools.permutations(players):
    taken = []
    for j in order:
        phi[j] += (val(taken + [j]) - val(taken)) / 6; taken.append(j)
print("Shapley:", {k: round(x, 4) for k, x in phi.items()}, "| sum", round(sum(phi.values()), 4), "| v(RST) - v(empty) =", round(v[("R", "S", "T")] - v[()], 4))
# --- exact SHAP for LightGBM (TreeSHAP) on 500 customers
expl = shap.TreeExplainer(mg)
Zs = Xte.iloc[:500]
sv = expl.shap_values(Zs); sv = sv[1] if isinstance(sv, list) else sv
base = float(np.ravel(expl.expected_value)[-1])
margin = mg.predict(Zs, raw_score=True)
print("efficiency: max |base + sum of SHAP - raw output| =", float(np.abs(base + sv.sum(axis=1) - margin).max()))
msv = pd.Series(np.abs(sv).mean(axis=0), index=Zs.columns).sort_values(ascending=False)
print(msv.head(10).round(4).to_string())
perm_rank = {v_: i + 1 for i, v_ in enumerate(imp["feature"])}
print("SHAP vs permutation ranks (top 10 SHAP features):", [(v_, i + 1, perm_rank[v_]) for i, v_ in enumerate(msv.index[:10])])
```
<!--output-->
```text
Shapley: {'R': 0.3017, 'S': 0.1917, 'T': 0.0267} | sum 0.52 | v(RST) - v(empty) = 0.52
efficiency: max |base + sum of SHAP - raw output| = 9.769962616701378e-15
age                         0.6834
spend_12m                   0.6476
recency_days                0.5583
promo_share                 0.2780
average_satisfaction        0.2666
orders_12m                  0.2179
loyalty_program             0.2036
email_open_rate             0.1394
acquisition_channel_Shop    0.0810
average_order               0.0711
SHAP vs permutation ranks (top 10 SHAP features): [('age', 1, 1), ('spend_12m', 2, 4), ('recency_days', 3, 2), ('promo_share', 4, 5), ('average_satisfaction', 5, 3), ('orders_12m', 6, 7), ('loyalty_program', 7, 6), ('email_open_rate', 8, 47), ('acquisition_channel_Shop', 9, 9), ('average_order', 10, 45)]
```

We get a matrix of 500 customers by 47 features, and the base value is $-2.993$ in log-odds, that is, a probability of $0.048$. (This is much lower than the 14% prevalence: the base value is the *mean of the log-odds*, not the log-odds of the mean. A few very risky customers pull the mean of the probabilities up without moving that of the log-odds much.) Let us check efficiency: for each customer, the base value plus the sum of the 47 SHAP values must give back exactly the raw output of the model. The largest gap over the 500 customers is $10^{-14}$: computer rounding. Nothing here is "approximate": the explanation is an **exact decomposition** of the prediction.

**Global reading.** The mean of the absolute SHAP values of each feature gives a global importance, this time in the unit of the model (log-odds). At the top: age (0.683), annual spend (0.648), recency (0.558), promotion share (0.278), satisfaction (0.267), number of orders (0.218) and the loyalty program (0.204). The ranking is close to that of permutation, but not identical:

| Feature | SHAP rank | Permutation rank |
|---|---:|---:|
| `age` | 1 | 1 |
| `spend_12m` | 2 | 4 |
| `recency_days` | 3 | 2 |
| `promo_share` | 4 | 5 |
| `average_satisfaction` | 5 | 3 |
| `orders_12m` | 6 | 7 |
| `loyalty_program` | 7 | 6 |
| `email_open_rate` | 8 | 47 |
| `average_order` | 10 | 45 |

The clearest gap concerns `email_open_rate` (8th for SHAP, 47th for permutation): this feature has a **real but weak** effect on each customer, which SHAP shows, but shuffling it does not measurably damage the AUC. These are two different questions: SHAP answers "*how much does this feature move the predictions?*", permutation answers "*how much does the model lose by ignoring it?*".

![SHAP summary: one point per customer (500 customers) and per feature; horizontal position = effect on the log-odds; color = value of the feature (red: high).](figures/ch05-shap-summary.png)

![Dependence of the SHAP value of recency on recency itself, colored by satisfaction.](figures/ch05-shap-dependence.png)

**How to read the summary.** Each row is a feature, each point a customer; the horizontal position is the effect on that customer's log-odds of churn (to the right: the risk increases) and the color is the value of the feature for that customer (red: high). We find again what was programmed. **Recency**: the red points (long absence) are on the right, up to $+1.9$; the blue points (recent purchase) on the left. **Satisfaction**: the dissatisfied customers (blue points) push the risk up by $+0.3$ to $+1.5$, the satisfied customers lower it slightly. **Annual spend**: a high spend protects (down to $-1.1$), a zero or low spend exposes. **Loyalty program**: the members (red) are on the protective side. Finally, **age** shows the **U-shaped** effect: the youngest customers (blue points) have strongly positive contributions, which reach $+2.1$, the central zone is negative, and a few older customers (red points, on the right) are back to positive contributions. An average curve, or a single importance, would not have shown this shape.

**How to read the dependence plot.** For recency, the contribution goes from about $-1$ (very recent purchase) to just under $0$ around 100 days, then climbs steeply after 150 days. Beyond 150 days, the points separate vertically by color: the **dissatisfied** customers (blue) reach $+1.3$ to $+1.9$, the **satisfied** customers (red or purple) stay between $+0.5$ and $+1.3$. This is the interaction spotted in 5.3.3, this time measured on each customer. The vertical stack at 365 days is made of the customers who placed no order during the year.

**Local reading.** Among the 500, let us take the riskiest customer. Their raw output is $2.398$ in log-odds (probability $0.917$), against $-2.993$ for the base value (probability $0.048$). The difference, $5.39$, is shared among the features:

- **recency** (365 days, that is, no order for a year): $+1.78$;
- **satisfaction** (2.4): $+1.21$;
- **age** (24): $+0.77$;
- **annual spend** (\$0): $+0.76$;
- **number of orders** (0): $+0.28$;
- **tenure** (38 months): $+0.22$, and other smaller ones.

Each contribution can be read by a non-specialist: "this customer is flagged because they have bought nothing for a year, they are not very satisfied and they are young".

![Decomposition of the prediction for the riskiest customer of the 500: from the base value through the 7 largest contributions and the sum of the others.](figures/ch05-shap-case.png)

### 5.3.7 The pitfalls of interpretation

**SHAP is not causality.** SHAP values describe how the *model* uses the features. They do not say what would happen if we *intervened* on a feature. The fact that satisfaction has a strong contribution does not say that raising satisfaction will reduce churn; that is a matter of causal inference (volume II, chapter 7, optional).

**Correlated features blur the reading.** As in 5.3.2, when two features carry the same information, SHAP shares it between them in a way that depends on the model. Reading "feature A weighs twice as much as B" makes sense only if A and B are more or less independent.

**An explanation can be wrong without the model being wrong.** Explanations depend on assumptions (the background distribution used to "remove" the features, the number of perturbations for LIME…). Two tools can give two different stories for the same prediction; you need to know it.

**But interpretability also helps to flush out mistakes.** Remember the trap of chapter 1: the column `orders_after_target`, which contains the orders of the *following* three months, that is, the future. Let us train the same kind of model with this column left among the features. The AUC on the test set goes up from 0.902 to **0.933**, which is tempting. But SHAP gives the model away at once: the top feature is `orders_after_target` (mean importance 1.394), far ahead of age (0.531) and annual spend (0.452). A forecasting model whose most important feature is a piece of information from the future is a model that cheats. **Always look at the features your model considers most important: if one of them is suspicious, you probably have a data leak.**

> ✅ **Key takeaways**
> - Distinguish **global** from **local** explanations, and remember what is being explained: the **model**, not the world.
> - **Permutation importance** measures the loss of performance without a feature; it is misled by correlated features.
> - **PDP** and **ICE** show *how* a feature acts; the ICE curves reveal the interactions that the PDP averages out.
> - **LIME** fits a local linear model: readable, but **unstable** (it varies with the seed).
> - **Shapley values** share out the prediction in a unique way (efficiency, symmetry, null player, additivity); **TreeSHAP** computes them exactly for trees. Their sum gives back the prediction.
> - Use interpretability as a **diagnostic tool**: it flushes out data leaks.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 and 5.7, exercises 5.9 and 5.10.

```python hide
plt.figure(figsize=(8, 5)); shap.summary_plot(sv, Zs, max_display=10, show=False, plot_size=None)
plt.gca().set_xlabel("SHAP value (effect on the log-odds of churn)"); cb = plt.gcf().axes[-1]; cb.set_ylabel("value of the feature"); cb.set_yticklabels(["low", "high"])
plt.tight_layout(); plt.savefig("figures/ch05-shap-summary.png", dpi=200, bbox_inches="tight"); plt.close()
plt.figure(figsize=(7, 4.6)); shap.dependence_plot("recency_days", sv, Zs, interaction_index="average_satisfaction", show=False)
plt.gca().set_ylabel("SHAP value of recency_days"); plt.gca().set_xlabel("days since the last order")
plt.tight_layout(); plt.savefig("figures/ch05-shap-dependence.png", dpi=200, bbox_inches="tight"); plt.close()
i0 = int(np.argmax(sv.sum(axis=1)))
top7 = np.argsort(-np.abs(sv[i0]))[:7]
labels = [f"{Zs.columns[j]} = {Zs.iloc[i0, j]:g}" for j in top7] + [f"{len(Zs.columns) - 7} other features"]
vals = [float(sv[i0, j]) for j in top7]; vals.append(float(sv[i0].sum() - sum(vals)))
fig, ax = plt.subplots(figsize=(8.2, 4.6)); start = base
for k, v in enumerate(vals):
    ax.barh(k, v, left=start, color="#e34948" if v > 0 else "#2a78d6", height=0.65)
    ax.text(max(start, start + v) + 0.06, k, f"{v:+.2f}", va="center", fontsize=9, color="#52514e", bbox=dict(facecolor="white", edgecolor="none", pad=1)); start += v
ax.set_yticks(range(len(vals))); ax.set_yticklabels(labels); ax.set_ylim(len(vals) - 0.2, -1.1); ax.set_xlim(base - 0.4, start + 0.9)
ax.axvline(base, color="#898781", ls=":", lw=1); ax.axvline(start, color="#898781", ls="--", lw=1)
ax.text(base + 0.06, len(vals) - 0.4, f"base value {base:.2f}", ha="left", fontsize=9, color="#898781"); ax.text(start - 0.06, -0.7, f"model output {start:.2f}", ha="right", fontsize=9, color="#898781")
ax.set_xlabel("log-odds of churn: from the base value to the model output"); ax.grid(axis="y", visible=False)
plt.tight_layout(); plt.savefig("figures/ch05-shap-case.png", dpi=200, bbox_inches="tight"); plt.close()
print("riskiest customer (index", i0, "): raw output", round(float(margin[i0]), 3), "= probability", round(float(1 / (1 + np.exp(-margin[i0]))), 3), "| base", round(base, 3), "-> base probability", round(float(1 / (1 + np.exp(-base))), 3))
print([ (Zs.columns[j], round(float(sv[i0, j]), 3), float(Zs.iloc[i0, j])) for j in np.argsort(-np.abs(sv[i0]))[:6]])
# --- the data leak is obvious in SHAP
Xf = X.copy(); Xf["orders_after_target"] = c["orders_after_target"]
Xf = Xf.loc[Xtr.index.union(Xte.index)].fillna(med)
mf = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, random_state=0, verbose=-1, n_jobs=1).fit(Xf.loc[Xtr.index], ytr)
svf = shap.TreeExplainer(mf).shap_values(Xf.loc[Xte.index].iloc[:500]); svf = svf[1] if isinstance(svf, list) else svf
mf_ = pd.Series(np.abs(svf).mean(axis=0), index=Xf.columns).sort_values(ascending=False)
print("with the leaking column: AUC", round(M.roc_auc_score(yte, mf.predict_proba(Xf.loc[Xte.index])[:, 1]), 4), "| top 3 SHAP features:", [(k, round(float(x), 3)) for k, x in mf_.head(3).items()])
```
<!--output-->
```text
riskiest customer (index 1 ): raw output 2.398 = probability 0.917 | base -2.993 -> base probability 0.048
[('recency_days', 1.779, 365.0), ('average_satisfaction', 1.207, 2.4), ('age', 0.771, 24.0), ('spend_12m', 0.756, 0.0), ('orders_12m', 0.283, 0.0), ('tenure_months', 0.216, 38.0)]
with the leaking column: AUC 0.9325 | top 3 SHAP features: [('orders_after_target', 1.394), ('age', 0.531), ('spend_12m', 0.452)]
```
