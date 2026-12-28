## 1.4 ➕ WOE/IV and binning of features

> 🧭 **Optional section.** It takes up again, in more detail, the bins and the weight of evidence of section 1.1. You can go on to 1.5 without reading it.

Section 1.1 cut the features into bins "by hand". This section answers the three questions that any reviewer of the scorecard asks: **what is the IV, a very widely used indicator, good for, and what does it really measure? How do we bin without being arbitrary? What pitfalls lie in wait with the WOE?** The common thread is a warning: the WOE and the IV are excellent tools for **reading**, and poor judges of a binning when there are no safeguards.

### 1.4.1 The information a feature brings: the IV

For a feature cut into bins $j=1,\dots,J$, with $g_j=G_j/G$ the share of the goods and $b_j=B_j/B$ the share of the bads in bin $j$, the **information value** (IV) is

$$\text{IV}=\sum_{j=1}^{J}(g_j-b_j)\,\ln\frac{g_j}{b_j}=\sum_{j=1}^J(g_j-b_j)\,\text{WOE}_j.$$

Every term is **positive** (or zero): if $g_j>b_j$, the WOE is positive and so is the difference; if $g_j<b_j$, both are negative. The IV is therefore a sum of positive terms, zero only if the goods and the bads have the **same distribution** over the bins. It has a precise reading:

> 📐 **The IV is a symmetrized divergence.** Let us expand:
> $$\text{IV}=\sum_j g_j\ln\frac{g_j}{b_j}+\sum_j b_j\ln\frac{b_j}{g_j}=\text{KL}(g\,\|\,b)+\text{KL}(b\,\|\,g),$$
> the sum of the two **Kullback–Leibler divergences** between the distribution of the goods and that of the bads. So the IV measures *how well we can tell* the two populations apart with this feature, in both directions.

The conventions of the trade read an IV as follows.

| IV | Usual reading |
|---|---|
| below 0.02 | useless feature |
| 0.02 to 0.1 | weak predictive power |
| 0.1 to 0.3 | medium predictive power |
| 0.3 to 0.5 | strong predictive power |
| above 0.5 | **suspicious**: data leakage is likely |

These thresholds are **practitioners' conventions**, not theoretical results; the last row is the most useful: an IV that is too good is almost always a construction flaw (we provoke one in 1.4.4). Here are the IVs of our ten features, computed on the development sample with the bins of section 1.1:

```python hide-code
iv = pd.Series({v: G.tables[v]["iv"].sum() for v in G.features}).sort_values(ascending=False)
print(iv.round(3).to_string())
```
<!--output-->
```text
debt_ratio            0.403
job_tenure            0.258
incidents_12m         0.240
annual_income         0.236
age                   0.145
amount                0.071
housing               0.054
relationship_years    0.051
term_months           0.029
purpose               0.015
```

The debt ratio is by far the most informative (IV 0.40, strong), ahead of job tenure, incidents and income (0.24 to 0.26, medium) and age (0.15); amount, the length of the relationship and housing are weak; term and purpose are on the edge of useless. This order is consistent with the ranges of points in 1.1.6. Features with a very low IV cost nothing to keep, but they make the scorecard heavier: people often remove those below 0.02 or 0.03.

⚠️ The IV is a **univariate** measure: it does not take into account the redundancy between features (income and the debt ratio overlap), which the regression handles afterwards.

### 1.4.2 How many bins? The IV grows with their number

If we refine the binning, the IV can only grow: there are more ways to separate goods and bads. This growth is not all information; it is also **noise** that we learn. To see it, let us cut age into $k$ equal-count bins, then, as a control, a feature of **pure noise** (a Gaussian draw independent of default). For each binning, we measure the IV on the development sample, then the **same quantity** on the test sample, with the WOEs learned on the development sample:

```python hide-code
def iv_k(x, y, k, x2=None, y2=None):
    q = np.unique(np.quantile(x, np.linspace(0, 1, k + 1)[1:-1])); i = np.searchsorted(q, x, side="right")
    n = np.bincount(i, minlength=len(q) + 1); m = np.bincount(i, weights=y, minlength=len(q) + 1)
    iv_dev = T.partition_iv(n, m)
    g = n - m; pg = (g + .5) / (g.sum() + .5 * len(n)); pb = (m + .5) / (m.sum() + .5 * len(n)); woe_ = np.log(pg / pb)
    j = np.searchsorted(q, x2, side="right"); n2 = np.bincount(j, minlength=len(q) + 1); m2 = np.bincount(j, weights=y2, minlength=len(q) + 1)
    g2 = n2 - m2
    return iv_dev, float(((g2 / g2.sum() - m2 / m2.sum()) * woe_).sum())
rng7 = np.random.default_rng(0)
noise_tr, noise_te = rng7.normal(size=len(tr)), rng7.normal(size=len(te))
rows = []
for k in (3, 6, 12, 25, 50, 100):
    a_dev, a_te = iv_k(tr["age"].values.astype(float), y_tr, k, te["age"].values.astype(float), y_te)
    b_dev, b_te = iv_k(noise_tr, y_tr, k, noise_te, y_te)
    rows.append((k, a_dev, a_te, b_dev, b_te))
tk = pd.DataFrame(rows, columns=["bins", "age dev.", "age test", "noise dev.", "noise test"]).round(4)
print(tk.to_string(index=False))
```
<!--output-->
```text
 bins  age dev.  age test  noise dev.  noise test
    3    0.0603    0.0657      0.0001      0.0008
    6    0.1096    0.1268      0.0015     -0.0012
   12    0.1453    0.1594      0.0032     -0.0034
   25    0.1515    0.1617      0.0096     -0.0048
   50    0.1664    0.1712      0.0332     -0.0108
  100    0.1785    0.1725      0.0553     -0.0155
```

```python hide
for _, r in tk.iterrows(): print("NUM ivk", int(r["bins"]), r["age dev."], r["age test"], r["noise dev."], r["noise test"])
```
<!--output-->
```text
NUM ivk 3 0.0603 0.0657 0.0001 0.0008
NUM ivk 6 0.1096 0.1268 0.0015 -0.0012
NUM ivk 12 0.1453 0.1594 0.0032 -0.0034
NUM ivk 25 0.1515 0.1617 0.0096 -0.0048
NUM ivk 50 0.1664 0.1712 0.0332 -0.0108
NUM ivk 100 0.1785 0.1725 0.0553 -0.0155
```

Age gains a lot between 3 and 12 bins (0.06 to 0.15) and then levels off: beyond that, the extra bins add almost nothing on the test set. The **noise** feature shows the other side: its development IV climbs to 0.055 with 100 bins although it contains **no information**; on the test set, it falls to zero or becomes negative (no signal). This is what we call **overfitting the binning**. Two rules follow: we do not choose the number of bins by maximizing the development IV, and we always look at the IV **on a control sample**.

### 1.4.3 Merging to make the rate monotonic

Many features have an effect that economics says is **monotonic**: the longer the relationship, the lower the risk. Cutting into equal-count bins nevertheless produces small reversals due to chance: the rate of the third bin exceeds that of the second for no reason. The classic algorithm is **monotonic merging**: we start from $k=10$ equal-count bins and, as long as the default rate is not monotonic, we **merge the two offending neighboring bins whose merger loses the least IV**. Here is the result on the length of the relationship, then on age:

```python hide-code
def before_after(name, direction):
    x = tr[name]
    q = np.unique(np.quantile(x.dropna(), np.linspace(0, 1, 11)[1:-1])); i = np.searchsorted(q, x.dropna().values, side="right")
    n0 = np.bincount(i); m0 = np.bincount(i, weights=y_tr[x.notna().values])
    b, n, m = T.monotonic_merge(x, y_tr, 10, direction)
    return (len(n0), m0 / n0, T.partition_iv(n0, m0)), (len(n), m / n, T.partition_iv(n, m))
for name in ("relationship_years", "age"):
    (k0, t0, v0), (k1, t1, v1) = before_after(name, -1)
    print(f"{name}\n  before: {k0} bins, IV {v0:.3f}, rate (%) {np.round(100 * t0, 1)}")
    print(f"  after: {k1} bins, IV {v1:.3f}, rate (%) {np.round(100 * t1, 1)}")
```
<!--output-->
```text
relationship_years
  before: 10 bins, IV 0.054, rate (%) [8.2 6.8 7.2 6.7 6.3 6.  5.5 5.3 4.6 3.5]
  after: 9 bins, IV 0.054, rate (%) [8.2 7.  6.7 6.3 6.  5.5 5.3 4.6 3.5]
age
  before: 10 bins, IV 0.138, rate (%) [13.4  6.3  5.8  5.1  4.9  4.5  4.7  4.1  5.3  6.3]
  after: 5 bins, IV 0.127, rate (%) [13.4  6.3  5.8  5.1  5. ]
```

```python hide
(k0, t0, v0), (k1, t1, v1) = before_after("relationship_years", -1)
print("NUM mono_rel", k0, k1, round(v0, 3), round(v1, 3))
(k0, t0, v0), (k1, t1, v1) = before_after("age", -1)
print("NUM mono_age", k0, k1, round(v0, 3), round(v1, 3))
```
<!--output-->
```text
NUM mono_rel 10 9 0.054 0.054
NUM mono_age 10 5 0.138 0.127
```

For the length of the relationship, a single merger (ten bins become nine) is enough and the IV does not move (0.054): the monotonic binning is **free**. For age, on the contrary, merging **forces** monotonicity where the truth is a U: it groups all borrowers aged 39 and over together and makes **the extra risk of the over-65s disappear** (the last bin has a rate of 5.0%, whereas that of the over-65s is 8.7%). The IV falls only a little (from 0.138 to 0.127), which shows that the IV is not enough to judge a binning: the loss is concentrated in a zone with few people, but economically sensitive.

> 🧪 **Monotonicity is an assumption, not a dogma.** We impose it when it has a foundation (more debt, more risk; more income, less risk) and we **refuse** it when we have good reasons to see a U (age) or a step (housing). A scorecard in which every feature is forced to be monotonic is easier to defend, and sometimes less accurate. In both cases: decide before looking at the result, and write down the reason.

The tools that carry out this search automatically (shallow decision trees, merging algorithms with a $\chi^2$ test, optimization by integer programming) give similar binnings. What matters is the safeguard: minimum counts, justified monotonicity, a check on a separate sample.

### 1.4.4 Three pitfalls of the WOE

**Rare bins.** If a bin contains no bads, $b_j=0$ and $\text{WOE}_j=\ln(g_j/0)=+\infty$. Even with a few bads, the WOE is very unstable. We **smooth** it by adding half an observation to each count (this is the choice made in the chapter's code) or by merging the bin with its neighbor. Section 1.1.7 gave a concrete example: the 50 to 60% debt ratio bin of the accepted sample contained only 20 loans and received a WOE of +0.66.

**Informative missing values.** In our data, job tenure is missing for 7% of the loans, and their default rate is 11.9% against 5.5% for the others: the fact of not supplying the information is itself a signal. Keeping it as a **separate bin** ("missing", WOE −0.75) preserves this signal; **imputing** it (with the median, 6.3 years) destroys it:

```python hide-code
x_e = tr["job_tenure"]
iv_sep = T.woe_table(x_e, tr["default_12m"], "job_tenure")["iv"].sum()
iv_imp = T.woe_table(x_e.fillna(x_e.median()), tr["default_12m"], "job_tenure")["iv"].sum()
print(f"IV of job tenure, missing values in a separate bin : {iv_sep:.3f}")
print(f"IV after imputation with the median ({x_e.median():.1f} years)  : {iv_imp:.3f}")
```
<!--output-->
```text
IV of job tenure, missing values in a separate bin : 0.258
IV after imputation with the median (6.3 years)  : 0.163
```

```python hide
print("NUM iv_sep", round(float(iv_sep), 3)); print("NUM iv_imp", round(float(iv_imp), 3)); print("NUM med_job", round(float(x_e.median()), 1))
print("NUM woe_missing", round(float(T.woe_table(x_e, tr["default_12m"], "job_tenure").loc["missing", "woe"]), 2))
```
<!--output-->
```text
NUM iv_sep 0.258
NUM iv_imp 0.163
NUM med_job 6.3
NUM woe_missing -0.75
```

Imputation loses more than a third of the feature's information (0.26 against 0.16). This holds for the scorecard; a tree-based model also handles missing values natively. What we must avoid is **assuming that a missing value is neutral**.

**Data leakage.** The last pitfall is the most costly: a huge IV. Let us simulate a feature "number of late payments on the loan" that would only be known after origination: it is zero or almost for the goods, a few units for the bads.

```python hide-code
rng_f = np.random.default_rng(1)
leak = pd.Series(y_tr * rng_f.poisson(3, len(tr)) + rng_f.poisson(0.1, len(tr)), index=tr.index).astype(float)
q_f = np.unique(np.quantile(leak, np.linspace(0, 1, 11)[1:-1])); i_f = np.searchsorted(q_f, leak.values, side="right")
n_f = np.bincount(i_f); m_f = np.bincount(i_f, weights=y_tr)
print(f'IV of the feature "late payments on the loan": {T.partition_iv(n_f, m_f):.2f}  (suspicion benchmark: 0.5)')
```
<!--output-->
```text
IV of the feature "late payments on the loan": 4.64  (suspicion benchmark: 0.5)
```

```python hide
print("NUM iv_leak", round(float(T.partition_iv(n_f, m_f)), 2))
```
<!--output-->
```text
NUM iv_leak 4.64
```

An IV of 4.6 (more than ten times that of the debt ratio) is not a windfall, it is **an alarm**: a feature of this kind does not exist on the application date. When an IV clearly exceeds 0.5, we do not congratulate the model, we ask **when** the feature becomes known (Volume III, section 1.1).

### 1.4.5 The WOE is a parameterization, not magic

What do we lose by going through the WOEs instead of giving a regression the **bin indicators** (one 0/1 column per bin)? The WOE imposes on each feature **a single** coefficient $\beta_k$ multiplying precomputed values, whereas indicators let the regression adjust each bin freely. Let us compare the two on the test set:

```python hide-code
def dums(d):
    return pd.concat([pd.get_dummies(T.assign_bins(d[v], v), prefix=v) for v in T.FEATURES], axis=1).astype(float)
D_tr = dums(tr); D_te = dums(te).reindex(columns=D_tr.columns, fill_value=0)
p_dum = LogisticRegression(C=1.0, max_iter=5000).fit(D_tr, y_tr).predict_proba(D_te)[:, 1]
dd_ = T.bootstrap_auc_diff(y_te, p_dum, r_card, 300, 2)
print(f"AUC, WOE scorecard           : {T.auc(y_te, r_card):.4f}")
print(f"AUC, bin indicators          : {T.auc(y_te, p_dum):.4f}")
print(f"difference (indicators - WOE): {dd_[0]:+.4f}  [{dd_[1][0]:+.4f}, {dd_[1][1]:+.4f}]")
```
<!--output-->
```text
AUC, WOE scorecard           : 0.7712
AUC, bin indicators          : 0.7778
difference (indicators - WOE): +0.0065  [+0.0023, +0.0105]
```

```python hide
print("NUM auc_dum", round(T.auc(y_te, p_dum), 4)); print("NUM d_dum", round(dd_[0], 4), round(dd_[1][0], 4), round(dd_[1][1], 4))
```
<!--output-->
```text
NUM auc_dum 0.7778
NUM d_dum 0.0065 0.0023 0.0105
```

The two approaches are **very close**: the indicators gain 0.007 of AUC, a small but real gap (the paired interval, from +0.002 to +0.011, excludes zero), because the regression can adjust each bin freely instead of bending to a single coefficient per feature. So the WOE is not a gain in accuracy; it makes the model **more readable**: one coefficient per feature, points that add up, the same scale for all the features, and a way to spot aberrant bins at a glance. It also carries a risk that indicators do not have: the WOE is a **target encoding** (Volume III, section 4.1), computed with the labels; if it is computed on all the data before a validation split, it leaks.

> ✅ **Key takeaways.**
> - $\text{WOE}_j=\ln\frac{g_j}{b_j}$ and $\text{IV}=\sum_j(g_j-b_j)\text{WOE}_j=\text{KL}(g\|b)+\text{KL}(b\|g)$: a univariate indicator of separating power, read with **conventional** thresholds, and **suspicious above 0.5**.
> - The development IV **grows with the number of bins**, even for noise: we check it on a separate sample and keep a few readable bins.
> - **Monotonic merging** is free when economics demands monotonicity; it **does damage** when the truth is a U.
> - **Missing values** often form an informative bin; **rare bins** are smoothed or merged; a **huge IV** is a leakage alarm.
> - The WOE is a **convenient parameterization**, not a source of performance: bin indicators do slightly better (+0.007 of AUC).

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercises 1.9 and 1.10.
