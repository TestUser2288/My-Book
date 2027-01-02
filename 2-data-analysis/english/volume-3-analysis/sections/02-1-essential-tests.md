## 2.1 Essential tests and when to use them

A hypothesis test is a **procedure** for deciding whether a gap observed in a sample is large enough for us to stop believing that it comes from chance alone. This section gives the logic (a single one, valid for all tests), the five mistakes people make most often when reading a p-value, then the four tests an analyst uses most, and the decision tree for choosing among them.

### 2.1.1 One question, two hypotheses

Let us go back to the owner's email. We compare the share of buyers in group A (old subject line) and group B (new subject line). A test starts by writing down **two hypotheses** that exclude each other.

- The **null hypothesis**, written $H_0$, says "nothing is going on": the new subject line does not change the probability of buying. The two groups have the same true purchase rate, and the observed gap is only the luck of the draw.
- The **alternative hypothesis**, written $H_1$, says "something is going on": the true rates are different (a **two-sided** test, the default choice), or the rate of B is higher than that of A (a **one-sided** test, used only if you had decided in advance that a decrease would not matter at all).

The logic is that of a **trial**. The accused is presumed innocent ($H_0$); they are declared guilty ($H_1$) only if the evidence would be **very hard to explain** were they innocent. And an acquittal does not prove innocence: it only says that the evidence is not sufficient. This is the key to the chapter: *"not significant" does not mean "no effect"*.

> 💡 **Intuition.** A test answers this: "*If nothing were going on, would we often see a gap as large as the one I observed?*" If we would see one often, the gap proves nothing. If we would see one rarely, we have a reason to doubt $H_0$.

### 2.1.2 The p-value, without jargon

The **p-value** is the probability in that question: *if $H_0$ were true, what would be the probability of observing a gap at least as large as ours?* The smaller it is, the more surprising the gap is under $H_0$.

We can **build it without a formula**, through a thought experiment that the computer carries out in a second. If the new subject line changes nothing, then the label "A" or "B" stuck on each contact is arbitrary: we can **shuffle** the labels at random without changing the world. So we shuffle the 12,000 labels, recompute the gap in purchase rates, and start again 10,000 times. The share of shuffles that give a gap **at least as large as the real gap** is the p-value.

```python
rng = np.random.default_rng(1)
bought = email["purchase_7d"].values
is_b = (email["group"] == "B").values
observed_gap = bought[is_b].mean() - bought[~is_b].mean()
shuffles = np.empty(10000)
for k in range(10000):
    m = rng.permutation(bought)                   # shuffle the results: the A/B labels no longer mean anything
    shuffles[k] = m[:6000].mean() - m[6000:].mean()
p_perm = np.mean(np.abs(shuffles) >= abs(observed_gap))
print("observed gap:", round(observed_gap * 100, 2), "points | p-value by shuffling:", round(p_perm, 3))
```
<!--output-->
```text
observed gap: 0.47 points | p-value by shuffling: 0.161
```

```python hide
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.hist(shuffles * 100, bins=50, color=BLUE, alpha=0.75, edgecolor="white", linewidth=0.4)
ax.axvline(observed_gap * 100, color=ORANGE, lw=2); ax.axvline(-observed_gap * 100, color=ORANGE, lw=2, ls="--")
ax.set_xlabel("Gap in purchase rates B − A after shuffling the labels (points)"); ax.set_ylabel("Number of shuffles")
ax.text(observed_gap * 100 + 0.03, ax.get_ylim()[1] * 0.9, "observed gap", color=ORANGE, fontsize=9)
ax.set_title("If the subject line changed nothing: 10,000 gaps due to chance alone", loc="left")
fig.savefig("figures/ch02-shuffle.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Distribution of the gaps in purchase rates obtained by shuffling the labels A and B at random; the orange lines mark the gap actually observed and its opposite.](figures/ch02-shuffle.png)

The figure reads as follows: if the new subject line had no effect, gaps of the size of the observed one (the orange line) or larger would appear in about **16%** of the shuffles. That is not rare at all. The gap of 28 buyers is therefore **compatible with chance**, and the p-value is about 0.16.

We get a similar value with the **formula** of the test that compares two proportions (the $z$-test), which we will use from now on because it requires no simulation: we divide the observed gap by its standard error under $H_0$, which gives a statistic $z$; the p-value is then read from the normal distribution.

$$z=\frac{\hat p_B-\hat p_A}{\sqrt{\hat p\,(1-\hat p)\left(\frac1{n_A}+\frac1{n_B}\right)}},\qquad \hat p=\frac{x_A+x_B}{n_A+n_B}.$$

```python
res = O.two_proportions(175, 6000, 203, 6000)
print({k: round(float(v), 4) for k, v in res.items()})
```
<!--output-->
```text
{'pa': 0.0292, 'pb': 0.0338, 'gap': 0.0047, 'ci_low': -0.0016, 'ci_high': 0.0109, 'z': 1.4634, 'p': 0.1434}
```

The $z$-test gives $z=1.46$ and a p-value of **0.143**, close to the one from shuffling (0.16). The small difference is normal: shuffling approaches, by simulation, the **exact** calculation (that of Fisher's test, which gives 0.158), while the $z$-test replaces this calculation with a normal approximation. The gap is **0.47 points**, with a 95% confidence interval from **−0.16 to +1.09 points**: it contains zero.

> 📐 **Where does this formula come from?** Under $H_0$, both groups have the same rate $p$, which we estimate with the overall proportion $\hat p$ of buyers; the gap $\hat p_B-\hat p_A$ then has variance $p(1-p)(1/n_A+1/n_B)$ (the sum of the variances of two independent proportions). Divided by its standard deviation, it approximately follows a standard normal distribution (central limit theorem). The p-value is the probability that $|Z|$ exceeds the observed value.

### 2.1.3 The five misreadings of the p-value

The p-value is the most misunderstood object in statistics. Here are the five classic misreadings, to go over again before each report. Here, $p=0.143$.

1. **"There is a 14% chance that the subject line is useless."** False. The p-value is computed **assuming** that the subject line is useless: so it cannot give the probability of that hypothesis. It says: *if* the subject line is useless, *then* a gap at least this large happens in 14% of draws.
2. **"$p>0.05$, so there is no effect."** False, and it is the costliest mistake. A nonsignificant test says that the data **do not settle the question**. We will see in 2.2.2 that this experiment was **too small** to detect the real effect (which exists: it was built into the data).
3. **"$p<0.05$, so the effect is large."** False. With enough data, a tiny effect becomes "significant" (see below, 2.1.5). The p-value measures **surprise**, not **size**.
4. **"$p=0.049$ is a discovery, $p=0.051$ is not."** False. The 0.05 level is a convention; 0.049 and 0.051 say the same thing. Look at the gap and its confidence interval.
5. **"I tried ten tests and found one at 0.03: it is real."** Nothing allows you to say so. Out of twenty tests where nothing is going on, we expect **one**, on average, to be "significant" at 5%; this is the problem of **multiple comparisons**, covered in 2.2.5.

> ⚠️ **Pitfall.** In a report, never say "there is an x% chance that…" on the basis of a p-value. Say: "a gap at least this large would be observed in x% of cases if the two versions were equivalent" or, better, give the gap and its interval.

### 2.1.4 Type I and type II errors, significance level, and power

A test can be wrong in two ways, like a trial.

| | $H_0$ is true (nothing is going on) | $H_1$ is true (there is an effect) |
|---|---|---|
| **We reject $H_0$** | **Type I error** (false positive), probability $\alpha$ | Right decision (probability $1-\beta$: the **power**) |
| **We do not reject $H_0$** | Right decision | **Type II error** (false negative), probability $\beta$ |

The **significance level** $\alpha$ (very often 5%) is the probability of a false positive that we accept **in advance**: by setting $\alpha=5\%$, we commit to rejecting $H_0$ when the p-value is below 0.05. The **power** $1-\beta$ is the probability of detecting a real effect of a given size; the usual target is 80%. It depends on three things: the **size of the effect**, the **size of the sample**, and the level $\alpha$. The two errors pull against each other: for a given sample size, demanding fewer false positives (a smaller $\alpha$) costs power.

```python hide
x = np.linspace(-4, 6, 600)
shift = 0.004 / np.sqrt(2 * 0.032 * 0.968 / 6000)           # real effect (0.4 points) divided by the standard error of the gap (6,000 per group)
c = 1.96
power = 1 - stats.norm.cdf(c - shift) + stats.norm.cdf(-c - shift)
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.plot(x, stats.norm.pdf(x), color=MUTED, lw=1.5); ax.plot(x, stats.norm.pdf(x, shift), color=BLUE, lw=1.8)
ax.fill_between(x[x >= c], stats.norm.pdf(x[x >= c]), color=RED, alpha=0.35)
ax.fill_between(x[x <= -c], stats.norm.pdf(x[x <= -c]), color=RED, alpha=0.35)
between = (x >= -c) & (x <= c)
ax.fill_between(x[between], stats.norm.pdf(x[between], shift), color=ORANGE, alpha=0.35)
for s_ in (-c, c):
    ax.axvline(s_, color="black", lw=0.8, ls=":")
ax.text(-3.9, 0.33, "$H_0$:\nno effect", color=MUTED); ax.text(2.2, 0.36, "$H_1$: real effect", color=BLUE)
ax.text(-3.9, 0.075, "α (false\npositive),\nhalf in\neach tail", color=RED, fontsize=8); ax.text(-0.3, 0.07, "β (missed effect)", color=ORANGE, fontsize=8)
ax.set_xlabel("Test statistic z"); ax.set_yticks([]); ax.set_title("Two possible errors, on either side of the thresholds ±1.96", loc="left")
fig.savefig("figures/ch02-errors.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("power for an effect of 0.4 points and 6,000 per group:", round(power, 3))
```
<!--output-->
```text
power for an effect of 0.4 points and 6,000 per group: 0.238
```

![Two bell curves: that of H0 (no effect) and that of H1 (real effect of 0.4 points); the two red areas, beyond the thresholds −1.96 and +1.96, form the type I error, and the orange area is the type II error.](figures/ch02-errors.png)

The figure shows our case: if the new subject line really brings 0.4 points of extra purchases (the blue curve), the great majority of this curve stays **between the two thresholds**: the experiment **misses** the effect in about three cases out of four, because 6,000 people per group, with a purchase rate of 3%, are not enough to tell such a small gap from noise. We will compute this power in 2.2.2.

### 2.1.5 The confidence interval rather than the p-value alone, and why "significant" is not "important"

A p-value only says whether the gap is easy or hard to explain by chance. A **confidence interval** answers the question the owner cares about: "*by how much?*" It gives **the size of the effect and its uncertainty**, and it lets you read at a glance the test (is zero inside the interval?) **and** the importance (are the values in the interval large or small for the business?).

The test on email opens shows the opposite of the purchase test: the gap is **clear**.

```python
opens = email.groupby("group")["opened"].agg(["sum", "size"])
res_open = O.two_proportions(opens.loc["A", "sum"], opens.loc["A", "size"], opens.loc["B", "sum"], opens.loc["B", "size"])
print(f"opens A {res_open['pa']:.1%} | B {res_open['pb']:.1%} | gap {res_open['gap']*100:.2f} pts, "
      f"CI [{res_open['ci_low']*100:.2f}, {res_open['ci_high']*100:.2f}], p = {res_open['p']:.1e}")
```
<!--output-->
```text
opens A 21.8% | B 26.1% | gap 4.27 pts, CI [2.74, 5.79], p = 4.4e-08
```

The new subject line raises the open rate by **4.27 points** (from 21.8% to 26.1%), with an interval from 2.74 to 5.79 points: the effect is clearly established, and even the low end is a sizable increase. The p-value is tiny, but it says nothing about that size.

Conversely, a **significant** effect can be **negligible**. If we sent the email to two million people (one million per group) and the purchase rate went from 3.00% to 3.05%, the test would be significant… for a gain of **five hundredths of a point**.

```python
big = O.two_proportions(30000, 1_000_000, 30500, 1_000_000)
print(f"gap {big['gap']*100:.3f} points, CI [{big['ci_low']*100:.3f}, {big['ci_high']*100:.3f}], p = {big['p']:.3f}")
```
<!--output-->
```text
gap 0.050 points, CI [0.003, 0.097], p = 0.039
```

The p-value is 0.04: "significant". But the effect is worth five hundredths of a point, and the interval runs from 0.003 to 0.097 points: for our list of 12,000 contacts, that would make **6 more purchases** per mailing, and 12 at best. Whether this gain is worth the trouble depends on the number of mailings and on the cost of the change, not on the p-value. **Significant** answers "*is chance enough to explain the gap?*"; **important** answers "*does it matter to the business?*" You always need both.

> ✅ **Key takeaways.** Report **the gap, its confidence interval, and the p-value**, in that order. If all the values in the interval lead to the same decision, the p-value does not change it; if they lead to opposite decisions, you need more data.

### 2.1.6 The four tests you will use most

Almost all of an analyst's questions come down to four situations.

#### Comparing two proportions

This is the case of the purchase rate, the conversion rate, the return rate. The $z$-test above is the simplest. Two variants give almost the same result: the **chi-square test** (which is the square of $z$; here $\chi^2=2.14=z^2$, same p-value 0.143, provided you turn off the continuity correction that `scipy` applies by default to 2 × 2 tables) and **Fisher's exact test** (p-value 0.158), preferable when the counts are very small (fewer than 5 expected in a cell).

```python hide-code
tab = np.array([[175, 6000 - 175], [203, 6000 - 203]])
chi_ = stats.chi2_contingency(tab, correction=False)
print("chi-square:", round(chi_[0], 2), "| p =", round(chi_[1], 3), "| Fisher p =", round(stats.fisher_exact(tab)[1], 3))
```
<!--output-->
```text
chi-square: 2.14 | p = 0.143 | Fisher p = 0.158
```

#### Comparing two means

This is the case of the average order value by channel. **Welch's $t$-test** compares two means **without assuming** that the two groups have the same variance: it is the default choice. For the 2025 average order value of the website (\$101.63) and of the shop (\$103.08), the gap is \$1.45; the $t$ statistic is −0.94 and the p-value 0.345: the data show no difference. The 95% interval of the gap website − shop, from −\$4.5 to +\$1.6, says what remains possible: if there is a difference, it hardly exceeds \$4 or \$5. Student's $t$-test (which assumes equal variances) gives 0.344 here: almost the same thing, but Welch costs nothing and avoids the error when the variances differ.

```python hide-code
o25 = orders[orders["order_date"] >= "2025-01-01"]
pa_, pb_ = o25.loc[o25["channel"] == "Website", "order_value"], o25.loc[o25["channel"] == "Shop", "order_value"]
w_ = stats.ttest_ind(pa_, pb_, equal_var=False)
ci_ = w_.confidence_interval()
print("average order Website", round(pa_.mean(), 2), "| Shop", round(pb_.mean(), 2), "| Welch t =", round(w_.statistic, 2), ", p =", round(w_.pvalue, 3), "| Student p =", round(stats.ttest_ind(pa_, pb_).pvalue, 3), "| Mann-Whitney p =", round(stats.mannwhitneyu(pa_, pb_).pvalue, 3))
print("gap Website − Shop:", round(pa_.mean() - pb_.mean(), 2), "dollars | 95% CI (Welch): from", round(ci_.low, 1), "to", round(ci_.high, 1))
```
<!--output-->
```text
average order Website 101.63 | Shop 103.08 | Welch t = -0.94 , p = 0.345 | Student p = 0.344 | Mann-Whitney p = 0.447
gap Website − Shop: -1.45 dollars | 95% CI (Welch): from -4.5 to 1.6
```

#### Comparing skewed distributions

Amounts are skewed (Volume I, section 1.1): a few large orders pull the mean up. There are two options. The **Mann-Whitney test** compares **ranks** rather than values: it asks whether a value drawn at random from one group tends to be larger than a value drawn from the other. The **bootstrap** recomputes the gap between means on thousands of resamples of the observed data, which gives an interval without any assumption about the shape of the distribution. For the website and shop orders, Mann-Whitney gives $p=0.447$, the same conclusion as Welch.

#### Comparing paired measurements

When the two series concern **the same units** (the same days, the same customers before and after), we do not compare two independent groups: we compute the **difference for each unit**, then test whether its mean is zero (**paired $t$-test**, or **Wilcoxon test**, which works on ranks, if a few differences are extreme; it does assume, however, that the differences are roughly symmetric). Example: the number of orders **on the website and in the shop, day by day** in 2025. The two series share the season and the day of the week; by comparing day by day, we neutralize these common effects.

```python
by_day = orders[orders["order_date"] >= "2025-01-01"].groupby(["order_date", "channel"]).size().unstack(fill_value=0)
t_pair = stats.ttest_rel(by_day["Website"], by_day["Shop"])
t_ind = stats.ttest_ind(by_day["Website"], by_day["Shop"], equal_var=False)
wil = stats.wilcoxon(by_day["Website"], by_day["Shop"])
print("mean per day: Website", round(by_day["Website"].mean(), 2), "| Shop", round(by_day["Shop"].mean(), 2))
print("unpaired t (for comparison):", round(t_ind.statistic, 2))
print("paired t:", round(t_pair.statistic, 2), "| p-value:", f"{t_pair.pvalue:.1e}", "| Wilcoxon:", f"{wil.pvalue:.1e}")
```
<!--output-->
```text
mean per day: Website 16.65 | Shop 14.91
unpaired t (for comparison): 3.55
paired t: 6.04 | p-value: 3.8e-09 | Wilcoxon: 2.5e-08
```

The website receives on average 1.74 more orders per day than the shop (16.65 against 14.91); the gap is highly significant (p of the order of $10^{-9}$). An unpaired test, which would ignore the fact that these are the same days, would be less powerful: here it gives $t=3.55$ instead of 6.04, because the variation due to the calendar is added to the noise. On a smaller sample, this loss could be enough to miss the gap.

### 2.1.7 A decision tree for choosing your test

Two questions are enough to find the right test: **which variable** are you measuring, and **on which groups**?

| What you compare | Groups | Default test | If the conditions are not met |
|---|---|---|---|
| A **proportion** (purchase, return, conversion) | 2 independent groups | $z$-test of two proportions (or chi-square) | Fisher if the counts are small |
| A proportion, **several categories** | 2 categorical variables | chi-square test of independence | Fisher, or merge the rare categories |
| A **mean** (order value, duration) | 2 independent groups | Welch's $t$ | Mann-Whitney or bootstrap if very skewed and a small sample |
| A mean | 3 groups or more | ANOVA | Kruskal-Wallis |
| A mean, **same units** (before/after, day by day) | 2 paired measurements | paired $t$ | Wilcoxon |
| The relationship between **two numeric variables** | a single population | correlation (section 2.3) | Spearman if nonlinear or with extreme values |

> 🧭 **In practice.** With more than a few hundred observations per group, Welch's test, the $z$-test, and the chi-square test most often give the same conclusion as their "robust" variants. Do not waste time hesitating between them: spend it on **checking that the test answers the right question** (who is compared with whom, on which unit, over what period?).

> 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.
