## 6.3 Choosing a cover

Knowing how to price a layer does not tell us whether to buy it. This section takes the side of the **cedent**: it simulates the annual loss, measures how much volatility and capital each reinsurance program removes, and compares this with its cost. It ends with what can go wrong: a reinsurer that does not pay, a cover that runs out, a price that looks too good.

### 6.3.1 The cedent's model

To compare programs, we need a **model of the cedent's annual result**. Ours is simple on purpose:

- the number of claims in the year follows a Poisson distribution with mean 249 (2025 exposure level);
- each amount is drawn with replacement from the observed claims (we use the **empirical** distribution, not the truth);
- the original premium $P$ is set so that expected claims are **70%** of $P$, expenses **25%** and the expected margin **5%**;
- the gross annual result is $R=0.75\,P-S$, where $S$ is the gross annual loss.

We measure a program with four quantities: the **mean** and the **standard deviation** of the result, the **probability of ruin** (a result below $-C_0$, with a starting capital $C_0$ of \$8 million), and the **unexpected loss** $K=E[R]-q_{0.5\%}(R)$, the capital to hold in order to absorb a 1-in-200 year. $K$ is a simplified version of regulatory capital (99.5% VaR over one year, section 4.2); VaR and expected shortfall are covered in detail in section 3.1.

```python
simu = T.simulate(N=20000, seed=2026)          # 20,000 years at the 2025 exposure level
premium = simu["gross"].mean() / 0.70          # claims 70%, expenses 25%, margin 5%
gross_result = 0.75 * premium - simu["gross"]  # premium net of expenses, minus the claims
K0 = gross_result.mean() - np.percentile(gross_result, 0.5)
print(f"premium ${premium/1e6:.1f}M  mean result {gross_result.mean()/1e6:.2f}  standard deviation {gross_result.std()/1e6:.2f}  K {K0/1e6:.1f}")
```
<!--output-->
```text
premium $41.3M  mean result 2.06  standard deviation 4.95  K 14.3
```

The original premium is \$41.3 million; the mean result is \$2.06 million (5% of the premium), with a standard deviation of \$4.95 million, **more than twice the expected result**: about one year in three shows a loss. One year in 200, the result falls to -\$12.2 million, which gives a $K$ of \$14.3 million. With a capital of \$8 million, the one-year probability of ruin is 3.0%.

> ⚠️ **Limits of the model.** The claims are drawn **from those already observed**: a simulated year cannot contain a claim larger than the largest one observed (\$4,310,320). The tail is therefore **truncated**, and the capital figures below are **minimums**. Nor do we simulate any catastrophic event at this stage (that is the subject of 6.3.3).

### 6.3.2 Comparing programs

Five programs are compared with the case without reinsurance. The prices are **assumptions made for the example**, not quotes: for the excess of loss covers, the premium is the simulated expected recoveries multiplied by $1+$ a loading; for the quota share, the ceded premium is 20% of $P$ and the ceding commission is 25% of the ceded premium (it covers the expenses, see 6.1.2).

| Program | Loading | Annual cost | Standard deviation | $K$ | Capital saved | Cost per \$ saved | Ruin at \$8M |
|------------------------|------------:|----------:|-----------:|----------:|----------:|----------:|--------:|
| None | | | \$4.95M | \$14.25M | | | 3.0% |
| XL \$0.5M xs \$0.5M | 30% | \$1.23M | \$3.89M | \$11.35M | \$2.90M | 0.42 | 2.0% |
| XL \$1M xs \$1M | 35% | \$0.88M | \$3.92M | \$11.25M | \$3.00M | 0.29 | 1.5% |
| XL \$2M xs \$2M | 50% | \$0.50M | \$4.38M | \$12.44M | \$1.82M | 0.27 | 2.0% |
| 20% quota share | commission 25% | \$0.41M | \$3.96M | \$11.40M | \$2.85M | 0.14 | 1.3% |
| Stop-loss \$10M xs \$38M | 40% | \$0.04M | \$4.70M | \$9.22M | \$5.03M | 0.008 | 0.0% |

The **annual cost** is the premium paid minus the expected recoveries: it is the **reinsurer's margin**, what the cedent gives up on average to reduce its risk. The **cost per dollar saved** divides this cost by the capital released ($K$ without reinsurance minus $K$ with it).

![Left, the distribution of the annual result without reinsurance and with three programs. Right, the cost of each program and the capital it saves; the dashed line marks the break-even point for a cost of capital of 8%.](figures/ch06-programs.png)

There is a lot to learn from this table.

**"Working" layers are expensive for what they do.** "\$0.5M xs \$0.5M" is hit about fifteen times a year: the cedent pays a premium of \$5.3 million to recover \$4.1 million on average, that is, an almost certain exchange of money for money, **minus** a loading of \$1.23 million. It releases \$2.9 million of capital, a cost of \$0.42 per dollar saved.

**The quota share is the cheapest of the "general" protections**, because the 25% ceding commission pays back exactly the cedent's expenses: the cost comes down to the share of the expected margin that the cedent hands over to the reinsurer (20% of \$2.06 million, that is, \$0.41 million). It reduces the risk in the same proportion as the cession (20%), but does not target the tail.

**The stop-loss is by far the most efficient per dollar**, because it protects only the extreme (it is triggered in 4.1% of years), exactly where $K$ is located. But it is also the most **fragile**: its price rests on the tail of the distribution, the part we know least well (6.2.4), and a reinsurer will rarely sell it at a loading as low as the assumed 40%.

Differences between similar programs should be read with caution. With 20,000 simulated years, the 0.5% quantile rests on 100 years; its standard error, estimated by bootstrap, is \$0.30 million. A difference in $K$ of a few tenths of a million dollars is not significant.

```python hide
simu = T.simulate(N=20000, seed=2026)
gross = simu["gross"]; N_sim = simu["N"]
premium = gross.mean() / 0.70
gross_result = 0.75 * premium - gross
q05 = lambda r: np.percentile(r, 0.5)
K0 = gross_result.mean() - q05(gross_result)
C0, COC = 8e6, 0.08
NUM("premium", premium); NUM("r0_mean", gross_result.mean()); NUM("r0_sd", gross_result.std()); NUM("r0_q", q05(gross_result))
NUM("k0", K0); NUM("ruin0", (gross_result < -C0).mean())
assert 0.28 < (gross_result < 0).mean() < 0.40
rng_b = np.random.default_rng(1)
NUM("se_q", np.std([q05(rng_b.choice(gross_result, N_sim)) for _ in range(300)]))

def assess(name, rec, ceded_premium, loading=None):
    r = gross_result + rec - ceded_premium
    K = r.mean() - q05(r)
    cost = ceded_premium - rec.mean()
    NUM(f"cost_{name}", cost); NUM(f"sd_{name}", r.std()); NUM(f"k_{name}", K); NUM(f"dk_{name}", K0 - K)
    NUM(f"rat_{name}", cost / (K0 - K)); NUM(f"ru_{name}", (r < -C0).mean())
    NUM(f"rec_{name}", rec.mean()); NUM(f"prem_{name}", ceded_premium)
    return r, cost, K0 - K

programs = {}
for name, (a, L), ld, key in [("xl05", (5e5, 5e5), 0.30, "XL 0.5M xs 0.5M"), ("xl1", (1e6, 1e6), 0.35, "XL 1M xs 1M"), ("xl2", (2e6, 2e6), 0.50, "XL 2M xs 2M")]:
    rec = T.aggregate(simu, T.layer(simu["claims"], a, L))
    programs[key] = assess(name, rec, (1 + ld) * rec.mean())
programs["20% quota share"] = assess("qs", 0.2 * gross + 0.25 * 0.2 * premium, 0.2 * premium)
rec_sl = T.layer(gross, 38e6, 10e6)
programs["stop-loss"] = assess("sl", rec_sl, 1.4 * rec_sl.mean())
NUM("p_sl", (rec_sl > 0).mean())
NUM("sd_none", gross_result.std()); NUM("k_none", K0); NUM("ru_none", (gross_result < -C0).mean())
# checks of the reading: the stop-loss is the cheapest per dollar, the working layers the most expensive
rats = {k: v[1] / v[2] for k, v in programs.items()}
assert min(rats, key=rats.get) == "stop-loss" and max(rats, key=rats.get).startswith("XL 0.5")
# break-even loading: cost = 8% of the capital released
NUM("be_xl05", COC * programs["XL 0.5M xs 0.5M"][2] / np.mean(T.aggregate(simu, T.layer(simu["claims"], 5e5, 5e5))))
NUM("be_xl1", COC * programs["XL 1M xs 1M"][2] / np.mean(T.aggregate(simu, T.layer(simu["claims"], 1e6, 1e6))))
NUM("be_xl2", COC * programs["XL 2M xs 2M"][2] / np.mean(T.aggregate(simu, T.layer(simu["claims"], 2e6, 2e6))))
T.fig_programs(gross_result, programs)
```
<!--output-->
```text
NUM premium 41262368.62157144
NUM r0_mean 2063118.4310785774
NUM r0_sd 4948512.007257765
NUM r0_q -12188606.423821423
NUM k0 14251724.8549
NUM ruin0 0.0298
NUM se_q 301395.3860124162
NUM cost_xl05 1231826.570655
NUM sd_xl05 3891768.358510513
NUM k_xl05 11348950.00875
NUM dk_xl05 2902774.8461500015
NUM rat_xl05 0.4243617352164919
NUM ru_xl05 0.01955
NUM rec_xl05 4106088.56885
NUM prem_xl05 5337915.139505
NUM cost_xl1 879286.6791100004
NUM sd_xl1 3922964.903371537
NUM k_xl1 11249126.4145
NUM dk_xl1 3002598.4404000007
NUM rat_xl1 0.2928419156152174
NUM ru_xl1 0.01465
NUM rec_xl1 2512247.6546
NUM prem_xl1 3391534.3337100004
NUM cost_xl2 497780.151175
NUM sd_xl2 4380787.731418514
NUM k_xl2 12435136.09725
NUM dk_xl2 1816588.757650001
NUM rat_xl2 0.27401917416848093
NUM ru_xl2 0.02025
NUM rec_xl2 995560.30235
NUM prem_xl2 1493340.453525
NUM cost_qs 412623.6862157155
NUM sd_qs 3958809.6058062124
NUM k_qs 11401379.883919999
NUM dk_qs 2850344.9709800016
NUM rat_qs 0.14476271834347398
NUM ru_qs 0.01255
NUM rec_qs 7839850.038098572
NUM prem_qs 8252473.724314287
NUM cost_sl 41076.68599999999
NUM sd_sl 4703189.073248104
NUM k_sl 9219033.6799
NUM dk_sl 5032691.175000001
NUM rat_sl 0.008161972306993382
NUM ru_sl 0.00045
NUM rec_sl 102691.715
NUM prem_sl 143768.40099999998
NUM p_sl 0.04135
NUM sd_none 4948512.007257765
NUM k_none 14251724.8549
NUM ru_none 0.0298
NUM be_xl05 0.05655552329136412
NUM be_xl1 0.09561472762932918
NUM be_xl2 0.14597518630359044
figure: ch06-programs.png
```

#### How much should the protection cost?

If the cedent thinks **only** in terms of the cost of capital (one dollar of capital tied up costs it 8% a year), a protection is worth its price when $\text{cost}\le 8\%\times\text{capital released}$. For the three excess of loss covers, this corresponds to **break-even** loadings of 6%, 10% and 15% of the pure premium, far below the assumed loadings (30%, 35%, 50%). **On the cost of capital alone, these layers do not pay for themselves.** So why buy them?

Because the cost of capital is not the only reason. The cedent also buys:

- **stability** (the standard deviation of the result): a listed cedent, a mutual insurer answerable to its members, a company that has to pay regular dividends all value a less volatile result;
- compliance with a **constraint**: a solvency ratio to maintain (section 4.2), a rating to preserve, a probability of ruin not to exceed (the "ruin" column of the table); in this case, it is the **constraint** that sets the need for reinsurance, and the cost is the price of compliance;
- **capacity** to underwrite larger risks, whose margin makes up for the cost.

> 💡 **A program is judged on a table, not on a single number.** Cost, volatility, capital, ruin: we look at all four, and decide according to what really constrains the cedent. A program that saves a lot of capital at a high cost is "good" only if capital really is scarce.

> 📒 **Practice.** Workbook, chapter 6: application 6.9 and exercises 6.11 and 6.12.

### 6.3.3 What about catastrophes?

Let us now add the annual loss from catastrophic events. We draw it in **three ways**, all of which we met in 6.2.5: by sampling with replacement from the 40 **observed** years, from the **fitted Pareto** distribution ($\hat\alpha=1.33$), and under the **truth** ($\alpha=1.11$).

The reinsurer offers a **tower** of three layers: \$5M xs \$5M, \$10M xs \$10M and \$20M xs \$20M, which covers event losses up to \$40 million. We assume that its price is **1.5 times the expected loss under the truth** (the reinsurer has catastrophe models): \$2.26 million a year. The cedent, for its part, judges the value of the tower with **its own** catastrophe model.

| The cedent's view of catastrophes | Mean cat loss | 99.5% cat loss | $K$ without tower | $K$ with tower | Capital saved | Cost per \$ saved |
|------------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| Observed years (resampling) | \$2.7M | \$35.6M | \$37.1M | \$15.1M | \$22.0M | 0.05 |
| Fitted Pareto | \$2.8M | \$47.2M | \$44.7M | \$18.2M | \$26.6M | 0.05 |
| **Programmed truth** | \$5.7M | \$114.2M | \$108.0M | \$74.5M | \$33.5M | 0.02 |

Three observations. First, **catastrophes dominate everything**: with them, $K$ goes from \$14.3 million to \$37.1 million even in the most optimistic view, almost the level of the premium (\$41.3 million): the cedent of our example **cannot carry** this risk without reinsurance. Second, **the cedent's view changes the value of the tower**: with the observed years alone, the tower seems to cost \$0.05 per dollar of capital released; with the truth, \$0.02. Short data make the protection look **less attractive than it is**, because they underestimate the tail (6.2.5). Finally, even with a tower up to \$40 million, the remaining capital is \$74.5 million under the truth: **above \$40 million, the cedent carries everything**, and a single \$100 million event is enough to ruin the portfolio. A tower is sized on what you are prepared to lose, not on what the data show.

```python hide
alpha_c, p_c = T.pareto_cat(cat)
rng_c = np.random.default_rng(77)
views = {"obs": rng_c.choice(c, N_sim), "par": T.draw_cat(rng_c, N_sim, p_c, alpha_c), "true": T.draw_cat(rng_c, N_sim, 0.45, 1 / 0.9)}
tower = [(5e6, 5e6), (1e7, 1e7), (2e7, 2e7)]
tower_premium = sum(1.5 * T.true_cat_price(a, L) for a, L in tower)
NUM("tower_premium", tower_premium); NUM("alpha_hat", alpha_c)
dks = {}
for key, cv in views.items():
    r_b = gross_result - cv
    rec = sum(T.layer(cv, a, L) for a, L in tower)
    r_n = r_b + rec - tower_premium
    kb, kn = r_b.mean() - q05(r_b), r_n.mean() - q05(r_n)
    dks[key] = kb - kn
    NUM(f"ec_{key}", cv.mean()); NUM(f"qc_{key}", np.percentile(cv, 99.5)); NUM(f"kb_{key}", kb); NUM(f"kn_{key}", kn)
    NUM(f"dk_{key}", kb - kn); NUM(f"rt_{key}", (tower_premium - rec.mean()) / (kb - kn))
assert views["obs"].mean() < views["true"].mean()
assert float((tower_premium - sum(T.layer(views["obs"], a, L) for a, L in tower).mean()) / dks["obs"]) > float((tower_premium - sum(T.layer(views["true"], a, L) for a, L in tower).mean()) / dks["true"])
```
<!--output-->
```text
NUM tower_premium 2263908.3542525186
NUM alpha_hat 1.333250441262545
NUM ec_obs 2662008.7229
NUM qc_obs 35614167.0
NUM kb_obs 37110539.312
NUM kn_obs 15063302.546950001
NUM dk_obs 22047236.765049998
NUM rt_obs 0.04995068593123177
NUM ec_par 2808270.216427876
NUM qc_par 47210622.08345917
NUM kb_par 44731818.46058354
NUM kn_par 18151684.740318973
NUM dk_par 26580133.720264565
NUM rt_par 0.05122291508141128
NUM ec_true 5668111.979381905
NUM qc_true 114193533.53850387
NUM kb_true 107990309.87260671
NUM kn_true 74503501.73002599
NUM dk_true 33486808.142580718
NUM rt_true 0.022418275687453207
```

### 6.3.4 Counterparty, exhaustion and prices that are too low

Reinsurance moves risk; it does not remove it. Three weak points deserve a number.

#### Counterparty risk

A claim on a reinsurer has value only if the reinsurer pays. Let us simulate the **stop-loss** of the previous table in three worlds: a reinsurer that is **always solvent**; a reinsurer that defaults with a probability of 0.5% a year, **independently** of the claims, and then pays only half of the recoveries; and a reinsurer that defaults with a probability of 10% **precisely in the years when the gross loss exceeds its 99th percentile** (a default linked to a major event, which often strikes several cedents at once).

| World | Probability of ruin at \$8M |
|---|---:|
| No reinsurance | 2.98% |
| Reinsurer always solvent | 0.04% |
| Independent default (0.5% a year) | 0.05% |
| Default linked to large losses (10% in the worst 1%) | 0.14% |

An **independent** default changes the result little (ruin stays close to 0.05%). A default **correlated with the claims** (0.14%) multiplies the probability of ruin by 3.2 compared with the perfect case: the reinsurer is missing **when we need it most**. This is **wrong-way risk**. The remedies are **diversification** across reinsurers, a minimum **rating** requirement, the posting of **collateral**, and termination clauses in the event of a downgrade.

#### Running out of cover

Let us go back to the layer "\$2M xs \$2M". If it is sold with one **reinstatement** (annual limit of \$4 million, that is, twice the limit), the annual loss of the layer reaches this cap in 7.7% of years. With no reinstatement (cap of \$2 million), the cover runs out in 36.6% of years, and **the share of expected losses that is not covered** is 26%: the annual limit takes out of the layer's price what it takes out of the cover.

#### A price that is too low

A reinsurance offer that is cheaper than the others may be a bargain or a hidden risk. The points to check are always the same:

> ⚠️ **When the price is too good, find out where the risk has gone.**
> 1. **An annual limit that is too low**: with no reinstatement, the layer "\$2M xs \$2M" covers only 74% of expected losses; compare its price with that of a layer that can be reinstated.
> 2. **A narrow definition of the event** (a window that is too short, a restricted area): the layer is not triggered when the cedent needs it.
> 3. **Exclusions** nobody has put a number on, which take the costly scenarios out of scope.
> 4. **A weak rating** of the reinsurer, or a panel of reinsurers that is too concentrated: counterparty risk.
> 5. **A price driven by the cycle**: in a soft market, the price falls below its sustainable level, then climbs back sharply; what is cheap this year is expensive to renew.
> 6. **Basis risk**: the trigger index does not follow the cedent's actual losses.

```python hide
rng_w = np.random.default_rng(5)
q99_b = np.percentile(gross, 99)
ind = rng_w.random(N_sim) < 0.005
ww = (gross > q99_b) & (rng_w.random(N_sim) < 0.10)
ruin = lambda d: (gross_result + np.where(d, 0.5 * rec_sl, rec_sl) - 1.4 * rec_sl.mean() < -C0).mean()
ru_p, ru_i, ru_w = ruin(np.zeros(N_sim, bool)), ruin(ind), ruin(ww)
NUM("pd_ind", 0.005); NUM("ru_perfect", ru_p); NUM("ru_ind", ru_i); NUM("ru_ww", ru_w); NUM("mult_ww", ru_w / ru_p)
assert ru_p < ru_i < ru_w < (gross_result < -C0).mean()
ch2 = T.true_annual_loss(2e6, 2e6)
NUM("p_exh", (ch2 >= 4e6).mean()); NUM("p_exh1", (ch2 >= 2e6).mean())
NUM("share_nc1", 1 - np.minimum(ch2, 2e6).mean() / ch2.mean()); NUM("cov_nc1", np.minimum(ch2, 2e6).mean() / ch2.mean())
NUM("share_nc2", 1 - np.minimum(ch2, 4e6).mean() / ch2.mean())
```
<!--output-->
```text
NUM pd_ind 0.005
NUM ru_perfect 0.00045
NUM ru_ind 0.0005
NUM ru_ww 0.00145
NUM mult_ww 3.222222222222222
NUM p_exh 0.0768
NUM p_exh1 0.3664
NUM share_nc1 0.26291854608996623
NUM cov_nc1 0.7370814539100338
NUM share_nc2 0.046841275429217455
```

### 6.3.5 A method for deciding

> 🧭 **In practice: choosing a cover.**
> 1. **State what the constraint is**: solvency ratio, acceptable probability of ruin, volatility of the result, underwriting capacity. Without a clear constraint, the cost of capital alone almost always concludes "do not reinsure".
> 2. **Model the gross annual loss** (frequency × severity, catastrophes separately) and say what the model cannot do (truncated tail, few observations).
> 3. **Put numbers on each program**: expected cost, standard deviation, capital saved, ruin, **cost per dollar of capital saved**.
> 4. **Test the sensitivity**: to the tail (observed view against fitted view), to the loading, to the threshold, to future exposure.
> 5. **Look at the counterparty**: rating, concentration, correlation with the claims.
> 6. **Read the clauses**: retention compared with capital (if the retention exceeds what the capital can absorb, the cedent is ruined before the cover comes into play), annual limits, reinstatements, definitions.
> 7. **Reassess every year**: exposure grows, market prices move, models age (section 3.4 for the validation of these models).

> ✅ **Key takeaways.** A reinsurance program is judged on **four criteria**: cost, volatility, capital, constraint. On the cost of capital alone, low layers rarely pay for themselves; the value of reinsurance lies in the **constraint** it makes it possible to meet. Short data **underestimate the tail**: catastrophe protection is worth more than the observations suggest. A reinsurer is a **counterparty** (above all if its default is correlated with the claims), and a low annual limit takes out of the cover what it takes out of the price.

> 📒 **Practice.** Workbook, chapter 6: applications 6.9 and 6.10, exercises 6.11 and 6.12.
