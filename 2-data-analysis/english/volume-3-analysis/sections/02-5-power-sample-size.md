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

```python hide
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
ns = np.linspace(500, 45000, 200)
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for (pa, pb, lab, col) in [(0.030, 0.034, "3.0% → 3.4% (+0.4 pts)", BLUE), (0.030, 0.038, "3.0% → 3.8% (+0.8 pts)", ORANGE), (0.030, 0.045, "3.0% → 4.5% (+1.5 pts)", AQUA)]:
    es = proportion_effectsize(pb, pa)
    ax.plot(ns, [NormalIndPower().power(es, nobs1=n, alpha=0.05) for n in ns], color=col, label=lab)
ax.axhline(0.8, color=MUTED, ls="--", lw=1); ax.axvline(6000, color=RED, ls=":", lw=1.2)
ax.text(6300, 0.05, "6,000 per group (actual test)", color=RED, fontsize=8)
ax.xaxis.set_major_formatter("{x:,.0f}"); ax.set_xlabel("Contacts per group"); ax.set_ylabel("Power (probability of detecting the effect)"); ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.set_title("Power of a test of two proportions, by group size", loc="left", fontsize=10)
fig.savefig("figures/ch02-power.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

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

```python hide
effects = np.linspace(0.04, 0.5, 100)
days_n = [2 * O.size_two_proportions(0.05, 0.05 * (1 + e)) / per_day for e in effects]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.plot(effects * 100, days_n, color=BLUE, lw=2); ax.set_yscale("log")
for jr, lab in [(7, "1 week"), (30, "1 month"), (90, "3 months"), (365, "1 year")]:
    ax.axhline(jr, color=MUTED, lw=0.7, ls=":"); ax.text(46, jr * 1.07, lab, fontsize=8, color=MUTED, ha="right")
ax.set_xlabel("Relative improvement in conversion to detect (%)"); ax.set_ylabel("Duration of the test (days, log scale)")
ax.set_title("At the 2025 traffic, a test sees only large effects (baseline: 5% conversion)", loc="left", fontsize=10)
fig.savefig("figures/ch02-test-duration.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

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
