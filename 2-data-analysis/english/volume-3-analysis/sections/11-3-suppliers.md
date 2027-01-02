## 11.3 Suppliers: reliability and lead times

Well-tuned inventory assumes that the supplier delivers when they said they would. This section measures the **reliability** of the shop's eight suppliers on two fronts, **time** (promised versus actual) and **quantity** (ordered versus received), compares them with confidence intervals, sums them up in a **scorecard**, and then estimates by simulation what an unreliable supplier costs in stockouts.

### 11.3.1 Promised versus actual: two ways to measure lateness

Each purchase order carries a **promised lead time** (7, 10, 14, or 21 days) and an **actual lead time**. The **gap** is the difference: positive, the supplier is late; zero or negative, they are on time or early. But how should we count the "late" ones? One day late does not mean the same thing as one week late. Two conventions complement each other: the **strict late rate** (any order with a positive gap) and the **significant late rate**, with a tolerance set **before** looking at the results, here **3 days or more**.

```python
purch["late_3d"] = (purch["gap_days"] >= 3).astype(int)
print(purch[["gap_days"]].describe().loc[["mean", "50%", "max"]].round(2).T)
print("strictly late:", round(purch["is_late"].mean() * 100, 1),
      "% | 3 days late or more:", round(purch["late_3d"].mean() * 100, 1), "%")
```
<!--output-->
```text
          mean  50%   max
gap_days  1.34  0.0  18.0
strictly late: 41.2 % | 3 days late or more: 18.1 %
```

```python hide
NUM("n_purch", len(purch)); NUM("gap_mean", purch["gap_days"].mean(), 2); NUM("gap_med", purch["gap_days"].median(), 0); NUM("gap_max", purch["gap_days"].max())
NUM("late_strict", purch["is_late"].mean() * 100, 1); NUM("late_3", purch["late_3d"].mean() * 100, 1)
NUM("share_early", (purch["gap_days"] < 0).mean() * 100, 1); NUM("share_on_time", (purch["gap_days"] == 0).mean() * 100, 1)
```
<!--output-->
```text
NUM n_purch 1,500
NUM gap_mean 1.34
NUM gap_med 0
NUM gap_max 18
NUM late_strict 41.2
NUM late_3 18.1
NUM share_early 28.7
NUM share_on_time 30.1
```

Over 1,500 orders, the mean gap is 1.34 days (median 0, maximum 18): 30.1% of orders arrive on the promised day, 28.7% early. Strict lateness affects 41.2% of orders, but lateness of **3 days or more** only 18.1%. The distance between the two numbers is a reminder: **the definition of "late" is a decision**, to be settled with the people who place the orders (three days late on an everyday product: is that serious?).

### 11.3.2 Received versus ordered: the fill rate

A supplier can be punctual and still deliver less than expected. The **fill rate** is the ratio of the quantity received to the quantity ordered (what is missing is the complement); an order is **complete** if at least 98% of the quantity ordered was received (a tolerance set in advance).

```python hide
NUM("fill_mean", purch["fill_rate"].mean() * 100, 1)
NUM("share_complete", (purch["fill_rate"] >= 0.98).mean() * 100, 1)
```
<!--output-->
```text
NUM fill_mean 96.2
NUM share_complete 54.3
```

Across all suppliers, the mean fill rate is **96.2%**, and 54.3% of orders are received **complete** (to within 2%). An overall figure hides two things: the differences between suppliers and the differences between orders. That is what the scorecard shows.

### 11.3.3 The scorecard, with its intervals

For each supplier, we compute the three measures **and their uncertainty**: the rate of orders 3 days late or more with a Wilson interval (section 11.1.3), and the mean gap and fill rate with a confidence interval of the mean (Volume I, section 1.3.3).

```python
def mean_ci(x):
    low, high = stats.t.interval(0.95, len(x) - 1, x.mean(), stats.sem(x))
    return [x.mean(), low, high]

rows = []
for name, g in purch.groupby("supplier"):
    late = [100 * v for v in O.wilson(g["late_3d"].sum(), len(g))]
    fill = [100 * v for v in mean_ci(g["fill_rate"])]
    rows.append([name[-1], len(g)] + late + mean_ci(g["gap_days"]) + fill)
card = pd.DataFrame(rows, columns=["s", "n", "late3", "l_low", "l_high",
                                   "gap", "g_low", "g_high", "fill", "f_low", "f_high"])
print(card[["s", "n", "late3", "gap", "fill"]].round(1).to_string(index=False))
```
<!--output-->
```text
s   n  late3  gap  fill
A 174   14.4  0.7  98.1
B 170   12.4  1.1  97.9
C 191   13.6  1.1  97.9
D 200   15.0  1.1  97.9
E 205   45.9  3.9  85.1
F 188   15.4  1.3  98.1
G 190   10.5  0.5  97.9
H 182   14.3  0.9  98.0
```

```python hide
for _, r in card.iterrows():
    k = r["s"].lower()
    if k == "e":
        NUM("se_l3", r["late3"], 1); NUM("se_l3_low", r["l_low"], 1); NUM("se_l3_high", r["l_high"], 1)
        NUM("se_gap", r["gap"], 2); NUM("se_fill", r["fill"], 1)
    NUM(f"s{k}_l3", r["late3"], 1); NUM(f"s{k}_fill", r["fill"], 1)
```
<!--output-->
```text
NUM sa_l3 14.4
NUM sa_fill 98.1
NUM sb_l3 12.4
NUM sb_fill 97.9
NUM sc_l3 13.6
NUM sc_fill 97.9
NUM sd_l3 15.0
NUM sd_fill 97.9
NUM se_l3 45.9
NUM se_l3_low 39.2
NUM se_l3_high 52.7
NUM se_gap 3.89
NUM se_fill 85.1
NUM se_l3 45.9
NUM se_fill 85.1
NUM sf_l3 15.4
NUM sf_fill 98.1
NUM sg_l3 10.5
NUM sg_fill 97.9
NUM sh_l3 14.3
NUM sh_fill 98.0
```

```python hide
oth = card[card["s"] != "E"]
NUM("n_min_s", int(card["n"].min())); NUM("n_max_s", int(card["n"].max()))
NUM("others_l3_min", oth["late3"].min(), 1); NUM("others_l3_max", oth["late3"].max(), 1)
NUM("others_fill_min", oth["fill"].min(), 1); NUM("others_fill_max", oth["fill"].max(), 1)
gp = {k[-1]: x["gap_days"] for k, x in purch.groupby("supplier") if k[-1] != "E"}
pairs = {(a, b): stats.ttest_ind(gp[a], gp[b], equal_var=False).pvalue for a in gp for b in gp if a < b}
best = min(pairs, key=pairs.get)
NUM("n_pairs", len(pairs)); NUM("p_min_pair", f"{best[0]}-{best[1]} {pairs[best]:.3f}")
fig, axes = plt.subplots(1, 3, figsize=(8.6, 3.3), sharey=True)
y = np.arange(len(card))[::-1]
for ax, (v, lo, hi, tit) in zip(axes, [("late3", "l_low", "l_high", "3 days late or more (%)"), ("gap", "g_low", "g_high", "Mean gap (days)"), ("fill", "f_low", "f_high", "Fill rate (%)")]):
    colors = [ORANGE if s == "E" else BLUE for s in card["s"]]
    ax.hlines(y, card[lo], card[hi], color=colors, lw=2)
    ax.scatter(card[v], y, color=colors, zorder=3)
    ax.set_title(tit, fontsize=9, loc="left"); ax.set_yticks(y); ax.set_yticklabels(card["s"])
axes[0].set_ylabel("Supplier")
fig.savefig("figures/ch11-suppliers.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM n_min_s 170
NUM n_max_s 205
NUM others_l3_min 10.5
NUM others_l3_max 15.4
NUM others_fill_min 97.9
NUM others_fill_max 98.1
NUM n_pairs 21
NUM p_min_pair F-G 0.027
```

![Scorecard of the eight suppliers with 95% confidence intervals: orders three days late or more, mean lead-time gap, and fill rate. Supplier E clearly stands apart.](figures/ch11-suppliers.png)

Supplier **E** stands apart on all three measures: 45.9% of orders 3 days late or more (interval from 39.2% to 52.7%), a mean gap of 3.89 days, and a fill rate of 85.1%. The other seven are **bunched together**: their late rates range from 10.5% to 15.4% and their fill rates from 97.9% to 98.1%. Among them, the intervals overlap widely: with 170 to 205 orders each, **we cannot say** that supplier G is better than A, or that H is worse than B. Even the pair furthest apart on the mean gap (F and G) gives a p-value of 0.03 only, which is nothing remarkable once you have looked at 21 possible pairs (multiple comparisons, section 2.2.5). Ranking eight suppliers by the raw value of a measure invents ranks that the data do not support.

> 🧪 **Remark.** Student's t-test on the mean gap (E against the others) is overwhelming, but it adds nothing to the figure: when intervals are this far apart, the analyst can skip the test and **show the picture**. The test is useful for borderline cases, such as a possible difference between H and G.

### 11.3.4 A multi-criteria score, and its fragility

The owner asks for "one score per supplier". We can build it by combining the criteria with **weights**. A simple method: rescale each criterion between 0 (worst supplier) and 1 (best), then compute a weighted average, for example 40% for punctuality, 40% for quantity, and 20% for regularity (standard deviation of the lead time). Here are the suppliers' ranks under four sets of weights.

```python
reg = purch.groupby("supplier")["actual_days"].std()
crit = pd.DataFrame({"punctuality": -card["late3"].values, "quantity": card["fill"].values,
                     "regularity": -reg.values}, index=card["s"])
norm = (crit - crit.min()) / (crit.max() - crit.min())
weights = {"40/40/20": [0.4, 0.4, 0.2], "60/20/20": [0.6, 0.2, 0.2],
           "20/60/20": [0.2, 0.6, 0.2], "34/33/33": [0.34, 0.33, 0.33]}
ranks = pd.DataFrame({k: (norm @ pd.Series(w, index=norm.columns)).rank(ascending=False).astype(int)
                      for k, w in weights.items()})
print(ranks.T)
```
<!--output-->
```text
s         A  B  C  D  E  F  G  H
40/40/20  3  6  4  7  8  5  1  2
60/20/20  3  5  4  7  8  6  1  2
20/60/20  3  6  5  7  8  4  1  2
34/33/33  3  6  4  7  8  5  1  2
```

```python hide
last = {k: ranks.loc["E", k] for k in ranks.columns}
NUM("rank_e_min", min(last.values())); NUM("rank_e_max", max(last.values()))
rank_range = (ranks.drop(index="E").max(axis=1) - ranks.drop(index="E").min(axis=1))
NUM("rank_range_max", int(rank_range.max())); NUM("f_rank_min", int(ranks.loc["F"].min())); NUM("f_rank_max", int(ranks.loc["F"].max()))
NUM("g_rank", int(ranks.loc["G"].max()))
crit2 = crit.assign(regularity=-purch.groupby("supplier")["gap_days"].std().values)
norm2 = (crit2 - crit2.min()) / (crit2.max() - crit2.min())
ranks2 = pd.DataFrame({k: (norm2 @ pd.Series(w, index=norm2.columns)).rank(ascending=False).astype(int) for k, w in weights.items()})
NUM("f_rank2", sorted(set(ranks2.loc["F"]))); NUM("a_rank2", sorted(set(ranks2.loc["A"]))); NUM("e_rank2", sorted(set(ranks2.loc["E"]))); NUM("g_rank2", sorted(set(ranks2.loc["G"])))
```
<!--output-->
```text
NUM rank_e_min 8
NUM rank_e_max 8
NUM rank_range_max 2
NUM f_rank_min 4
NUM f_rank_max 6
NUM g_rank 1
NUM f_rank2 [7]
NUM a_rank2 [2]
NUM e_rank2 [8]
NUM g_rank2 [1]
```

Supplier E is **last (rank 8) whatever the weights**. For the other seven, the ranks move little, but they do move: supplier F, for example, goes from **4th to 6th** depending on the weights, a difference of 2 places, while its intervals overlap those of its neighbors. The choice of the measure counts as much as the weights: the standard deviation of the actual lead time also mixes in the promised times (from 7 to 21 days), which are not a matter of regularity. Computed on the gap instead, regularity sends F down to 7th and lifts A to 2nd, whatever the weights; E stays last and G first. The multi-criteria score is therefore useful for **spotting extreme cases** (E last, G on top), not for deciding between neighboring suppliers: the same lesson as with the intervals.

> ⚠️ **Pitfall.** A single score gives an impression of precision that the data do not have. If you must publish a ranking, also publish its **sensitivity to the weights** and the intervals: the owner will choose the weights that match her priorities (punctuality, completeness, regularity), not the analyst.

> 📒 **Practice.** Workbook, chapter 11: application 11.6, exercises 11.9 and 11.10.

### 11.3.5 What an unreliable supplier costs: a replay

To link suppliers and stockouts, we reuse the replay of section 11.2.4, but with lead times drawn from **each supplier's purchase orders** (limited to orders with a promised lead time of 7, 10, or 14 days, like those in the stock file). We compare what would happen if restocking came **entirely** from E or entirely from a reliable supplier such as G, first with the current ordering rule, then with the formula's rule recomputed for each supplier.

```python
def supplier_lead_times(s):
    g = purch[(purch["supplier"] == s) & purch["promised_days"].isin([7, 10, 14])]
    return g["actual_days"].values

def reorder_points(lt):
    m, v = dstats["mean"], dstats["std"] ** 2
    sigma = np.sqrt(lt.mean() * v + m ** 2 * lt.std(ddof=1) ** 2)
    return np.ceil(m * lt.mean() + 1.645 * sigma).astype(int).to_dict()

res = {}
for s in ("Supplier E", "Supplier G"):
    lt = supplier_lead_times(s)
    res[s] = (lt.mean(), lt.std(ddof=1), O.replay(stk, rop_current.to_dict(), Q, lt, n_rep=10),
              O.replay(stk, reorder_points(lt), Q, lt, n_rep=10))
for s, (m, sd, a, b) in res.items():
    print(s, "| lead time: mean", round(m, 1), "std", round(sd, 1))
    print("   current rule:", round(a[0] * 100, 1), "% stockouts, cover", round(a[1], 1),
          "| adapted rule:", round(b[0] * 100, 1), "%, cover", round(b[1], 1))
```
<!--output-->
```text
Supplier E | lead time: mean 14.0 std 5.8
   current rule: 10.9 % stockouts, cover 14.9 | adapted rule: 1.7 %, cover 28.8
Supplier G | lead time: mean 11.2 std 4.0
   current rule: 7.2 % stockouts, cover 16.1 | adapted rule: 1.2 %, cover 26.4
```

```python hide
e, g_ = res["Supplier E"], res["Supplier G"]
NUM("L_e", e[0], 1); NUM("Ls_e", e[1], 1); NUM("L_g", g_[0], 1); NUM("Ls_g", g_[1], 1)
NUM("out_e_cur", e[2][0] * 100, 1); NUM("out_g_cur", g_[2][0] * 100, 1)
NUM("cover_e_adapt", e[3][1], 1); NUM("cover_g_adapt", g_[3][1], 1); NUM("out_e_adapt", e[3][0] * 100, 1); NUM("out_g_adapt", g_[3][0] * 100, 1)
NUM("extra_stock_e", (e[3][1] / g_[3][1] - 1) * 100, 0)
```
<!--output-->
```text
NUM L_e 14.0
NUM Ls_e 5.8
NUM L_g 11.2
NUM Ls_g 4.0
NUM out_e_cur 10.9
NUM out_g_cur 7.2
NUM cover_e_adapt 28.8
NUM cover_g_adapt 26.4
NUM out_e_adapt 1.7
NUM out_g_adapt 1.2
NUM extra_stock_e 9
```

With the current ordering rule, sourcing from G (mean lead time 11.2 days, standard deviation 4.0) would give 7.2% of days with a stockout, and sourcing from E (mean lead time 14.0 days, standard deviation 5.8) 10.9%. To keep a reasonable service with E, the **rule must be adapted**: average stock then rises to 28.8 days of demand (for 1.7% of stockouts), against 26.4 days with G (1.2% of stockouts). **The unreliable supplier costs 9% more stock for a service that is comparable, if slightly lower**: that is part of its true price, the part that does not appear on the invoice. And the replay counts only the lead times: it assumes that every order arrives complete, whereas E delivers on average only 85% of what was ordered.

### 11.3.6 Pitfalls when comparing suppliers

Four pitfalls lie in wait for the analyst.

**Small samples.** Eight suppliers with 170 to 205 orders each: enough to spot E, not to rank the other seven. As soon as you cross supplier with product, the cells fall to one or two orders and nothing is readable anymore.

**Mixing products and promised lead times.** A supplier who delivers products at 21 days will tend to have larger gaps in days than one who delivers at 7 days, without being less reliable. When promised lead times differ, compare the **relative gap** (gap divided by promised lead time) or stratify by promised lead time.

**Selection.** The owner may entrust her most difficult products to one particular supplier: their performance then also reflects how difficult the products are, not just how dependable the supplier is. Here the assignment is random in the data, which is almost never the case in reality.

**Time.** A supplier may have gotten worse (or better) during the period: an average over three years hides the trend. A monthly chart of the late rate is a cheap check.

### 11.3.7 What the built-in truth says

The data were built with known parameters: for supplier E, a 45% probability of an extra delay (3 to 14 days) and a fill rate drawn between 70% and 100% (mean 85%); for all the others, a 10% probability of the same extra delay and a fill rate between 96% and 100% (mean 98%). A small random noise is added to every lead time.

| Quantity | Built-in truth | Observed |
|------|------|----|
| E's fill rate | about 85% | 85.1% |
| Fill rate of the other suppliers | about 98% | from 97.9% to 98.1% |
| 3 days late or more: E | far more often than the others | 45.9% |
| 3 days late or more: others | about a tenth of orders, plus a few late because of the noise | from 10.5% to 15.4% |

The analysis recovers **the only supplier that is truly different** and does not separate the other seven, which matches the truth exactly: there is nothing to separate them.

> ✅ **Key takeaways.**
> - **Late** is defined with a tolerance set in advance; the **quantity** received is measured too.
> - A **scorecard** gives each supplier's measures **and their intervals**: it spots extreme cases, not gaps of a few points.
> - A **multi-criteria score** depends on its weights and on the measures chosen; publish its sensitivity.
> - The **true cost** of an unreliable supplier includes the extra stock it requires for the same service; a **replay** puts a figure on it.
