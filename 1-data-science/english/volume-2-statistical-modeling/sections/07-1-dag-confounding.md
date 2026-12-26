## 7.1 Thinking in causes: potential outcomes, randomized experiments, DAGs and confounding

> 💡 **Intuition.** Saying "the welcome offer **increases** spending" means: *for the same customer, at the same moment*, spending with the offer is higher than spending without it. The trouble is that **this same customer cannot both receive and not receive the offer at the same time**. One of the two amounts will never exist. All of causal thinking consists in making up for this missing half of reality, either with a trick (randomization) or with an assumption (reasoning on a graph).

### 7.1.1 A conclusion drawn too fast

Here is the story behind the whole chapter. For a year, the owner sent a welcome offer (a voucher) to some of her new customers. Comparing what they spent, she sees that the customers who received the offer spend **much more** than the others. Immediate conclusion: "the offer pays off, I am sending it to everyone".

Before we believe this argument, let us look at its weak point. The owner did not send the offer at random: she sent it to those who looked most promising to her, the ones who open her e-mails, like her posts and are already very active. **Those customers** are the ones who spend a lot, voucher or no voucher. The comparison "offer versus no offer" therefore compares customers who were **different from the start**, and not only because of the offer. We are going to put numbers on this intuition.

### 7.1.2 Potential outcomes

The standard language for talking about causality is that of **potential outcomes** (the Neyman-Rubin framework). For each customer $i$, we imagine two numbers:

- $Y_i(1)$: what customer $i$ spends **if they receive** the offer;
- $Y_i(0)$: what customer $i$ spends **if they do not receive it**.

The **individual causal effect** of the offer on customer $i$ is $\tau_i = Y_i(1)-Y_i(0)$. Only one of the two outcomes is observed, the one that matches the treatment actually received, $T_i\in\{0,1\}$:

$$Y_i = T_i\,Y_i(1) + (1-T_i)\,Y_i(0).$$

This is the **fundamental problem of causal inference** (Holland, 1986): for each customer, one of the two columns is *always missing*. Individual effects cannot be observed. We therefore aim for **average effects**:

- **ATE** (*average treatment effect*): $\ \mathbb E[Y(1)-Y(0)]$, the average effect over the *whole* population;
- **ATT** (*on the treated*): $\ \mathbb E[Y(1)-Y(0)\mid T=1]$, the average effect on those who **actually** received the offer;
- **ATU** (*on the untreated*): $\ \mathbb E[Y(1)-Y(0)\mid T=0]$, the average effect on those who did not.

> 📐 **A hidden assumption: SUTVA.** Writing $Y_i(1)$ and $Y_i(0)$ assumes two things: (1) there is **only one version** of the treatment (a \$10 voucher, not "a voucher of \$5 or \$20 depending on the case"); (2) the outcome of customer $i$ does **not** depend on the treatment of the others (no contagion: if your neighbor receives the offer and tells you about it, the formulation gets more complicated). Throughout this chapter we will assume that these two conditions hold reasonably well, and we will come back to the second one when we discuss campaigns by city (7.3).

To **see** the problem, let us play God. Here are eight customers for whom we know, exceptionally, **both** potential amounts. (This table is entirely made up, so that it can be worked out by hand.)

**The table as God sees it:**

| Customer | $Y(0)$ without offer | $Y(1)$ with offer | Offer received | Effect $Y(1)-Y(0)$ |
|---|---:|---:|---|---:|
| A | 100 | 120 | yes | +20 |
| B | 150 | 165 | yes | +15 |
| C | 180 | 190 | yes | +10 |
| D | 130 | 145 | yes | +15 |
| E | 50 | 60 | no | +10 |
| F | 80 | 85 | no | +5 |
| G | 60 | 75 | no | +15 |
| H | 90 | 100 | no | +10 |

**The table as the owner sees it** (half of the table is always missing):

| Customer | Offer received | $Y(0)$ observed | $Y(1)$ observed |
|---|---|---:|---:|
| A | yes | ? | 120 |
| B | yes | ? | 165 |
| C | yes | ? | 190 |
| D | yes | ? | 145 |
| E | no | 50 | ? |
| F | no | 80 | ? |
| G | no | 60 | ? |
| H | no | 90 | ? |

```python hide
import itertools
import numpy as np
import pandas as pd

customers = pd.DataFrame({
    "customer": list("ABCDEFGH"),
    "y0": [100, 150, 180, 130, 50, 80, 60, 90],      # spend WITHOUT the offer ($)
    "y1": [120, 165, 190, 145, 60, 85, 75, 100],     # spend WITH the offer ($)
    "offer": [1, 1, 1, 1, 0, 0, 0, 0],               # what the owner decided
})
customers["effect"] = customers["y1"] - customers["y0"]
print("The table as God sees it:")
print(customers.to_string(index=False))
print()
print("The table as the owner sees it (half of the table is always missing):")
seen = customers.assign(y0=customers["y0"].where(customers["offer"] == 0),
                        y1=customers["y1"].where(customers["offer"] == 1))
print(seen[["customer", "offer", "y0", "y1"]].to_string(index=False))
```
<!--output-->
```text
The table as God sees it:
customer  y0  y1  offer  effect
       A 100 120      1      20
       B 150 165      1      15
       C 180 190      1      10
       D 130 145      1      15
       E  50  60      0      10
       F  80  85      0       5
       G  60  75      0      15
       H  90 100      0      10

The table as the owner sees it (half of the table is always missing):
customer  offer   y0    y1
       A      1  NaN 120.0
       B      1  NaN 165.0
       C      1  NaN 190.0
       D      1  NaN 145.0
       E      0 50.0   NaN
       F      0 80.0   NaN
       G      0 60.0   NaN
       H      0 90.0   NaN
```

Let us work out by hand what God knows. The individual effects are $+20,+15,+10,+15$ for the four customers who received the offer (**ATT** $=60/4=15$ dollars), and $+10,+5,+15,+10$ for the other four (**ATU** $=40/4=10$ dollars). Over all eight, the **ATE** is $100/8=12.5$ dollars. Now let us see what the owner does: she compares the **observed** average amounts. With the offer: $(120+165+190+145)/4=155$ dollars; without: $(50+80+60+90)/4=70$ dollars. Her naive difference is therefore $155-70=85$ dollars.

```python hide
ate = customers["effect"].mean()
att = customers.loc[customers["offer"] == 1, "effect"].mean()
atu = customers.loc[customers["offer"] == 0, "effect"].mean()
print(f"ATE = {ate}   ATT = {att}   ATU = {atu}")

observed = np.where(customers["offer"] == 1, customers["y1"], customers["y0"])
mean_offer = observed[customers["offer"] == 1].mean()
mean_no_offer = observed[customers["offer"] == 0].mean()
print(f"\nObserved average spend with offer: {mean_offer}   without offer: {mean_no_offer}")
print(f"Naive difference (what the owner computes): {mean_offer - mean_no_offer}")
```
<!--output-->
```text
ATE = 12.5   ATT = 15.0   ATU = 10.0

Observed average spend with offer: 155.0   without offer: 70.0
Naive difference (what the owner computes): 85.0
```

The naive comparison gives **\$85**, whereas the real effect of the offer is only \$15 for those who received it! Where does the gap come from? It can be proved in two lines.

> 📐 **The selection bias decomposition.** Let $\mu_1=\mathbb E[Y\mid T=1]$ and $\mu_0=\mathbb E[Y\mid T=0]$ be the observed means. Among the treated, we observe $Y(1)$; among the untreated, $Y(0)$. So
>
> $$\mu_1-\mu_0=\mathbb E[Y(1)\mid T=1]-\mathbb E[Y(0)\mid T=0].$$
>
> Add and subtract $\mathbb E[Y(0)\mid T=1]$ (what the treated would have spent **without** the offer, a quantity we cannot observe):
>
> $$\underbrace{\mu_1-\mu_0}_{\text{naive difference}}=\underbrace{\mathbb E[Y(1)-Y(0)\mid T=1]}_{\text{ATT: the effect we care about}}+\underbrace{\mathbb E[Y(0)\mid T=1]-\mathbb E[Y(0)\mid T=0]}_{\text{selection bias}}.$$
>
> The **selection bias** measures how **different the treated and the untreated would have been even without the treatment**.

In our small example, the customers chosen by the owner would have spent on average $(100+150+180+130)/4=140$ dollars *without* the offer, against $(50+80+60+90)/4=70$ dollars for the others: the selection bias is \$70. And $15+70=85$: the decomposition lands back on the naive difference.

```python hide
y0_treated = customers.loc[customers["offer"] == 1, "y0"].mean()
y0_untreated = customers.loc[customers["offer"] == 0, "y0"].mean()
print("Without the offer, the treated would have spent:", y0_treated, "| the untreated spend:", y0_untreated)
print("Selection bias:", y0_treated - y0_untreated)
print("ATT + bias =", att + (y0_treated - y0_untreated), "= naive difference", mean_offer - mean_no_offer)
```
<!--output-->
```text
Without the offer, the treated would have spent: 140.0 | the untreated spend: 70.0
Selection bias: 70.0
ATT + bias = 85.0 = naive difference 85.0
```

> ⚠️ **Remember this equation.** It explains every misleading result in this chapter: a difference between groups is the sum of a **causal** effect and a **selection bias**. The whole art is to make the second term vanish, or to estimate it.

### 7.1.3 Why randomization solves everything

What would make the selection bias vanish? **Without** the treatment, the two groups would have to be alike on average: $\mathbb E[Y(0)\mid T=1]=\mathbb E[Y(0)\mid T=0]$. And there is a way to **guarantee** this: draw lots to decide who receives the offer. If the assignment is random, it is **independent** of everything that characterizes the customers, including their potential outcomes: $T\perp (Y(0),Y(1))$. We then have $\mathbb E[Y(0)\mid T=1]=\mathbb E[Y(0)\mid T=0]=\mathbb E[Y(0)]$, and the selection bias is **zero**:

$$\mu_1-\mu_0=\mathbb E[Y(1)]-\mathbb E[Y(0)]=\text{ATE}.$$

The plain old difference in means is then an **unbiased** estimator of the average effect. No model, no assumption about the shape of the relationship is needed: that is the strength of randomization.

On our eight customers, we can **check** this claim exhaustively. There are $\binom{8}{4}=70$ ways to choose the four customers who receive the offer; if the owner draws one of them at random, all equally likely, the mean of the 70 possible naive differences must land on the ATE.

```python hide
estimates = []
for offer_group in itertools.combinations(range(8), 4):
    T = np.zeros(8, dtype=int)
    T[list(offer_group)] = 1
    y = np.where(T == 1, customers["y1"], customers["y0"])
    estimates.append(y[T == 1].mean() - y[T == 0].mean())
estimates = np.array(estimates)
print(len(estimates), "possible assignments")
print("mean of the 70 naive differences:", estimates.mean(), "  | true ATE:", ate)
print("smallest / largest:", estimates.min(), "/", estimates.max())
```
<!--output-->
```text
70 possible assignments
mean of the 70 naive differences: 12.5   | true ATE: 12.5
smallest / largest: -60.0 / 85.0
```

The mean is exactly the ATE: **on average over the possible draws**, the estimator is right. But any particular experiment is just one draw among the 70, and it can land very far from the truth (the 70 draws give estimates from −\$60 to +\$85: with only eight customers, we can even get the wrong sign). This is why an estimate always comes with a confidence interval, as in Volume I (section 3.3).

Let us move to the scale of a real customer base. The file `ch07-observational.csv` contains 4,000 customers for whom the owner **targeted** the offer, and `ch07-observational-truth.csv` their two potential amounts (information that nobody has in real life). Let us replay the story in two ways: with the owner's actual targeting, and with assignments drawn at random (2,000 draws, with the same proportion of treated customers).

```python hide
obs = pd.read_csv("data/ch07-observational.csv")
truth = pd.read_csv("data/ch07-observational-truth.csv")
d = obs.merge(truth, on="customer_id")
true_ate = (d["y1"] - d["y0"]).mean()
true_att = (d["y1"] - d["y0"])[d["offer"] == 1].mean()
print(f"{len(d)} customers; {d['offer'].mean():.1%} received the offer")
print(f"true ATE = ${true_ate:.2f}   true ATT = ${true_att:.2f}")

naive = d.loc[d["offer"] == 1, "spend"].mean() - d.loc[d["offer"] == 0, "spend"].mean()
print(f"Naive difference with the owner's targeting: ${naive:.2f}")

rng = np.random.default_rng(1)
random_diffs = []
for _ in range(2000):
    T = rng.permutation(d["offer"].to_numpy())           # same proportion of treated, but drawn at random
    y = np.where(T == 1, d["y1"], d["y0"])
    random_diffs.append(y[T == 1].mean() - y[T == 0].mean())
random_diffs = np.array(random_diffs)
print(f"With random assignment: mean {random_diffs.mean():.2f}, standard deviation {random_diffs.std():.2f}")
print(f"  95% of the draws between {np.percentile(random_diffs, 2.5):.1f} and {np.percentile(random_diffs, 97.5):.1f}")
```
<!--output-->
```text
4000 customers; 46.2% received the offer
true ATE = $15.53   true ATT = $16.64
Naive difference with the owner's targeting: $50.50
With random assignment: mean 15.46, standard deviation 2.26
  95% of the draws between 11.1 and 19.9
```

Of these 4,000 customers, 46.2% received the offer. The true effects are **ATE = \$15.53** and ATT = \$16.64. With the owner's targeting, the naive difference is **\$50.50**, more than three times the ATE. With the 2,000 random assignments, the average difference is \$15.46.

![Distribution of the naive difference when the assignment is drawn at random (2,000 draws), compared with the value obtained under the owner's targeting and with the truth.](figures/ch07-randomization.png)

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
INK, MUTED = "#0b0b0b", "#898781"

fig, ax = plt.subplots(figsize=(8.5, 3.6))
ax.hist(random_diffs, bins=40, color=BLUE, alpha=0.85)
ax.axvline(true_ate, color=AQUA, lw=2)
ax.axvline(naive, color=ORANGE, lw=2)
ymax = ax.get_ylim()[1]
ax.text(true_ate + 1, ymax * 0.92, f"truth (ATE) = {true_ate:.1f}", color=AQUA, fontsize=9)
ax.text(naive - 1.5, ymax * 0.92, f"owner's targeting\n= {naive:.1f}", color=ORANGE, fontsize=9, ha="right")
ax.text(random_diffs.mean() + 3, ymax * 0.55, "assignments\ndrawn at random", color=BLUE, fontsize=9)
ax.set_xlabel("difference in average spend ($)")
ax.set_ylabel("number of draws")
ax.set_xlim(0, 60)
ax.grid(axis="x", visible=False)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
plt.savefig("figures/ch07-randomization.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

The 2,000 random assignments (in blue) spread **around the truth**, with a standard deviation of about \$2.3 (95% of the draws fall between 11.1 and 19.9). The owner's targeting, by contrast, gives a result very far away, **well outside** this distribution: it is not sampling luck, it is a systematic **bias**.

> ✅ **Key takeaways (7.1.2 and 7.1.3).** A causal effect compares **two worlds**, only one of which is observed. A difference between groups = causal effect + selection bias. **Randomization** cancels the selection bias *by construction*, without any model.

### 7.1.4 A real experiment: the welcome offer

Good news: for one of her launches, the owner **really** did draw lots. In `customers.csv`, the column `welcome_offer` was assigned by the flip of a coin to each of the 2,000 customers. Let us analyze this experiment the way a data scientist would, in three steps: check the randomization, estimate the effect, interpret.

**Step 1: did the randomization "work"?** Randomization balances the groups *on average*; on a finite sample, some imbalance is possible. We check it with a balance table. To compare variables with different units, we use the **standardized mean difference** (SMD): the difference in means divided by the typical standard deviation,

$$\text{SMD}=\frac{\bar x_1-\bar x_0}{\sqrt{(s_1^2+s_0^2)/2}},$$

and in practice a value below 0.1 in absolute terms is considered good balance.

```python hide
from scipy import stats

c = pd.read_csv("data/customers.csv")
treated = c[c["welcome_offer"] == 1]
control = c[c["welcome_offer"] == 0]
print("group sizes: offer =", len(treated), "| no offer =", len(control))

def smd(x1, x0):
    return (x1.mean() - x0.mean()) / np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)

rows = [("age", smd(treated["age"], control["age"]), treated["age"].mean(), control["age"].mean())]
for category in ["Social", "Website", "Shop"]:
    u1 = (treated["acquisition_channel"] == category).astype(float)
    u0 = (control["acquisition_channel"] == category).astype(float)
    rows.append((f"channel = {category}", smd(u1, u0), u1.mean(), u0.mean()))
for v in sorted(c["city"].unique()):
    u1 = (treated["city"] == v).astype(float)
    u0 = (control["city"] == v).astype(float)
    rows.append((f"city = {v}", smd(u1, u0), u1.mean(), u0.mean()))
balance = pd.DataFrame(rows, columns=["variable", "SMD", "mean offer", "mean control"]).round(3)
print(balance.to_string(index=False))
print()
print("p-value (Welch) for age:", round(stats.ttest_ind(treated["age"], control["age"], equal_var=False).pvalue, 3))
print("p-value (chi-squared) for channel:", round(stats.chi2_contingency(pd.crosstab(c["acquisition_channel"], c["welcome_offer"]))[1], 3))
print("p-value (chi-squared) for city:", round(stats.chi2_contingency(pd.crosstab(c["city"], c["welcome_offer"]))[1], 3))
```
<!--output-->
```text
group sizes: offer = 1015 | no offer = 985
           variable    SMD  mean offer  mean control
                age -0.068      35.397        36.114
   channel = Social  0.020       0.413         0.403
  channel = Website  0.029       0.347         0.333
     channel = Shop -0.054       0.240         0.264
city = Another city -0.021       0.147         0.154
      city = City A  0.016       0.106         0.102
      city = City B -0.011       0.124         0.128
      city = City C -0.012       0.139         0.143
      city = City D -0.011       0.167         0.171
      city = City E  0.032       0.317         0.303

p-value (Welch) for age: 0.128
p-value (chi-squared) for channel: 0.473
p-value (chi-squared) for city: 0.976
```

The draw gave 1,015 customers with the offer and 985 without. All the SMDs are well below 0.1 in absolute value (the largest, −0.068, is for age: 35.4 years on average with the offer, 36.1 without): the two groups look alike on everything we observe. The tests give p-values of 0.13 (age, Welch's test), 0.47 (channel, chi-squared) and 0.98 (city, chi-squared): nothing significant. Significance tests are **secondary** here: lots were drawn, so any difference is due to chance by construction, and there is no point in "testing" the hypothesis that chance is random. (If we did test dozens of variables at 5%, we would expect to find a few "significant differences" by pure luck: this is the multiple testing problem of Volume I, section 3.5.5.)

**Step 2: estimate the effect.** For repurchase within 12 months (a binary variable), the estimator of the average effect is the difference in proportions $\hat p_1-\hat p_0$, and its Wald confidence interval is the one from section 3.4.5 of Volume I:

$$\hat p_1-\hat p_0\pm1.96\sqrt{\frac{\hat p_1(1-\hat p_1)}{n_1}+\frac{\hat p_0(1-\hat p_0)}{n_0}}.$$

```python hide
n1, n0 = len(treated), len(control)
p1, p0 = treated["repurchase_12m"].mean(), control["repurchase_12m"].mean()
ate_repurchase = p1 - p0
se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
print(f"repurchase with offer: {p1:.3f}   without offer: {p0:.3f}")
print(f"average effect: {ate_repurchase:.3f}  (95% CI: {ate_repurchase - 1.96 * se:.3f} to {ate_repurchase + 1.96 * se:.3f})")
print(f"relative effect: {ate_repurchase / p0:+.1%}   | one more offer = {ate_repurchase:.3f} more repurchases on average,")
print(f"that is, about 1 more customer buying again for every {1 / ate_repurchase:.1f} offers sent")
```
<!--output-->
```text
repurchase with offer: 0.569   without offer: 0.448
average effect: 0.122  (95% CI: 0.078 to 0.165)
relative effect: +27.2%   | one more offer = 0.122 more repurchases on average,
that is, about 1 more customer buying again for every 8.2 offers sent
```

**Result.** 56.9% of the customers with the offer buy again within the year, against 44.8% without it: the average effect is **+12.2 points** (95% confidence interval: 7.8 to 16.5 points), that is +27% in relative terms, or about one more repurchase for every 8 offers sent.

Same question with a logistic model (chapter 2, section 2.2). Careful: the regression coefficient is a **log odds ratio**, not a difference in probabilities. To get back to a difference in probabilities, we compute the **average marginal effect**:

```python
import statsmodels.formula.api as smf

logit = smf.logit("repurchase_12m ~ welcome_offer", data=c).fit(disp=0)
marg = logit.get_margeff(dummy=True).summary_frame()     # dummy=True: true difference in probabilities 1 - 0
print(marg[["dy/dx", "Conf. Int. Low", "Cont. Int. Hi."]].round(3).to_string())
```
<!--output-->
```text
               dy/dx  Conf. Int. Low  Cont. Int. Hi.
welcome_offer  0.122           0.078           0.165
```
```python hide
print("coefficient (log-odds):", round(logit.params["welcome_offer"], 3), "| odds ratio:", round(np.exp(logit.params["welcome_offer"]), 2))
```
<!--output-->
```text
coefficient (log-odds): 0.49 | odds ratio: 1.63
```

The coefficient is 0.49 (odds ratio 1.63) and the average marginal effect is 0.122, with the same interval as above: the two approaches agree. This is expected: with a single binary explanatory variable, the logistic model is "saturated" and reproduces the two proportions exactly; the option `dummy=True` asks for the true difference in probabilities between $T=1$ and $T=0$, not a derivative. For annual spend, a continuous and skewed variable, we compare the means with Welch's test from Volume I (section 3.4.3). Result: \$243.5 of average spend with the offer against \$250.5 without, an effect of −\$7.0 (95% confidence interval: −\$33.1 to +\$19.0; p = 0.60).

```python hide
d1, d0 = treated["annual_spend"], control["annual_spend"]
res = stats.ttest_ind(d1, d0, equal_var=False)
ci = res.confidence_interval(0.95)
print(f"average spend with offer: ${d1.mean():.1f}   without offer: ${d0.mean():.1f}")
print(f"average effect: {d1.mean() - d0.mean():+.1f} $  (95% CI: {ci.low:.1f} to {ci.high:.1f})   p = {res.pvalue:.2f}")
```
<!--output-->
```text
average spend with offer: $243.5   without offer: $250.5
average effect: -7.0 $  (95% CI: -33.1 to 19.0)   p = 0.60
```

We can also **adjust** the estimate for covariates. In a randomized experiment, the purpose is not to correct a bias (there is none) but to gain **precision**: covariates that explain the outcome reduce the residual noise. Here the gain is negligible: the effect moves from 0.122 to 0.121 and the standard error from 0.0222 to 0.0221 (age, channel and city explain very little of repurchase).

```python hide
simple = smf.ols("repurchase_12m ~ welcome_offer", data=c).fit(cov_type="HC1")
adjusted = smf.ols("repurchase_12m ~ welcome_offer + age + C(acquisition_channel) + C(city)", data=c).fit(cov_type="HC1")
for name, m in [("without covariates", simple), ("with covariates   ", adjusted)]:
    b, s = m.params["welcome_offer"], m.bse["welcome_offer"]
    print(f"{name}: effect = {b:.3f}   standard error = {s:.4f}   95% CI = [{b - 1.96 * s:.3f}, {b + 1.96 * s:.3f}]")
```
<!--output-->
```text
without covariates: effect = 0.122   standard error = 0.0222   95% CI = [0.078, 0.165]
with covariates   : effect = 0.121   standard error = 0.0221   95% CI = [0.077, 0.164]
```

**Step 3: interpret, and reveal the truth.** The offer clearly raises the probability of repurchase, by about 12 percentage points (57% repurchase with the offer, against 45% without), while we detect **no effect on annual spend** (the confidence interval contains 0 very comfortably). Since the data are simulated, we can compare with the truth. In the simulation model, the offer adds **0.55** to the log-odds of repurchase and plays no role at all in the number of orders or the order value. The average effect on the probability scale is obtained by averaging the difference $\text{expit}(\eta+0.55)-\text{expit}(\eta)$ over the simulated population:

```python hide
rng = np.random.default_rng(1)
N = 400_000
age = np.clip(np.round(rng.normal(36, 11, N)), 18, 75)
channel = rng.choice(["Social", "Website", "Shop"], N, p=[0.40, 0.35, 0.25])
z = rng.normal(size=(N, 2))
F1 = z[:, 0]                                    # latent factors of the simulator (correlation 0.3)
F2 = 0.3 * z[:, 0] + np.sqrt(1 - 0.3 ** 2) * z[:, 1]
eta = -0.35 + 0.45 * F1 + 0.35 * F2 - 0.015 * (age - 36) + 0.3 * (channel == "Shop")
expit = lambda x: 1 / (1 + np.exp(-x))
print(f"true average effect on the probability of repurchase: {(expit(eta + 0.55) - expit(eta)).mean():.4f}")
print("true effect on annual spend: 0 (by construction of the simulator)")
```
<!--output-->
```text
true average effect on the probability of repurchase: 0.1239
true effect on annual spend: 0 (by construction of the simulator)
```

The experimental estimate (0.122) is very close to the truth (0.124), and the confidence interval contains it. Notice also what the experiment does **not** say: it gives the *average* effect; it does not say for whom the offer works best, nor *why* it works. And if we search ten subgroups for an effect, we fall back into the multiple testing trap.

> ⚠️ **Absence of evidence is not evidence of absence.** The confidence interval for the effect on spend goes from about −\$33 to +\$19, for an average spend of about \$247: it rules out a massive effect, but not an effect of a few tens of dollars (around ten percent of spend) in either direction. What we can honestly say is: "this experiment did not detect an effect on annual spend". Here, we know that the effect really is zero; in real life, we would not. What matters for the decision is the **width** of the interval.

> ✅ **Key takeaways (7.1.4).** A randomized experiment is simple to analyze: balance table, difference in means, confidence interval. Adjusting for covariates is optional and improves precision. Everything else in this chapter serves to *approach* this result when drawing lots was not possible.

### 7.1.5 When we cannot draw lots: causal graphs

Many causal questions do not lend themselves to an experiment: we cannot choose at random which city a customer lives in, nor redo the past. We then have to **reason** about how the data were produced. The standard tool is the **directed acyclic graph** (DAG), popularized by Judea Pearl: each variable is a **node**, and an **arrow** $A\to B$ means "$A$ has a direct causal influence on $B$". It is acyclic: no variable can be its own cause by following the arrows.

A graph is an **assumption about the world**, not a conclusion drawn from the data. But this assumption is explicit, open to debate, and it determines very precisely **which variables to adjust for, and which ones you must not adjust for**. Three elementary structures are enough to understand any graph.

```python hide
def dag(ax, positions, edges, title="", dashed=(), styles=None, xlim=(-0.5, 2.5), ylim=(-0.6, 1.4)):
    """Draws a DAG: rounded boxes, and arrows that stop exactly at the edge of the boxes."""
    styles = styles or {}
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    ax.set_title(title, fontsize=10.5)
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    half = {}                                              # half-width and half-height of each box, in points
    for name, (x, y) in positions.items():
        t = ax.text(x, y, name, ha="center", va="center", fontsize=10, zorder=3,
                    bbox=dict(boxstyle="round,pad=0.4", fc="#cde2fb", ec=BLUE, lw=1.2))
        e = t.get_window_extent(renderer)
        half[name] = (e.width * 72 / fig.dpi / 2 + 6, e.height * 72 / fig.dpi / 2 + 6)
    for a, b in edges:
        pa, pb = ax.transData.transform(positions[a]), ax.transData.transform(positions[b])
        dx, dy = (pb - pa) * 72 / fig.dpi                  # direction of the arrow, in points
        length = np.hypot(dx, dy)

        def edge(name):                                    # distance from the center to the edge of the box, along the arrow
            w, h = half[name]
            return min(w / abs(dx) if dx else np.inf, h / abs(dy) if dy else np.inf) * length + 2

        color, width = styles.get((a, b), (INK, 1.5))
        ax.annotate("", xy=positions[b], xytext=positions[a], zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=width, shrinkA=edge(a), shrinkB=edge(b),
                                    linestyle="--" if (a, b) in dashed else "-"))


fig, axes = plt.subplots(1, 3, figsize=(11, 3.1))
fig.subplots_adjust(left=0.01, right=0.99, wspace=0.05, top=0.88)      # layout fixed BEFORE drawing
dag(axes[0], {"Offer": (0, 0.4), "Code used": (1, 0.4), "Spend": (2, 0.4)},
    [("Offer", "Code used"), ("Code used", "Spend")], "Chain: mediator")
dag(axes[1], {"Engagement": (1, 1.0), "Offer": (0, 0.0), "Spend": (2, 0.0)},
    [("Engagement", "Offer"), ("Engagement", "Spend"), ("Offer", "Spend")], "Fork: confounding",
    dashed={("Offer", "Spend")})
dag(axes[2], {"Quality": (0, 1.0), "Appeal": (2, 1.0), "Kept in the catalog": (1, 0.0)},
    [("Quality", "Kept in the catalog"), ("Appeal", "Kept in the catalog")], "Collision: collider")
plt.savefig("figures/ch07-dag-structures.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![The three elementary structures of a causal graph: the chain (the cause acts through a mediator), the fork (a common cause creates an association), the collider (two causes of the same effect).](figures/ch07-dag-structures.png)

- **The chain** $A\to M\to B$: $A$ acts on $B$ **through** $M$ (the mediator). Example: the offer encourages customers to *use the code*, which makes them spend. $A$ and $B$ are associated; if we **hold** $M$ **fixed**, the association disappears (the path is blocked).
- **The fork** $A\leftarrow C\to B$: $C$ is a **common cause** (a *confounder*). It creates an association between $A$ and $B$ **without** either of them acting on the other. Example: engagement leads the owner to send the offer *and* makes the customer spend. If we **hold** $C$ **fixed**, the association disappears.
- **The collider** $A\to K\leftarrow B$: $K$ is a **common effect**. $A$ and $B$ are **independent**, and become associated only if we **hold** $K$ **fixed**: a surprise worth remembering, which we illustrate below.

In the first two cases, holding a variable fixed blocks the path; in the third, on the contrary, **holding it fixed is what creates the problem**. This is why the rule "let us adjust for everything we have" is not good enough. For each structure, we will now **simulate** the phenomenon and look at what the regression does.

### 7.1.6 The fork: confounding and Simpson's paradox

Back to numbers we can work out by hand. The owner sent the offer to 120 customers and not to 120 others, and observes repurchase within 12 months. The customers come from two channels: the **shop** (very loyal customers, high repurchase rate) and **Social** (customers from social media, more volatile). The owner sent the offer mostly to customers from social media, the ones she "wanted to win over".

| Channel | Offer sent | Customers | Repurchases | Rate |
|---|---|---|---|---|
| Shop | yes | 20 | 18 | 90% |
| Shop | no | 100 | 80 | 80% |
| Social | yes | 100 | 40 | 40% |
| Social | no | 20 | 6 | 30% |
| **Total** | **yes** | **120** | **58** | **48.3%** |
| **Total** | **no** | **120** | **86** | **71.7%** |

Read the last two rows: **overall**, the customers who received the offer buy again *less* (48% against 72%). But look at each channel: in the shop, the offer takes the rate from 80% to 90%; on Social, from 30% to 40%. The offer **improves** repurchase by **10 points in each channel**. How can the total say the opposite? Because the offer was sent mostly to the channel where people rarely buy again: most of the "treated" are customers from social media, who would have repurchased little anyway. This is **Simpson's paradox**, which is a paradox only if we forget the fork *Channel → Offer*, *Channel → Repurchase*.

So what is the right answer? The one that **compares within the same channel**, then averages. The average effect (ATE) is computed by **standardization**: we weight the effect in each channel by the share of that channel in the whole population (here 120 customers out of 240 in each channel, or 50%): $0.5\times10\%+0.5\times10\%=10$ points. Let us check it by calculation, then with a logistic regression.

```python hide
simpson = pd.DataFrame({
    "channel": ["Shop", "Shop", "Social", "Social"],
    "offer": [1, 0, 1, 0],
    "customers": [20, 100, 100, 20],
    "repurchases": [18, 80, 40, 6],
})
simpson["rate"] = simpson["repurchases"] / simpson["customers"]
overall = simpson.groupby("offer")[["customers", "repurchases"]].sum()
print("overall:", (overall["repurchases"] / overall["customers"]).round(3).to_dict())

by_channel = simpson.pivot(index="channel", columns="offer", values="rate")
by_channel["effect"] = by_channel[1] - by_channel[0]
weights = simpson.groupby("channel")["customers"].sum() / simpson["customers"].sum()
print(by_channel.round(3))
print("channel weights:", weights.round(2).to_dict())
print("standardized effect:", round((by_channel["effect"] * weights).sum(), 3))

# The same thing with a logistic regression on the 240 customers (one row per customer)
rows = pd.DataFrame([{"channel": r.channel, "offer": r.offer, "repurchase": int(k < r.repurchases)}
                     for r in simpson.itertuples() for k in range(r.customers)])
print(len(rows), "customers, overall repurchase rate:", round(rows["repurchase"].mean(), 3))
m_raw = smf.logit("repurchase ~ offer", rows).fit(disp=0)
m_adjusted = smf.logit("repurchase ~ offer + C(channel)", rows).fit(disp=0)
print(f"\noffer coefficient WITHOUT adjusting for channel: {m_raw.params['offer']:+.2f}")
print(f"offer coefficient WITH adjustment for channel  : {m_adjusted.params['offer']:+.2f}")
```
<!--output-->
```text
overall: {0: 0.717, 1: 0.483}
offer      0    1  effect
channel                  
Shop     0.8  0.9     0.1
Social   0.3  0.4     0.1
channel weights: {'Shop': 0.5, 'Social': 0.5}
standardized effect: 0.1
240 customers, overall repurchase rate: 0.6

offer coefficient WITHOUT adjusting for channel: -0.99
offer coefficient WITH adjustment for channel  : +0.56
```

The sign changes: without adjustment, the logistic model concludes that the offer is **harmful** (coefficient −0.99); with the channel, which is the common cause, it finds a **positive** effect (+0.56). The moral: the right analysis **depends on the causal story**, not only on the numbers. The same data, with a different story, could require us *not* to adjust: we illustrate this right away.

> ⚠️ **Simpson's paradox is not an arithmetic oddity.** The same numbers, read with two different causal stories, call for two opposite conclusions. If the channel were a **consequence** of the offer (say the offer brings customers in from another channel), we should *not* adjust for it. This is why no statistical test can decide on its own whether or not to adjust.

### 7.1.7 The chain: do not adjust for a mediator

Another case: the offer acts **through** a mediator. Let us simulate an experiment where the offer is **randomized** and acts in two ways: through the use of the promotional code (an effect of \$30 when the code is used), and through a small direct "goodwill" effect (\$8). The most motivated customers (variable `motivation`, which also influences spend) use the code more often.

```python hide
rng = np.random.default_rng(71)
n = 100_000
motivation = rng.normal(size=n)                               # unobserved in real life
offer = rng.integers(0, 2, n)                                 # randomized
p_code = expit(0.4 + 0.9 * motivation)                        # a code exists only if the offer was received
code_if_offer = rng.random(n) < p_code
code = offer * code_if_offer                                  # mediator: 1 if offer AND code used
noise = rng.normal(0, 25, n)
spend = 100 + 8 * offer + 30 * code + 20 * motivation + noise

# Total effect (from the potential outcomes, with the same noise):
y1 = 100 + 8 + 30 * code_if_offer + 20 * motivation + noise
y0 = 100 + 20 * motivation + noise
print(f"true total effect: ${(y1 - y0).mean():.2f}   (= 8 + 30 x {code_if_offer.mean():.2f}, where {code_if_offer.mean():.0%} of customers use the code if they receive the offer)")

df_m = pd.DataFrame({"spend": spend, "offer": offer, "code": code})
total = smf.ols("spend ~ offer", df_m).fit()
over_adjusted = smf.ols("spend ~ offer + code", df_m).fit()
print(f"without adjusting for the mediator: effect of the offer = {total.params['offer']:.2f}  (standard error {total.bse['offer']:.2f})")
print(f"adjusting for the mediator        : effect of the offer = {over_adjusted.params['offer']:.2f}  (standard error {over_adjusted.bse['offer']:.2f})")

# Why? Among the customers WITHOUT a code, the treated and the untreated do not have the same motivation:
m_treated_no_code = motivation[(offer == 1) & (code == 0)].mean()
m_controls = motivation[offer == 0].mean()
print(f"average motivation, offer received but code not used: {m_treated_no_code:+.2f}   | no offer: {m_controls:+.2f}")
print(f"gap in spend due to this difference in motivation alone: {20 * (m_treated_no_code - m_controls):+.1f} $")
```
<!--output-->
```text
true total effect: $25.47   (= 8 + 30 x 0.58, where 58% of customers use the code if they receive the offer)
without adjusting for the mediator: effect of the offer = 25.62  (standard error 0.22)
adjusting for the mediator        : effect of the offer = -0.80  (standard error 0.26)
average motivation, offer received but code not used: -0.45   | no offer: -0.00
gap in spend due to this difference in motivation alone: -9.0 $
```

Without adjustment, the regression recovers the **total effect** (\$25.6 estimated, \$25.5 true), the figure the owner is after: "what does sending an offer bring in?". When we add the mediator, we get −\$0.8: a figure that is **neither the total effect** (we removed the path through the code) **nor the direct effect** of \$8 that we might think we had isolated.

Why? Among customers without a code, comparing those who received the offer with those who did not means comparing **poorly motivated** customers (those who did not use the code despite the offer) with customers **of average motivation** (everyone who received no offer). The last output shows this gap in motivation, which on its own lowers spend by about \$9 and hides almost exactly the \$8 of the direct effect. Without meaning to, we have opened a biased path.

Remember the golden rule: **never adjust for a variable that is affected by the treatment** (a "post-treatment" variable), unless you are explicitly looking for a direct effect *and* can justify that there is no confounding between the mediator and the outcome.

### 7.1.8 The collider: do not condition on a common effect

The last case is the most surprising. The shop keeps in its catalog the product prototypes that have good **quality** *or* great visual **appeal** (or both): a product that is both ugly and fragile is dropped. Imagine that, in reality, quality and appeal are **perfectly independent**: knowing that a prototype is beautiful says nothing about how sturdy it is.

```python hide
rng = np.random.default_rng(72)
n = 6000
quality = rng.normal(size=n)
appeal = rng.normal(size=n)                                   # independent by construction
score = quality + appeal + rng.normal(0, 0.5, n)
kept = score > 0.8                                            # only the successful prototypes are kept

print(f"quality-appeal correlation, all prototypes : {np.corrcoef(quality, appeal)[0, 1]:+.3f}")
print(f"quality-appeal correlation, products kept  : {np.corrcoef(quality[kept], appeal[kept])[0, 1]:+.3f}")
print(f"({kept.sum()} products kept out of {n})")

# What an analyst would do if they saw ONLY the catalog:
cat = pd.DataFrame({"quality": quality, "appeal": appeal, "kept": kept})
raw = smf.ols("quality ~ appeal", cat).fit()
in_catalog = smf.ols("quality ~ appeal", cat[cat.kept]).fit()
print(f"slope of quality on appeal, all: {raw.params['appeal']:+.3f} | catalog only: {in_catalog.params['appeal']:+.3f}")
```
<!--output-->
```text
quality-appeal correlation, all prototypes : +0.011
quality-appeal correlation, products kept  : -0.479
(1811 products kept out of 6000)
slope of quality on appeal, all: +0.012 | catalog only: -0.494
```

![Left, all the prototypes: no relationship between quality and appeal. Right, only the products kept in the catalog: a negative relationship appears.](figures/ch07-collider.png)

```python hide
fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8), sharex=True, sharey=True)
idx = rng.choice(n, 1500, replace=False)
axes[0].scatter(appeal[idx], quality[idx], s=7, color=BLUE, alpha=0.5)
axes[0].set_title("All prototypes (independent)", fontsize=10.5)
r = kept[idx]
axes[1].scatter(appeal[idx][~r], quality[idx][~r], s=7, color=MUTED, alpha=0.3)
axes[1].scatter(appeal[idx][r], quality[idx][r], s=7, color=ORANGE, alpha=0.7)
axes[1].set_title("Only the products kept (orange) are observed", fontsize=10.5)
for ax in axes:
    ax.set_xlabel("visual appeal")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("quality")
plt.tight_layout()
plt.savefig("figures/ch07-collider.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

Among the 1,811 products **kept** out of 6,000, the correlation is −0.48, whereas it is nil (+0.01) over all of them: to be kept, a less beautiful product has to be sturdier, and vice versa. Yet there is no real link between the two. The effect comes only from the **filter**: we conditioned on a common effect. This mechanism is everywhere: we see only the customers who **answered** the survey (not all do), the companies that **survived**, the patients who were **hospitalized**. When we observe only a population selected by a common effect, we create phantom associations. This situation is also called **selection bias** (in the graph sense), and adding variables does not generally fix it: we must avoid conditioning on the collider, or model the selection.

> ✅ **Key takeaways (7.1.5 to 7.1.8).** A causal graph makes the assumptions explicit. **Fork**: adjust for the common cause (this is how confounding bias is corrected). **Chain**: do not adjust for the mediator if you want the total effect. **Collider**: do not condition on a common effect. None of these rules can be read from the data: they come from **reasoning**.

### 7.1.9 The back-door criterion

These three structures are the building blocks of a general rule, the **back-door criterion**. In a graph, a **path** between $T$ and $Y$ is a sequence of arrows connecting the two, whatever their direction. We distinguish:

- **directed paths** $T\to\cdots\to Y$ (all the arrows point from $T$ toward $Y$): these carry the causal effect;
- **back-door paths**: those that **start with an arrow pointing into $T$** ($T\leftarrow\cdots$); they create a non-causal association (confounding).

A set of variables $S$ **satisfies the back-door criterion** for estimating the effect of $T$ on $Y$ if: (i) no variable in $S$ is a **descendant** of $T$ (no post-treatment variable); (ii) $S$ **blocks** all the back-door paths between $T$ and $Y$. A path is blocked by $S$ if it contains a chain or a fork whose middle node is in $S$, or a collider such that neither the middle node nor any of its descendants is in $S$.

> 📐 **What the criterion guarantees.** If $S$ satisfies the criterion, then, **for a fixed value of $S$**, the treatment is as good as randomly assigned: $Y(t)\perp T\mid S$ (this is the assumption of **conditional ignorability**). Then $\mathbb E[Y(t)\mid S=s]=\mathbb E[Y\mid T=t,S=s]$, and averaging over the population gives the **adjustment formula**:
>
> $$\mathbb E[Y(t)]=\sum_s \mathbb E[Y\mid T=t,\,S=s]\;\mathbb P(S=s),$$
>
> $$\text{ATE}=\sum_s\big(\mathbb E[Y\mid T=1,S=s]-\mathbb E[Y\mid T=0,S=s]\big)\mathbb P(S=s).$$
>
> This is exactly the standardization we did by hand for Simpson's paradox (with $S$ = the channel). If $S$ contains continuous variables, the same principle is written with integrals, and we carry it out by regression, matching or weighting.

Let us apply this to the case study for the rest of the chapter: the welcome offer **targeted** by the owner (file `ch07-observational.csv`). We assume the following graph: age and channel influence engagement; age, channel **and** engagement influence both the decision to send the offer (this is how the owner chooses) and spend; the offer influences spend.

```python
model = smf.ols("spend ~ offer + age + C(channel) + engagement", d).fit()
print(f"estimated effect of the offer, adjusting for age, channel and engagement: ${model.params['offer']:.1f}")
```
<!--output-->
```text
estimated effect of the offer, adjusting for age, channel and engagement: $14.8
```
```python hide
fig, ax = plt.subplots(figsize=(8, 3.6))
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
pos = {"Age": (0, 1.0), "Channel": (0, -0.5), "Engagement": (0.75, 0.25),
       "Offer": (3, 1.0), "Spend": (3, -0.5)}
edges = [("Age", "Engagement"), ("Channel", "Engagement"), ("Age", "Offer"), ("Channel", "Offer"),
         ("Engagement", "Offer"), ("Age", "Spend"), ("Channel", "Spend"), ("Engagement", "Spend"),
         ("Offer", "Spend")]
dag(ax, pos, edges, styles={("Offer", "Spend"): (ORANGE, 2.6)}, xlim=(-0.6, 3.9), ylim=(-1.0, 1.5))
ax.text(3.15, 0.25, "effect to estimate", color=ORANGE, fontsize=9, va="center")
plt.savefig("figures/ch07-dag-study.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![The assumed graph of the observational study: age, channel and engagement are common causes of the offer and of spend.](figures/ch07-dag-study.png)

The back-door paths from *Offer* to *Spend* all go through age, channel or engagement (for example *Offer ← Engagement → Spend*). The set $S=\{\text{age},\text{channel},\text{engagement}\}$ blocks them all, and contains no descendant of the offer: it satisfies the criterion. An incomplete set, such as $\{\text{age},\text{channel}\}$, leaves the path through engagement open. Let us put it to the test by adjusting **step by step** with regression, and comparing with the truth (\$15.5, computed earlier from the potential outcomes).

```python hide-code
models = [
    ("no adjustment", "spend ~ offer"),
    ("+ age", "spend ~ offer + age"),
    ("+ age + channel", "spend ~ offer + age + C(channel)"),
    ("+ age + channel + engagement", "spend ~ offer + age + C(channel) + engagement"),
]
rows = []
for name, formula in models:
    m = smf.ols(formula, d).fit()
    b, s = m.params["offer"], m.bse["offer"]
    rows.append({"adjustment set": name, "estimated effect": b, "CI95 low": b - 1.96 * s, "CI95 high": b + 1.96 * s})
tab = pd.DataFrame(rows).round(1)
print(tab.to_string(index=False))
print(f"\ntruth: ATE = {true_ate:.1f}   ATT = {true_att:.1f}")
```
<!--output-->
```text
              adjustment set  estimated effect  CI95 low  CI95 high
               no adjustment              50.5      46.3       54.7
                       + age              46.1      41.9       50.3
             + age + channel              47.0      42.8       51.2
+ age + channel + engagement              14.8      11.0       18.7

truth: ATE = 15.5   ATT = 16.6
```

There is the lesson in one table: as long as **engagement** is missing, the estimate stays between \$46 and \$51, **about three times** the truth (\$15.5), and adding age and channel, sensible as they may seem, hardly changes anything. As soon as engagement is included, the estimate lands close to the truth, and its confidence interval (11.0 to 18.7) contains it. The **right set** is not "the largest possible" but the one that blocks the confounding paths.

> ⚠️ **Two pitfalls in this example.** (1) The criterion assumes that we have **measured** all the confounders. Here, engagement is observed; if it were not, no adjustment could correct the bias (this is the topic of 7.4). (2) In a linear regression, the offer coefficient is a **weighted** average of the individual effects: when the effect varies from one customer to another (here, it is stronger on Social), it does not coincide exactly with the ATE. This is one reason, among others, to use the methods of section 7.2, which explicitly target the ATE or the ATT.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.5, exercises 7.1 to 7.4 and 7.11.

> ✅ **Key takeaways (7.1).** (1) Causal effect = comparison of two worlds, only one of which is observed. (2) Observed difference = causal effect + selection bias. (3) **Randomization** removes the selection bias. (4) Without randomization, we rely on a **graph** and the back-door criterion: adjust for common causes, **not** for mediators or common effects. (5) No adjustment corrects **unmeasured** confounding.
