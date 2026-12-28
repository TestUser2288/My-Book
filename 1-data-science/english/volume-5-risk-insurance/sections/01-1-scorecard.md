## 1.1 Building a scorecard

This section walks through the making of a **scorecard**, in the order a credit analyst follows: frame the problem, cut each feature into bins, estimate the weights, then translate the result into points that can be read and audited. It is a very old craft of applied statistics, and it has left a solid practice: a scorecard is **simple to explain**, **easy to check** and **hard to derail**.

### 1.1.1 A score, a decision

A **score** is a number attached to an application, built so that the order of the numbers reproduces the order of the risks. By convention in this chapter, **a high score signals a safe application**. The score decides nothing by itself; it feeds three decisions:

- **accept or decline**: we set a **cutoff** below which the application is declined or sent to a human for review;
- **set the price and the limit**: a riskier borrower pays a higher rate or receives a smaller amount, because the bank must cover its expected losses (section 1.5);
- **monitor the portfolio**: grouped into risk classes (a **master scale**), the scores give **probabilities of default** by class, which accounting and regulation reuse (chapter 4).

The vocabulary is that of the trade: a customer who defaults within the observation period is a **bad**, the others are **goods**. The **odds** of a group are the ratio of goods to bads; odds of 50 to 1 correspond to 2% of bads. A score is really **odds written in points**, and this is what makes a scorecard readable: we come back to it in 1.1.5.

> 💡 **Why a scorecard rather than a more powerful model?** Because the gain in accuracy from a flexible algorithm is often small compared with the cost of its opacity: we must be able to justify a refusal to a customer, show the supervisor that the model makes sense, and monitor it with proven tools. Section 1.2 measures this gain **on our data** instead of assuming it.

### 1.1.2 Framing the problem

Before the first regression, four framing decisions determine what the score *means*.

**The population.** We model **the people the decision applies to**: here, individuals applying for a consumer loan. We exclude whatever calls for a different treatment (business loans, proven fraud, very different products). Mixing populations that do not obey the same laws is the leading cause of disappointing scores.

**The definition of default.** It is a **convention** and must be written down in black and white: for example, *a payment 90 days or more past due on a material amount*, or an event showing that the customer will probably not pay (restructuring, insolvency proceedings). The choice affects everything: a 30-day threshold produces many more "bads" (and more noise), a 180-day threshold produces fewer of them, and later. Here, `default_12m` equals 1 if the loan defaulted within the twelve months following its origination.

**The two windows.** The score must predict the future from what we **know on the application date**. So we distinguish the **observation window** (the past, where the explanatory features come from) and the **performance window** (the future, where we look at whether default occurs):

```python hide
fig, ax = plt.subplots(figsize=(8.6, 2.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis("off")
ax.annotate("", xy=(9.8, 1.0), xytext=(0.2, 1.0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.4))
ax.fill_between([1.0, 4.8], 1.25, 2.05, color=BLUE, alpha=0.18); ax.fill_between([4.8, 8.6], 1.25, 2.05, color=ORANGE, alpha=0.20)
ax.text(2.9, 1.65, "observation window\n(past: we describe the customer)", ha="center", va="center", color=INK, fontsize=9.5)
ax.text(6.7, 1.65, "performance window\n(12 months: is there a default?)", ha="center", va="center", color=INK, fontsize=9.5)
ax.plot([4.8, 4.8], [0.8, 2.2], color=INK, lw=1.6)
ax.text(4.8, 0.45, "application date\n(origination)", ha="center", va="center", fontsize=9.5, color=INK)
ax.text(8.6, 0.45, "date default\nis measured", ha="center", va="center", fontsize=9.5, color=INK)
ax.plot([8.6, 8.6], [0.8, 1.2], color=INK2, lw=1)
ax.text(2.9, 2.55, "known on the application date: allowed", ha="center", fontsize=9, color=BLUE)
ax.text(6.9, 2.55, "unknown: off limits for the score", ha="center", fontsize=9, color=ORANGE)
fig.savefig("figures/ch01-windows.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![The two windows of a credit score: we describe the customer with what we know on the application date, and we measure default afterwards.](figures/ch01-windows.png)

The consequence is a golden rule against **data leakage** (Volume III, section 1.1): a feature computed *after* the application date, even slightly after, has no right to enter the score. In our data, `incidents_12m` counts the incidents of the twelve months **before** the application; the number of late payments on the loan itself would be an obvious leak.

⚠️ **The maturity pitfall.** A loan granted six months ago has not yet had twelve months in which to default: its "non-default" is a **truncated** observation. In a real database, we keep only loans whose performance window is complete, or we apply a correction. Our data already stop at twelve months for everyone.

**The samples.** We split into development, validation (tuning) and test. When applications are **dated**, we also validate **out of time**: development on older originations, test on the most recent ones, because the goal is to predict the future, not applications mixed in with those of the past. Our file has no dates: so we used a stratified random split, and section 1.3 shows in another way what the passing of time does to a score (the economic cycle).

### 1.1.3 Cutting into bins

A scorecard **does not use raw age**: it groups ages into **bins**. *Binning* is there for four reasons.

1. **Effects are rarely linear.** Risk does not rise steadily with age: it is high among the very young, low in midlife, a little higher among the oldest. Bins let each age group have its own level of risk, without imposing a shape.
2. **Extreme values lose their power to do harm.** An income of 4 million dollars simply falls into the last bin.
3. **Missing values have a place.** We put them in a separate bin, with its own risk (as we will see), instead of imputing them arbitrarily.
4. **The result can be read.** "Between 25 and 30 years old: 52 points" can be discussed with a customer and checked by an auditor.

Let us look at the observed default rate, age bin by age bin, on the development sample:

```python
t_age = T.woe_table(tr["age"], tr["default_12m"], "age")
print(t_age[["count", "bads", "default_rate", "woe"]].round(3).to_string())
```
<!--output-->
```text
          count  bads  default_rate    woe
bin                                       
1: <25     2121   299         0.141 -0.950
2: 25-30   2127   149         0.070 -0.173
3: 30-40   7498   410         0.055  0.093
4: 40-55  12135   558         0.046  0.276
5: 55-65   3289   183         0.056  0.073
6: 65+      830    72         0.087 -0.408
```

The default rate goes from 14.1% among the under-25s to 4.6% between 40 and 55, then climbs back to 8.7% after 65: a **U-shaped curve**. The same is true, in a different way, of the debt ratio, whose risk stays modest up to 40% and then **takes off** (37% defaults beyond 70%):

```python hide
t_dti = T.woe_table(tr["debt_ratio"], tr["default_12m"], "debt_ratio")
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.3))
for ax, t, title, col in [(axs[0], t_age, "Age", BLUE), (axs[1], t_dti, "Debt ratio", ORANGE)]:
    p = t["default_rate"].values; n = t["count"].values
    err = 1.96 * np.sqrt(p * (1 - p) / n)
    x = np.arange(len(t))
    ax.bar(x, p * 100, color=col, alpha=0.85, width=0.7)
    ax.errorbar(x, p * 100, yerr=err * 100, fmt="none", ecolor=INK, lw=1, capsize=3)
    ax.axhline(y_tr.mean() * 100, color=MUTED, lw=1, ls="--", label="portfolio average")
    ax.set_xticks(x); ax.set_xticklabels([c.split(": ")[1] for c in t.index], rotation=35, ha="right", fontsize=8.5)
    ax.set_title(title); ax.set_ylabel("defaults within 12 months (%)")
    ax.legend(frameon=False, fontsize=8.5, loc="upper center")
fig.tight_layout(); fig.savefig("figures/ch01-default-by-bin.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Observed default rate by bin (error bars: 95% interval): age draws a U, the debt ratio a kink.](figures/ch01-default-by-bin.png)

How do we choose the edges? There is no single recipe, but there are **rules of caution** that the trade has settled on:

- each bin must contain **enough people** (at least a few percent of the population) **and enough bads** (a few dozen at a minimum), otherwise its rate is only noise;
- two neighboring bins must have **clearly different** rates (otherwise we merge them);
- when economic sense demands it (more debt, more risk), the order of the bins must be **monotonic**; a U shape such as that of age is accepted when we can explain it;
- we look at the **confidence intervals** (the error bars of the figure) before believing in a difference;
- we keep the bins **readable**: round edges, a small number of bins (four to eight per feature).

The edges in this chapter were chosen by hand following these rules; section ➕ 1.4 shows how to look for them systematically.

### 1.1.4 Weight of evidence and the regression

Once the bins are drawn, we replace each bin with a number that sums up its risk: the **weight of evidence** (**WOE**). For a bin $j$,

$$\text{WOE}_j=\ln\frac{\text{share of the goods in bin } j}{\text{share of the bads in bin } j}=\ln\frac{G_j/G}{B_j/B},$$

where $G_j$ and $B_j$ are the numbers of goods and bads in the bin, and $G$ and $B$ those of the whole sample. A **positive** WOE signals a bin that is safer than average; a **negative** WOE, a riskier bin; zero, an average bin. Let us compute it by hand for the under-25s of our sample: 299 bads and 1,822 goods, while the sample has 1,671 bads and 26,329 goods in total.

$$\text{WOE}_{<25}=\ln\frac{1{,}822/26{,}329}{299/1{,}671}=\ln\frac{0.0692}{0.1789}=\ln 0.387\approx-0.95.$$

These young borrowers make up 7% of the goods but 18% of the bads. The WOE is also the **difference in log-odds** between the bin and the whole sample: $\text{WOE}_j=\ln(\text{odds}_j)-\ln(\text{overall odds})$, with $\text{odds}_j=G_j/B_j$. This is what makes it so convenient: it is expressed in **the same unit as logistic regression**, the logarithm of the odds.

The scorecard then comes from a **logistic regression on the WOEs**. We predict the event "good", and each feature $k$ enters through the WOE of the bin the application falls into:

$$\ln\frac{P(\text{good})}{P(\text{bad})}=\alpha+\sum_{k=1}^{p}\beta_k\,\text{WOE}_k(x).$$

> 📐 **Why coefficients close to 1?** If the $p$ features were **independent** conditionally on the good/bad outcome, Bayes' formula would give exactly
> $$\ln\frac{P(\text{good}\mid x)}{P(\text{bad}\mid x)}=\ln\frac{P(\text{good})}{P(\text{bad})}+\sum_k \text{WOE}_k(x):$$
> all the $\beta_k$ would equal 1 (this is **naive Bayes**). In practice, the features are correlated (income and the debt ratio share information), and the regression **corrects** this redundancy by lowering some coefficients. A **negative** coefficient would be a warning sign: it would point to a feature too correlated with another, or to badly built bins.

The following call does all of this: WOE tables, replacement of the features with their WOEs, logistic regression.

```python
from sklearn.linear_model import LogisticRegression
tables = T.woe_tables(tr)                      # one WOE table per feature (bins of T.EDGES)
W_tr = T.to_woe(tr, tables)                    # each feature replaced with the WOE of its bin
lr = LogisticRegression(max_iter=2000).fit(W_tr, 1 - y_tr)     # we predict "good"
print(pd.Series(lr.coef_[0], index=W_tr.columns).round(2).to_string())
```
<!--output-->
```text
age                   0.85
debt_ratio            0.72
job_tenure            0.80
annual_income         0.65
amount                0.25
term_months           0.35
incidents_12m         0.85
relationship_years    1.04
housing               1.01
purpose               0.98
```

The coefficients range from 0.25 for the amount to 1.04 for the length of the relationship: they are **all positive**, close to 1 for housing (1.01), purpose (0.98) and the length of the relationship, and lower for features that overlap (amount, term and income, which depend on one another).

### 1.1.5 From log-odds to points

The regression produces **log-odds** $\ln(\text{goods}/\text{bads})$ for each application. We still have to write them in **points**, so that a score of 600 means something. The convention of the trade fixes two numbers:

- a **base score** attached to **base odds** (for example 600 points for odds of 50 goods to 1 bad, that is, 2% defaults);
- the **PDO** (*points to double the odds*): the number of points to add to **double the odds** (for example 20 points).

The score is an affine function of the log-odds: $\text{Score}=\text{offset}+\text{factor}\times\ln(\text{odds})$. The two conditions give the two constants:

$$\text{factor}=\frac{\text{PDO}}{\ln 2}=\frac{20}{0.6931}\approx28.85,\qquad \text{offset}=600-28.85\times\ln 50\approx487.12.$$

Let us check by hand: odds of 50 give $487.12+28.85\times3.912=600$; odds of 100 give $487.12+28.85\times4.605=620$, that is, 20 more points: the odds have doubled, the score has gained one PDO.

Since the log-odds are a sum ($\alpha+\sum\beta_k\text{WOE}_k$), the score is a **sum of points by feature**. Spreading the intercept and the offset equally over the $p$ features, bin $j$ of feature $k$ receives

$$\text{points}_{jk}=\Bigl(\beta_k\,\text{WOE}_{jk}+\frac{\alpha}{p}\Bigr)\times\text{factor}+\frac{\text{offset}}{p}.$$

To get back to a probability, we invert: $\text{odds}=\exp\bigl((\text{Score}-\text{offset})/\text{factor}\bigr)$ and $\text{PD}=1/(1+\text{odds})$. A score of 580 corresponds to odds of $\exp(92.88/28.85)\approx25$, that is, a probability of default of $1/26\approx3.8\%$.

```python hide
G = T.Scorecard(tr)                  # same regression as above, with the scaling to points
pts = G.points_table()
s_tr, s_te = G.score(tr), G.score(te)
print("NUM factor", round(G.factor, 2)); print("NUM offset", round(G.offset, 2)); print("NUM alpha", round(G.alpha, 3))
print("NUM beta_amount", round(G.beta["amount"], 2)); print("NUM beta_relationship", round(G.beta["relationship_years"], 2))
print("NUM s580_pd", round(float(1 / (1 + np.exp((580 - G.offset) / G.factor))), 4))
print("NUM s_q", np.percentile(s_tr, [1, 25, 50, 75, 99]).round(0))
```
<!--output-->
```text
NUM factor 28.85
NUM offset 487.12
NUM alpha 2.746
NUM beta_amount 0.25
NUM beta_relationship 1.04
NUM s580_pd 0.0385
NUM s_q [498. 563. 582. 599. 634.]
```

### 1.1.6 Reading the scorecard

The result is the **scorecard**: a table, bin by bin. Here are two of its features, with the observed default rate (for reference), the WOE and the points:

```python
card = G.points_table()
print(card[card.feature.isin(["age", "incidents_12m"])].drop(columns="feature").to_string(index=False))
```
<!--output-->
```text
     bin  count  default_rate    woe  points
  1: <25   2121        0.1410 -0.950    33.3
2: 25-30   2127        0.0701 -0.173    52.4
3: 30-40   7498        0.0547  0.093    58.9
4: 40-55  12135        0.0460  0.276    63.4
5: 55-65   3289        0.0556  0.073    58.4
  6: 65+    830        0.0867 -0.408    46.6
    1: 0  21066        0.0439  0.325    64.6
    2: 1   5964        0.0942 -0.494    44.5
   3: 2+    970        0.1907 -1.313    24.3
```

We can read at a glance what the scorecard thinks: the under-25s receive 33 points, against 63 for the 40–55 group. A gap of thirty points is one and a half PDOs, so odds **about 2.8 times** better ($2^{30/20}\approx2.8$). A single incident during the year costs 20 points compared with none; two incidents or more, 40 points. The full card has some fifty rows; the workbook (application 1.1) builds it in its entirety.

The **range** of a feature's points (highest minus lowest) measures its **influence** in the scorecard:

```python hide-code
rng_pts = pts.groupby("feature").points.agg(lambda s: s.max() - s.min()).sort_values(ascending=False)
print(rng_pts.round(1).to_string())
```
<!--output-->
```text
feature
debt_ratio            55.7
incidents_12m         40.3
job_tenure            35.4
annual_income         30.4
age                   30.1
relationship_years    27.0
housing               16.5
purpose                8.0
term_months            6.6
amount                 6.2
```

The debt ratio dominates (a gap of 56 points), followed by incidents (40 points), job tenure (35), income (30) and age (30); amount, term and purpose carry little weight. Now here are **three applications from the test set**, one very safe, one median, one very risky: we simply add up the points of the bin each feature falls into.

```python hide-code
def application(i):
    return {v: (T.assign_bins(te.iloc[[i]][v], v).iloc[0]) for v in T.FEATURES}
order = np.argsort(s_te)
three = {"safe": order[int(0.97 * len(order))], "median": order[len(order) // 2], "risky": order[int(0.03 * len(order))]}
bins3 = {k: application(i) for k, i in three.items()}
rows = []
for v in T.FEATURES:
    row = {"feature": v}
    for k in three:
        c = bins3[k][v]
        p_ = float(pts[(pts.feature == v) & (pts.bin == c)].points.iloc[0])
        row[k] = f"{c.split(': ')[-1] if ': ' in c else c}: {p_:.0f}"
        row["_" + k] = p_
    rows.append(row)
tab = pd.DataFrame(rows)
tot = {k: sum(r["_" + k] for r in rows) for k in three}
tab = tab[["feature"] + list(three)]
tab.loc[len(tab)] = ["TOTAL (points)"] + [f"{tot[k]:.0f}" for k in three]
print(tab.to_string(index=False))
sc3 = {k: float(s_te[i]) for k, i in three.items()}
```
<!--output-->
```text
           feature           safe         median           risky
               age      30-40: 59      30-40: 59         <25: 33
        debt_ratio       <0.2: 66    0.3-0.4: 59     0.4-0.5: 51
        job_tenure        10+: 75        1-3: 46         3-6: 52
     annual_income     50000+: 73    missing: 54 40000-50000: 67
            amount 7000-12000: 57 7000-12000: 57 12000-20000: 55
       term_months      24-36: 59      24-36: 59       36-48: 57
     incidents_12m          0: 65          0: 65           1: 44
relationship_years       6-12: 66        3-6: 59         1-3: 53
           housing      lease: 53        own: 66       lease: 53
           purpose   personal: 52       auto: 59    personal: 52
    TOTAL (points)            625            583             519
```

```python hide
print("NUM score_safe", round(sc3["safe"], 0)); print("NUM score_median", round(sc3["median"], 0)); print("NUM score_risky", round(sc3["risky"], 0))
print("NUM sum_safe", round(tot["safe"], 0)); print("NUM sum_risky", round(tot["risky"], 0))
```
<!--output-->
```text
NUM score_safe 625.0
NUM score_median 583.0
NUM score_risky 519.0
NUM sum_safe 625.0
NUM sum_risky 519.0
```

The three scores are about 625, 583 and 519 points: the safe application collects favorable bins almost everywhere (a job tenure of ten years or more, an income above \$50,000, a debt ratio below 20%), while the risky one combines an age under 25, a payment incident and a debt ratio between 40 and 50%. Since the score is a scale of odds, the gap of 106 points between the first and the third represents $106/20=5.3$ PDOs, so odds **about 40 times** more favorable ($2^{5.3}\approx40$). The median application (583 points) corresponds to a probability of default of about 3.5%.

### 1.1.7 Declined applications: reject inference

Every scorecard is built on **accepted applications**, the ones whose outcome we know. Declined applications were never funded: we will never know whether they would have defaulted. Yet the score must apply to **all applicants**, including those the old policy would have declined. This is the problem of **reject inference**: a sample **selected** by the past policy gives a distorted picture of the population that applies.

Let us simulate it, since our data contain applications that would normally have been declined. Imagine an old policy that declines debt ratios above 50% and customers with more than one incident: it accepts about 88.5% of applicants. Let us build the scorecard on these accepted applicants only, then measure it on **all** the applicants of the test set:

```python hide-code
def policy(d):
    return (d["debt_ratio"] <= 0.5) & (d["incidents_12m"] <= 1)
acc = tr[policy(tr)]
Ga = T.Scorecard(acc)
res = pd.DataFrame({
    "scorecard built on": ["all applicants", "accepted only"],
    "AUC on all": [T.auc(y_te, -G.score(te)), T.auc(y_te, -Ga.score(te))],
    "mean announced PD": [G.predicted_pd(te).mean(), Ga.predicted_pd(te).mean()],
    "actual default": [y_te.mean(), y_te.mean()]}).round(4)
print(res.to_string(index=False))
t5 = T.woe_table(acc["debt_ratio"], acc["default_12m"], "debt_ratio")
```
<!--output-->
```text
scorecard built on  AUC on all  mean announced PD  actual default
    all applicants      0.7712             0.0593          0.0597
     accepted only      0.7156             0.0439          0.0597
```

```python hide
print("NUM share_accepted", round(float(policy(tr).mean()), 3)); print("NUM rate_accepted", round(float(acc.default_12m.mean()), 4))
print("NUM auc_acc", round(T.auc(y_te, -Ga.score(te)), 4)); print("NUM pd_acc", round(float(Ga.predicted_pd(te).mean()), 4))
print("NUM n_dti_5", int(t5.loc["5: 0.5-0.6", "count"])); print("NUM woe_dti_5", round(float(t5.loc["5: 0.5-0.6", "woe"]), 2))
```
<!--output-->
```text
NUM share_accepted 0.885
NUM rate_accepted 0.0449
NUM auc_acc 0.7156
NUM pd_acc 0.0439
NUM n_dti_5 20
NUM woe_dti_5 0.66
```

The scorecard built on the accepted applicants **announces 4.4% defaults** when the reality is 6.0%: it underestimates the risk of the full population by about a quarter, and its ranking power drops (an AUC of 0.716 against 0.771). The reason is visible in its bins: since almost no application with a high debt ratio was accepted, the bin from 50 to 60% contains only **20 loans**, no default, and receives a **positive** WOE (+0.66), as if these applications were safer than average. The model has seen nothing of what happens outside the acceptance zone: it **extrapolates** into the void.

What can we do? No method replaces an observation, but several are known:

- **Use external information**: the outcome of these applicants with *other* lenders, obtained from a credit bureau.
- **Parceling**: give the declined applicants a probability of default taken from the scorecard of the accepted ones, increased by a prudent factor, and add them to the sample with a weight; this assumes that declined applicants **resemble** accepted ones with a similar score, which is exactly the point in question.
- **Reweight** the accepted applicants so that they represent the full population, according to their probability of acceptance; this corrects little when some zones have **no** accepted applicant at all.
- **Deliberately accept** a small random sample of applications that would have been declined, at a controlled cost: this is the only route that supplies real data, and it has a real price for the bank and consequences for the customers concerned.

⚠️ **Honesty requires us to say it.** Reject inference reduces a bias by making assumptions that cannot be verified; it does not remove it. A scorecard built on accepted applicants must be **monitored** after it goes into production, when the acceptance policy changes, because that is when the population changes and the bias appears.

> ✅ **Key takeaways.**
> - A score is **odds written in points**: $\text{Score}=\text{offset}+\text{factor}\cdot\ln(\text{goods}/\text{bads})$, with factor = PDO/ln 2.
> - The framing (population, definition of default, observation and performance windows, split) decides what the score means; we avoid **data leakage** by keeping only what is known on the application date.
> - We **cut into bins** (enough people, enough bads, readable edges, a monotonic order when economic sense demands it), we replace each bin with its **WOE**, then we estimate a **logistic regression**; coefficients close to 1 correspond to the independent case (naive Bayes).
> - The scorecard is a **sum of points** by bin; the range of the points measures the influence of a feature.
> - Declined applicants are missing from the sample: a scorecard built on accepted ones underestimates the risk of the population that applies.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.
