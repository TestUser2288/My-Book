## 1.3 Sampling and sampling error

Almost every analysis rests on a **sample**: some of the customers, some of the orders, some of the answers to a survey, from which we want to draw a conclusion about **the whole**. The owner asks: "You looked at 100 orders and found an average of \$98: could the real number be \$110?" To answer, we need to know how far a number computed on a part can be from the "true" number. That is the subject of this section: **quantifying the error due to the luck of the draw**, then recognizing the errors that chance does not explain.

### 1.3.1 Population, sample, parameter, statistic

Four words are enough for everything that follows.

- The **population** is the whole we want to draw conclusions about (all the orders of 2025, all the shop's customers).
- The **sample** is the part actually observed, of size $n$.
- A **parameter** is a characteristic of the population (the mean $\mu$ of the 2025 order values), fixed but generally unknown.
- A **statistic** is a characteristic of the sample (the mean $\bar x$ of the 100 orders observed), known, but **which changes from one sample to the next**.

We use the statistic $\bar x$ to **estimate** the parameter $\mu$. The **sampling error** is the gap $\bar x-\mu$ due solely to the fact that we have not seen the whole population: another draw of 100 orders would have given another $\bar x$.

This shop has a luxury you will rarely have: all 12,946 orders of 2025 are in the file, and their average value is **\$102.33**. Here, for a question about 2025, there is therefore no sampling to do. We will nevertheless **pretend** that we can only see 100 orders, because it is the best way to watch the method at work: we know the exact answer, so we can judge the estimate. Two important remarks before we start:

- **A census is not the end of uncertainty.** The orders of 2025 are a complete population for describing 2025; they are **a sample** of what 2026 will be. As soon as we generalize to the future ("the average order value will be…"), we are back in a sampling situation.
- **"Population" is a choice made by the analyst**, not a given: if the question is about active customers, people who signed up years ago and never came back are not part of the population.

### 1.3.2 Sampling error in action

Let us simulate the work of an analyst who only sees 100 orders. We draw 100 orders of 2025 at random, compute their mean, and **start again 1,000 times**.

```python
import numpy as np
rng = np.random.default_rng(1)
ids25 = orders.loc[orders["order_date"] >= "2025-01-01", "order_id"]
pop = order_value.loc[ids25].values                 # the population: all the order values of 2025
means = [rng.choice(pop, 100, replace=False).mean() for _ in range(1000)]
print("mean of the means:", round(np.mean(means), 2), "| true mean:", round(pop.mean(), 2))
print("standard deviation of the means:", round(np.std(means), 2), "| σ/√n:", round(pop.std() / 10, 2))
```
<!--output-->
```text
mean of the means: 102.17 | true mean: 102.33
standard deviation of the means: 8.11 | σ/√n: 8.23
```

```python hide
mu25 = pop.mean(); sig25 = pop.std()
NUM("mu25", mu25); NUM("n25", len(pop)); NUM("sig25", sig25)
NUM("m_mean", np.mean(means)); NUM("sd_mean", np.std(means)); NUM("se100", sig25 / 10)
NUM("min_mean", np.min(means)); NUM("max_mean", np.max(means))
NUM("n_off", np.mean(np.abs(np.array(means) - mu25) > 10) * 100)
```
<!--output-->
```text
NUM mu25 102.3299644677893
NUM n25 12946
NUM sig25 82.32326515268714
NUM m_mean 102.17006699999999
NUM sd_mean 8.114409087255275
NUM se100 8.232326515268714
NUM min_mean 79.54
NUM max_mean 132.1263
NUM n_off 21.7
```

Three observations. First, **the 1,000 means are all over the place**: from \$79.5 to \$132.1, while the true mean is \$102.3. Second, they are **centered on the true value** (their mean is \$102.17): drawing at random creates no bias. Finally, their spread, called the **standard error**, is \$8.11: very close to $\sigma/\sqrt n$ (\$8.23). This is the central formula of this section:

$$\text{standard error of }\bar x=\frac{\sigma}{\sqrt n}.$$

The standard error tells us **how far the mean of a sample typically is from the true mean**. It decreases with the **square root** of $n$: to halve the error, you must **quadruple** the sample; to divide it by 10, you must multiply the sample by 100. Returns diminish fast. Here are the observed error and the predicted error for four sample sizes:

| Size $n$ | Observed standard error (1,000 draws) | $\sigma/\sqrt n$ |
|---:|---:|---:|
| 10 | \$25.4 | \$26.0 |
| 30 | \$14.8 | \$15.0 |
| 100 | \$8.3 | \$8.2 |
| 400 | \$4.1 | \$4.1 |

```python hide
rng_t = np.random.default_rng(2)
for n in (10, 30, 100, 400):
    mm = [rng_t.choice(pop, n, replace=False).mean() for _ in range(1000)]
    NUM(f"se_obs_{n}", np.std(mm)); NUM(f"se_th_{n}", sig25 / np.sqrt(n))
```
<!--output-->
```text
NUM se_obs_10 25.381408548382733
NUM se_th_10 26.032902230446055
NUM se_obs_30 14.83967963369614
NUM se_th_30 15.03010311053524
NUM se_obs_100 8.286771381716212
NUM se_th_100 8.232326515268714
NUM se_obs_400 4.117119611702396
NUM se_th_400 4.116163257634357
```

> 💡 **The law of large numbers.** As $n$ grows, $\bar x$ gets closer to $\mu$. This is what the standard error says: it tends to zero. In practice: the mean of 10 orders drawn at random is \$68.3, that of 100 orders \$98.1, that of 1,000 orders \$97.2, and that of all 12,946 orders \$102.3 (the approach is not steady: an occasional step back is normal). But the law does not say **how fast**: that is the job of the standard error. And it assumes a **random draw**: the *first* 1,000 orders of the year (in January, during the winter sales) have an average value of \$92.6, far from the truth. That is not a sample, it is a slice of the calendar.

```python hide
rng_l = np.random.default_rng(4)
random_order = rng_l.permutation(pop)
for n in (10, 100, 1000):
    NUM(f"lln_{n}", random_order[:n].mean())
chrono25 = od[od["year"] == 2025].sort_values(["order_date", "order_id"])["order_value"].values
NUM("lln_chrono", chrono25[:1000].mean())
```
<!--output-->
```text
NUM lln_10 68.27099999999999
NUM lln_100 98.1065
NUM lln_1000 97.17187
NUM lln_chrono 92.61895
```

#### The shape of the distribution of means: the central limit theorem

Order values themselves have a very skewed distribution. But let us look at the distribution of the **means** of several orders.

```python hide
rng_c = np.random.default_rng(3)
fig, axs = plt.subplots(1, 4, figsize=(11.5, 2.9), sharey=False)
ax = axs[0]
ax.hist(pop, bins=np.arange(0, 701, 20), color=BLUE, alpha=0.75, edgecolor="white", lw=0.3, density=True)
ax.set_xlim(0, 700); ax.set_title("One order (population)", fontsize=10); ax.set_xlabel("$"); ax.set_yticks([])
for ax, n in zip(axs[1:], (5, 30, 200)):
    mm = np.array([rng_c.choice(pop, n, replace=False).mean() for _ in range(2000)])
    ax.hist(mm, bins=30, color=BLUE, alpha=0.75, edgecolor="white", lw=0.3, density=True)
    xs = np.linspace(mm.min(), mm.max(), 200)
    ax.plot(xs, stats.norm.pdf(xs, mu25, sig25 / np.sqrt(n)), color=ORANGE, lw=1.8)
    ax.set_title(f"Mean of {n} orders", fontsize=10); ax.set_xlabel("$"); ax.set_yticks([])
    NUM(f"skew_mean_{n}", stats.skew(mm))
style.save(fig, "ch01-clt.png")
```
<!--output-->
```text
NUM skew_mean_5 0.875823403826927
NUM skew_mean_30 0.42903212822181147
NUM skew_mean_200 0.037616715680107826
figure: ch01-clt.png
```

![The central limit theorem on the order values of 2025. Left, the distribution of a single order (very skewed). Then the distribution of the mean of 5, 30, and 200 orders, over 2,000 draws each: it becomes more and more symmetric and gets closer to the normal curve (orange) with mean μ and standard deviation σ/√n.](figures/ch01-clt.png)

With 5 orders, the distribution of the mean is still stretched to the right (skewness 0.88); with 30, it is already much less so (0.43); with 200, it hugs the normal curve (0.04). This is the **central limit theorem**: **the mean of a large number of independent observations approximately follows a normal distribution, whatever the shape of the original data**, with mean $\mu$ and standard deviation $\sigma/\sqrt n$. It is what justifies most of the confidence intervals and tests in the chapters that follow. In return, it requires $n$ to be large enough: the more skewed the original distribution, the more observations you need (a few dozen already give a decent approximation here; for amounts concentrated on a few big customers, you would need many more).

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercise 1.8.

### 1.3.3 The confidence interval of a mean

A mean alone is a **point** estimate: we cannot tell whether it is precise. A **confidence interval** (CI) adds a range to it. Since $\bar x$ is approximately normal, centered on $\mu$ with standard deviation $\sigma/\sqrt n$, 95% of samples give a mean within about **two standard errors** of the true value. Hence the interval:

$$\bar x\;\pm\;t\,\frac{s}{\sqrt n},$$

where $s$ is the standard deviation of the sample (we do not know $\sigma$) and $t$ is a coefficient (1.96 for a large $n$; a little more for a small $n$, from **Student's $t$ distribution**: 2.306 for $n=9$).

**By hand, on our nine orders** (mean \$102.78, standard deviation \$85.83): the standard error is $85.83/\sqrt9=28.61$ dollars and the margin of error $2.306\times28.61\approx65.97$ dollars, hence the interval **[\$36.8, \$168.8]**. It is **huge**, and that is as it should be: with nine widely spread orders, we know almost nothing about the true average order value. (With so few observations, and skewed ones at that, even the 95% level is only approximate.)

With a sample of **100 orders** of 2025, drawn at random:

```python
from tools_ch01 import mean_ci
sample = np.random.default_rng(12).choice(pop, 100, replace=False)
low, high = mean_ci(sample)
print("mean:", round(sample.mean(), 2), "| 95% CI: [", round(low, 1), ",", round(high, 1), "]")
```
<!--output-->
```text
mean: 110.94 | 95% CI: [ 92.9 , 129.0 ]
```

```python hide
t9 = stats.t.ppf(0.975, 8)
assert abs(t9 - 2.306) < 5e-4 and abs(85.83 / 3 - 28.61) < 5e-3 and round(2.306 * 28.61, 2) == 65.97
assert round(102.78 - 65.97, 1) == 36.8 and abs(102.78 + 65.97 - 168.75) < 1e-9 and round(mean_ci(x9)[1], 1) == 168.8
b_, h_ = mean_ci(sample)
NUM("x100", sample.mean()); NUM("s100", sample.std(ddof=1)); NUM("ci_low", b_); NUM("ci_high", h_)
NUM("margin100", (h_ - b_) / 2); NUM("margin_rel", (h_ - b_) / 2 / sample.mean() * 100)
NUM("contains_txt", "is indeed inside" if b_ <= mu25 <= h_ else "is not inside")
```
<!--output-->
```text
NUM x100 110.93990000000004
NUM s100 91.07216167030973
NUM ci_low 92.8692072996153
NUM ci_high 129.01059270038476
NUM margin100 18.070692700384733
NUM margin_rel 16.288722723190418
NUM contains_txt is indeed inside
```

We found \$110.9 with a standard deviation of \$91.1; the 95% interval is [\$92.9, \$129.0], with a **half-width of \$18.1**. The true mean (\$102.3) is indeed inside the interval. So the owner can be told: with 100 orders, the average order value is known to within about **plus or minus \$18**, or 16%. With an observed average of \$98 and the same precision, "\$110" would therefore not be ruled out: it would lie inside the interval.

#### What does "95%" mean?

The "95%" does **not** describe the probability that $\mu$ is in *this* interval (once the interval is computed, $\mu$ is in it or it is not). It describes the **method**: if we repeated the sampling a great many times, **95% of the intervals built this way would contain** the true value. Let us check: we build 1,000 intervals from 1,000 samples of 100 orders.

```python hide
rng_i = np.random.default_rng(5)
cis = np.array([mean_ci(rng_i.choice(pop, 100, replace=False)) for _ in range(1000)])
covers = (cis[:, 0] <= mu25) & (mu25 <= cis[:, 1])
NUM("coverage", covers.mean() * 100); NUM("n_misses", (~covers).sum())
fig, ax = plt.subplots(figsize=(8.6, 4.2))
for i in range(40):
    col = BLUE if covers[i] else RED
    ax.plot(cis[i], [i, i], color=col, lw=2 if not covers[i] else 1.4)
    ax.plot(cis[i].mean(), i, "o", color=col, ms=3)
ax.axvline(mu25, color=INK, lw=1.4)
ax.text(mu25 + 0.5, 43, f"true mean ${mu25:.1f}", fontsize=9)
ax.set_ylim(-1, 45); ax.set_yticks([]); ax.set_xlabel("average order value ($)"); ax.set_title("40 confidence intervals at 95%, built on 40 samples of 100 orders")
ax.grid(axis="y", visible=False)
style.save(fig, "ch01-ci.png")
```
<!--output-->
```text
NUM coverage 94.19999999999999
NUM n_misses 58
figure: ch01-ci.png
```

![Forty 95% confidence intervals, each built on a different sample of 100 orders. The vertical line is the true mean; the blue intervals contain it, the red ones miss it.](figures/ch01-ci.png)

Of the 1,000 intervals, **94.2%** contain the true mean: 58 miss it, slightly more than the 50 expected. With 1,000 draws, a gap of this size can come from chance alone; the skewness of order values may also play a part, since the central limit theorem is only an approximation. Among the first 40, shown in the figure, the ones in red miss it: that is the **price** of a confidence level of 95% and not 100%. To aim for 99%, we widen the interval (coefficient 2.58 instead of 1.96); to get a narrower interval, we pay with a lower confidence level, or with a larger sample.

> ⚠️ **Three wrong readings to avoid.** (1) "There is a 95% chance that $\mu$ is in the interval": the randomness is in the sample, not in $\mu$. (2) "95% of orders are in the interval": the interval is about the **mean**, not about individual orders, which range from \$2 to \$988. (3) "Two overlapping intervals prove that there is no difference": it is subtler than that, and it is the subject of the tests in Volume III.

### 1.3.4 The confidence interval of a proportion

Many business questions are about a **proportion**: the return rate, the share of satisfied customers, the open rate of an email. The owner asks: "Out of 400 website lines, 36 were returned: is the rate 9%?" The observed figure is $\hat p=36/400=9.0\%$. Its standard error is

$$\text{standard error}(\hat p)=\sqrt{\frac{\hat p\,(1-\hat p)}{n}}=\sqrt{\frac{0.09\times0.91}{400}}\approx0.0143,$$

and the 95% interval is $\hat p\pm1.96\times0.0143$, that is, 9.0% ± 2.8 percentage points: **[6.2%, 11.8%]**. Even with 400 lines, the return rate is known only to within nearly three percentage points, which is a lot for a rate of 9%. Let us see what a draw of 400 lines from the data gives.

```python
from tools_ch01 import proportion_ci
web = lines.merge(orders[["order_id", "channel"]], on="order_id").query("channel == 'Website'")
returned = web["line_id"].isin(pd.read_csv("data/returns.csv")["line_id"]).values
draw = np.random.default_rng(8).choice(returned, 400, replace=False)
print("observed rate:", round(draw.mean(), 4), "| Wald CI:", np.round(proportion_ci(draw.sum(), 400), 4))
```
<!--output-->
```text
observed rate: 0.0975 | Wald CI: [0.0684 0.1266]
```

```python hide
assert abs(36 / 400 - 0.09) < 1e-12 and abs(np.sqrt(0.09 * 0.91 / 400) - 0.0143) < 5e-5 and abs(1.96 * 0.0143 - 0.028) < 5e-4
pv = returned.mean()
NUM("p_true", pv * 100); NUM("p_hat", draw.mean() * 100)
w = proportion_ci(draw.sum(), 400); wi = proportion_ci(draw.sum(), 400, method="wilson")
NUM("w_low", w[0] * 100); NUM("w_high", w[1] * 100); NUM("wi_low", wi[0] * 100); NUM("wi_high", wi[1] * 100)
NUM("p_true_ok", int(w[0] <= pv <= w[1]))
```
<!--output-->
```text
NUM p_true 8.981732070365359
NUM p_hat 9.75
NUM w_low 6.843006849408423
NUM w_high 12.656993150591578
NUM wi_low 7.214511778538757
NUM wi_high 13.05122791537211
NUM p_true_ok 1
```

Of these 400 lines, 39 were returned: 9.75%, with an interval of [6.8%, 12.7%]. The return rate of the website as a whole is 8.98%. When the proportion is **close to 0 or 1**, or the sample is small, the "Wald" interval above (symmetric around $\hat p$) becomes unreliable (it can even drop below 0%); the **Wilson** interval, which is slightly asymmetric, gives [7.2%, 13.1%] here, and it is the one to prefer. Above all, remember the **order of magnitude**: for a proportion near 50%, the margin is about $1/\sqrt n$ (3 percentage points for $n=1{,}000$, 5 for $n=400$).

```python hide
NUM("k400", draw.sum())
```
<!--output-->
```text
NUM k400 39
```

### 1.3.5 How many observations do you need?

Before a survey, one question dominates: **what sample size** do we need to reach a given precision? We turn the formulas around. For a **mean** and a desired margin of error $e$:

$$n=\left(\frac{1.96\,\sigma}{e}\right)^2.$$

We always round up to the next whole number. To know the average order value to within plus or minus \$5, with a standard deviation of \$82.3, we need $n=(1.96\times82.3/5)^2$, that is, **1,041 orders**. At ±\$10, we need a quarter of that: 261. For a **proportion** $p$ and a margin $e$:

$$n=\frac{1.96^2\;p\,(1-p)}{e^2}.$$

For a return rate of about 9%, known to within ±2 percentage points, we need $n=1.96^2\times0.09\times0.91/0.02^2$, that is, **787 lines**; within ±1 point, **3,147**. If we know nothing about $p$, we take the worst case, $p=0.5$ (where the product $p(1-p)$ is largest): ±3 points then require 1,068 respondents (1,067.1 before rounding up), the classic figure of opinion polls.

```python hide
NUM("n_mean5", (1.96 * sig25 / 5) ** 2); NUM("n_mean10", (1.96 * sig25 / 10) ** 2)
NUM("n_prop2", 1.96 ** 2 * 0.09 * 0.91 / 0.02 ** 2); NUM("n_prop1", 1.96 ** 2 * 0.09 * 0.91 / 0.01 ** 2)
NUM("n_prop_worst", 1.96 ** 2 * 0.25 / 0.03 ** 2)
assert [int(np.ceil((1.96 * 82.3 / e) ** 2)) for e in (5, 10)] == [1041, 261]
assert [int(np.ceil(1.96 ** 2 * a / e ** 2)) for a, e in ((0.09 * 0.91, 0.02), (0.09 * 0.91, 0.01), (0.25, 0.03))] == [787, 3147, 1068]
```
<!--output-->
```text
NUM n_mean5 1041.399365436449
NUM n_mean10 260.34984135911225
NUM n_prop2 786.5675999999999
NUM n_prop1 3146.2703999999994
NUM n_prop_worst 1067.111111111111
```

Two points of method. First, **these formulas assume a sample drawn at random from a population much larger** than the sample itself. When the sample is a sizable fraction of the population (say more than 5%), the error is smaller: we multiply it by the **finite population correction** $\sqrt{(N-n)/(N-1)}$. For 400 orders drawn from 12,946, it is 0.984 (negligible); for 5,000 orders, 0.78. Second, **precision has a cost that grows very fast**: going from ±\$10 to ±\$5 takes four times as many orders, and from ±\$5 to ±\$2.50 four times as many again. It often pays more to **draw a small sample well** than to enlarge a bad one, which brings us to the last question.

```python hide
NUM("fpc400", np.sqrt((len(pop) - 400) / (len(pop) - 1))); NUM("fpc5000", np.sqrt((len(pop) - 5000) / (len(pop) - 1)))
```
<!--output-->
```text
NUM fpc400 0.9844680231111569
NUM fpc5000 0.7834715902413655
```

### 1.3.6 Biases, which size does not fix

Everything so far in this section measures the error due **to chance**. It disappears as $n$ grows. There is another kind of error, **bias**, which **never** disappears with size: it comes from the **way** the sample was put together, and a large biased sample simply gives a wrong answer **with great confidence**.

Here is an example from the shop. The owner wants to know: "**On average, how many orders does a customer place in three years?**" There are two ways to question the data:

- **Method A**: draw 300 customers at random from the list of the 6,000 registered customers and count their orders.
- **Method B**: draw 300 *orders* at random ("the customers we meet at the checkout") and count, for each one, the orders of its customer.

Method B seems natural ("we take people who buy"); but a customer who orders 40 times is **40 times as likely** to be met as a customer who orders only once. Loyal customers are overrepresented.

```python hide
cnt = od.groupby("customer_id").size().reindex(cust["customer_id"], fill_value=0)
true_mean = cnt.mean()
rng_b = np.random.default_rng(6)
est_a = np.array([cnt.sample(300, random_state=int(rng_b.integers(1e9))).mean() for _ in range(1000)])
order_customers = od["customer_id"].values
est_b = np.array([cnt.loc[rng_b.choice(order_customers, 300)].values.mean() for _ in range(1000)])
NUM("true_mean", true_mean); NUM("est_a", est_a.mean()); NUM("est_b", est_b.mean())
NUM("sd_a", est_a.std()); NUM("sd_b", est_b.std())
buyers = cnt[cnt > 0]
NUM("n_without", (cnt == 0).sum()); NUM("max_orders", cnt.max())
big = rng_b.choice(order_customers, 3000)
vals_b = cnt.loc[big].values
b_, h_ = T.mean_ci(vals_b)
NUM("bb_low", b_); NUM("bb_high", h_)
fig, ax = plt.subplots(figsize=(8.4, 3.4))
ax.hist(est_a, bins=30, color=BLUE, alpha=0.75, label="method A: customers drawn from the list")
ax.hist(est_b, bins=30, color=ORANGE, alpha=0.75, label="method B: customers met at the checkout")
ax.axvline(true_mean, color=INK, lw=1.6)
ax.set_ylim(0, 125)
ax.text(true_mean + 0.2, 118, "truth", fontsize=9)
ax.set_xlabel("estimated average number of orders per customer (samples of 300)"); ax.set_ylabel("number of samples"); ax.legend(fontsize=8.5, loc="upper right")
style.save(fig, "ch01-bias.png")
```
<!--output-->
```text
NUM true_mean 6.065833333333333
NUM est_a 6.057113333333334
NUM est_b 15.876633333333332
NUM sd_a 0.4368312926825031
NUM sd_b 0.6940051864999922
NUM n_without 1194
NUM max_orders 88
NUM bb_low 15.594752614749892
NUM bb_high 16.46658071858344
figure: ch01-bias.png
```

![Two ways of estimating the average number of orders per customer, with 1,000 samples of 300 each. Method A (blue), which draws customers from the list, is centered on the truth (black line). Method B (orange), which draws orders, is centered far above it: the bias does not depend on the size of the sample.](figures/ch01-bias.png)

The truth is **6.07 orders per customer** (counting the 1,194 registered customers who never ordered). Method A gives 6.06 on average, with a standard error of 0.44: no bias. Method B gives **15.88** on average, more than two and a half times the truth. And it is not a matter of size: with 3,000 orders drawn by method B, the 95% confidence interval becomes [15.6, 16.5], **very narrow and very wrong**. It is the perfect picture of being "precisely wrong".

The same mechanism is at work everywhere: the survey of customers who **agreed** to answer (the unhappy and the enthusiastic respond more than the indifferent), the analysis of customers who are **still active** (those who left are forgotten), the study of **success stories** only. Section 5.3 comes back to it in the context of surveys.

> ⚠️ **Sampling error, bias, measurement error: three different things.** **Sampling error** comes from the luck of the draw; it decreases as $1/\sqrt n$ and is quantified by the confidence interval. **Selection bias** comes from the way the sample is put together; it does not decrease with $n$ and does **not** show in the confidence interval. **Measurement error** comes from the way we observe (a typing error, a badly worded question, a faulty sensor); when it always pushes in the same direction, it too persists as $n$ grows. A narrow interval only guarantees that little is left to chance, **never** that there is no error.

> ✅ **Key takeaways.** (1) A sample statistic varies from one draw to the next; its standard deviation is the standard error, $\sigma/\sqrt n$ for a mean (to halve it, quadruple $n$). (2) The central limit theorem makes the mean approximately normal, hence the interval $\bar x\pm t\,s/\sqrt n$; "95%" describes the method, not a probability about $\mu$. (3) A proportion has standard error $\sqrt{\hat p(1-\hat p)/n}$; $n$ is found by turning the formula around. (4) No sample size fixes a selection bias: always ask "**how did these observations get into my file?**".

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.9 and 1.10.
