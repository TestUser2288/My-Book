## 4.2 The Solvency framework

An insurer is not a bank. It collects premiums **before** it knows the cost of what it has promised, and it pays some claims **ten years** later. Its debts are not deposits but **commitments to policyholders**, whose value depends on probability distributions (chapter 2). The regimes that supervise insurers take this difference into account. We take as our reference the so-called "Solvency II-type" regimes, originally designed for a large regional group of countries and used as a model elsewhere: they are **risk-based**, and it is their logic that we want to understand. By the end of this section, you will be able to build an **economic balance sheet**, compute a **risk margin** and a **solvency capital requirement** (SCR) by aggregating modules, and discuss what that aggregation is worth.

### 4.2.1 Three pillars, as for banks

The structure recalls that of the Basel framework (section 4.1), but the content is that of insurance.

- **Pillar 1: quantitative requirements.** How to value the **technical provisions**, which **own funds** are admissible, and how much is needed: a **solvency capital requirement** (SCR) and a lower threshold, the **minimum capital requirement** (MCR).
- **Pillar 2: governance and supervision.** A risk management system, four **key functions** (risk management, compliance, internal audit, actuarial function), and an internal assessment of risks and solvency, the **ORSA** (*own risk and solvency assessment*), which looks forward and includes stress scenarios (section 3.2).
- **Pillar 3: transparency.** **Reports** to the supervisor (periodic quantitative statements) and a public report on solvency and financial condition.

The founding principle is that of **economic valuation**: everything is valued **at market value or at a value consistent with the market**, commitments included, and risk is measured by the loss of **own funds** that is possible over one year.

### 4.2.2 The economic balance sheet

In the traditional accounting balance sheet, assets and reserves are recorded at prudent, often historical, values. In the **economic balance sheet**, assets are at market value and commitments at the **present value of expected future cash flows**, plus a margin for risk. Own funds are what is left:

$$\text{own funds} = \text{assets} - \text{technical provisions} - \text{other liabilities},$$

$$\text{technical provisions} = \text{best estimate} + \text{risk margin}.$$

For our fictional mutual insurer, suppose \$1,270M of assets, a best estimate of \$900M, and a risk margin that we compute below (\$36.5M); with no other liabilities, own funds amount to $1{,}270 - 900 - 36.5 = 333.5$ million dollars. The question of Pillar 1 is whether \$333.5M is **enough**.

Not all own funds are equal. The regime sorts them into three **tiers** according to their ability to absorb a loss, including in a winding-up: tier 1 (share capital, reserves: the best quality), tier 2 (long-term subordinated debt), tier 3 (for example deferred tax assets). **Quantitative limits** prevent the SCR from being covered with lower-quality items; we ignore them, and speak of "eligible own funds" without distinguishing the tiers.

### 4.2.3 Best estimate and risk margin

The **best estimate** is the **probability-weighted average** of future cash flows, discounted with a risk-free yield curve. Neither the central scenario nor a prudent scenario: the **expected value**. An example worked by hand, on a line of business in run-off. Three scenarios of claim payments over three years (in \$ million):

| Scenario | Probability | Year 1 | Year 2 | Year 3 |
|---|---|---|---|---|
| Favorable | 50% | 60 | 30 | 10 |
| Central | 30% | 70 | 40 | 15 |
| Adverse | 20% | 90 | 60 | 30 |
| **Expected cash flow** | | $0.5\cdot60+0.3\cdot70+0.2\cdot90=69$ | $39$ | $15.5$ |

With a discount rate of 2%, the best estimate is $69/1.02+39/1.02^2+15.5/1.02^3\approx 119.7$ million dollars, whereas the favorable scenario alone would give \$97.1M. This reserve is exactly what the methods of chapter 2 look for (chain ladder, Mack, bootstrap: section 2.5): chain ladder provides an **expected value** of future payments, the bootstrap their **dispersion**.

The **risk margin** pays a hypothetical buyer who would have to **carry the portfolio until it has run off**: the buyer must tie up capital while the commitments run off, and this capital has a cost. It is computed with the **cost of capital** method:

$$\text{RM}=c\sum_{t\ge0}\frac{\text{SCR}_t}{(1+r_{t+1})^{t+1}},$$

where $\text{SCR}_t$ is the capital required for the portfolio remaining at date $t$ and $c$ is the cost-of-capital rate, set by the text (6% in the regime's original calibration, a value that later revisions have lowered; to be checked in the text in force). Suppose the capital required for the mutual insurer's portfolio declines over five years as 100%, 70%, 45%, 25%, and 10% of its initial level (\$253.8M, computed just below), with discounting at 2%. The discounted sum is $253.8\times2.399\approx 608.9$, and the risk margin is $0.06\times608.9\approx 36.5$ million dollars. The more slowly the portfolio runs off, the larger the margin: **long-tail lines cost more in risk margin**.

### 4.2.4 The solvency capital requirement

The SCR is calibrated so that the insurer **survives, with a probability of 99.5%, a one-year shock**: it is the value at risk at 99.5% over one year of the own funds (section 3.1). Computing a quantile of the overall result would require a full internal model; the **standard formula** proceeds **module by module** and then aggregates.

Each module measures the loss of own funds that a calibrated shock would cause: **market** (equities, interest rates, property, credit spreads, currencies), **counterparty default** (reinsurers, banks), **life underwriting**, **health underwriting**, **non-life underwriting** (premiums and reserves, catastrophes). In our example, the charges are, in \$ million: market 110, default 20, life 30, health 45, non-life 140. Their sum is \$345M, but the modules are not **perfectly correlated**: a storm has nothing to do with a bad year on the stock market. We therefore aggregate them with a **correlation matrix** $R$:

$$\text{BSCR}=\sqrt{\sum_{i,j} R_{ij}\,\text{SCR}_i\,\text{SCR}_j}=\sqrt{c^\top R\,c}.$$

Here is the example matrix (values of the order of those in the standard formula, **given as an illustration**; for example, the original standard formula uses 0, not 0.5, between health and non-life, to be checked in the text in force):

| | market | default | life | health | non-life |
|---|---|---|---|---|---|
| market | 1 | 0.25 | 0.25 | 0.25 | 0.25 |
| default | 0.25 | 1 | 0.25 | 0.25 | 0.5 |
| life | 0.25 | 0.25 | 1 | 0.25 | 0 |
| health | 0.25 | 0.25 | 0.25 | 1 | 0.5 |
| non-life | 0.25 | 0.5 | 0 | 0.5 | 1 |

A calculation by hand on **two** modules makes the formula concrete: market (110) and non-life (140), correlation 0.25. We obtain

$$\sqrt{110^2+140^2+2\times0.25\times110\times140}=\sqrt{12{,}100+19{,}600+7{,}700}=\sqrt{39{,}400}\approx198.5$$

million dollars, against a sum of \$250M: **diversification** removes \$51.5M. With the five modules, the calculation takes one line.

```python hide
corr = np.array([[1, .25, .25, .25, .25], [.25, 1, .25, .25, .5], [.25, .25, 1, .25, 0],
                 [.25, .25, .25, 1, .5], [.25, .5, 0, .5, 1]])      # example matrix of the table above
```

```python
charges = np.array([110, 20, 30, 45, 140.])         # $ million: market, default, life, health, non-life
bscr = aggregate(charges, corr)                      # square root of c' R c
```

The result is a basic SCR of \$241.8M for a sum of \$345M: diversification removes **\$103.2M**, almost 30%. We add the capital for **operational risk** (\$12M here); the full text would also include an adjustment for the loss-absorbing capacity of technical provisions and deferred taxes, which we leave out: the **SCR is \$253.8M**. The **solvency ratio** is the ratio of eligible own funds to the SCR: $333.5/253.8 \approx 131.4\%$. Above 100%, the requirement is met; below, the supervisor asks for a recovery plan.

![From the total of the modules to the solvency capital requirement: diversification between modules removes about 30% of the sum of the charges; operational risk is added on top. The line marks the eligible own funds of the fictional mutual insurer.](figures/ch04-scr-waterfall.png)

```python hide
modules = ["market", "default", "life", "health", "non-life"]
corr = np.array([[1, .25, .25, .25, .25], [.25, 1, .25, .25, .5], [.25, .25, 1, .25, 0],
                 [.25, .25, .25, 1, .5], [.25, .5, 0, .5, 1]])
charges = np.array([110, 20, 30, 45, 140.])
bscr = aggregate(charges, corr)
op = 12.0
scr = bscr + op
diversif = charges.sum() - bscr
sc_proba = np.array([.5, .3, .2])
flows = np.array([[60, 30, 10], [70, 40, 15], [90, 60, 30.]])
exp_flows = sc_proba @ flows
rate = 0.02
BE = sum(exp_flows[t] / (1 + rate) ** (t + 1) for t in range(3))
BE_fav = sum(flows[0][t] / (1 + rate) ** (t + 1) for t in range(3))
pattern = np.array([1, .7, .45, .25, .1])
scr_t = scr * pattern
disc_sum = sum(scr_t[t] / (1 + rate) ** (t + 1) for t in range(5))
RM = 0.06 * disc_sum
assets, be_balance = 1270.0, 900.0
OF = assets - be_balance - RM
print("expected cash flows ($ million):", exp_flows, "| best estimate:", round(BE, 2), "| favorable scenario alone:", round(BE_fav, 2))
print("sum of the charges:", charges.sum(), "| basic SCR:", round(bscr, 1), "| diversification:", round(diversif, 1), "(", round(100 * diversif / charges.sum(), 1), "%)")
print("two modules (market, non-life):", round(aggregate([110, 140], [[1, .25], [.25, 1]]), 1), "instead of 250")
print("SCR (with operational 12):", round(scr, 1), "| SCR_t:", scr_t.round(1))
print("discounted sum of the SCR_t:", round(disc_sum, 1), "| risk margin:", round(RM, 2))
print("own funds:", round(OF, 1), "| solvency ratio:", round(100 * OF / scr, 1), "% | MCR corridor:", round(.25 * scr, 1), "to", round(.45 * scr, 1))
print("ratio after a shock of $100 / $150 million:", round(100 * (OF - 100) / scr, 1), "/", round(100 * (OF - 150) / scr, 1), "%")
```
<!--output-->
```text
expected cash flows ($ million): [69.  39.  15.5] | best estimate: 119.74 | favorable scenario alone: 97.08
sum of the charges: 345.0 | basic SCR: 241.8 | diversification: 103.2 ( 29.9 %)
two modules (market, non-life): 198.5 instead of 250
SCR (with operational 12): 253.8 | SCR_t: [253.8 177.7 114.2  63.5  25.4]
discounted sum of the SCR_t: 608.9 | risk margin: 36.53
own funds: 333.5 | solvency ratio: 131.4 % | MCR corridor: 63.5 to 114.2
ratio after a shock of $100 / $150 million: 92.0 / 72.3 %
```

```python hide
fig, ax = plt.subplots(figsize=(7.6, 3.9))
names = modules + ["sum", "diversification", "basic SCR", "operational", "SCR"]
vals = list(charges) + [charges.sum(), -diversif, bscr, op, scr]
base, h, cols_ = [], [], []
cum = 0.0
for i, (n_, v) in enumerate(zip(names, vals)):
    if i < 5:
        base.append(cum); h.append(v); cols_.append(style.BLUE); cum += v
    elif n_ == "sum":
        base.append(0); h.append(v); cols_.append(style.MUTED)
    elif n_ == "diversification":
        base.append(charges.sum() - diversif); h.append(diversif); cols_.append(style.ORANGE)
    elif n_ == "basic SCR":
        base.append(0); h.append(v); cols_.append(style.VIOLET)
    elif n_ == "operational":
        base.append(bscr); h.append(v); cols_.append(style.BLUE)
    else:
        base.append(0); h.append(v); cols_.append(style.VIOLET)
ax.bar(range(len(names)), h, bottom=base, color=cols_, width=0.7)
for i, (b_, h_) in enumerate(zip(base, h)):
    ax.text(i, b_ + h_ + 5, ("−" if names[i] == "diversification" else "") + "%.0f" % h_, ha="center", fontsize=8.5, color=style.INK2)
ax.axhline(OF, color=style.RED, lw=1.3, ls="--")
ax.text(-0.4, OF + 8, "eligible own funds: $%.1fM" % OF, ha="left", color=style.RED, fontsize=9)
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, rotation=30, ha="right", fontsize=8.5)
ax.set_ylabel("$ million")
ax.set_ylim(0, 420)
fig.savefig("figures/ch04-scr-waterfall.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

> 📒 **Practice.** Workbook, chapter 4: application 4.4 (aggregate the modules and measure diversification) and exercise 4.6 (an SCR with three modules, by hand).

### 4.2.5 What is aggregation by correlations worth?

The square root of a quadratic form is not arbitrary: it is **exact** in one precise case.

> 📐 **When the aggregation formula is exact.** If the losses of the modules follow a **multivariate normal** distribution, with correlations $R$ and standard deviations $\sigma_i$, the total loss is normal, with standard deviation $\sqrt{\sigma^\top R\,\sigma}$. Its 99.5% quantile is $z\sqrt{\sigma^\top R\,\sigma}$ with $z=\Phi^{-1}(0.995)\approx2.576$. Now the charge of each module is its own 99.5% quantile: $\text{SCR}_i=z\,\sigma_i$. So the quantile of the total loss is $\sqrt{c^\top R\,c}$ with $c_i=z\sigma_i$, which is exactly the aggregation used in the standard formula.

But insurance risks are not normal. To measure the gap, we simulate the five modules under three assumptions, **forcing each one to have the same stand-alone charge** (the same 99.5% quantile, hence the same 110, 20, 30, 45, 140):

```python hide-code
from scipy.stats import t as t_dist

def total_var(variant, seed=0, n=400000):
    rng = np.random.default_rng(seed)
    Z = rng.standard_normal((n, 5)) @ np.linalg.cholesky(corr).T
    z = norm.ppf(0.995)
    if variant == "normal":
        tot = (Z * charges / z).sum(axis=1)
    elif variant == "skewed":
        s = np.array([.15, .15, .15, .5, .8])                     # health and non-life very skewed (lognormal distribution)
        base = np.exp(s * Z) - np.exp(s * s / 2)
        q = np.exp(s * z) - np.exp(s * s / 2)
        tot = (base * charges / q).sum(axis=1)
    else:                                                          # Student t copula (4 df), normal margins
        W = rng.chisquare(4, n) / 4
        T = Z / np.sqrt(W)[:, None]
        tot = (norm.ppf(t_dist.cdf(T, 4)) * charges / z).sum(axis=1)
    return float(np.quantile(tot, 0.995))

print("standard formula (square root of c' R c)      :", round(bscr, 1))
for v, name in (("normal", "normal margins, Gaussian copula"), ("skewed", "skewed margins, Gaussian copula"),
                ("copula_t", "normal margins, Student t copula")):
    print("%-46s: %.1f" % (name, total_var(v)))
```
<!--output-->
```text
standard formula (square root of c' R c)      : 241.8
normal margins, Gaussian copula               : 242.1
skewed margins, Gaussian copula               : 220.1
normal margins, Student t copula              : 260.9
```

Under the normal assumption, the simulation (\$242.1M) recovers the formula (\$241.8M), up to simulation error. With **skewed** margins (as claims are), the total loss at the 99.5% quantile is **smaller**: \$220.1M. The large losses of each module are rare and do not happen at the same time, and the formula would be **conservative**. But with **tail dependence** (a Student t copula with 4 degrees of freedom, which makes the modules **collapse together** in extreme situations), the loss rises to \$260.9M: the formula would be **too low**, by about 8%. The aggregation formula is **neither conservative nor imprudent by nature**; that depends on the tails and on tail dependence, which linear correlation does not measure (copulas: Volume II, section 6.6; subadditivity of value at risk: section 3.1).

> 📒 **Practice.** Workbook, chapter 4: exercise 4.8 (the total loss as a function of the copula's degrees of freedom).

This is precisely the reason for **internal models**: an insurer who believes that its portfolio has a profile very different from the one the standard formula was calibrated on can propose its own model, subject to the supervisor's approval and to validation requirements (section 3.4). An internal model is richer, but it carries additional **model risk**.

### 4.2.6 MCR, intervention levels, and ORSA

The **MCR** is a lower threshold: below it, the insurer's license is at stake. It is computed with a simpler linear formula, bounded by a corridor of **25% to 45% of the SCR** (and by an absolute floor), which here gives a range of \$63.5M to \$114.2M. The intervention levels are gradual:

| Situation | Typical consequence |
|----------------|----------------------------------------|
| Own funds ≥ SCR | normal situation, routine supervision |
| MCR ≤ own funds < SCR | recovery plan to be submitted to the supervisor within a short deadline |
| Own funds < MCR | the most severe measures: restrictions on business, withdrawal of the license if the situation does not recover |

Back to our mutual insurer. A market shock of \$100M on its assets brings own funds down to \$233.5M and the ratio to **92%**: the SCR is breached, the MCR is not. A shock of \$150M brings the ratio down to **72%** (own funds, \$183.5M, stay above the MCR corridor). The role of the **ORSA** is precisely **not to wait for the crisis**: the mutual insurer computes these shocks beforehand, with scenarios specific to its portfolio (section 3.2), tells the supervisor what it would do (reduce risk, raise capital, buy reinsurance: chapter 6), and checks that its actual risk profile is consistent with the assumptions of the standard formula.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (risk margin by run-off pattern, ratio after shocks) and exercise 4.7 (a risk margin by hand).

> ⚠️ **Pitfall: a ratio is a quotient.** A ratio of 131% can fall because own funds fall **or** because the SCR rises (the same market shock worsens both). Always track the two terms, and remember that own funds depend on a **best estimate** that chapter 2 showed to be uncertain: a reserve underestimated by 5% gives the ratio points it does not deserve.

> ✅ **Key takeaways.**
> - A Solvency II-type regime is based on an **economic balance sheet**: assets at market value, technical provisions = **best estimate** (discounted expected value) + **risk margin** (cost of capital on the future capital required).
> - The **SCR** is the loss of own funds at **99.5% over one year**; the standard formula computes modules and aggregates them with $\sqrt{c^\top R\,c}$ (here: \$345M in total, \$241.8M aggregated, \$253.8M with operational risk).
> - The aggregation is exact for **normal** losses; for skewed losses it can be conservative, for dependent tails it can fall short. An **internal model** or a margin of judgment answers this limitation, at the price of model risk.
> - The ratios have **intervention levels** (SCR, then MCR); the ORSA makes the insurer examine **before** the crisis what it would do.
> - Chapters 2 and 3 are the **inputs** of this framework: reserves (2.3, 2.5), risk measures (3.1), scenarios (3.2), validation (3.4).
