## 6.3 The isolation forest

The methods of the previous section first describe what is **normal** (a center, a covariance, a density), then declare abnormal whatever departs from it. They do unnecessary work: our aim is not to describe normal orders well, but to spot the rare ones that are not normal. The **isolation forest** (Liu, Ting, and Zhou, 2008) tackles the problem the other way round: instead of describing what is normal, it measures **how easily each point can be isolated**.

```python hide
from sklearn.ensemble import IsolationForest

def depth(values, target, rng):
    """Number of random cuts needed to isolate `target`: we cut at random between the min and the max of the current group."""
    d, current = 0, values
    while len(current) > 1:
        cut = rng.uniform(current.min(), current.max())
        current = current[current < cut] if target < cut else current[current >= cut]
        d += 1
    return d

def c_of_n(n):
    """Average length of an unsuccessful search in a binary search tree of n points."""
    return 1.0 if n == 2 else 2 * (np.log(n - 1) + 0.5772156649) - 2 * (n - 1) / n
```

### 6.3.1 The idea: isolate rather than describe

Here are eight values: seven close to one another (2, 3, 3.5, 4, 4.5, 5, 5.5) and one very far away (30). Let us play a game: we draw a **random cut** between the minimum and the maximum, which splits the values into two groups; we keep the group that contains the value under study, we start again, and we count the number of cuts needed to **leave it alone**.

- For the value 30, the first cut isolates it as soon as it falls between 5.5 and 30: this happens with probability $(30-5.5)/(30-2)=\mathbf{87.5\%}$. **One or two cuts** are enough.
- For the value 4, in the middle of the group, it usually takes **five cuts**: it is surrounded by neighbors that have to be pushed aside one by one.

By repeating this game with 5,000 sequences of random cuts, we get the average number of cuts needed to isolate each value:

```python hide-code
values = np.array([2, 3, 3.5, 4, 4.5, 5, 5.5, 30.])
rng_i = np.random.default_rng(0)
depths_by_value = {float(v): [] for v in values}
for _ in range(5000):
    for v in values:
        depths_by_value[float(v)].append(depth(values, v, rng_i))
mean_depth = {v: float(np.mean(p)) for v, p in depths_by_value.items()}
print("value   average cuts to isolate it")
for v, m in mean_depth.items():
    print(f"{v:5.1f}   {m:5.2f}")
print("probability that 30 is isolated by the 1st cut (simulation):", round(float(np.mean(np.array(depths_by_value[30.0]) == 1)), 3), "; exact calculation: 0.875")
```
<!--output-->
```text
value   average cuts to isolate it
  2.0    2.95
  3.0    4.19
  3.5    4.70
  4.0    4.76
  4.5    4.70
  5.0    4.40
  5.5    3.55
 30.0    1.14
probability that 30 is isolated by the 1st cut (simulation): 0.869 ; exact calculation: 0.875
```

The value 30 is isolated in **1.14 cuts** on average, against 4.4 to 4.8 for the central values. **Anomalies are few and different: they are isolated quickly.** That is the whole principle of the method: the average length of the "path" that leads to an observation is a measure of abnormality, without our ever having had to describe what normality is.

> 💡 **Why it works.** Normal points lie in dense regions: it takes many cuts to separate them from their neighbors. An isolated point has empty space around it: almost any cut separates it from the rest.

### 6.3.2 The path length and the anomaly score

This idea extends to several variables: at each step, we choose **a variable at random**, then a **random cut** between the minimum and the maximum of that variable in the current group. We repeat until each point is alone (or until a maximum height is reached). The result is an **isolation tree**; the **path length** $h(x)$ of a point $x$ is the number of cuts that isolate it. A **forest** of many trees, each built on a subsample, gives an average length $E[h(x)]$.

To turn this length into a score that is comparable from one dataset to another, we normalize it. An isolation tree with $n$ points has the same structure as a **binary search tree**, in which the average length of a path is known. It is that of an unsuccessful search, namely

$$c(n)=2H(n-1)-\frac{2(n-1)}{n},\qquad H(i)\approx\ln(i)+0.5772\ \ (\text{Euler's constant}),$$

where $H(i)$ is the $i$-th harmonic number. We then define the **anomaly score**

$$\boxed{\ s(x,n)=2^{-E[h(x)]/c(n)}\ }$$

The score is always between 0 and 1, and reads as follows:

- if $E[h(x)]$ is **very small** (isolated almost immediately), $s\to 1$: strong anomaly;
- if $E[h(x)]=c(n)$ (an average point), $s=2^{-1}=\mathbf{0.5}$: nothing special;
- if $E[h(x)]$ is **large** (deeply buried), $s\to 0$: a very normal point.

```python hide-code
print("n      c(n)")
for n in [2, 8, 16, 64, 256, 1000]:
    print(f"{n:5d}  {c_of_n(n):6.3f}")
print()
print("score for n = 256 (c = %.2f):" % c_of_n(256), {f"E[h] = {Eh:g}": round(float(2 ** (-Eh / c_of_n(256))), 3) for Eh in [2, 4, round(c_of_n(256), 1), 20]})
```
<!--output-->
```text
n      c(n)
    2   1.000
    8   3.296
   16   4.696
   64   7.472
  256  10.245
 1000  12.970

score for n = 256 (c = 10.24): {'E[h] = 2': 0.873, 'E[h] = 4': 0.763, 'E[h] = 10.2': 0.502, 'E[h] = 20': 0.258}
```

For $n=256$ points, $c(256)\approx10.2$: a point isolated in 2 cuts has a score of 0.87, a point isolated in 4 cuts 0.76, an average point 0.50, and a point that takes 20 cuts to isolate 0.26.

> ⚠️ **An approximation, not an identity.** The normalization $c(n)$ is an *analogy* with search trees (this is the argument of the original paper). Our cuts are drawn uniformly between the minimum and the maximum, and not according to the ranks, which slightly changes the structure of the trees. By directly simulating uniform cuts on samples of $n$ normal values, we find an average depth slightly greater than $c(n)$ (7 to 10% more, for $n=8$, 64, and 256). This does not change the **order** of the scores, which is what we use to rank the alerts; only the balance point at 0.5 is slightly shifted.

```python hide
rng_c = np.random.default_rng(1)
comparison = {}
for n in [8, 64, 256]:
    everything = []
    for _ in range(100):
        v = rng_c.normal(size=n)
        everything += [depth(v, x, rng_c) for x in v]
    comparison[n] = (float(np.mean(everything)), c_of_n(n))
print({n: (round(a, 2), round(b, 2), round(100 * (a / b - 1))) for n, (a, b) in comparison.items()})
```
<!--output-->
```text
{8: (3.52, np.float64(3.3), 7), 64: (8.09, np.float64(7.47), 8), 256: (11.28, np.float64(10.24), 10)}
```

### 6.3.3 From the tree to the forest

In practice, the isolation forest builds **$t$ trees** (200 in our trials). Each one is built on a **small subsample** of $\psi$ points drawn at random (256 by default), with a maximum height of $\lceil\log_2\psi\rceil=8$: there is no point in growing the tree deeper, since anomalies are isolated well before that. These choices give it three valuable properties:

- **It computes no distance** and estimates neither a mean nor a covariance: its building cost hardly depends on the size $n$ of the dataset (each tree uses only $\psi$ points), and scoring one point costs $t\log\psi$ operations. It scales to millions of rows.
- **Subsampling protects it from masking and from *swamping***: with few points per tree, anomalies are no longer drowned in dense regions of neighboring normal points, and normal points are no longer mistaken for anomalies because they lie next to them.
- **It is invariant to linear changes of scale** of each variable (the cut is drawn within the range of the variable), but not to nonlinear transformations such as the logarithm: that is why our very skewed variables (amount, distance, account age, time since the last order) are put on a logarithmic scale first (chapter 4, section 4.1).

The choices of $t$ and $\psi$ matter. Here is the average precision (AP) obtained on the test set for different values, averaged over three seeds:

```python hide-code
def mean_ap(n_estimators, max_samples, seeds=(0, 1, 2)):
    return float(np.mean([average_precision_score(y_test, -IsolationForest(n_estimators=n_estimators, max_samples=max_samples, random_state=g).fit(Z_train).score_samples(Z_test)) for g in seeds]))
print("number of trees (psi = 256):", {t_: round(mean_ap(t_, 256), 3) for t_ in [10, 50, 200]})
print("size of the subsample psi (100 trees):", {p_: round(mean_ap(100, p_), 3) for p_ in [32, 64, 256, 1024, 4096]})
```
<!--output-->
```text
number of trees (psi = 256): {10: 0.216, 50: 0.318, 200: 0.366}
size of the subsample psi (100 trees): {32: 0.287, 64: 0.3, 256: 0.355, 1024: 0.373, 4096: 0.398}
```

With too few trees (10), the score is noisy; beyond 100 trees, we gain little. As for the subsample, here, **the larger, the better** (from 0.29 for $\psi=32$ to 0.40 for $\psi=4096$): the value of 256 recommended by the original paper is a reasonable default, not an optimum. As always, these settings are better decided with a few labels to evaluate them.

### 6.3.4 The contamination parameter and the threshold

The forest produces a **score**, not a decision. To decide, `scikit-learn` offers a `contamination` parameter: the assumed proportion of anomalies in the data. It sets the **threshold** at the corresponding quantile of the training scores. Its default value, `"auto"`, uses a fixed threshold (a score of 0.5) taken from the original paper.

```python hide
with_default = IsolationForest(n_estimators=200, random_state=0).fit(Z_train)
flag_auto = with_default.predict(Z_test) == -1
with_contam = IsolationForest(n_estimators=200, contamination=0.0081, random_state=0).fit(Z_train)
flag_contam = with_contam.predict(Z_test) == -1
print("default threshold (auto): alerts", int(flag_auto.sum()), "or", round(100 * float(flag_auto.mean()), 1), "% of the orders; precision", round(float(y_test[flag_auto].mean()), 3), "; recall", round(float(y_test[flag_auto].sum() / y_test.sum()), 3))
print("contamination = 0.0081: alerts", int(flag_contam.sum()), "or", round(100 * float(flag_contam.mean()), 2), "%; precision", round(float(y_test[flag_contam].mean()), 3), "; recall", round(float(y_test[flag_contam].sum() / y_test.sum()), 3))
```
<!--output-->
```text
default threshold (auto): alerts 3699 or 20.5 % of the orders; precision 0.036 ; recall 0.925
contamination = 0.0081: alerts 150 or 0.83 %; precision 0.34 ; recall 0.349
```

On our data, the default threshold raises an alert on **20.5%** of the orders (3,699 alerts): we find **92.5%** of the frauds, but precision falls to **3.6%**, and the owner would be buried under the checks. By setting `contamination = 0.0081` (the true proportion of frauds), we get 150 alerts, with a precision of **34%** and a recall of **35%**.

This example says something important: **the contamination is not a statistical parameter that the data reveal, it is an operational choice.** In practice we do not know the proportion of frauds; what we do know is the **alert budget** we can handle. That is why we always rank the orders by score and keep the 180 most suspicious (1% of the test set), rather than trusting a theoretical threshold.

### 6.3.5 On our transactions

```python
from sklearn.ensemble import IsolationForest

forest = IsolationForest(n_estimators=200, random_state=0).fit(Z_train)  # no labels
isolation_score = -forest.score_samples(Z_test)                          # score s: higher = more abnormal
```

```python hide
evaluate("Isolation forest", isolation_score)
print(table(["Isolation forest"]).to_string())
print("average score: normal", round(float(isolation_score[y_test == 0].mean()), 3), "| type 1", round(float(isolation_score[type_test == 1].mean()), 3), "| type 2", round(float(isolation_score[type_test == 2].mean()), 3), "| highest score", round(float(isolation_score.max()), 3))
z_abs = np.abs(Z_test)
for g, name in [(0, "normal"), (1, "type 1"), (2, "type 2")]:
    m_ = type_test == g
    print(f"{name:7s}: at least one feature with |z| > 3: {100 * float((z_abs[m_].max(axis=1) > 3).mean()):.0f}%; average number of features with |z| > 1.5: {float((z_abs[m_] > 1.5).sum(axis=1).mean()):.2f}")
budget_threshold = np.sort(isolation_score)[-budget]
print("threshold of the budget of 180 alerts: score >=", round(float(budget_threshold), 3))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
order_v = list(mean_depth.keys())
ax[0].bar(range(8), [mean_depth[v] for v in order_v], color=[RED if v > 20 else BLUE for v in order_v])
ax[0].set_xticks(range(8)); ax[0].set_xticklabels([f"{v:g}" for v in order_v]); ax[0].set_xlabel("value to isolate"); ax[0].set_ylabel("average cuts to isolate it")
ax[0].set_title("The small example: the value 30 is isolated quickly", fontsize=10)
bins = np.linspace(isolation_score.min(), isolation_score.max(), 40)
for g, name, col in [(0, "normal", MUTED), (1, "type 1 fraud", ORANGE), (2, "type 2 fraud", VIOLET)]:
    ax[1].hist(isolation_score[type_test == g], bins=bins, density=True, histtype="stepfilled" if g == 0 else "step", color=col, alpha=0.35 if g == 0 else 1, lw=1.8, label=name)
ax[1].axvline(budget_threshold, color="#0b0b0b", ls="--", lw=1); ax[1].text(budget_threshold + 0.004, ax[1].get_ylim()[1] * 0.8, "threshold of the\n180-alert budget", fontsize=8)
ax[1].set_xlabel("anomaly score of the isolation forest"); ax[1].set_yticks([]); ax[1].legend(frameon=False, fontsize=8, loc="upper left")
ax[1].set_title("The transactions of the test set", fontsize=10)
plt.tight_layout(); plt.savefig("figures/ch06-isolation.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
                    AUC     AP  precision at k  recall type 1  recall type 2
Isolation forest  0.937  0.332           0.342          0.123          0.677
average score: normal 0.459 | type 1 0.555 | type 2 0.626 | highest score 0.727
normal : at least one feature with |z| > 3: 10%; average number of features with |z| > 1.5: 0.99
type 1 : at least one feature with |z| > 3: 78%; average number of features with |z| > 1.5: 2.96
type 2 : at least one feature with |z| > 3: 89%; average number of features with |z| > 1.5: 3.60
threshold of the budget of 180 alerts: score >= 0.611
```

![Left, the small example with eight values: average number of cuts needed to isolate each one (the value 30, in red, is isolated in about one cut). Right, the distribution of the isolation forest scores on the test set for normal orders (gray) and the two types of fraud; the dashed line marks the threshold that keeps 180 alerts.](figures/ch06-isolation.png)

The isolation forest reaches an average precision of **0.332**: well below the neighbors (0.460) and the LOF (0.492), and a little below Mahalanobis (0.382). Its strength is that it is **fast and needs no delicate tuning**. But as the figure on the right shows, its scores separate **type 2** frauds well (their average score of 0.626 is well above that of normal orders, 0.459) and **type 1** frauds much less well (0.555): 68% of the type 2 frauds are in the 180 alerts, against only 12% of those of type 1.

Why this difference? It is not for lack of extreme values: the check above shows that **78%** of the type 1 frauds have at least one feature more than 3 standard deviations out (against 89% for type 2 and 10% for normal orders), and that on average they are more than 1.5 standard deviations out on 3 features (3.6 for type 2). Both types are therefore quite far from normal, type 2 a little more so. We have **not demonstrated** why this is enough to place type 2 frauds much higher in the ranking of the forest. One hypothesis, which we have not tested, is that the features typical of type 2 (unknown device, foreign IP address, bursts of orders) are rare and take discrete values, so that a single cut is enough to isolate them, whereas those of type 1 (amount, distance) have heavy tails that make many **normal** orders almost as easy to isolate. The only established fact is empirical: on these data, the forest ranks type 2 well and type 1 badly.

> ✅ **Key takeaways.**
> - The isolation forest measures **how easily** a point can be isolated by random cuts: anomalies, being rare and different, are isolated quickly.
> - The score $s=2^{-E[h(x)]/c(n)}$ is 0.5 for an average point and tends to 1 for an anomaly; $c(n)=2H(n-1)-2(n-1)/n$ is an approximate normalization.
> - It is **fast**, with no distance and no distributional assumption, and it scales thanks to subsampling.
> - The **contamination** is an operational choice (the alert budget), not a statistical truth: the default threshold can give thousands of false alarms.
> - Its quality depends on the nature of the anomalies: here it finds type 2 frauds well and type 1 frauds badly.

> 📒 **Practice.** Workbook, chapter 6: application 6.4, exercises 6.8 and 6.9.
