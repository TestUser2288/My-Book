## 1.6 ➕ Rating migration and transition matrices

> 🧭 **Optional section.** It studies the **dynamics** of risk: a rating is not frozen, it goes up and down, and the probability that a borrower defaults within five years depends on this path.

Banks and rating agencies place borrowers on a **rating scale** (here from 1, the best, to 7, the riskiest) and follow how they evolve each year. The table of the probabilities of moving from one rating to another is the **transition matrix**. It serves three purposes: estimating the probability of default **over several years** (1.6.4), anticipating the **deterioration** of a portfolio (it is one of the engines behind the IFRS 9 stages of section 1.5), and simulating stress scenarios. This section estimates it on ten years of ratings, compares it with the **programmed truth**, and shows why an "average" matrix misleads in a crisis.

```python hide
import risk_data5
from scipy.stats import chi2_contingency
from scipy.linalg import logm
P_true = risk_data5.true_matrix()
panel = pd.read_csv("data/ratings_panel.csv")
N = T.count_transitions(panel)
M_hat = T.cohort_matrix(N)
```

### 1.6.1 What is a transition matrix?

Let $X_t$ be the rating of a borrower at the end of year $t$, in $\{1,\dots,7\}$, plus the **default** state (coded 8). The annual transition matrix $P$ has the entries $P_{ij}=P(X_{t+1}=j\mid X_t=i)$: each **row** is a probability distribution (it sums to 1). Two properties give it its structure:

- **default is absorbing**: a borrower in default stays there ($P_{88}=1$); the full matrix is therefore of size $8\times8$, and we estimate its first 7 rows;
- ratings move **little**: the **diagonal** dominates (most often, the rating stays the same), and moves to a neighboring rating are far more frequent than jumps of several notches.

The last column is the **one-year probability of default** of each rating: this is the link with everything that came before. Here is the **true** matrix used to simulate the data (a "neutral" year, with no economic shock):

```python hide-code
lab8 = ["1", "2", "3", "4", "5", "6", "7", "default"]
print((100 * pd.DataFrame(P_true, index=[f"rating {i}" for i in range(1, 8)], columns=lab8)).round(1).to_string())
```
<!--output-->
```text
             1     2     3     4     5     6     7  default
rating 1  91.5   7.0   1.0   0.3   0.1   0.0   0.0      0.1
rating 2   4.0  88.0   6.0   1.2   0.4   0.2   0.1      0.1
rating 3   0.5   6.0  86.0   5.5   1.2   0.4   0.2      0.2
rating 4   0.2   1.0   7.0  83.0   6.2   1.5   0.6      0.5
rating 5   0.1   0.3   1.2   7.5  80.0   7.0   2.2      1.7
rating 6   0.0   0.2   0.4   1.5   8.0  76.0   8.0      5.9
rating 7   0.0   0.0   0.2   0.5   2.0   9.0  60.0     28.3
```

How to read it: a borrower rated 4 has an 83.0% chance of staying at 4, 7.0% of moving to 3 (an improvement), 6.2% of moving to 5, and a **0.5% chance of defaulting within the year**. Rating 7, the riskiest, defaults in more than one case out of four (28.3%).

### 1.6.2 Estimating by cohorts

The simplest estimation is called the **cohort method**: for each starting rating $i$, we count, among the borrowers rated $i$ at the start of the year, how many end up in state $j$ at the end of the year, and we divide:

$$\widehat P_{ij}=\frac{N_{ij}}{N_{i\cdot}}.$$

This is the maximum likelihood estimator of a multinomial model, independently for each row. One practical question remains: what do we do with borrowers **whose rating is withdrawn** (exit from the portfolio, early repayment, loss of contact)? We count them separately and **remove them from the denominator** for the year: the assumption is that their exit tells us nothing about their risk, and it is only an assumption (it is true in our data, where 4% leave each year at random; it is often false in reality, where people leave more readily when all is well, or when all is going very badly).

Here are the transition counts of the panel (5,000 borrowers followed for up to ten years, 39,102 "borrower-year" observations), before the division:

```python hide-code
cnt = pd.DataFrame(N, index=[f"rating {i}" for i in range(1, 8)], columns=["withdrawn"] + lab8)
print(cnt.to_string())
```
<!--output-->
```text
          withdrawn     1     2     3     4     5     6    7  default
rating 1         96  2150   205    29     1     2     0    0        1
rating 2        280   254  5669   447    91    31    16    6        6
rating 3        404    55   605  8401   625   174    46   26       23
rating 4        390    26    91   653  7770   650   163   75       55
rating 5        215     2     8    56   416  4179   439  141      109
rating 6        115     0     5     3    44   174  1977  279      186
rating 7         37     0     0     0     5    20    87  702      387
```

The counts are very uneven: 10,359 borrower-years for rating 3, 1,238 for rating 7. Rare transitions (a jump from rating 1 to rating 5) rest on a few cases or none, hence the importance of **uncertainty**. To measure it, we resample the **borrowers** (not the rows: the years of a single borrower are not independent): this is a cluster bootstrap.

```python hide
ids = panel["borrower_id"].values - 1
C = np.zeros((5000, 7, 9), dtype=np.int32)
np.add.at(C, (ids, panel["start_rating"].values - 1, panel["end_rating"].values), 1)
rng_b = np.random.default_rng(0)
dfl = []
for _ in range(300):
    idx = rng_b.integers(0, 5000, 5000)
    Nb = C[idx].sum(axis=0); Mb = Nb[:, 1:] / Nb[:, 1:].sum(axis=1, keepdims=True); dfl.append(Mb[:, 7])
dfl = np.array(dfl); lo, hi = np.percentile(dfl, [2.5, 97.5], axis=0)
tab_d = pd.DataFrame({"true": P_true[:, 7], "estimated": M_hat[:, 7], "low": lo, "high": hi}, index=[f"rating {i}" for i in range(1, 8)])
```

```python hide-code
print((100 * tab_d).round(2).rename(columns={"true": "true PD (%)", "estimated": "estimated PD (%)", "low": "CI low", "high": "CI high"}).to_string())
```
<!--output-->
```text
          true PD (%)  estimated PD (%)  CI low  CI high
rating 1          0.1              0.04    0.00     0.13
rating 2          0.1              0.09    0.03     0.19
rating 3          0.2              0.23    0.15     0.33
rating 4          0.5              0.58    0.44     0.73
rating 5          1.7              2.04    1.65     2.45
rating 6          5.9              6.97    6.14     8.00
rating 7         28.3             32.22   29.59    34.71
```

```python hide
print("NUM pd_est", [round(float(x), 4) for x in M_hat[:, 7]]); print("NUM pd_true", [round(float(x), 4) for x in P_true[:, 7]])
print("NUM ci", [(round(float(a), 4), round(float(b), 4)) for a, b in zip(lo, hi)])
print("NUM n_obs", int(N[:, 1:].sum() + N[:, 0].sum())); print("NUM n_withdrawn", int(N[:, 0].sum()))
print("NUM in_ci", int(((P_true[:, 7] >= lo) & (P_true[:, 7] <= hi)).sum()))
```
<!--output-->
```text
NUM pd_est [0.0004, 0.0009, 0.0023, 0.0058, 0.0204, 0.0697, 0.3222]
NUM pd_true [0.001, 0.001, 0.002, 0.005, 0.017, 0.059, 0.283]
NUM ci [(0.0, 0.0013), (0.0003, 0.0019), (0.0015, 0.0033), (0.0044, 0.0073), (0.0165, 0.0245), (0.0614, 0.08), (0.2959, 0.3471)]
NUM n_obs 39102
NUM n_withdrawn 1537
NUM in_ci 5
```

The estimated probability of default is **systematically higher** than the true one for the risky ratings (7.0% against 5.9% for rating 6, 32.2% against 28.3% for rating 7), and the true value falls outside the confidence interval for two ratings out of seven (6 and 7): this is not a flaw of the estimator but a **revelation**. The true matrix describes a neutral year; but the panel contains ten years, **two of them in recession**, which increase the downgrades. The estimated matrix is therefore an **average over the cycle**, darker than a neutral year. Let us see it.

```python hide
est_m = np.abs(M_hat - P_true[:, :]).max()
fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.9))
lab = ["1", "2", "3", "4", "5", "6", "7", "D"]
for ax, mat, title, cmap, vm in [(axs[0], 100 * M_hat, "Estimated matrix (%)", style.SEQ, None), (axs[1], 100 * (M_hat - P_true), "Estimated − true (percentage points)", style.DIV, 4.0)]:
    if vm is None:
        im = ax.imshow(np.sqrt(mat), cmap=cmap, aspect="auto")
    else:
        im = ax.imshow(mat, cmap=cmap, vmin=-vm, vmax=vm, aspect="auto")
    ax.grid(False); ax.set_xticks(range(8)); ax.set_xticklabels(lab); ax.set_yticks(range(7)); ax.set_yticklabels(range(1, 8))
    ax.set_xlabel("rating at the end of the year"); ax.set_ylabel("rating at the start of the year"); ax.set_title(title)
    for i in range(7):
        for j in range(8):
            v = mat[i, j]
            if (vm is None and v >= 0.5) or (vm is not None and abs(v) >= 0.5):
                ax.text(j, i, f"{v:.1f}" if abs(v) < 10 else f"{v:.0f}", ha="center", va="center", fontsize=7.5,
                        color="white" if (vm is None and np.sqrt(v) > 5) else INK)
fig.tight_layout(); fig.savefig("figures/ch01-migration.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM max_gap", round(float(100 * est_m), 1))
```
<!--output-->
```text
NUM max_gap 3.9
```

![Left, transition matrix estimated by cohorts; right, its difference from the true matrix of a neutral year: the diagonal is weaker and the downgrades stronger.](figures/ch01-migration.png)

### 1.6.3 The economy distorts the matrix

Let us separate the years. The default rate of the whole panel and the share of **downgraded** borrowers (end rating worse than the start rating) vary widely:

```python hide-code
pan2 = panel.assign(default=(panel["end_rating"] == 8), down=(panel["end_rating"] > panel["start_rating"]) & (panel["end_rating"] > 0), active=panel["end_rating"] >= 0)
ty = pan2.groupby("year").agg(borrowers=("default", "size"), default_pct=("default", lambda s: 100 * s.mean()), downgrade_pct=("down", lambda s: 100 * s.mean())).round(2)
print(ty.T.to_string())
```
<!--output-->
```text
year                 0        1        2        3        4        5        6        7        8        9
borrowers      5000.00  4755.00  4517.00  4268.00  4041.00  3814.00  3527.00  3260.00  3046.00  2874.00
default_pct       1.10     1.07     1.44     1.34     1.76     3.64     4.17     2.39     1.77     1.74
downgrade_pct     7.42     7.00     8.10     9.98    12.00    19.87    19.14    11.60     7.78     6.40
```

```python hide
print("NUM yr_def", [round(float(x), 2) for x in ty["default_pct"]]); print("NUM yr_down", [round(float(x), 2) for x in ty["downgrade_pct"]])
```
<!--output-->
```text
NUM yr_def [1.1, 1.07, 1.44, 1.34, 1.76, 3.64, 4.17, 2.39, 1.77, 1.74]
NUM yr_down [7.42, 7.0, 8.1, 9.98, 12.0, 19.87, 19.14, 11.6, 7.78, 6.4]
```

Years 5 and 6 stand out: the default rate goes from 1.1–1.8% in ordinary years to 3.6–4.2%, and the share of downgrades from 6–12% to nearly 20%. Let us compare the matrices estimated on **two sub-periods**: the calm years (0 to 3, 8 and 9) and the recession (5 and 6).

```python hide-code
calm = T.cohort_matrix(T.count_transitions(panel, [0, 1, 2, 3, 8, 9]))
rec = T.cohort_matrix(T.count_transitions(panel, [5, 6]))
nd_c = T.count_transitions(panel, [0, 1, 2, 3, 8, 9]); nd_r = T.count_transitions(panel, [5, 6])
tcy = pd.DataFrame({"calm PD (%)": 100 * calm[:, 7], "recession PD (%)": 100 * rec[:, 7],
                    "calm defaults": nd_c[:, 8], "recession defaults": nd_r[:, 8]}, index=[f"rating {i}" for i in range(1, 8)])
tcy["ratio"] = tcy["recession PD (%)"] / tcy["calm PD (%)"].replace(0, np.nan)
print(tcy.round(2).to_string())
```
<!--output-->
```text
          calm PD (%)  recession PD (%)  calm defaults  recession defaults  ratio
rating 1         0.07              0.00              1                   0   0.00
rating 2         0.08              0.08              3                   1   1.04
rating 3         0.13              0.49              8                   9   3.85
rating 4         0.45              1.11             28                  18   2.46
rating 5         1.39              4.71             46                  49   3.38
rating 6         4.95             14.07             79                  76   2.84
rating 7        24.49             51.55            167                 133   2.11
```

```python hide
z_c = np.mean([-0.3, -0.5, -0.3, 0.0, -0.4, -0.5]); z_r = np.mean([1.4, 1.3])
print("NUM ratio_cycle", [None if np.isnan(x) else round(float(x), 2) for x in tcy["ratio"]]); print("NUM programmed_factor", round(float(np.exp(0.6 * (z_r - z_c))), 2))
print("NUM pd_calm", [round(float(x), 2) for x in tcy["calm PD (%)"]]); print("NUM pd_rec", [round(float(x), 2) for x in tcy["recession PD (%)"]])
print("NUM n_calm", int(nd_c[:, 1:].sum())); print("NUM n_rec", int(nd_r[:, 1:].sum()))
```
<!--output-->
```text
NUM ratio_cycle [0.0, 1.04, 3.85, 2.46, 3.38, 2.84, 2.11]
NUM programmed_factor 2.75
NUM pd_calm [0.07, 0.08, 0.13, 0.45, 1.39, 4.95, 24.49]
NUM pd_rec [0.0, 0.08, 0.49, 1.11, 4.71, 14.07, 51.55]
NUM n_calm 23483
NUM n_rec 7073
```

For the ratings in the middle of the scale (3 to 6), the **probability of default is multiplied by 2.5 to 3.9** in recession: for rating 5, from 1.4% to 4.7%. For the first two ratings, defaults are so rare (zero to three per sub-period) that the ratio is meaningless: this is the limit of any estimation of rare transitions. For rating 7, the ratio is only 2.1: a PD that is already high (24.5% in calm times) cannot be multiplied by more than about 4. The factor programmed in the simulator, which multiplies the raw probabilities of downgrade by $e^{0.6\,\Delta z}\approx2.75$ before renormalization, gives the same order of magnitude.

> 💡 **"Through the cycle" or "point in time"?** The average matrix (1.6.2) suits a long horizon and capital, which must survive a crisis. The matrix of a given year (or of a state of the economy) suits provisions (section 1.5), which must reflect the current situation and the outlook. Using the average for provisioning **underestimates** the loss of a recession and **overestimates** that of an expansion. This is why institutions estimate matrices **conditional** on an economic indicator, which we do here in the simplest way: one matrix per regime.

### 1.6.4 The probability of default over several years

The strength of a matrix is that it gives the PD at an **$n$-year horizon**. If the next rating depends only on the current one (the Markov property) and if the matrix is the same every year (homogeneity), the $n$-year matrix is the $n$-th power of the annual matrix: $P^{(n)}=P^n$. With default absorbing, the last column of $P^n$ is the **cumulative probability of default** at $n$ years for each starting rating.

```python
M_abs = np.vstack([M_hat, np.r_[np.zeros(7), 1.0]])       # adds the row "default → default": the state is absorbing
PD_5 = np.linalg.matrix_power(M_abs, 5)[:7, 7]             # cumulative default at 5 years, rating by rating
print((100 * PD_5).round(1))
```
<!--output-->
```text
[ 0.4  1.2  2.7  6.5 17.  39.3 76.5]
```

At 5 years, rating 1 has a cumulative risk of 0.4% and rating 7 one of 76.5%: three borrowers out of four default within five years. Let us compare this prediction with what we actually observe by following the **initial cohort** (the 5,000 borrowers of year 0, followed over five years, with withdrawals treated as exits without default), and with the true value $P^5$ of the neutral matrix:

```python hide-code
Mt_abs = np.vstack([P_true, np.r_[np.zeros(7), 1.0]])
pd5_true = np.linalg.matrix_power(Mt_abs, 5)[:7, 7]
init = panel[panel["year"] == 0].set_index("borrower_id")["start_rating"]
obs5 = []
for k in range(1, 8):
    sub = panel[panel["borrower_id"].isin(init[init == k].index)]
    S = 1.0
    for a in range(5):
        s_a = sub[sub["year"] == a]
        S *= 1 - (s_a["end_rating"] == 8).sum() / len(s_a)
    obs5.append(1 - S)
t5 = pd.DataFrame({"estimated matrix (%)": 100 * PD_5, "true matrix (%)": 100 * pd5_true, "observed cohort 0 (%)": 100 * np.array(obs5)}, index=[f"rating {i}" for i in range(1, 8)]).round(1)
print(t5.to_string())
```
<!--output-->
```text
          estimated matrix (%)  true matrix (%)  observed cohort 0 (%)
rating 1                   0.4              0.6                    0.5
rating 2                   1.2              1.0                    0.8
rating 3                   2.7              2.0                    1.1
rating 4                   6.5              5.0                    5.2
rating 5                  17.0             13.3                   10.8
rating 6                  39.3             31.7                   28.1
rating 7                  76.5             69.5                   63.0
```

```python hide
print("NUM pd5", {"estimated": [round(float(x), 3) for x in PD_5], "true": [round(float(x), 3) for x in pd5_true], "obs": [round(float(x), 3) for x in obs5]})
fig, ax = plt.subplots(figsize=(8.0, 3.8))
for k, col in [(3, AQUA), (5, BLUE), (6, ORANGE), (7, RED)]:
    cum = [np.linalg.matrix_power(M_abs, n)[k - 1, 7] * 100 for n in range(0, 11)]
    cumt = [np.linalg.matrix_power(Mt_abs, n)[k - 1, 7] * 100 for n in range(0, 11)]
    ax.plot(range(0, 11), cum, color=col, lw=2, label=f"rating {k}")
    ax.plot(range(0, 11), cumt, color=col, lw=1.2, ls="--")
ax.set_xlabel("horizon (years)"); ax.set_ylabel("cumulative probability of default (%)"); ax.legend(frameon=False, fontsize=9, loc="upper left")
ax.set_title("solid line: estimated matrix; dashes: true matrix (neutral year)", fontsize=9)
fig.tight_layout(); fig.savefig("figures/ch01-cumulative-pd.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM pd5 {'estimated': [0.004, 0.012, 0.027, 0.065, 0.17, 0.393, 0.765], 'true': [0.006, 0.01, 0.02, 0.05, 0.133, 0.317, 0.695], 'obs': [0.005, 0.008, 0.011, 0.052, 0.108, 0.281, 0.63]}
```

![Cumulative probability of default by horizon, for four starting ratings: the matrix estimated over ten years (solid line) is darker than the neutral matrix (dashes), and the gap widens with the horizon, except for rating 7, where both curves level off.](figures/ch01-cumulative-pd.png)

There are three things to read here. **First**, the cumulative PD grows **faster than in proportion** to the number of years for **good** ratings (rating 3: 2.7% at 5 years for 0.23% at one year, that is, twelve times more for five times as long), because these borrowers first migrate to riskier ratings before defaulting; it **flattens out** for very bad ratings (saturation). **Second**, the estimated matrix gives higher 5-year PDs than the neutral matrix from rating 2 on (rating 5: 17.0% against 13.3%), since it includes the recession: errors **accumulate** with the horizon. **Third**, the year 0 cohort, which goes through years 0 to 4, hence **before** the recession, sees fewer defaults than both matrices for five ratings out of seven (rating 5: 10.8%): the average annual matrix is neither the past cohort nor the one to come. The gap is not a calculation error: it is the difference between **the average of the cycle** and **one particular piece of the cycle**.

### 1.6.5 The assumptions: Markov, homogeneity

The calculation $P^n$ assumes two things, which we **test** before relying on it.

**The Markov property**: tomorrow's rating depends only on today's, not on the path taken. In reality, there is often a **momentum** effect: a recently downgraded borrower is more likely to be downgraded again than one that has remained stable. Let us test it on the borrowers rated 4: are they riskier if they come from **higher up** (they were downgraded), from **lower down** (they improved) or if they were already at 4 the year before?

```python hide-code
pan = panel.sort_values(["borrower_id", "year"]).copy()
pan["prev"] = pan.groupby("borrower_id")["start_rating"].shift(1)
sub4 = pan[(pan["start_rating"] == 4) & pan["prev"].notna()].copy()
sub4["origin"] = np.where(sub4["prev"] < 4, "came from a better rating", np.where(sub4["prev"] > 4, "came from a worse rating", "was already 4"))
outcome = np.where(sub4["end_rating"] == 8, "default", np.where(sub4["end_rating"] > 4, "downgraded", np.where((sub4["end_rating"] < 4) & (sub4["end_rating"] > 0), "better", np.where(sub4["end_rating"] == 4, "unchanged", "withdrawn"))))
tm = pd.crosstab(sub4["origin"], outcome)
tm_pct = (100 * tm.div(tm.sum(axis=1), axis=0)).round(1)
print(tm_pct.to_string()); print(f"chi-square test of independence: p = {chi2_contingency(tm)[1]:.2f}")
```
<!--output-->
```text
col_0                      better  default  downgraded  unchanged  withdrawn
origin                                                                      
came from a better rating     7.1      0.4         9.2       80.7        2.6
came from a worse rating      8.7      0.9         9.6       77.5        3.3
was already 4                 7.7      0.6         9.5       78.1        4.2
chi-square test of independence: p = 0.49
```

```python hide
print("NUM markov_p", round(float(chi2_contingency(tm)[1]), 2)); print("NUM markov_n", [int(x) for x in tm.sum(axis=1)])
```
<!--output-->
```text
NUM markov_p 0.49
NUM markov_n [693, 426, 7247]
```

The distributions of outcomes are **similar** whatever the origin (the probability of a downgrade stays around 9 to 10%, that of default below 1%) and the test of independence gives $p=0.49$: we **detect no momentum effect**, which is consistent with the truth, since our data were simulated with Markov transitions. On real data, this test often concludes the opposite, and the model is then enriched (the state becomes the rating **and** the previous rating, or the time spent in the rating).

**Homogeneity over time**, on the other hand, is plainly **false** here: we have just seen that two years out of ten multiply defaults by about three. A formal homogeneity test compares the matrices of two periods (a chi-square comparison row by row); it rejects massively for the ratings in the middle of the scale. The practical consequence: the power $P^n$ of an average matrix is an **approximation**, valid on average over a cycle and misleading on the day of a crisis.

### 1.6.6 A word on continuous time

One year is an arbitrary step: we would like the transition probability over six months, or over eighteen. The **continuous-time** model describes the transitions with a **generator** $Q$ (instantaneous rates of moving from one rating to another) such that $P(t)=e^{tQ}$. We obtain it formally with the **matrix logarithm** $Q=\ln P$, which we can compute on the estimated matrix:

```python hide-code
Q = logm(M_abs).real
off_diag = Q - np.diag(np.diag(Q))
print(f"negative off-diagonal entries: {int((off_diag < -1e-6).sum())}  (the lowest: {off_diag.min():.3f})")
print((np.round(Q[:3, :4], 3)))
```
<!--output-->
```text
negative off-diagonal entries: 7  (the lowest: -0.001)
[[-0.107  0.097  0.01  -0.001]
 [ 0.044 -0.145  0.079  0.013]
 [ 0.005  0.071 -0.176  0.074]]
```

```python hide
print("NUM q_neg", int((off_diag < -1e-6).sum())); print("NUM q_min", round(float(off_diag.min()), 3))
```
<!--output-->
```text
NUM q_neg 7
NUM q_min -0.001
```

The logarithm of the estimated matrix contains 7 **negative rates** (very small: −0.001 at the lowest, in the rarest transitions), which makes no sense for a rate of transition. An annual matrix is called **embeddable** when a valid generator exists; the estimated one is not. We then **regularize** it (we replace the negative rates with zero and readjust the diagonal) or we estimate the generator directly from the time spent in each rating, which is another method (the duration estimator, in continuous time). Remember the precaution: **the square root of a transition matrix is not always a transition matrix, nor is its logarithm always a valid generator**.

> ✅ **Key takeaways.**
> - A **transition matrix** is a stochastic matrix whose last column is the one-year PD; default is **absorbing**. The **cohort** estimator is a simple ratio of counts; its uncertainty is measured with a bootstrap **by borrower**.
> - **Rare transitions** are poorly estimated; the extreme ratings have few observations.
> - The economy **distorts** the matrix: in recession, the PD of the middle ratings is multiplied by 2.5 to 3.9 in our data. An average matrix serves capital, a conditional matrix serves provisions.
> - The $n$-year PD is the last column of $P^n$, under the assumptions of **Markov** and **homogeneity**, which we test: here, no momentum effect, but strong heterogeneity over time.
> - The logarithm of an estimated matrix is not always a valid generator.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.13 and 1.14.
