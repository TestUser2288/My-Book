## 13.2 Monte Carlo simulation

The tornado varies **one parameter at a time** and does not say **how far operating income can go** when everything varies at once. Monte Carlo simulation answers this second question: we **draw** the uncertain parameters at random from plausible distributions, compute the operating income for each draw, and look at the **distribution** of the results. The name comes from the casinos; there is nothing mysterious about the method: it is repetition.

### 13.2.1 From the tornado to the distribution

The principle takes four steps: (1) choose a **distribution** (mean and spread) for each uncertain parameter; (2) draw, say, 10,000 sets of parameters; (3) compute the operating income of each set with **the same model** as in section 13.1; (4) read the distribution (median, interval, probability of a loss). The model does not change: only the way we feed it does. We no longer simulate the year 2025 repeated as it was, but **next year**, with its uncertainties: prices indexed by 3% (raised in line with expected costs), costs that go up, traffic that grows a little.

### 13.2.2 The distributions of the parameters: where do they come from?

This is the delicate part, and the one to show the owner: **every distribution must have a justification**, drawn from the data or declared as an **assumption**. We keep the two apart.

```python hide-code
x = T["lines"].merge(T["orders"][["order_id", "order_date", "channel"]], on="order_id")
x = x[x["order_date"] >= "2025-01-01"]
w = T["sessions"].assign(m=lambda d: d["date"].str[:7])
cs = x[x["channel"] == "Website"].assign(m=lambda d: d["order_date"].str[:7]).groupby("m").agg(rev=("amount", "sum"), n=("order_id", "nunique"))
cs["s"] = w.groupby("m").size(); cs["conv"] = cs["n"] / cs["s"]; cs["order_value"] = cs["rev"] / cs["n"]
cv_conv = cs["conv"].std() / cs["conv"].mean() / np.sqrt(12); cv_order = cs["order_value"].std() / cs["order_value"].mean() / np.sqrt(12)
rt = T["returns"].merge(x[["line_id", "order_date"]], on="line_id")
tx = (rt.assign(m=rt["order_date"].str[:7]).groupby("m")["refund_amount"].sum() / x.assign(m=x["order_date"].str[:7]).groupby("m")["amount"].sum()) * 100
sd_ret_month = tx.std()
print(f"website conversion : relative variation from month to month {cs['conv'].std() / cs['conv'].mean() * 100:.1f}%, of the annual average {cv_conv * 100:.1f}%")
print(f"website order value: relative variation from month to month {cs['order_value'].std() / cs['order_value'].mean() * 100:.1f}%, of the annual average {cv_order * 100:.1f}%")
print(f"return rate        : standard deviation of one month {sd_ret_month:.2f} point, of the annual average {sd_ret_month / np.sqrt(12):.2f} point")
```
<!--output-->
```text
website conversion : relative variation from month to month 15.4%, of the annual average 4.4%
website order value: relative variation from month to month 7.2%, of the annual average 2.1%
return rate        : standard deviation of one month 0.38 point, of the annual average 0.11 point
```

Three parameters rest on **data**: conversion, order value (used here as a stand-in for the number of items per order), and returns can be measured month by month in 2025. The standard deviation of one **month** overstates the uncertainty of a **year** (the variations offset each other); an average of 12 independent months varies by the monthly standard deviation divided by $\sqrt{12}$. For conversion, this gives an annual uncertainty of **4.4%**; for order value, **2.1%**. These two values assume that next year's level will be that of 2025, apart from monthly ups and downs: a lasting change would add to them. For returns, we deliberately keep the standard deviation **of one month** (0.38 point, rounded to 0.4) rather than that of an annual average (0.11 point), because the level of returns can shift durably from one year to the next (a new carrier, a new product range): this is a choice of **caution**, declared as such.

The other six distributions are **assumptions**, and we have to say so. Here are all nine:

| Parameter | Mean | Standard deviation | Justification |
|----------------|------|---------|--------------------------------|
| Website traffic | +4% | 6% | assumption: growth in orders over the last three years (+5% to +8% a year); the standard deviation is a choice |
| Conversion | 0% | 4.4% | **data**: monthly variability of 2025, scaled to the year |
| Items per order | +1% | 2.1% | **data** (same method); mean: assumption |
| Footfall in the physical shop | +2% | 4% | assumption, rather optimistic: orders in the shop fell by 3.1% in 2025 (monthly footfall varies by 25%, but mostly with the season) |
| Purchase cost of products | +2% | 3% | assumption: suppliers' announcements |
| Cost of a paid session | +5% | 10% | assumption: rising cost of online advertising |
| Return rate (points) | 0 | 0.4 | **data** (months), caution |
| Delivery cost per parcel | 0% | 5% | assumption: carriers' contracts |
| Fixed costs | +3% | 1% | assumption: indexation of rent and wages |

Two parameters are **handled separately**: the **price**, which is a **decision** of the owner (we set it, we do not draw it), and the **elasticity**, drawn uniformly between 0.6 and 1.8 (a range that contains the default value 1.2 and expresses our ignorance).

> ⚠️ **Pitfall.** A "reasonable" distribution is not a "measured" distribution. In this table, **six rows out of nine** are assumptions. The result of the simulation inherits this: it is worth no more than its weakest assumptions. Write them in the report.

### 13.2.3 Next year's operating income, as a distribution

We simulate next year with a **price indexation of 3%** (the current policy). The code simply adjusts the means, then evaluates the model on 10,000 draws.

```python
P = dict(O.PARAMS_MC)                                            # then the means for next year:
P.update(traffic=(0.04, 0.06), order_size=(0.01, 0.021), footfall=(0.02, 0.04))
sims = O.draws(10000, seed=1, params=P)                          # 10,000 sets of parameters
res = O.income_fast(b, sims, price=0.03)                         # operating income for each set
```

```python hide
q = np.quantile(res, [0.1, 0.5, 0.9])
fig, ax = plt.subplots(figsize=(6.8, 3.6))
ax.set_axisbelow(True)
ax.hist(res / 1000, bins=60, color=BLUE, alpha=0.85, edgecolor="white", linewidth=0.3)
ax.set_ylim(0, ax.get_ylim()[1] * 1.28)
top = ax.get_ylim()[1]
for v, lab, col, ha in ((q[0], "10th percentile", ORANGE, "right"), (q[1], "median", INK2, "center"), (q[2], "90th percentile", AQUA, "left")):
    ax.axvline(v / 1000, color=col, lw=1.4, ymax=0.84)
    ax.text(v / 1000, top * 0.97, f"{lab}\n{v / 1000:.0f}".replace("-", "−"), color=col, fontsize=8, va="top", ha=ha)
ax.axvline(0, color=RED, lw=1.0, ls="--")
ax.set_xlabel("Next year's operating income, after returns ($ thousand)")
ax.set_ylabel("Number of draws")
ax.set_title("10,000 simulated versions of next year, prices indexed by 3%", loc="left")
ax.grid(axis="x", visible=False)
save(fig, "ch13-monte-carlo.png")
```
<!--output-->
```text
figure: ch13-monte-carlo.png
```

![Distribution of next year's operating income over 10,000 draws, with the 10th percentile, the median, and the 90th percentile. The dashed red line marks the loss threshold.](figures/ch13-monte-carlo.png)

```python hide-code
print(f"median                     : {q[1]:>9,.0f} dollars")
print(f"80% interval (10% to 90%)  : {q[0]:>9,.0f} dollars to {q[2]:,.0f} dollars")
print(f"mean                       : {res.mean():>9,.0f} dollars")
print(f"probability of a loss      : {(res < 0).mean() * 100:>8.1f}%")
print(f"standard deviation         : {res.std():>9,.0f} dollars")
```
<!--output-->
```text
median                     :    17,834 dollars
80% interval (10% to 90%)  :   -11,755 dollars to 49,067 dollars
mean                       :    18,213 dollars
probability of a loss      :     22.6%
standard deviation         :    23,926 dollars
```

The **median** operating income is **\$17,834**, but the **80% interval** runs from **−\$11,755 to \$49,067**: a span of \$60,000, more than three times the median. In the model, the probability of ending the year **with a loss** is **22.6%** (the share of draws below zero): a little more than one chance in five. These three figures (median, interval, probability of a loss) say much more than the "central" income of \$17,979 that a single calculation with the average values would have given: they show that next year's operating income is **fragile**. Section 13.2.6 will show where this fragility comes from: above all, the purchase cost.

> 💡 **Intuition.** The median of the simulation (\$17,834) is very close to the "central" calculation (\$17,979) because the model is almost linear around this point. When the model is strongly nonlinear (thresholds, stocks, saturation effects), the two diverge: this is one of the cases where the simulation really teaches you something that the central calculation does not say.

### 13.2.4 How many simulations?

Each simulation is a random draw: redoing the calculation with **another seed** gives slightly different figures. How many draws does it take for the uncertainty **of the simulation itself** to become negligible? We measure it: we repeat the calculation with 20 different seeds for five sizes, from 100 to 10,000 draws, and look at the spread (largest minus smallest) of the percentiles obtained.

```python hide
sizes = [100, 300, 1000, 3000, 10000]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.set_axisbelow(True)
spreads = {}
for n in sizes:
    qs = np.array([np.quantile(O.income_fast(b, O.draws(n, seed=s, params=P), price=0.03), [0.1, 0.5, 0.9]) for s in range(20)])
    spreads[n] = (qs.max(0) - qs.min(0), qs.mean(0))
    ax.scatter([n] * 20, qs[:, 1] / 1000, color=BLUE, alpha=0.5, s=12)
ax.set_xscale("log")
ax.set_xticks(sizes); ax.set_xticklabels([f"{n:,}" for n in sizes]); ax.minorticks_off()
ax.axhline(np.median(res) / 1000, color=MUTED, lw=1, ls="--")
ax.set_xlabel("Number of draws (log scale)")
ax.set_ylabel("Median income ($ thousand)")
ax.set_title("The median settles down; each dot is a different seed", loc="left")
save(fig, "ch13-convergence.png")
```
<!--output-->
```text
figure: ch13-convergence.png
```

![Median operating income as a function of the number of draws, for 20 different seeds. The more draws there are, the closer the medians get to the stable value (dashed line).](figures/ch13-convergence.png)

```python hide-code
t = pd.DataFrame({"Draws": sizes, "Median: spread ($)": [round(float(spreads[n][0][1])) for n in sizes], "10th percentile: spread ($)": [round(float(spreads[n][0][0])) for n in sizes],
                  "90th percentile: spread ($)": [round(float(spreads[n][0][2])) for n in sizes]})
print(t.to_string(index=False))
```
<!--output-->
```text
 Draws  Median: spread ($)  10th percentile: spread ($)  90th percentile: spread ($)
   100                7912                        12702                        13641
   300                6330                        11579                         7113
  1000                3090                         4714                         5385
  3000                1489                         2865                         3351
 10000                1205                         1850                         1362
```

With **100 draws**, the median varies by more than \$7,000 from one seed to another: useless for a decision. With **10,000 draws**, the spread of the median is below \$1,300 (and that of the 10th and 90th percentiles below \$1,900): negligible next to the width of the 80% interval (\$60,000). For extreme percentiles (the worst 1%), you need many more. Two practical rules: **fix the seed** (so that the report is reproducible) and **check the stability** by redoing the calculation with another seed; if the figures behind the decision change, increase the number of draws.

> ⚠️ **Pitfall.** More draws do not make the future more certain. With a million draws, the 80% interval would still be about \$60,000 wide: only its bounds would be known more precisely. The number of draws reduces the error **of the calculation**; only better information about the parameters (a signed supplier contract, for example) narrows the interval.

### 13.2.5 When parameters move together

Draws in which each parameter varies **independently** are convenient, but wrong when the parameters are linked. A natural example: when we increase traffic by buying visits, the extra visitors are less qualified and **conversion falls**. The two parameters are **negatively correlated**. What is the effect on the risk? The simplest copula (the Gaussian one: we correlate the two normal draws) lets us test a correlation $\rho$ between traffic and conversion without changing their individual distributions.

```python hide-code
rows = []
for rho in (-0.5, 0.0, 0.5):
    r = O.income_fast(b, O.draws(10000, seed=1, rho=rho, params=P), price=0.03)
    rows.append((rho, r.std(), np.quantile(r, 0.1), np.quantile(r, 0.9), (r < 0).mean() * 100))
t = pd.DataFrame(rows, columns=["Correlation", "Std deviation ($)", "10th percentile ($)", "90th percentile ($)", "P(loss) (%)"])
for c in ["Std deviation ($)", "10th percentile ($)", "90th percentile ($)"]:
    t[c] = t[c].round(0).astype(int)
t["P(loss) (%)"] = t["P(loss) (%)"].round(1)
print(t.to_string(index=False))
```
<!--output-->
```text
 Correlation  Std deviation ($)  10th percentile ($)  90th percentile ($)  P(loss) (%)
        -0.5              23018               -10987                47665         22.1
         0.0              23926               -11755                49067         22.6
         0.5              24816               -12644                50491         23.1
```

The effect exists but remains **modest**: the standard deviation of operating income goes from **\$23,018** (correlation −0.5) to **\$23,926** (independence), then **\$24,816** (correlation +0.5), about 4% more at each step. The reason is simple: here the result is dominated by the **purchase cost**, which is not linked to traffic. Remember the direction of the effect all the same: a **negative correlation** between two parameters that push the result the same way **reduces** the risk (one offsets the other), a positive correlation **increases** it. Ignoring the dependence therefore underestimates the risk when it is positive.

### 13.2.6 An honest reading, and back to the tornado

The simulation gives an impression of precision that we do not have. Three precautions.

> ⚠️ **Precaution 1: the model is not the shop.** The distribution is that of the **model's** results, under the model's assumptions. It does not contain what the model ignores: a website outage, a strike, a competitor moving in, a mild winter. An 80% interval from the simulation does not promise that the real result has 8 chances in 10 of falling inside it; take it as a **minimum** of uncertainty.

```python hide
for sd in (0.01, 0.05):
    r = O.income_fast(b, O.draws(10000, seed=1, params={**P, "purchase_cost": (0.02, sd)}), price=0.03)
    print("NUM loss_probability_sd", sd, round((r < 0).mean() * 100, 1))
```
<!--output-->
```text
NUM loss_probability_sd 0.01 11.6
NUM loss_probability_sd 0.05 30.6
```

> ⚠️ **Precaution 2: do not decide on "22.6%".** Decide knowing that the probability depends on assumptions, two thirds of which are an analyst's estimates. With a standard deviation of 5% instead of 3% for the purchase cost, the probability of a loss goes up to 30.6%; with 1%, it drops to 11.6%. Redo the calculation and give the range.

> ⚠️ **Precaution 3: do not forget the levers.** A simulation of the uncertainties alone does not show what the owner **can do** (the price, advertising): that is the subject of section 13.3.

How does the simulation compare with the tornado? We can measure **what share of the variance of operating income** comes from each parameter, by regressing the (standardized) income on the (standardized) drawn parameters: since they are drawn independently, the square of each coefficient is its share.

```python hide-code
names = list(P)
X = np.column_stack([sims[k] for k in names]); Xs = (X - X.mean(0)) / X.std(0); rs = (res - res.mean()) / res.std()
beta = np.linalg.lstsq(Xs, rs, rcond=None)[0]
part = pd.Series(beta ** 2, index=[O.LABELS[k] for k in names]).sort_values(ascending=False)
print((part * 100).round(1).rename("Share of the variance (%)").to_string())
```
<!--output-->
```text
Purchase cost of products            66.4
Website traffic (sessions)            9.6
Items per order                       8.2
Website conversion rate               5.5
Footfall in the physical shop         5.3
Return rate (points)                  0.8
Fixed costs (rent, base staff...)     0.8
Cost of a paid session                0.5
Delivery cost per parcel              0.4
```

**The purchase cost explains two thirds of the uncertainty** (66.4%), far ahead of traffic (9.6%) and items per order (8.2%); returns, fixed costs, paid sessions, and delivery weigh less than 1% each. The total is about 97.5%: the rest comes mainly from the elasticity, which is not in this regression, and from what is not linear in the model. The tornado of section 13.1 (with realistic ranges) already gave almost the same hierarchy; the simulation **quantifies** it and confirms it with all the uncertainties at once. The two tools complement each other: the tornado is **easy to explain** (one parameter, one effect), the simulation is **closer to the real risk** (everything varies, sometimes together). The practical advice for the owner is the same: **securing the purchase cost** (a contract, a negotiated price) reduces the uncertainty more than acting on any other parameter in this table.

> ✅ **Key takeaways.** (1) Monte Carlo = draw the parameters, recompute the same model, read the distribution. (2) **Justify each distribution**: data or declared assumption. (3) Report the **median, the interval, and the probability of a loss**, not a single value. (4) **Fix the seed and check the stability**: 100 draws are not enough; here, 10,000 are. (5) **Dependence** between parameters changes the risk, in a direction that depends on the sign of the correlation. (6) The distribution is that of the **model**, not of the world: it is a minimum of uncertainty, and more draws do not shrink it.

> 📒 **Practice.** Workbook, chapter 13: applications 13.3 and 13.4, exercises 13.5 to 13.7.
