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

```python hide
import numpy as np
from scipy import stats

rng = np.random.default_rng(81)
days = np.arange(28)                       # 4 weeks; day 0 is a Monday
weekday = days % 7                         # 0 = Monday ... 6 = Sunday
day_effect = np.where(weekday >= 4, 60, 0)         # Friday, Saturday, Sunday: +$60

naive_A = weekday <= 3                     # A: Monday-Thursday (16 days); B: Friday-Sunday (12 days)
diffs = {"naive": [], "random": []}
rejections = {"naive": 0, "random": 0}
n_sim = 2000
for _ in range(n_sim):
    y = 200 + day_effect + rng.normal(0, 25, 28)     # NO effect of the display: A = B
    lab_A = {"naive": naive_A, "random": rng.permutation(np.r_[np.ones(14, bool), np.zeros(14, bool)])}
    for name, A in lab_A.items():
        diffs[name].append(y[~A].mean() - y[A].mean())
        rejections[name] += stats.ttest_ind(y[~A], y[A], equal_var=False).pvalue < 0.05

for name in diffs:
    e = np.array(diffs[name])
    print(f"{name:6s} assignment: mean difference B - A = ${e.mean():5.1f}; std dev = {e.std():5.1f}; "
          f"'significant effect' in {100 * rejections[name] / n_sim:5.1f}% of experiments")
```
<!--output-->
```text
naive  assignment: mean difference B - A = $ 60.3; std dev =   9.4; 'significant effect' in 100.0% of experiments
random assignment: mean difference B - A = $ -0.1; std dev =  14.8; 'significant effect' in   5.2% of experiments
```

The result: with the naive assignment, the difference B − A is **systematically** around \$60 (the bias), and the test "detects" an effect that does not exist in **100%** of the 2,000 simulated experiments. With the random assignment, the difference is **centered on zero** (−\$0.1 on average) and the test is wrong in 5.2% of cases, **just what its level $\alpha=5\%$ promises**.

> 📐 **Why it works.** When the labels are drawn at random, the weekend has the **same chance** of having received A or B. The "strong" days are therefore shared fairly between the two treatments *in expectation*: the confounder, even if it is **unknown** or **unmeasured**, stops being mixed up with the treatment. It is the only procedure that also protects against causes we did not think of recording. Moreover, it is the random draw itself that **justifies** the p-values: this is exactly the logic of the permutation test (volume I, section 3.7.4), where the labels are shuffled at random to build the distribution of the statistic under the hypothesis "no effect".

> ⚠️ **"At random" does not mean "any old way".** Alternating every other day, choosing the days that "seem suitable" or letting an employee decide are all **non-random** procedures: they may coincide with a hidden rhythm (for example if every other day is a delivery day). Use a pseudo-random generator (`rng.permutation`) and **write down the seed**.

### 8.1.3 Second rule: replicate

A single day per display tells us nothing: the difference between two days comes from the **noise** as much as from the treatment. **Replicating** the same treatment on several units allows two things: **estimating the noise** (the variability between units treated alike) and **reducing it** (the mean of $n$ units has variance $\sigma^2/n$, volume I, section 2.4).

> ⚠️ **Replication does not mean repeated measurement.** This is the most common mistake, and it is called **pseudoreplication**. If the owner surveys **40 customers** each day, these 40 answers from the same day share the same display **and** the same accidents of the day (weather, market day…): they are not 40 independent units, but **one** unit measured 40 times. Let us see what it costs. We simulate two displays **with no difference at all**, 5 days each, 40 customers per day, with a random effect specific to each day.

```python hide
rng = np.random.default_rng(83)

wrong, right = 0, 0
n_sim = 3000
for _ in range(n_sim):
    day_noise = rng.normal(0, 25, (2, 5))                            # one random effect per (display, day)
    y = 200 + day_noise[:, :, None] + rng.normal(0, 40, (2, 5, 40))   # shape: (display, day, customer)
    # (a) treat the 200 customers of each display as independent: WRONG
    wrong += stats.ttest_ind(y[0].ravel(), y[1].ravel()).pvalue < 0.05
    # (b) summarize each day by its mean: the experimental unit is the day (5 against 5)
    right += stats.ttest_ind(y[0].mean(axis=1), y[1].mean(axis=1)).pvalue < 0.05

print(f"Test on 200 customers against 200 customers: 'effect' found in {100 * wrong / n_sim:.1f}% of cases")
print(f"Test on 5 days against 5 days              : 'effect' found in {100 * right / n_sim:.1f}% of cases")
```
<!--output-->
```text
Test on 200 customers against 200 customers: 'effect' found in 56.9% of cases
Test on 5 days against 5 days              : 'effect' found in 5.1% of cases
```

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

```python hide
import pandas as pd

truth = pd.DataFrame({"regular price": [50, 55], "promo -10%": [62, 60]}, index=["standard", "gift"])
print(truth)

effect_A_regular = truth.loc["gift", "regular price"] - truth.loc["standard", "regular price"]
effect_A_promo = truth.loc["gift", "promo -10%"] - truth.loc["standard", "promo -10%"]
effect_B_standard = truth.loc["standard", "promo -10%"] - truth.loc["standard", "regular price"]
effect_B_gift = truth.loc["gift", "promo -10%"] - truth.loc["gift", "regular price"]
print()
print("effect of the gift packaging at the regular price:", effect_A_regular, "| with the promo      :", effect_A_promo)
print("effect of the promo with standard packaging      :", effect_B_standard, "| with gift packaging:", effect_B_gift)

# "main" effects and interaction (definitions made precise in 8.3)
A = (effect_A_regular + effect_A_promo) / 2
B = (effect_B_standard + effect_B_gift) / 2
AB = (effect_A_promo - effect_A_regular) / 2
print(f"main effect of the gift packaging A = {A}, of the promo B = {B}, interaction AB = {AB}")
```
<!--output-->
```text
          regular price  promo -10%
standard             50          62
gift                 55          60

effect of the gift packaging at the regular price: 5 | with the promo      : -2
effect of the promo with standard packaging      : 12 | with gift packaging: 5
main effect of the gift packaging A = 1.5, of the promo B = 8.5, interaction AB = -3.5
```

The effects can be read directly from the table: the gift packaging brings **+5** at the regular price but **−2** under promotion; the promotion brings **+12** with standard packaging but only **+5** with gift packaging. **The effect of one factor depends on the level of the other.** We summarize this with the **main effect** of the gift packaging (the mean of its two effects: $1.5$), that of the promotion ($8.5$) and the **interaction** (half the difference between the two effects of the gift packaging: $-3.5$; these definitions are made precise in 8.3). Talking about "the effect of the gift packaging" on its own then no longer makes sense.

**OFAT is also less precise.** Suppose each run carries noise with standard deviation $\sigma$. With 4 runs, OFAT spends two on the starting situation (otherwise we measure no noise at all), then one run for each factor changed: the effect of A is estimated by $y_A-\bar y_0$, with variance $\sigma^2(1+\tfrac12)=1.5\sigma^2$. The **factorial** design uses the **same 4 runs** (the four cells of the table) and estimates the effect of A by

$$\tfrac12\left[(y_{\text{gift, regular}}+y_{\text{gift, promo}})-(y_{\text{std, regular}}+y_{\text{std, promo}})\right],$$

with variance $\tfrac14\cdot4\sigma^2=\sigma^2$. Each run is used **twice**: once for each factor. Let us check by simulation (100,000 experiments replayed, with $\sigma=4$).

```python hide
rng = np.random.default_rng(84)
sigma, n_sim = 4.0, 100000
mu = {"std_regular": 50, "gift_regular": 55, "std_promo": 62, "gift_promo": 60}

# factorial design: 4 runs, one per cell
y = {k: v + rng.normal(0, sigma, n_sim) for k, v in mu.items()}
A_fact = ((y["gift_regular"] + y["gift_promo"]) - (y["std_regular"] + y["std_promo"])) / 2

# OFAT: 4 runs too (start replicated twice, then A changed, then B changed)
start = (mu["std_regular"] + rng.normal(0, sigma, n_sim) + mu["std_regular"] + rng.normal(0, sigma, n_sim)) / 2
A_ofat = (mu["gift_regular"] + rng.normal(0, sigma, n_sim)) - start

print(f"variance of the estimate of A: factorial = {A_fact.var():.1f}  (theory {sigma**2:.1f})")
print(f"                               OFAT      = {A_ofat.var():.1f}  (theory {1.5 * sigma**2:.1f})")
print(f"mean estimate of A           : factorial = {A_fact.mean():.2f} (true main effect 1.5); "
      f"OFAT = {A_ofat.mean():.2f} (effect of A at the regular price: 5)")
```
<!--output-->
```text
variance of the estimate of A: factorial = 16.1  (theory 16.0)
                               OFAT      = 24.0  (theory 24.0)
mean estimate of A           : factorial = 1.48 (true main effect 1.5); OFAT = 5.01 (effect of A at the regular price: 5)
```

Two lessons. First, for the same number of runs, the factorial design is more precise: the simulation recovers the variance $\sigma^2=16$ for the factorial and $1.5\sigma^2=24$ for OFAT. Second, the two methods do not estimate the same thing: OFAT measures the effect of the gift packaging **only at the regular price** (5), whereas the factorial measures its **average** effect over the two prices (1.5; the simulation gives 1.48) **and**, thanks to the interaction, knows that it is +5 in one case and −2 in the other. With more factors, the advantage of the factorial design is even clearer (section 8.3).

> ✅ **Key takeaways.**
> - An experiment is characterized by its **factors**, its **experimental units** and its **response**; the unit is whatever the treatment is actually assigned to.
> - **Randomizing** makes the treatment independent of the confounders, even unknown ones: without it, a "significant" difference may be nothing but an artifact.
> - **Replicate** to estimate and reduce the noise, but **do not confuse** replication (independent units) with repeated measurements (pseudoreplication).
> - **Block** to remove known sources of variability from the noise.
> - Changing **one factor at a time** is less precise and **blind to interactions**; **factorial** designs vary all the factors together.

> 📒 **Practice.** Workbook, chapter 8: application 8.1, exercise 8.1.
