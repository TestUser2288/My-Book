## 1.2 Distributions and the normal curve

Saying that the average order value is \$100 does not tell us **what share** of orders exceeds \$200. To answer this kind of question, we need to know how the values are spread out, that is, their **distribution**. This section presents the few distributions that are enough to describe most of what you meet in business: **counts** (returns, orders), **measurements** (ages), and **amounts**. It also teaches you to recognize when none of these models fits, which happens more often than people think.

### 1.2.1 What is a distribution?

A **distribution** describes **how often** each value (or each interval of values) appears. There are two large families:

- a **discrete** variable only takes isolated values (the number of lines in an order: 1, 2, 3…); its distribution is the list of the probabilities $P(X=k)$;
- a **continuous** variable takes every value in an interval (an order value in dollars, a temperature); we no longer speak of the probability of one exact value (it is zero) but of the probability of falling **within an interval**, which is the **area** under a curve called the **density**.

A histogram is the **observed** picture of a distribution; a theoretical distribution (binomial, Poisson, normal…) is a **model** of it, that is, a formula with one or two parameters that reproduces the shape. The model is handy: it lets us compute probabilities that cannot be read directly from the data (the probability of a rare event, for example), provided that **its assumptions hold**.

The simplest distribution is the **uniform** one: every value has the same probability. The minute at which an order is placed (from 0 to 59) is a good example: nothing sets 5:03 p.m. apart from 5:48 p.m. Orders fall in the first fifteen minutes of the hour with a frequency of 25.0%, very close to the 25% predicted by the uniform distribution ($15/60$).

```python hide
minutes = od["order_time"].str[3:].astype(int)
NUM("share_min15", (minutes < 15).mean() * 100)
NUM("min_freq", minutes.value_counts(normalize=True).min() * 100)
NUM("max_freq", minutes.value_counts(normalize=True).max() * 100)
```
<!--output-->
```text
NUM share_min15 24.97046297568347
NUM min_freq 1.5496634153043
NUM max_freq 1.8216788020332462
```

### 1.2.2 Counting: the binomial and Poisson distributions

#### The binomial distribution: how many returns out of $n$ lines?

The owner wants to know whether a batch of **50 lines sold on the website** can contain 10 returns or more, which would be a warning sign. The website's return rate is 8.98%. Each line is returned or not (two outcomes), independently of the others, with the same probability $p$: this is the setup of the **binomial** distribution with parameters $n=50$ and $p=0.0898$.

The probability of getting exactly $k$ returns is

$$P(K=k)=\binom{n}{k}\,p^k\,(1-p)^{n-k},\qquad E(K)=np,\qquad \text{Var}(K)=np(1-p).$$

The coefficient $\binom nk=\frac{n!}{k!\,(n-k)!}$ counts the ways of choosing which lines are returned. Let us work out the two simplest cases by hand: **no return** ($k=0$), $P(K=0)=(1-p)^{50}=0.9102^{50}$, which is about 0.0091, or 0.9%; and the **expected** number of returns, $np=50\times0.0898=4.49$, with a standard deviation $\sqrt{np(1-p)}$ of 2.02. Getting 10 returns or more therefore means being more than two standard deviations away from the mean: a possible but rare event.

```python
from scipy.stats import binom
print("P(0 returns):", round(binom.pmf(0, 50, 0.0898), 4))
print("P(10 returns or more):", round(binom.sf(9, 50, 0.0898), 4))      # sf(9) = P(K > 9)
```
<!--output-->
```text
P(0 returns): 0.0091
P(10 returns or more): 0.0123
```

To **check** that the model describes the data well, we draw 50 website lines at random from the shop's data, 20,000 times, and count the returns. The left-hand chart below compares the observed frequencies with the probabilities of the model: they match almost perfectly. The observed frequency of "10 returns or more" is 1.24%, against 1.23% expected.

```python hide
p_web = ls.loc["Website", "r"] / ls.loc["Website", "n"]
web = li[li["channel"] == "Website"]["returned"].values
rng = np.random.default_rng(101)
draws = np.array([rng.choice(web, 50, replace=False).sum() for _ in range(20000)])
ks = np.arange(0, 17)
emp = np.array([(draws == k).mean() for k in ks])
theo = stats.binom.pmf(ks, 50, p_web)
NUM("t_web", p_web * 100)
NUM("p0", stats.binom.pmf(0, 50, 0.0898)); NUM("p0_pct", stats.binom.pmf(0, 50, 0.0898) * 100)
NUM("sd_bin", np.sqrt(50 * 0.0898 * (1 - 0.0898)))
NUM("emp_10", (draws >= 10).mean() * 100); NUM("theo_10", stats.binom.sf(9, 50, 0.0898) * 100)
assert abs(p_web - 0.0898) < 5e-5 and abs(50 * p_web - 4.49) < 0.01
assert abs((draws >= 10).mean() - stats.binom.sf(9, 50, p_web)) < 0.004
```
<!--output-->
```text
NUM t_web 8.981732070365359
NUM p0 0.009054022272764141
NUM p0_pct 0.9054022272764142
NUM sd_bin 2.0215830430630346
NUM emp_10 1.24
NUM theo_10 1.2337798822020984
```

#### The Poisson distribution: how many extra lines in an order?

When we **count events in an interval** (a day, an order, an hour) and these events occur **independently** and at a constant average rate $\lambda$, we get the **Poisson** distribution:

$$P(N=k)=e^{-\lambda}\,\frac{\lambda^k}{k!},\qquad E(N)=\text{Var}(N)=\lambda.$$

Its signature is that **the variance equals the mean**. Let us check this on a simple case: the number of lines **beyond the first one** in an order (number of lines minus one). Its mean is 1.31 and its variance 1.31: two nearly equal numbers, which is a good sign. By hand, with $\lambda=1.3$: $P(N=0)=e^{-1.3}\approx0.273$, $P(N=1)=1.3\,e^{-1.3}\approx0.354$, $P(N=2)=\frac{1.3^2}{2}e^{-1.3}\approx0.230$. The right-hand chart compares the observed frequencies with the Poisson distribution: the agreement is excellent.

```python hide
nl = li.groupby("order_id").size()
extra = (nl - 1).values
NUM("lam_lines", extra.mean()); NUM("var_lines", extra.var(ddof=1))
lam = extra.mean()
kk = np.arange(0, 8)
emp_p = np.array([(extra == k).mean() for k in kk])
theo_p = stats.poisson.pmf(kk, lam)
assert abs(np.exp(-1.3) - 0.2725) < 1e-3 and abs(1.3 * np.exp(-1.3) - 0.3543) < 1e-3 and abs(1.3 ** 2 / 2 * np.exp(-1.3) - 0.2303) < 1e-3
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5))
ax = axs[0]
ax.bar(ks, emp * 100, color=BLUE, alpha=0.75, width=0.8, label="observed (20,000 draws)")
ax.plot(ks, theo * 100, "o", color=ORANGE, ms=5, label="binomial distribution (n = 50, p = 8.98%)")
ax.set_ylim(0, 25); ax.set_xticks(range(0, 17, 2))
ax.set_xlabel("number of returns out of 50 website lines"); ax.set_ylabel("frequency (%)"); ax.set_title("Binomial: returns")
ax.legend(fontsize=8, loc="upper right")
ax = axs[1]
ax.bar(kk, emp_p * 100, color=BLUE, alpha=0.75, width=0.8, label="observed (all orders)")
ax.plot(kk, theo_p * 100, "o", color=ORANGE, ms=5, label=f"Poisson distribution (λ = {lam:.2f})")
ax.set_ylim(0, 44)
ax.set_xlabel("lines beyond the first one in an order"); ax.set_ylabel("frequency (%)"); ax.set_title("Poisson: extra lines")
ax.legend(fontsize=8, loc="upper right")
style.save(fig, "ch01-counts.png")
```
<!--output-->
```text
NUM lam_lines 1.3053990932820443
NUM var_lines 1.313416746666211
figure: ch01-counts.png
```

![Two counting distributions against the shop's data. Left: the number of returns in a batch of 50 website lines (blue bars: 20,000 draws from the data; orange dots: binomial distribution). Right: the number of extra lines in an order (bars: observed frequencies; dots: Poisson distribution with the same mean).](figures/ch01-counts.png)

#### When the Poisson distribution no longer fits

Let us now apply the same distribution to a related quantity, the **number of orders per day**. The mean is 33.2 orders, but the variance is 169: **5.1 times** the mean. This is no longer Poisson. The reason is that the days are not comparable: a Saturday in December, just before the holidays, has nothing in common with a Tuesday in August. The Poisson distribution assumes a **constant rate**; here, the rate changes every day, and mixing different rates **inflates the variance**.

If we restrict ourselves to **comparable** days (the Tuesdays without promotion in September and October, over three years), the variance/mean ratio falls to 1.3, much closer to 1 (it stays a little above, because business grows from year to year; and with only 27 days, the estimate itself is noisy). The lesson is a general one: **a model is valid only where its assumptions hold**, and comparing the variance with the mean is a quick test for the Poisson distribution.

```python hide
j = days
NUM("mean_day", j["order_count"].mean()); NUM("var_day", j["order_count"].var(ddof=1)); NUM("ratio_day", j["order_count"].var(ddof=1) / j["order_count"].mean())
h = j[(j["day_of_week"] == 1) & (j["month"].isin([9, 10])) & (j["promo_active"] == 0)]
NUM("ratio_tuesday", h["order_count"].var(ddof=1) / h["order_count"].mean()); NUM("n_tuesday", len(h))
```
<!--output-->
```text
NUM mean_day 33.207116788321166
NUM var_day 169.27852464753525
NUM ratio_day 5.097658002849255
NUM ratio_tuesday 1.3492955064737238
NUM n_tuesday 27
```

### 1.2.3 The normal curve

The **normal** distribution (or Gaussian distribution, the "bell curve") is the most famous of all. It is described by two parameters: the **mean** $\mu$ (the center of the bell) and the **standard deviation** $\sigma$ (its width). Its density is

$$f(x)=\frac{1}{\sigma\sqrt{2\pi}}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right).$$

There is no need to memorize the formula. What you should remember is **three properties**: the curve is **symmetric** around $\mu$; it is **entirely determined** by $\mu$ and $\sigma$; and it follows the **68-95-99.7** rule:

- about **68%** of the values lie within **1 standard deviation** of the mean;
- about **95%** within **2 standard deviations**;
- about **99.7%** within **3 standard deviations**.

The age of the shop's customers is an example. Over the 6,000 customers, the mean age is 43.3 years and the standard deviation 13.7 years. The rule predicts 68% of customers between 30 and 57 years old; we observe **66.3%**. Within two standard deviations (from 16 to 71) we observe **97.4%** (predicted: 95%), and within three, **99.8%** (predicted: 99.7%). The agreement is good: age is roughly normal here. (The isolated peak at age 18, visible in the figure, is an artifact of the simulation: "younger" customers were brought up to 18. In real data, such a peak signals a **cutoff** or a default value, and deserves a check.)

```python hide
age = 2025 - cust["birth_year"]
m_a, s_a = age.mean(), age.std()
NUM("age_mean", m_a); NUM("age_sd", s_a)
for k in (1, 2, 3):
    NUM(f"p{k}", ((age - m_a).abs() <= k * s_a).mean() * 100)
    NUM(f"b{k}_low", m_a - k * s_a); NUM(f"b{k}_high", m_a + k * s_a)
z70 = (70 - m_a) / s_a
NUM("z70", z70); NUM("pct70", stats.norm.cdf(z70) * 100); NUM("emp70", (age >= 70).mean() * 100); NUM("th70", stats.norm.sf(z70) * 100)
NUM("age_skew", age.skew())
fig, ax = plt.subplots(figsize=(8.6, 3.5))
xs = np.linspace(m_a - 4 * s_a, m_a + 4 * s_a, 400)
dens = stats.norm.pdf(xs, m_a, s_a)
for k, col, al in ((3, "#cde2fb", 0.55), (2, "#86b6ef", 0.55), (1, BLUE, 0.45)):
    msk = np.abs(xs - m_a) <= k * s_a
    ax.fill_between(xs[msk], dens[msk], color=col, alpha=al, lw=0)
ax.hist(age, bins=np.arange(16, 90, 2), density=True, color="none", edgecolor=INK2, lw=0.7)
ax.plot(xs, dens, color=ORANGE, lw=2)
for k in (-3, -2, -1, 1, 2, 3):
    ax.axvline(m_a + k * s_a, color=MUTED, lw=0.7, ls=":")
    ax.text(m_a + k * s_a, 0.0335, f"{'+' if k > 0 else '−'}{abs(k)} σ", ha="center", fontsize=8.5, color=INK2)
ax.set_ylim(0, 0.036)
ax.set_xlim(0, 95); ax.set_xlabel("age of customers (years)"); ax.set_ylabel("density"); ax.set_title("The age of customers and the normal curve")
style.save(fig, "ch01-normal.png")
```
<!--output-->
```text
NUM age_mean 43.2925
NUM age_sd 13.668482541446618
NUM p1 66.26666666666667
NUM b1_low 29.62401745855338
NUM b1_high 56.96098254144661
NUM p2 97.39999999999999
NUM b2_low 15.95553491710676
NUM b2_high 70.62946508289323
NUM p3 99.83333333333333
NUM b3_low 2.2870523756601457
NUM b3_high 84.29794762433986
NUM z70 1.9539476982185462
NUM pct70 97.46462985804442
NUM emp70 3.1
NUM th70 2.53537014195558
NUM age_skew 0.1600573776941422
figure: ch01-normal.png
```

![The age of customers (histogram, gray outline) and the normal curve with the same mean and the same standard deviation (orange). The three blue areas correspond to ±1, ±2, and ±3 standard deviations: under the normal curve, they contain about 68%, 95%, and 99.7% of the values.](figures/ch01-normal.png)

#### The $z$-score: measuring in standard deviations

How can we say that a 70-year-old customer is "very old" for this customer base? By placing them **relative to the mean, in number of standard deviations**. This is the **$z$-score**:

$$z=\frac{x-\mu}{\sigma}.$$

For age 70: z = (70 − 43.3) / 13.7 ≈ 1.95.

A score of 1.95 means that the customer is almost two standard deviations **above** the mean. Normal distribution tables (or the Excel formula `=NORM.S.DIST(1.95,TRUE)`, where `TRUE` asks for the cumulative probability) give the probability of being below a given $z$-score: for $z=1.95$, **97.4%** (this is the customer's **percentile**). About **2.5%** of customers should therefore be 70 or older if age were exactly normal; we observe **3.1%**. The $z$-score has a precious advantage: it lets us **compare quantities with different units** (an order of \$250 and an age of 70) by bringing them to the same scale.

> 💡 **Why is the normal curve everywhere?** When we **add up** (or average) many small independent influences, the result is approximately normal, even if each influence is not. This is what the **central limit theorem** establishes, and section 1.3 illustrates it. That is why repeated measurement errors, or the heights of adults of the same sex, often follow a bell curve, and why the **means** of large enough samples are approximately normal, almost whatever the shape of the original data. (The ages of our customers form a bell because the simulation was built that way; in a real population, ages often do not.)

### 1.2.4 When the normal curve does not fit

Order values, on the other hand, are **not** normal: as we saw, their histogram is stretched to the right (skewness 1.85). A normal model fitted to these orders would predict **negative** order values. How can we **check** this other than "by eye"? With a **quantile-quantile plot** (Q-Q plot). We compare each quantile of the data with the corresponding quantile of the normal distribution: if the data are normal, the points line up along a straight line; a bend reveals the departure.

```python hide
xv = od["order_value"].values
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.6))
for ax, vals, title, yl in ((axs[0], xv, "Order values ($)", "observed order value ($)"), (axs[1], np.log(xv), "Logarithm of order values", "log of the observed order value")):
    (osm, osr), (slope, icpt, r) = stats.probplot(vals, dist="norm")
    ax.plot(osm, osr, ".", color=BLUE, ms=2.5, alpha=0.6)
    ax.plot(osm, slope * osm + icpt, color=ORANGE, lw=1.6)
    ax.set_xlabel("quantile of the normal distribution"); ax.set_ylabel(yl); ax.set_title(title)
    ax.text(0.04, 0.9, f"correlation = {r:.3f}", transform=ax.transAxes, fontsize=9)
style.save(fig, "ch01-qq.png")
r_val = stats.probplot(xv, dist="norm")[1][2]; r_log = stats.probplot(np.log(xv), dist="norm")[1][2]
NUM("qq_val", r_val); NUM("qq_log", r_log)
NUM("skew_log", pd.Series(np.log(xv)).skew())
NUM("share_neg", stats.norm.cdf(0, xv.mean(), xv.std()) * 100)
lx = np.log(xv)
NUM("obs_under5", (xv < 5).mean() * 100); NUM("ln_under5", stats.norm.cdf((np.log(5) - lx.mean()) / lx.std()) * 100)
```
<!--output-->
```text
figure: ch01-qq.png
NUM qq_val 0.925057673614618
NUM qq_log 0.9858774621193379
NUM skew_log -0.711080543104352
NUM share_neg 10.68714641319864
NUM obs_under5 1.1649951916472043
NUM ln_under5 0.14681835434796364
```

![Quantile-quantile plots. Left, the order values: the points clearly leave the line (the right tail is much longer than that of a normal distribution). Right, their logarithm: the alignment is much better, but not perfect (at both ends the points fall below the line: there are more very small orders, and fewer very large ones, than a normal distribution of the logarithm predicts).](figures/ch01-qq.png)

The order values form a very clear curve (correlation with the line of 0.925); their **logarithm** lines up much better (0.986). When the logarithm of a variable is roughly normal, the variable is called **log-normal**: this is the typical case of amounts, incomes, and company sizes, which result from **multiplying** effects (a price times a quantity, times a discount…) rather than adding them. The normal model would predict 11% of negative orders, which is absurd; the log-normal model cannot. Yet the plot shows that the log-normal is itself **only an approximation** (remaining skewness of −0.71): very small orders are more numerous than the model predicts (1.2% of orders are below \$5, against 0.1% predicted), and very large ones less numerous.

What should you do with a variable that is not normal? Three approaches are common. You can **transform** it (the logarithm) to get back to a bell. You can **change the summary**: median and percentiles instead of mean and standard deviation, which assumes no particular shape. Or you can **assume nothing** and let the data speak (simulation, so-called "nonparametric" methods). What matters is **not to apply** a 68-95-99.7 rule **by reflex** to a variable that is not bell-shaped.

#### Which distribution for which phenomenon?

| Phenomenon in the shop | Plausible distribution | Parameters | What to check |
|------------------|------------------------|------------------------|------------------|
| Minute of an order | uniform | none | equal frequencies |
| Returns among $n$ lines | binomial | $n$, $p$ (9.0% for the website) | independence, constant $p$ |
| Extra lines per order | Poisson | $\lambda$ (1.3) | variance ≈ mean |
| Orders per day | Poisson **within a homogeneous group of days** | a varying $\lambda$ | variance ≈ mean within the group |
| Age of customers | normal | $\mu$ (43 years), $\sigma$ (14 years) | Q-Q plot, symmetry |
| Value of an order | skewed; log-normal as a first approximation | mean and standard deviation of the logarithm | Q-Q plot of the logarithm |

> ✅ **Key takeaways.** (1) A theoretical distribution is a model of the shape of the data; it lets you compute probabilities, **if its assumptions hold**. (2) Binomial to count successes out of $n$ trials, Poisson to count events in an interval (variance = mean). (3) The normal curve is described by $\mu$ and $\sigma$; the $z$-score measures in standard deviations; the 68-95-99.7 rule only makes sense for a bell-shaped variable. (4) Amounts are skewed: take the logarithm, or summarize with the median and percentiles; check with a Q-Q plot.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 and 1.7.
