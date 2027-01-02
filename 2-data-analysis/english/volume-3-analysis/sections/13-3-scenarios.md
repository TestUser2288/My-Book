## 13.3 Scenarios and decisions

Sensitivity says what matters, simulation says how far the result can go. The owner's question remains: **what should I do?** This section tells coherent futures (the scenarios), puts figures on the owner's what-ifs, compares options under uncertainty, looks for the **thresholds** at which we would change our minds, and ends with the page to hand over.

### 13.3.1 A scenario is a story, not a multiplication

A common mistake is to manufacture scenarios by multiplying the central result by 0.8 and by 1.2. That says nothing. A **scenario** is a **coherent story** about the future, translated into quantified assumptions **that go together**: a tightening market brings traffic down **and** the cost of advertising up **and** returns up, all at the same time. We use three of them, with the same model as in the previous sections and prices indexed by 3% in each.

| Assumption | Central: "growth continues" | Pessimistic: "a tightening market" | Optimistic: "the shop makes its mark" |
|---|---|---|---|
| Website traffic | +4% | −8% | +12% |
| Website conversion | unchanged | −6% | +4% |
| Items per order | +1% | −2% | +3% |
| Footfall in the physical shop | +2% | −8% | +5% |
| Purchase cost of products | +2% | +5% | unchanged |
| Cost of a paid session | +5% | +20% | unchanged |
| Return rate | unchanged | +1.5 points | −0.5 point |
| Fixed costs | +3% | +4% | +2% |

```python
scen = O.SCENARIOS  # three sets of parameters: central, pessimistic, optimistic
results = {name: O.income(b, detail=True, **p) for name, p in scen.items()}
```

```python hide-code
t = pd.DataFrame({name: [d["orders"], d["revenue_before_tax"], d["income_before_returns"], d["returns_cost"], d["income"]] for name, d in results.items()},
                 index=["Orders", "Revenue before tax ($)", "Income before returns ($)", "Net cost of returns ($)", "Income after returns ($)"]).round(0).astype(int)
print(t.to_string())
pct = {name: float((res < d["income"]).mean() * 100) for name, d in results.items()}
print("position in the simulation (percentile):", {k: round(v, 1) for k, v in pct.items()})
```
<!--output-->
```text
                           central  pessimistic  optimistic
Orders                       12793        11161       13724
Revenue before tax ($)     1134860       961002     1241183
Income before returns ($)    52547       -18278      100478
Net cost of returns ($)      34568        35009       35578
Income after returns ($)     17979       -53287       64901
position in the simulation (percentile): {'central': 50.2, 'pessimistic': 0.1, 'optimistic': 97.1}
```

The **central** scenario gives an operating income of **\$17,979**, the **pessimistic** one a loss of **\$53,287**, the **optimistic** one a profit of **\$64,901**. The gap between the pessimistic and the optimistic (\$118,000) is almost **fourteen times** the operating income of 2025.

The percentiles on the last line carry a lesson that is often forgotten: the pessimistic scenario sits at the **0.1th percentile** of the simulated distribution, the optimistic one at the **97th**. In other words, this "pessimistic" case is **far rarer** in the model than the worst year in ten: it brings together all the bad news **at the same time**. It is a **crisis scenario** (a stress test), not an "ordinary unfavorable case". It is useful for knowing whether the shop would survive it (the loss of \$53,000 is more than six years of operating income at today's level), but it must not be presented as "what can go wrong" in the usual sense. For that, read the 80% interval of the simulation instead. (Part of this rarity comes from our assumption of independence: if bad news tends to arrive together, the crisis is less rare than the simulation says.)

> 💡 **Intuition.** Scenarios and simulation do not answer the same question. The simulation says "among all the futures the model considers plausible, here is their distribution". The scenarios say "here are three stories we can tell, and what we would do in each". Use the simulation to **measure** the risk, the scenarios to **prepare** decisions and talk about them.

### 13.3.2 The owner's what-ifs

The owner asked precise questions. For each one, we start from the central scenario and **change only what changes**; the effect is the difference in operating income from the central scenario (\$17,979). Seven rows, two of which are variants.

```python hide-code
cen = O.SCENARIOS["central"]; c0 = R(**cen)
def effect(**ch): return R(**{**cen, **ch}) - c0
cl = O.carriers(T).loc["Carrier C"]; ca_ = O.carriers(T).loc["Carrier A"]
extra_deliv = cl["parcels"] * b["cost_per_parcel"] * 0.08
avoided = cl["parcels"] * (cl["damaged"] - ca_["damaged"])
saving = avoided * b["order_web"] / (1 + O.SALES_TAX)
promo = O.longer_promo(T)
what_if = [("5% price cut instead of the 3% indexation (elasticity 1.2)", effect(price=-0.05)),
           ("The same cut if the elasticity is 1.8", effect(price=-0.05, elasticity=1.8)),
           ("Advertising +20% per session, budget unchanged (fewer sessions)", effect(ad_cost=1.05 * 1.2 - 1)),
           ("Advertising +20% per session, same number of sessions (budget +20%)", effect(ad_cost=1.05 * 1.2 - 1, ad_budget=0.2)),
           ("Returns: +2 points", effect(returns_pts=2.0)),
           ("Loss of Carrier C (replacement cost +8%, fewer damaged parcels)", -extra_deliv + saving),
           ("One more week of promotion in February", promo["delta"])]
t = pd.DataFrame({"What if...": [a for a, _ in what_if], "Effect on income ($)": [f"{v:+,.0f}" for _, v in what_if]})
print(t.to_string(index=False))
```
<!--output-->
```text
                                                         What if... Effect on income ($)
         5% price cut instead of the 3% indexation (elasticity 1.2)              -54,203
                              The same cut if the elasticity is 1.8              -46,475
    Advertising +20% per session, budget unchanged (fewer sessions)               -2,929
Advertising +20% per session, same number of sessions (budget +20%)              -12,981
                                                 Returns: +2 points              -10,843
    Loss of Carrier C (replacement cost +8%, fewer damaged parcels)               +3,563
                             One more week of promotion in February                 -929
```

We read three things here. **The price cut is the worst option**: even with an elasticity of 1.8 it costs \$46,475, and more than \$54,000 with the default value. **More expensive advertising hurts less than feared** if we accept **not to compensate**: \$2,929 with a constant budget (we lose sessions that convert poorly) against \$12,981 if we raise the budget to keep the same number of visits. **Returns are expensive**: two more points amount to \$10,843.

The last two rows deserve some detail, because they rest on **calculations drawn from the data**, not on the model.

**Carrier C.** It delivers 1,478 parcels (19.7% of deliveries), with 4.2% of parcels damaged against 1.0% for Carrier A. If we part ways with it, and if the replacements cost 8% more and damage no more parcels than Carrier A (two assumptions), the extra cost is **\$497**; but we avoid about **48 damaged parcels**, whose refunds cost **\$4,060**, under the (declared) assumption that each damaged parcel is refunded in full with no recovery of the purchase cost. All in all, losing this carrier is a **gain** of \$3,563. An apparent risk is therefore more of an opportunity, if the assumptions hold: they must be verified before acting.

**The longer promotion.** We first estimate the effect of a promotion on daily orders with a regression (with month, weekday, and year effects): **+19.4%** orders on promotion days, with a confidence interval from **+14.8% to +24.2%**. But a promotion does not only create orders: it **lowers the margin on those that would have taken place anyway**. Orders placed with the `SALE` code (55.5% of the orders during promotions) bring in **\$15.74** of margin before tax, against **\$32.54** without a code. For the 193 usual orders of that week, the promotion brings 19.4% more orders but destroys **\$929** of margin overall. The promotion would have to raise orders by **40.2%** (the tipping point) to break even; the confidence interval of the measured effect (14.8% to 24.2%) stays far below. A customer attracted by the promotion may come back: this future effect is **not** in the calculation, and it is precisely what the owner should discuss.

### 13.3.3 Comparing options under uncertainty

A decision compares **options**, not scenarios. Here are five: four pricing policies, and one combination with advertising. To compare them **fairly**, we evaluate them on **the same 10,000 draws** (these are called **common random numbers**): the differences then come from the options and not from the luck of the draw.

```python
options = O.OPTIONS  # price unchanged, +3%, +5%, −5%, +3% with advertising +20%
sim = {name: O.income_fast(b, sims, **opt) for name, opt in options.items()}     # same draws for all
```

```python hide
fig, ax = plt.subplots(figsize=(7.2, 3.8))
names = list(sim)
bp = ax.boxplot([sim[n] / 1000 for n in names], vert=False, whis=(10, 90), showfliers=False, patch_artist=True, widths=0.55)
for i, p in enumerate(bp["boxes"]):
    p.set(facecolor=BLUE if names[i] == "3% indexation" else "#cde2fb", edgecolor=INK2, linewidth=0.8)
for m in bp["medians"]:
    m.set(color=INK2, linewidth=1.4)
ax.set_yticklabels([n.replace(" and +20% advertising", "\nand +20% advertising") for n in names], fontsize=8.5)
ax.axvline(0, color=RED, lw=1.0, ls="--")
ax.set_xlabel("Next year's income, after returns ($ thousand): box = quartiles, whiskers = 10% to 90%")
ax.set_title("The five options on the same 10,000 draws", loc="left")
ax.grid(axis="y", visible=False)
ax.invert_yaxis()
save(fig, "ch13-options.png")
```
<!--output-->
```text
figure: ch13-options.png
```

![Distribution of next year's operating income for five options of pricing and advertising policy, on the same 10,000 draws. The box shows the quartiles, the whiskers the 10th and 90th percentiles, the red line the loss threshold.](figures/ch13-options.png)

```python hide-code
ref = sim["3% indexation"]
t = pd.DataFrame({name: [v.mean(), np.quantile(v, 0.1), (v < 0).mean() * 100, (v - ref).mean(), ((v - ref) > 0).mean() * 100] for name, v in sim.items()},
                 index=["Mean ($)", "10th pct. ($)", "P(loss) (%)", "Gap ($)", "Better (%)"]).T
for c in ["Mean ($)", "10th pct. ($)", "Gap ($)"]:
    t[c] = t[c].round(0).astype(int)
for c in ["P(loss) (%)", "Better (%)"]:
    t[c] = t[c].round(1)
print(t.to_string())
```
<!--output-->
```text
                                    Mean ($)  10th pct. ($)  P(loss) (%)  Gap ($)  Better (%)
Price unchanged                         -860         -30828         52.1   -19072         0.0
3% indexation                          18213         -11755         22.6        0         0.0
5% increase                            30190           -473         10.4    11977       100.0
5% cut                                -35965         -66985         92.8   -54178         0.0
3% indexation and +20% advertising      8782         -21649         36.7    -9431         0.0
```

*P(loss): probability of a loss. Gap: average difference from the 3% indexation. Better: share of the draws in which the option beats that indexation.*

The reading is clear on four points. **Not indexing prices** leaves the mean income at −\$860 with a **52.1% probability of a loss**: with rising costs, a frozen price means a loss in one draw out of two. **Indexing by 3%** gives \$18,213 on average and a **22.6%** risk of a loss. **Cutting by 5%** does worse than indexation in 100% of the draws: a mean income of −\$35,965, a **92.8%** risk of a loss. **Adding 20% more advertising** to the indexation cuts the mean income by half (−\$9,431 on average) and makes a loss more likely (36.7%): in 2025, an order won through paid sessions cost about \$75 in advertising, while one more website order brings in only about \$20 (the model counts neither these customers' later purchases nor any sales made in the other channels).

The **"5% increase"** option, for its part, beats indexation in **100%** of the draws, by almost \$12,000 on average, with a risk of a loss of only **10.4%**. Should prices go up by 5%? Not on this basis alone, and this is where an **honest reading** is needed: the model knows only one thing about the customers, that demand falls by 1.2% (between 0.6% and 1.8% in the draws) when the price rises by 1%. This assumption is **constant and has no memory**: it contains neither the loss of loyal customers, nor a competitor's reaction, nor the shop's price image. As long as the elasticity is below about **3.2**, the model will always say "raise prices": it is a mechanical consequence of the assumption, not knowledge about the customers. The right answer to the owner is: "the **direction** (indexing rather than freezing) is robust; the **size** (+5% rather than +3%) is something to **test** (for example with an A/B test on a few products)".

> 💡 **Intuition.** A model recommends what its assumptions allow. When an option **wins in 100% of the draws**, it is rarely a triumph of the model: it is a sign that one assumption (here, the elasticity) locks in the answer. So look for **the value of the assumption that would change the recommendation**: that is the tipping point, and that is what you put up for discussion.

A **regret table** is often added. For each scenario, we compare each option with the **best** option in that scenario; the difference is the regret of not having chosen the best. We then choose the option whose **largest regret** is the smallest (the "minimax regret" criterion).

```python hide-code
sc_opts = {name: {s: O.income(b, **{**O.SCENARIOS[s], **opt}) for s in O.SCENARIOS} for name, opt in options.items()}
M = pd.DataFrame(sc_opts)
regret = M.rsub(M.max(axis=1), axis=0)
print(regret.round(0).astype(int).T.assign(**{"Largest regret": regret.max().round(0).astype(int)}).to_string())
```
<!--output-->
```text
                                    central  pessimistic  optimistic  Largest regret
Price unchanged                       31007        26906       33237           33237
3% indexation                         11949        10371       12807           12807
5% increase                               0            0           0               0
5% cut                                66152        57384       70924           70924
3% indexation and +20% advertising    21415        21133       21314           21415
```

*Regret in dollars: gap from the best option in the scenario.*

The largest regret is smallest for the **5% increase** (zero regret: it wins in all three scenarios), then for the **3% indexation** (\$12,807 at most), the combination with advertising (\$21,415), the unchanged price (\$33,237), and the 5% cut (\$70,924). But all three scenarios keep the same elasticity of 1.2: even with this precaution, the ranking of the first two options depends on that value, and this is what the next section makes precise.

### 13.3.4 Tipping points

A **tipping point** is the value of a parameter at which the decision changes. It is often the most useful way to present a risk: instead of "the probability of a loss is 22.6%", we say "**the 2025 operating income disappears if the purchase cost goes up by 1.3%**". The calculation is a simple root search: we look for the value of the parameter at which the gap is zero.

```python
# rise that cancels the 2025 income
threshold_purchase = brentq(lambda x: R(purchase_cost=x), -0.05, 0.2)
```

```python hide-code
threshold_price = brentq(lambda x: R(price=x), -0.2, 0.0)
threshold_ret = brentq(lambda x: R(returns_pts=x), 0, 10)
cenp = lambda **k: {**O.SCENARIOS["central"], **k}
threshold_increase = brentq(lambda e: R(**cenp(price=0.05, elasticity=e)) - R(**cenp(price=0.03, elasticity=e)), 0.5, 10)
threshold_index = brentq(lambda e: R(**cenp(price=0.03, elasticity=e)) - R(**cenp(price=0.0, elasticity=e)), 0.5, 10)
t = pd.DataFrame({"Threshold": ["Rise in purchase cost that cancels the 2025 income", "Price cut that cancels the 2025 income (elasticity 1.2)", "Rise in the return rate that cancels the 2025 income",
                                "Elasticity from which a 5% cut stops being a loser", "Elasticity from which +5% on prices stops beating +3%", "Elasticity from which the 3% indexation stops beating the unchanged price"],
                  "Value": [f"+{threshold_purchase * 100:.2f}%", f"{threshold_price * 100:.2f}%", f"+{threshold_ret:.2f} points", f"{threshold_elasticity:.2f}", f"{threshold_increase:.2f}", f"{threshold_index:.2f}"]})
print(t.to_string(index=False))
```
<!--output-->
```text
                                                                Threshold        Value
                       Rise in purchase cost that cancels the 2025 income       +1.31%
                  Price cut that cancels the 2025 income (elasticity 1.2)       -1.34%
                     Rise in the return rate that cancels the 2025 income +1.63 points
                       Elasticity from which a 5% cut stops being a loser         3.61
                    Elasticity from which +5% on prices stops beating +3%         3.22
Elasticity from which the 3% indexation stops beating the unchanged price         3.41
```

These six lines can be read without a formula. **The safety margin is thin**: the 2025 operating income would vanish with a rise of only **1.31%** in the purchase cost, a price cut of **1.34%**, or **1.63 more points** of returns. Suppliers are announcing increases: the owner now knows that a 2% rise **with no** price correction is enough to wipe out the income. And for the pricing policies, the threshold elasticities (**3.2** for +5% against +3%, **3.4** for indexation against the unchanged price, **3.6** for the 5% cut) all say the same thing: **as long as demand is not extremely sensitive to price, the increase beats the cut**. It is this value, not the probability of a loss, that should be discussed with the sales team.

### 13.3.5 Presenting to the owner

All this work must fit on **one page**. There are three levels of reading: the answer (one sentence), the evidence (a table), the caveats (a few lines).

```python hide-code
t = pd.DataFrame({"Main assumptions": ["Price +3%, purchase cost +2%, traffic +4%", "Traffic −8%, conversion −6%, purchase cost +5%, returns +1.5 pt", "Traffic +12%, conversion +4%, purchase cost unchanged"],
                  "Income ($)": [f"{results[k]['income']:,.0f}" for k in ("central", "pessimistic", "optimistic")]}, index=["Central", "Pessimistic (crisis)", "Optimistic"])
print(t.to_string())
print(f"\nSimulation (10,000 draws): median {np.median(res):,.0f} dollars; 80% interval from {q[0]:,.0f} dollars to {q[2]:,.0f} dollars; probability of a loss {(res < 0).mean() * 100:.1f}%")
```
<!--output-->
```text
                                                                     Main assumptions Income ($)
Central                                     Price +3%, purchase cost +2%, traffic +4%     17,979
Pessimistic (crisis)  Traffic −8%, conversion −6%, purchase cost +5%, returns +1.5 pt    -53,287
Optimistic                      Traffic +12%, conversion +4%, purchase cost unchanged     64,901

Simulation (10,000 draws): median 17,834 dollars; 80% interval from -11,755 dollars to 49,067 dollars; probability of a loss 22.6%
```

> **Subject: what if... (next year's operating income).**
> 1. **The answer.** With prices indexed by 3%, next year's expected operating income is about **\$18,000**; under our assumptions, it can reasonably range from **−\$12,000 to +\$49,000** (80% of the simulated cases), with **a little more than one chance in five of losing money**.
> 2. **What matters most.** The purchase cost (two thirds of the uncertainty): a rise of **1.3%** not passed on to prices is enough to wipe out the 2025 operating income. Traffic and order size come next.
> 3. **Your questions.** *Cutting prices by 5%*: to be avoided; it would be justified only if a 1% cut brought in more than 3.6% extra orders. *More expensive advertising*: the effect is modest (−\$3,000) if the budget is not increased. *Returns*: two more points cost about \$11,000. *A longer promotion in February*: about −\$900 of margin per week, unless it attracts customers who come back.
> 4. **What I recommend.** Index prices rather than freeze them, **test** a larger increase on a few products (an A/B test) before extending it, and secure the purchase cost with the suppliers.
> 5. **Caveats.** The model is simple: it ignores customer loyalty, competition, and the unexpected. Six of the nine distributions in the simulation are estimates. The figures are orders of magnitude, not forecasts.

Four limits to keep in mind, and to write in the report: (1) the **model is small** (it assumes identical order values within a channel, a constant elasticity, simple costs); (2) the **assumptions that were not measured** weigh on the result as much as the measured ones; (3) the data cover only **one year** of sessions, which makes it impossible to measure a trend in traffic; (4) a **scenario is not a forecast**: it is a way of **preparing** a decision and talking about it.

> ✅ **Key takeaways.** (1) A scenario is a **coherent story**; three scenarios are worth more than ten multiplications. (2) A "pessimistic" scenario that brings together all the bad news is a **stress test**, not an ordinary unfavorable case. (3) Compare **options** on the same draws and look at the mean, the risk, and the **regret**. (4) When one option wins everywhere, look for **the assumption that locks it in** and its **tipping point**. (5) One page, one answer, the evidence, the caveats.

> 📒 **Practice.** Workbook, chapter 13: applications 13.5 and 13.6, exercises 13.8 to 13.10.
