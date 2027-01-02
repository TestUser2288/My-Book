# Chapter 13: ➕ Sensitivity Analysis, Simulation, and Scenarios

> "Every forecast is wrong; the only question is by how much, and in which direction."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not assume it. It brings together the tools you take out when the owner asks **what would happen if**. It assumes chapter 3 (regression, to read an elasticity) and chapter 6 (metrics, to know which result we are looking at), and it builds on the shop's accounts from chapter 9, summarized here.

The shop's owner writes to you one Friday evening, before closing next year's budget. "*Suppliers are announcing increases, online advertising is getting more expensive, and I am wondering whether I should cut my prices by 5% to bring people in. If I cut my prices by 5%, or if advertising gets more expensive, or if returns go up, what happens to my operating income? I do not need an exact forecast, just to know what really matters and what can go wrong.*"

The request is typical: it is not about the past (the previous chapters described, tested, explained) but about an **uncertain future**. Three tools let us answer it honestly, from the simplest to the richest.

- **Sensitivity analysis** (section 13.1) varies **one parameter at a time** around the known situation and measures the effect on operating income: it says **what matters**.
- **Monte Carlo simulation** (section 13.2) varies **all the parameters together**, each following a plausible distribution: it says **how far the result can go**, and with what probability.
- **Scenarios** (section 13.3) tell **a few coherent futures** and set them against the possible decisions: they say **what to do**, and from what threshold we would change our minds.

One thread runs through these three sections: an income model is a **factory of conditional answers**. It never says "operating income will be \$X", it says "*if* the assumptions are these, operating income is \$X". The analyst's whole job is to make these "ifs" **visible, quantified, and open to discussion**.

> ⚠️ **What this chapter is not.** It is not a forecasting course (chapter 5 gives the basics) nor a tool that makes the decision in the owner's place. The model is **small on purpose**; it simplifies the shop the way a city map simplifies a city: useful for finding your way, misleading if you take it for the territory.

## The path through this chapter

Each section answers one question.

| Section | Question | Central idea |
|----|----------------|----------------------------|
| 13.1 | What weighs most on operating income? | A small model, calibrated and **checked**; the tornado chart; the ranges you choose decide the ranking; two parameters at a time |
| 13.2 | How far can operating income vary? | We draw the parameters from distributions justified by the data (or declared as assumptions); probability of a loss; number of simulations; dependence |
| 13.3 | What should we do, and when would we change our minds? | Scenarios that are stories, quantified what-ifs, options compared under uncertainty, tipping points, one page for the owner |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generators `build/shop_data_a1.py` and `build/analysis_data_a3.py`): the shop is fictional, and the **sales tax is set at 20% for illustration** and included in the displayed prices. The model's parameters are estimated on **the year 2025**; the assumptions that do not come from the data are flagged as such.

- `monthly_income_statement.csv`: the accounts for 36 months (revenue before tax, purchases, costs), to calibrate and **check** the model (section 13.1).
- `orders.csv`, `order_lines.csv`, `products.csv`, `returns.csv`: the sales of 2025 by channel, the order values, the purchase costs, and the refunds.
- `web_sessions.csv` and `campaigns.csv`: the website's traffic by source, the conversion, the advertising spend (the cost of a paid session).
- `deliveries.csv` and `daily_activity.csv`: the carriers (section 13.3) and the effect of a promotion on daily orders.


## 13.1 Sensitivity analysis

This section answers the first half of the owner's question: **what really matters?** We build a model of annual operating income, **calibrate** it on 2025, **check** that it reproduces the accounts, then move the parameters one by one to see which ones shift the result.

### 13.1.1 A model small enough to be understood

A model that is useful for a decision fits on one page. The shop's model follows the chain the owner has in mind:

$$\underbrace{\text{sessions}\times\text{conversion}}_{\text{website orders}}\;\longrightarrow\;\text{orders}\times\text{order value}=\text{revenue}\;\longrightarrow\;\text{margin}\;\longrightarrow\;\text{income}$$

Each link depends on parameters we can **name**:

- **traffic** (number of sessions) and **conversion** (share of sessions that end in an order) for the website, **footfall** for the physical shop;
- the **order size** (number of items per order) and the selling **price**;
- the **purchase cost** of the products, which sets the margin per item;
- the **costs**: fixed (rent, base staff, depreciation), proportional to revenue (part of the staff costs, bank fees), proportional to the number of parcels (delivery), and **marketing**;
- the **returns**, that is, the refunds.

Two parameters need an explanation. The first is the **cost of a paid session**: advertising pays for visits, and a visit costs about \$2; if the cost goes up with a constant budget, we buy fewer visits. The second is the **price elasticity** of demand: if we raise the price by 1%, by what percentage do orders fall? The data do not tell us (the price changed only once, in January 2025, at the same time as many other things); we will set it to **1.2** by default and vary it: it is an **assumption**, and the chapter treats it as one.

> 💡 **Intuition.** A model of this kind is not an equation of the shop, it is a way of **putting what we know in order**: which quantities multiply, which add up, which are fixed. Even when it is wrong, it forces us to write the assumptions down, and those are what we will discuss with the owner.

### 13.1.2 Calibrate, then check

We **calibrate** by estimating each baseline parameter from the 2025 data: sessions and conversions come from the website's log, order values from the order lines, the average purchase cost of an item from the purchases divided by the items sold. For the costs that are not constants, we fit a regression on the 36 months of accounts: staff cost a fixed amount per month plus a share of revenue. The code takes two lines; the details are in the script `build/tools_ch13.py` and in application 13.1 of the workbook.

```python
b = O.calibrate(T)                          # baseline parameters, estimated on 2025
d = O.income(b, detail=True)                # the model, with no change at all: the situation of 2025
```

```text
                                    Parameter 2025 value
                             Website sessions    127,022
                   Conversion (paid sessions)      2.62%
                  Conversion (other sessions)      5.55%
       Average website order value (with tax)    $101.63
                  Orders in the physical shop      5,442
                              Items per order       2.77
Average purchase cost of an item (before tax)     $19.13
                   Staff: fixed part per year    $92,604
 Staff: variable part (of revenue before tax)      4.39%
                    Delivery cost of a parcel      $4.20
                       Cost of a paid session      $1.97
          Refunds (share of revenue with tax)      6.38%
```

A calibrated model **is not** a checked model. Checking means asking it to **reproduce a known figure that it was not given directly**: here, the operating income in the 2025 accounts. If the model cannot find it, something has been left out.

```text
operating income in the 2025 accounts :    39,879 dollars
operating income of the model         :    41,769 dollars (before returns)
gap                                   :     1,890 dollars (4.7%)
stock change ignored by the model     :    -1,888 dollars
```

The model finds the operating income of the accounts to within **4.7%**, or \$1,890. There is nothing mysterious about the gap: to within \$2, it equals the **stock change** of the year (−\$1,888), which the model deliberately ignores. An explained gap is the best evidence of a sound calibration; an unexplained gap of the same size would have been a warning sign. Do not ask more of this check than it can give: since the costs come from the same accounts, it shows that the model **forgets no item** of 2025, not that it can predict another year.

One important point remains, which the check revealed in passing. The simulated income statement records **gross sales**: it does not deduct the **refunds** on returns. The model adds them: the refunds of 2025 amount to 6.38% of revenue with tax, and each dollar refunded costs the shop its lost margin, plus the purchase cost of the items that cannot be put back on sale (we assume that **85%** of the returned items can be sold again: another assumption).

```text
operating income before returns:    41,769 dollars
net cost of returns            :    33,268 dollars
operating income after returns :     8,501 dollars
```

> ⚠️ **Pitfall.** Ignoring returns would suggest an operating income of **\$41,769** instead of **\$8,501**. A model that forgets a cost item is not off by a few percent: it changes the conclusion. That is why the **operating income after returns** (\$8,501) is the reference figure for the rest of the chapter, and why we **check** before varying anything.

### 13.1.3 One parameter at a time: the tornado chart

The method could not be simpler: start from the baseline, **vary a single parameter** downward then upward, note the effect on operating income, and start again for each parameter. Then rank the parameters by decreasing **amplitude**: the resulting chart is called a **tornado** (it looks like a tornado seen from the side, wide at the top, narrow at the bottom).

```python
ranges = O.UNIFORM_RANGES                   # ±10% traffic, ±5% price, ±2 points of returns...
tor, ref = O.tornado(b, ranges)             # effect of each parameter on operating income, in $
```


![Tornado chart of the shop's operating income: effect of each parameter, varied on its own downward or upward, around the situation of 2025. The parameters are ranked by amplitude. The ranges (±10%, ±5%...) are choices, not measurements.](figures/ch13-tornado.png)

```text
                        Parameter     Range  Low effect ($)  High effect ($)
                    Selling price       ±5%          -33176            29260
        Purchase cost of products       ±5%           32391           -32391
                  Items per order       ±5%          -15868            15868
    Footfall in the physical shop      ±10%          -13639            13639
       Website traffic (sessions)      ±10%          -12038            12038
          Website conversion rate      ±10%          -12038            12038
             Return rate (points) ±2 points           10435           -10435
Fixed costs (rent, base staff...)       ±5%           10210           -10210
         Delivery cost per parcel      ±20%            6304            -6304
           Cost of a paid session      ±20%            4278            -2852
```

One warning about units first: except for returns, every percentage is **relative**. "±10% on conversion" means that the overall rate goes from 4.8% to 5.3% (or 4.3%), not that it gains 10 percentage points.

Three readings. **Price and purchase cost dominate**: ±5% on either one shifts operating income by about \$30,000, far more than operating income itself (\$8,501). **Traffic and conversion weigh exactly the same**: website orders are their product, so +10% of one is worth +10% of the other. **The cost of advertising matters very little with a constant budget**, which is surprising: when a session costs 20% more, we buy 17% fewer of them, but these paid sessions convert poorly (2.6% against 5.5% for the others), so the loss of orders is modest. This last result depends entirely on that lower conversion: a surprising result is something to verify in the data, not to take on trust.

> ✅ **Key takeaways.** A tornado chart ranks the parameters **for given ranges**. It does not say which one *will* vary the most, only which one *would have* the largest effect if it were varied by that amount.

### 13.1.4 What is 1% worth? Elasticities and thresholds

The tornado compares arbitrary ranges. To compare the parameters **on equal terms**, we compute the effect of a **1%** change (or of one point of returns) in each, in dollars: this is the local sensitivity, which you can give the owner in one sentence.

```text
                        Parameter Effect of +1% (or +1 point) on income, in $
                    Selling price                                      +6,145
        Purchase cost of products                                      -6,478
                  Items per order                                      +3,174
    Footfall in the physical shop                                      +1,364
       Website traffic (sessions)                                      +1,204
          Website conversion rate                                      +1,204
Fixed costs (rent, base staff...)                                      -2,042
         Delivery cost per parcel                                        -315
           Cost of a paid session                                        -169
             Return rate (points)                                      -5,218
```


We read: **1% more on purchase costs takes away \$6,478; 1% more on prices brings in \$6,145**. The two effects look almost symmetrical, but this is a coincidence due to the elasticity chosen: with no loss of orders, 1% on prices would bring in \$9,652; the 1.2% of orders lost cancel more than a third of the gain. **One more point of returns costs \$5,218**, almost as much as 1% of purchase cost: this is not a detail of after-sales service, it is a line of the income statement. By contrast, 1% of traffic or conversion is worth only \$1,204, and 1% of delivery cost \$315.

There is one parameter that the data cannot bracket: the price **elasticity** of demand. The owner's question (cutting prices by 5%) depends entirely on it. So we treat it through a **threshold**: from what elasticity would the price cut stop hurting operating income?

```python
# same income as today
threshold_elasticity = brentq(lambda e: R(price=-0.05, elasticity=e) - base, 0.1, 15)
```


![Operating income as a function of the elasticity of demand, for a 5% price cut. The dashed line is the income without a cut. The threshold (in red) is the elasticity from which the cut stops hurting operating income.](figures/ch13-elasticity-threshold.png)

```text
threshold elasticity: 3.61
elasticity 0.6: effect of the 5% cut =   -40,834 dollars
elasticity 1.2: effect of the 5% cut =   -33,176 dollars
elasticity 1.8: effect of the 5% cut =   -25,279 dollars
elasticity 3.0: effect of the 5% cut =    -8,737 dollars
```

**Each 1% price cut would have to bring in more than 3.6% extra orders** for the cut to stop damaging operating income. In retail, elasticities of this size exist for heavily compared, traffic-building products; for decorative items that are rarely bought by comparison, a value around 1 seems more plausible (a judgment, not a measurement). The conclusion is not "do not cut your prices": it is "**the cut is justified only if you have good reasons to believe in an elasticity above 3.6**". We have turned a disagreement of opinions into a value that can be tested (for example with an A/B test on a few products, chapter 2).

### 13.1.5 Two parameters at a time

One parameter at a time does not show **interactions**: a price cut and a rise in volume offset each other, and it is their **combination** that counts. The cross table is the tool for this: one parameter in rows, another in columns, operating income in the cells. Here we separate the two effects: we set the elasticity to zero (the price does not change the volume by itself) and vary the **volume** independently, to read "what rise in volume would offset what price cut".

```text
            volume -10%  volume -5%  volume +0%  volume +5%  volume +10%
price -10%         -107         -97         -88         -79          -69
price -5%           -64         -52         -40         -28          -16
price +0%           -20          -6           9          23           37
price +5%            23          40          57          73           90
price +10%           67          86         105         124          143
```

*Operating income in thousands of dollars; the central cell (price +0%, volume +0%) is the current situation, about \$9 thousand once rounded.*

The table reads like a map. The **central column** (volume unchanged) is the pure effect of the price: −5% on prices costs more than \$48,000 if volume does not move (operating income goes from \$8,501 to −\$39,758). Moving along the "price −5%" row to the right, we see that even **+10% in volume** leaves an income of about −\$16,000: the extra volume that would exactly restore the current income is **20.3%**. No reasonable combination of a 5% price cut and a rise in volume makes it profitable; it is the same story as the elasticity, told differently (+20.3% in volume for −5% on prices is exactly the threshold elasticity of 3.6: the two calculations say the same thing).

### 13.1.6 Three pitfalls of sensitivity analysis

> ⚠️ **Pitfall 1: arbitrary ranges.** The tornado above gives the same range (±10%) to traffic and conversion, and ±5% to price and purchase cost: these are the analyst's choices. If we take more **realistic** ranges, drawn from the observed variability when we have it and otherwise from declared assumptions (section 13.2.2), the ranking changes.

```text
                        Parameter       Range  Amplitude ($)
                    Selling price         ±5%          33176
        Purchase cost of products         ±3%          19435
       Website traffic (sessions)         ±6%           7223
                  Items per order       ±2.1%           6665
    Footfall in the physical shop         ±4%           5456
          Website conversion rate       ±4.4%           5297
             Return rate (points) ±0.4 points           2087
Fixed costs (rent, base staff...)         ±1%           2042
           Cost of a paid session        ±10%           1901
         Delivery cost per parcel         ±5%           1576
```

With these realistic ranges, the **purchase cost** (±3%) comes far ahead of traffic, conversion, and order size, and the costs of advertising, delivery, and the fixed costs become almost negligible. Price stays at the top, but it is a **decision** (the owner chooses the price), not an uncertainty. The moral: **always ask where the range comes from**. A tornado with uniform ranges ranks *potential* importance; a tornado with realistic ranges ranks **risk**.

> ⚠️ **Pitfall 2: assuming linearity.** "+1% on prices is worth \$X" is a local slope. For large changes, the response is not proportional: −5% on prices costs \$33,176, but +5% brings in only \$29,260, because a cut applies to orders that have become more numerous, whereas an increase benefits only from the orders that remain. The slope changes with the level.

> ⚠️ **Pitfall 3: parameters that are not independent.** The tornado varies them **separately**, whereas in reality they move together: a rise in paid traffic often dilutes conversion, a rise in prices often comes with a rise in costs. Ignoring these links can underestimate or overestimate the risk. Section 13.2 handles them with simulation.

> ✅ **Key takeaways.** (1) A model is **calibrated**, then **checked** against a figure it was not given: the gap must be **explained**. (2) The tornado ranks the parameters for given ranges; **the ranges decide the ranking**. (3) Never compare parameters without saying how much each one varies; express the effect in dollars for 1% (or one point). (4) A parameter that the data do not give (the elasticity) is handled through a **threshold**, not through a value you assert.

> 📒 **Practice.** Workbook, chapter 13: applications 13.1 and 13.2, exercises 13.1 to 13.4.


## 13.2 Monte Carlo simulation

The tornado varies **one parameter at a time** and does not say **how far operating income can go** when everything varies at once. Monte Carlo simulation answers this second question: we **draw** the uncertain parameters at random from plausible distributions, compute the operating income for each draw, and look at the **distribution** of the results. The name comes from the casinos; there is nothing mysterious about the method: it is repetition.

### 13.2.1 From the tornado to the distribution

The principle takes four steps: (1) choose a **distribution** (mean and spread) for each uncertain parameter; (2) draw, say, 10,000 sets of parameters; (3) compute the operating income of each set with **the same model** as in section 13.1; (4) read the distribution (median, interval, probability of a loss). The model does not change: only the way we feed it does. We no longer simulate the year 2025 repeated as it was, but **next year**, with its uncertainties: prices indexed by 3% (raised in line with expected costs), costs that go up, traffic that grows a little.

### 13.2.2 The distributions of the parameters: where do they come from?

This is the delicate part, and the one to show the owner: **every distribution must have a justification**, drawn from the data or declared as an **assumption**. We keep the two apart.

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


![Distribution of next year's operating income over 10,000 draws, with the 10th percentile, the median, and the 90th percentile. The dashed red line marks the loss threshold.](figures/ch13-monte-carlo.png)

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


![Median operating income as a function of the number of draws, for 20 different seeds. The more draws there are, the closer the medians get to the stable value (dashed line).](figures/ch13-convergence.png)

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


> ⚠️ **Precaution 2: do not decide on "22.6%".** Decide knowing that the probability depends on assumptions, two thirds of which are an analyst's estimates. With a standard deviation of 5% instead of 3% for the purchase cost, the probability of a loss goes up to 30.6%; with 1%, it drops to 11.6%. Redo the calculation and give the range.

> ⚠️ **Precaution 3: do not forget the levers.** A simulation of the uncertainties alone does not show what the owner **can do** (the price, advertising): that is the subject of section 13.3.

How does the simulation compare with the tornado? We can measure **what share of the variance of operating income** comes from each parameter, by regressing the (standardized) income on the (standardized) drawn parameters: since they are drawn independently, the square of each coefficient is its share.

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


![Distribution of next year's operating income for five options of pricing and advertising policy, on the same 10,000 draws. The box shows the quartiles, the whiskers the 10th and 90th percentiles, the red line the loss threshold.](figures/ch13-options.png)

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


## Chapter 13 summary

You can now:

- **build a small income model** (sessions, conversion, order size, price, purchase cost, other costs, marketing, returns), **calibrate** it on one year of data, and **check** it against a figure it was not given (a 4.7% gap with the accounts, explained to within \$2 by the stock change);
- **read a tornado chart** and know that it ranks the parameters **for given ranges**: with realistic ranges, the purchase cost comes far ahead of traffic, conversion, and order size;
- **express sensitivity in dollars** (1% more on purchase cost: −\$6,478; 1% more on prices: +\$6,145; one more point of returns: −\$5,218), and handle a parameter that the data do not give, the **elasticity**, through a **threshold** (3.6 for the 5% price cut);
- **cross two parameters** (price × volume), and recognize three pitfalls: arbitrary ranges, assumed linearity, parameters assumed to be independent;
- **simulate** with Monte Carlo: choose and **justify** each distribution (data or declared assumption), report the median, the interval, and the probability of a loss, **fix the seed** and check the stability, measure the effect of a **dependence** between parameters;
- **build scenarios** as coherent stories, put figures on what-ifs (some drawn from the data: carrier, promotion), **compare options** on the same draws, read a **regret**, and find the **tipping points**;
- **present** it all on one page: an answer, the evidence, the caveats.

The following table sums up **what we measured** on the shop's simulated accounts (operating income after returns; example sales tax of 20%).

| Question | Measured result |
|----------------------------------------|--------------------------------|
| 2025 operating income according to the accounts, to the model before returns, after returns | \$39,879, \$41,769, **\$8,501** (returns are not in the simulated income statement) |
| Parameter that weighs most (ranges of the tornado) | price (−\$33,176 to +\$29,260 for ±5%), then purchase cost (±\$32,391) |
| Share of next year's variance due to the purchase cost | 66.4% |
| Next year with prices indexed by 3%: median, 80% interval, probability of a loss | \$17,834, from −\$11,755 to \$49,067, 22.6% |
| Stability of the median by number of draws (spread over 20 seeds) | \$7,912 (100 draws), \$1,205 (10,000 draws) |
| Three scenarios (central, pessimistic, optimistic) | \$17,979, −\$53,287, \$64,901 |
| 5% price cut (elasticity 1.2): effect compared with the indexation | −\$54,203; threshold elasticity 3.6 (compared with 2025 prices) |
| Advertising +20% per session: constant budget, sessions maintained | −\$2,929; −\$12,981 |
| One more week of promotion: margin | −\$929 (it would take +40.2% orders to offset it; the measured effect is +19.4%) |
| Rise in the purchase cost that cancels the 2025 operating income | +1.31% |

The thread running through the chapter fits in one sentence: **a model does not give an answer, it gives a conditional answer, and the analyst's job is to make the conditions visible, quantified, and open to discussion**. Three habits follow: **check** the model before varying it; **justify** each assumption (and say which ones are not measured); **look for the threshold** at which the decision would change, rather than hammering home a probability.

> ⚠️ **An honest reminder.** The model is small and the accounts are **simulated**. Six of the nine distributions in the simulation are an analyst's assumptions; the elasticity of demand was not measured; the simulated income statement does not contain the refunds, which the model adds. The figures illustrate a **method**, not a future.

> 📒 **Practice.** Workbook, chapter 13: applications 13.1 to 13.6 (building and checking the model, tornado and threshold elasticity, distributions of the simulation, stability and dependence between parameters, scenarios and what-ifs, options, regret, and thresholds) and exercises 13.1 to 13.10.

This supplementary chapter extends others in this volume: chapter 3 (regression) for estimating an elasticity from data, chapter 6 for choosing the result to look at, chapter 2 for **testing** a hypothesis before deciding (an A/B test on a few products). Chapter 9 (financial analysis) reads these same accounts from another angle: ratios, profitability, and the break-even point.
