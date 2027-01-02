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

```python hide-code
ranked = np.sort(np.r_[a, b])[::-1]
print("share of the 120 largest amounts (1% of contacts) in the total:", round(ranked[:120].sum() / ranked.sum(), 3))
```
<!--output-->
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

```python hide-code
share_a = site.loc[site["group"] == "A", "device"].value_counts(normalize=True)
rate_b = site[site["group"] == "B"].groupby("device")["ordered"].mean()
reweighted = float((share_a * rate_b).sum())
print("conversion of B reweighted to the device mix of A:", round(reweighted * 100, 2), "% | gap with A:", round((reweighted - site.loc[site["group"] == "A", "ordered"].mean()) * 100, 2), "points")
pv6 = []
for (dv, nv), x in site.groupby(["device", "new_visitor"]):
    t6 = x.groupby("group")["ordered"].agg(["sum", "size"])
    pv6.append(O.two_proportions(t6.loc["A", "sum"], t6.loc["A", "size"], t6.loc["B", "sum"], t6.loc["B", "size"])["p"])
rng = np.random.default_rng(1)
print("power on mobile for +0.75 points: level 5%:", round(O.simulated_power(rng, 0.0347, 0.0422, 11656, 20000), 2), "| level 5% / 3:", round(O.simulated_power(rng, 0.0347, 0.0422, 11656, 20000, 0.05 / 3), 2))
print("six subgroups: raw p from", round(min(pv6), 3), "to", round(max(pv6), 3), "| adjusted p (Holm) from", round(O.holm(pv6).min(), 2), "to", round(O.holm(pv6).max(), 2))
```
<!--output-->
```text
conversion of B reweighted to the device mix of A: 3.63 % | gap with A: 0.1 points
power on mobile for +0.75 points: level 5%: 0.85 | level 5% / 3: 0.73
six subgroups: raw p from 0.069 to 0.977 | adjusted p (Holm) from 0.41 to 0.98
```

```python hide
fig, ax = plt.subplots(figsize=(6.4, 2.9))
labels = [f"{r['device']}\n({r['sessions']:,} sessions)" for _, r in res.iterrows()]
y = np.arange(3)[::-1]
ax.errorbar(res["gap (pts)"], y, xerr=[res["gap (pts)"] - res["CI low"], res["CI high"] - res["gap (pts)"]], fmt="o", color=BLUE, capsize=4)
ax.axvline(0, color=MUTED, lw=1); ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=8)
for yi, (_, r) in zip(y, res.iterrows()):
    ax.text(r["CI high"] + 0.1, yi, f"p = {r['raw p']:.3f}  (Holm: {r['adjusted p (Holm)']:.3f})", va="center", fontsize=8)
ax.grid(axis="y", visible=False); ax.set_ylim(-0.4, 2.4); ax.set_xlim(-3, 4.2); ax.set_xlabel("Gap in conversion B − A (points), with 95% confidence interval")
ax.set_title("Effect of the new checkout page, by device", loc="left")
fig.savefig("figures/ch02-devices.png", dpi=200, bbox_inches="tight"); plt.close(fig)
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

```python hide
fig, ax = plt.subplots(figsize=(6.4, 3.3))
for k in range(30):
    ax.plot(np.arange(1, 22), P[k], color=BLUE, alpha=0.35, lw=1)
ax.axhline(0.05, color=RED, lw=1.5, ls="--"); ax.set_yscale("log"); ax.set_ylim(0.002, 1.1); ax.set_xticks([1, 7, 14, 21])
ax.text(12.1, 0.041, "5% level", color=RED, fontsize=8, va="top", bbox=dict(facecolor="white", edgecolor="none", pad=1, alpha=0.8))
ax.set_xlabel("Day of the test"); ax.set_ylabel("p-value computed that day (log scale)")
ax.set_title('30 A/A tests followed day after day: no effect, and yet some "wins"', loc="left")
fig.savefig("figures/ch02-peeking.png", dpi=200, bbox_inches="tight"); plt.close(fig)
assert (P[:30] < 0.05).any(axis=1).sum() == 8 and (P[:30, -1] < 0.05).sum() == 2
```

![Thirty A/A tests (with no effect at all) followed for 21 days: p-value of each day on a logarithmic scale; eight curves fall below the 5% level on at least one day, and most of them climb back afterwards.](figures/ch02-peeking.png)

Three remedies, from the simplest to the most sophisticated: **fix the duration and the size in advance and conclude only at the end** (the golden rule); simply **look** at the dashboard without deciding, keeping the decision for the planned date; or, if you want to be able to stop earlier, use a **sequential** method designed for that purpose ("alpha spending" tests adjust the significance level at each look).

```python hide-code
day = pd.to_datetime(site["date"])
min_p = 1.0
for dj in sorted(day.unique()):
    x = site[day <= dj].groupby("group")["ordered"].agg(["sum", "size"])
    min_p = min(min_p, O.two_proportions(x.loc["A", "sum"], x.loc["A", "size"], x.loc["B", "sum"], x.loc["B", "size"])["p"])
print("smallest cumulative p-value over the 21 days of the checkout page test:", round(min_p, 3))
```
<!--output-->
```text
smallest cumulative p-value over the 21 days of the checkout page test: 0.122
```

On the real checkout page test, the cumulative p-value never fell below 0.12 (the smallest is 0.122): the trap would not have caught us this time, but chance could have decided otherwise.

### 2.2.7 Novelty, interference, and duration

Three other sources of error are corrected by the design: novelty, interference, and duration.

#### The novelty effect

An unusual subject line first attracts curiosity, then the effect fades. Let us look at the gap in open rates between B and A by sending hour.

```python hide-code
tr = pd.cut(email["send_hour"], [-1, 5, 11, 17, 23], labels=["0-5 h", "6-11 h", "12-17 h", "18-23 h"])
op = email.groupby([tr, "group"], observed=True)["opened"].mean().unstack()
print("gap in open rates B − A by sending-hour band (points):", ((op["B"] - op["A"]) * 100).round(1).to_dict())
```
<!--output-->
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
