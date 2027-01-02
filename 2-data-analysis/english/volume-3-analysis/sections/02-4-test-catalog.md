## 2.4 ➕ Going further: catalog of statistical tests

This section is a **pocket catalog**. For each classic test: the question it answers, its conditions of use, an example run on the shop's data, and the way to read the result. Section 2.1 presented four of them; here we add the chi-square test, the ANOVA with its post hoc test, and the normality tests, and we gather everything in a table for choosing.

### 2.4.1 The table for choosing

Each row gives a test, the question it asks, and what to turn to when its conditions are not met.

| Test | Question | Variable(s) | Main conditions | Robust alternative |
|---|---|---|---|---|
| Student's / Welch's $t$ | Do two means differ? | numeric, 2 independent groups | no extreme values, or $n$ large enough | Mann-Whitney, bootstrap |
| Paired $t$ | Is the mean of the differences zero? | numeric, paired measurements | no extreme differences, or $n$ large enough | Wilcoxon (roughly symmetric differences), bootstrap |
| $z$-test of two proportions | Do two rates differ? | binary, 2 groups | expected counts ≥ 5 per cell | Fisher |
| Chi-square test of independence | Are two categorical variables related? | 2 categorical | expected counts ≥ 5 per cell | Fisher, merge categories |
| Chi-square goodness-of-fit test | Does the observed breakdown follow a given one? | 1 categorical | expected counts ≥ 5 | exact test |
| One-way ANOVA | Do several means differ? | numeric, 3 groups or more | similar variances, roughly normal residuals | Kruskal-Wallis |
| Mann-Whitney | Does one group tend to have larger values? | numeric or ordinal, 2 groups | no condition on the shape (but it compares medians only if the two distributions have the same shape) | — |
| Shapiro-Wilk | Are the data compatible with a normal distribution? | numeric | moderate sample | quantile-quantile plot |

> ⚠️ **Pitfall.** All these tests assume **independent** observations (a person counts only once, a day does not depend on the one before); for paired tests, it is the **pairs** that must be independent. This condition matters more than the shape of the distribution, and it is the one most often violated: time series, customers who come back several times, sessions of the same visitor.

### 2.4.2 Student, Welch, and the normality test

In 2.1.6, we compared the average order value of the website and of the shop with Welch's $t$. The **Shapiro-Wilk** test checks the normality condition: its null hypothesis is that the data **are** normal. Here we apply it to 500 orders picked at random.

```python
values = orders.loc[orders["order_date"] >= "2025-01-01", ["channel", "order_value"]]
sample = values.loc[values["channel"] == "Website", "order_value"].sample(500, random_state=1)
w1, q1 = stats.shapiro(sample); w2, q2 = stats.shapiro(np.log(sample))
print(f"Shapiro, order values: W = {w1:.3f}, p = {q1:.0e} | logarithm of order values: W = {w2:.3f}, p = {q2:.0e}")
```
<!--output-->
```text
Shapiro, order values: W = 0.833, p = 2e-22 | logarithm of order values: W = 0.972, p = 3e-08
```

In both cases the p-value is tiny (of the order of $10^{-22}$ for the amounts, $10^{-8}$ for their logarithm): order values are **not** normal, nor even log-normal. Should we give up on the $t$-test? No: with thousands of observations per group, the **central limit theorem** makes the **mean** approximately normal even when the data are not. It is not the normality test that decides, but the **size of the sample** and the presence of extreme values. For small samples, look at a histogram and a quantile-quantile plot instead, and prefer a nonparametric test or a bootstrap.

> 💡 **Intuition.** A normality test on a large sample almost always rejects, because it detects tiny departures from the normal distribution. On a small sample, it detects almost nothing. It is a poor answer to the question we are really asking: "*is my $t$-test reliable?*"

### 2.4.3 The chi-square tests of independence and goodness of fit

The **chi-square test of independence** tests the relationship between two **categorical** variables: it compares the observed contingency table with the one we would get if the two variables were independent. Example: does the **return rate** depend on the sales channel?

```python
l25 = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
l25 = (l25[l25["order_date"] >= "2025-01-01"]
       .assign(returned=lambda t: t["line_id"].isin(returns["line_id"]).astype(int)))
table = pd.crosstab(l25["channel"], l25["returned"])
chi, p, dof, _ = stats.chi2_contingency(table)
print(table.assign(rate=(table[1] / table.sum(axis=1)).round(4)).to_string())
print("chi-square:", round(chi, 1), "| df:", dof, "| p =", f"{p:.0e}",
      "| Cramér's V:", round(np.sqrt(chi / table.values.sum()), 3))
```
<!--output-->
```text
returned      0     1    rate
channel                      
Shop      12192   419  0.0332
Social     3060   228  0.0693
Website   12699  1229  0.0882
chi-square: 342.5 | df: 2 | p = 4e-75 | Cramér's V: 0.107
```

The return rates are **3.3%** in the shop, **6.9%** on social media, and **8.8%** on the website. The chi-square (342.5, two degrees of freedom) rejects independence with a p-value of the order of $10^{-75}$. **Cramér's V** (0.11 here) measures the **strength** of the relationship, between 0 and 1: the relationship is clear, but of modest strength (the channel does not explain everything: product category, price, and season play a part too).

The **chi-square goodness-of-fit test** compares an **observed** breakdown with an **expected** one. Are the 2025 orders spread evenly over the seven days of the week?

```python
dates25 = pd.to_datetime(orders.loc[orders["order_date"] >= "2025-01-01", "order_date"])
per_day = dates25.dt.dayofweek.value_counts().sort_index()
fit = stats.chisquare(per_day.values)
print("orders per day (Monday → Sunday):", per_day.values.tolist(),
      "| chi-square:", round(fit.statistic, 1), "| p =", f"{fit.pvalue:.0e}")
```
<!--output-->
```text
orders per day (Monday → Sunday): [1765, 1692, 1788, 1805, 2077, 2607, 1212] | chi-square: 578.4 | p = 1e-121
```

The breakdown is obviously not even: Saturday (2,607 orders) weighs more than twice as much as Sunday (1,212). The **built-in truth** (Saturday +40%, Sunday −35%) can be read in the counts. Here the test teaches us nothing that the eye does not see: it becomes useful when the breakdown is subtler, or when you need to **quantify** the gap to a reference breakdown.

### 2.4.4 ANOVA and Tukey's post hoc test

**ANOVA** (analysis of variance) extends the $t$-test to **three groups or more**: it asks whether **at least one** mean differs from the others. It compares the variation **between** the groups with the variation **within** the groups: if the first is large relative to the second, the groups differ. Example: does the **amount of an order line** depend on the product category?

```python
cat = l25.merge(products[["product_id", "category"]], on="product_id")
groups = [g["amount"] for _, g in cat.groupby("category")]
f = stats.f_oneway(*groups)
print(cat.groupby("category")["amount"].agg(lines="size", mean="mean", median="median").round(1).to_string())
print("ANOVA: F =", round(f.statistic, 1), "| p =", f.pvalue, "| Kruskal-Wallis p =", stats.kruskal(*groups).pvalue)
gm = cat["amount"].mean()
between = sum(len(g) * (g.mean() - gm) ** 2 for g in groups)
print("share of variance explained (eta²):", round(between / ((cat["amount"] - gm) ** 2).sum(), 3))
```
<!--output-->
```text
            lines  mean  median
category                       
Bath         3675  32.0    26.7
Cookware     5141  45.4    40.1
Décor        5897  43.9    30.8
Garden       5393  65.6    55.1
Home         5300  57.5    50.4
Stationery   4421  12.8    10.2
ANOVA: F = 1096.0 | p = 0.0 | Kruskal-Wallis p = 0.0
share of variance explained (eta²): 0.155
```

The mean of a line ranges from **\$12.8** (stationery) to **\$65.6** (garden); the ANOVA gives $F=1{,}096$ and a p-value displayed as 0 (in reality, too small for the computer: below $10^{-300}$); the Kruskal-Wallis test, which works on ranks, reaches the same conclusion. About **16%** of the variance of the amounts is explained by the category (the $\eta^2$ of the ANOVA).

ANOVA says **that there is** a difference, not **between which groups**. To find out, we compare the groups **two by two**, but with a **correction**: with six categories, we make 15 comparisons, and without a correction we would have, even if all the means were equal, more than one chance in three of finding a "significant" one by luck. **Tukey's test** compares all the pairs while keeping an overall risk of 5%.

```python
from statsmodels.stats.multicomp import pairwise_tukeyhsd
tk = pairwise_tukeyhsd(cat["amount"], cat["category"])
tab = pd.DataFrame(tk._results_table.data[1:], columns=tk._results_table.data[0])
print("pairs compared:", len(tab), "| pairs different at 5%:", int(tab["reject"].sum()))
print(tab.loc[~tab["reject"], ["group1", "group2", "meandiff", "p-adj"]].to_string(index=False))
```
<!--output-->
```text
pairs compared: 15 | pairs different at 5%: 14
  group1 group2  meandiff  p-adj
Cookware  Décor   -1.5058  0.328
```

Out of 15 pairs, **14** differ; the only pair whose difference is not demonstrated is **cookware against décor** (a gap of \$1.5, p = 0.33).

> ⚠️ **Pitfall.** Tukey's test (like ANOVA) assumes that the groups have **similar** spreads. This is not the case here: the standard deviation ranges from \$10 (stationery) to \$62 (garden), and the common spread used by Tukey is too large for cookware and décor. If we compare the pairs with Welch tests corrected by Holm, **all 15 pairs** differ, this one included (p = 0.005). "Not demonstrated" therefore depended on the test chosen; and \$1.5 is still a small gap.

Conversely, the same ANOVA on the **order value by channel** (shop, website, social media) gives $F=0.45$ and $p=0.64$: no difference demonstrated between channels, and Tukey's test rejects no pair.

```python hide-code
from itertools import combinations
by_cat = {k: g["amount"] for k, g in cat.groupby("category")}
print("standard deviation of the lines by category:", {k: round(float(v.std()), 1) for k, v in by_cat.items()})
pw = O.holm([stats.ttest_ind(by_cat[u], by_cat[v], equal_var=False).pvalue for u, v in combinations(by_cat, 2)])
print("pairwise Welch, adjusted p (Holm): pairs different at 5%:", int((pw < 0.05).sum()), "out of", len(pw), "| largest adjusted p (cookware, décor):", round(pw.max(), 3))
values_by_channel = [g["order_value"] for _, g in orders[orders["order_date"] >= "2025-01-01"].groupby("channel")]
fc = stats.f_oneway(*values_by_channel)
tc = pairwise_tukeyhsd(orders.loc[orders["order_date"] >= "2025-01-01", "order_value"], orders.loc[orders["order_date"] >= "2025-01-01", "channel"])
print("order value across the three channels: F =", round(fc.statistic, 2), ", p =", round(fc.pvalue, 3), "| pairs rejected by Tukey:", int(tc.reject.sum()))
```
<!--output-->
```text
standard deviation of the lines by category: {'Bath': 23.7, 'Cookware': 25.3, 'Décor': 31.4, 'Garden': 62.4, 'Home': 48.8, 'Stationery': 10.4}
pairwise Welch, adjusted p (Holm): pairs different at 5%: 15 out of 15 | largest adjusted p (cookware, décor): 0.005
order value across the three channels: F = 0.45 , p = 0.639 | pairs rejected by Tukey: 0
```

### 2.4.5 Mann-Whitney and Wilcoxon

The **Mann-Whitney** test (or Wilcoxon-Mann-Whitney) compares **two independent groups** without assuming any shape: it uses ranks. Example: does the number of orders per day differ between promotion days (153 days) and the others (943 days)?

```python
promo = days.loc[days["promo_active"] == 1, "order_count"]
normal = days.loc[days["promo_active"] == 0, "order_count"]
print("mean:", round(promo.mean(), 1), "against", round(normal.mean(), 1),
      "| median:", promo.median(), "against", normal.median(),
      "| Mann-Whitney p =", round(stats.mannwhitneyu(promo, normal).pvalue, 3))
```
<!--output-->
```text
mean: 35.4 against 32.8 | median: 31.0 against 30.0 | Mann-Whitney p = 0.029
```

Promotion days have 35.4 orders on average against 32.8 on the other days (medians 31 and 30), and the test gives $p=0.029$: significant, but the **raw gap** (+8%) is well below the real effect of the promotion (+18%), because promotions fall mostly in slack periods (section 2.3.6). This example is a reminder of the limit of any test that is **neither paired nor adjusted**: it compares days that also differ by season. The **Wilcoxon test** for paired samples (2.1.6) is its counterpart for measurements on the same units.

> ✅ **Key takeaways.** Choose the test from **three questions**: which variable (binary, numeric, categorical)? How many groups? Are the groups independent or paired? Then check the **independence** of the observations, the **size** of the counts, and the **extreme values**. Most "robust" tests give the same conclusion as their classic version on large samples: the real difficulty is asking the right question.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercise 2.12.
