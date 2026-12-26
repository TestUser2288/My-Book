# Chapter 8: ➕ Design of Experiments

> "To consult the statistician after an experiment is finished is often merely to ask him to conduct a *post mortem* examination. He can perhaps say what the experiment died of."
> (R. A. Fisher)

> 🧭 **Supplementary chapter.** This chapter is **entirely optional**: the rest of the volume does not depend on it. It is for readers who do not just *analyze* data that already exist, but want to **produce** them: test a window display, a type of packaging, a price, a kiln setting. It extends the A/B test of volume I (section 3.4.5) to several factors at once, and it sheds light, by another route, on the question of causality discussed in chapter 7.

So far, the data fell from the sky: a customer file, a series of sales. But when we can **choose** what we measure, the way we measure it decides what we will be able to conclude. No amount of mathematics can rescue a badly designed experiment; a well-designed one can make do with very simple mathematics. That is the whole art of this chapter.

## The path through this chapter

- **8.1 The principles of a good design**: randomization, replication, blocking, and why changing **only one factor at a time** is a good idea that turns out to be bad.
- **8.2 Analysis of variance (ANOVA)**: compare several groups at once, prove the decomposition of the variance, check the assumptions, compare the groups two by two without cheating, use **blocks**, study **two factors** and their **interaction**, compute the **power**.
- **8.3 Factorial designs**: test $k$ factors simultaneously with $2^k$ runs, compute the effects **by hand**, spot the effects that matter on a half-normal plot.
- **8.4 Fractional designs and response surfaces**: do **fewer runs** by accepting that some effects will be confounded, then **search for the optimum** of a setting with a quadratic model; as an option, optimal designs.
- **8.5 Chapter summary.**

> 📒 **How to work with this chapter.** Every section follows the same thread: a small table **you can compute by hand**, the theory that explains it, then the results on simulated data. Do the hand calculation *before* reading the result: it is the best way to understand what the computer does. To practice, the **workbook** (chapter 8) contains the **guided applications**, with all the code (simulations, ANOVA, factorial designs, response surfaces), and the **solved exercises**. The book shows only what the reasoning needs; every number quoted is nevertheless computed by a program and reproducible.

> 📦 **The data of this chapter.** The data are **simulated** (fixed seeds, script `build/data_ch08.py`) and saved in `data/ch08-*.csv`. They tell the story of the owner's experiments: four window display layouts, three types of packaging, a "gift packaging × promotion × reminder channel" test ($2^3$ then $2^4$ designs), and a kiln setting for the shop's ceramics. Because they are simulated, **we know the truth**: at the end of each study, we will reveal it to see whether the method found it.


## 8.1 The principles of a good experimental design

> 💡 **Intuition.** An experiment is a **question put to nature**, and nature answers the question exactly as it was asked, even when it was asked badly. A design of experiments is the preparation of that question: *which* runs to make, *how many*, *in what order*, so that the answer is both **accurate** (unbiased) and **precise** (little noise).

### 8.1.1 The vocabulary

The owner wants to know which window display layout sells the most. Here are the words of the trade:

| Term | Meaning | In the example |
|---|---|---|
| **Factor** | a variable that we **choose** to vary | the layout of the window display |
| **Level** | a possible value of a factor | "Classic", "Color", "Theme", "Top product" |
| **Treatment** | a combination of levels (with a single factor: one level) | "Theme display" |
| **Experimental unit** | the object that receives a treatment, **independently** of the others | **one day** of opening |
| **Response** | what we measure | the day's sales (\$) |
| **Run** | one unit + one treatment + one measurement | "Tuesday the 3rd, Top product display: \$213" |
| **Design** | the list of runs, with their order | 12 days per layout, order drawn at random |

The subtlest point is the **experimental unit**: it is the smallest entity to which we can assign a treatment **without the treatment of one unit depending on that of another**. Here, we cannot change the display customer by customer: all the customers of a given day see the same display. The unit is therefore the day, not the customer. We will see in 8.1.3 what this confusion costs.

> 💡 **Experiment or observation?** In an **observational** study (the customers of the previous chapters), we note what happened: "Social" customers and "Shop" customers differ without anyone having decided it, and the differences we observe may come from something other than the channel. In an **experiment**, it is the experimenter who **assigns** the treatments. This assignment, and above all the way it is done, is what allows us to speak of a **cause** (see chapter 7 for the observational case).

### 8.1.2 First rule: randomize

Suppose the owner tests two displays, A and B, with no real effect: both work equally well. A is installed from **Monday to Thursday** and B from **Friday to Sunday**, for four weeks. But the shop sells more on those last three days (say \$60 more per day on average, whatever the layout). The owner will conclude that B is better: the **day of the week** is a **confounder**: it influences the response *and* is linked to the assignment of the treatments (chapter 7 gives the theory). Let us see the extent of the damage by simulation, comparing this assignment with one **drawn at random** (14 days for A, 14 for B), over 2,000 simulated experiments (the program is in the workbook, application 8.1).


The result: with the naive assignment, the difference B − A is **systematically** around \$60 (the bias), and the test "detects" an effect that does not exist in **100%** of the 2,000 simulated experiments. With the random assignment, the difference is **centered on zero** (−\$0.1 on average) and the test is wrong in 5.2% of cases, **just what its level $\alpha=5\%$ promises**.

> 📐 **Why it works.** When the labels are drawn at random, the weekend has the **same chance** of having received A or B. The "strong" days are therefore shared fairly between the two treatments *in expectation*: the confounder, even if it is **unknown** or **unmeasured**, stops being mixed up with the treatment. It is the only procedure that also protects against causes we did not think of recording. Moreover, it is the random draw itself that **justifies** the p-values: this is exactly the logic of the permutation test (volume I, section 3.7.4), where the labels are shuffled at random to build the distribution of the statistic under the hypothesis "no effect".

> ⚠️ **"At random" does not mean "any old way".** Alternating every other day, choosing the days that "seem suitable" or letting an employee decide are all **non-random** procedures: they may coincide with a hidden rhythm (for example if every other day is a delivery day). Use a pseudo-random generator (`rng.permutation`) and **write down the seed**.

### 8.1.3 Second rule: replicate

A single day per display tells us nothing: the difference between two days comes from the **noise** as much as from the treatment. **Replicating** the same treatment on several units allows two things: **estimating the noise** (the variability between units treated alike) and **reducing it** (the mean of $n$ units has variance $\sigma^2/n$, volume I, section 2.4).

> ⚠️ **Replication does not mean repeated measurement.** This is the most common mistake, and it is called **pseudoreplication**. If the owner surveys **40 customers** each day, these 40 answers from the same day share the same display **and** the same accidents of the day (weather, market day…): they are not 40 independent units, but **one** unit measured 40 times. Let us see what it costs. We simulate two displays **with no difference at all**, 5 days each, 40 customers per day, with a random effect specific to each day.


Although there is **no effect**, the first test cries victory in **57%** of the experiments, instead of the advertised 5%. It believes it is precise because it counts 400 customers, whereas the real precision is that of 10 days. The second test, less impressive at first sight, keeps its promise (5.1%). **Rule of thumb: the degrees of freedom of the error are counted in experimental units, not in measurements.**

### 8.1.4 Third rule: block

Replication reduces the noise, but some sources of variability are **known in advance**: weeks are not all alike (sales, holidays), and neither are batches of raw material. Rather than letting this variability inflate the noise, we **isolate** it: we divide the experiment into **blocks** of homogeneous conditions (for example one week per block) and, **within each block**, we test **all** the treatments, randomizing the order inside the block. The comparisons are then made within blocks, under equal conditions. In practice, instead of drawing the window layout at random for 48 days taken from eight weeks all mixed together, we test the **four layouts every week**, in a random order: the week, with its sales and its weather, becomes a common point of comparison and no longer a source of noise. Section 8.2.8 shows, with figures, what this changes.

> ✅ **Fisher's motto, in one line**: **block what you can, randomize what you cannot block, and replicate to measure the noise.**

### 8.1.5 Varying one factor at a time: a good idea that is not

Instinct says: "to find out what each factor does, let us change them one by one, keeping the others fixed". This method, called **OFAT** (*one factor at a time*), seems cautious. In fact it is **inefficient** and **blind to interactions**. Take an example small enough to be computed by hand. The owner is hesitating over two factors: the **packaging** (standard or gift) and the **price** (regular or a 10% promotion). Imagine that we know, without noise, the mean number of orders per week in each of the four situations:

| | regular price | promo −10% |
|---|---|---|
| **standard packaging** | 50 | 62 |
| **gift packaging** | 55 | 60 |

**The OFAT approach.** We start from the current situation (standard, regular price: 50). We change the packaging: 55, which is better (+5), so we adopt the gift packaging. Then, with the gift packaging, we change the price: 60, which is better (+5), so we adopt the promotion. Conclusion: "the best combination is *gift + promo*, 60 orders". But the real best is **standard + promo: 62**. The gift packaging, which helps at the regular price, **hurts** when there is a promotion (−2): we say that there is an **interaction** between the two factors. OFAT missed it, because it **never** tested "standard + promo".


The effects can be read directly from the table: the gift packaging brings **+5** at the regular price but **−2** under promotion; the promotion brings **+12** with standard packaging but only **+5** with gift packaging. **The effect of one factor depends on the level of the other.** We summarize this with the **main effect** of the gift packaging (the mean of its two effects: $1.5$), that of the promotion ($8.5$) and the **interaction** (half the difference between the two effects of the gift packaging: $-3.5$; these definitions are made precise in 8.3). Talking about "the effect of the gift packaging" on its own then no longer makes sense.

**OFAT is also less precise.** Suppose each run carries noise with standard deviation $\sigma$. With 4 runs, OFAT spends two on the starting situation (otherwise we measure no noise at all), then one run for each factor changed: the effect of A is estimated by $y_A-\bar y_0$, with variance $\sigma^2(1+\tfrac12)=1.5\sigma^2$. The **factorial** design uses the **same 4 runs** (the four cells of the table) and estimates the effect of A by

$$\tfrac12\left[(y_{\text{gift, regular}}+y_{\text{gift, promo}})-(y_{\text{std, regular}}+y_{\text{std, promo}})\right],$$

with variance $\tfrac14\cdot4\sigma^2=\sigma^2$. Each run is used **twice**: once for each factor. Let us check by simulation (100,000 experiments replayed, with $\sigma=4$).


Two lessons. First, for the same number of runs, the factorial design is more precise: the simulation recovers the variance $\sigma^2=16$ for the factorial and $1.5\sigma^2=24$ for OFAT. Second, the two methods do not estimate the same thing: OFAT measures the effect of the gift packaging **only at the regular price** (5), whereas the factorial measures its **average** effect over the two prices (1.5; the simulation gives 1.48) **and**, thanks to the interaction, knows that it is +5 in one case and −2 in the other. With more factors, the advantage of the factorial design is even clearer (section 8.3).

> ✅ **Key takeaways.**
> - An experiment is characterized by its **factors**, its **experimental units** and its **response**; the unit is whatever the treatment is actually assigned to.
> - **Randomizing** makes the treatment independent of the confounders, even unknown ones: without it, a "significant" difference may be nothing but an artifact.
> - **Replicate** to estimate and reduce the noise, but **do not confuse** replication (independent units) with repeated measurements (pseudoreplication).
> - **Block** to remove known sources of variability from the noise.
> - Changing **one factor at a time** is less precise and **blind to interactions**; **factorial** designs vary all the factors together.

> 📒 **Practice.** Workbook, chapter 8: application 8.1, exercise 8.1.


## 8.2 Analysis of variance (ANOVA)

> 💡 **Intuition.** To compare two groups, we used Student's t-test. To compare **four**, we could run all six pairwise tests, but that multiplies the risk of a false alarm (volume I, section 3.5.5). ANOVA asks a single overall question: **"do the group means differ more than chance alone would make them?"** And it answers by comparing **two sources of variability**: the variability **between** the groups (the treatment effect, if there is one) and the variability **within** the groups (the noise). If the first clearly exceeds the second, the groups are not interchangeable.

### 8.2.1 The problem: four window display layouts

The owner tested four window display layouts ("Classic", "Color", "Theme", "Top product"). Over 48 days of opening, the layout of each day was drawn at random (12 days per layout) and the day's sales were recorded. The experimental units are the days, as discussed in 8.1. Here are the mean sales per layout:


```text
              n   mean  std_dev
layout                         
Classic      12  196.2     38.1
Top product  12  215.4     28.3
Color        12  224.6     40.7
Theme        12  237.0     25.5

grand mean: 218.3
```

The means differ, but the standard deviations are of the same order as these differences: it is hard to judge by eye. Let us draw the data **before** computing anything at all (volume I, section 3.1).


![Daily sales by window display layout: each point is one day, the orange line is the group mean, the dashed line the grand mean.](figures/ch08-displays.png)

The clouds overlap a lot, but they are ordered: "Classic" is at the bottom, "Theme" at the top. Is the difference real, or due to the luck of how the days were allocated?

### 8.2.2 Decomposing the variability: an example with nine numbers

Let us start with a tiny example. Three layouts, three days each:

| | day 1 | day 2 | day 3 | mean |
|---|---|---|---|---|
| Classic | 190 | 200 | 210 | 200 |
| Color | 205 | 215 | 225 | 215 |
| Theme | 230 | 240 | 250 | 240 |

The mean of the nine values is $\bar y=(200+215+240)/3\approx 218.33$. There are two kinds of deviations:

- the deviation **between** groups: each group mean deviates from the grand mean ($-18.33$, $-3.33$, $+21.67$);
- the deviation **within** each group: each value deviates from the mean of *its own* group ($-10$, $0$, $+10$, in all three groups).

We measure each kind of deviation by a **sum of squares** (see volume I, section 3.1.4 for the variance):

$$SS_{\text{between}}=3\left[(-18.33)^2+(-3.33)^2+(21.67)^2\right]=2450,\qquad SS_{\text{within}}=3\times(100+0+100)=600.$$

And the **total** variability of the nine values, $\sum(y-\bar y)^2$, is $3050=2450+600$. This is no coincidence. With the degrees of freedom introduced in 8.2.3, the mean squares are $MS_B=2450/2=1225$ and $MS_W=600/6=100$, hence $F=12.25$ ($p=0.0076$).


> 📐 **Theorem (decomposition of the variance).** Let $y_{ij}$ be the $j$-th observation of group $i$ ($i=1,\dots,k$; $j=1,\dots,n_i$), $N=\sum n_i$, $\bar y_i$ the group mean and $\bar y$ the grand mean. Then
> $$\underbrace{\sum_{i,j}(y_{ij}-\bar y)^2}_{SS_T}=\underbrace{\sum_i n_i(\bar y_i-\bar y)^2}_{SS_B\ (\text{between})}+\underbrace{\sum_{i,j}(y_{ij}-\bar y_i)^2}_{SS_W\ (\text{within})}.$$
> *Proof.* Write $y_{ij}-\bar y=(y_{ij}-\bar y_i)+(\bar y_i-\bar y)$ and expand the square:
> $$\sum_{i,j}(y_{ij}-\bar y)^2=\sum_{i,j}(y_{ij}-\bar y_i)^2+\sum_{i,j}(\bar y_i-\bar y)^2+2\sum_{i}(\bar y_i-\bar y)\underbrace{\sum_{j}(y_{ij}-\bar y_i)}_{=\,0}.$$
> The cross term vanishes, because the deviations of a group from its own mean sum to zero. And $\sum_{i,j}(\bar y_i-\bar y)^2=\sum_i n_i(\bar y_i-\bar y)^2$ since the term does not depend on $j$. $\square$

The decomposition is exact, whatever the data: there is nothing statistical about it. Its **interpretation** is what is statistical. To turn it into a test, we need a model.

### 8.2.3 The model and the F test

The **one-factor model** assumes that

$$y_{ij}=\mu+\tau_i+\varepsilon_{ij},\qquad \varepsilon_{ij}\ \text{independent},\ \varepsilon_{ij}\sim\mathcal N(0,\sigma^2),\qquad \sum_i n_i\tau_i=0.$$

$\mu$ is the grand mean, $\tau_i$ the **effect** of level $i$ (how far its true mean is from $\mu$) and $\varepsilon_{ij}$ the noise. The null hypothesis "all the layouts are equally good" is written $H_0:\tau_1=\dots=\tau_k=0$.

We now compare the sums of squares **divided by their degrees of freedom**: $MS_B=SS_B/(k-1)$ and $MS_W=SS_W/(N-k)$ (the *mean squares*). Why these divisors?

> 📐 **What the mean squares are worth.**
> 1. **$MS_W$ always estimates $\sigma^2$**, effect or no effect. Indeed, in group $i$, $\sum_j(y_{ij}-\bar y_i)^2/\sigma^2\sim\chi^2_{n_i-1}$ (a classic result for Gaussian observations, which we accept without proof; we met the chi-squared distribution in volume I, section 3.4.6, in a different role); since the $k$ groups are independent, the sum $SS_W/\sigma^2$ follows a $\chi^2_{N-k}$ distribution, with expected value $N-k$. So $\mathbb E[MS_W]=\sigma^2$.
> 2. **$MS_B$ estimates $\sigma^2$ plus a term due to the effects**: a direct calculation gives
> $$\mathbb E[MS_B]=\sigma^2+\frac{\sum_i n_i\tau_i^2}{k-1}.$$
> Under $H_0$ (all the $\tau_i=0$), $\mathbb E[MS_B]=\sigma^2$ as well; otherwise $MS_B$ tends to be larger.
> 3. Under $H_0$, $SS_B/\sigma^2\sim\chi^2_{k-1}$ and **$SS_B$ is independent of $SS_W$** (Cochran's theorem: decomposing into orthogonal sums of squares gives independent $\chi^2$ variables).
>
> The ratio of two independent $\chi^2$ variables, each divided by its degrees of freedom, follows an **F distribution** (Fisher's distribution):
> $$F=\frac{MS_B}{MS_W}\ \underset{H_0}{\sim}\ \mathcal F(k-1,\;N-k).$$
> Under $H_0$, $F$ is around 1; if the effects exist, $F$ is pulled upward. We therefore reject $H_0$ when $F$ is **large** (a one-sided test, on the right).

Let us apply this to the owner's data. The hand calculation gives $SS_B=10{,}595$, $SS_W=50{,}168$ (total $60{,}763$), $MS_B=3{,}532$ and $MS_W=1{,}140$, so $F=3.10$ with 3 and 44 degrees of freedom, that is $p=0.036$. The `statsmodels` library gives the same analysis of variance table:


```python
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm

model = ols("sales ~ C(layout)", data=df).fit()
print(anova_lm(model).round(3))
```
<!--output-->
```text
             df     sum_sq   mean_sq      F  PR(>F)
C(layout)   3.0  10595.062  3531.687  3.097   0.036
Residual   44.0  50168.171  1140.186    NaN     NaN
```

The three calculations (by hand, `statsmodels` and `scipy`) agree. The test rejects the hypothesis "all the layouts are equally good" at the 5% level, though the evidence is not overwhelming: $p\approx0.036$ is close to the 5% threshold. We will come back to the power of this experiment in 8.2.10.

> ⚠️ **What ANOVA does not say.** A significant $F$ says that **at least one** layout differs from the others; it does not say **which**. For that, we need *corrected* pairwise comparisons (8.2.6).

### 8.2.4 ANOVA, Student's t-test and regression are the same tool

**With two groups**, ANOVA gives back Student's t-test with equal variances: $F=t^2$, with the same p-value. Between "Classic" and "Theme": $t=3.08$, $t^2=9.48=F$, and $p=0.0055$ in both cases.


**With $k$ groups**, it is a **linear regression** (chapter 1) on indicator variables: we take one group as the reference and code the others as $0/1$. The intercept is then the mean of the reference group, and each coefficient is the difference in means from that group. The overall $F$ test of the regression (section 1.2) *is* the ANOVA $F$ test, and the $R^2$ of the regression is $SS_B/SS_T$. Here: $F=3.097$ ($p=0.036$) and $R^2=SS_B/SS_T=0.174$.

```text
Intercept                   196.25
C(layout)[T.Color]           28.36
C(layout)[T.Theme]           40.72
C(layout)[T.Top product]     19.19
```


The intercept is the mean of the reference group (the first in alphabetical order, "Classic"), and the other coefficients are the differences from this group. ANOVA is therefore not a separate tool: it is a **special case of the linear model** in which the explanatory variables are categorical. This unified view will be valuable for factorial designs (8.3), where the "effects" will be coefficients, up to a factor of 2.

### 8.2.5 Checking the assumptions

The $F$ test assumes that the errors are **independent** (guaranteed by randomization and the right choice of unit, 8.1), **Gaussian** and of **equal variance** in all the groups. We check these assumptions on the **residuals** $e_{ij}=y_{ij}-\bar y_i$.


![Left: quantile-quantile plot of the ANOVA residuals, which roughly follow the line. Right: residuals against the group mean, with no visible structure and no spread that clearly changes from one group to another.](figures/ch08-anova-diagnostics.png)

The tests confirm the visual impression: Shapiro-Wilk gives $p=0.52$ for the normality of the residuals, Levene $p=0.28$ and Bartlett $p=0.37$ for equal variances, and the largest standard deviation is only 1.6 times the smallest. Nothing worrying: the quantile-quantile plot follows the line, and the spread of the residuals is comparable from group to group. If this were not the case:

- **unequal variances**: use **Welch's** ANOVA (which does not require equal variances);
- **strongly non-Gaussian residuals**: transform the response (logarithm for amounts, volume I, section 3.1.5) or use the **Kruskal-Wallis** test (volume I, section 3.7.3);
- **dependence** between units: this is a flaw in the **design**, and no correction after the fact can repair it.


The classic ANOVA and Welch's reach the same conclusion ($p=0.036$ and $p=0.039$). The Kruskal-Wallis test, which works on ranks, is a little less clear-cut ($p=0.072$): it lands just above the 5% threshold. There is no contradiction, but an **honest warning**: the evidence is **borderline**, and the conclusion "at least one layout differs" should not be presented as established beyond all doubt. This is the kind of nuance that a single p-value would make us forget.

### 8.2.6 Which groups differ? Multiple comparisons

With $k=4$ levels, there are $\binom42=6$ pairs. If we ran six tests at 5%, the probability of at least one false alarm would no longer be 5% but close to $1-0.95^6\approx26\%$ (volume I, section 3.5.5). We need a procedure that controls the **overall** risk (*familywise* error rate). Two classics:

- **Bonferroni**: reject if $p<\alpha/m$ ($m$ = number of comparisons). Simple but conservative.
- **Tukey's HSD** (*Honestly Significant Difference*), designed precisely to compare **all pairs of means**: two means differ if the gap between them exceeds
$$\text{HSD}=q_{1-\alpha;\,k,\,N-k}\sqrt{\frac{MS_W}{n}}\qquad(\text{groups of equal size } n),$$
where $q$ is the quantile of the **studentized range distribution** (the distribution of the largest gap between $k$ means, divided by the estimated standard error of one mean). The more groups we compare, the higher this threshold climbs. The `statsmodels` library directly provides the six comparisons, with simultaneous confidence intervals:


```text
 group1      group2  meandiff  p-adj   lower  upper  reject
Classic       Color    28.358  0.183  -8.448 65.165   False
Classic       Theme    40.725  0.025   3.918 77.532    True
Classic Top product    19.192  0.511 -17.615 55.998   False
  Color       Theme    12.367  0.806 -24.440 49.173   False
  Color Top product    -9.167  0.910 -45.973 27.640   False
  Theme Top product   -21.533  0.410 -58.340 15.273   False
```

The hand calculation (threshold $\text{HSD}=3.776\times\sqrt{1140/12}=36.8$ dollars) and the library give the same decisions. We also see the price of caution: with 6 comparisons, we need a gap of about \$37 to conclude, whereas an uncorrected test would be satisfied with about \$28 (two gaps, 28.4 and 40.7, would have cleared that bar). After correction, only one gap makes it: the largest, "Theme" versus "Classic" (gap of \$40.7, adjusted $p=0.025$, simultaneous confidence interval from \$3.9 to \$77.5: the effect is detected, but **very imprecisely**). With the Bonferroni correction (applied here to separate Student tests), we reach the same conclusion: only "Theme" versus "Classic" remains significant (raw $p=0.0055$, multiplied by 6: $0.033$).


> 💡 **A planned contrast, for a precise question.** If, **before** the experiment, the owner had asked "does the *Theme* layout do better than the average of the other three?", it would have been possible to test **a single** contrast,
> $$c=\bar y_{\text{theme}}-\tfrac13(\bar y_{\text{classic}}+\bar y_{\text{color}}+\bar y_{\text{top product}}),$$
> with a single test. A contrast is a linear combination of the means whose weights sum to 0; its estimated standard error is $\sqrt{MS_W\sum_i c_i^2/n_i}$, where the $c_i$ are the weights, and its statistic follows a Student distribution with $N-k$ degrees of freedom. Asking the question **beforehand** avoids having to correct for dozens of possible comparisons.


The theme beats the average of the other three by about \$25 ($p=0.032$, interval from \$2 to \$48). A **single** question asked in advance, hence **a single** test, with no correction: the conclusion is sharper than that of the six pairwise comparisons, but it is honest only because the question was chosen **before** seeing the data.


![Tukey simultaneous confidence intervals for the six differences in means; only the Theme - Classic difference lies entirely to the right of zero.](figures/ch08-tukey.png)

### 8.2.7 Effect size

A p-value says whether the effect is **detectable**, not whether it is **important** (volume I, section 3.5.3). For ANOVA, the usual measure is the share of variance explained by the factor:

$$\eta^2=\frac{SS_B}{SS_T}\quad(\text{the }R^2\text{ of the regression}),\qquad \omega^2=\frac{SS_B-(k-1)MS_W}{SS_T+MS_W},\qquad f=\sqrt{\frac{\eta^2}{1-\eta^2}}.$$

$\eta^2$ is **biased upward** in small samples; $\omega^2$ is a corrected version of it. Cohen's $f$ is the standard deviation of the group means divided by $\sigma$; its usual benchmarks are 0.10 (small), 0.25 (medium), 0.40 (large).


The layout therefore explains about 17% of the variance of daily sales ($\eta^2=0.174$), or 12% after correcting the bias ($\omega^2=0.116$): with $f=0.46$, a **large** effect by Cohen's benchmarks, but drowned in considerable noise (a day's sales vary a lot, whatever the layout). $\omega^2$ is the value to remember: $\eta^2$ always flatters a small sample a little. Keep the division of labor in mind: the **p-value** answers "is there an effect?", the **effect size** answers "is it large?", and it is the second that guides a decision (whether or not to change the window layout).

### 8.2.8 Blocks: removing known noise

The owner runs the experiment again, differently. Since weeks are known to differ a lot (sales, holidays, weather), the experiment is divided into **8 weeks** (the **blocks**), and each week **each of the four layouts is tested once**, in a random order. That makes 32 days. This is a **randomized complete block design**. (For transparency: these data are simulated with a fixed seed, 811, chosen after discarding two neighboring seeds whose samples were atypical; the generator itself is correct, since on average, over 400 seeds, it gives the expected residual mean square.)

The model adds a block effect:

$$y_{ij}=\mu+\tau_i+\beta_j+\varepsilon_{ij},\qquad i=1..k\ (\text{treatments}),\ j=1..b\ (\text{blocks}),$$

and the decomposition becomes $SS_T=SS_{\text{treat}}+SS_{\text{blocks}}+SS_E$, with $k-1$, $b-1$ and $(k-1)(b-1)$ degrees of freedom. The proof is the same as in 8.2.2, with three kinds of deviations instead of two. Let us check it on an example with nine numbers, three treatments and three weeks:


Here ($SS_{\text{blocks}}=602$, $SS_{\text{treat}}=44.7$ and $SS_E=3.3$, for a total of $650$, with $2$, $2$ and $4$ degrees of freedom), almost all the variability comes from the blocks (the weeks differ a lot); once the blocks are removed, the residual is tiny. Let us see what this changes on the real data of the block experiment:


```text
                    error mean square  F of the layout      p
ignoring the weeks           1714.541            1.542  0.225
with blocks                   173.640           15.228  0.000
```

It is the same measurement, the same 32 sales figures, and yet the conclusion changes completely. Without the blocks, the layout effect is drowned in the variability between weeks (which ends up in the residual): the test detects nothing ($F=1.54$, $p=0.225$). With the blocks, the variability between weeks is **isolated** in its own row: the error mean square collapses (from about 1,715 to 174), and the layout effect becomes highly significant ($F=15.2$). The numerator has not moved (same $SS_{\text{treat}}$): **only the noise has shrunk**. We quantify the gain with the **relative efficiency** of the block design: the factor by which we would have had to multiply the number of replicates of a design without blocks to get the same precision.


Here the relative efficiency is about **9**: a design without blocks would have needed roughly nine times as many days per layout (about $9\times8=72$ instead of 8, or on the order of 70 weeks at 4 test days per week) to reach the same precision. And Tukey's threshold is now only \$18 (against \$37 in the experiment without blocks): with the same four layouts, we can now distinguish gaps half as large. "Theme" beats "Classic" by \$43, "Color" by \$17, just under the threshold, and "Top product" by \$11.

> ⚠️ **Two precautions.**
> 1. Blocks are **chosen before** the experiment, because they are *known* to be a source of variability. We block on something that varies a lot (the week), not on just anything: every block costs the error some degrees of freedom.
> 2. The model assumes that **the treatment effect is the same in all blocks** (no treatment × block interaction, which in any case cannot be estimated with a single observation per cell). If the weeks reacted differently to the layouts, this assumption would be false. With only two treatments, the block design is exactly the **paired Student test**. When the blocks are a sample drawn from a larger population, we treat them as **random** effects (mixed models, section 1.7).

### 8.2.9 Two factors and their interaction

The owner now turns to the **packaging** (Kraft, Textile, Gift box) and the **channel** of the order (Website, Social). For each of the 6 combinations, 10 orders are observed (60 in total) and the **order value** in \$ is recorded. This gives a **$3\times2$ factorial design with replicates**.

The two-factor model with interaction is

$$y_{ijr}=\mu+\alpha_i+\beta_j+(\alpha\beta)_{ij}+\varepsilon_{ijr},$$

where $\alpha_i$ is the effect of packaging $i$, $\beta_j$ that of channel $j$, and $(\alpha\beta)_{ij}$ the **interaction**: what must be added to the sum of the two main effects to recover the mean of cell $(i,j)$. If there is no interaction, the effects **add up**; otherwise, the effect of the packaging depends on the channel. The sums of squares decompose as in 8.2.2: $SS_T=SS_A+SS_B+SS_{AB}+SS_E$.

```text
channel      Social  Website  row mean
packaging                             
Kraft          43.5     48.0      45.7
Textile        48.0     50.3      49.2
Gift box       69.8     60.3      65.0
column mean    53.8     52.9      53.3
```

Read the cell means: on the **Website**, going from Kraft to the Gift box brings in about \$12 more; on the **Social** channel, the gain is **twice as large** (about \$26). The effect of the packaging depends on the channel: this is an interaction. Let us plot it before testing it.


![Interaction plot: average order value by packaging, one line per channel. Both lines rise with the level of packaging, but the Social line rises more steeply, so they are not parallel.](figures/ch08-interaction.png)

> 💡 **Reading an interaction plot.** **Parallel** lines mean no interaction (the effects add up). Lines that **move apart** or **cross** signal an interaction. This plot is the first tool to look at with two factors.

The test:

```text
                           df    sum_sq   mean_sq       F  PR(>F)
C(packaging)              2.0  4248.196  2124.098  39.749   0.000
C(channel)                1.0    12.513    12.513   0.234   0.630
C(packaging):C(channel)   2.0   569.809   284.905   5.331   0.008
Residual                 54.0  2885.656    53.438     NaN     NaN
```


Read the table **from the bottom up**: test the **interaction** first. If it is significant, interpreting the main effects becomes **misleading**, because a main effect is an average over the other factor, which can hide effects of different signs or sizes. Here, the interaction is significant, and the packaging effect is very strong. The main effect of the **channel**, on the other hand, is almost zero: this does not mean that the channel has no importance (it changes the effect of the gift box), but that, **on average over the packagings**, the two channels balance out. This is the classic trap. When there is an interaction, we study the **simple effects**: the effect of one factor **at each level** of the other. Here, the packaging matters on both channels, but very differently: a Gift box − Kraft gain of \$12.3 on the Website ($F=7.1$, $p=0.003$) and of \$26.3 on Social ($F=42.1$, $p<0.0001$).


> ⚠️ **Unbalanced designs.** Here, each cell contains 10 observations (a **balanced** design): the sums of squares are unique and the factors "orthogonal". When the cell sizes differ, the decomposition depends on the order of the factors (type I, II or III sums of squares). In that case, prefer interpreting the **model coefficients** and running targeted tests to reading the ANOVA table mechanically. It is one more reason to **plan balanced designs**.

### 8.2.10 How many observations? The power of an ANOVA

Before the experiment, we should ask: *if the effect I am looking for really exists, will I have a good chance of seeing it?* This is the **power** (volume I, section 3.5.4). For ANOVA, under a given alternative hypothesis, the $F$ statistic follows a **noncentral** F distribution, with noncentrality parameter

$$\lambda=\frac{\sum_i n_i\tau_i^2}{\sigma^2}=N f^2,$$

where $f=\sqrt{\sum_i\tau_i^2/k}\,/\,\sigma$ is Cohen's effect (8.2.7), for groups of equal size. The power is $\mathbb P\left(F>F_{1-\alpha}\right)$ under this distribution.

Let us go back to the window display experiment **as it was planned**: true means of 200, 215, 240 and 205 dollars, standard deviation $\sigma=30$ dollars, 12 days per layout.


The **planned** power was about **83%**: the formula (noncentral F distribution), `statsmodels` and the simulation (5,000 experiments replayed) agree to within a few thousandths. With the effect the owner was hoping for, the experiment with 12 days per layout was therefore **well sized**. The observed $p=0.036$, close to the threshold, is no contradiction: the observed $F$ (3.10) is simply lower than the one expected on average with the hoped-for effect (about $1+\lambda/(k-1)\approx5.2$, with $\lambda=Nf^2\approx12.7$). This is ordinary sampling fluctuation, of the kind that happens about one time in five. And what if the real effect were only **half** what was hoped for?


Let us plot the power against the number of days, for several effect sizes:


With an effect half as large, the power of the same experiment falls to **27%**: more than two times out of three, it would miss the effect. To get back to 80%, we would need **43 days per layout**, or 172 days (nearly six months of opening): halving the effect multiplies the number of runs needed by about **four**, because the sample size varies as $1/f^2$. This is why we size an experiment on the **smallest effect worth detecting**.

![Power curves of the F test with 4 groups against the number of days per layout, for four effect sizes; the horizontal dashed line marks 80%, the vertical one 12 days.](figures/ch08-power.png)

> 💡 **The lesson.** Compute the power **before** launching the experiment, with the effect that you consider **useful** to detect (not the one you hope for). An undersized experiment is worse than useless: it produces unstable results, and when it "succeeds", it tends to **overestimate** the effect (a significant effect from a low-power experiment is, on average, exaggerated).

### 8.2.11 The same thing in R

Statisticians often use R for ANOVA. Here is the same calculation, on the same file, with `aov` and `TukeyHSD`. Redoing an analysis in a second piece of software is a good habit: two independently written programs that give the same numbers are a far more solid check than any amount of rereading. Compare with 8.2.3 and 8.2.6: we should find $F=3.097$ with $p=0.0363$ on 3 and 44 degrees of freedom and, for Tukey, a "Theme − Classic" difference of \$40.7 with an adjusted $p$ of 0.025 (the other comparisons remaining non-significant).

```r
d <- read.csv("data/ch08-displays.csv", fileEncoding = "UTF-8")
d$layout <- factor(d$layout)
fit <- aov(sales ~ layout, data = d)
print(summary(fit))
```
<!--output-->
```text
            Df Sum Sq Mean Sq F value Pr(>F)  
layout       3  10595    3532   3.097 0.0363 *
Residuals   44  50168    1140                 
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```


The analysis of variance table is identical, and `TukeyHSD` gives the same comparisons (up to rounding). Changing the tool does not change the mathematics.

### 8.2.12 What the data were hiding

Since the data are simulated, we know the truth (script `build/data_ch08.py`). For the window display, the true means were **200, 215, 240 and 205 dollars** for Classic, Color, Theme and Top product, with noise of \$30. The differences from "Classic" **observed** in the 48-day experiment (+28, +41 and +19 dollars for Color, Theme and Top product) are close, but not identical, to the ones that were programmed (+15, +40 and +5): the estimation error of a difference is about \$14 here (one standard error), and chance led us to **overestimate** the advantage of "Color" and "Top product". With 12 days per group, we can only hope for orders of magnitude. In the block experiment, the true effects were $0,\ 15,\ 40,\ 5$ dollars and the estimated differences are +17, +43 and +11 dollars, with an estimation error of about \$7, half as large: this is the gain in precision brought by the blocks. For the packaging, the interaction was programmed: the gift box adds \$10 on the Website but \$22 on Social.

> ✅ **Key takeaways.**
> - ANOVA **decomposes the variability**: $SS_T=SS_B+SS_W$, exactly; the test $F=MS_B/MS_W\sim\mathcal F(k-1,N-k)$ under $H_0$ compares the variability between groups with the variability within groups.
> - With two groups, $F=t^2$; with $k$ groups, ANOVA is a **regression on indicator variables** ($R^2=\eta^2$).
> - **Check the assumptions** on the residuals (normality, equal variances); alternatives: Welch, transformation, Kruskal-Wallis.
> - A significant $F$ does not say **which** groups differ: use **Tukey** (or Bonferroni), or a **planned contrast** set *before* the experiment.
> - **Effect size**: $\eta^2$, $\omega^2$, $f$; a p-value is not a measure of importance.
> - **Blocks** remove known noise: for the same number of runs, an effect can go from "invisible" to "very clear".
> - With **two factors**, look at the **interaction** first; if there is one, study the **simple effects**, not the main effects.
> - **Compute the power before** the experiment: an undersized experiment is not reliable.

> 📒 **Practice.** Workbook, chapter 8: applications 8.2 to 8.6, exercises 8.2 to 8.5 and 8.12.


## 8.3 Factorial designs

> 💡 **Intuition.** In 8.1, we saw that changing one factor at a time wastes runs and misses interactions. A **full factorial** design with $k$ factors, each at **two levels**, does the opposite: we test **all** $2^k$ combinations. Each run then serves to estimate **all** the effects at once (main effects and interactions alike), and each effect is measured on **all** the runs, by comparing "the high half" with "the low half". It is the most efficient design imaginable for a moderate number of factors.

### 8.3.1 The owner's experiment: three factors, eight combinations

The owner wants to boost the weekly orders of the online shop. Three levers are of interest, each at two levels:

| Factor | "−" level (−1) | "+" level (+1) |
|---|---|---|
| **A**: packaging | standard | gift |
| **B**: price | regular | 10% promotion |
| **C**: reminder | email | social media post |

There are $2^3=8$ combinations. Each combination is tested over **two weeks** (two **replicates**), drawn at random from the calendar: $16$ weeks in total. The response is the number of orders in the week.

> 💡 **The $-1/+1$ coding.** We code the "low" and "high" levels as $-1$ and $+1$ (rather than 0 and 1). This is more than a convention: this symmetric coding makes the columns of the design **orthogonal**, which simplifies all the calculations, as we are about to see.

Here is the design, with the table of signs of all the possible effects. The interaction columns are the **products** of the columns of the factors involved: if A and B are $-1$ and $+1$, the interaction AB is $-1\times(+1)=-1$.


| | I | A | B | C | AB | AC | BC | ABC |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| (1) | 1 | −1 | −1 | −1 | 1 | 1 | 1 | −1 |
| a | 1 | 1 | −1 | −1 | −1 | −1 | 1 | 1 |
| b | 1 | −1 | 1 | −1 | −1 | 1 | −1 | 1 |
| ab | 1 | 1 | 1 | −1 | 1 | −1 | −1 | −1 |
| c | 1 | −1 | −1 | 1 | 1 | −1 | −1 | 1 |
| ac | 1 | 1 | −1 | 1 | −1 | 1 | −1 | −1 |
| bc | 1 | −1 | 1 | 1 | −1 | −1 | 1 | −1 |
| abc | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

The eight rows are the eight combinations ("a" means A high, B and C low; "abc", all high; "(1)", all low). The product $S^\top S$ is $8\times$ the identity matrix: **the eight columns are orthogonal** (the dot product of two distinct columns is zero) and each has a norm of $\sqrt8$. This whole chapter rests on that property.

### 8.3.2 The effects, by hand

The data of the experiment (run order drawn at random, then sorted into standard order):


```text
replicate     1     2   mean
(1)        49.9  45.9  47.90
a          57.1  65.3  61.20
b          69.4  64.6  67.00
ab         68.4  56.9  62.65
c          45.8  51.5  48.65
ac         62.1  59.8  60.95
bc         70.1  64.4  67.25
abc        73.2  78.1  75.65
```

We define the **main effect** of a factor as the **mean difference in response** when this factor goes from its low level to its high level, **averaging over the levels of the other factors**. For example, the effect of A is the mean of the four combinations where A is high, minus the mean of the four where A is low:

$$\text{effect}(A)=\bar y_{A+}-\bar y_{A-}.$$

The **interaction** AB is half the difference between the effect of A when B is high and the effect of A when B is low; equivalently, it is the difference between the mean of the cells where AB $=+1$ and the mean of those where AB $=-1$. **The same rule applies to every column of the table of signs**: the effect of a column is the mean of the responses where it equals $+1$ minus the mean where it equals $-1$. With $\bar y_i$ the eight cell means and $s_i$ the sign in the column:

$$\text{effect}=\frac{1}{4}\sum_{i=1}^{8}s_i\,\bar y_i\qquad\left(\text{more generally }\frac{1}{2^{k-1}}\sum_i s_i\bar y_i\right).$$


```text
A       7.41
B      13.46
C       3.44
AB     -5.39
AC      2.94
BC      3.19
ABC     3.44

grand mean: 61.41
```

Read the result as a sentence: "going from standard to gift packaging changes the orders by $+7.4$ on average", and so on. The effect of the **price** (B) is the largest; the interaction AB is negative: the effect of the gift packaging is weaker under promotion, exactly as in the example of 8.1.5.

> 📐 **Yates's algorithm.** Before computers, all the effects were computed with a procedure of additions and subtractions that remains elegant. Write the means in standard order $(1),a,b,ab,c,ac,bc,abc$. At each step, the new column contains first the **sums** of neighboring pairs, then their **differences** (second minus first). After $k$ steps, we obtain the "contrasts" in the order $I,A,B,AB,C,AC,BC,ABC$; we only have to divide by $2^{k-1}$ to get the effects (and by $2^k$ for the mean).


```text
     means  step 1  step 2  contrast (step 3)  effect = contrast / 4
I    47.90  109.10  238.75             491.25                  61.41
A    61.20  129.65  252.50              29.65                   7.41
B    67.00  109.60    8.95              53.85                  13.46
AB   62.65  142.90   20.70             -21.55                  -5.39
C    48.65   13.30   20.55              13.75                   3.44
AC   60.95   -4.35   33.30              11.75                   2.94
BC   67.25   12.30  -17.65              12.75                   3.19
ABC  75.65    8.40   -3.90              13.75                   3.44
```


### 8.3.3 The link with regression, and the precision of the effects

These effects are, up to a factor of 2, the **coefficients of the regression** of the response on the columns of the table of signs (chapter 1). This is the key to **testing** them and **measuring their uncertainty**. Let us write the full model:

$$y=\beta_0+\beta_A x_A+\beta_B x_B+\beta_C x_C+\beta_{AB}x_Ax_B+\dots+\beta_{ABC}x_Ax_Bx_C+\varepsilon,\qquad x\in\{-1,+1\}.$$

> 📐 **Theorem (effects and coefficients).** In a full $2^k$ factorial design with $N$ runs in total, (i) $\widehat\beta_j=\dfrac1N\sum_i s_{ij}\,y_i$; (ii) the estimated effect is $\widehat{\text{effect}}_j=2\widehat\beta_j$; (iii) the estimators are **uncorrelated** and $\operatorname{Var}(\widehat\beta_j)=\sigma^2/N$, so
> $$\operatorname{Var}(\widehat{\text{effect}}_j)=\frac{4\sigma^2}{N},\qquad \text{standard error of an effect}=\frac{2\sigma}{\sqrt N}.$$
> *Proof.* Let $X$ be the $N\times 2^k$ matrix of the columns of the table of signs (repeated if there are several replicates). Its columns are orthogonal and each has a squared norm equal to $N$: $X^\top X=N\,I$. Least squares (chapter 1, section 1.1) gives $\widehat\beta=(X^\top X)^{-1}X^\top y=\frac1N X^\top y$, hence (i). For (ii): when $x_j$ goes from $-1$ to $+1$, the predicted response changes by $2\beta_j$ (the other terms cancel out on average thanks to orthogonality). Finally $\operatorname{Var}(\widehat\beta)=\sigma^2(X^\top X)^{-1}=\frac{\sigma^2}{N}I$: equal variances, zero covariances; and $\operatorname{Var}(2\widehat\beta_j)=4\sigma^2/N$. $\square$

Two remarkable consequences. **The precision is the same for all the effects** and depends only on the total number of runs $N$: every run serves every effect. And since the estimators are **uncorrelated**, removing one effect from the model does not change the estimates of the others. It remains to estimate $\sigma^2$: with **replicates**, we have the **pure error**, the variability between replicates of the same combination.

```python
import statsmodels.formula.api as smf

mod = smf.ols("orders ~ A * B * C", data=f3).fit()
res = pd.DataFrame({"effect": 2 * mod.params, "std error": 2 * mod.bse, "p": mod.pvalues}).drop("Intercept")
print(res.round(3))
```
<!--output-->
```text
       effect  std error      p
A       7.413       2.28  0.012
B      13.463       2.28  0.000
A:B    -5.388       2.28  0.046
C       3.437       2.28  0.170
A:C     2.937       2.28  0.234
B:C     3.188       2.28  0.200
A:B:C   3.438       2.28  0.170
```


The "effect" column gives back the effects computed by hand. The standard errors of the effects are **all identical**, as the theorem predicts, and equal about 2.3 orders (the pure error is $s^2=20.80$ with 8 degrees of freedom, so $s=4.56$, and $2s/\sqrt{16}=2.28$). Each effect has **1 degree of freedom** and the same kind of statistic $t=\text{effect}/\text{SE}$, with $N-8=8$ degrees of freedom (pure error). In a factorial design, the decomposition of the variance seen in 8.2 becomes crystal clear: the sum of squares of effect $j$ is $N\widehat\beta_j^{\,2}=N\cdot(\text{effect}_j/2)^2$. For example, $SS_B=725.0$ and $SS_A=219.8$, against $166.4$ for the pure error and $1{,}396.9$ in total; the analysis of variance table and this formula give the same values.


### 8.3.4 Reading the experiment: which effects matter?

At the 5% level, three effects stand out: the **price** (B), the **packaging** (A) and their **interaction** (AB). The effects of the reminder (C) and of the other interactions are too small to be told apart from the noise ($p>0.15$ for each). Let us plot the results: the **cube of means**, then the AB interaction plot.

![The eight cell means on a cube whose edges are the three factors: the highest values are on the "promotion" side (top of the cube), and the highest of all is "all high".](figures/ch08-cube-2p3.png)


![Packaging × price interaction plot: the two lines are not parallel; the gift packaging clearly raises orders at the regular price, much less under promotion.](figures/ch08-interaction-AB.png)

It is the same story as in 8.1.5: the gift packaging helps **mostly when the price is regular** (in a way, it replaces the promotion); under promotion, it brings much less. The two levers are **partly interchangeable**. A decision-maker who had looked only at the main effects would have concluded "do both", without seeing that they get in each other's way a little.

**Reduced model and prediction.** Since the non-significant effects cannot be told apart from the noise, we can remove them from the model. As the estimators are uncorrelated, the remaining effects **do not change**, but the error is estimated with more degrees of freedom. We can then predict the response at each setting and choose the best one.


```text
 A  B  prediction 95% CI of the mean
-1 -1        48.3       [42.5, 54.0]
 1 -1        61.1       [55.3, 66.8]
-1  1        67.1       [61.4, 72.9]
 1  1        69.2       [63.4, 74.9]
```

The best predicted setting is "gift packaging **and** promotion" (69.2 orders), but its gain over "promotion alone" (67.1) is only 2 orders, and the two confidence intervals overlap widely: given the cost of gift packaging, the decision is not obvious. This is precisely the kind of nuanced conclusion that only an analysis with the interaction allows. (An instructive detail: the residual standard deviation goes from 4.56 in the full model to 5.29 in the reduced model, because two of the effects removed, C and BC, are **real** even though they are not significant: they then join the error. Simplifying a model is not free.)

### 8.3.5 What the experiment does not detect: the lesson of power

The model programmed to simulate these data (which we now reveal) also contained an effect of the reminder C (an effect of +4 orders) and a BC interaction (+3). The table **did not detect** them: $p=0.17$ and $p=0.20$. Absence of evidence is not evidence of absence. Let us compute the power of this design for an effect of 4 orders, with the true noise $\sigma=3.5$: the standard error of an effect is $2\sigma/\sqrt N$; under the alternative, the $t$ statistic follows a **noncentral** Student distribution with parameter $\delta=\Delta/(2\sigma/\sqrt N)$.

```text
 replicates r  runs N = 8 r  pure error df  SE of an effect  power (effect = 4)
            1             8            NaN            2.475                 NaN
            2            16            8.0            1.750               0.520
            3            24           16.0            1.429               0.748
            4            32           24.0            1.237               0.873
            6            48           40.0            1.010               0.971
```

Without replication ($r=1$), there is no pure error, so no test at all (the cell stays empty). With two replicates, the power to detect an effect of 4 orders is only **52%**, a little over half: the experiment therefore had roughly one chance in two of missing an effect that is real and far from negligible. It would have taken **four replicates** (32 weeks) to exceed 80% (87%), since three give only 75%. This is the experimenter's constant trade-off: *more factors and few replicates* (we spot the large effects) or *fewer factors and more replicates* (we spot the small ones). The next section shows how to get more from fewer runs.

### 8.3.6 Without replication: the $2^4$ design and the half-normal plot

Replicates are expensive. When we test more factors (say four: we add **D**, a personalized message), the $2^4$ design has only $16$ runs, **without replication**. It estimates $15$ effects (4 main effects, 6 two-factor interactions, 4 three-factor and 1 four-factor) with $16$ runs: no degrees of freedom are left for the pure error. How can we test? We rely on a principle drawn from experience, observed in the vast majority of studies:

> 💡 **The effect sparsity principle.** Among many possible effects, **few are really active**, and high-order interactions (three factors or more) are almost always negligible. The *inactive* effects are therefore **estimates of pure noise**: they scatter around 0 following a normal distribution with a common standard deviation. We only have to spot the ones that stray from it.

The first idea is the **half-normal plot**. We sort the absolute values of the $m$ effects in increasing order $|c|_{(1)}\le\dots\le|c|_{(m)}$ and compare them with the quantiles expected for the absolute value of a normal variable: $z_i=\Phi^{-1}\left(0.5+0.5\,\dfrac{i-0.5}{m}\right)$. If **all** the effects were noise, the points would line up on a straight line through the origin with slope $\sigma_c$ (the standard error of an effect). The **active** effects leave the line, upward.

The second idea, **Lenth's method**, puts numbers on this intuition without an error model. Let $c_j$ be the $m$ estimated effects:

- $s_0=1.5\times\operatorname{median}|c_j|$, a first estimate of the standard deviation of the noise (robust: the median ignores the few active effects);
- $\text{PSE}=1.5\times\operatorname{median}\{|c_j|:\ |c_j|<2.5\,s_0\}$, the "**pseudo standard error**" obtained after setting aside the obviously active effects;
- the **margin of error** $\text{ME}=t_{0.975;\,d}\times\text{PSE}$ with $d=m/3$, and the **simultaneous** margin $\text{SME}=t_{\gamma;\,d}\times\text{PSE}$ with $\gamma=\dfrac{1+0.95^{1/m}}{2}$, which accounts for the fact that we test $m$ effects at once.

An effect whose absolute value exceeds the SME is declared active (the ME is more permissive).


![Half-normal plot of the 15 effects of an unreplicated 2⁴ design: eleven points follow the noise line near the origin, four active points (B, A, AB and D) clearly leave it and exceed the SME threshold.](figures/ch08-half-normal.png)

On these data, $s_0=1.01$, $\text{PSE}=0.90$, $\text{ME}=2.31$ and $\text{SME}=4.70$. The plot shows eleven points lined up on the noise line and four that leave it: **B, A, AB and D** (effects of 12.2, 9.5, −5.7 and 5.2 against an SME of 4.7). Note that D, at 5.2, exceeds the SME only just: with slightly stronger noise, it could have gone unnoticed. The other eleven, including all the interactions of order 3 and 4, cannot be told apart from the noise. This result is confirmed by a regression on the active effects alone, handing the degrees of freedom "freed" by the 11 removed effects over to the **error**: we get $s=1.45$ with 11 degrees of freedom, $R^2=0.981$, and four effects that are all significant ($p<0.001$).


> ⚠️ **Caution.** This approach **searches** for the active effects in the data: the tests that follow are therefore a little optimistic (we chose the effects *because they were large*). Lenth's method controls this bias with the SME; the final regression does not. An unreplicated design must be **confirmed** with a few extra runs at the chosen setting.

### 8.3.7 What the data were hiding

Let us reveal the truth (`build/data_ch08.py`).

- **$2^3$ design**: in coded units, $y=60+4A+6B+2C-2.5AB+1.5BC$, so the **effects** are $8$ (A), $12$ (B), $4$ (C), $-5$ (AB), $3$ (BC) and $0$ for AC and ABC, with a noise standard deviation of $\sigma=3.5$. The experiment did find the three largest effects (A, B, AB), with estimates close to the true values ($7.4$ for 8, $13.5$ for 12, $-5.4$ for $-5$), and **missed** C and BC, which are too small to be seen through the noise with 16 runs. It also produced two "effects" (AC and ABC, at about 3) that do not exist: at roughly 1.3 to 1.5 standard errors from zero (the standard error of an effect is 2.3), these are ordinary sampling fluctuations, and indeed they did not pass the significance threshold.
- **$2^4$ design**: $y=60+4A+6B-3AB+2.5D$, so the effects are $8$, $12$, $-6$ and $5$; the other 11 effects are 0. Lenth's method recovered **exactly** the four active effects, without inventing a single one, with estimates close to the truth ($9.5$, $12.2$, $-5.7$, $5.2$) and noise that was lower this time, $\sigma=1.5$.

> ✅ **Key takeaways.**
> - A full $2^k$ factorial design tests all the combinations and estimates **all** the effects (main effects and interactions) with **all** the runs.
> - Coded in $\pm1$, the design is **orthogonal**: $X^\top X=N\,I$; effect $=2\times$ regression coefficient, and **all the effects have the same standard error** $2\sigma/\sqrt N$ and are uncorrelated.
> - The effects are computed by hand (**contrasts**, **Yates's** algorithm) and tested by regression with the **pure error** of the replicates.
> - **Interactions** are read on the **interaction plot** and the **cube**; do not talk about a main effect when the interaction dominates.
> - Without replication, the **half-normal plot** and **Lenth's method** spot the active effects by relying on **effect sparsity**.
> - A non-significant test does not prove that there is no effect: compute the **power** of the design for the effect that matters.

> 📒 **Practice.** Workbook, chapter 8: applications 8.7 and 8.8, exercises 8.6 to 8.8 and 8.13.


## 8.4 Fractional designs and response surfaces

> 💡 **Intuition.** The full factorial design is generous: $2^k$ runs for $k$ factors. But the number of runs doubles with every factor added, whereas most high-order interactions are negligible. A **fractional design** carries out only a well-chosen **fraction** ($\tfrac12$, $\tfrac14$…) of the combinations, **accepting that some effects will be confounded** with each other: we save runs by giving up on telling apart effects that we consider small anyway. The second half of the section has another goal: no longer to *spot the factors that matter*, but to **find the best setting** of two continuous factors, with **response surfaces**.

### 8.4.1 The problem: $2^k$ explodes

How many effects does a full design contain, and of what order?

```text
 factors k  runs 2^k  main  2-factor interactions  order 3  order 4 and up  total effects
         3         8     3                      3        1               0              7
         4        16     4                      6        4               1             15
         5        32     5                     10       10               6             31
         7       128     7                     21       35              64            127
```

With 7 factors, a full design requires **128 runs** to estimate 127 effects, of which **only 7** are main effects and **21** are two-factor interactions: the other $99$ are interactions of order 3 or more, almost always negligible in practice. This is a huge waste. The **hierarchy principle** says that main effects are more important than two-factor interactions, which are themselves more important than three-factor ones, and so on. Together with the sparsity principle (8.3.6), it justifies **sacrificing the high-order interactions**. The cost is also very concrete: at one run per week, 128 runs mean more than two years of experiment, during which the context (material prices, competition, seasons) will have had time to change. One more reason not to pay for runs that serve only to measure interactions of order 5, 6 or 7 that we know to be practically zero.

### 8.4.2 A half-fraction: the $2^{4-1}$ design

Let us go back to the four factors of the $2^4$ experiment of 8.3.6 (A packaging, B price, C reminder, D personalized message), but suppose the owner could only make **8 runs** instead of 16. How should we choose 8 combinations out of 16?

Build a full $2^3$ design on A, B, C, and **define D as the product** $D=ABC$: the column of D is no longer free, it is **imposed** by the other three. This is the **generator** of the fraction. Multiplying both sides by $D$ gives the **defining relation**:
$$D=ABC\ \Longrightarrow\ D\cdot D=ABC\cdot D\ \Longrightarrow\ I=ABCD,$$
since $D\cdot D=I$ (the product of a $\pm1$ column with itself is $+1$). The whole confounding structure follows from this single relation.

> 📐 **Confounding (aliases).** If $I=ABCD$, then multiplying an effect by $ABCD$ gives the effect confounded with it: $A=A\cdot ABCD=BCD$, $B=ACD$, $C=ABD$, $D=ABC$, and for the two-factor interactions, $AB=CD$, $AC=BD$, $AD=BC$. The columns of these effects in the table of signs are **identical** over the 8 runs: it is mathematically impossible to tell them apart. The contrast computed on the column of A therefore estimates **the sum** $A+BCD$; if the three-factor interaction $BCD$ is negligible (this is the hierarchy assumption), it is indeed the effect of A.

Let us check this numerically, then use the **real** experiment: among the 16 runs of 8.3.6, we keep only the 8 for which $ABCD=+1$ (exactly the fraction defined by $I=ABCD$) and compare the estimated effects with those of the full design.


```text
      contrast estimates  half-fraction (8 runs)  sum of the 2 full-design effects
A                A + BCD                    9.00                              9.00
B                B + ACD                   11.10                             11.10
A:B              AB + CD                   -6.35                             -6.35
C                C + ABD                   -1.20                             -1.20
A:C              AC + BD                   -0.45                             -0.45
B:C              BC + AD                    0.15                              0.15
A:B:C            ABC + D                    6.50                              6.50
```


Each row of the half-fraction estimates **the sum** of two effects, and the comparison confirms it **exactly**: to the nearest hundredth, the estimate obtained with 8 runs equals the sum of the two corresponding effects of the full design. (It can be proved: on the fraction, $A=BCD$, so
$$\sum_{\text{half}}A\,y=\tfrac12\left(\sum_{\text{all}}A\,y+\sum_{\text{all}}BCD\,y\right),$$
which gives $\hat\ell_A=\hat A+\widehat{BCD}$.) Since the three-factor interactions are almost zero, the estimates of A, B and D (the "ABC + D" row) are close to those of the full design: with 8 runs instead of 16, we would have drawn the same conclusions. (The "AB + CD" contrast alone cannot tell us that it is AB rather than CD: **knowledge of the field**, or an additional experiment, settles the matter.)

### 8.4.3 Resolution: measuring the quality of a fraction

In $I=ABCD$, the only "word" has **4 letters**. The **resolution** of a fractional design is the **length of the shortest word** in its defining relation, written in Roman numerals. It sums up what is confounded with what:

| Resolution | Shortest word | Main effects are confounded with… | Two-factor interactions are confounded with… |
|---|---|---|---|
| **III** | 3 letters | two-factor interactions | main effects |
| **IV** | 4 letters | three-factor interactions | **each other** |
| **V** | 5 letters | four-factor interactions | three-factor interactions |

> 📐 **Why the length of the shortest word?** An effect with $j$ letters is confounded with the product of this effect and each word $w$ of the relation. This product has at least $|j - \ell|$ letters, where $\ell$ is the length of $w$, and at most $j+\ell$. With a word of $\ell$ letters, a main effect ($j=1$) is therefore confounded with an effect of order at least $\ell-1$, and a two-factor interaction with an effect of order at least $\ell-2$. The larger $\ell$ is, the more the confounding involves effects of high order, hence negligible ones. This gives the rule of choice: **for a given number of runs, look for the highest resolution**.

A half-fraction of resolution IV ($2^{4-1}$ with $I=ABCD$) is an excellent compromise: the main effects are free of any two-factor interaction.

### 8.4.4 More fractional still: the $2^{5-2}$ design and the confounding trap

For five factors, a full design requires 32 runs. A design with only **8 runs** is possible: start from the full $2^3$ design in A, B, C and **define two more factors** by $D=AB$ and $E=AC$. This is a $2^{5-2}$ design (a quarter fraction). The defining relations are $I=ABD$ and $I=ACE$, and **their product** $ABD\cdot ACE=A^2BCDE=BCDE$ is also a relation:
$$I=ABD=ACE=BCDE.$$
The shortest word has 3 letters: **resolution III**. Let us compute the whole confounding structure with a program: an effect is confounded with its product with each word, and the product of two sets of letters is their **symmetric difference** (the shared letters cancel because $L^2=I$).


```text
31 possible effects, spread over 8 alias classes (8 runs = 7 contrasts + the mean):

  I = ABD = ACE = BCDE
  A = BD = CE = ABCDE
  B = AD = CDE = ABCE
  C = AE = BDE = ABCD
  D = AB = BCE = ACDE
  E = AC = BCD = ABDE
  BC = DE = ABE = ACD
  BE = CD = ABC = ADE
```

Each row is an **alias class**: the effects on the same row cannot be told apart. The first row groups the three words of the defining relation with the **grand mean** $I$: these three interactions are indistinguishable from the constant. Note that the main effects are confounded with two-factor interactions (for example $D=AB$: factor D is perfectly confounded with the interaction of A and B). This is the weakness of resolution III, and here is what it means in practice.

> ⚠️ **An instructive simulation.** Suppose the truth is as follows: A has an effect of $+6$, B of $+4$, **A and B have an interaction of $+8$**, and **D has no effect**. (We know this because we are simulating; in real life, we do not.) We carry out the 8 runs of the $2^{5-2}$ design.

```text
A                  5.95
B                  4.76
C                 -0.56
D (= AB)           8.17
E (= AC)          -0.23
BC (= DE)          0.09
ABC (= CD = BE)   -0.51
```

The table announces an "effect of D" of about **8** (the D column, which is also the AB column, picks up the real interaction), although **D has no effect**! An analyst who assumes that interactions are negligible would conclude "the personalized message brings in 8 more orders", and would be wrong. This is the danger of resolution III: we can trust it only if we are certain that there are no two-factor interactions.

**The remedy: the *fold-over*.** We carry out a **second series of 8 runs**, **reversing all the signs** of the design ($A\to-A$, etc.). The words of odd length in the defining relation change sign from one block to the other and disappear from the combined design; only $I=BCDE$ remains: we get a **resolution IV design with 16 runs**, in which the main effects are separated from all the two-factor interactions.


After the fold-over, the effect of **D** is close to zero and that of the **AB** interaction reappears (about 8): the two, which were confounded in the 8-run design, are now distinct. We paid 8 extra runs to remove the ambiguity. In practice, we carry out the fold-over **only if** the first series leaves a doubt about an important effect.

### 8.4.5 Optimizing a setting: response surfaces

So far, we were looking for *which* factors matter. Here is another question: **which setting gives the best response?** The owner fires ceramics in a kiln and wants to maximize the **percentage of defect-free pieces**. There are two continuous settings: the **temperature** (around 1,000 °C) and the **duration** (around 6 hours). **Response surface methodology** proceeds in steps:

1. a two-level factorial design **with center points**, to detect whether the response is a **flat** surface (first-order model) or a **curved** one;
2. if the surface is flat, follow the **path of steepest ascent** (the direction of the gradient) until the response stops rising;
3. near the optimum, the surface is **curved**: fit a **second-order** (quadratic) model with a suitable design, the **central composite design**, then look for its peak.

We work in **coded units**: $x_1=(\text{temperature}-1000)/40$ and $x_2=\text{duration}-6$, so that the center is $(0,0)$ and the corners of the square are at $\pm1$. Here is the central composite design that was carried out: 4 **factorial** points $(\pm1,\pm1)$, 4 **axial** points $(\pm\sqrt2,0)$ and $(0,\pm\sqrt2)$, and **5 replicates of the center point**, or 13 runs.


> 💡 **Why these points?** A two-level design cannot estimate the **quadratic** terms $x_1^2$ and $x_2^2$: $(\pm1)^2=1$ at every point, so the column is constant. The **axial** ($\pm\sqrt2$) and **center** (0) points provide more levels of each factor, which makes it possible to estimate them. The **center replicates** are used to estimate the **pure error**, and therefore to test the quality of the fit. The choice $\alpha=\sqrt2=\sqrt[4]{n_{\text{fact}}}$ makes the design **rotatable**: the precision of the prediction depends only on the distance from the center, not on the direction.

**Step 1: is there any curvature?** With only the factorial and center points, we compare the mean of the factorial points with that of the center: if the surface were flat, they would be equal on average. The standard deviation is estimated from the 5 center replicates.


The center is **clearly above** the mean of the corners (83.8% of defect-free pieces at the center against 74.1% at the corners; with the pure error estimated from the 5 replicates, $s=1.15$, the statistic is $t=-12.5$ and $p=0.0002$): the response is **curved**, and a flat model would be wrong. This test proves curvature only; the analysis in 8.4.7 will confirm that there really is a **peak** inside the region. There is no need to follow a path of steepest ascent: we are probably already near the optimum, and we need a curved model.

### 8.4.6 Fitting the quadratic model

The second-order model for two factors is
$$y=\beta_0+\beta_1x_1+\beta_2x_2+\beta_{11}x_1^2+\beta_{22}x_2^2+\beta_{12}x_1x_2+\varepsilon.$$
It is a **linear regression** (linear in the $\beta$s) on six columns: the least squares of chapter 1 applies as is.

```python
import statsmodels.formula.api as smf

q = smf.ols("success ~ x1 + x2 + I(x1**2) + I(x2**2) + x1:x2", data=cc).fit()
print(q.params.round(2))
```
<!--output-->
```text
Intercept     83.80
x1             2.87
x2             0.57
I(x1 ** 2)    -3.69
I(x2 ** 2)    -6.09
x1:x2          2.68
dtype: float64
```


The quadratic terms and the product $x_1x_2$ are significant ($p<0.01$); the linear effect of $x_2$ is not ($p=0.18$). The model explains $R^2=98.0\%$ of the variability, with a residual standard deviation $s=1.10$ on 7 degrees of freedom. We **keep** this term anyway: by the hierarchy principle, we do not remove a first-order term if higher-order terms that contain it ($x_2^2$, $x_1x_2$) are in the model (removing $\beta_2$ would amount to imposing that, at $x_1=0$, the best duration is exactly $x_2=0$, a constraint that depends on the origin chosen for the coding).

**Is the model adequate?** With the center replicates, we can split the residual into **pure error** (variability between replicates) and **lack of fit** (systematic gap between the model and the means of the points):
$$SS_{\text{residual}}=SS_{\text{pure}}+SS_{\text{lack}},\qquad F=\frac{SS_{\text{lack}}/(\text{df}_{\text{res}}-\text{df}_{\text{pure}})}{SS_{\text{pure}}/\text{df}_{\text{pure}}}.$$
If $F$ is large, the quadratic model is not enough (we would need a higher order or another scale).


No detectable lack of fit ($F=0.78$, $p=0.56$): the quadratic model describes the surface properly over the region studied. (Beware: with only 4 degrees of freedom of pure error, this test has little power; it is a safeguard, not a proof.)

### 8.4.7 Finding the optimum: stationary point and canonical analysis

Let us write the fitted model in matrix form, with $x=(x_1,x_2)^\top$, $b=(\beta_1,\beta_2)^\top$ and the symmetric matrix of the quadratic terms:
$$\hat y=\beta_0+b^\top x+x^\top Bx,\qquad B=\begin{pmatrix}\beta_{11}&\beta_{12}/2\\ \beta_{12}/2&\beta_{22}\end{pmatrix}.$$

> 📐 **Stationary point.** The gradient of $\hat y$ is $b+2Bx$ (volume I, section 1.2 for the gradient, and section 1.3 for optimization). It vanishes at the point
> $$x_s=-\tfrac12B^{-1}b,\qquad \hat y_s=\beta_0+\tfrac12\,b^\top x_s.$$
> (Indeed, $Bx_s=-b/2$, so $x_s^\top Bx_s=-b^\top x_s/2$, and $\hat y_s=\beta_0+b^\top x_s-b^\top x_s/2$.) The nature of this point can be read from the **eigenvalues** of $B$ (volume I, section 1.1.3): the Hessian of $\hat y$ is $2B$. If **all** the eigenvalues are **negative**, $x_s$ is a **maximum**; if all are **positive**, a minimum; if the signs are **mixed**, a **saddle point**, which is not an optimum. The **eigenvectors** give the axes of the surface: along the axis whose eigenvalue is smallest in absolute value, the response changes little (a "**ridge**": several settings give almost the same result).


Both eigenvalues are negative ($-6.7$ and $-3.1$): the stationary point is indeed a **maximum**, at about **1,018 °C and 6.14 h**, with a predicted rate of **84.5%** (confidence interval of the mean: 83.3 to 85.6%). The surface falls off twice as fast along the first axis (direction $(-0.41,\,+0.91)$, mostly duration) as along the second (direction $(-0.91,\,-0.41)$, mostly temperature): in coded units, a badly set duration costs more than a slightly shifted temperature. The peak lies inside the experimental region (distance from the center of 0.46, well below the radius $\sqrt2$ of the axial points): this is an **interpolation**, which is crucial; extrapolating a quadratic model beyond the runs is dangerous, because a second-degree polynomial has no reason to describe the surface well far from the data.

![Fitted surface of the rate of defect-free pieces as a function of temperature and duration (coded units), with the 13 points of the central composite design and the estimated optimum. The contour lines are elongated, tilted ellipses around the peak.](figures/ch08-rsm-contours.png)

The figure (code in `build/fig_ch08.py`) shows the contour lines: **ellipses** centered on the peak, tilted because of the cross term $\beta_{12}$ (temperature and duration **interact**: the best duration depends on the temperature). The difference between the two eigenvalues shows in the shape of the ellipses: they are narrower in the direction of strong curvature.

**Confirm.** An optimum predicted by a model is a **hypothesis**: we test it with a few **confirmation runs** at the proposed setting. Here we simulate three batches at the estimated peak (with the true process, which we know, and its noise of 0.9):


> ⚠️ **The pitfalls of optimization.**
> - A **saddle point** or a **ridge** (an eigenvalue close to zero) does not point to a single optimum: we must ask which setting on the ridge is the most **economical** or the most **robust** (for example, less sensitive to variations in the kiln temperature).
> - The optimum is valid only **within the region studied** and for **the response measured**: with **several responses** (success rate, energy cost, duration), we look for a compromise (desirability functions, overlaid contour lines).
> - The quadratic model is a **local approximation**: if the predicted optimum falls outside the region, we move the design in that direction and start again rather than extrapolate.

### 8.4.8 ➕ Going further: optimal designs

> 🧭 **Optional section.** Classic designs (factorial, composite) assume a regular region (a cube) and a "round" number of runs. When the region is irregular (**impossible** combinations), or when the budget imposes a particular number of runs, we can **compute** a design by computer.

The idea of **$D$-optimality**: the variance of the estimated coefficients is proportional to $(X^\top X)^{-1}$ (chapter 1, section 1.2); we look for the runs that make this matrix "as small as possible", that is, that **maximize $\det(X^\top X)$**. The **volume** of the confidence ellipsoid of $\hat\beta$ is indeed proportional to $\det(X^\top X)^{-1/2}$. We do this with an **exchange algorithm**: start from $n$ points drawn from a set of **candidates**, and replace a point with a candidate as long as this increases the determinant.


On the square region, the algorithm recovers **exactly** the classic $3\times3$ grid (the three-level factorial design, with the same determinant, 5,184): classic designs are not arbitrary, they are often optimal. For comparison, 9 points drawn at random do 55 times worse in the median (determinant of 94). Numerical optimization becomes valuable as soon as the region is **constrained**: the central composite design would be unusable as it stands (the corner $(1,1)$ is impossible), whereas the algorithm immediately proposes a suitable design: the $3\times3$ grid without the impossible corner, with the opposite corner $(-1,-1)$ **repeated**. Some caution is still needed: a $D$-optimal design depends **on the assumed model** (here a quadratic one); if the model is wrong, optimality no longer means much.

### 8.4.9 What the data were hiding

- **$2^{4-1}$ design**: the effects from the half-fraction (A, B, AB, D) are close to those of the full design of 8.3.6, which was to be expected because the truth (effects of $8$, $12$, $-6$, $5$; the rest zero) respects sparsity. The confounding of A with BCD, and so on, did no harm, but only because the three-factor interactions really are zero.
- **$2^{5-2}$ design**: we had programmed $A=6$, $B=4$, $AB=8$ and $D=0$. The 8-run fraction **wrongly** attributed an effect of about 8 to D; the fold-over corrected it. Confounding is not a calculation error, it is a **logical consequence** of the choice of generators.
- **Response surface**: the true model was $y=84+3x_1+x_2-4x_1^2-6x_2^2+2.5x_1x_2$, whose exact peak is at $(x_1,x_2)=(0.429,\,0.173)$, or about **1,017 °C** and **6.17 h**, with a maximum rate of 84.7%. The 13-run design estimated the peak at $(0.441,\,0.144)$, or 1,018 °C and 6.14 h, with a rate of 84.5%: within about 1 °C and 0.03 h of the truth (1,017 °C, 6.17 h, 84.7%). The three confirmation batches (84.1, 84.2, 83.8) fall inside the prediction interval. This level of precision is that of a **well-designed experiment with little noise** ($\sigma=0.9$); with stronger noise or fewer center replicates, the estimated peak would have been less precise.

> ✅ **Key takeaways.**
> - A **fractional** $2^{k-p}$ design carries out only a fraction $2^{-p}$ of the combinations, defined by **generators**; the effects are then **confounded** (aliased) in classes, determined by the **defining relation**.
> - The **resolution** (length of the shortest word) says what is confounded with what: **III** (main effects with two-factor interactions), **IV** (main effects clear, two-factor interactions with each other), **V** (everything clean up to order 2). For a given number of runs, look for the highest resolution.
> - Confounding can **mislead** (resolution III): a **fold-over** (reversing all the signs) removes the ambiguity at the price of extra runs.
> - **Response surfaces** look for the best setting: detect the **curvature** (center points), then fit a **quadratic model** with a **central composite design** (factorial, axial and center points).
> - The **stationary point** $x_s=-\tfrac12B^{-1}b$ is a maximum if the eigenvalues of $B$ are negative; check that it is **inside the region**, test the **lack of fit**, **confirm** with extra runs.
> - **Optimal designs** ($D$-optimality) compute a design when the region or the budget falls outside the classic settings; they depend on the assumed model.

> 📒 **Practice.** Workbook, chapter 8: applications 8.9 to 8.11, exercises 8.9 to 8.11.


## Chapter 8 summary

You can now:

- **design** an experiment: identify the factors, the levels, the **experimental unit** and the response; apply **randomization** (against confounding), **replication** (against noise, without pseudoreplication) and **blocking** (against known variability);
- explain why **changing one factor at a time** is less precise and **blind to interactions**;
- carry out and **prove** an **ANOVA**: decomposition $SS_T=SS_B+SS_W$, $F$ test, link with Student's test and with **regression**, checking of assumptions, **Tukey** and **contrasts**, **effect sizes** ($\eta^2$, $\omega^2$, $f$);
- analyze a design **in blocks** and a **two-factor** design with **interaction** (read the interaction plot first, study the simple effects);
- compute the **power** of an ANOVA or a factorial design *before* the experiment, and choose the number of replicates;
- build a **$2^k$ factorial design** and compute its **effects by hand** (contrasts, Yates's algorithm), link them to the regression coefficients, and spot the active effects of an unreplicated design (half-normal plot, **Lenth's method**);
- build a **fractional design**, determine its **aliases** and its **resolution**, spot the danger of confounding and remove it with a **fold-over**;
- optimize a setting with **response surface methodology**: curvature test, **central composite design**, quadratic model, lack-of-fit test, **stationary point** and canonical analysis, confirmation runs;
- (optionally) understand the place of **optimal designs** ($D$-optimality) for constrained regions.

This chapter showed that a good design **simplifies the analysis** and determines, before the first measurement, what we will be able to conclude. Chapter 7 (causal inference) tackles the opposite problem: what can we conclude when we **could not** randomize, as in most of the observational data of this book?

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.11 and solved exercises 8.1 to 8.13.
