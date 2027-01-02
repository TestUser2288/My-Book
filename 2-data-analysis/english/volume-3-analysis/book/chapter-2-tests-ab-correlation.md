# Chapter 2: Hypothesis Tests, A/B Tests, and Correlation

> "An observed gap is a question, not an answer."

On Monday morning, the owner arrives with a feeling of victory.

"Last week's email, the one with the new subject line: **3.4% purchases against 2.9%** for the old one. We keep it for all our campaigns, right?"

You look at the numbers. 3.4 is larger than 2.9. But 12,000 people received the email, and each group has 6,000 contacts: out of 6,000 contacts, 2.9% makes 175 buyers, and 3.4% makes 203. The difference is **28 buyers**. Did the new subject line make them buy, or did the luck of the draw, from one group to the other, happen to place 28 more buyers on one side?

That is the question of this chapter, and it is the most frequent one in an analyst's whole life: **is an observed gap real, or is it noise?** We answer with three families of tools.

- **Hypothesis tests** (section 2.1) give a disciplined way of saying "this gap is hard to reconcile with chance" or "this gap could very well be chance", and of **not confusing** the two.
- **A/B tests** (section 2.2) are hypothesis tests applied to an **experiment**: we compare two versions (an email subject line, a checkout page) by showing them to groups drawn at random. It is the safest setting for talking about a **cause**.
- **Correlation** (section 2.3) measures the relationship between two observed variables. It is a tool for exploring; it says nothing about the cause, and we will see how a high figure can mislead.

Two optional sections complete the chapter: a **catalog of the classic tests** (2.4), and the **power** of a test, that is, the sample size you need to have a chance of seeing what you are looking for (2.5).

## The path through this chapter

- **2.1 Essential tests and when to use them**: null hypothesis, p-value (and the five ways to misunderstand it), type I and type II errors, confidence interval, and a decision tree for choosing your test.
- **2.2 A/B tests: design and reading the results**: prepare a test before launching it, read the email test (not significant… and why), check the split of the groups on the checkout page test, avoid the traps (peeking, comparing ten subgroups), decide, and report.
- **2.3 Correlation analysis**: Pearson, Spearman, Kendall, scatter plots, spurious correlation, time series, and the (cautious) step from correlation to cause.
- **➕ 2.4 Catalog of statistical tests**: a table for choosing, and one worked example for each classic test.
- **➕ 2.5 Power analysis and sample size**: how many people to survey or observe, how long to wait.

> 💡 **The thread of the chapter.** A test does not say "this effect is true" or "false". It answers a narrower question: *if nothing were going on, would we often see a gap this large?* The answer only makes sense if the experiment was well designed, large enough, and read only once.

## The data of this chapter

> 📦 **The data.** Everything is **simulated** (see the docstring of `build/analysis_data_a3.py`) and already clean, and the **built-in truth** is known; we will reveal it after each analysis, so that you can judge what the method recovers and what it misses.

- `ab_email.csv`: 12,000 contacts of a mailing list (half of them customers, half of them contacts who have never bought), split at random between subject line **A** (old) and **B** (new); for each one, the open, the click, the purchase within 7 days, and its amount.
- `ab_site.csv`: about 38,600 website sessions over three weeks in June, with the old checkout page (**A**) or the new one (**B**), the device used, and whether the session led to an order.
- `daily_activity.csv`: the shop's 1,096 days, with orders, revenue, temperature, rain, the day's promotion, and advertising spend.
- The shop's tables (`orders.csv`, `order_lines.csv`, `returns.csv`, `products.csv`) for the examples in the catalog of tests.


A reminder of the basics this chapter needs: the standard error, the confidence interval of a mean and of a proportion, and the difference between correlation and causation (Volume I, sections 1.3.3, 1.3.4, and 1.4).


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

```text
chi-square: 2.14 | p = 0.143 | Fisher p = 0.158
```

#### Comparing two means

This is the case of the average order value by channel. **Welch's $t$-test** compares two means **without assuming** that the two groups have the same variance: it is the default choice. For the 2025 average order value of the website (\$101.63) and of the shop (\$103.08), the gap is \$1.45; the $t$ statistic is −0.94 and the p-value 0.345: the data show no difference. The 95% interval of the gap website − shop, from −\$4.5 to +\$1.6, says what remains possible: if there is a difference, it hardly exceeds \$4 or \$5. Student's $t$-test (which assumes equal variances) gives 0.344 here: almost the same thing, but Welch costs nothing and avoids the error when the variances differ.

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


## 2.2 A/B tests: design and reading the results

An A/B test is an **experiment**: we draw at random who sees version A and who sees version B, then we compare a measured result. The random draw is what gives an A/B test a strength that no correlation will ever have: since the two groups differ, on average, **only** in the version they saw, a gap that is not due to chance is **caused** by the version. This section explains how to prepare a test, how to read the shop's two tests (the email one, which does not conclude, and the checkout page one, whose split is suspicious), the traps that make tests lie, and how to decide.

### 2.2.1 Design before you launch

Most failed tests had failed **before** they were launched. Six decisions, to be written down **before** looking at any result, make up the **design sheet**.

| Decision | Question to settle | Example (email) |
|---|---|---|
| **The hypothesis** | What do we expect, and why? | A shorter subject line increases opens and purchases |
| **The unit** | Who is drawn at random? | The contact (one address), not the email or the session |
| **The primary metric** | A single deciding metric | Purchase within 7 days (not the open, which is only a means) |
| **The guardrail metrics** | What must not get worse | Unsubscribe rate, returns |
| **The size and the duration** | How many contacts, how long, fixed **in advance** | Computed in 2.5 for a minimum effect that matters |
| **The decision rule** | What do we do depending on the result? | Roll out if the confidence interval excludes zero **and** the effect exceeds 0.3 points |

Three principles govern them.

- **The random draw is the only real protection.** If you give version B "to loyal customers" and version A "to the others", you are no longer testing the version: you are comparing two populations. The draw must be made by a random process (a hash function applied to the identifier does the job very well), never "every other day" or "new customers against old ones".
- **One primary metric, chosen in advance.** If you look at ten metrics on which nothing is going on, you have about a 40% chance of seeing at least one come out significant by chance (if they are independent; 2.1.3, fifth misreading). The other metrics are there to **understand**, not to **conclude**.
- **The size is fixed before, not during.** Stopping a test "as soon as it is significant" is the surest way to produce false positives (2.2.6).

> ⚠️ **Pitfall.** An A/B test demonstrates a cause only for **the population that was drawn** and **during the test period**. A result obtained in June on June's visitors does not carry over to the January sales without some thought.

### 2.2.2 Reading the email test

The email was sent to 12,000 contacts drawn at random. Three metrics are available; the one that counts (the primary metric) is the 7-day purchase. We compute all three to see how the test reads.

```python
rows = []
for name, col in [("open", "opened"), ("click", "clicked"), ("7-day purchase", "purchase_7d")]:
    t = email.groupby("group")[col].agg(["sum", "size"])
    r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
    rows.append([name, f"{r['pa']:.2%}", f"{r['pb']:.2%}", f"{r['gap']*100:+.2f}",
                 f"[{r['ci_low']*100:+.2f}, {r['ci_high']*100:+.2f}]", f"{r['p']:.4f}"])
print(pd.DataFrame(rows, columns=["metric", "A", "B", "gap (pts)", "95% CI", "p"]).to_string(index=False))
```
<!--output-->
```text
        metric      A      B gap (pts)         95% CI      p
          open 21.82% 26.08%     +4.27 [+2.74, +5.79] 0.0000
         click  3.88%  4.88%     +1.00 [+0.27, +1.73] 0.0075
7-day purchase  2.92%  3.38%     +0.47 [-0.16, +1.09] 0.1434
```

We read it line by line, **starting with the primary metric**: **purchases** go from 2.92% to 3.38% (+0.47 points), but the confidence interval, from −0.16 to +1.09 points, **contains zero** and the p-value is 0.143: the test **does not conclude**. **Opens** and **clicks**, on the other hand, clearly increase (+4.27 and +1.00 points): the new subject line attracts more opens and clicks, but this has not been demonstrated for purchases. (A p-value displayed as 0.0000 is not zero: it is below 0.0001.)

> ⚠️ **Pitfall.** In real life, be wary of the **open** rate: some email programs load images automatically, which counts as opened messages that nobody has read. Clicks and purchases are safer measures.

> 💡 **Intuition.** "Not significant" reads: *I cannot say whether the subject line changes purchases*. It is neither "it changes nothing" nor "it changes a little". The useful question becomes: *could the experiment have seen the effect I care about?* That is the question of **power**.

#### Could this test have seen anything?

The data are simulated and the **built-in truth** is known: the new subject line really does raise the purchase rate, from **3.0% to 3.4%**, that is, by 0.4 points. Should an experiment with 6,000 contacts per group have seen it? We measure this by simulation: we replay the experiment 4,000 times with these two true rates, and count the share of experiments that conclude.

```python
rng = np.random.default_rng(1)
power = O.simulated_power(rng, 0.030, 0.034, 6000)
n_required = O.size_two_proportions(0.030, 0.034)
print("share of experiments that detect the real effect:", round(power, 3))
print("sample size per group for 80% power:", round(n_required))
```
<!--output-->
```text
share of experiments that detect the real effect: 0.236
sample size per group for 80% power: 30387
```

The **power** of this test is about **24%**: even if the new subject line does bring 0.4 points, three experiments out of four will not conclude. To have an 80% chance of seeing it, we would have needed about **30,400 contacts per group**, more than five times what the list allowed. So the test did not fail because the effect did not exist, but because the effect was **too small for this sample size**.

> ✅ **Key takeaways.** Before launching a test, compute the **size required** for the minimum effect that would matter to the business (2.5). If the list is too small, do not launch the test as it is: it would have little chance of concluding. And if a nonsignificant test is already behind you, compute the power **afterwards for an effect that matters** (not for the observed effect), to say what the test could have seen.

### 2.2.3 The amount: a heavy tail

The owner also asks: "And in dollars? Do the customers of the new subject line spend more?" The **purchase amount per contact** is a difficult measure: 97% of contacts do not buy, and those who do spend very unequal amounts.

```python
buyers = email[email["purchase_7d"] == 1]
print(email.groupby("group")["amount_7d"].agg(mean="mean", median="median").round(3).T.to_string())
print(buyers.groupby("group")["amount_7d"].agg(buyers="size", mean="mean", median="median").round(1).T.to_string())
```
<!--output-->
```text
group       A      B
mean    2.722  3.093
median  0.000  0.000
group       A      B
buyers  175.0  203.0
mean     93.3   91.4
median   69.3   71.6
```

Per contact, the **mean** is \$2.72 for A and \$3.09 for B; the **median** is zero in both groups (most contacts spend nothing). Among buyers only (175 and 203), the mean is \$93.3 and \$91.4: the observed order value **is not higher** with B. If the amount per contact seems higher, it is only because there are more buyers, and that difference has not been demonstrated. (A caution: the buyers of A and those of B were not drawn at random, since the subject line may change **who** buys; only the comparison per contact keeps the strength of the experiment.)

Three methods give the same conclusion, with different assumptions.

```python
a, b = (email.loc[email["group"] == g, "amount_7d"].values for g in ("A", "B"))
rng = np.random.default_rng(1)
boot = np.array([rng.choice(b, 6000).mean() - rng.choice(a, 6000).mean() for _ in range(3000)])
welch, mw = stats.ttest_ind(b, a, equal_var=False), stats.mannwhitneyu(b, a)
print("gap between means:", round(b.mean() - a.mean(), 2), "dollars")
print("Welch p =", round(welch.pvalue, 3), "| Mann-Whitney p =", round(mw.pvalue, 3))
print("bootstrap, 95% CI:", np.percentile(boot, [2.5, 97.5]).round(2))
```
<!--output-->
```text
gap between means: 0.37 dollars
Welch p = 0.324 | Mann-Whitney p = 0.141
bootstrap, 95% CI: [-0.39  1.09]
```

```text
share of the 120 largest amounts (1% of contacts) in the total: 0.595
```

The gap between means (+\$0.37 per contact) has a confidence interval from −\$0.39 to +\$1.09 and p-values of 0.32 (Welch) and 0.14 (Mann-Whitney): we can conclude nothing about the amount. (With 97% zeros, the Mann-Whitney test mostly compares the shares of buyers: its p-value is almost that of the test of proportions, 0.143.) The amount per contact is a **heavy-tailed** variable: with the two groups combined, **the 120 contacts who spend the most (1% of the sample) make up 60% of the dollars**. A few very large orders can tip a mean; that is why we first test the **proportion of buyers**, which is more stable, and treat the amount with caution (bootstrap, median among buyers, or capping of extreme values).

### 2.2.4 The checkout page test: check the split first

The second experiment is about the website's new checkout page, tested in June on about 38,600 sessions. The intended split was **50/50**. Before comparing conversions, a common-sense check: **is the observed split really 50/50?**

```python
counts = site["group"].value_counts().sort_index()
chi = stats.chisquare(counts.values)
print(counts.to_dict(), "| share of B:", round(counts["B"] / counts.sum(), 4))
print("chi-square against a 50/50 split:", round(chi.statistic, 1), "| p =", f"{chi.pvalue:.1e}")
```
<!--output-->
```text
{'A': 20048, 'B': 18574} | share of B: 0.4809
chi-square against a 50/50 split: 56.3 | p = 6.4e-14
```

We have 20,048 sessions for A and 18,574 for B: **48.1% of B** instead of 50%. The gap of 1,474 sessions is no accident: the chi-square test gives $\chi^2=56$ and a p-value of $6\times10^{-14}$. This is a **sample ratio mismatch** (SRM): somewhere in the chain, from the random draw to the recording, sessions of B were lost, and the groups we analyze are no longer those the draw had formed.

> ⚠️ **Pitfall.** A sample ratio mismatch makes the result suspect, whatever the observed conversion: the mechanism that made sessions of B "disappear" (here, as we will learn at the end, a filter) may just as well have removed sessions that convert badly or well. **Do not read the result before you have explained the mismatch.** In practice, check the split overall **and** by device, by day, by traffic source, to locate where the sessions are missing.

So we locate the mismatch. The breakdown of sessions by device differs between the groups:

```python
tab = pd.crosstab(site["device"], site["group"])
chi_dev = stats.chi2_contingency(tab)
print(tab.to_string())
print((tab / tab.sum()).round(3).to_string())
print("chi-square of independence, device × group:", round(chi_dev[0], 1), "| p =", f"{chi_dev[1]:.1e}")
```
<!--output-->
```text
group        A      B
device               
desktop   7195   5768
mobile   11688  11625
tablet    1165   1181
group        A      B
device               
desktop  0.359  0.311
mobile   0.583  0.626
tablet   0.058  0.064
chi-square of independence, device × group: 101.3 | p = 1.0e-22
```

**Desktop** sessions are missing in group B (5,768 against 7,195 in A, while on mobile the groups are almost equal). Desktops make up 31.1% of B's sessions against 35.9% of A's, so the groups no longer have the same composition. **The built-in truth**: a bot filter was applied to group B only and removed about 20% of its desktop sessions. In this simulation, the sessions removed were picked at random, so the conversion rate of the remaining desktop sessions is unchanged. (A real filter would mostly remove bots, which never buy, and would therefore inflate B's conversion.) But group B now contains **a larger share of mobile sessions**, which convert slightly better than desktop ones here: the overall comparison is distorted by the **mix**.

### 2.2.5 Overall effect, effect by device, multiple comparisons

Let us read the conversions all the same, knowing the limit of the test.

```python
t = site.groupby("group")["ordered"].agg(["sum", "size"])
g = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
print(f"overall: A {g['pa']:.2%} | B {g['pb']:.2%} | gap {g['gap']*100:+.2f} pts, "
      f"CI [{g['ci_low']*100:+.2f}, {g['ci_high']*100:+.2f}], p = {g['p']:.3f}")
```
<!--output-->
```text
overall: A 3.53% | B 3.70% | gap +0.17 pts, CI [-0.21, +0.54], p = 0.379
```

Overall, B converts at 3.70% against 3.53% for A: +0.17 points, with an interval from −0.21 to +0.54 points and a p-value of 0.38: **nothing demonstrated**. The curious analyst then looks **by device** (and sees something appear).

```python
rows, pvals = [], []
for dev in ["mobile", "desktop", "tablet"]:
    x = site[site["device"] == dev].groupby("group")["ordered"].agg(["sum", "size"])
    r = O.two_proportions(x.loc["A", "sum"], x.loc["A", "size"], x.loc["B", "sum"], x.loc["B", "size"])
    rows.append([dev, int(x["size"].sum()), r["gap"] * 100, r["ci_low"] * 100, r["ci_high"] * 100, r["p"]])
    pvals.append(r["p"])
res = pd.DataFrame(rows, columns=["device", "sessions", "gap (pts)", "CI low", "CI high", "raw p"])
res["adjusted p (Holm)"] = O.holm(pvals)
print(res.round(3).to_string(index=False))
```
<!--output-->
```text
 device  sessions  gap (pts)  CI low  CI high  raw p  adjusted p (Holm)
 mobile     23313      0.570   0.072    1.069  0.025              0.075
desktop     12963     -0.509  -1.092    0.073  0.090              0.179
 tablet      2346     -0.908  -2.512    0.696  0.267              0.267
```

On **mobile**, the gap is +0.57 points, with an interval from 0.07 to 1.07 points and a raw p-value of **0.025**: "significant". But we ran **three tests** (three devices), and with three tests, the probability of finding at least one below 5% by pure chance is about 14%. **Holm's correction** (which keeps the overall risk of a false positive at 5% or less over the whole set of tests) adjusts the p-values: that of mobile becomes **0.075**, above the significance level. The result by device is therefore no longer significant.

```text
conversion of B reweighted to the device mix of A: 3.63 % | gap with A: 0.1 points
power on mobile for +0.75 points: level 5%: 0.85 | level 5% / 3: 0.73
six subgroups: raw p from 0.069 to 0.977 | adjusted p (Holm) from 0.41 to 0.98
```


![Gap in conversion between the new and the old checkout page for each device, with 95% confidence interval and p-values, raw and adjusted by Holm's method.](figures/ch02-devices.png)

The **built-in truth**: the new page really brings **+0.75 points on mobile** and **nothing on desktop or tablet**. The analysis by device therefore **guessed right** about the nature of the effect (on mobile, +0.57 points, with an interval that contains the true value), but it **did not demonstrate it**: the result passes the threshold before correction, not after. The number of sessions is not the only culprit: with about 23,000 mobile sessions, an effect of 0.75 points would be detected in about 85% of experiments if mobile had been the only comparison announced, and in about 73% with a significance level divided by three. Here, chance gave a gap slightly smaller than the real effect. Announcing mobile **in advance** would therefore have changed the conclusion. Notice also that the **intervals** are more instructive than the p-values: that of mobile barely excludes zero, that of desktop contains it, and that of tablet, three times as wide, teaches us almost nothing.

Two lessons, which hold well beyond this test.

- **Subgroups are a slippery slope.** Each additional split (device, new visitor, day of the week…) is one more test, so one more chance of finding a false positive. Six subgroups (device × new visitor) give, after Holm, adjusted p-values from 0.41 to 0.98: no effect stands out. Announce **in advance** the subgroups you will analyze, or present them as **leads** to be confirmed by a new test.
- **The composition of the groups matters.** With the sample ratio mismatch, B has a larger share of mobile sessions. If we **reweight** B so that it has the same device mix as A, B's conversion becomes 3.63% (instead of 3.70%): the overall gap is now only +0.10 points. Part of the apparent gap therefore came from the mix, not from the page.

> ✅ **Key takeaways.** The order for reading an A/B test: (1) is the split as planned? (2) the overall gap and its interval; (3) the guardrail metrics; (4) only then, the subgroups announced in advance, **corrected** for multiple comparisons.

### 2.2.6 Peeking: the trap of stopping early

The test's dashboard is opened every morning, and every morning the p-value is a little different. The temptation: stop as soon as it falls below 0.05. This is a serious mistake, and we can measure it by simulation. Imagine an **A/A** test: both groups receive **exactly the same version**; there is therefore no effect, and every "significant" conclusion is a false positive. We follow it for 21 days, with 900 sessions per day in each group, and compute the p-value **every day** on the cumulative data.

```python
rng = np.random.default_rng(7)
P = np.array([O.p_aa(rng) for _ in range(4000)])
weekly = [6, 13, 20]                              # days 7, 14, and 21
print("conclusion at 5% on day 21 only:", round((P[:, -1] < 0.05).mean(), 3))
print("conclusion at one of the three weekly checks (d7, d14, d21):", round((P[:, weekly] < 0.05).any(axis=1).mean(), 3))
print('"significant" on at least one of the 21 days:', round((P < 0.05).any(axis=1).mean(), 3))
```
<!--output-->
```text
conclusion at 5% on day 21 only: 0.052
conclusion at one of the three weekly checks (d7, d14, d21): 0.117
"significant" on at least one of the 21 days: 0.268
```

If we look only **once**, on day 21, we do get about 5% false positives. But by looking **every day** and stopping at the first p-value below 0.05, we are wrong in more than **one test out of four** (27% in this simulation): more than five times what the significance level promises. Even a weekly check (three looks) doubles the risk. The figure shows thirty A/A tests: eight of them fall below the threshold on at least one day, whereas only two are there on day 21.


![Thirty A/A tests (with no effect at all) followed for 21 days: p-value of each day on a logarithmic scale; eight curves fall below the 5% level on at least one day, and most of them climb back afterwards.](figures/ch02-peeking.png)

Three remedies, from the simplest to the most sophisticated: **fix the duration and the size in advance and conclude only at the end** (the golden rule); simply **look** at the dashboard without deciding, keeping the decision for the planned date; or, if you want to be able to stop earlier, use a **sequential** method designed for that purpose ("alpha spending" tests adjust the significance level at each look).

```text
smallest cumulative p-value over the 21 days of the checkout page test: 0.122
```

On the real checkout page test, the cumulative p-value never fell below 0.12 (the smallest is 0.122): the trap would not have caught us this time, but chance could have decided otherwise.

### 2.2.7 Novelty, interference, and duration

Three other sources of error are corrected by the design: novelty, interference, and duration.

#### The novelty effect

An unusual subject line first attracts curiosity, then the effect fades. Let us look at the gap in open rates between B and A by sending hour.

```text
gap in open rates B − A by sending-hour band (points): {'0-5 h': 4.2, '6-11 h': 5.9, '12-17 h': 3.7, '18-23 h': 3.3}
```

In our data, the gap in open rates between B and A is positive in each band of sending hours (between 3.3 and 5.9 points), and the built-in truth contains a novelty effect that fades as the sending goes on; but there is so much noise that this decline cannot be read in four bands. To detect a novelty effect, follow the effect **week by week** on a fairly long test, and be wary of very short tests.

#### Interference

We assume that the version seen by one person does not influence what another one does. This is false if users influence one another (a discount code that circulates, two members of the same household in different groups) or share a resource (a limited stock). In that case, draw **groups** at random (households, cities), not individuals.

#### Duration

Even if the required size is reached in two days, let the test run for **at least one full cycle** of the activity (here, one or two whole weeks, because Saturday is not Tuesday), so as not to measure just one particular day.

### 2.2.8 Deciding and reporting

At the end of the test, three decisions are possible, and **not significant** is not one of them.

| Result | Decision | Example |
|---|---|---|
| The interval excludes zero **and** the effect reaches the minimum that matters | **Roll out** | If opens had been the primary metric: +4.3 points (CI 2.7 to 5.8) |
| The interval contains zero **and** values that matter | **Wait, or run a larger test** | Purchases by email: CI −0.16 to +1.09 points, power of 24% |
| The interval contains only values too small to matter, or negative ones | **Drop it** (the effect, if there is one, is too small to matter or goes the wrong way) | — |

A test report fits on one page.

> **A/B test report: email subject line (6,000 contacts per group, 7 days).**
> 1. **Goal and hypothesis**: a shorter subject line increases 7-day purchases.
> 2. **Design**: random draw by contact, primary metric = 7-day purchase; 6,000 contacts per group, whereas about 30,400 would have been needed for an effect of 0.4 points.
> 3. **Checks**: 50/50 split as planned (6,000 against 6,000); the guardrail metrics (unsubscribes, returns) are not in this file: to be measured next time.
> 4. **Results**: purchases +0.47 points (CI −0.16 to +1.09), p = 0.14; opens +4.27 points; clicks +1.00 point.
> 5. **Interpretation**: the test **does not allow a conclusion** about purchases; its power for an effect of 0.4 points is about 24%.
> 6. **Proposed decision**: subject line B can be used provisionally (it costs nothing, and the interval rules out a drop of more than 0.16 points), without announcing any gain in purchases; to conclude, launch a **new** test, with a size fixed in advance (about 30,400 contacts per group), rather than extending this one.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 to 2.4, exercises 2.5 to 2.8.


## 2.3 Correlation analysis

An A/B test is not always possible: you cannot draw at random the weather, the season, or the customers who sign up in a given month. What remains is to **observe** and to measure **relationships** between variables: that is correlation. It is valuable for exploring, for forecasting, for forming hypotheses; it is dangerous as soon as it is read as a cause. This section gives the three coefficients, their limits, and three examples from the shop where a high correlation misleads.

### 2.3.1 Measuring a relationship: Pearson, Spearman, Kendall

The owner asks: "The more I spend on advertising, the more orders I get, right?" Let us take the shop's 1,096 days, with the daily advertising spend and the number of orders of the day. Three coefficients measure the relationship, each in its own way.

- **Pearson's** coefficient $r$ measures the **linear** relationship: it is +1 if the points lie exactly on a rising straight line, −1 on a falling one, 0 if there is no linear trend at all. It is sensitive to extreme values.
- **Spearman's** coefficient is Pearson's computed on the **ranks** (each value is replaced with its position in the ordering): it measures a **monotonic** relationship, not necessarily a linear one, and resists extreme values.
- **Kendall's** coefficient ($\tau$) compares **pairs** of observations: it is the difference between the share of pairs that go in the same direction (when spend goes up, orders go up) and the share of pairs that go in opposite directions. Its value is usually smaller than the other two, but it is more robust for small samples.

```python
x, y = days["ad_spend"], days["order_count"]
print("Pearson:", round(stats.pearsonr(x, y)[0], 3), "| Spearman:", round(stats.spearmanr(x, y)[0], 3),
      "| Kendall:", round(stats.kendalltau(x, y)[0], 3))
```
<!--output-->
```text
Pearson: 0.529 | Spearman: 0.384 | Kendall: 0.265
```

Pearson is 0.53, Spearman 0.38, and Kendall 0.27. All three are positive: days of high spend are, on average, days with more orders. The gap between Pearson and Spearman signals that the relationship is not a neat straight line: a few extreme days weigh on Pearson (the days at the end of the year, when spend and orders are both very high). Kendall's lower value does not indicate a weaker relationship: it simply follows a different scale (do not compare a $\tau$ with an $r$).

> 💡 **Intuition.** A correlation coefficient sums up a scatter plot in a single number. That number hides the shape of the cloud of points: **always look at the scatter plot** (Volume I, section 1.4.2).

### 2.3.2 Always look at the scatter plot, and beware of a single point

A single point can create a correlation. Let us take the first thirty days, where the relationship between spend and orders is weak, and add **one outlier day** (a spend of \$900 and 150 orders, for example a typing error).

```python
x30, y30 = days["ad_spend"].values[:30], days["order_count"].values[:30]
x31, y31 = np.r_[x30, 900], np.r_[y30, 150]
print("30 days: Pearson", round(np.corrcoef(x30, y30)[0, 1], 2),
      "| with the outlier day:", round(np.corrcoef(x31, y31)[0, 1], 2),
      "| Spearman:", round(stats.spearmanr(x31, y31)[0], 2))
```
<!--output-->
```text
30 days: Pearson 0.23 | with the outlier day: 0.89 | Spearman: 0.25
```

A single point takes Pearson from **0.23 to 0.89**; Spearman stays at **0.25**. That is why we compute both: a large gap between them is a warning sign.

### 2.3.3 Significance of a correlation, confidence interval

A coefficient computed on a sample is an **estimate**: it carries uncertainty, as a mean does. Two tools measure it.

- The **test of zero correlation** asks whether a correlation of this size could come from a population where the true correlation is zero. Its p-value depends on $r$, but also heavily on $n$: with 1,096 days, a correlation of **only 0.06** would be enough to fall below 0.05.
- The **confidence interval** is computed with the **Fisher transformation**: $z=\operatorname{arctanh}(r)$, which approximately follows a normal distribution with standard deviation $1/\sqrt{n-3}$; we compute the interval of $z$, then return to the scale of $r$ with $\tanh$.

```python
r, p = stats.pearsonr(x, y)
n = len(x)
z = np.arctanh(r); se = 1 / np.sqrt(n - 3)
ci = np.tanh([z - 1.96 * se, z + 1.96 * se])
r_min = np.tanh(1.96 * se)                                   # smallest correlation significant at 5% with this n
print("r =", round(r, 3), "| 95% CI:", ci.round(3), "| p =", f"{p:.0e}", "| smallest significant r:", round(r_min, 3))
```
<!--output-->
```text
r = 0.529 | 95% CI: [0.485 0.57 ] | p = 6e-80 | smallest significant r: 0.059
```

The correlation of 0.53 has a confidence interval from **0.49 to 0.57**: it is therefore **fairly well measured**, and chance alone does not explain it. (A little less well than the interval says: the formula assumes independent observations, but neighboring days look alike; the real interval is wider.) But *significant* does not mean *causal* or even *important*: as soon as $n$ is large, a tiny correlation is significant (here, from 0.06 up). The useful question is: "*what produces this relationship?*"

### 2.3.4 Correlation and confounding: advertising, season, temperature

The figure of 0.53 suggests that advertising sells. But advertising spend is **higher in November-December and in spring**, and November-December is also when customers order the most. The **season** pushes both variables in the same direction: it is a **confounder** (Volume I, section 1.4.3). To neutralize it, we compare days **of the same month**: from each day we subtract the mean of its month (36 months, from January 2023 to December 2025), for spend as well as for orders.

```python
month = days["month"]
dx = days["ad_spend"] - days.groupby("month")["ad_spend"].transform("mean")
dy = days["order_count"] - days.groupby("month")["order_count"].transform("mean")
print("raw correlation:", round(np.corrcoef(days["ad_spend"], days["order_count"])[0, 1], 2),
      "| within the same month:", round(np.corrcoef(dx, dy)[0, 1], 2))
```
<!--output-->
```text
raw correlation: 0.53 | within the same month: 0.11
```

Within the same month, the correlation falls from **0.53 to 0.11**. Much of the relationship came from the season. The figure shows the two scatter plots.


![Left: advertising spend and orders of each day, colored by month (correlation 0.53); right: the same days after subtracting the mean of their month (correlation 0.11).](figures/ch02-ad-month.png)

A little of the relationship remains: is it real? A **regression** lets us control for several factors at once (the month, the day of the week, the promotion) and read the effect of spend "all else being equal" (chapter 3 comes back to this in detail).

```python
import statsmodels.formula.api as smf
m = smf.ols("order_count ~ ad_spend + promo_active + C(month) + C(weekday)", data=days).fit()
b, s, pv = m.params["ad_spend"], m.bse["ad_spend"], m.pvalues["ad_spend"]
print("orders per dollar of daily spend:", round(b, 4),
      "| 95% CI:", (b - 1.96 * s).round(4), "to", (b + 1.96 * s).round(4), "| p =", round(pv, 3))
```
<!--output-->
```text
orders per dollar of daily spend: 0.006 | 95% CI: -0.0004 to 0.0124 | p = 0.067
```

With the month, the day of the week, and the promotion controlled for, each additional dollar of daily spend is associated with **0.006 more orders** per day, but the interval (from −0.0004 to +0.0124) contains zero (p = 0.067): we cannot conclude.

**The built-in truth**: the real effect of advertising is **+1.5% orders for an additional \$1,000 of weekly spend**, that is, about 0.0035 orders per day and per dollar of daily spend: a value **inside the interval**, which the analysis can neither confirm nor rule out. The effect is small, and the daily noise is large. The raw correlation of **0.53** was therefore out of all proportion to the real effect: it mostly measured the season.


A second example, even clearer: **temperature and garden sales**. On hot days, the shop sells many garden items; the correlation is strong.

```python
gar = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
            .merge(products[["product_id", "category"]], on="product_id"))
per_day = gar.groupby("order_date").apply(lambda g: pd.Series({
    "garden": g.loc[g["category"] == "Garden", "quantity"].sum(), "total": g["quantity"].sum()}))
j2 = days.assign(key=days["date"].dt.strftime("%Y-%m-%d")).set_index("key").join(per_day).fillna(0)
j2["garden_share"] = j2["garden"] / j2["total"].replace(0, np.nan)
dt_ = j2["avg_temp"] - j2.groupby("month")["avg_temp"].transform("mean")
dp_ = j2["garden_share"] - j2.groupby("month")["garden_share"].transform("mean")
print("temperature × garden items sold:", round(j2[["avg_temp", "garden"]].corr().iloc[0, 1], 2),
      "| × garden share:", round(j2[["avg_temp", "garden_share"]].corr().iloc[0, 1], 2),
      "| within the same month:", round(np.corrcoef(dt_[dp_.notna()], dp_.dropna())[0, 1], 2))
```
<!--output-->
```text
temperature × garden items sold: 0.68 | × garden share: 0.83 | within the same month: 0.03
```

Temperature has a correlation of **0.68** with the number of garden items sold and of **0.83** with their share of sales; but **within the same month**, the correlation with the share falls to **0.03**. The **built-in truth**: the garden share depends on the **season** (on the average temperature of the month), not on the temperature of the day. The correlation of 0.83 was entirely due to the calendar.

> ⚠️ **Pitfall.** When two variables have a **common cause** (here, the season), they are correlated without one acting on the other. The four questions to ask in front of a correlation: *is there a third variable pushing both of them? A trend over time? A selection effect? Could the cause run the other way?*

### 2.3.5 Time series: the common trend

Correlations between **time series** are the most misleading of all, because two series that **drift** in the same direction (or in opposite directions) are correlated even if they have nothing to do with each other. A simulation is more convincing than an argument: we draw two independent **random walks** of 36 points (36 months, for example), that is, series obtained by accumulating noise terms that are unrelated to each other.

```python
def two_walks(seed):
    r = np.random.default_rng(seed).normal(size=(2, 36)).cumsum(axis=1)
    return np.corrcoef(r)[0, 1], np.corrcoef(np.diff(r))[0, 1]
pairs = np.array([two_walks(g) for g in range(2000)])
print("two independent series, 1st pair: r =", round(pairs[0, 0], 2), "| on the changes:", round(pairs[0, 1], 2))
print("pairs with |r| > 0.5: raw series", round((np.abs(pairs[:, 0]) > 0.5).mean(), 2),
      "| changes", round((np.abs(pairs[:, 1]) > 0.5).mean(), 3))
```
<!--output-->
```text
two independent series, 1st pair: r = -0.83 | on the changes: -0.08
pairs with |r| > 0.5: raw series 0.41 | changes 0.001
```

Out of 2,000 pairs of series **with no relationship at all**, **41%** have a correlation above 0.5 in absolute value (positive or negative): a figure that we would have taken for a result. If instead we correlate the **changes from one month to the next** (the differences), this percentage falls to almost nothing. That is the remedy: **difference** the series, or work with trend and seasonality removed (chapter 5).


![Left: two independent random walks of 36 months; right: their scatter plot, with a correlation of −0.72.](figures/ch02-walks.png)

A more modest example from the shop: the **cumulative number of customers signed up** and the **monthly orders** (2023 to 2025) both grow over time.

```python
om = orders.assign(m=pd.to_datetime(orders["order_date"]).dt.to_period("M")).groupby("m").size()
cu = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
cumul = (cu.assign(m=cu["signup_date"].dt.to_period("M")).groupby("m").size()
           .cumsum().reindex(om.index, method="ffill"))
print("correlation of the levels:", round(np.corrcoef(cumul.values, om.values)[0, 1], 2),
      "| of the monthly changes:", round(np.corrcoef(np.diff(cumul.values), np.diff(om.values))[0, 1], 2))
```
<!--output-->
```text
correlation of the levels: 0.41 | of the monthly changes: -0.11
```

The correlation of the levels (0.41) disappears (−0.11) when we look at the changes: both series rise, without sign-ups explaining orders month by month.

### 2.3.6 From correlation to causation

An observed correlation between A and B can have four explanations: **A causes B**, **B causes A**, a **third variable** causes both (the season), or **chance**. Telling these possibilities apart takes more than computing a coefficient. In increasing order of strength, you can:

1. **Control** for the known factors (compare within the same month, on the same day of the week, by regression): this is what we have just done, and it reduces confounding without eliminating it, because you can only control for what you have measured.
2. **Exploit a natural experiment**: an event that changes A without touching B directly (a website outage, a promotion decided for other reasons).
3. **Run an experiment** (an A/B test, section 2.2): the random draw is the only way to break all the common causes at once.

The promotion gives a last example. **The built-in truth**: on promotion days, the shop receives **18% more orders**. Yet the raw correlation between promotion and revenue is **−0.01**: almost zero. With the number of orders, it is only **0.07**. There are two reasons: promotions mostly take place in January and early summer, which are slack periods, and this hides the effect on orders; and the 20% discount reduces the value of the orders that use it, which weighs on revenue as well. Controlling for the month, the day of the week, and advertising:

```python
mp = smf.ols("np.log(order_count) ~ promo_active + ad_spend + C(month) + C(weekday)", data=days).fit()
print("raw correlation promotion × revenue:", round(days[["promo_active", "revenue"]].corr().iloc[0, 1], 2),
      "| promotion × orders:", round(days[["promo_active", "order_count"]].corr().iloc[0, 1], 2))
low, high = np.exp(mp.conf_int().loc["promo_active"]) - 1
print("estimated effect on orders:", f"{np.exp(mp.params['promo_active']) - 1:+.1%}",
      f"| 95% CI: {low:+.0%} to {high:+.0%}")
```
<!--output-->
```text
raw correlation promotion × revenue: -0.01 | promotion × orders: 0.07
estimated effect on orders: +18.7% | 95% CI: +14% to +24%
```

Once the calendar is controlled for, the estimated effect is **+19% orders** (interval from +14% to +24%; the built-in value is +18%), whereas the raw correlations were misleading. The regression recovered an effect that the correlation was hiding; but this worked only because **we knew what to control for**.

> ✅ **Key takeaways.** A correlation says that two variables vary together; it does not say why. Before giving it a meaning: look at the scatter plot, compare at equal trend and season, compute a confidence interval and, to decide whether to act, **test** (section 2.2). A strong correlation is a starting point for an experiment, not a finish line.

> 📒 **Practice.** Workbook, chapter 2: applications 2.5 and 2.6, exercises 2.9 to 2.11.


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


## 2.5 ➕ Going further: power analysis and sample size

A nonsignificant test is ambiguous: is the effect absent, or was the test too small to see it? **Power** helps resolve the ambiguity. This section shows how to measure it, how to compute the sample size required **before** an experiment, and how long an A/B test really takes with the shop's traffic.

### 2.5.1 Power, measured by simulation

Power is the probability that a test **detects** a real effect of a given size. We measure it by replaying the experiment: we assume the two true rates, simulate thousands of experiments, and count those that conclude. For the email test (3.0% against 3.4%, 6,000 per group), this is what we did in 2.2.2. Let us vary the size of the groups.

```python
rng = np.random.default_rng(1)
sizes = [3000, 6000, 12000, 20000, 30000, 40000]
power = [O.simulated_power(rng, 0.030, 0.034, n) for n in sizes]
print(pd.DataFrame({"contacts per group": sizes, "power": np.round(power, 2)}).to_string(index=False))
```
<!--output-->
```text
 contacts per group  power
               3000   0.14
               6000   0.23
              12000   0.43
              20000   0.64
              30000   0.79
              40000   0.89
```

Power is about **14% with 3,000 contacts**, **23% with 6,000**, **43% with 12,000**, **64% with 20,000**, **79% with 30,000**, and **89% with 40,000** per group (the exact calculation gives 23.8% with 6,000). The curve, computed this time with the formula, has the classic shape: it rises quickly, then flattens; **doubling** the sample does not **double** the power.


![Power curves of a test comparing two proportions, by group size, for three effect sizes; the horizontal dashed line marks 80%; the vertical line marks the size of the email test.](figures/ch02-power.png)

### 2.5.2 The sample size formulas

Rather than simulating, we can **compute** the required size. Four quantities are linked: the **significance level** $\alpha$ (5%), the target **power** (80%), the **size of the effect**, and the **sample size**. Fix three of them, and the fourth follows.

To compare **two proportions** $p_1$ and $p_2$, with $z_{\alpha/2}=1.96$ and $z_\beta=0.84$ (power of 80%), the sample size per group is

$$n=\frac{(z_{\alpha/2}+z_\beta)^2\,\big[p_1(1-p_1)+p_2(1-p_2)\big]}{(p_2-p_1)^2}.$$

By hand, for 3.0% against 3.4%: $(1.96+0.84)^2\approx7.85$; $p_1(1-p_1)+p_2(1-p_2)=0.0291+0.0328=0.0619$; $(p_2-p_1)^2=0.004^2=1.6\times10^{-5}$; so $n\approx7.85\times0.0619/1.6\times10^{-5}\approx$ **30,400**. To compare two **means** with a common standard deviation $\sigma$ and an expected gap $\delta$:

$$n=\frac{2\,\sigma^2\,(z_{\alpha/2}+z_\beta)^2}{\delta^2}.$$

Order values have a standard deviation of about \$82.3; to detect an increase of **\$5** in the average order value, we need $2\times82.3^2\times7.85/25\approx$ **4,250 orders per group**; to detect **\$10**, four times fewer (the size varies as the **inverse of the square** of the effect).

```python
sigma = orders.loc[orders["order_date"] >= "2025-01-01", "order_value"].std()
print("standard deviation of the order value:", round(sigma, 1), "dollars")
print("per group: 3.0% → 3.4%:", round(O.size_two_proportions(0.030, 0.034)),
      "| 3.0% → 3.8%:", round(O.size_two_proportions(0.030, 0.038)))
print("average order +$5:", round(O.size_two_means(5, sigma)), "| +$10:", round(O.size_two_means(10, sigma)))
```
<!--output-->
```text
standard deviation of the order value: 82.3 dollars
per group: 3.0% → 3.4%: 30387 | 3.0% → 3.8%: 8052
average order +$5: 4256 | +$10: 1064
```

The formulas of `statsmodels` (`NormalIndPower`, `TTestIndPower`) give similar values (30,362 for the proportions, with the "arcsine" transformation; 4,257 for the means, with the $t$ distribution). This requirement has a consequence: **a small effect on a small proportion is very expensive**. Detecting a few tenths of a point on a rate of 3% takes tens of thousands of contacts per group.

> 📐 **Where does the formula come from?** The observed difference $\hat p_2-\hat p_1$ approximately follows a normal distribution centered on the real effect $\delta=p_2-p_1$, with standard deviation $\sqrt{[p_1(1-p_1)+p_2(1-p_2)]/n}$. The test rejects $H_0$ when this difference exceeds $z_{\alpha/2}$ standard deviations (under $H_0$); for it to do so with probability $1-\beta$ when the effect is real, the shift $\delta$ must be worth $z_{\alpha/2}+z_\beta$ standard deviations. Solving for $n$ gives the formula. We can read in it that $n$ **increases with the variance** and **decreases with the square of the effect**.

### 2.5.3 The minimum detectable effect

We can turn the question around: given the sample size **we have**, what is the **smallest effect** that we have an 80% chance of detecting? This is the **minimum detectable effect** (MDE). It is the right reflex before launching a test: if the MDE is larger than what you can reasonably hope for, the test is useless.

```python
from scipy.optimize import brentq
def mde(base, n, power=0.8):
    return brentq(lambda p2: O.size_two_proportions(base, p2, power=power) - n, base + 1e-6, 0.5) - base
print("email, 6,000 per group, baseline 3.0%:",
      f"+{mde(0.030, 6000)*100:.2f} points", f"(that is, +{mde(0.030, 6000)/0.030:.0%} in relative terms)")
print("checkout page, 19,000 per group, baseline 3.5%:",
      f"+{mde(0.035, 19000)*100:.2f} points", f"(that is, +{mde(0.035, 19000)/0.035:.0%} in relative terms)")
```
<!--output-->
```text
email, 6,000 per group, baseline 3.0%: +0.94 points (that is, +31% in relative terms)
checkout page, 19,000 per group, baseline 3.5%: +0.55 points (that is, +16% in relative terms)
```

The email test could only detect, with an 80% chance, an effect of **at least 0.94 points** on the purchase rate (+31% in relative terms): more than double the real 0.4 points. The checkout page test could detect **+0.55 points** (+16% in relative terms): the truth of **+0.75 points on mobile only** is diluted in the whole (0.75 points on about 60% of sessions, the mobile ones, makes an average effect of about **+0.45 points**, below the MDE).

### 2.5.4 How long does a test take? The real traffic

Sample size is above all a matter of **duration**: how many days must we wait to have enough people? The website sessions of 2025 give the real traffic: about **348 sessions per day**, with an overall conversion rate of **4.8%**. (This file and that of the checkout page test are two separate simulations: the second has far more sessions, about 1,840 per day.) Suppose we run an A/B test of a change seen by **all** sessions, a new banner for example, splitting this traffic in two, with a baseline conversion of 5%.

```python
sess = pd.read_csv("data/web_sessions.csv")
per_day = len(sess) / 365
rows = []
for rel in (0.05, 0.10, 0.20, 0.30):
    n = O.size_two_proportions(0.05, 0.05 * (1 + rel))
    rows.append([f"+{rel:.0%}", round(n), round(2 * n), round(2 * n / per_day), round(2 * n / per_day / 7, 1)])
print("sessions per day:", round(per_day), "| conversion 2025:", round(sess["ordered"].mean() * 100, 2), "%")
print(pd.DataFrame(rows, columns=["relative effect", "per group", "total", "days", "weeks"]).to_string(index=False))
```
<!--output-->
```text
sessions per day: 348 | conversion 2025: 4.78 %
relative effect  per group  total  days  weeks
            +5%     122121 244241   702  100.3
           +10%      31231  62461   179   25.6
           +20%       8155  16310    47    6.7
           +30%       3777   7554    22    3.1
```

To detect a **relative improvement of 10%** (from 5.0% to 5.5%), we need about **31,000 sessions per group**, or 62,000 in total: **about 180 days** at the 2025 traffic. For **+20%**, 8,200 per group are enough, hence **47 days** (almost seven weeks). For **+5%**, it would take nearly **two years** (702 days). The duration explodes when the effect shrinks: it is the inverse-square law. Two practical consequences: (1) a website with this traffic can only test **major changes**; (2) let the test **run for a whole number of weeks** (here, 7 at least) so that the day of the week does not bias the result.


![Duration of an A/B test (in days, logarithmic scale) by relative improvement to detect, at the website's 2025 traffic; small effects take months or years.](figures/ch02-test-duration.png)

### 2.5.5 When the sample is limited

If the calculation says "180 days" and you do not have six months, five options remain, none of them free.

1. **Aim for a larger effect**: test a more radical change (a complete redesign rather than a detail of color). This is often the best option.
2. **Change the metric**: a more frequent or less variable metric (the click rather than the purchase, adding to the cart rather than ordering) needs fewer people, but no longer measures exactly what you are after: it has to be **linked** to the final result.
3. **Reduce the variance**: compare measurements **before and after** on the same people, or adjust for known variables (the method called *CUPED* is one version of this), which reduces the noise without touching the effect.
4. **Accept a lower power** and say so: a test with 40% power misses the effect six times out of ten, and when it does conclude, the observed gap often exaggerates the real effect; but its confidence interval remains useful information to combine with other tests.
5. **Do not test**: if you cannot detect the effect, decide on other grounds (cost, risk, consistency with other tests), and do not dress up the decision with a test that has no power.

> ✅ **Key takeaways.** Compute **before** the experiment: the minimum effect that would matter to the business, and the size and duration that go with it. If you cannot reach them, do not launch the test. An undersized test is not "a slightly less precise test": it is a test that, most of the time, **does not answer**.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercises 2.13 and 2.14.


## Chapter 2 summary

You can now:

- **formulate a test**: a null hypothesis and an alternative, a statistic, a p-value read correctly (the probability of a gap at least this large **if nothing were going on**), a significance level fixed in advance, two possible errors (type I, type II), and a **confidence interval** to state the size of the effect;
- **avoid the five misreadings** of the p-value, and never confuse **significant** with **important**, or **not significant** with **absent**;
- **choose a test** according to the variable, the number of groups, and the independence of the observations: two proportions ($z$, chi-square, Fisher), two means (Welch), skewed distributions (Mann-Whitney, bootstrap), paired measurements (paired $t$, Wilcoxon), several groups (ANOVA, Tukey, Kruskal-Wallis), breakdowns (chi-square);
- **design an A/B test**: unit drawn at random, primary metric, guardrail metrics, size and duration fixed in advance, decision rule; and **read** a test starting with the **split** (sample ratio mismatch), then the overall gap and its interval, then the **corrected** subgroups (Holm);
- **spot the traps**: peeking (a test with no effect "wins" in one case out of four), comparing several subgroups, novelty effect, interference;
- **measure a correlation** (Pearson, Spearman, Kendall) and its interval (Fisher transformation), and **remove** the part that a season or a trend creates; do not conclude to a cause without an experiment;
- (optionally) **compute the power** of a test, the **sample size** required, the **minimum detectable effect**, and the **duration** of a test with the real traffic.

Here is what the chapter measured, with the **built-in truth** where there is one.

| Question | What the analysis gave | Built-in truth |
|---|---|---|
| Email: does subject line B increase purchases? | +0.47 points (CI −0.16 to +1.09), $p=0.14$: inconclusive | +0.4 points, real: **power of 24%**, 30,400 per group would have been needed |
| Email: opens, clicks | +4.27 and +1.00 points, highly significant | real effect on opens, passed on to clicks |
| Amount per contact | +\$0.37 (CI −\$0.39 to +\$1.09): no conclusion; 1% of contacts make up 60% of the dollars | no effect on the order value of buyers |
| Checkout page: 50/50 split? | 48.1% of B, $\chi^2=56$: **sample ratio mismatch** | bot filter applied to group B only (−20% of desktop sessions) |
| Checkout page: effect by device | mobile +0.57 pts, $p=0.025$, **0.075 after Holm** | +0.75 pts on mobile, 0 elsewhere: real effect, not demonstrated after correction |
| Looking at an A/A test every day | about 1 test in 4 "wins" on at least one day | no effect |
| Advertising × orders | correlation 0.53, **0.11 within the same month**; controlled coefficient 0.006 (CI −0.0004 to +0.0124) | +1.5% for \$1,000 a week, that is, 0.0035: inside the interval |
| Promotion × orders | raw correlation 0.07 (−0.01 with revenue); controlled effect +19% (CI +14% to +24%) | +18% |
| Independent time series | 41% of pairs with $|r|>0.5$; almost none on the changes | no relationship |

Four ideas go beyond this chapter. **A test is prepared before it is read**: the effect that matters, the size required, and the decision rule are written down before the launch. **The confidence interval is more informative than the p-value**: it gives the size and the uncertainty. **Looking often, comparing a lot, stopping early** all multiply false positives: fix the analysis plan in advance. **A correlation is a question**: season, trend, and selection create one easily; an experiment remains the best way to settle the matter. Chapter 3 extends this last idea: **regression** makes it possible to compare "all else being equal" when an experiment is impossible.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 (shuffling the labels, reading an email test, sample ratio mismatch and subgroups, stopping early, correlation within the same season, series with a trend, choosing a test, size and duration of a test) and exercises 2.1 to 2.14.
