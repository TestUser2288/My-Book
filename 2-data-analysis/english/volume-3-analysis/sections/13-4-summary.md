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
