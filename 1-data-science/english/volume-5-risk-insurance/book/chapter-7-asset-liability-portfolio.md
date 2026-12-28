# Chapter 7: ➕ Asset-Liability Management and Portfolio Theory

> "An insurance policy sold today is a promise payable in twenty years. The risk is not in the promise, nor in the investments: it is in the gap between the two."

> 🧭 **Additional chapter.** This chapter is optional: chapters 1 to 4 can be read without it. It is for those who will have to **decide how to invest the premiums collected** (in insurance) or **how to fund loans with deposits** (in banking). It assumes the notions of return, variance and covariance (Volume I) and goes back to the risk measures of chapter 3 (VaR and expected shortfall, section 3.1).

The previous chapters put numbers on risks **one by one**: a borrower's probability of default (chapter 1), the claims cost of a portfolio (chapter 2), the largest loss on a set of positions (chapter 3), the capital the regulator requires (chapter 4), the mortality of a generation (chapter 5), the cost of a protection (chapter 6). One question remains, the one the finance department asks once all these numbers are on the table: **what will the mutual insurer (or the bank) use to pay what it has promised, and what happens if the markets move?**

This question has two faces. The first is **asset-liability management** (ALM): the promises made to policyholders or depositors form a **liability**, that is, a schedule of future payments; the investments form the **asset**. When interest rates change, the two do not move by the same amount, and it is their **difference**, the surplus, that absorbs the shock. The second face is **portfolio theory**: given assets with uncertain, correlated returns, how should we split capital between them to get the best tradeoff between expected return and risk? The chapter starts with the first, moves on to the second, then brings them together.

## The path through this chapter

- **7.1 Asset-liability management**: the balance sheet as two schedules, present value, **duration** and **convexity** (with their proof), building the **liability of a life insurance portfolio** from life tables, the **duration gap**, **immunization** and its conditions, curve shocks that are not parallel, a bank's repricing schedule, and what the (simulated) history of interest rates would have done to the surplus.
- **7.2 Portfolio theory**: return and risk of a portfolio (matrix formulas), the **efficient frontier** with two and then five assets, the minimum-variance portfolio, the Sharpe ratio, **risk contributions**, the idea of the CAPM, how fragile the estimates are (returns, covariances, shrinkage) and what becomes of diversification **in times of stress**.
- **7.3 From the efficient frontier to asset-liability management**: the **surplus** as the thing to optimize, allocation under a risk constraint, the **VaR and expected shortfall of the surplus**, a ten-year simulation of the funding ratio, and the limits of everything that came before.
- **Chapter summary.**

> 📒 **Practice.** Workbook, chapter 7: eight applications (price and duration of a bond, liability of a life portfolio, matching, curve shocks, efficient frontier, risk contributions, estimation and shrinkage, surplus and simulation) and twelve exercises with solutions.

## The data of the chapter

> 📦 **Data (all simulated).** `yield_curve.csv`: 120 months of zero-coupon yield curves at nine maturities (from 3 months to 30 years). `market_returns.csv`: 4,000 days of returns on five asset classes (two equity indices, bonds, real estate, commodities), and `market_truth.csv`, the true regime (calm or stress) of each day, which **nobody knows** in reality. `life_portfolio.csv`: 20,000 life insurance contracts observed from 2015 to 2019, and `population_mortality.csv`, the mortality of the population by sex and age, used to build the life table.

Three precautions to keep in mind throughout the chapter.

> ⚠️ **Honesty.** (1) The data are **simulated**, and the two market datasets (`yield_curve.csv` and `market_returns.csv`) were simulated **independently**: interest rates and equities are therefore uncorrelated here, whereas they are correlated in reality (and this correlation matters a great deal to an insurer). (2) The "balance sheet" built in this chapter is a **toy**: a liability with fixed benefits, no lapses, no future improvement in mortality, no expenses, no credit spread. It is there to understand mechanisms, not to calibrate a portfolio. (3) This chapter is **not investment advice**: the allocations we obtain depend on a simulated history and on assumptions that are stated each time.

The chapter's tools fit in a module written by hand, `build/tools_ch07.py`. It builds the mutual insurer's **toy balance sheet**: the liability is the expected schedule of death benefits on the contracts in force on January 1, 2020, and the asset is worth 10% more than the present value of this liability.


## 7.1 Asset-liability management

A life insurer collects premiums today and pays out sums in ten, twenty or forty years; a retail bank takes deposits that can leave tomorrow and lends for years. In both cases, **time** is the product, and the **interest rate** is the price of time. This section teaches you to measure, with a single number (duration), how much the value of a promise and the value of an investment change when rates move, then to build the liability of a whole portfolio from life tables.

### 7.1.1 The balance sheet as two schedules

A simplified balance sheet sets three lines against each other: the **asset** $A$ (what we own: bonds, real estate, equities, loans), the **liability** $L$ (what we owe: reserves for future benefits, deposits) and the **own funds**, or **surplus** $S=A-L$. The surplus is the cushion that absorbs bad surprises; it is what the regulator watches (chapter 4).

What makes the job delicate is that $A$ and $L$ are not amounts but **schedules**: payments at dates $t=1,2,3,\dots$ Their value today is their **present value**, calculated with the yield curve. When the curve shifts, $A$ and $L$ change in value, **by different amounts** if their schedules differ. Two complementary readings coexist:

- the **economic value**: $S=A-L$, the present value of the assets minus the present value of the liabilities, which answers "what would the company be worth if it were wound up under today's conditions?";
- **current earnings**: a bank's interest margin, or an insurer's investment income, which answers "how much are we earning this year?".

The two can tell opposite stories: a rise in rates reduces the market value of a bond portfolio (economic value falls) and later increases its reinvestment income (earnings rise).

| | Life insurance | Retail bank |
|---|---|---|
| **Liability** | death and annuity benefits, **long** | demand and term deposits, **short** |
| **Asset** | bonds, real estate, equities | loans, **longer** than the liability |
| **Main interest rate risk** | a **fall** in rates: the liability (longer) gains more value than the asset | a **rise** in rates: the cost of deposits goes up faster than the yield on loans |

> 💡 **Intuition.** Picture two buckets of water hanging from ropes of different lengths. If the wind (the interest rate) sets them swinging, the longer one swings more. Asset-liability management means adjusting the ropes so that **the two buckets swing together**.

### 7.1.2 Present value, duration, and convexity

A security that pays the cash flows $F_1, F_2, \dots, F_n$ at dates $1, 2, \dots, n$ (in years) is worth, at a single rate $y$ (annual compounding):

$$P(y)=\sum_{t=1}^{n}\frac{F_t}{(1+y)^t}.$$

**An example worked by hand.** A three-year bond with a face value of \$100 and a coupon of \$4 a year, when the rate is 3%:

| Date $t$ | Cash flow $F_t$ | Factor $1.03^{-t}$ | Present value | $t$ × present value |
|---|---|---|---|---|
| 1 | 4 | 0.9709 | 3.883 | 3.883 |
| 2 | 4 | 0.9426 | 3.770 | 7.541 |
| 3 | 104 | 0.9151 | 95.175 | 285.524 |
| **Total** | | | **102.829** | **296.948** |

The price is \$102.829. The **Macaulay duration** is the average date of the cash flows, weighted by their present value: $D_{\text{Mac}}=296.948/102.829\approx2.888$ years. The intermediate coupons pull it below the three years of the maturity.

> 📐 **Proof: what duration measures.** We differentiate the price with respect to the rate:
> $$\frac{dP}{dy}=-\sum_{t}\frac{t\,F_t}{(1+y)^{t+1}}=-\frac{1}{1+y}\sum_t t\,\mathrm{PV}_t=-\frac{D_{\text{Mac}}}{1+y}\,P .$$
> We call $D_{\text{mod}}=D_{\text{Mac}}/(1+y)$ the **modified duration**. Hence $dP/P=-D_{\text{mod}}\,dy$: the modified duration is the **relative change in the price for a 1 point rise in the rate, up to the sign** (in percent per point). A second derivative gives
> $$\frac{d^2P}{dy^2}=\sum_t\frac{t(t+1)F_t}{(1+y)^{t+2}},$$
> and the **convexity** $C$ is this second derivative divided by the price:
> $$C=\frac{1}{P}\frac{d^2P}{dy^2}=\frac{1}{P(1+y)^2}\sum_t t(t+1)\,\mathrm{PV}_t .$$
> The second-order Taylor expansion reads
> $$\frac{\Delta P}{P}\;\approx\;-D_{\text{mod}}\,\Delta y+\tfrac12\,C\,\Delta y^2 .$$

For our bond: $D_{\text{mod}}=2.888/1.03\approx2.804$ and $C\approx10.75$. If the rate rises by 1 point (from 3% to 4%), duration alone predicts a change of −2.804%, and convexity adds $\frac12\times10.75\times0.01^2\approx+0.054\%$, for a total of −2.750%. The **exact** price at 4% is \$100.000 (the coupon equals the rate: the bond is worth its face value), hence a fall of \$2.829, or −2.751%. The two-term approximation is good; the one-term approximation **overstates** the fall by about 0.05 points (convexity, being positive, cushions it).


![Price of a three-year bond (4% coupon) as a function of the rate. The curve is **convex**: the tangent at 3% (duration) underestimates the price whether the rate falls or rises, and the parabola (duration plus convexity) follows the curve closely.](figures/ch07-price-rate.png)

Three things to remember. **The modified duration of a zero-coupon bond of maturity $m$ is $m/(1+y)$**: there is a single cash flow, so the average date is $m$. **The longer the schedule, the larger the duration.** **Convexity is always positive** when the cash flows are positive: for the same duration, a more spread-out schedule is more convex, and therefore does better when rates move a lot in either direction.

> ⚠️ **Pitfall: duration is a slope, not a guarantee.** It describes a **small**, **parallel** shift of the curve. For a 3 point shock, or a curve that changes shape, the cash flows must be **revalued** on the new curve (full revaluation), which is what the rest of the chapter does.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 (price, duration, and convexity of a bond), exercises 7.1 to 7.3.

### 7.1.3 The liability of a life insurance portfolio

A **death benefit** contract promises to pay a sum if the insured dies during the term of the contract (**term insurance**) or at any time (**whole life insurance**). The insurer's liability is therefore a **random** schedule, whose **expected value** we calculate: at date $t$, the expected cash flow of a contract is the sum insured multiplied by the probability of dying between $t-1$ and $t$.

For an insured aged $x$ today, let $q_x$ be the probability of dying within the year at age $x$, and ${}_tp_x=\prod_{j=0}^{t-1}(1-q_{x+j})$ the probability of surviving $t$ years. The expected cash flow at the end of year $t$ is
$$F_t=\text{sum insured}\times {}_{t-1}p_x\times q_{x+t-1},$$
as long as the contract is in force. (Life tables, survival probabilities and calculations on the length of life are the subject of chapter 5.)

The table of $q_x$ is calculated from the deaths and exposures of the population, by sex and age, added up over 2015–2019 (mortality depends on age and year, and a single year would be too noisy at the oldest ages). The insured do not die like the population: we **measure** the gap with the ratio of observed deaths to expected deaths (*actual to expected*, A/E) on the portfolio's history. Here it is 0.783: the insured die about 78% as often as the population (insured people are selected, and so in better health). This ratio is applied to the table to project the benefits (the programmed truth is 0.75; the measurement in this chapter is approximate, see section 5.1 for a finer version).

We keep the contracts in force on January 1, 2020: those whose insured did not die in 2015–2019 and whose term has not expired, that is, 16,908 contracts out of 20,000.


```python
flows, n = T.liability_flows(portfolio, table, b.ae)   # expected benefits per year, t = 1 … 45
rates = T.annual_rates(last_curve)                     # zero-coupon rates at maturities 1 … 45
L0 = T.present_value(flows, rates)                     # present value of the liability
print(f"{n} contracts; ${L0 / 1e6:.1f}M")
```
<!--output-->
```text
16908 contracts; $460.2M
```

The first line builds the schedule from the contracts and the table, the second interpolates the yield curve of the last month (flat beyond 30 years), the third discounts. The total nominal benefits come to \$716M; their present value is **\$460.2M**. In value, then, the liability is **much smaller** than the sum of the payments: money paid in twenty years is worth less than money paid tomorrow.


![Expected death benefits of the portfolio by year (light bars) and their present value on the yield curve of the last month (dark bars). The schedule stretches over 45 years, with a tail of whole life contracts.](figures/ch07-liability-flows.png)

For this schedule, the Macaulay duration is **16.6 years**, the modified duration 16.2 and the convexity 408. For this insurer, a 1 point fall in all rates therefore inflates the liability by about 16% (plus a little convexity), on the order of \$85M: this is **the** risk of this portfolio.


> ⚠️ **What this liability leaves out.** No future improvement in mortality (the 2015–2019 table is frozen, whereas progress in longevity would delay or reduce actual deaths), no **lapses** (a policyholder who cancels makes the cash flow disappear), no management expenses, no profit sharing, no options hidden in the contracts (interest rate guarantees). Each of these simplifications **changes the duration**. The full calculations belong to life actuarial science (chapter 5) and, on the regulatory side, to the *best estimate* (section 4.2).

> 📒 **Practice.** Workbook, chapter 7: application 7.2 (building the liability of a life portfolio), exercise 7.3.

### 7.1.4 The duration gap and immunization

Suppose the mutual insurer invests its assets in bonds. How long must the bond portfolio be for the surplus not to move when rates move?

For a parallel shift $\Delta y$ of the curve, $\Delta A\approx-D_A\,A\,\Delta y$ and $\Delta L\approx-D_L\,L\,\Delta y$, so
$$\Delta S=\Delta A-\Delta L\approx-\big(D_A\,A-D_L\,L\big)\,\Delta y .$$
The quantity $D_A\,A-D_L\,L$ is the **dollar duration gap** (the sensitivity of the surplus to the level of rates). To cancel it, we need
$$D_A=D_L\times\frac{L}{A}.$$

> ⚠️ **The trap of naive matching.** Many beginners make **the durations** equal ($D_A=D_L$) and believe the risk is gone. It is gone only if $A=L$. When the asset is worth 10% more than the liability, the same duration gives the asset a **dollar** sensitivity that is 10% larger. We need $D_A=D_L\times L/A$, here 14.71 years instead of 16.18.

To see this, let us compare four portfolios of zero-coupon bonds, all of value $A_0$: (a) a portfolio of maturity 5 years; (b) a portfolio of maturities 10 and 20 years with the same duration as the liability (**naive** matching); (c) the same one, with duration $D_L\times L/A$ (**dollar** matching); and (d) a **barbell** of maturities 5 and 30 years, with the same duration as (c). The table gives the change in the surplus, in millions of dollars, after a parallel shift $\Delta y$ of the rates, with **full revaluation** (every cash flow is discounted again).

```text
       (a) 5 years  (b) naive  (c) dollar  (d) barbell
-3 pt       -261.9      -12.8       -48.3         -1.2
-1 pt        -59.5        5.1        -3.6          0.0
+1 pt         41.9       -8.9        -2.5          0.1
+3 pt         91.4      -29.9       -15.6          0.8
```


Reading the table. Portfolio (a), too short, **loses** \$262M of surplus if rates fall by 3 points: it is not sensitive enough to keep up with the liability, which swells. **Naive** matching (b) does better, but it leaves a first-order exposure: the same duration on an asset larger than the liability creates a sensitivity **to rising rates** (−\$8.9M for +1 point, +\$5.1M for −1 point). **Dollar** matching (c) reduces this residue, but what is left is **negative in both directions** (−\$48.3M at −3 points, −\$15.6M at +3 points): this is a lack of **convexity**. Only the **barbell** (d) is almost insensitive in both directions (−\$1.2M at −3 points, +\$0.8M at +3 points).


![Change in the surplus (in millions of dollars) after a parallel shift of the yield curve, for four ways of investing the asset. The 5-year portfolio follows badly; naive matching is not enough; dollar matching leaves a lack of convexity (negative in both directions); the barbell, more convex than the liability, stays close to zero.](figures/ch07-surplus-shocks.png)

> 📐 **Redington's conditions (1952).** A balance sheet is **immunized** against small parallel shifts of the rates if: (i) the present value of the asset equals that of the liability (or exceeds it), (ii) the **dollar sensitivities** are equal ($D_A\,A=D_L\,L$), and (iii) the **dollar convexity of the asset exceeds that of the liability** ($C_A\,A\ge C_L\,L$). Indeed, to second order,
> $$\Delta S\approx-\big(D_AA-D_LL\big)\Delta y+\tfrac12\big(C_AA-C_LL\big)\Delta y^2 ,$$
> and under (ii) the first term vanishes; under (iii), the second is positive: the surplus **can only increase**, whatever the direction of the (small) shock. Here, the convexity of the liability is 408, relative to $L$. On the same base, that of the asset is $C_A\,A/L$: 280 for portfolio (c), concentrated on maturities 10 and 20 years, which violates (iii); 411 for the barbell (d), at maturities 5 and 30 years, which satisfies it. **The maturities of the asset must bracket those of the liability.**

This condition is **local** and **parallel**: Redington's immunization is the seat belt, not the parachute.

> ✅ **Key takeaways.** (1) The sensitivity of the surplus is $D_A\,A-D_L\,L$: making the durations equal is not enough if $A\neq L$. (2) To avoid the risk of losses in both directions, the asset must be **more convex** than the liability (barbell). (3) This protects only against **parallel** shifts of the curve, which the next subsections put to the test.

> 📒 **Practice.** Workbook, chapter 7: application 7.3 (matching the asset to the liability), exercises 7.4 and 7.5.

### 7.1.5 When the curve does not shift in parallel

A real curve **shifts** (level), **tilts** (gap between short and long rates) and **bends** (curvature). To measure the exposure to each part of the curve, we calculate **key rate durations**: we move a single node of the curve by 1 basis point (0.01%), interpolate, and read the change in value. For our liability, a rise of 1 basis point at each node gives:

```text
Change in the liability for +1 basis point at that node alone ($ thousand):
1      -2
2      -4
3      -9
5     -19
7     -32
10   -111
20   -196
30   -373
```


The liability is exposed above all to the **30-year** node (\$373,000 for one basis point): since the curve is extended flat beyond 30 years, this node alone carries all the cash flows beyond 30 years, and a share of those that fall between 20 and 30 years. Next come the 20-year node (\$196,000) and the 10-year node (\$111,000). The sum of the nodes (\$744,000) gives back the sensitivity to a parallel shift of the whole curve (\$744,000 for one basis point), because the interpolation is linear. An asset that is "dollar matched" on overall duration can therefore be **badly matched node by node**.

Let us test this on portfolio (c), with three shocks of comparable size: parallel (+1 point), **steepening** (short rates −0.5 points, long rates +1 point from ten years on) and **flattening** (short rates +1 point, long rates −0.5 points). We revalue everything.

```text
change in value ($ million)
                        liability  asset  surplus
parallel +1 pt              -65.9  -68.4     -2.5
steepening (-0.5 / +1)      -61.2  -68.4     -7.2
flattening (+1 / -0.5)       34.7   38.9      4.2
```


The parallel shock costs \$2.5M (the lack of convexity seen above). The steepening costs \$7.2M, about three times more: the asset, invested at 10 and 20 years, loses as much as under the parallel shock, but the liability falls less, because its near cash flows gain value when short rates fall. The flattening brings in \$4.2M. **Overall duration says nothing about the way the curve changes shape**: this is why regulators and managers test several curve scenarios (section 3.2).

> 📒 **Practice.** Workbook, chapter 7: application 7.4 (curve shocks and key rate durations), exercise 7.12.

### 7.1.6 The bank: the repricing schedule

A retail bank cares first about its **net interest income** (NII) over the coming year. The tool for this is a **repricing gap** table: we sort the rate-sensitive assets and liabilities by the date on which their rate will be reset, then calculate the gap (asset − liability) in each time band.

**An example by hand** (amounts in millions of dollars):

| Repricing band | Assets | Liabilities | Gap | Share of the year left after repricing |
|---|---|---|---|---|
| under 3 months | 200 | 430 | −230 | 0.875 |
| 3 to 12 months | 150 | 250 | −100 | 0.375 |
| 1 to 5 years | 400 | 170 | +230 | 0 |
| over 5 years | 250 | 100 | +150 | 0 |
| **Total rate-sensitive** | 1,000 | 950 | +50 | |

(The remaining \$50M is the bank's own capital, which bears no interest rate.) A **parallel** rise of 1 point in rates changes the year's income by
$$\Delta\text{NII}\approx\sum_i \text{gap}_i\times\text{share}_i\times\Delta y=\big(-230\times0.875-100\times0.375\big)\times0.01=-2.39$$
million dollars, since only the bands that reprice **before the end of the year** benefit (or suffer) from the new rate, and only for the part of the year that is left. This bank, which funds long fixed-rate loans with deposits that reprice quickly, **loses** when rates rise and gains when they fall: exactly the opposite of the insurer in the previous section.


> ⚠️ **What the repricing table does not see.** Demand deposits have no contractual maturity: their behavior (stability, rate paid) is a **model**; customers repay their loans early when rates fall; a rise in rates is not always passed on in full to lending rates. Banks complete the table with a simulation of net interest income and with the economic value of equity, calculated as in 7.1.4 with the durations of the asset and the liability.

> 📒 **Practice.** Workbook, chapter 7: exercise 7.12 (a bank's repricing schedule).

### 7.1.7 Replaying the history of interest rates

One concrete way to feel the risk is to **replay** the 120 months of curves in `yield_curve.csv` on the toy balance sheet: each month, we revalue the same liability schedule and the same zero-coupon portfolios on that month's curve (we ignore the passing of time and any purchases or sales: this is a test of **static sensitivity** to past curves).


![Left: 5-year and 20-year rates over the 120 simulated months; the orange zone is the rate-hike cycle (months 60 to 90). Right: surplus, as a percentage of the initial liability, of four asset portfolios revalued on each curve. The short portfolio gains during the rise (the liability loses more than the asset); the matched portfolios stay much closer to 10%.](figures/ch07-rate-replay.png)

The value of the liability ranges from **\$325M** (month 85, the peak of the rate-hike cycle) to **\$484M** (month 27): a swing of more than 30% for a portfolio whose benefits do not change by a single dollar. The surplus of the 5-year portfolio fluctuates with a standard deviation of 6.1 points of liability, from 7% to 28%; naive matching brings the standard deviation down to 1.5 points, dollar matching to 0.6 points.

One lesson, which section 7.3 will put into numbers: **the risk of this portfolio is a fall in rates, not a rise**. Just read the chart: the short portfolio gets richer when rates go up, but sees its surplus drop from 27% of the liability in month 90 to 10% in month 120, when rates come back down. An insurer whose liability is longer than its asset is never protected: it is making a **bet** on the direction of rates.

> ✅ **Key takeaways.** (1) A schedule is summed up by its present value, its duration (slope) and its convexity (curvature). (2) The surplus moves with $D_A\,A-D_L\,L$: the duration gap is measured **in dollars**. (3) The dollar convexity of the asset must exceed that of the liability. (4) A curve that changes shape (slope, curvature) calls for key rate durations and **full revaluations**. (5) The risk of a long liability is a **fall** in rates.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.4 and exercises 7.1 to 7.5 and 7.12.


## 7.2 Portfolio theory

The previous section took the **liability** as given. This one deals with the **asset** alone: we have capital and a few asset classes with uncertain returns; how should we split it? In 1952 Harry Markowitz proposed an answer that rests on one idea: **the risk of a portfolio is not the average of the risks of its components**, because the components do not all move together.


### 7.2.1 Return and risk of a portfolio

Take $n$ assets with random returns $r_1,\dots,r_n$, expected returns $\mu=(\mu_1,\dots,\mu_n)$ and covariance matrix $\Sigma$ (with general term $\sigma_{ij}=\rho_{ij}\sigma_i\sigma_j$). A portfolio is a vector of weights $w=(w_1,\dots,w_n)$ that add up to 1. Its return has mean and variance
$$\mu_p=w^\top\mu,\qquad \sigma_p^2=w^\top\Sigma\,w=\sum_{i,j}w_iw_j\sigma_{ij}.$$
The mean is the average of the means: nothing surprising. The variance, however, contains the **covariances**: this is the key to diversification.

**Two assets, by hand.** A risky asset ("equities": $\mu_1=6\%$, $\sigma_1=20\%$) and a safe asset ("bonds": $\mu_2=3\%$, $\sigma_2=5\%$), with correlation $\rho$. For a half-and-half portfolio, the expected return is 4.5% whatever $\rho$ is, and the variance is
$$\sigma_p^2=0.25\times0.04+0.25\times0.0025+2\times0.25\times\rho\times0.20\times0.05=0.010625+0.005\,\rho .$$

| Correlation $\rho$ | Variance | Standard deviation of the 50/50 portfolio |
|---|---|---|
| −0.5 | 0.008125 | 9.01% |
| 0.2 | 0.011625 | 10.78% |
| 1 | 0.015625 | 12.50% |

At $\rho=1$, the standard deviation is the average of the standard deviations (12.5% = 0.5 × 20% + 0.5 × 5%): no diversification at all. At $\rho<1$, it is **strictly lower**: we get the same expected return with less risk. This is the only "free lunch" in finance.


### 7.2.2 The efficient frontier with two assets

Let the weight $w$ of the risky asset vary between 0 and 1. The pairs $(\sigma_p,\mu_p)$ draw a curve: the **frontier**, which goes from the 100% safe portfolio ($w=0$) to the 100% risky portfolio ($w=1$). Its shape depends on $\rho$: a straight line if $\rho=1$, a curve that bends further and further as $\rho$ decreases.

> 📐 **The minimum-variance portfolio with two assets.** With weights $w$ and $1-w$,
> $$\sigma_p^2=w^2\sigma_1^2+(1-w)^2\sigma_2^2+2w(1-w)\rho\,\sigma_1\sigma_2 .$$
> We differentiate with respect to $w$ and set the result to zero:
> $$w^\star=\frac{\sigma_2^2-\rho\,\sigma_1\sigma_2}{\sigma_1^2+\sigma_2^2-2\rho\,\sigma_1\sigma_2}.$$
> The denominator is positive (it is the variance of $r_1-r_2$). The numerator is **negative** if $\rho>\sigma_2/\sigma_1$, in which case $w^\star<0$: without short sales, the smallest variance is then reached with 0% of the risky asset.

With our numbers, $\sigma_2/\sigma_1=0.25$. For $\rho=0.2$, $w^\star=0.0005/0.0385\approx0.013$: we hold almost nothing but the safe asset, with a few equities that **reduce** the risk (the smallest standard deviation, 4.99%, is below 5%). For $\rho=0.5$, the numerator is negative, and the minimum-variance portfolio is 100% bonds (5.0%).


![Frontier of two assets (equities: expected return 6%, standard deviation 20%; bonds: 3% and 5%) for three correlations. The lower the correlation, the more the curve bends to the left: for the same return, we take less risk.](figures/ch07-frontier-2assets.png)

### 7.2.3 Five assets: the frontier on our data

Let us move on to the five asset classes in `market_returns.csv`. The parameters $\mu$ and $\Sigma$ are **estimated** on the 4,000 days of history (mean daily returns × 252, covariances × 252): this is a first convention, and section 7.2.6 will show what it hides. The frontier is calculated by numerical optimization: for each target return, we look for the minimum-variance weights, adding up to 1, with **no short sales** (weights that are never negative).

```python
mu, S = T.annual_stats(rets)               # mean returns and covariance, annualized
w_min = T.min_variance(S)                  # minimum-variance portfolio
w_tan = T.tangency(mu, S, rf=0.015)        # portfolio with the highest Sharpe ratio (risk-free rate 1.5%)
```

The **Sharpe ratio** of a portfolio is $(\mu_p-r_f)/\sigma_p$: the return in excess of the risk-free rate, per unit of risk. The **tangency portfolio** is the one that maximizes it; we find it by drawing, from the point $(0,r_f)$, the steepest line that touches the frontier.

```text
             return (%)  volatility (%)  min. variance weights (%)  tangency weights (%)
equities_A          5.6            18.7                        1.9                   3.8
equities_B          4.3            22.8                        1.2                   0.0
bonds               4.0             4.4                       88.8                  84.0
real_estate         5.7            13.2                        6.2                  12.2
commodities        -2.9            22.0                        1.9                   0.0

minimum-variance portfolio: 4.09 % volatility, 4.03 % return
tangency portfolio        : 4.19 % volatility, 4.29 % return
```


Three observations. **(1)** The minimum-variance portfolio is almost entirely in bonds (89%): they are by far the least volatile asset. **(2)** So is the tangency portfolio (84% bonds, 12% real estate): on this history, the Sharpe ratio of bonds (0.58) crushes that of equities (0.22 for index A). **(3)** The equally weighted portfolio (20% in each class) has a volatility of 11.7% for a return of 3.4%, a Sharpe ratio of 0.16: optimization gains a lot, **on the history**. Section 7.2.6 asks whether this gain survives in the future.


![Five asset classes from `market_returns.csv`: the assets taken alone (dots), 3,000 random portfolios (gray cloud), the efficient frontier without short sales (blue curve), the minimum-variance portfolio and the tangency portfolio, with the line that starts from the risk-free rate (1.5%). Commodities, with a negative mean return on this history, are dominated.](figures/ch07-frontier-5assets.png)

### 7.2.4 Risk contributions

Knowing that a portfolio has a volatility of 10% does not tell us **who** produces it. Since $\sigma_p(w)$ is **homogeneous of degree 1** (multiplying all the weights by $\lambda$ multiplies $\sigma_p$ by $\lambda$), Euler's theorem gives
$$\sigma_p=\sum_i w_i\frac{\partial\sigma_p}{\partial w_i},\qquad \frac{\partial\sigma_p}{\partial w_i}=\frac{(\Sigma w)_i}{\sigma_p}.$$
The **risk contribution** of asset $i$ is therefore $\mathrm{RC}_i=w_i(\Sigma w)_i/\sigma_p$, and the contributions **add up** exactly to the volatility of the portfolio. An asset can be 20% of the capital and 70% of the risk.

**Risk parity** looks for the weights that make the contributions equal: $\mathrm{RC}_i=\sigma_p/n$ for every $i$. There is no closed formula in general; we solve it numerically.

```text
share of each asset in the risk (%), then volatility of the portfolio (%)
             equal weights  min. variance  risk parity
equities_A              26              2           20
equities_B              33              1           20
bonds                    0             89           20
real_estate             16              6           20
commodities             25              2           20
volatility            11.7            4.1          5.8
```


In the equally weighted portfolio, the two equity indices, which are 40% of the capital, produce 59% of the risk; bonds, 20% of the capital, produce 0.1% of it. To reach risk parity we have to put 62% of the capital in bonds, which gives a volatility of 5.8% and a return of 3.8% on the history.

> 💡 **Intuition.** Splitting **capital** equally is not splitting **risk** equally. The risk contribution is the right accounting for saying "where the next bad news will come from".

### 7.2.5 The idea of the CAPM

If **all** investors reasoned like Markowitz with the same expectations, they would all hold the same risky portfolio (the tangency portfolio), and this portfolio would be the **market** itself. The **capital asset pricing model** (CAPM, Sharpe 1964) draws a consequence: the expected return of an asset depends only on its **beta**, its sensitivity to the market,
$$\mu_i-r_f=\beta_i\,(\mu_m-r_f),\qquad \beta_i=\frac{\operatorname{cov}(r_i,r_m)}{\operatorname{var}(r_m)}.$$
The **specific** risk of an asset (the part that is not linked to the market) can be diversified away and earns no reward.

To see beta at work, let us take as the "market" the average of the two equity indices:

```text
             beta  observed return (%)  CAPM return (%)
equities_A   0.88                 5.63             4.57
equities_B   1.12                 4.34             5.40
bonds       -0.02                 4.02             1.44
real_estate  0.40                 5.71             2.91
commodities  0.41                -2.89             2.92
```


The beta of bonds is −0.02 (almost independent of equities), that of real estate 0.40, that of commodities 0.41. For real estate, the CAPM predicts a return of 2.9%; the history gives 5.7%. **The gap is not an error of the model: it is a property of the data**, whose expected returns were programmed without any reference to the CAPM. In reality, gaps are observed (the "alphas") and we never know whether they are estimation noise or information: see the next section.

> ⚠️ **Limits.** The CAPM assumes identical investors, an observable market (the "true" market portfolio contains every asset, including unlisted ones), a single horizon and returns described by their mean and variance. It remains useful as a **language** (beta, systematic risk, specific risk) far more than as a forecast.

### 7.2.6 Estimation, the weak link

Markowitz optimization is an **error amplifier**: it overweights the assets whose estimated parameters happen to be flattering, and underweights those whose estimates happen to be unfavorable. And we estimate $\mu$ and $\Sigma$ with little data.

**Expected returns are very poorly known.** The standard deviation of the mean of an annual return observed over $T$ years is $\sigma/\sqrt T$. With $T=15.9$ years, for equity index A (volatility 19%), this gives ±4.7 points: the observed mean (5.6%) is compatible, within two standard errors, with expected returns ranging from −4% to 15%. The table compares the observed means with the **programmed truth** (expected daily returns of 4, 4, 1, 2, and 1 per ten thousand, that is, about 10.1%, 10.1%, 2.5%, 5.0%, and 2.5% a year):

```text
             observed (%)  true (%)  standard error (pts)  gap in standard errors
equities_A            5.6      10.1                   4.7                    -0.9
equities_B            4.3      10.1                   5.7                    -1.0
bonds                 4.0       2.5                   1.1                     1.4
real_estate           5.7       5.0                   3.3                     0.2
commodities          -2.9       2.5                   5.5                    -1.0
```


No gap is "abnormal" (the largest is 1.4 standard errors), and yet the estimate puts commodities at −2.9% when their true expected return is 2.5%, and ranks real estate (5.7%) ahead of equity index B when the true expected return of real estate (5.0%) is half that of equities (10.1%). **The optimizer is therefore leaning on noise.**

**Optimal weights jump from one window to the next.** We cut the history into one-year windows (250 days), calculate the minimum-variance portfolio and the tangency portfolio on each, then look at how stable the weights are:


![Weights of the five assets in the minimum-variance portfolio (left) and the tangency portfolio (right), recalculated on each of the successive one-year windows (one dot per window). Minimum variance, which uses only the covariances, is stable; the tangency portfolio, which also uses the mean returns, changes face from one year to the next.](figures/ch07-instability.png)

Over 14 windows, the weight of bonds in the minimum-variance portfolio stays between 70% and 94%; in the tangency portfolio it ranges from 0% to 100%, with up to 59% in equities in some years. Turnover (the sum of the absolute changes in the weights from one window to the next, 2 at most) averages 0.19 for minimum variance and 1.07 for the tangency portfolio. **Minimum variance depends only on $\Sigma$, which is well estimated; the tangency portfolio depends on $\mu$, which is not.**

**Shrinking the covariance.** When the number of assets $n$ gets close to the number of observations $T$, the sample covariance becomes unstable (it has $n(n+1)/2$ parameters). The classic remedy of **Ledoit and Wolf** is to **shrink** it toward a simple target (a multiple of the identity matrix):
$$\Sigma^\star=(1-\delta)\,S+\delta\,m\,I,$$
where $S$ is the sample covariance, $m$ the average variance, and $\delta\in[0,1]$ is chosen by a formula that minimizes a quadratic risk. Let us test it twice, judging the minimum-variance portfolios on data they have not seen:

```text
the chapter's 5 assets, estimated on 250 days, tested on the next 250 (annual volatility, %)
sample                   4.03
shrunk (Ledoit–Wolf)     4.33
equal weights           11.07

60 simulated assets, estimated on 120 days, TRUE volatility (%)
sample                   1.03
shrunk (Ledoit–Wolf)     0.90
equal weights           10.28
true optimum             0.73
```


With **the chapter's 5 assets and 250 days**, shrinkage **does not help**: the sample covariance is already well estimated, and shrinking toward a multiple of the identity raises the estimated variance of the least volatile assets. The average weight of bonds goes from 86% to 77%, which makes the portfolio riskier. With **60 simulated assets and 120 days**, it helps clearly: the true volatility of the portfolio built on the shrunk covariance is 0.90%, against 1.03% with the sample covariance; the smallest possible, with the true covariance, is 0.73%. As for equal weights (10.3%), they are ten times riskier: optimizing nothing is not a solution either.

> ✅ **Key takeaways.** (1) A minimum-variance portfolio depends only on $\Sigma$; a tangency portfolio depends on $\mu$, which is very poorly known. (2) The "optimal" weights of a history are a **result with uncertainty**, not a truth. (3) Shrinking the covariance is useful when $n$ gets close to $T$, useless (or even harmful) when $n$ is small. (4) We **constrain** the weights (bounds, no short sales) and **diversify the methods**, so that the portfolio does not depend on one fragile estimate.

### 7.2.7 Diversification in times of stress

Diversification depends on **correlations**, and these are not constant. In `market_truth.csv`, each day is labeled "calm" or "stress"; **in reality nobody knows this label**, but it lets us measure what we would have seen if we had known it.

```text
                               calm  stress
days                           3718     282
volatility of equities A (%)     16      38
correlation A–B                0.57    0.89
correlation A–real estate      0.43    0.87
volatility, equal weights (%)   9.5    27.1
volatility, min. variance (%)   3.6     7.9
```


On stress days (7% of the days), volatility more than doubles (index A: 16% in calm times, 38% under stress), and the correlations among equities and real estate **soar** (A–B from 0.57 to 0.89). Assets that diversified one another yesterday fall together today. The minimum-variance portfolio, whose "average" volatility is 4.1%, has a volatility of 3.6% in calm times and 7.9% under stress; the equally weighted portfolio goes from 9.5% to 27.1%.


![Correlation matrices of the five assets on "calm" days (left) and on "stress" days (right). Under stress, the correlations between the two equity indices and real estate approach 0.9; bonds remain independent.](figures/ch07-correlations-regimes.png)

Another way to see the same thing is the **tails** of the returns. The daily return of a portfolio is not Gaussian. The excess kurtosis (0 for a normal distribution) of index A is 19, that of the minimum-variance portfolio 7: extremes are much more frequent than the normal distribution says. For the minimum-variance portfolio, the daily loss exceeded one day in a hundred is 0.71% on the history, but 0.58% if we assume Gaussian returns with the same mean and variance: the normal distribution **underestimates** the loss by about 18%. Risk measures (VaR and expected shortfall, section 3.1) depend on this choice.


> ⚠️ **Pitfall: the average correlation lies.** A correlation matrix estimated on the whole history mixes calm days and stress days: it predicts a risk (4.1%) that belongs to neither of the two regimes, and that **underestimates** the risk just when we need it most. The remedies (regime models, stress correlations, **scenarios**) are the subject of chapter 3 (section 3.2, stress tests).

> ✅ **Key takeaways.** (1) The risk of a portfolio depends on covariances, not only on volatilities. (2) The efficient frontier is a **tool for thinking**, whose inputs ($\mu$, $\Sigma$) are estimated with error. (3) Correlations rise under stress: diversification is at its most fragile when it is most useful. (4) A portfolio is also judged on its tails.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 to 7.7 and exercises 7.6 to 7.10.


## 7.3 From the efficient frontier to asset-liability management

The two previous sections ignored each other: the first treated the asset as a way to **match** a liability, the second chose assets **without a liability**. An insurance manager has to do both at once: the criterion is not the risk of the asset, it is the risk of the **surplus**. This section goes back to portfolio theory with the right object, then measures the risk of the surplus with a VaR and an expected shortfall, and finally simulates it over ten years.


### 7.3.1 The surplus as the object to optimize

Over one year, the change in the surplus of an allocation $w$ is
$$\Delta S=\underbrace{A_0\,w^\top r}_{\text{gain on the asset}}-\underbrace{\Delta L}_{\text{change in the liability (and benefits)}},$$
where $r$ is the vector of the returns of the instruments. Its variance splits into three terms:
$$\operatorname{Var}(\Delta S)=A_0^2\,w^\top\Sigma_r\,w\;-\;2A_0\,w^\top\operatorname{Cov}(r,\Delta L)\;+\;\operatorname{Var}(\Delta L).$$
The first term is the risk of the asset alone (Markowitz's). The second is the **hedging term**: it rewards assets that move **like the liability**. The third does not depend on $w$. Minimizing the risk of the surplus therefore means **regressing the liability on the assets**: the best portfolio is the one that **replicates** the liability, not the one that minimizes the variance of the asset.

> 💡 **Intuition.** For a family that has to pay a fixed rent in five years, the least risky investment is not the one that is most stable from year to year: it is the one that will be worth exactly the rent in five years. Risk is measured **relative to the debt**, not in absolute terms.

To check this, we draw 5,000 one-year scenarios (yield curve and markets drawn from the history, see below), and for each scenario we calculate the dollar gain of six instruments (zero-coupon bonds of maturities 5, 10, 20, and 30 years, equities, real estate) and the change in the liability, **with full revaluation**. Let us compare two criteria:

- **Markowitz without a liability**: the minimum-variance portfolio of the **assets**;
- **replication**: the minimum-variance portfolio of the **surplus**.

```text
weights (%), then standard deviation of the annual change in the surplus ($ million)
                          min. variance of the asset  replication of the liability
5-year zero                                       99                            48
10-year zero                                       0                            14
20-year zero                                       0                             0
30-year zero                                       0                            38
equities                                           1                             0
real estate                                        1                             0
std. dev. of the surplus                        22.2                           0.4
```


The minimum-variance portfolio **of the asset** is almost entirely in the 5-year zero-coupon bond (99%), the least volatile asset; it leaves a surplus whose annual standard deviation is **\$22.2M**, or 72% of the risk of the liability itself (\$30.9M): it barely hedges it. The **replication** portfolio uses maturities of 5, 10, and 30 years (48%, 14%, and 38%) and no risky asset (0%); the standard deviation of the surplus falls to **\$0.4M**, about 53 times less. The best asset for this liability is not the least risky asset: it is the one that **looks like it**.


### 7.3.2 Optimizing under a risk constraint

No manager settles for replication alone: a replication portfolio earns little, and there are good reasons to take some risk to increase the expected gain. The problem becomes that of section 7.2, with the surplus in place of the portfolio:
$$\max_{w}\;\mathbb{E}[\Delta S]\quad\text{subject to}\quad \sum_j w_j=1,\; w_j\ge0,\;\;\sigma(\Delta S)\le\sigma_{\text{budget}}.$$
We sweep through the **risk budget** $\sigma_{\text{budget}}$ (the annual standard deviation of the surplus that management accepts) and read off the allocation that earns the most.

```text
allocation (%) and expected gain of the surplus by risk budget (annual standard deviation of the surplus)
                    $2M  $5M  $10M  $20M  $40M  $80M
5-year zero          56   49    39    19     0     0
10-year zero          0    0     0     0     0     0
20-year zero          0    0     0     0     0     0
30-year zero         42   45    50    59    54    12
equities              1    2     4     9    16    24
real estate           1    3     6    13    31    65
expected gain ($M)  1.7  2.5   3.7   6.2  10.6    16
```


Read from left to right, the table is a **risk dial**. At a standard deviation of \$2M, we are close to replication (expected gain of \$1.7M). At \$10M, the share of risky assets is 11%; at \$80M, it is 88%, for an expected gain of \$16M. **The expected gain grows much more slowly than the risk**: multiplying the risk by 40 (from \$2M to \$80M) multiplies the gain only by 9. And this gain is a **historical gain**: the expectations come from the same draws as the risk, with all the reservations of section 7.2.6.


![Surplus frontier: expected gain of the surplus (in millions of dollars) against its annual standard deviation, for the allocation with the largest gain at a given risk budget (curve), and for four reference allocations (dots). The four reference allocations are **below** the frontier: for the same risk, an optimized allocation earns more. "Markowitz, no liability" is the furthest away: it takes surplus risk for a negative expected gain.](figures/ch07-surplus-frontier.png)

> ⚠️ **Pitfall: a frontier that depends on the liability model.** Everything above assumes that the liability is known: fixed benefits, frozen mortality. If the benefits depend on interest rates (minimum rate guarantee, lapses), the liability contains **options** and the best asset changes. The result of an asset-liability optimization is never better than the liability model it rests on.

### 7.3.3 VaR and expected shortfall of the surplus

Management does not look at the standard deviation; it looks at **extreme losses**: how far would the surplus fall in a "1 in 200" year? The answers are the one-year 99.5% VaR (the quantile of the loss, which is the idea behind the capital requirement of the Solvency II regime, section 4.2) and the expected shortfall (the average loss in the tail, section 3.1). We calculate them on the one-year scenarios:

```text
change in the surplus over one year ($ million)
                         expected gain  std. dev.  VaR 99.5%  ES 99%  initial surplus / VaR
Market                             9.5       58.2      134.1   138.6                   0.34
Matched                            0.4          2        5.1     5.9                   8.94
Mixed                              3.7       18.2       40.8    42.1                   1.13
Optimized ($10M)                   3.7         10       18.5    19.1                   2.49
Markowitz, no liability           -0.8       22.2       62.6    66.6                   0.74
```


The same balance sheet, with the same initial surplus of \$46M, gives opposite diagnoses:

- with the "Market" allocation (45% equities, 15% real estate, 40% 5-year bonds), the 99.5% loss is **\$134M**, or 2.9 times the surplus: such an insurer **does not cover** its capital requirement in the sense of Solvency II, on this toy model (surplus / VaR = 0.34);
- with the "Matched" allocation, it is **\$5.1M** (surplus / VaR = 8.9);
- with the "Mixed" allocation (80% matched, 20% risky assets), it is \$41M (covered 1.1 times);
- the "Markowitz, no liability" portfolio, which minimizes the risk of the asset, has a 99.5% loss of \$63M for a **negative** expected gain (−\$0.8M): it is 12 times riskier than the "Matched" allocation, even though it is the least risky **of the assets**.


At 99.5%, a VaR estimated on 5,000 draws rests on a **tail of 25 observations**: it is uncertain. There are two distinct sources of uncertainty: the **sampling error** (we could have drawn other scenarios from the same history), which shrinks when we draw more; and the **history error** (we have observed only 119 monthly changes in rates), which does not. We measure them by **resampling** (the *bootstrap*).

```text
99.5% VaR of the Mixed allocation: $40.8M
95% interval, sampling error alone       : [39.0, 42.3]
95% interval, history of rates resampled : [34.8, 46.8]
```


The sampling error alone gives a narrow interval (from \$39M to \$42M for an estimate of \$41M). But if we also resample the **history of rates**, the interval widens to between \$35M and \$47M: the second source of uncertainty dominates. And neither of these intervals measures the **model error** (rates and equities independent, fixed liability). At 99.5%, **never present a VaR without its uncertainty**.


![Distribution of the annual change in the surplus (5,000 scenarios) for three allocations. Dashed line: minus the 99.5% VaR; red line: minus the initial surplus, which any larger loss wipes out. Left ("Market"), the tail goes beyond the surplus; right ("Matched"), the distribution is narrow around zero.](figures/ch07-surplus-var.png)

> 📐 **Why the VaR of the surplus is not the VaR of the asset.** The VaR of the asset says how much we can lose on the investments. That of the surplus says how much we can lose **of our room for maneuver**: a rise in rates that costs the bond portfolio \$20M is not a risk if it lightens the liability by \$20M. Regulatory frameworks (chapter 4) reason on the surplus, not on the asset.

### 7.3.4 A ten-year simulation

One-year risk does not say what happens in the long run: the liability gets paid, rates drift, markets have cycles. So we simulate ten years: each year, the yield curve evolves (twelve monthly changes drawn from the history, with rates kept from going negative), the assets earn an annual return drawn from the history, the benefit of the year is paid out of the assets, and the remaining liability is **revalued** on the new curve. We follow the **funding ratio** $A_k/L_k$: it falls below 1 when the asset is no longer enough to cover the liability.

```text
         median A/L at 10 years  5th percentile  P(A/L < 1 at 10 years) %  P(A/L < 1 ever) %
Market                     1.38            0.65                      21.8               48.4
Matched                    1.14            1.07                       0.2                0.2
Mixed                      1.24            0.98                       6.6                 14
```


Results for an initial funding ratio of 1.10 ("ever" means at the end of at least one of the ten years):

- the "Market" allocation has the **best median** (1.38) and the worst tail: in 48% of the paths, the funding ratio falls below 1 at least once, and in 22% it is below 1 at ten years;
- the "Matched" allocation has a lower median (1.14) but **almost no risk** (P(A/L < 1 ever) = 0.2%);
- the "Mixed" allocation lies in between: median 1.24, a 14% probability of ever falling below 1.


![Funding ratio (asset / liability) over ten years, 2,000 simulated paths, for three allocations: median (line), interquartile range (dark band), and 5–95% interval (light band). The red line is the funding threshold of 1.](figures/ch07-alm-ten-years.png)

Finally, **the initial surplus is an insurance policy**. We rerun the simulation of the "Mixed" allocation with an initial surplus of 5%, 10%, and 20% of the liability:

```text
     P(A/L < 1 ever) %  median A/L at 10 years
5%                  34                    1.16
10%                 14                    1.24
20%                1.8                    1.41
```


The probability of ever falling below 1 drops from 34% (initial surplus of 5%) to 1.8% (20%): **capital is the last line of defense when asset-liability management has not covered everything**, which is the spirit of the capital requirements of chapter 4.

### 7.3.5 What the model cannot do

We must be as precise about the limits as about the results. The numbers in this section depend on assumptions that are **all open to challenge**:

- **Rates and equities are independent** in the data (they were simulated separately). In reality they are correlated, and this correlation can change sign from one period to another: it changes the VaR of the surplus, in one direction or the other.
- **The scenarios are drawn from a history of 10 years for rates and 16 years for markets.** Resampling creates no event that is not already in the history. The cycle of months 60 to 120 (a rise in rates, then a fall, of about 2 points each) is the largest movement in the dataset; a larger one surely exists (section 3.2).
- **The liability is fixed.** No lapses (which depend on rates), no rate guarantees, no improvement in longevity, no expenses. These ingredients put **options** into the liability, and make durations calculated on fixed cash flows wrong.
- **No credit risk and no credit spread**: the bonds are default-free zero-coupon bonds.
- **No transaction costs and no dynamic rebalancing**: the portfolios are rebalanced once a year, free of charge.
- **Expected returns are historical** and therefore noisy (section 7.2.6).
- **VaR is a convention**: a threshold at 99.5% over one year, with wide uncertainty intervals (section 7.3.3).

A real ALM model is calibrated on generated economic scenarios (correlated models of rates, equities, and inflation), validated independently (section 3.4) and reviewed every year. The aim of this chapter was not to provide one, but to make clear **why** they are built the way they are.

> ✅ **Key takeaways.** (1) The criterion is the risk of the **surplus**, not that of the asset: the minimum-variance portfolio of the asset can be a very bad one for the surplus. (2) The best asset for a liability is the one that **replicates** it; risk is then added like a dial, and the expected gain grows much more slowly than the risk. (3) The VaR and ES of the surplus measure the loss of room for maneuver; their estimate at 99.5% is uncertain. (4) Over ten years, the initial surplus and matching protect; the "Market" allocation has the best median and the worst tail. (5) All these conclusions depend on model assumptions (independence, fixed liability, short history) that must be written down and challenged.

> 📒 **Practice.** Workbook, chapter 7: application 7.8 and exercise 7.11.


## Chapter 7 summary

You can now:

- **read a balance sheet as two schedules**, tell the **economic value** ($A-L$) from current earnings, and explain why the main risk of a life insurer is a **fall** in rates and that of a retail bank a **rise**;
- **calculate by hand** the present value, the **duration** (Macaulay and modified) and the **convexity** of a schedule, prove that $\Delta P/P\approx-D_{\text{mod}}\,\Delta y+\frac12\,C\,\Delta y^2$, and know when the approximation stops being valid (large shocks, curve that changes shape);
- **build the liability of a life insurance portfolio** from a life table and a ratio of actual to expected deaths, discount it on a yield curve and read its duration (16.2 years);
- **match an asset to a liability** in dollars ($D_A\,A=D_L\,L$), see why equal durations alone are a trap when $A\neq L$, state and check **Redington's conditions**, and understand the role of a **barbell**;
- **measure the exposure to the shape of the curve** (key rate durations, steepening, flattening) and **replay** a history of rates on a balance sheet; **read a bank's repricing schedule**;
- **calculate the return and risk of a portfolio** (matrix formulas), draw the **efficient frontier** with two and then five assets, find the **minimum-variance** and **tangency** portfolios, and break the risk down into **Euler contributions**;
- **explain the CAPM** as a language (beta, systematic risk) and **doubt the estimates**: standard error of returns, instability of weights, shrinkage of the covariance (useful for large $n$, useless for small $n$);
- **show that diversification weakens under stress** (rising correlations, heavy tails);
- **optimize for the surplus rather than for the asset** (replication, surplus frontier), estimate its **VaR and expected shortfall** with their uncertainty, and **simulate** the funding ratio over ten years.

A few numbers to keep from this chapter (the mutual insurer's toy balance sheet, simulated data):

| Question | Measured result |
|---|---|
| Modified duration of the liability | 16.2 years (convexity 408) |
| Surplus after a 1 point move in rates, 5-year portfolio | +\$42M for +1 point; −\$59M for −1 point |
| Surplus after ±3 points, dollar-matched barbell | from −\$1.2M to +\$0.8M |
| Volatility of the minimum-variance portfolio (5 assets) | 4.1% on average, 3.6% in calm times, 7.9% under stress |
| Weight of bonds in the tangency portfolio, by year | from 0% to 100% |
| 99.5% VaR of the surplus: "Market" against "Matched" | \$134M against \$5.1M |
| Probability of ever falling below 1 (10 years): "Market" against "Matched" | 48% against 0.2% |

The common thread of the chapter fits in one sentence: **the risk of a financial institution is that of the gap between its promises and its investments, and it can only be managed by looking at both at once**. A portfolio that is "optimal" for the asset can be very bad for the surplus; a portfolio matched today no longer is when the curve changes shape; a frontier estimated on sixteen years must be read with its error bars. The risk measures of chapter 3, the capital requirements of chapter 4, the mortality of chapter 5 and the reinsurance of chapter 6 are the bricks of a single building: this chapter has shown its **blueprint**.

> ⚠️ **An honest reminder.** All the data in this chapter are simulated, rates and equities are independent by construction, the liability is a fixed schedule without options, and the scenarios are drawn from a short history. The results illustrate **mechanisms**; they do not calibrate any real portfolio and are not investment advice.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.8 (price and duration of a bond, liability of a life portfolio, matching, curve shocks, efficient frontier, risk contributions, estimation and shrinkage, surplus and simulation) and exercises 7.1 to 7.12.
