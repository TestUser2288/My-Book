## 2.2 Decision trees

> 💡 **Intuition.** A decision tree is the **questionnaire** an experienced adviser would go through: "Did the customer last order more than 140 days ago? If so, are they satisfied? If not, nothing to fear." Each question cuts the set of customers into two more homogeneous groups, and we start again in each group. The tree **learns by itself** which questions to ask, in what order, and with which thresholds.

Trees have three qualities that explain their success: they are **readable** (you can draw the tree and tell its story), they need **neither scaling nor imputation** to work, and above all they write **nonlinear rules**: thresholds, interactions, effects that change direction from one zone to another. Their flaw, as we will see, is **instability**. This is the flaw that forests (section 2.3) and boosting (section 2.4) will fix.

### 2.2.1 A tiny tree, entirely by hand

Here are ten customers, described by their recency (days since the last order), their satisfaction (from 1 to 5) and whether they left within 90 days.

| Customer | Recency | Satisfaction | Left |
|---|---|---|---|
| 1 | 15 | 4.5 | 0 |
| 2 | 30 | 3.0 | 0 |
| 3 | 45 | 4.0 | 0 |
| 4 | 70 | 4.1 | 0 |
| 5 | 95 | 3.1 | 0 |
| 6 | 120 | 4.4 | 0 |
| 7 | 160 | 3.0 | 1 |
| 8 | 200 | 4.3 | 0 |
| 9 | 260 | 2.9 | 1 |
| 10 | 320 | 3.8 | 1 |

Three customers out of ten left. We are looking for **the best first question**, of the form "is feature $j$ less than or equal to threshold $s$?". To compare it with others, we need a measure of how **homogeneous** a group is.

### 2.2.2 Measuring impurity

In a group where a proportion $p$ of the customers left, we want a measure that is 0 when the group is **pure** ($p=0$ or $p=1$) and largest when it is most mixed ($p=\frac12$). The three usual measures, for two classes, are:

| Measure | Formula | Maximum value (at $p=\frac12$) |
|---|---|---|
| **Gini** impurity | $G=1-p^2-(1-p)^2=2p(1-p)$ | 0.5 |
| **Entropy** (in bits) | $H=-p\log_2p-(1-p)\log_2(1-p)$ | 1 |
| Error rate | $E=\min(p,1-p)$ | 0.5 |

Gini impurity is the one `scikit-learn` uses by default. It can be read as follows: it is the probability of being wrong if we give a customer a label drawn at random from the group. Entropy measures the information (in bits) that is missing to know the outcome. In practice, Gini and entropy almost always give very similar trees; the error rate is too "flat" to guide the construction.

```python hide
p = np.linspace(0.001, 0.999, 400)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(p, 2 * p * (1 - p), color=BLUE, lw=2.2); ax.plot(p, -(p * np.log2(p) + (1 - p) * np.log2(1 - p)) / 2, color=ORANGE, lw=2.2)
ax.plot(p, np.minimum(p, 1 - p), color="#898781", lw=1.8, ls="--")
ax.plot([], [], color=BLUE, lw=2.2, label="Gini"); ax.plot([], [], color=ORANGE, lw=2.2, label="entropy ÷ 2"); ax.plot([], [], color="#898781", lw=1.8, ls="--", label="error rate")
ax.legend(frameon=False, loc="lower center", fontsize=9.5)
ax.set_xlabel("proportion $p$ of customers in the group who left"); ax.set_ylabel("impurity")
ax.set_title("Three impurity measures for a two-class group")
style.save(fig, "ch02-impurities.png")
```
<!--output-->
```text
figure: ch02-impurities.png
```

![Impurity of a group as a function of the proportion of customers who left. Gini and entropy (divided by two to fit the scale) have the same bell-like shape; the error rate is a pointed tent.](figures/ch02-impurities.png)

For our group of ten customers ($p=0.3$), the Gini impurity is $1-0.3^2-0.7^2=1-0.09-0.49=0.42$ and the entropy $-0.3\log_20.3-0.7\log_20.7\approx0.881$ bits.

### 2.2.3 The best split: one by one

A question "recency $\le s$?" cuts the customers into a left group (of size $n_L$) and a right group ($n_R$). Its quality is the **decrease in impurity**:

$$\text{gain}(s)=G(\text{parent})-\frac{n_L}{n}\,G(\text{left})-\frac{n_R}{n}\,G(\text{right}).$$

It is enough to try, as candidate thresholds, the **midpoints** between two consecutive values of the sorted feature (the groups are the same whatever the exact threshold chosen in the interval). Let us do it by hand for the threshold $s=140$ (between 120 and 160):

- left group: customers 1 to 6, all of whom stayed ($p=0$): $G=0$;
- right group: customers 7 to 10, three of whom left ($p=\frac34$): $G=1-\frac9{16}-\frac1{16}=0.375$;
- impurity after the split: $\frac6{10}\times0+\frac4{10}\times0.375=0.15$; gain $=0.42-0.15=0.27$.

```python hide
ex = pd.DataFrame({"recency": [15, 30, 45, 70, 95, 120, 160, 200, 260, 320],
                   "satisfaction": [4.5, 3.0, 4.0, 4.1, 3.1, 4.4, 3.0, 4.3, 2.9, 3.8],
                   "left": [0, 0, 0, 0, 0, 0, 1, 0, 1, 1]})
gini = lambda yv: 1 - ((yv == 1).mean()) ** 2 - ((yv == 0).mean()) ** 2 if len(yv) else 0.0
def threshold_table(var):
    v = np.sort(ex[var].unique()); rows = []
    for s in (v[:-1] + v[1:]) / 2:
        g, d = ex[ex[var] <= s], ex[ex[var] > s]
        imp = (len(g) * gini(g["left"]) + len(d) * gini(d["left"])) / len(ex)
        rows.append({"threshold": s, "left (n, churned)": f"{len(g)}, {int(g['left'].sum())}", "right (n, churned)": f"{len(d)}, {int(d['left'].sum())}",
                     "impurity after": imp, "gain": gini(ex["left"]) - imp})
    return pd.DataFrame(rows)
t_rec, t_sat = threshold_table("recency"), threshold_table("satisfaction")
NUM("gini_root", gini(ex["left"]))
NUM("gain_rec_max", t_rec["gain"].max()); NUM("threshold_rec", t_rec.loc[t_rec["gain"].idxmax(), "threshold"])
NUM("gain_sat_max", t_sat["gain"].max()); NUM("threshold_sat", t_sat.loc[t_sat["gain"].idxmax(), "threshold"])
H = lambda q: -q * np.log2(q) - (1 - q) * np.log2(1 - q)
NUM("entropy_root", H(0.3))
```
<!--output-->
```text
NUM gini_root 0.4200000000000001
NUM gain_rec_max 0.27000000000000013
NUM threshold_rec 140.0
NUM gain_sat_max 0.1800000000000001
NUM threshold_sat 3.9
NUM entropy_root 0.8812908992306927
```

```python hide-code
print(t_rec.round(4).to_string(index=False))
```
<!--output-->
```text
 threshold left (n, churned) right (n, churned)  impurity after   gain
      22.5              1, 0               9, 3          0.4000 0.0200
      37.5              2, 0               8, 3          0.3750 0.0450
      57.5              3, 0               7, 3          0.3429 0.0771
      82.5              4, 0               6, 3          0.3000 0.1200
     107.5              5, 0               5, 3          0.2400 0.1800
     140.0              6, 0               4, 3          0.1500 0.2700
     180.0              7, 1               3, 2          0.3048 0.1152
     230.0              8, 1               2, 2          0.1750 0.2450
     290.0              9, 2               1, 1          0.3111 0.1089
```

The table repeats this calculation for every recency threshold ("churned" counts the customers who left). The best is indeed $s=140$, with a gain of 0.27. The best satisfaction threshold gives only 0.180: so the first question is "**recency ≤ 140 days?**". On the left, the group is pure: we stop, and the prediction is "stays". On the right, four customers remain (7, 8, 9, 10), one of whom stayed (number 8, very satisfied: 4.3); we start again with satisfaction: the threshold $s=4.05$ separates customers 7, 9 and 10 (satisfaction $\le4.05$, all gone) from customer 8 (stayed). Both leaves are pure: the tree is finished.

```python hide
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor, export_text, plot_tree
small = DecisionTreeClassifier(max_depth=2, random_state=0).fit(ex[["recency", "satisfaction"]], ex["left"])
NUM("n_leaves_small", small.get_n_leaves())
NUM("tree_threshold_1", small.tree_.threshold[0]); NUM("tree_threshold_2", small.tree_.threshold[small.tree_.children_right[0]])
NUM("acc_small", small.score(ex[["recency", "satisfaction"]], ex["left"]))
fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.3), gridspec_kw={"width_ratios": [1, 1.25]})
ax = axs[0]
ax.scatter(ex.loc[ex.left == 0, "recency"], ex.loc[ex.left == 0, "satisfaction"], s=55, color=BLUE, label="stayed")
ax.scatter(ex.loc[ex.left == 1, "recency"], ex.loc[ex.left == 1, "satisfaction"], s=55, color=ORANGE, label="left")
for i, r in ex.iterrows(): ax.annotate(str(i + 1), (r.recency, r.satisfaction), (4, 5), textcoords="offset points", fontsize=8.5, color="#52514e")
ax.axvline(140, color="#52514e", lw=1.4); ax.plot([140, 340], [4.05, 4.05], color="#52514e", lw=1.4)
ax.set_xlim(0, 340); ax.set_ylim(2.6, 4.8); ax.set_xlabel("recency (days)"); ax.set_ylabel("satisfaction")
ax.set_title("The tree's two questions", fontsize=10.5); ax.legend(frameon=False, loc="lower left", fontsize=8.5)
boxes = plot_tree(small, feature_names=["recency", "satisfaction"], class_names=["stayed", "left"], filled=True, rounded=True, impurity=True, fontsize=8, ax=axs[1], precision=2)
for node in boxes:                                                 # same colors as the dots on the left
    if node.get_bbox_patch() is not None and "class" in node.get_text(): node.get_bbox_patch().set_facecolor("#f4b18f" if "class = left" in node.get_text() else "#a9c9f0")
axs[1].set_title("The learned tree", fontsize=10.5)
style.save(fig, "ch02-tree-by-hand.png")
```
<!--output-->
```text
NUM n_leaves_small 3
NUM tree_threshold_1 140.0
NUM tree_threshold_2 4.050000071525574
NUM acc_small 1.0
figure: ch02-tree-by-hand.png
```

![Left: the ten customers in the (recency, satisfaction) plane and the tree's two splits. Right: the tree learned by scikit-learn, which finds exactly the thresholds of the calculation by hand.](figures/ch02-tree-by-hand.png)

`scikit-learn` finds exactly the same result: first split at 140 days, second at 4.05, 3 pure leaves. The tree can be read as two rules: "**if recency exceeds 140 days *and* satisfaction is below 4.05, then the customer leaves**; otherwise they stay". Notice that this rule is an **interaction**: neither recency alone nor satisfaction alone is enough to predict. A linear score could not have written it.

> 📐 **The algorithm, spelled out (CART).** To build a tree from a set of examples: (1) for **each feature** and **each candidate threshold**, compute the impurity gain; (2) keep the split with the **largest gain**; (3) start again **separately** in each of the two groups; (4) stop when a stopping criterion is met (pure group, maximum depth, too few customers). This is a **greedy** algorithm: it chooses the best split *now*, without asking whether a less good split today would allow better splits tomorrow. So it does not necessarily find **the** best tree, but it finds a good one very quickly: by sorting each feature once, evaluating all the thresholds of a feature costs on the order of $n\log n$.
>
> The **prediction** of a leaf is the majority class (or the proportion of customers who left, used as a probability) of the training examples that fall into it. Categorical features are handled with questions such as "is the level in this set?" or, in `scikit-learn`, after encoding as dummies; missing values are handled natively by recent versions.

### 2.2.4 Regression trees

To predict a **quantity** (spend over the next six months, for example), the prediction of a leaf is the **mean** of the values of its examples, and the split criterion is the **reduction in the sum of squared deviations** (deviations from the group mean). A tiny example: six customers, $x$ = number of orders and $y$ = spend (in \$).

| $x$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| $y$ | 10 | 14 | 12 | 40 | 44 | 42 |

The overall mean is 27, and the sum of squared deviations is $(10-27)^2+(14-27)^2+\dots=1{,}366$. The split "$x\le3$" gives two leaves: on the left the mean is 12 (deviations −2, +2, 0: sum of squares 8), on the right the mean is 42 (deviations −2, +2, 0: sum of squares 8). After the split, the sum of squares falls from 1,366 to 16: the model predicts 12 for the small buyers and 42 for the big ones. It is a **step function**.

```python hide
xr = np.arange(1, 7).reshape(-1, 1); yr = np.array([10, 14, 12, 40, 44, 42.0])
reg = DecisionTreeRegressor(max_depth=1).fit(xr, yr)
NUM("sse_total", ((yr - yr.mean()) ** 2).sum()); NUM("sse_after", ((yr[:3] - 12) ** 2).sum() + ((yr[3:] - 42) ** 2).sum())
NUM("threshold_reg", reg.tree_.threshold[0]); NUM("value_left", reg.tree_.value[1][0][0]); NUM("value_right", reg.tree_.value[2][0][0])
```
<!--output-->
```text
NUM sse_total 1366.0
NUM sse_after 16.0
NUM threshold_reg 3.5
NUM value_left 12.0
NUM value_right 42.0
```

### 2.2.5 How far should the tree grow?

A tree left to grow without limit ends up isolating **each customer** in its own leaf: the training error drops to zero, but the tree has learned the noise. This is the purest example of **overfitting** (Volume III, section 1.3). We control complexity with **hyperparameters**: the maximum depth, the minimum number of customers per leaf, or the maximum number of leaves.

Let us see it on churn: for increasing depths, we measure the AUC on the training set and, by five-fold cross-validation **inside** the training set, on customers the tree has not seen.

```python hide
from sklearn.model_selection import cross_val_score
cv5 = StratifiedKFold(5, shuffle=True, random_state=0)
depths = list(range(1, 15))
res = []
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, min_samples_leaf=5, random_state=0)
    auc_tr = roc_auc_score(ytr, m.fit(Xtr_o, ytr).predict_proba(Xtr_o)[:, 1])
    auc_cv = cross_val_score(m, Xtr_o, ytr, cv=cv5, scoring="roc_auc").mean()
    res.append((d, auc_tr, auc_cv))
res = pd.DataFrame(res, columns=["depth", "training AUC", "validation AUC"])
d_opt = int(res.loc[res["validation AUC"].idxmax(), "depth"])
tree_opt = DecisionTreeClassifier(max_depth=d_opt, min_samples_leaf=5, random_state=0).fit(Xtr_o, ytr)
NUM("depth_opt", d_opt); NUM("auc_cv_depth_opt", res["validation AUC"].max()); NUM("auc_test_tree", roc_auc_score(yte, tree_opt.predict_proba(Xte_o)[:, 1]))
NUM("auc_tr_depth14", res["training AUC"].iloc[-1]); NUM("auc_cv_depth14", res["validation AUC"].iloc[-1]); NUM("auc_cv_depth2", res["validation AUC"].iloc[1])
fig, ax = plt.subplots(figsize=(7.0, 3.9))
ax.plot(res["depth"], res["training AUC"], color=ORANGE, lw=2.2, marker="o", ms=4); ax.plot(res["depth"], res["validation AUC"], color=BLUE, lw=2.2, marker="o", ms=4)
ax.axvline(d_opt, color="#c3c2b7", lw=1.2, ls="--")
ax.text(1.2, 0.975 * res["training AUC"].max(), "training", color=ORANGE, fontsize=9.5); ax.text(7.2, res["validation AUC"].max() - 0.025, "cross-validation", color=BLUE, fontsize=9.5)
ax.set_xlabel("maximum depth of the tree"); ax.set_ylabel("AUC"); ax.set_title("A tree that is too deep learns the noise")
style.save(fig, "ch02-tree-depth.png")
```
<!--output-->
```text
NUM depth_opt 5
NUM auc_cv_depth_opt 0.8630064145279306
NUM auc_test_tree 0.8846884990131328
NUM auc_tr_depth14 0.9805622222422211
NUM auc_cv_depth14 0.74853717914358
NUM auc_cv_depth2 0.7926417257087721
figure: ch02-tree-depth.png
```

![AUC of a decision tree by maximum depth: on the training set it keeps rising, in cross-validation it reaches a peak and then goes back down.](figures/ch02-tree-depth.png)

The training curve (orange) keeps rising, up to 0.981 at a depth of 14. The validation curve (blue) rises up to a depth of **5** (AUC 0.863), then **goes back down**: beyond that, the tree memorizes. This is the classic signature of the bias-variance tradeoff. A tree that is too short (depth 2) is too simple (AUC 0.793 in validation); a tree that is too deep (14) has too much freedom (0.749). On the test set, the tree of depth 5 gets an AUC of **0.885**, against 0.866 for logistic regression.

```python
from sklearn.tree import DecisionTreeClassifier

tree = DecisionTreeClassifier(max_depth=d_opt, min_samples_leaf=5, random_state=0)
tree.fit(Xtr_o, ytr)
print(round(roc_auc_score(yte, tree.predict_proba(Xte_o)[:, 1]), 4))
```
<!--output-->
```text
0.8847
```

(Here, `Xtr_o` is the training table with its categories turned into dummies, and `d_opt` the depth chosen by cross-validation.)

**Another way to limit it: pruning.** Rather than forbidding the tree to grow, we let it grow and then **cut the branches** that contribute too little. **Cost-complexity** pruning minimizes
$$R_\alpha(T)=R(T)+\alpha\,|T|,$$
where $R(T)$ is the error of the tree $T$ on the training set, $|T|$ its number of leaves and $\alpha\ge0$ the price of one more leaf. For $\alpha=0$, we keep everything; as $\alpha$ increases, we first remove the branch whose removal costs the least per leaf removed, and so on up to the root. We get a **sequence of nested trees**, and cross-validation chooses $\alpha$.

```python hide
base = DecisionTreeClassifier(min_samples_leaf=5, random_state=0)
alphas = np.unique(np.round(base.cost_complexity_pruning_path(Xtr_o, ytr).ccp_alphas, 7))
alphas = alphas[np.linspace(0, len(alphas) - 1, 30).astype(int)] if len(alphas) > 30 else alphas
alphas = alphas[alphas < 0.01]
rows = []
for a in alphas:
    m = DecisionTreeClassifier(min_samples_leaf=5, ccp_alpha=a, random_state=0)
    rows.append((a, cross_val_score(m, Xtr_o, ytr, cv=cv5, scoring="roc_auc").mean(), m.fit(Xtr_o, ytr).get_n_leaves()))
prun = pd.DataFrame(rows, columns=["alpha", "validation AUC", "leaves"])
a_opt = prun.loc[prun["validation AUC"].idxmax()]
pruned_tree = DecisionTreeClassifier(min_samples_leaf=5, ccp_alpha=a_opt["alpha"], random_state=0).fit(Xtr_o, ytr)
NUM("alpha_opt", a_opt["alpha"]); NUM("leaves_opt", a_opt["leaves"]); NUM("auc_cv_pruned", a_opt["validation AUC"])
NUM("leaves_full", DecisionTreeClassifier(min_samples_leaf=5, random_state=0).fit(Xtr_o, ytr).get_n_leaves())
NUM("auc_test_pruned", roc_auc_score(yte, pruned_tree.predict_proba(Xte_o)[:, 1]))
fig, ax = plt.subplots(figsize=(7.0, 3.9)); ax2 = ax.twinx()
ax.plot(prun["alpha"].clip(lower=1e-6), prun["validation AUC"], color=BLUE, lw=2.2, marker="o", ms=4); ax2.plot(prun["alpha"].clip(lower=1e-6), prun["leaves"], color="#898781", lw=1.6, ls="--")
ax.set_xscale("log"); ax.set_xlabel("price of a leaf  α  (log scale)"); ax.set_ylabel("cross-validated AUC", color=BLUE); ax2.set_ylabel("number of leaves", color="#898781"); ax2.grid(False)
ax.axvline(max(a_opt["alpha"], 1e-6), color=ORANGE, lw=1.2, ls=":"); ax.set_title("Pruning: a compromise between performance and number of leaves")
style.save(fig, "ch02-tree-pruning.png")
```
<!--output-->
```text
NUM alpha_opt 0.0006474
NUM leaves_opt 20.0
NUM auc_cv_pruned 0.8612553979642195
NUM leaves_full 458
NUM auc_test_pruned 0.8728414869229727
figure: ch02-tree-pruning.png
```

![Cost-complexity pruning: the cross-validated AUC (blue curve, left axis) against the price α of a leaf, and the number of leaves of the tree (gray dashes, right axis). The maximum (orange dotted line) corresponds to a small tree of about twenty leaves; a full tree of 458 leaves generalizes less well.](figures/ch02-tree-pruning.png)

Here, pruning selects $\alpha\approx0.0006$: a tree of 20 leaves (instead of 458 for the full tree), with a validation AUC of 0.861 and a test AUC of 0.873. The two methods (limiting the depth, pruning) lead to comparable trees: let us remember that **the complexity of a tree is a setting to be chosen by validation**, never to be left at its maximum.

### 2.2.6 What trees can write: nonlinear effects and interactions

On the churn data, logistic regression reaches 0.866 and the tree of depth 5 reaches 0.885: a **single** tree already does a little better than the linear model. Where does the gap come from? Not from one great discovery, but from **several small shapes** that the linear score cannot write. Let us look at the two most telling ones.

**An effect that saturates: the number of orders.** A linear score gives a feature an effect that always goes **in the same direction and at the same pace**: each additional order subtracts the same amount of log-odds, whether we go from 0 to 1 order or from 11 to 12. But the risk of churn does not behave that way: it is very high for customers who **ordered nothing** in twelve months, it drops from the first orders on, then **levels off**: beyond half a dozen orders, one more changes nothing.

```python hide
from sklearn.preprocessing import StandardScaler
n_tr, n_te = Xtr[["orders_12m"]], Xte[["orders_12m"]]
lr_nb = make_pipeline(StandardScaler(), LogisticRegression()).fit(n_tr, ytr)
tr_nb = DecisionTreeClassifier(max_depth=3, min_samples_leaf=100, random_state=0).fit(n_tr, ytr)
NUM("auc_lr_nb", roc_auc_score(yte, lr_nb.predict_proba(n_te)[:, 1])); NUM("auc_tree_nb", roc_auc_score(yte, tr_nb.predict_proba(n_te)[:, 1]))
obs_nb = ytr.groupby(np.minimum(Xtr["orders_12m"], 14)).agg(["mean", "size"])
NUM("rate_0_orders", obs_nb.loc[0, "mean"]); NUM("rate_1_2_orders", ytr[Xtr["orders_12m"].between(1, 2)].mean()); NUM("rate_6plus_orders", ytr[Xtr["orders_12m"] >= 6].mean())
pair2 = ["age", "orders_12m"]
lr2 = make_pipeline(StandardScaler(), LogisticRegression()).fit(Xtr[pair2], ytr)
tr2 = DecisionTreeClassifier(max_depth=5, min_samples_leaf=80, random_state=0).fit(Xtr[pair2], ytr)
NUM("auc_lr_2feat", roc_auc_score(yte, lr2.predict_proba(Xte[pair2])[:, 1])); NUM("auc_tree_2feat", roc_auc_score(yte, tr2.predict_proba(Xte[pair2])[:, 1]))
g_nb = pd.DataFrame({"orders_12m": np.linspace(0, 14, 200)})
g1, g2 = np.meshgrid(np.linspace(18, 78, 200), np.linspace(0, 20, 200)); Gm = pd.DataFrame({"age": g1.ravel(), "orders_12m": g2.ravel()})
fig, axs = plt.subplots(1, 3, figsize=(12.6, 4.0), gridspec_kw={"width_ratios": [1.2, 1, 1]})
ax = axs[0]
ax.scatter(obs_nb.index, obs_nb["mean"], s=obs_nb["size"] / 12, color="#898781", alpha=0.85, label="observed rate (dot size = number of customers)")
ax.plot(g_nb["orders_12m"], lr_nb.predict_proba(g_nb)[:, 1], color=ORANGE, lw=2.2, label="logistic regression")
ax.plot(g_nb["orders_12m"], tr_nb.predict_proba(g_nb)[:, 1], color=BLUE, lw=2.2, drawstyle="steps-mid", label="tree (depth 3)")
ax.set_xlabel("number of orders (12 months; 14 = 14 or more)"); ax.set_ylabel("probability of churn"); ax.set_ylim(-0.02, 0.56); ax.set_title("An effect that saturates", fontsize=10.5); ax.legend(frameon=False, fontsize=8, loc="upper right")
for ax, mod, title in ((axs[1], lr2, "Logistic: slanted bands"), (axs[2], tr2, "Tree: rectangles")):
    Z = mod.predict_proba(Gm)[:, 1].reshape(g1.shape)
    im = ax.contourf(g1, g2, Z, levels=np.linspace(0, 0.8, 9), cmap=style.SEQ, extend="max", alpha=0.95); ax.set_title(title, fontsize=9.5); ax.set_xlabel("age")
axs[1].set_ylabel("orders (12 months)"); axs[2].set_yticklabels([]); fig.colorbar(im, ax=axs[1:], label="predicted probability of churn", shrink=0.85)
style.save(fig, "ch02-regions-linear-tree.png")
```
<!--output-->
```text
NUM auc_lr_nb 0.7658191182389462
NUM auc_tree_nb 0.7621433485699866
NUM rate_0_orders 0.4182572614107884
NUM rate_1_2_orders 0.14889402443050512
NUM rate_6plus_orders 0.023287671232876714
NUM auc_lr_2feat 0.8141760740643181
NUM auc_tree_2feat 0.8310817593959616
figure: ch02-regions-linear-tree.png
```

![Left: the observed churn rate by number of orders (gray dots), the prediction of a logistic regression (a smooth curve that has no plateau) and that of a tree (a staircase that follows the jump at 0 orders and the plateau). Center and right: predicted probability of churn as a function of age and number of orders, by a logistic regression (slanted bands) and by a tree (rectangles).](figures/ch02-regions-linear-tree.png)

The observed churn rate is 42% for customers with no order, 15% for those with one or two, 2% from six on. With this single feature, logistic regression reaches a test AUC of 0.766 and the tree of depth 3 reaches 0.762: the difference is small, but the tree draws what the data show (a jump, then a plateau), while the logistic curve keeps going down. With **two** features (the number of orders and age), the maps on the right show the difference in **form**: logistic regression can only draw slanted bands, while the tree cuts out rectangles, and in particular isolates the horizontal band of customers with no order. The AUC rises to 0.814 for the former and to 0.831 for the latter.

**An interaction: two conditions at once.** Recency and satisfaction illustrate the other limit. Let us look at the observed churn rate according to whether recency exceeds 150 days and whether satisfaction is below 3.2 (leaving aside the customers whose satisfaction is missing), then compare it with what an **additive** (logistic) model on these two features predicts.

```python hide
tr_obs = Xtr["average_satisfaction"].notna()
Z2 = Xtr.loc[tr_obs, ["recency_days", "average_satisfaction"]]; y2 = ytr[tr_obs]
add = make_pipeline(StandardScaler(), LogisticRegression()).fit(Z2, y2)
quad = pd.DataFrame({"recency": np.where(Z2["recency_days"] > 150, "> 150 days", "≤ 150 days"), "satisfaction": np.where(Z2["average_satisfaction"] < 3.2, "< 3.2", "≥ 3.2"),
                     "observed": y2.to_numpy(), "additive": add.predict_proba(Z2)[:, 1]})
qt = quad.groupby(["recency", "satisfaction"]).agg(customers=("observed", "size"), observed=("observed", "mean"), additive=("additive", "mean")).reset_index()
cell = lambda r, sa: qt[(qt["recency"] == r) & (qt["satisfaction"] == sa)].iloc[0]
corner, base, rec, sat = cell("> 150 days", "< 3.2"), cell("≤ 150 days", "≥ 3.2"), cell("> 150 days", "≥ 3.2"), cell("≤ 150 days", "< 3.2")
NUM("n_corner", corner["customers"]); NUM("rate_corner", corner["observed"]); NUM("pred_corner", corner["additive"]); NUM("rate_base", base["observed"])
NUM("rate_rec_alone", rec["observed"]); NUM("rate_sat_alone", sat["observed"]); NUM("ratio_corner_base", corner["observed"] / base["observed"])
NUM("pred_rec", rec["additive"]); NUM("pred_sat", sat["additive"])
```
<!--output-->
```text
NUM n_corner 562
NUM rate_corner 0.7170818505338078
NUM pred_corner 0.5070527087854765
NUM rate_base 0.06423895253682488
NUM rate_rec_alone 0.21703703703703703
NUM rate_sat_alone 0.1213546566321731
NUM ratio_corner_base 11.16272638665367
NUM pred_rec 0.2913260805366343
NUM pred_sat 0.15877893799724202
```

```python hide-code
print(qt.round(3).to_string(index=False))
```
<!--output-->
```text
   recency satisfaction  customers  observed  additive
> 150 days        < 3.2        562     0.717     0.507
> 150 days        ≥ 3.2       1350     0.217     0.291
≤ 150 days        < 3.2       1063     0.121     0.159
≤ 150 days        ≥ 3.2       4888     0.064     0.060
```

In the corner "recency > 150 days *and* satisfaction < 3.2" (562 training customers), the observed churn rate is **72%**. For customers who meet neither condition, it is 6%; each condition **alone** raises it to 12% (low satisfaction) or 22% (high recency); the two **together** multiply it by 11. But an additive model can only **add** the two effects (on the log-odds scale): it predicts 51% for the corner, twenty points below reality, and overestimates the two neighboring cells (29% and 16% predicted, against 22% and 12% observed). A tree writes this with two questions.

> 💡 **The programmed truth.** These data are simulated: we can therefore reveal what produces them. The risk of churn does contain a sharp rise when recency exceeds **150 days** *and* satisfaction is below **3.2** (an interaction term), an effect of the number of orders that **saturates** at six, extra risk for long-standing customers with no order at all, and other interactions (three support tickets and many returns; many purchases on promotion without the loyalty program). The linear model captures the regular part; trees also capture these irregular shapes, and the sum of these small gains explains the overall gap between 0.866 and 0.885.

### 2.2.7 The weak point: instability

If trees are so convenient, why not stop here? Because a tree is **unstable**: a small change in the data can completely change the first question, and therefore everything that follows. Since the algorithm is greedy, a split almost as good as the best one, but on another feature, changes the whole rest of the tree.

Let us measure it on a modest dataset: we draw 30 subsamples of **2,000 customers** from the training set, fit a tree of depth 4 on each one and look at **which feature opens the tree**. (With the full 9,000 customers, the first feature would almost always be the same; it is the **threshold** and the **rest** that move, as we will see below.)

```python hide
rng = np.random.default_rng(3)
roots, preds = [], []
for b in range(30):
    idx = rng.choice(len(Xtr_o), 2000, replace=False)
    m = DecisionTreeClassifier(max_depth=4, min_samples_leaf=20, random_state=0).fit(Xtr_o.iloc[idx], ytr.iloc[idx])
    roots.append(Xtr_o.columns[m.tree_.feature[0]]); preds.append(m.predict_proba(Xte_o)[:, 1])
freq = pd.Series(roots).value_counts()
cm_ = np.corrcoef(np.array(preds))
NUM("n_distinct_roots", len(freq)); NUM("freq_top_root", freq.iloc[0]); NUM("name_top_root", freq.index[0]); NUM("freq_root_2", freq.iloc[1]); NUM("name_root_2", freq.index[1])
NUM("corr_trees", cm_[np.triu_indices(30, 1)].mean())
# with the 9,000 customers (bootstrap): same feature, but which threshold?
rng = np.random.default_rng(3); thresholds = []
for b in range(30):
    idx = rng.integers(0, len(Xtr_o), len(Xtr_o))
    m = DecisionTreeClassifier(max_depth=4, min_samples_leaf=20, random_state=0).fit(Xtr_o.iloc[idx], ytr.iloc[idx]); thresholds.append((Xtr_o.columns[m.tree_.feature[0]], m.tree_.threshold[0]))
NUM("threshold_min", min(s for _, s in thresholds)); NUM("threshold_max", max(s for _, s in thresholds)); NUM("n_root_features_9000", len({v for v, _ in thresholds}))
```
<!--output-->
```text
NUM n_distinct_roots 4
NUM freq_top_root 19
NUM name_top_root recency_days
NUM freq_root_2 5
NUM name_root_2 age
NUM corr_trees 0.7790334392154666
NUM threshold_min 155.5
NUM threshold_max 312.5
NUM n_root_features_9000 1
```

Over 30 subsamples of 2,000 customers, 4 different features open the tree: `recency_days` in 19 cases, `age` in 5 cases, and the other features in the remaining cases. And even when the feature is the same, the threshold changes: with the 9,000 customers, a single feature opens all 30 bootstrap trees, but the threshold of the first split goes from 155.5 to 312.5 days. The predictions of two trees fitted on 2,000 customers have an average correlation of only 0.78 on the test set: **each tree tells a different story**. In the terms of chapter 1, a deep tree has low **bias** and high **variance**. And there is a universal remedy for variance: **averaging**. That is the subject of the next section.

> ✅ **Key takeaways.**
> - A tree asks a series of questions "feature ≤ threshold?"; it is built **greedily**, by maximizing at each step the **decrease in impurity** (Gini or entropy in classification, sum of squares in regression).
> - It captures **thresholds and interactions** and requires neither standardization nor a model of the distribution of the data; its rules are readable.
> - Its complexity (depth, minimum leaf size, cost-complexity pruning $R(T)+\alpha|T|$) is a **hyperparameter to tune by cross-validation**.
> - It is **unstable**: high variance, hence forests (2.3) and boosting (2.4).

> 📒 **Practice.** Workbook, chapter 2: application 2.3 (building a tree by hand and then with `scikit-learn`, pruning), exercises 2.4 to 2.6.
