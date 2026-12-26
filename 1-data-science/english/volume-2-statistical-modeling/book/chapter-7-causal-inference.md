# Chapter 7: ➕ Causal Inference

> "The data tell you what *goes along with* what. To know what *causes* what, you also need an idea of how the data were made."

> 🧭 **Optional chapter.** This whole chapter is optional: chapters 1 to 6 can be read and understood without it. But if you keep only one "on the job" chapter from this volume, it may well be this one: it is what turns a correct statistical model into a **correct decision**.

Throughout the previous chapters, we asked questions about **prediction** and **association**: "do customers who come from social media spend less?", "how are age and repurchase related?". Linear and generalized linear models answer them very well. But the question the owner is really asking, most of the time, is of another kind:

- "If I send a customer a welcome offer, **will it make them** more likely to buy again?"
- "If I launch an advertising campaign in a given city, **will it increase** orders?"
- "If my customers follow the shop's account on social media, **do they spend more because of it**, or is it simply that my best customers are the ones who follow me?"

These are **causal** questions: they are about what would happen if we **acted**. And the most important lesson of this chapter is this: **no model, however sophisticated, answers a causal question from the data alone. You have to add assumptions about how those data were produced**. The chapter teaches you to state these assumptions (with graphs), to justify them (with randomization, when you can) and to put them to work (when you cannot).

## The path of this chapter

- **7.1 Thinking in causes**: potential outcomes (the "fundamental problem"), why **randomization** solves everything, a real experiment on the welcome offer, then **causal graphs** (DAGs) and their three basic structures (fork, chain, collider), Simpson's paradox, and the back-door criterion.
- **7.2 Propensity scores**: when we cannot randomize but we do observe the reasons behind the choice: matching, weighting, the doubly robust estimator.
- **7.3 Difference-in-differences**: a campaign launched in some cities only; comparing the change in the treated cities with the change in the control cities.
- **7.4 Instrumental variables**: when the confounding is **not observed**, a random "nudge" can save the analysis; with an honest overview of the limits of all these methods.
- **The workbook**: each section ends with a `📒` pointer to applications and solved exercises, gathered in the volume's *Workbook of exercises and applications*.

> 🧭 **How to work with this chapter.** It relies on a very particular device: **we simulate the data ourselves**. The great advantage is that we know the **true** value of every effect, so we can check honestly whether each method recovers it. In real life this will never be the case: that is precisely why causal reasoning is hard. For each method, we will therefore start by pretending that we do not know the truth, and then we will **reveal** it. Keep in mind that this simulation is a magnifying glass for learning, not a guarantee: a method that recovers the truth in a clean simulation is not infallible on real data.

> 📦 **The data of this chapter.**
>
> - `data/customers.csv` (2,000 customers, presented in the introduction to the volume): it contains the variable `welcome_offer`, **assigned at random**. This is a genuine randomized experiment (section 7.1.4).
> - `data/ch07-observational.csv` (4,000 customers): a **non-randomized** version of the same story, in which the owner chose who would receive the offer (sections 7.1.3, 7.1.9 and 7.2). The file `ch07-observational-truth.csv` contains the "potential outcomes" that nobody can observe in practice; we will open it only to check our answers.
> - `data/ch07-city-panel.csv`: 20 cities followed for 24 months around an advertising campaign (section 7.3).
> - `data/ch07-iv.csv` (5,000 customers): a study of the link between following the shop's social media account and spending (section 7.4).
>
> The `ch07-*` files are produced by `build/sim_ch07.py` (fixed seeds). The complete analyses, with their code, are in the workbook (applications 7.1 to 7.9); this chapter gives their results and the reasoning.

> 💡 **A notation convention.** Throughout the chapter, $T$ denotes the **treatment** (what we decide: 1 = offer received, 0 = no offer), $Y$ the **observed outcome** (what we measure: spend, repurchase…) and $X$ the **covariates** (what we know about the customer before the treatment: age, channel, engagement…). In Volume I, sections 3.3 to 3.5 (confidence intervals, tests, multiple testing) are the statistical prerequisites; chapter 2 of this volume (section 2.2, logistic regression) is used for propensity scores.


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


Let us work out by hand what God knows. The individual effects are $+20,+15,+10,+15$ for the four customers who received the offer (**ATT** $=60/4=15$ dollars), and $+10,+5,+15,+10$ for the other four (**ATU** $=40/4=10$ dollars). Over all eight, the **ATE** is $100/8=12.5$ dollars. Now let us see what the owner does: she compares the **observed** average amounts. With the offer: $(120+165+190+145)/4=155$ dollars; without: $(50+80+60+90)/4=70$ dollars. Her naive difference is therefore $155-70=85$ dollars.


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


> ⚠️ **Remember this equation.** It explains every misleading result in this chapter: a difference between groups is the sum of a **causal** effect and a **selection bias**. The whole art is to make the second term vanish, or to estimate it.

### 7.1.3 Why randomization solves everything

What would make the selection bias vanish? **Without** the treatment, the two groups would have to be alike on average: $\mathbb E[Y(0)\mid T=1]=\mathbb E[Y(0)\mid T=0]$. And there is a way to **guarantee** this: draw lots to decide who receives the offer. If the assignment is random, it is **independent** of everything that characterizes the customers, including their potential outcomes: $T\perp (Y(0),Y(1))$. We then have $\mathbb E[Y(0)\mid T=1]=\mathbb E[Y(0)\mid T=0]=\mathbb E[Y(0)]$, and the selection bias is **zero**:

$$\mu_1-\mu_0=\mathbb E[Y(1)]-\mathbb E[Y(0)]=\text{ATE}.$$

The plain old difference in means is then an **unbiased** estimator of the average effect. No model, no assumption about the shape of the relationship is needed: that is the strength of randomization.

On our eight customers, we can **check** this claim exhaustively. There are $\binom{8}{4}=70$ ways to choose the four customers who receive the offer; if the owner draws one of them at random, all equally likely, the mean of the 70 possible naive differences must land on the ATE.


The mean is exactly the ATE: **on average over the possible draws**, the estimator is right. But any particular experiment is just one draw among the 70, and it can land very far from the truth (the 70 draws give estimates from −\$60 to +\$85: with only eight customers, we can even get the wrong sign). This is why an estimate always comes with a confidence interval, as in Volume I (section 3.3).

Let us move to the scale of a real customer base. The file `ch07-observational.csv` contains 4,000 customers for whom the owner **targeted** the offer, and `ch07-observational-truth.csv` their two potential amounts (information that nobody has in real life). Let us replay the story in two ways: with the owner's actual targeting, and with assignments drawn at random (2,000 draws, with the same proportion of treated customers).


Of these 4,000 customers, 46.2% received the offer. The true effects are **ATE = \$15.53** and ATT = \$16.64. With the owner's targeting, the naive difference is **\$50.50**, more than three times the ATE. With the 2,000 random assignments, the average difference is \$15.46.

![Distribution of the naive difference when the assignment is drawn at random (2,000 draws), compared with the value obtained under the owner's targeting and with the truth.](figures/ch07-randomization.png)


The 2,000 random assignments (in blue) spread **around the truth**, with a standard deviation of about \$2.3 (95% of the draws fall between 11.1 and 19.9). The owner's targeting, by contrast, gives a result very far away, **well outside** this distribution: it is not sampling luck, it is a systematic **bias**.

> ✅ **Key takeaways (7.1.2 and 7.1.3).** A causal effect compares **two worlds**, only one of which is observed. A difference between groups = causal effect + selection bias. **Randomization** cancels the selection bias *by construction*, without any model.

### 7.1.4 A real experiment: the welcome offer

Good news: for one of her launches, the owner **really** did draw lots. In `customers.csv`, the column `welcome_offer` was assigned by the flip of a coin to each of the 2,000 customers. Let us analyze this experiment the way a data scientist would, in three steps: check the randomization, estimate the effect, interpret.

**Step 1: did the randomization "work"?** Randomization balances the groups *on average*; on a finite sample, some imbalance is possible. We check it with a balance table. To compare variables with different units, we use the **standardized mean difference** (SMD): the difference in means divided by the typical standard deviation,

$$\text{SMD}=\frac{\bar x_1-\bar x_0}{\sqrt{(s_1^2+s_0^2)/2}},$$

and in practice a value below 0.1 in absolute terms is considered good balance.


The draw gave 1,015 customers with the offer and 985 without. All the SMDs are well below 0.1 in absolute value (the largest, −0.068, is for age: 35.4 years on average with the offer, 36.1 without): the two groups look alike on everything we observe. The tests give p-values of 0.13 (age, Welch's test), 0.47 (channel, chi-squared) and 0.98 (city, chi-squared): nothing significant. Significance tests are **secondary** here: lots were drawn, so any difference is due to chance by construction, and there is no point in "testing" the hypothesis that chance is random. (If we did test dozens of variables at 5%, we would expect to find a few "significant differences" by pure luck: this is the multiple testing problem of Volume I, section 3.5.5.)

**Step 2: estimate the effect.** For repurchase within 12 months (a binary variable), the estimator of the average effect is the difference in proportions $\hat p_1-\hat p_0$, and its Wald confidence interval is the one from section 3.4.5 of Volume I:

$$\hat p_1-\hat p_0\pm1.96\sqrt{\frac{\hat p_1(1-\hat p_1)}{n_1}+\frac{\hat p_0(1-\hat p_0)}{n_0}}.$$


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

The coefficient is 0.49 (odds ratio 1.63) and the average marginal effect is 0.122, with the same interval as above: the two approaches agree. This is expected: with a single binary explanatory variable, the logistic model is "saturated" and reproduces the two proportions exactly; the option `dummy=True` asks for the true difference in probabilities between $T=1$ and $T=0$, not a derivative. For annual spend, a continuous and skewed variable, we compare the means with Welch's test from Volume I (section 3.4.3). Result: \$243.5 of average spend with the offer against \$250.5 without, an effect of −\$7.0 (95% confidence interval: −\$33.1 to +\$19.0; p = 0.60).


We can also **adjust** the estimate for covariates. In a randomized experiment, the purpose is not to correct a bias (there is none) but to gain **precision**: covariates that explain the outcome reduce the residual noise. Here the gain is negligible: the effect moves from 0.122 to 0.121 and the standard error from 0.0222 to 0.0221 (age, channel and city explain very little of repurchase).


**Step 3: interpret, and reveal the truth.** The offer clearly raises the probability of repurchase, by about 12 percentage points (57% repurchase with the offer, against 45% without), while we detect **no effect on annual spend** (the confidence interval contains 0 very comfortably). Since the data are simulated, we can compare with the truth. In the simulation model, the offer adds **0.55** to the log-odds of repurchase and plays no role at all in the number of orders or the order value. The average effect on the probability scale is obtained by averaging the difference $\text{expit}(\eta+0.55)-\text{expit}(\eta)$ over the simulated population:


The experimental estimate (0.122) is very close to the truth (0.124), and the confidence interval contains it. Notice also what the experiment does **not** say: it gives the *average* effect; it does not say for whom the offer works best, nor *why* it works. And if we search ten subgroups for an effect, we fall back into the multiple testing trap.

> ⚠️ **Absence of evidence is not evidence of absence.** The confidence interval for the effect on spend goes from about −\$33 to +\$19, for an average spend of about \$247: it rules out a massive effect, but not an effect of a few tens of dollars (around ten percent of spend) in either direction. What we can honestly say is: "this experiment did not detect an effect on annual spend". Here, we know that the effect really is zero; in real life, we would not. What matters for the decision is the **width** of the interval.

> ✅ **Key takeaways (7.1.4).** A randomized experiment is simple to analyze: balance table, difference in means, confidence interval. Adjusting for covariates is optional and improves precision. Everything else in this chapter serves to *approach* this result when drawing lots was not possible.

### 7.1.5 When we cannot draw lots: causal graphs

Many causal questions do not lend themselves to an experiment: we cannot choose at random which city a customer lives in, nor redo the past. We then have to **reason** about how the data were produced. The standard tool is the **directed acyclic graph** (DAG), popularized by Judea Pearl: each variable is a **node**, and an **arrow** $A\to B$ means "$A$ has a direct causal influence on $B$". It is acyclic: no variable can be its own cause by following the arrows.

A graph is an **assumption about the world**, not a conclusion drawn from the data. But this assumption is explicit, open to debate, and it determines very precisely **which variables to adjust for, and which ones you must not adjust for**. Three elementary structures are enough to understand any graph.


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


The sign changes: without adjustment, the logistic model concludes that the offer is **harmful** (coefficient −0.99); with the channel, which is the common cause, it finds a **positive** effect (+0.56). The moral: the right analysis **depends on the causal story**, not only on the numbers. The same data, with a different story, could require us *not* to adjust: we illustrate this right away.

> ⚠️ **Simpson's paradox is not an arithmetic oddity.** The same numbers, read with two different causal stories, call for two opposite conclusions. If the channel were a **consequence** of the offer (say the offer brings customers in from another channel), we should *not* adjust for it. This is why no statistical test can decide on its own whether or not to adjust.

### 7.1.7 The chain: do not adjust for a mediator

Another case: the offer acts **through** a mediator. Let us simulate an experiment where the offer is **randomized** and acts in two ways: through the use of the promotional code (an effect of \$30 when the code is used), and through a small direct "goodwill" effect (\$8). The most motivated customers (variable `motivation`, which also influences spend) use the code more often.


Without adjustment, the regression recovers the **total effect** (\$25.6 estimated, \$25.5 true), the figure the owner is after: "what does sending an offer bring in?". When we add the mediator, we get −\$0.8: a figure that is **neither the total effect** (we removed the path through the code) **nor the direct effect** of \$8 that we might think we had isolated.

Why? Among customers without a code, comparing those who received the offer with those who did not means comparing **poorly motivated** customers (those who did not use the code despite the offer) with customers **of average motivation** (everyone who received no offer). The last output shows this gap in motivation, which on its own lowers spend by about \$9 and hides almost exactly the \$8 of the direct effect. Without meaning to, we have opened a biased path.

Remember the golden rule: **never adjust for a variable that is affected by the treatment** (a "post-treatment" variable), unless you are explicitly looking for a direct effect *and* can justify that there is no confounding between the mediator and the outcome.

### 7.1.8 The collider: do not condition on a common effect

The last case is the most surprising. The shop keeps in its catalog the product prototypes that have good **quality** *or* great visual **appeal** (or both): a product that is both ugly and fragile is dropped. Imagine that, in reality, quality and appeal are **perfectly independent**: knowing that a prototype is beautiful says nothing about how sturdy it is.


![Left, all the prototypes: no relationship between quality and appeal. Right, only the products kept in the catalog: a negative relationship appears.](figures/ch07-collider.png)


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

![The assumed graph of the observational study: age, channel and engagement are common causes of the offer and of spend.](figures/ch07-dag-study.png)

The back-door paths from *Offer* to *Spend* all go through age, channel or engagement (for example *Offer ← Engagement → Spend*). The set $S=\{\text{age},\text{channel},\text{engagement}\}$ blocks them all, and contains no descendant of the offer: it satisfies the criterion. An incomplete set, such as $\{\text{age},\text{channel}\}$, leaves the path through engagement open. Let us put it to the test by adjusting **step by step** with regression, and comparing with the truth (\$15.5, computed earlier from the potential outcomes).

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


## 7.2 Propensity scores: comparing like with like

> 💡 **Intuition.** The owner did not draw lots; she **chose** who would receive the offer. But by observing how she chose (engagement, age, channel), we can reconstruct, for each customer, the **probability** that they received the offer: their *propensity score*. Two customers who had the **same** probability of receiving the offer, one of whom received it and the other not, are almost like two customers drawn at random: the difference between them is luck. The propensity score sums up in **a single number** everything that guided the choice.

We continue the study of section 7.1.9: the file `ch07-observational.csv`, 4,000 customers, and the back-door criterion, satisfied by the set $S=\{\text{age},\text{channel},\text{engagement}\}$. Regression adjustment gave an estimate close to the truth there. Why go further? For three reasons: regression assumes a particular **shape** for the link between covariates and outcome; it says nothing about the **overlap** between treated and untreated (can we really compare these customers?); and it does not let us target the ATE or the ATT explicitly.

### 7.2.1 Why a score? The curse of dimensionality

The natural idea would be to compare **exact matches**: for each combination of age, channel and engagement, compare the customers who received the offer with those who did not. Let us see what this gives in practice.


With only three covariates, the 4,000 customers scatter over 2,923 cells, and **only 413 of them** contain both a customer with the offer and a customer without it: 1,035 customers, a little over a quarter, can be compared "like for like". The remaining three quarters have no twin in the other group. With ten or twenty covariates, it would be hopeless. This is the **curse of dimensionality**. The **propensity score** of Rosenbaum and Rubin (1983) avoids it:

$$e(x)=\mathbb P(T=1\mid X=x).$$

> 📐 **Why one number is enough: the balancing score theorem.** We make two claims.
>
> **(1) The score balances the covariates.** By definition, $\mathbb P(T=1\mid X)=e(X)$, which is a function of $X$. So once $e(X)$ is fixed, $X$ carries no further information about $T$: $\mathbb P(T=1\mid X,e(X))=e(X)=\mathbb P(T=1\mid e(X))$, that is $T\perp X\mid e(X)$. Among customers with the **same score**, those who received the offer and the others have the **same distribution of covariates**.
>
> **(2) If ignorability holds with $X$, it holds with $e(X)$.** Suppose $T\perp Y(t)\mid X$. Then
> $$\mathbb P\big(T=1\mid Y(t),e(X)\big)=\mathbb E\big[\mathbb P(T=1\mid Y(t),X)\mid Y(t),e(X)\big]=\mathbb E\big[e(X)\mid Y(t),e(X)\big]=e(X),$$
> which does not depend on $Y(t)$: $T\perp Y(t)\mid e(X)$. **Comparing customers with the same score is enough** to remove the confounding bias.
>
> We have therefore replaced a problem in dimension $p$ with a problem in dimension 1. (The price to pay: we have to **estimate** $e(x)$, and everything depends on the quality of that estimate.)

Two assumptions are needed, and you should keep them in mind at every step:

1. **Conditional ignorability** ("no unmeasured confounding"): once $X$ is taken into account, the assignment is as good as random. It **cannot be verified** from the data: it is an assumption about the world, justified by knowledge of the business (the graph of 7.1.9).
2. **Overlap** (*positivity*): $0<e(x)<1$ for all the $x$ we encounter. If one type of customer *never* received the offer, we can say nothing about what would have happened if they had. This assumption, unlike the first, can be **partly checked** on the data.

### 7.2.2 Estimating the score and checking the overlap

The score is a probability that depends on covariates: this is a logistic regression problem (chapter 2, section 2.2). The model must include the variables that guided the assignment.

```python
ps_model = smf.logit("offer ~ age + C(channel) + engagement", data=d).fit(disp=0)
d["ps"] = ps_model.predict(d)            # propensity score of each customer
```

A positive coefficient on engagement and on Social, a negative one on age: the model recovers the way the owner made her choices. The AUC (area under the ROC curve: the probability that a randomly chosen customer with the offer has a higher score than a randomly chosen customer without it) measures how well we can *predict* the assignment: here 0.76, with an average score of 0.57 among customers with the offer against 0.37 among the others. Unlike in a prediction project, **we are not after a perfect score here**: an assignment model that predicted the offer perfectly would, on the contrary, signal a **lack of overlap**.


![Distribution of the estimated propensity score for customers who received the offer and those who did not: the two distributions are shifted, but overlap widely.](figures/ch07-overlap.png)

Customers with the offer have higher scores, which is normal: it is the trace of the targeting. What matters is that **the two histograms overlap** over almost the whole range: for (almost) every customer with the offer, we can find customers without it who resemble them. Checking the bounds, only 22 customers out of 4,000 lie outside the common support (from 0.049 to 0.966): the overlap is good. This is the positivity diagnostic.

> ⚠️ **The most important diagnostic.** Before estimating anything, look at this plot. If the two distributions are almost disjoint, no method will be able to answer, and you have to say so (or restrict the population under study). Scores close to 0 or 1 for many customers mean huge weights and an unstable estimate ahead.

### 7.2.3 Matching

The first method is the most intuitive: for each customer **with** the offer, we look for a customer **without** it who **resembles** them (a similar score), and we compare what they spend. The estimated effect is then the average of these differences. Since we start from the treated, we estimate the **ATT**.

Here is the procedure. We work on the *logit* of the score (which spreads out better than the score itself). For each customer with the offer, we look for the customer without it whose logit is closest, **with replacement** (the same control can be used several times). We impose a **caliper**: we refuse matches that are too far apart (a logit gap above 0.2 standard deviations), otherwise we would be comparing customers who are not alike. The estimated effect is the average difference in spend between each matched treated customer and their control.


Almost all the treated customers (1,843 out of 1,850) found an acceptable neighbor, and the estimate (\$14.4) is of the right order of magnitude against the true ATT (\$16.6), without being exact: how wary should we be? This is the question of uncertainty.

The variance formula is not simple here (the procedure includes estimating the score *and* matching). A common solution is the **bootstrap** (Volume I, section 3.3.5), **redoing the whole procedure** on each resample, so that every source of randomness is taken into account. Strictly speaking, for nearest-neighbor matching the bootstrap is only an approximation: Abadie and Imbens (2008) showed that it can be wrong, even on large samples, and proposed a dedicated variance formula. Read the interval below as an order of magnitude.


The confidence interval, from \$6.6 to \$20.2, contains the truth (16.6) but it is **wide**: the standard error of \$3.7 is almost twice that of the regression. This is typical of nearest-neighbor matching, which compares each treated customer with *only one* control and therefore wastes information.

Above all, let us check that matching really did **make the groups comparable**. We measure the SMD of each covariate **before** and **after** matching (controls are counted as many times as they are used).


Before matching, engagement has an SMD of 0.92 (a considerable gap: the treated are almost one standard deviation more engaged than the controls), and age and the Social channel have SMDs of −0.34 and +0.31; afterwards, all the SMDs are below 0.05 in absolute value. Matching did produce groups that are comparable on what we measured. Note that this diagnostic covers only the **observed** covariates: it says nothing about those we may have forgotten to measure.

### 7.2.4 Inverse probability weighting (IPW)

Matching throws data away (the treated without a neighbor, the controls never used). Another way to make the groups comparable is to **reweight** them: we give more weight to customers who are **unlikely** in their group (a customer with the offer who had little chance of receiving it "represents" many similar customers who did not receive it). This technique, **inverse probability of treatment weighting** (IPW), can be shown by hand.

Imagine two types of customers, 10 of each. Type A customers (young, very engaged) receive the offer with probability $0.8$ (8 out of 10); type B customers, with probability $0.2$ (2 out of 10). The real effect of the offer is $+30$ dollars for both types. The observed average amounts are:

| | Type A ($e=0.8$) | Type B ($e=0.2$) |
|---|---|---|
| with offer | \$200 (8 customers) | \$120 (2 customers) |
| without offer | \$170 (2 customers) | \$90 (8 customers) |

The raw comparison gives

$$\frac{8\times200+2\times120}{10}-\frac{2\times170+8\times90}{10}=184-106=78\text{ dollars},$$

again very far from the real 30, because the treated are mostly of type A. Let us weight each customer by $1/e$ for the treated and $1/(1-e)$ for the controls:

- type A treated: weight $1/0.8=1.25$; type B treated: weight $1/0.2=5$;
- type A controls: weight $1/(1-0.8)=5$; type B controls: weight $1/(1-0.2)=1.25$.

The "weighted population" then has, within each type, **10 treated and 10 controls**: $8\times1.25=10$ and $2\times5=10$ for the treated, and symmetrically for the controls. The confounding bias is gone: the type no longer predicts the assignment.

```python
w = np.where(d["offer"] == 1, 1 / d["ps"], 1 / (1 - d["ps"]))      # IPW weight of each customer
treated, controls = d["offer"] == 1, d["offer"] == 0
ate_ipw = (np.average(d.loc[treated, "spend"], weights=w[treated])
           - np.average(d.loc[controls, "spend"], weights=w[controls]))
print(f"ATE estimated by IPW (normalized version): ${ate_ipw:.2f}")
```
<!--output-->
```text
ATE estimated by IPW (normalized version): $14.36
```

We get \$13.4 with the Horvitz-Thompson estimator and \$14.4 with the normalized version for the ATE (truth: \$15.5), and \$11.8 for the ATT (truth: \$16.6).


The weighted means are, for the treated, $(8\times1.25\times200+2\times5\times120)/20=160$ dollars; for the controls, $(2\times5\times170+8\times1.25\times90)/20=130$ dollars. The difference $160-130=30$ dollars recovers the real effect **exactly**. Here is the general justification.

> 📐 **Why IPW is unbiased.** If ignorability holds with $X$, then
> $$\mathbb E\!\left[\frac{T\,Y}{e(X)}\right]=\mathbb E\!\left[\frac{T\,Y(1)}{e(X)}\right]=\mathbb E\!\left[\mathbb E\!\left[\frac{T}{e(X)}\,\Big|\,X,Y(1)\right]Y(1)\right]=\mathbb E\big[Y(1)\big],$$
> because $\mathbb E[T\mid X,Y(1)]=e(X)$. Likewise $\mathbb E\big[(1-T)Y/(1-e(X))\big]=\mathbb E[Y(0)]$. Hence the (Horvitz-Thompson) estimator of the ATE
> $$\widehat{\text{ATE}}_{\text{IPW}}=\frac1n\sum_i\left(\frac{T_iY_i}{\hat e(X_i)}-\frac{(1-T_i)Y_i}{1-\hat e(X_i)}\right).$$
> In practice, we prefer the **normalized** version (Hájek), which divides by the sum of the weights in each group:
> $$\frac{\sum_i w_iT_iY_i}{\sum_i w_iT_i}-\frac{\sum_i w_i(1-T_i)Y_i}{\sum_i w_i(1-T_i)}.$$
> It is less sensitive to extreme weights. For the ATT, the treated keep a weight of 1 and the controls receive $e/(1-e)$.


First diagnostic for the weights: the **effective sample size**, $n_{\text{eff}}=(\sum w_i)^2/\sum w_i^2$. Very unequal weights mean that a few customers count enormously and that the real information is well below $n$.


The weights are unequal (from 1 to almost 30, with a median around 1.6), but not dramatically so: the effective sample size is about 1,260 for the 1,850 treated and 1,510 for the 2,150 controls, a loss of information of the order of a quarter to a third. The good overlap spares us the worst; if a few weights exceeded 50 or 100, we would truncate them or restrict the population, accepting a slight bias to gain a lot of stability.

Notice that **truncation moved the estimate from \$14.4 to \$17.5**: IPW is sensitive to a few high weights. This is its Achilles heel: an almost unbiased estimator, but **more variable** than regression. Let us measure this variability with the bootstrap, re-estimating the score on each resample.


Both intervals contain the truth. But look at the standard errors: \$2.5 for the ATE and \$3.4 for the ATT, more than the \$2.0 of the regression in 7.1.9. The gap of \$4.8 between the ATT estimated by IPW (11.8) and the true ATT (16.6) is about 1.4 standard errors: nothing abnormal, but a good illustration of the method's limited precision. The ATT is more uncertain than the ATE here, because it relies only on the 1,850 treated customers and on very unequally weighted controls.

The same balance diagnostic as for matching applies, and is displayed in a **Love plot**: one row per covariate, with the SMD before weighting (gray dot) and after (blue dot).


![Love plot: the standardized mean difference of each covariate before and after inverse probability weighting; the gray band marks the ±0.1 interval.](figures/ch07-love.png)

All the covariates, which were clearly imbalanced (engagement above all), fall within the $\pm0.1$ band after weighting: the pseudo-population is balanced.

### 7.2.5 The best of both worlds: the doubly robust estimator

Two strategies, two bets. **Regression adjustment** bets on a good model of the **outcome** ($Y$ given $X$ and $T$). **IPW** bets on a good model of the **assignment** ($T$ given $X$). The **doubly robust** estimator (AIPW, for *augmented* IPW) uses **both**:

$$\widehat{\text{ATE}}_{\text{AIPW}}=\frac1n\sum_i\Big[\hat\mu_1(X_i)-\hat\mu_0(X_i)+\frac{T_i\,(Y_i-\hat\mu_1(X_i))}{\hat e(X_i)}-\frac{(1-T_i)\,(Y_i-\hat\mu_0(X_i))}{1-\hat e(X_i)}\Big],$$

where $\hat\mu_t(x)$ is the estimated expected outcome under treatment $t$. Read the estimator this way: we **impute** the effect with the outcome model ($\hat\mu_1-\hat\mu_0$), then we **correct** the prediction with the weighted residuals of IPW. Its name comes from its remarkable property: the estimator is **consistent if at least one of the two models is correct** (they do not both have to be). It is insurance against misspecification.

> 📐 **Why "doubly"?** If $\hat\mu_t=\mu_t$ (correct outcome model), the residuals $Y-\mu_t(X)$ have mean zero for fixed $X$ and $T$, so the correction term vanishes on average whatever $e$ is, and what remains is $\mathbb E[\mu_1-\mu_0]=\text{ATE}$. If instead $\hat e=e$ (correct score), the correction term compensates exactly for the error of a bad outcome model: $\mathbb E\big[\tfrac{T}{e}(Y-\hat\mu_1)\big]=\mathbb E[Y(1)-\hat\mu_1(X)]$, which cancels the bias of $\hat\mu_1$. In both cases, we recover $\mathbb E[Y(1)]-\mathbb E[Y(0)]$.

Let us test this promise with an **experiment**: we estimate the ATE in four configurations, deliberately spoiling one model, the other, or both. A "bad" outcome model here is one that ignores the covariates (one constant per group); a "bad" assignment model is a constant score (it ignores the targeting).

```text
outcome model assignment model  regression  IPW  doubly robust
      correct          correct        15.0 14.4           14.9
      correct            wrong        15.0 50.5           15.0
        wrong          correct        50.5 14.4           14.3
        wrong            wrong        50.5 50.5           50.5

true ATE: 15.5   (naive difference: 50.5)
```

Let us read the table. When the outcome model is wrong, **regression** fails (it gives the naive difference); when the assignment model is wrong, **IPW** fails; but the **doubly robust** estimator stays close to the truth as soon as **one of the two** is correct, and fails only when **both** are wrong. It is insurance, not a guarantee. Now let us compute the "main" estimate, with its uncertainty from the bootstrap:


We find **\$14.9** (bootstrap standard error \$2.4; 95% confidence interval from \$10.1 to \$19.7), for a truth of \$15.5.

Let us gather all the estimates of the **ATE** and the **ATT** in this section, next to the truth:

```text
             method  estimate  truth
   naive difference      50.5   15.5
 regression (7.1.9)      14.8   15.5
          IPW (ATE)      14.4   15.5
doubly robust (ATE)      14.9   15.5
     matching (ATT)      14.4   16.6
          IPW (ATT)      11.8   16.6
```

Reading the table: all the methods that take engagement into account bring the ATE back toward the truth (between 14.4 and 14.9 against 15.5, whereas the naive difference is at 50.5), and the ATT estimated by matching (14.4) or by IPW (11.8) is lower than the true ATT (16.6) but within the statistical uncertainty of each method. These estimates are not identical, and there is no reason why they should be: each has its own variance and its own assumptions. What matters is that they **converge** on the same order of magnitude, very far from the naive estimate.

> ✅ **Key takeaways (7.2.1 to 7.2.5).** The propensity score sums up the assignment in one number. Three uses: **match**, **weight**, or combine with an outcome model (**doubly robust**). In every case: (1) check the **overlap**, (2) check the **balance** after adjustment (SMD), (3) report the estimate with an interval (bootstrap of the *whole* procedure). These methods correct only the confounding due to **observed** covariates.

### 7.2.6 What the propensity score does not do

Let us end with the most important warning of the section. All the results above relied on the fact that **engagement was observed**. What happens if it is not? Let us redo the analysis while hiding it from all the models, or measuring it only with **noise** (the typical case: an engagement score is only an imperfect reflection of the customer's real enthusiasm).

```text
                                  situation  doubly robust ATE
              engagement measured perfectly               14.9
engagement measured with noise (std dev 15)               32.5
engagement measured with noise (std dev 30)               41.8
engagement measured with noise (std dev 60)               45.6
                    engagement not observed               46.9

true ATE: 15.5
standard deviation of engagement itself: 15.5
```

As engagement is measured less and less well, the estimate, "doubly robust" though it is, **drifts** toward the naive difference. Sophisticated methods do not replace missing information: a poorly measured confounder leaves **residual confounding**. Compare the noise standard deviations (15, 30, 60) with the standard deviation of engagement itself (15.5, last line of the output): with a noise of 15, the measurement contains as much noise as signal, and the estimate is already at \$32.5, halfway between the truth (15.5) and the naive difference (50.5).

One honest question remains: in real life, how do we know that we have measured all the important confounders? **We do not.** All we can do is (1) rely on knowledge of the assignment process ("how did the owner decide?"), (2) run **sensitivity analyses** (how strong would a hidden confounder have to be to cancel the result?), (3) look for situations that sidestep the problem: that is the role of the next two sections.

> ⚠️ **The three classic mistakes with propensity scores.** (1) **Tuning the score to predict well**: the goal is covariate balance, not the AUC. (2) **Including post-treatment variables**, or variables that cause only the treatment (this inflates the variance without correcting the bias). (3) **Forgetting to check the balance** after adjustment. A propensity score analysis without a balance table is incomplete.

> 📒 **Practice.** Workbook, chapter 7: applications 7.6 and 7.7, exercises 7.5 and 7.6.

> ✅ **Key takeaways (7.2).** With ignorability and overlap, we can estimate a causal effect without randomization, **provided we have measured the confounders**. This condition is an assumption about the world, which no diagnostic fully confirms.


## 7.3 Difference-in-differences: how some changed versus how others changed

> 💡 **Intuition.** In July 2025, the owner launches an advertising campaign on social media, but only in eight large cities. Orders go up there. Is it the campaign? Perhaps, but orders also rise as the holidays approach, and these eight cities are larger than the others anyway. Two naive comparisons are tempting: **before versus after** in the treated cities (but summer is not winter), or **treated versus controls** after the campaign (but these cities were already bigger). **Difference-in-differences** (DiD) combines the two to avoid both traps at once: we compare the **change** in the treated cities with the **change** in the control cities.

In the previous section, we needed to observe all the confounders. Here we can make do with much less: an **unobserved** confounder is tolerated, **provided it is constant over time** (the size of a city) or evolves in the same way for both groups (the season). This is the advantage of **panel** data: following the same units before and after.

### 7.3.1 The data, and the calculation by hand

The file `ch07-city-panel.csv` follows 20 cities for 24 months (January 2024 to December 2025), that is 480 observations. Eight of the cities (the large ones) received the campaign from July 2025 onward (`t = 18`). The data are simulated (`build/sim_ch07.py`, function `city_panel`): each city has its own level (the large cities order clearly more than the others), a seasonality common to all (a trough in January, a peak in December) and a growth of 0.4% per month; the campaign multiplies the orders of the treated cities by $e^{0.15}\approx1.16$; the number of orders is a Poisson count.


Before any calculation, we look at the average number of orders per city and per month, in each group, before (`t < 18`) and after (`t ≥ 18`) the launch:


Let us make the three comparisons by hand, from this table:

| | before | after | change |
|---|---|---|---|
| control cities | 30.6 | 36.1 | $+5.5$ |
| treated cities | 46.9 | 63.0 | $+16.1$ |

1. **Before versus after, treated cities only**: $63.0-46.9=+16.1$ orders per month. But this rise mixes the effect of the campaign with that of the season (the second half of the year is busier than the first): we cannot separate them.
2. **Treated versus controls, after**: $63.0-36.1=+26.9$. But the treated cities were already bigger before: a gap of $46.9-30.6=+16.3$ *before* the campaign.
3. **The difference-in-differences**: from the rise in the treated cities (+16.1), we subtract the rise that **the control cities experienced without a campaign** (+5.5):
$$\widehat{\text{DiD}}=\big(\bar Y_{T,\text{after}}-\bar Y_{T,\text{before}}\big)-\big(\bar Y_{C,\text{after}}-\bar Y_{C,\text{before}}\big)=16.1-5.5=+10.6\ \text{orders per month.}$$

The control cities act as a **measure of what would have happened** in the treated cities without the campaign: their natural rise (season, trend) is subtracted.

> 📐 **Why it works: the parallel trends assumption.** Let $Y_{it}(0)$ be the outcome of city $i$ in month $t$ **without** a campaign. The average effect of the campaign on the treated cities (the ATT) is $\mathbb E[Y_{it}(1)-Y_{it}(0)\mid T_i=1]$ after the launch. The term $\mathbb E[Y_{it}(0)\mid T_i=1]$ after the launch cannot be observed (what would have happened without the campaign). DiD approximates it by assuming that, **without the campaign**, the average change in the treated cities would have been **the same** as in the control cities:
> $$\underbrace{\mathbb E[Y_{\text{after}}(0)-Y_{\text{before}}(0)\mid T=1]}_{\text{unobservable}}=\underbrace{\mathbb E[Y_{\text{after}}(0)-Y_{\text{before}}(0)\mid T=0]}_{\text{observable}}.$$
> This is the **parallel trends** assumption. Under this assumption, and if the campaign has no effect **before** its launch (no anticipation), $\widehat{\text{DiD}}$ estimates the ATT. Notice what we do **not** need to assume: that the treated and control cities have the same level (they do not), or that we observe everything that sets them apart.

### 7.3.2 On which scale are the trends parallel?

Let us look at the data before running any regression. Here is the average number of orders per city and per month in each group, in levels (left) and on a logarithmic scale (right).


![Average orders per city and per month, treated cities (orange) and controls (blue), in levels on the left and on a logarithmic scale on the right. The dashed line marks the launch of the campaign.](figures/ch07-did-trends.png)

Before the launch, the two curves follow **the same seasonality** (a trough in January, a peak in December), but at different levels: the treated cities are bigger. The monthly figures are noisy (they are counts), so the effect of the campaign does not jump out of the plot: it has to be **measured**, which is what the next sections do.

Before commenting, let us measure two ways of comparing the groups **before** the launch: by their **gap** in level (treated minus controls) and by their **ratio** (treated divided by controls).


The output answers. Before the launch, the **gap** in level between the two groups varies a lot from month to month (from 5.7 to 24.5 orders, a relative variability of 30%): it widens in the busy months and narrows in the quiet ones. Their **ratio**, by contrast, is much more stable (from 1.25 to 1.77, a relative variability of 9%): the treated cities order about one and a half times as much as the controls, in every season.

This is a crucial point: the parallel trends assumption **depends on the scale**. If the effect of the season is **multiplicative** (proportional to the size of the city: December swells the orders of every city by the same **proportion**), then at each peak a large city gains more than a small one in absolute terms, and the curves **are not parallel in levels**; they are parallel **in logarithms**, where a multiplicative effect becomes additive. That is the case here (and for most revenue figures, whose changes are thought of in percentages).

So let us recompute the DiD **in logarithms**, which amounts to estimating a **relative** effect. The mean of the logarithm of orders goes from 3.369 to 3.537 in the control cities ($+0.168$) and from 3.784 to 4.089 in the treated cities ($+0.305$): the DiD is $0.305-0.168=0.137$ (0.138 without intermediate rounding), a relative effect of $e^{0.138}-1=+14.8\%$.


The campaign is associated with a relative rise of 14.8% in orders in the treated cities. The estimate in levels (10.6 orders per month, about 23% of the 46.9 orders before) and the one in percentages do not tell quite the same story: **the second is more reliable**, because the parallel trends assumption is more plausible on that scale (see the diagnostic above).

### 7.3.3 The fixed effects regression (TWFE)

Comparing means gives no standard error and leaves no room for covariates. We generalize it with a **two-way fixed effects** regression (TWFE): one constant per city (which absorbs the level of each city), one constant per month (which absorbs the season and the common trend), and a variable `campaign` equal to 1 only for a treated city after the launch:

$$\log Y_{it}=\alpha_i+\gamma_t+\tau\,D_{it}+\varepsilon_{it},\qquad D_{it}=\mathbb 1\{i\text{ treated and }t\ge 18\}.$$

The coefficient $\tau$ is the effect of the campaign in logarithms, hence a relative effect of $e^\tau-1$. One important point about inference: the errors of a given city are often **correlated over time** (a city that orders more than expected in January tends to do so again in February), so we compute standard errors **clustered by city** (*cluster-robust*); without them, we risk badly underestimating the uncertainty.

The model is estimated with a single regression line (here on the logarithm of orders):

```python
p["camp"] = ((p["treated_group"] == 1) & (p["t"] >= 18)).astype(int)     # 1 if treated city and after the launch
mod = smf.ols("np.log(orders) ~ camp + C(city) + C(t)", p).fit(
    cov_type="cluster", cov_kwds={"groups": p["cid"]})                    # standard errors clustered by city
print(f"effect = {mod.params['camp']:.3f}   clustered standard error = {mod.bse['camp']:.3f}")
```
<!--output-->
```text
effect = 0.138   clustered standard error = 0.032
```

The effect is 0.138 (95% confidence interval: 0.076 to 0.200), or +14.8%. This coefficient coincides with the DiD computed by hand: **in this simple case** (a single launch date, a complete panel), the fixed effects regression gives back exactly the difference-in-differences of the means. The **Poisson** model (chapter 2, section 2.3), which treats orders as a count instead of taking logarithms, gives a similar result (0.131 with a standard error of 0.028, or +14.0%); it is even preferable when some counts are close to zero (the logarithm of 0 does not exist), which is not the case here.

> ⚠️ **The number of clusters.** We have only **20 cities**: clustered standard errors rest on an asymptotic argument (many clusters) that is only approximate when there are so few. With fewer than about thirty clusters, or few treated clusters (8 here), the confidence interval may be too optimistic; more robust methods exist (cluster bootstrap, permutation tests, section 3.7 of Volume I). Keep in mind that the interval above is an order of magnitude, not a certainty to the last decimal.

### 7.3.4 The event study: looking at the trends before and after

The parallel trends assumption is about the **unobservable** (what would have happened without the campaign), so it cannot be tested directly. But we can examine its **observable implications**: if the treated and control cities were moving in parallel *before* the launch, a model that lets the effect vary month by month should find coefficients **close to zero before** the campaign. This is the **event study**: we replace the single variable `campaign` with one coefficient for each month relative to the launch, taking the month before the launch (`-1`) as the reference.


![Event study: month-by-month coefficients (with 95% confidence intervals). Before the launch, they fluctuate around zero; after it, they sit around the truth.](figures/ch07-did-event-study.png)

Before the launch, the coefficients fluctuate around zero (mean +0.05, and **none** of the 17 confidence intervals excludes zero): **no visible differential trend** between the two groups. After the launch, they average about 0.19 (the truth is 0.15), clearly higher. The intervals are wide: each month taken alone tells us little; it is the **overall pattern** that counts. This plot is **the standard diagnostic** of a DiD, and it should appear in every analysis of this kind. It does not **prove** the assumption (nothing guarantees that the trends would not have diverged *after* the launch for some other reason), but it makes an explanation by a pre-existing trend much less credible.

### 7.3.5 When the trends are not parallel

What happens when the assumption is **false**? Let us add a flaw: the large cities, already more dynamic, grow a little faster than the others on their own (+1% per month, campaign aside). They would therefore have progressed more anyway, and the DiD will credit this gap to the campaign. The simulator has a parameter for this.


![Event studies compared: on the left, the trends are parallel (coefficients close to zero before the launch); on the right, the treated cities were growing faster, and the coefficients are already climbing before the launch.](figures/ch07-did-violation.png)

The result is misleading: the estimated effect (0.315) is about **double** the truth (0.15), with a standard error (0.031) almost identical to that of the flawless case: the confidence interval **excludes the truth**, and nothing in this figure alone says so. But the event study **reveals** it: in the right-hand plot, the coefficients have an **upward slope** well before the launch (on average about −0.12 over the first six months, +0.02 over the last six), and 2 of the 17 pre-launch intervals already exclude zero. This is why we always look at it.

A second diagnostic complements the event study: the **placebo test**. We redo the analysis **on the pre-launch period only**, pretending that the campaign started earlier (say at month 9). Since nothing happened, the "placebo" effect should be close to zero.


When the trends are parallel, the placebo effect (−0.062) cannot be distinguished from zero (its ratio to its standard error is −1.6, below 2 in absolute value). When they are not, the placebo effect (+0.097) is about 2.3 times its standard error: the placebo **raises the alarm**. Note that with a single test and a threshold of 2, the alarm remains a clue, not proof: the placebo of the parallel case already reaches −1.6.

> ⚠️ **What if the trends are not parallel?** Several remedies exist, all at a price. (1) **Add a linear trend specific to each group**: this can be done by adding `treated_group:t` to the regression (we try it below). But it assumes that the differential trend is *linear* and can be extrapolated after the launch. (2) **Choose better controls**: cities comparable in size and dynamics, or a **synthetic control**, which builds a tailor-made control from a weighted combination of cities. (3) **Change the question or the method**. No remedy is automatic; they all rest on other assumptions.


The group trend brings the estimate down from 0.315 to 0.185, which is within statistical uncertainty of the truth (0.150; the gap is 0.035, about half the standard error), but at the cost of a **loss of precision**: the standard error doubles (0.063 instead of 0.031). And on the original data, where this trend was not needed, it only inflates the standard error (0.062 instead of 0.032) and shifts the estimate (0.181 instead of 0.138). This is the typical trade-off between robustness and precision.

### 7.3.6 What DiD does not solve

- **Spillover effects (SUTVA).** If the campaign in a large city also brings in customers from its suburbs (a "control" city), the controls are contaminated and the effect is underestimated. You have to choose controls that are far enough away, or model the spillover.
- **Anticipation.** If customers put off their purchases when the campaign is announced, the months before are already "treated". The event study can show it.
- **A simultaneous shock.** If, on the same date, an event hits *only* the treated cities (a competitor opens in one of them), DiD attributes it to the campaign.
- **Staggered launches.** If the cities are treated on different dates, the TWFE regression above can give a **misleading** result: it sometimes uses *already treated* cities as controls for cities treated later, which distorts the comparison when the effect varies over time. Modern estimators (Callaway and Sant'Anna, Sun and Abraham, among others) correct this problem. We do not present them here (we have a single launch date) and **have not run them**; if your situation is staggered, study them before trusting a simple TWFE regression.
- **The choice of controls.** Here, eight large cities were chosen for the campaign *because they were large*: this does not hurt the DiD as long as growth is unrelated to size. But if the owner had chosen the cities *because they were growing*, the assumption would be false.

**The truth, revealed.** In the simulation, the campaign multiplies orders by $e^{0.15}=1.162$, or +16.2%. The DiD estimate in logarithms is 0.138 (standard error 0.032), or +14.8%: close to the truth, with a confidence interval that contains it. The before/after estimate alone (+16.1 orders, or +34% of the 46.9 orders before) and the treated versus controls comparison alone (63.0 against 36.1 orders, or +75%) would have given relative effects **a little over two times** and **more than four times** the truth, respectively.

> 📒 **Practice.** Workbook, chapter 7: application 7.8, exercises 7.7 and 7.8.

> ✅ **Key takeaways (7.3).** Difference-in-differences compares the **change** in the treated with the change in the controls: it removes stable differences **in level** and **common** shocks. It rests on the unverifiable assumption of **parallel trends** (on the right scale), which we defend with a **plot**, an **event study** and **placebo tests**. Standard errors must be **clustered**, and staggered launches require dedicated methods.


## 7.4 Instrumental variables: a random nudge

> 💡 **Intuition.** The methods of 7.2 and 7.3 require us to **measure** the confounders (or to assume that they are stable over time). But the most formidable confounder is the one we **cannot** measure: a customer's passion for crafts, their taste, their motivation. An **instrumental variable** is an outside lever that pushes the treatment in one direction **without** going through the hidden path. If a random draw gets a few more customers to follow the account, the resulting difference in spend cannot come from their passion: chance knows nothing about it.

### 7.4.1 The problem: following the account, cause or symptom?

The owner notices that customers who **follow** the shop's account on social media spend more. Should she invest in gaining more followers? Everything depends on the direction of causality: does **following** make people spend (through the posts, the promotions, the sense of belonging)? Or do **passionate** customers both follow the account and spend a lot, without one causing the other?

The file `ch07-iv.csv` contains 5,000 customers: their age, their annual spend, whether they follow the account (`follows_account`, a free choice), and one special variable, `reminder`: an e-mail inviting them to follow the account was sent to **a randomly chosen half of the customers**. The data are simulated (`build/sim_ch07.py`, function `iv`); the truth (the real effect of following the account) will be revealed only at the end of the section. In these data, 62.3% of the customers follow the account and 48.8% received the reminder; those who follow the account spend \$109.8 on average, the others \$68.7.


The naive comparison is at work: those who follow the account spend much more. A regression model that adjusts for age (the only observed covariate) hardly changes anything: it estimates the effect of following the account at \$41.9 (standard error \$1.4; 95% confidence interval from \$39.1 to \$44.7).


Nothing in this model warns us that the figure is wrong: the standard error is small, the interval narrow. But it assumes that customers who follow the account and those who do not **differ only by age**, which we have good reasons to dispute. An unmeasured factor, passion, pushes people both to follow and to spend: this is the fork of 7.1.5, with a common cause that **nobody can adjust for**.


![The diagram of an instrumental variable: the instrument Z (a reminder drawn at random) acts on the treatment T, which acts on Y; a hidden cause U acts on both T and Y. There is no direct arrow from Z to Y, nor from U to Z.](figures/ch07-iv-diagram.png)

### 7.4.2 The conditions for a good instrument

The diagram sums up the structure. An **instrument** $Z$ for estimating the effect of $T$ on $Y$ must satisfy three conditions:

1. **Relevance**: $Z$ influences $T$. (The reminder really does get more customers to follow the account.) This condition **can be checked** on the data.
2. **Independence**: $Z$ is independent of the hidden factors $U$ ("as good as randomly drawn"). Here, this is true **by construction**: we drew the reminder at random. When $Z$ is not randomized, it is an assumption you have to defend.
3. **Exclusion**: $Z$ affects $Y$ **only through** $T$ (no direct arrow from $Z$ to $Y$). Here: the reminder makes people spend only because it makes them follow the account. This condition **cannot be checked** on the data: it is an argument based on knowledge of the business. We will see what happens when it is false.

Let us check the first two. Independence first: the random draw should balance the observed covariates, and it does (average age of 36.5 years with the reminder against 36.4 without).


Relevance next: this is the **first stage**, the regression of the treatment on the instrument. We look not only at the coefficient but also at the **$F$ statistic**, which measures the strength of the instrument (we will see why in 7.4.6). Here, 44.1% of the customers without a reminder follow the account against 81.3% with one, a difference of 0.372 (standard error 0.013) and an $F$ statistic of 874.


The reminder massively increases the probability of following the account: the instrument is **very relevant** (an $F$ statistic of several hundred, to be compared with the conventional threshold of 10).

### 7.4.3 The Wald estimator: a ratio of two differences

The idea is simple. The reminder is drawn at random: comparing **with reminder against without reminder** is therefore a clean comparison, as in an experiment (7.1.4). It gives two differences:

- the effect of the reminder on the treatment (**first stage**): $\ \pi=\mathbb E[T\mid Z=1]-\mathbb E[T\mid Z=0]$;
- the effect of the reminder on the outcome (**reduced form**, or *intention to treat*): $\ \rho=\mathbb E[Y\mid Z=1]-\mathbb E[Y\mid Z=0]$.

If the reminder acts on spend **only** through following the account, then $\rho$ is the effect of following multiplied by the proportion of customers whom the reminder got to follow: $\rho=\beta\times\pi$. Hence the Wald estimator:

$$\hat\beta_{\text{Wald}}=\frac{\mathbb E[Y\mid Z=1]-\mathbb E[Y\mid Z=0]}{\mathbb E[T\mid Z=1]-\mathbb E[T\mid Z=0]}=\frac{\rho}{\pi},$$

where, in practice, each expected value is replaced by the mean observed in the sample.

> 📐 **A proof in three lines.** Write the structural model $Y=a+\beta T+\gamma U+\varepsilon$, where $U$ is the hidden factor. Independence and exclusion give $\operatorname{Cov}(Z,U)=0$ and $\operatorname{Cov}(Z,\varepsilon)=0$. So
> $$\operatorname{Cov}(Z,Y)=\beta\operatorname{Cov}(Z,T)+\gamma\underbrace{\operatorname{Cov}(Z,U)}_{=0}+\underbrace{\operatorname{Cov}(Z,\varepsilon)}_{=0}=\beta\operatorname{Cov}(Z,T),$$
> that is
> $$\beta=\frac{\operatorname{Cov}(Z,Y)}{\operatorname{Cov}(Z,T)}.$$
> When $Z$ is binary, this ratio of covariances simplifies to the ratio of the differences in means according to $Z$, namely $\rho/\pi$. The hidden factor **disappears** from the calculation: that is the whole point of the instrument. (We do need $\operatorname{Cov}(Z,T)\ne0$, hence the relevance condition.)

The two differences can be read directly from the means:


By hand: with the reminder, 81% of the customers follow the account against 44% without, so $\pi\approx0.37$; average spend rises by $\rho\approx8.8$ dollars. The ratio gives an effect of following the account of about $8.8/0.372\approx23.7$ dollars, **far below** the \$41.9 of the naive model: a large part of the gap in spend between followers and non-followers came from passion, not from following itself.

### 7.4.4 Two-stage least squares (2SLS)

The Wald estimator generalizes to several covariates and several instruments with **two-stage least squares**:

1. **First stage**: regress the treatment $T$ on the instrument $Z$ and the covariates $W$ (here age); deduce the **part of $T$ explained by the instrument**, $\hat T$;
2. **Second stage**: regress $Y$ on $\hat T$ and $W$.

Since, once $W$ is accounted for, $\hat T$ contains only the variation in $T$ **caused by the instrument** (hence independent of $U$), the coefficient of $\hat T$ is the effect we want. We can write it **by hand**, with the matrix formula

$$\hat\beta=(X^\top P_ZX)^{-1}X^\top P_Zy,\qquad P_Z=Z(Z^\top Z)^{-1}Z^\top,$$

where $P_Z$ is the projector onto the instruments.


The three versions (two successive regressions, matrix formula, estimator $(Z^\top X)^{-1}Z^\top y$) agree exactly: the effect of following is \$23.84, very close to the Wald estimator (\$23.7). **Be careful** with the standard errors: if we simply read the output of a regression of $Y$ on $\hat T$, the standard errors are **wrong**, because the residuals it computes use $\hat T$ instead of the real treatment $T$. The right variance uses the residuals $y-X\hat\beta$ computed with the **real** regressors:

$$\widehat{\operatorname{Var}}(\hat\beta)=\hat\sigma^2\,(X^\top P_ZX)^{-1},\qquad \hat\sigma^2=\frac{\|y-X\hat\beta\|^2}{n-k}.$$


The `statsmodels` library does all this in one line, with the right standard errors:

```python
from statsmodels.sandbox.regression.gmm import IV2SLS

res = IV2SLS(y, X, Z).fit()      # y: spend; X: constant, follows, age; Z: constant, reminder, age
print(f"effect of following = ${res.params[1]:.2f}   standard error = {res.bse[1]:.2f}")
```
<!--output-->
```text
effect of following = $23.84   standard error = 3.80
```

It gives back exactly our calculation by hand (95% confidence interval: \$16.4 to \$31.3). The "naive" standard error of the second regression (4.03) is slightly larger than the correct one here; in other situations it can be too small: it comes with **no guarantee**, and you should never read it. Robustness to hidden confounding is paid for in **precision**: the standard error of the instrumental variable estimator (\$3.8) is almost three times that of ordinary least squares (\$1.4), because we use only part of the variation in $T$ (the part the reminder triggers).

> ✅ **Key takeaways (7.4.1 to 7.4.4).** An instrumental variable lets us estimate a causal effect despite an **unobserved** confounder, under three conditions: relevance (can be checked), independence (guaranteed if the instrument is randomized) and exclusion (cannot be checked). With a single instrument, the estimator is the **Wald ratio** $\rho/\pi$; in general, it is 2SLS, with standard errors computed from the real regressors. Precision is lower than with OLS.

### 7.4.5 What we really estimate: the effect for the "compliers"

This point is subtle, but essential for interpreting the result. An instrument changes the behavior of only **some** customers: those whom the reminder **persuades** to follow the account. Imagine three types of customers:

- the **always-takers** would follow the account with or without a reminder;
- the **never-takers** would not follow it in any case;
- the **compliers** follow the account **if and only if** they receive the reminder.

(We assume that there are no "defiers", who would do the opposite of what the reminder says: this is the **monotonicity** assumption.) Always-takers and never-takers do not react to the reminder, so they contribute **nothing** to the difference $\rho$. Only the compliers contribute to it. The Wald estimator therefore estimates the average effect **among the compliers** (the *LATE*, for *local average treatment effect*), and not the average effect over all customers.


The reminder persuades 38% of the customers (the compliers); 43% were already following the account and 18% never will. The Wald estimator (\$21.75) lands on the **LATE** (\$21.64) and **not** on the ATE (\$24.99): the two differ as soon as the effect varies in a way that is related to who complies. Here, passionate customers benefit more from following, but they are also the ones who follow the account **without** being asked (average passion of +0.40 among the always-takers), so the instrument teaches us nothing about them; the compliers (−0.17) are customers of intermediate passion, a little below average, hence a slightly weaker average effect.

> ⚠️ **Practical consequence.** The LATE is the effect for the customers **on whom the lever acts**. If the owner wants to know what an invitation campaign **like the reminder** would bring in, it is exactly the right quantity. If she wants the effect of following the account for *all* her customers, there is no guarantee. A different instrument would have other compliers, and so another LATE.

### 7.4.6 When the instrument is weak

What happens when the instrument pushes almost nobody to change their behavior? The denominator of Wald, $\pi$, becomes very small, and the ratio $\rho/\pi$ explodes at the slightest fluctuation. In our file, the reminder took the share of followers from 44% to 81%. Let us redo the analysis with a **much less effective** reminder (the simulator has a parameter that sets the strength of the instrument) on 5,000 customers:


The point estimate (\$14.9) keeps the order of magnitude of the truth, but the confidence interval has become **enormous**: from −\$51 to +\$81, it is compatible with a strongly negative effect as well as a very high one. Since the data are simulated, we can go further: **repeat** the experiment 500 times with new data, and look at the distribution of the estimator for three instrument strengths. We also count how often the 95% confidence interval really **contains** the truth (\$25).


![Distribution of the IV estimator over 500 repetitions, for a strong, a medium and a weak instrument. The green line marks the true value (\$25). The weaker the instrument, the more spread out the distribution and the more outliers it contains.](figures/ch07-iv-weak.png)

**Reading the results.** With the **strong** instrument (median F of 937), the estimates concentrate around the truth: a median of \$25.1, and 90% of the estimates between 19.3 and 31.1. With the **medium** instrument (median F of 14.7, above the usual threshold of 10), the median is still good (\$25.5) but the spread is already considerable: 90% of the estimates fall between −\$24.7 and +\$67.5, a range of more than \$90, and more than one time in twenty the estimate has the **wrong sign**. With the **weak** instrument (median F of 3.0), it is worse: 90% of the estimates lie between −\$185 and +\$159. The histograms (clipped) show the **heavy tails** typical of a ratio whose denominator can be close to zero.

The result on coverage is more nuanced than is sometimes claimed: the 95% confidence intervals do contain the truth (in 97%, 98% and 99% of cases). They are therefore **valid**, but only because they have become **immense**: with the weak instrument, an interval that is often more than \$200 wide contains the truth... and a great many other values. The weak instrument does not produce conclusions that are wrong but confident here; it produces **unusable** conclusions. (More insidious distortions exist in the literature, notably with several weak instruments or strong confounding; our simulation, with a single instrument, does not bring them out, and you should not conclude that weakness is harmless.)

> ⚠️ **The "F > 10" rule.** A common rule of thumb says that an instrument is "strong enough" when the $F$ statistic of the first stage exceeds 10. The rule is **approximate** and rather optimistic (many authors recommend higher thresholds when you want reliable confidence intervals), and it does not replace judgment: look at the order of magnitude of $F$ and the width of the intervals. When the instrument is weak, robust inference methods exist (the Anderson-Rubin test); we do not detail them here.

### 7.4.7 When the exclusion restriction is false

The last condition, exclusion, is the most fragile: it cannot be tested. Let us see what violating it costs. Suppose the reminder does not just invite people to follow the account, but also contains a **discount voucher** that makes them spend \$15 more **directly**, whether they follow the account or not. This arrow from $Z$ to $Y$ does not go through $T$.


The result (\$64.2 instead of 25) is off by **almost 40 dollars**, very nearly the theoretical bias of \$40.3, with a standard error as small as before (3.8): the violated instrument gives a precise estimate, but of the wrong quantity. The bias is $\gamma_Z/\pi$, where $\gamma_Z$ is the direct effect of the reminder and $\pi$ the strength of the first stage: even a small violation of exclusion is **amplified** by a weak instrument (division by a small $\pi$). Nothing in the data signals the problem (with a single instrument, the assumption cannot be tested). With **several** instruments, we can test whether they agree with one another (the overidentification test of Sargan or Hansen), but this test does not detect cases where *all* the instruments are invalid in the same way.

> ⚠️ **Where do good instruments come from?** This is the real difficulty. The most convincing cases are **random draws** (like the reminder here, or an administrative lottery) and **natural experiments** (an administrative rule, a distance, a weather event). "Armchair" instruments, chosen because they are correlated with the treatment and because someone has a good argument for exclusion, are frequently disputed. Faced with any instrument, the question to ask is: "is there a path, however unlikely, through which it could affect the outcome directly?"

### 7.4.8 Which method, when? Overview and limits

We have seen four ways to go from association to causality. Each one trades one assumption for another:

| Situation | Method | Key assumption (unverifiable) | What weakens it | See |
|---|---|---|---|---|
| We can draw lots | **Randomized experiment** | the assignment is random and respected | protocol not followed, attrition, spillovers | 7.1.4 |
| Everything that guides the choice is measured | **Adjustment, propensity scores** | conditional ignorability + overlap | a confounder not measured or badly measured | 7.1.9, 7.2 |
| Before/after data with controls | **Difference-in-differences** | parallel trends (on the right scale) | diverging trends, simultaneous shocks, staggered launches | 7.3 |
| An outside lever pushes the treatment | **Instrumental variable** | exclusion + independence of the instrument | direct effect of the instrument, weak instrument | 7.4 |

Let us also mention, without developing them here, **regression discontinuity** (an arbitrary threshold decides the treatment, for example a discount from \$100 of purchases) and **synthetic controls** (a tailor-made control for a single treated unit): they are cousins of DiD and IV, with their own assumptions.

**The limits, stated frankly.**

- **None of these methods can be fully verified.** They all translate assumptions about the world (ignorability, parallel trends, exclusion) into an estimator. The diagnostics (balance, event study, instrument strength) *sometimes refute* the assumption, and never *prove* it.
- **This chapter was artificially simple.** We simulated the data, so we *knew* the truth and the structure. In reality, the graph is uncertain, the covariates are imperfectly measured, the effects vary from one individual to another, and the data are truncated or missing.
- **Each method answers a slightly different question**: ATE, ATT, effect for the compliers. These effects are not interchangeable, and you must say which one you are estimating.
- **Agreement between several approaches is reassuring.** If an experiment, a DiD and a propensity score analysis, which rest on *different* assumptions, give the same order of magnitude, the conclusion is much more solid. This is **triangulation**.
- **Words matter.** Writing "the offer *increases* spending" without stating the assumption claims more than the analysis supports. Prefer "*assuming that…*, the estimated effect is…". The honest recommendation to a decision maker is: "here is the estimated effect, here is the assumption it rests on, and here is what would make it wrong".

**The truth, revealed.** In the simulation, the real effect of following the account is **\$25**. The OLS estimate gave \$42 (passion, unobserved, inflated the comparison). The Wald estimator and 2SLS both give about \$23.8 with the strong instrument (23.7 for Wald, 23.8 for 2SLS with age), very close to the truth despite the hidden confounder, but with a standard error of \$3.8 against 1.4 for OLS: protection against bias is paid for in precision. In our mini-simulation with varying effects, the target was the average effect on the compliers (\$21.6), slightly different from the overall average (\$25.0): the instrument answers a somewhat narrower question.

> 📒 **Practice.** Workbook, chapter 7: application 7.9, exercises 7.9, 7.10 and 7.12.

> ✅ **Key takeaways (7.4).** An instrumental variable gets around **unobserved** confounding thanks to an outside lever (ideally drawn at random) that acts on the outcome **only** through the treatment. The estimator is a ratio (Wald / 2SLS) whose precision depends on the **strength** of the instrument, and it targets the effect for the **compliers**. The exclusion assumption cannot be tested. None of the chapter's four methods exempts you from the original question: *how were the data made?*


## Chapter 7 summary

You can now:

- **state** a causal question with **potential outcomes**, distinguish ATE, ATT and ATU, and explain why estimating an effect is a **missing data** problem (the fundamental problem);
- **decompose** an observed difference into a causal effect and **selection bias**, and explain why **randomization** removes the second;
- **analyze a randomized experiment**: balance table, average effect, confidence interval, adjustment for precision;
- **read a causal graph** (DAG): chain, fork, collider; know what to adjust for (common causes) and what **not** to adjust for (mediators, common effects); state the **back-door criterion**;
- **estimate** an effect from observational data with a **propensity score** (matching, IPW, doubly robust estimator), and **check** the overlap and the balance;
- **carry out a difference-in-differences analysis**: calculation by hand, fixed effects regression with clustered standard errors, **event study**, placebo test, and know its pitfalls (non-parallel trends, scale, few clusters, staggered launches);
- **use an instrumental variable**: Wald and 2SLS, validity conditions, interpretation as an **effect for the compliers**, the danger of weak instruments and of a violated exclusion restriction;
- **compare** these methods and **say honestly** what none of them can guarantee: they all replace missing information with an **assumption**.

> 💡 **If you remember only one sentence.** A causal result is always written in the form: "*if* (assumption), *then* (estimated effect, with its uncertainty)". This chapter has taught you to write honest assumptions, and to put them to the test.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.9 (complete analyses with their code) and the twelve solved exercises 7.1 to 7.12.
