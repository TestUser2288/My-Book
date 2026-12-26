# Chapter 5: Survival Analysis

> "The question is not only *whether* the event will happen, but *when*, and what we can say about the people we have not yet seen leave."

The owner has a worry that every shopkeeper knows: **how long does a customer stay loyal?** She knows that 49% of her 2,000 customers had stopped buying by the end of 2025. But what about the others? Some arrived in 2019 and are still there; others signed up six months ago and simply have not had time to leave. Can we say that they "will never leave"? Of course not: we do not know yet. This is a very particular problem: **part of the information is incomplete, and yet it is not worthless**, since knowing that a customer stayed at least 40 months is precious information.

**Survival analysis** (also called *duration analysis*) is the branch of statistics that deals with this problem. Its name comes from medicine (how long a patient survives), but its applications go far beyond the hospital: the lifetime of a customer, a subscription or a machine, the time before a loan is repaid early, the length of a spell of unemployment, the time before the first claim on an insurance policy…

> 🧭 **What this chapter assumes.** Chapters 1 to 3 of Volume I (above all: probability distributions and the exponential distribution, maximum likelihood estimation, confidence intervals, tests, bootstrap) and chapter 2 of this volume (generalized linear models) for the idea of a "regression model with a link function". No prior knowledge of survival analysis is needed.

## The path through this chapter

- **5.1 Censoring and survival functions**: why the mean does not work, what censoring is, and the three functions (survival, hazard, cumulative hazard) that describe a duration.
- **5.2 The Kaplan-Meier estimator**: estimate the survival curve **without assuming a shape**, with its confidence interval, and compare groups (log-rank test).
- **5.3 The Cox proportional hazards model**: a regression for durations, the most widely used model in the field. How to fit it, interpret it and check it.
- **5.4 Parametric duration models**: exponential, Weibull, log-normal; extrapolate beyond the data and compute the **customer lifetime value**.
- ➕ **5.5 Going further: competing risks**: when several events can end the duration and rule each other out.
- **Chapter summary.** The guided applications and the solved exercises are in the **workbook** (chapter 5); the 📒 boxes in each section point to them.

## The data for this chapter

We use the file `data/customers.csv`, already introduced at the beginning of the volume: 2,000 customers of the shop who signed up between January 2019 and June 2025, observed until **December 31, 2025**. Five columns matter here:

| Column | Meaning |
|---|---|
| `tenure_months` | length of time during which the customer was **observed** (in months) |
| `churn` | **1** if the departure was observed, **0** if the customer was still there at the end of the observation (*censored* duration) |
| `welcome_offer` | 1 if the customer received a welcome offer, 0 otherwise, **assigned at random** |
| `acquisition_channel`, `age` | channel through which the customer arrived, age at signup |

> 📦 **Simulated data.** As in the whole volume, these data are **simulated** with a fixed seed, so we know the distribution that generated them. We will reveal it only at the end of the chapter (section 5.4.7), so that we can check what the methods recover, and what they recover poorly. Pretend that the owner does not know it.

> 🧭 **The tools.** The important estimators (Kaplan-Meier, log-rank, Cox likelihood, parametric maximum likelihood, cumulative incidences) were **written by hand**, to make sure we understand what they compute, then compared with the libraries: `statsmodels` (`SurvfuncRight`, `survdiff`, `PHReg`), `lifelines` and the R package `survival`, the reference in the field. These comparisons were run and their results are quoted in the text; the full code is in the **workbook** (applications 5.1 to 5.6) and in the file `build/tools_ch05.py`.


## 5.1 Censoring and survival functions

> 💡 **Intuition.** A duration is a number like any other, except on one point: **we do not always have time to wait for the end**. When the study stops, some customers are still there. For them, we do not know the full duration, but we do know something precious: *it is longer than the one observed*. The whole of survival analysis consists in **using this partial information without distorting it**.

### 5.1.1 A problem that the mean cannot solve

Let us start small, with eight customers that the owner followed in her notebook. For each one, she wrote down the number of months during which she observed them, and whether she saw them **leave** (they never ordered again) or whether they were **still there** when she closed her notebook.

| Customer | Months observed | Situation |
|---|---|---|
| A | 3 | left |
| B | 5 | left |
| C | 6 | still there (**censored**) |
| D | 8 | left |
| E | 10 | still there (**censored**) |
| F | 12 | left |
| G | 14 | still there (**censored**) |
| H | 14 | still there (**censored**) |

How long does a "typical" customer stay loyal? Three answers come naturally, and **all three are wrong**.


- **(1) Average everything.** This treats C, E, G and H as if they had left at the moment we stopped watching them. But they are still there: their true duration is **longer** than the one written down. The mean of 9 months is therefore **too low**.
- **(2) Keep only the customers who left.** We throw away the censored customers, as if they had never existed. But these are precisely the ones who **stay the longest**. We keep only the early departures: the mean of 7 months is **even lower**.
- **(3) Count the proportion of departures.** Half of the customers left, but this proportion depends on **how long we watched**. With a notebook closed later, the proportion would be larger; it does not measure any property of the customer.

A drawing makes the situation crystal clear. Each row is a customer; the line stops when we stop observing them; a solid dot marks a departure, an open circle a customer **still present**, whose story continues outside the frame.


![Eight customers followed: one line per customer, a solid dot for an observed departure, an open circle and an arrow for a customer still present (censored duration).](figures/ch05-censored-customers.png)

> ⚠️ **A censored duration is not a missing value.** We do not delete it, and we do not treat the observed duration as the full one. It says: "*this person survived at least until then*". That is exactly the information that the methods of this chapter exploit.

**Measuring the error.** With eight customers, we cannot know what is "right". So let us run a **controlled experiment**, which is possible because we are simulating: we create 5,000 customers whose **true durations we know** (a Weibull distribution, which we will define in 5.1.3), then we "observe" them by cutting the study at some moment between 6 and 60 months after their signup (the experiment is detailed in the workbook, application 5.1).


The truth is **33 months**; the two naive means give about 21.5 and 18.5, that is **between a third and almost a half too low**. Neither converges to the right value as we add data: they are **biased estimators**, in the sense of Volume I (section 3.2). The methods of this chapter correct this bias.

### 5.1.2 The vocabulary

Let us set the notation, which will serve until the end of the chapter. For each customer $i$:

- $T_i$ is the **true duration** (the time between the **origin** and the **event**), usually unknown;
- $C_i$ is the **censoring time**: the time between the origin and the moment we stop observing;
- what we **see** is the pair $(Y_i, \delta_i)$ with
$$Y_i=\min(T_i, C_i),\qquad \delta_i=\begin{cases}1&\text{if } T_i\le C_i\ \text{(event observed)}\\0&\text{if } T_i> C_i\ \text{(censored)}\end{cases}$$

In our file, `tenure_months` is $Y$ and `churn` is $\delta$. Three choices, often forgotten, properly define a survival study:

1. **The event**: here, "the customer stops buying". It must be defined precisely (in the simulated file, the column is given; in real life, we decide, for example, "no purchase for 6 months").
2. **The time origin**: here, the signup date. Each customer has *their own* clock, which starts at *their* signup; this is what lets us compare customers who arrived on different dates.
3. **The unit**: the month.

### 5.1.3 Three functions to describe a duration

Let $T$ be a (positive) duration with cumulative distribution function $F(t)=P(T\le t)$ and density $f(t)$. We define three objects. They are equivalent, but each one sheds light on a different aspect.

**The survival function.**
$$S(t)=P(T>t)=1-F(t)$$
This is the proportion of customers still there at time $t$. It equals 1 at $t=0$, decreases, and tends to 0 (if everyone eventually leaves).

**The hazard** (also called the *hazard rate*):
$$h(t)=\lim_{\Delta t\to 0}\frac{P(t\le T<t+\Delta t\mid T\ge t)}{\Delta t}=\frac{f(t)}{S(t)}$$
This is the **departure rate, at time $t$, among those who are still there**. It is not a probability (it can exceed 1, and it is measured "per month"): it is a speed. If $h(10)=0.03$ per month, a customer still present in the tenth month has about a 3% chance of leaving within the following month.

**The cumulative hazard**:
$$H(t)=\int_0^t h(u)\,du$$
This is the "total risk" accumulated since the origin.

> 📐 **The three functions are linked: $S(t)=e^{-H(t)}$.** Start from $f=-S'$, because $S=1-F$ and $F'=f$. Then
> $$h(t)=\frac{f(t)}{S(t)}=-\frac{S'(t)}{S(t)}=-\frac{d}{dt}\ln S(t).$$
> Integrate from 0 to $t$, using $S(0)=1$, so $\ln S(0)=0$:
> $$H(t)=\int_0^t h(u)\,du=-\ln S(t)+\ln S(0)=-\ln S(t),\qquad\text{hence}\qquad S(t)=e^{-H(t)}.$$
> Knowing one of the three functions is therefore enough to recover the other two: $f(t)=h(t)\,e^{-H(t)}$.

**Worked by hand: constant hazard.** Suppose that, every month, a customer who is still present has the same chance of leaving: $h(t)=\lambda=0.03$ per month. Then $H(t)=0.03\,t$ and $S(t)=e^{-0.03t}$: the **exponential** distribution of Volume I. After 12 months, $S(12)=e^{-0.36}\approx0.698$: 70% of the customers are still there. The median satisfies $S(t)=0.5$, that is $t=\ln 2/0.03\approx23.1$ months. The mean is $1/\lambda\approx33.3$ months.


A constant hazard has a remarkable (and very restrictive) property: the exponential distribution is **memoryless**. A customer who has been there for 30 months has *exactly* the same chance of leaving next month as a customer who arrived yesterday. Is that realistic? In practice, rarely: the first months of a commercial relationship are often the riskiest (people try, are disappointed, and leave), or, on the contrary, the hazard increases with time (weariness, wear). We need a more flexible family.

**The Weibull distribution** generalizes the exponential with a **shape** parameter $k>0$ and a **scale** parameter $\sigma>0$:
$$h(t)=\frac{k}{\sigma}\Big(\frac t\sigma\Big)^{k-1},\qquad H(t)=\Big(\frac t\sigma\Big)^{k},\qquad S(t)=\exp\!\Big[-\Big(\frac t\sigma\Big)^{k}\Big].$$
The hazard is **decreasing** if $k<1$, **constant** if $k=1$ (this is the exponential, with $\lambda=1/\sigma$), **increasing** if $k>1$. The median is $\sigma(\ln 2)^{1/k}$ and the mean $\sigma\,\Gamma(1+1/k)$.


![Four Weibull distributions with the same scale (36 months): on the left the hazard, on the right the corresponding survival curve. The dashed line marks the median (S = 0.5).](figures/ch05-hazard-shapes.png)

Notice that the four survival curves cross at the same point, at $t=\sigma=36$ months, where they all equal $e^{-1}\approx0.37$: this follows from $S(\sigma)=\exp[-(\sigma/\sigma)^k]=e^{-1}$, whatever $k$ is. We can then read the effect of the shape: at equal scale, a hazard that **rises** (k > 1) lets almost all customers survive at the beginning, then makes them leave in large numbers later, whereas a hazard that **falls** (k < 1) eliminates many of them early and leaves a loyal core.

> 📐 **The mean duration is the area under the survival curve: $E[T]=\int_0^\infty S(t)\,dt$.** To see it, write $T=\int_0^\infty \mathbf 1_{\{T>t\}}\,dt$ (the integral of the function that equals 1 as long as $t<T$ is $T$). The expected value of the integral is the integral of the expected value (Fubini's theorem, valid here because everything is positive):
> $$E[T]=\int_0^\infty E\big[\mathbf 1_{\{T>t\}}\big]\,dt=\int_0^\infty P(T>t)\,dt=\int_0^\infty S(t)\,dt.$$
> This formula will be our compass: estimating the mean duration means estimating **the area under the survival curve**.

Numerical check for the Weibull ($k=1.35$, $\sigma=36$): the area under $S$ is 33.01 months, exactly the value of the formula $\sigma\,\Gamma(1+1/k)$; the median is $\sigma(\ln2)^{1/k}\approx27.4$ months.


### 5.1.4 The different kinds of censoring

We have talked about "right" censoring without defining it precisely. There are several kinds, and you need to recognize them because they are not handled in the same way.

| Type | What we know | Example for the shop |
|---|---|---|
| **Right** | $T > c$: the event had not happened by the end of the observation | a customer who signed up in March 2025, still active in December |
| **Left** | $T < c$: the event had *already* happened before the first observation | we discover in 2025 that a customer in the database has bought nothing since an unknown date, before the study |
| **Interval** | $a < T \le b$ | a yearly survey: "the customer was still there in 2023, gone in 2024" |

Do not confuse censoring with **truncation** (or **late entry**): a customer who joined the loyalty program in 2022, although they had been a customer since 2018, is observed only from 2022 on. Those who left *before* 2022 never appear in the database. Censoring keeps the individual in the sample; truncation makes them **disappear** if they did not "survive until entry". The risk sets must then be corrected (we will do this in section 5.2, with late entries). In our file, all customers are observed **from their signup**: there is no truncation, and the only censoring is on the right.

For right censoring, we also distinguish:

- **administrative** censoring (type I): the study stops on a date fixed in advance, here December 31, 2025;
- **random** censoring: individuals leave the study for a reason of their own (moving house, lost contact, death from another cause);
- **type II** censoring: we stop when a fixed number of events is reached (common in industrial testing).

> 📐 **The assumption of non-informative censoring.** All the theory that follows assumes that **censoring is independent of the duration**: knowing that a customer is censored at $c$ must say nothing about their risk of leaving just after $c$. In other words, the customers still under observation at time $c$ are **representative** of all those who would still be there at $c$. For administrative censoring, this is plausible (the date of December 31 does not depend on the customers). For a loss to follow-up, it is often **false**: a customer who stops answering may be precisely in the process of leaving. This assumption is **not testable** with the data alone; it has to be defended with knowledge of the field.

Let us look at what our file contains: what share of the censored durations is purely administrative?


About **two thirds** of the censored durations (660 out of 1,023) are purely administrative: these customers are still there on December 31, 2025. The remaining third (363) are **losses to follow-up**: customers who drop out of observation before the end without any departure being seen (change of address, account closed by mistake, lost contact…). So this is not a detail. The possible follow-up ranges from 6 months (signed up in June 2025) to 84 months (signed up in January 2019).

What should we do with these losses to follow-up? We will treat them, as any standard analysis does, as **non-informative** censoring. Here, this is justified by a reason that we know because we are simulating: they are independent of the duration by construction. In a real study, this would be **an assumption to discuss**: if the customers "lost to follow-up" were in fact customers who leave without telling us, treating them as censored would *overestimate* survival. A classic sensitivity analysis consists in recounting them as departures (the worst case) to bracket the truth.

### 5.1.5 The likelihood with censoring

How do we estimate parameters when some of the durations are censored? By **maximum likelihood** (Volume I, section 3.2), provided we write each customer's contribution correctly.

- A customer whose departure is **observed** at $y_i$ contributes the density $f(y_i)$: "the duration is exactly $y_i$".
- A customer **censored** at $y_i$ contributes $S(y_i)=P(T>y_i)$: "the duration is longer than $y_i$".

For independent durations, the likelihood of the parameter $\theta$ of the distribution of $T$ is therefore:
$$L(\theta)=\prod_{i=1}^{n} f(y_i;\theta)^{\delta_i}\;S(y_i;\theta)^{1-\delta_i}=\prod_{i=1}^n h(y_i;\theta)^{\delta_i}\,S(y_i;\theta),$$
since $f=h\,S$. Taking the logarithm and using $\ln S=-H$:
$$\boxed{\ \ell(\theta)=\sum_{i=1}^n\Big[\delta_i\ln h(y_i;\theta)-H(y_i;\theta)\Big]\ }$$
The distribution of the censoring time $C$ does not appear: under the independence assumption, it does not depend on $\theta$ and factors out of the likelihood. This is the form that we will use in sections 5.3 (Cox partial likelihood) and 5.4 (parametric models).

**A first calculation: the constant departure rate.** For the exponential distribution, $h=\lambda$ and $H(y)=\lambda y$:
$$\ell(\lambda)=D\ln\lambda-\lambda\sum_i y_i,\qquad D=\sum_i\delta_i\ \text{(number of departures)}.$$
Differentiating, $\ell'(\lambda)=D/\lambda-\sum y_i=0$, so
$$\hat\lambda=\frac{D}{\sum_i y_i}=\frac{\text{number of observed departures}}{\text{total months of exposure}}.$$
The denominator is the **exposure**, in "customer-months": each customer, whether they left or were censored, contributes **all** the time they spent under observation. The second derivative $-D/\lambda^2$ gives the standard error $\hat\lambda/\sqrt D$.

On our eight customers: $D=4$ departures and $\sum y_i=3+5+6+8+10+12+14+14=72$ customer-months, so $\hat\lambda=4/72\approx0.056$ per month. The estimated mean duration is $1/\hat\lambda=18$ months and the median $18\ln2\approx12.5$ months. A numerical optimizer finds the same $\hat\lambda$ for the eight customers; let us now apply the formula to the 2,000 customers.


On the 2,000 customers: $D=977$ departures for $46{,}761$ customer-months of exposure, so $\hat\lambda=0.0209$ per month (95% CI: 0.0196 to 0.0222), an estimated mean duration of $1/\hat\lambda=47.9$ months and a median of $\ln2/\hat\lambda=33.2$ months. For comparison, the naive mean of all durations is 23.4 months.

The exponential estimate gives a mean duration of about 48 months, more than double the naive mean (23 months). Does that make it reliable? It rests on a very strong assumption: a **constant** hazard. If the true hazard increases or decreases, the estimate is biased. So we need a method that **does not assume the shape of the hazard**: that is the subject of the next section.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 to 5.3.

> ✅ **Key takeaways**
> - A duration is **right-censored** when the event had not happened by the end of the observation: we only know that $T>y$. It is not a missing value.
> - Neither the mean of all durations, nor the mean of the events alone, nor the proportion of events measures the true mean duration: all three summaries are **biased** by censoring.
> - Three functions describe a duration: $S(t)=P(T>t)$, the hazard $h(t)=f/S$ and the cumulative hazard $H(t)$, linked by $S(t)=e^{-H(t)}$; and $E[T]=\int_0^\infty S(t)\,dt$.
> - The Weibull distribution offers a decreasing, constant or increasing hazard depending on its shape $k$; the exponential is the case $k=1$ (memoryless).
> - The likelihood with censoring is $\ell=\sum[\delta_i\ln h(y_i)-H(y_i)]$; for a constant hazard, $\hat\lambda=D/\sum y_i$ (events per month of exposure).
> - All the theory assumes **non-informative** censoring (independent of the duration): an assumption that can be defended, but not tested.


## 5.2 The Kaplan-Meier estimator

> 💡 **Intuition.** To find out what share of customers is still there after 24 months, we cannot simply count those who lasted 24 months: many recent customers have not reached that age yet. The idea of Kaplan and Meier (1958) is to **slice up time**: each time someone leaves, we look at what fraction left *among those who were still under observation at that moment*, and we **multiply** the successive survival fractions. Every customer, censored or not, takes part as long as they are observed, then drops cleanly out of the calculation.

### 5.2.1 The principle, by hand

Take our eight customers again (section 5.1.1). The departures happen at months 3, 5, 8 and 12. At each of these times, we ask: *among the customers still present and observed just before, what fraction leaves?*

- Month 3: all 8 customers are there. One leaves (A). The survival over this moment is $1-\tfrac18=\tfrac78=0.875$.
- Month 5: 7 customers are there (A has left). B leaves: $1-\tfrac17=\tfrac67$. The cumulative survival is $\tfrac78\times\tfrac67=0.75$.
- Month 6: C is **censored**. Nobody leaves. The curve does not move, but C **exits the risk set**: from now on, C is no longer counted.
- Month 8: 5 customers remain (D, E, F, G, H). D leaves: $1-\tfrac15=\tfrac45$, cumulative survival $0.75\times0.8=0.6$.
- Month 10: E is censored and exits the risk set.
- Month 12: 3 customers remain (F, G, H). F leaves: $1-\tfrac13=\tfrac23$, cumulative survival $0.6\times\tfrac23=0.4$.
- Month 14: G and H are censored. There are no more departures: the curve stays at 0.4.

The customers under observation just before time $t_j$ form the **risk set**; their number is written $n_j$. The number of departures at $t_j$ is $d_j$. Here is the Kaplan-Meier estimator:

$$\boxed{\ \hat S(t)=\prod_{j:\,t_j\le t}\Big(1-\frac{d_j}{n_j}\Big)\ }$$

where the product runs over all the times $t_j\le t$ at which at least one departure was observed. The censored cases **do not appear** in the formula, but they act *indirectly* by reducing $n_j$: a customer censored at 6 months counts in the $n_j$ of the times before 6 months, but not afterwards.

Here is the same calculation, laid out in a table (one row per departure time):


| $t_j$ | $n_j$ (at risk) | $d_j$ (departures) | $d_j/n_j$ | $\hat S(t_j)$ | Greenwood sum |
|---:|---:|---:|---:|---:|---:|
| 3 | 8 | 1 | 0.1250 | 0.875 | 0.0179 |
| 5 | 7 | 1 | 0.1429 | 0.750 | 0.0417 |
| 8 | 5 | 1 | 0.2000 | 0.600 | 0.0917 |
| 12 | 3 | 1 | 0.3333 | 0.400 | 0.2583 |


We find the values worked out by hand: $0.875\to0.75\to0.6\to0.4$. The last column will be used in 5.2.3.

> 📐 **Why this formula, and why is it "the right one"?** Two justifications.
>
> *Through conditional probabilities.* Cut the time axis into intervals around the departure times. Surviving beyond $t$ amounts to surviving each of the earlier departure times, *having survived the ones before*:
> $$S(t)=\prod_{j:\,t_j\le t}P(T>t_j\mid T\ge t_j)=\prod_{j}(1-h_j),\qquad h_j=P(T=t_j\mid T\ge t_j).$$
> The "discrete hazard" $h_j$ can be read directly from the data: among the $n_j$ customers at risk, $d_j$ leave, hence the natural estimate $\hat h_j=d_j/n_j$.
>
> *Through maximum likelihood.* Suppose that the distribution of $T$ puts probability only on the observed times, with free hazards $h_1,\dots,h_J$. At time $t_j$, among the $n_j$ customers at risk, $d_j$ leave (probability $h_j$ each) and $n_j-d_j$ stay (probability $1-h_j$). The censored cases add no factor in $h_j$ beyond their presence in the $n_j$. The likelihood (section 5.1.5) is therefore
> $$L(h_1,\dots,h_J)=\prod_{j=1}^J h_j^{d_j}(1-h_j)^{n_j-d_j}.$$
> Each factor is a binomial likelihood; it is maximized separately at $\hat h_j=d_j/n_j$. Kaplan-Meier is thus the **nonparametric maximum likelihood estimator** of the survival function: we assume *no shape* for $S$.

### 5.2.2 The estimator on the 2,000 customers, compared with the libraries

On the 2,000 customers, the calculation is exactly the same; its efficient version (vectorized, and able to handle the **late entries** that we will need in 5.2.6) is detailed in the workbook, application 5.2.


We find 882 distinct departure times for 977 departures: since the durations are measured to a hundredth of a month, 91 times have several departures (*ties*), which the formula handles in one block: $d_j>1$. We compared this calculation with `statsmodels` and with the reference R package, `survival`, at several times.


The three sources give the same curve and the same standard errors (identical to five decimal places):

| Month | Customers at risk | Survival $\hat S(t)$ | Standard error | 95% CI |
|---:|---:|---:|---:|---|
| 12 | 1,378 | 0.825 | 0.0089 | [0.808, 0.843] |
| 24 | 814 | 0.634 | 0.0121 | [0.610, 0.658] |
| 36 | 416 | 0.453 | 0.0140 | [0.426, 0.481] |
| 48 | 186 | 0.308 | 0.0150 | [0.280, 0.338] |
| 60 | 96 | 0.248 | 0.0156 | [0.219, 0.280] |

How to read it: **82.5%** of the customers are still there at 12 months, **63.4%** at 24 months, **45.3%** at 36 months, and **24.8%** at 60 months. The column of customers at risk is instructive: at 60 months, only 96 customers remain under observation, against 1,378 at 12 months. The numbers melt away for two reasons, in almost equal parts: the departures (628 between these two dates) and the **censoring** of the more recent customers (654).

Now let us look at the curve. We overlay the **exponential** model of section 5.1.5 (constant hazard, $\hat\lambda=0.0209$ per month) to judge how relevant it is:


![Kaplan-Meier curve of the shop's 2,000 customers, with its 95% confidence interval, and curve of the exponential model fitted by maximum likelihood.](figures/ch05-km-overall.png)

The exponential curve runs **below** Kaplan-Meier for about the first 28 months (it predicts too many early departures), crosses it around month 30, then stays **above** it (it predicts too few late departures). This pattern is the signature of a hazard that **increases** with tenure: a constant hazard cannot reproduce it. Section 5.4 will confirm it. This is a decisive advantage of Kaplan-Meier: it does not bet on any shape.

### 5.2.3 Precision: Greenwood's variance and confidence intervals

A curve without a measure of uncertainty is a drawing, not a result. How much is $\hat S(t)$ worth? Let us return to the binomial reasoning.

> 📐 **Greenwood's formula.** At time $t_j$, among $n_j$ customers at risk, the fraction that survives is $\hat p_j=1-d_j/n_j$. Conditionally on $n_j$, $d_j$ is binomial: $\mathrm{Var}(\hat p_j)\approx p_j(1-p_j)/n_j$. Since $\ln\hat S(t)=\sum_j\ln\hat p_j$, the **delta method** (which approximates the variance of a smooth function $g$ of a random quantity: $\mathrm{Var}\,g(X)\approx g'(E[X])^2\,\mathrm{Var}\,X$) gives
> $$\mathrm{Var}(\ln\hat p_j)\approx\frac{\mathrm{Var}(\hat p_j)}{p_j^2}=\frac{1-p_j}{n_jp_j}\approx\frac{d_j}{n_j(n_j-d_j)}.$$
> The factors at the different times are (conditionally) uncorrelated, so the variances add up:
> $$\mathrm{Var}\big(\ln\hat S(t)\big)\approx\sum_{j:\,t_j\le t}\frac{d_j}{n_j(n_j-d_j)},\qquad\mathrm{Var}\big(\hat S(t)\big)\approx\hat S(t)^2\sum_{j:\,t_j\le t}\frac{d_j}{n_j(n_j-d_j)}.$$
> This is **Greenwood's formula**: the last column of our table (the "Greenwood sum") is its running sum.

On our eight customers at $t=12$: $\hat S=0.4$ and the sum is $0.2583$, so the standard error is $0.4\sqrt{0.2583}\approx0.20$: huge, which is no surprise with eight customers.

For a confidence interval, we can take $\hat S\pm1.96\,\widehat{se}$ (the **plain** interval), but it can go outside $[0,1]$ and behaves badly when $\hat S$ is close to 0 or 1. It is better to transform first:

- the **"log" interval** (R's default): $\hat S\,\exp\!\big(\pm1.96\sqrt{G(t)}\big)$, with $G(t)=\sum d_j/[n_j(n_j-d_j)]$;
- the **"log-log" interval**, often recommended: we work on $\ln(-\ln\hat S)$, whose variance is $G(t)/(\ln\hat S)^2$, which gives $\hat S^{\,\exp(\pm1.96\sqrt{G(t)}/|\ln\hat S|)}$ (the bounds always stay within $[0,1]$).


At 36 months ($\hat S=0.4528$), the three intervals are:

| Interval | Lower bound | Upper bound |
|---|---:|---:|
| plain | 0.4254 | 0.4801 |
| log | 0.4262 | 0.4810 |
| log-log | 0.4252 | 0.4799 |

They agree with R's to the fourth decimal place. On 2,000 customers, they are almost identical; the difference shows on small samples: with the eight customers, the plain interval is wide (from almost 0 to 0.80), and the log-log one is more reasonable. These intervals are interpreted as in Volume I (section 3.3.2): the *method* captures the true value in 95% of samples.

### 5.2.4 Median, quantiles and "restricted" mean duration

**The median survival time** is the first time at which the curve falls to 0.5 or below. It is the right summary of the "typical duration": unlike the mean, it is defined as soon as the curve goes below 0.5, even if some customers never left. Its confidence interval is found by looking at where the **confidence band** of the curve crosses the level 0.5 (the method of Brookmeyer and Crowley).


With the library, everything fits in two lines (`c` is the table of customers):

```python
from statsmodels.duration.survfunc import SurvfuncRight

km = SurvfuncRight(c["tenure_months"], c["churn"])        # Kaplan-Meier estimator
print(f"median survival: {km.quantile(0.5):.2f} months")
```
<!--output-->
```text
median survival: 32.45 months
```


The median is about **32.5 months** (95% CI: 29.9 to 34.2). Half of the customers have left the shop after two years and eight and a half months. Notice that this figure is well above the "naive" mean of 23 months in section 5.1.

**And the mean duration?** We know that $E[T]=\int_0^\infty S(t)\,dt$. But Kaplan-Meier does not go down to zero: the last customer is censored, and the curve stops at 0.11 (last departure at month 80.2). The total area is not defined; it depends on what we assume *beyond* the data. So we compute the **restricted mean survival time** (RMST) up to a chosen horizon $\tau$:
$$\mathrm{RMST}(\tau)=\int_0^{\tau}\hat S(t)\,dt.$$
This is the **average number of months spent as a customer during the first $\tau$ months**. Since $\hat S$ is a step function, the integral is a sum of rectangles. By hand, for our eight customers and $\tau=14$: $3\times1+2\times0.875+3\times0.75+4\times0.6+2\times0.4=3+1.75+2.25+2.4+0.8=10.2$ months. (Neither 9 months nor 7 months: we did use the information from the censored customers.)


Over 24 months, a new customer spends on average 19.8 months as a customer of the shop; over 36 months, a little more than 26 months (out of a possible maximum of 36); over 60 months, 33.9 months. This quantity speaks clearly to decision makers (we will meet it again in 5.4 for the customer lifetime value), and it does not depend on any assumption about shape.

### 5.2.5 Comparing groups: curves and the log-rank test

The owner sent a **welcome offer** to half of her customers, **drawn at random**. Does this offer prolong the relationship? And does the acquisition channel play a role? Let us plot Kaplan-Meier by group, with the log-log confidence bands.


![Kaplan-Meier curves by group, with 95% confidence bands: on the left by welcome offer, on the right by acquisition channel.](figures/ch05-km-groups.png)

The curves with and without the offer separate clearly and durably; on the right, Shop is above Website, which is itself above Social (the Shop and Website bands overlap in places). Let us summarize each group (median survival and mean duration restricted to 36 months):


| Variable | Group | Customers | Departures | Median (months) | Mean duration restricted to 36 months |
|---|---|---:|---:|---:|---:|
| Welcome offer | without offer | 985 | 528 | 28.2 | 24.62 |
| | with offer | 1,015 | 449 | 36.6 | 27.69 |
| Acquisition channel | Shop | 504 | 212 | 41.2 | 29.10 |
| | Social | 816 | 443 | 26.4 | 23.93 |
| | Website | 680 | 322 | 34.1 | 26.67 |


The figures speak for themselves: without the offer, the median is 28 months; with the offer, almost 37. But is this a real effect or the luck of the draw? We need a **test**.

**The log-rank test.** This is the reference test for comparing two (or more) survival curves. Its principle is that of Volume I (section 3.4), applied *at each departure time*: at time $t_j$, $d_j$ departures occur among $n_j$ customers at risk, of whom $n_{1j}$ are in group 1. If the two groups had **the same hazard** (null hypothesis), the $d_j$ departures would be spread "at random" among the customers at risk, and the number of departures in group 1 would follow a **hypergeometric** distribution:
$$E_{1j}=d_j\frac{n_{1j}}{n_j},\qquad V_j=d_j\,\frac{n_{1j}}{n_j}\Big(1-\frac{n_{1j}}{n_j}\Big)\frac{n_j-d_j}{n_j-1}.$$
Over all the times, we add up the gaps between observed departures $O_1$ and expected departures $E_1=\sum_jE_{1j}$:
$$\chi^2=\frac{(O_1-E_1)^2}{\sum_jV_j}\ \approx\ \chi^2_1\quad\text{under }H_0.$$
For $K$ groups, we use the quadratic form of the vector $(O_k-E_k)_{k<K}$ with the corresponding covariance matrix: $\chi^2_{K-1}$.

**By hand, on the eight customers.** Imagine that C, E, F and G received the offer, and A, B, D and H did not. At the four departure times:

| $t_j$ | $n_j$ | $n_{1j}$ (with offer) | $d_j$ | who leaves | $E_{1j}=d_jn_{1j}/n_j$ | $V_j$ |
|---|---|---|---|---|---|---|
| 3 | 8 | 4 | 1 | A (without offer) | 0.500 | 0.250 |
| 5 | 7 | 4 | 1 | B (without offer) | 0.571 | 0.245 |
| 8 | 5 | 3 | 1 | D (without offer) | 0.600 | 0.240 |
| 12 | 3 | 2 | 1 | F (with offer) | 0.667 | 0.222 |

The "with offer" group had $O_1=1$ departure for $E_1=2.338$ expected; $\sum V_j=0.957$; $\chi^2=(1-2.338)^2/0.957=1.87$, that is $p\approx0.17$: with eight customers, no conclusion, of course. The formula generalizes to $K$ groups (the code is in the workbook, application 5.3).


Now let us apply the test to the shop's data (we computed it by hand, with `statsmodels` and with R: the three results agree).


The three calculations give $\chi^2\approx35.5$ ($p\approx3\times10^{-9}$): in the group with the offer, we observe 449 departures where 541 would be expected if the offer changed nothing; in the group without the offer, 528 instead of 436. Since the offer was assigned **at random**, the difference can be read as **the causal effect of the offer** on the length of the relationship (we will come back to how to measure this effect in 5.3).

Now the acquisition channel (three groups, $\chi^2_2$), then the pairwise comparisons, with the **Holm** correction of Volume I (section 3.5.5).


The three channels differ ($\chi^2_2=55.0$). Taken two at a time, all the comparisons remain significant after the Holm correction: the clearest is Shop against Social (p of the order of $10^{-12}$), the weakest Shop against Website (p $\approx9\times10^{-4}$). The customers who arrived through the shop stay the longest, and those from Social leave the fastest: 212 departures observed for Shop against 296 expected under the "no difference" hypothesis, but 443 against 342 for Social.

**Other weightings.** The log-rank test gives the **same weight** to all times; it is most powerful when the hazards of the groups are **proportional** (section 5.3). Other tests give more weight to the beginning (Gehan-Breslow, Tarone-Ware, Fleming-Harrington); they are more sensitive to early differences and less sensitive to late ones.


On the welcome offer, the four tests give $\chi^2=35.5$ (log-rank), $31.5$ (Gehan-Breslow), $35.1$ (Tarone-Ware) and $35.0$ (Fleming-Harrington, which R reproduces with `rho = 1`): all the weightings reach the same conclusion. When they diverge, it is a sign that **something different is happening depending on the age of the relationship** (for example, curves that cross): we then look at the curves rather than picking the test that suits us.

> ⚠️ **The test is not chosen after seeing the results.** Decide on the weighting *beforehand* (by default, the log-rank). Trying several tests and keeping only the best one is a case of multiple testing (Volume I, section 3.5.5).

### 5.2.6 When customers enter late: left truncation

We promised (5.1.4) to show how to handle **late entries**. Imagine that the owner only recorded customers from the moment they **joined the loyalty program**, which can happen long after the first purchase. We measure the duration from the first purchase, but a customer appears in the database only if they were **still a customer** on the date they joined. The customers who left before were never seen.

The rule is simple: **a customer is in the risk set at time $t$ only if they entered observation before $t$ and have not yet left it**:
$$n_j=\#\{i:\ e_i<t_j\le y_i\}.$$
Ignoring this rule (taking $e_i=0$ for everyone) amounts to counting, in the risk sets of the first months, customers who *could not yet be observed*; we underestimate the early hazard and **overestimate survival**. We checked this by simulation, with a known truth: 6,000 customers whose durations follow a Weibull distribution, and who enter the database only when they join (uniform between 0 and 30 months after the first purchase); the simulation is taken up again in the workbook, application 5.3.


The estimates that **ignore** entry greatly overestimate survival: 0.76 instead of 0.56 at 24 months, for example. Those that **take it into account** (by hand and with `statsmodels`, which give exactly the same values) stay within about two points of the truth at every horizon. This example is not just academic: it explains why **the survival of customers "still active when we start counting", or of "prevalent" patients, always looks better than reality**.

### 5.2.7 Pitfalls and sensitivity analyses

> ⚠️ **The tail of the curve is fragile.** When the risk set becomes small (here: fewer than 100 customers beyond 60 months, 7 just before the last departure), a single departure makes the curve drop by several points. Always show the **number of customers at risk** below the curve, and stop interpreting where it becomes too small.


| Customers at risk | 0 months | 12 months | 24 months | 36 months | 48 months | 60 months | 72 months |
|---|---:|---:|---:|---:|---:|---:|---:|
| without offer | 985 | 647 | 359 | 179 | 70 | 29 | 13 |
| with offer | 1,015 | 731 | 455 | 237 | 116 | 67 | 24 |


> ⚠️ **Non-informative censoring is an assumption, not a fact.** In section 5.1.4, we saw that 363 customers are *losses to follow-up*. What if, in reality, they had all left without telling us? A **worst-case sensitivity analysis** consists in recounting them as departures, on the date when we lose sight of them: the true curve then lies between the two.


At 36 months, survival is **45%** under the standard assumption and **34%** in the worst case: the uncertainty due to our 363 losses to follow-up weighs eleven points, far more than the statistical uncertainty (the half-width of the 95% interval was less than three points). The true survival lies between the two; it is closer to the first if the losses to follow-up are really independent of the risk of leaving, which is the case in our simulation. And the **conclusion about the offer** survives the test: the log-rank remains highly significant even in the worst case (last line: $\chi^2=27.4$ against 35.5), which is consistent with the fact that, in our simulation, the losses to follow-up do not depend on the offer. This kind of check is precious: it separates the **robust** results (the conclusion does not move) from the **fragile** figures (the level of survival does depend on the assumption).

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 and 5.3, exercises 5.4 to 5.6.

> ✅ **Key takeaways**
> - **Kaplan-Meier**: $\hat S(t)=\prod_{t_j\le t}(1-d_j/n_j)$, where $n_j$ is the size of the risk set (censored customers stay in it until they are censored, then exit). It is the **nonparametric** maximum likelihood estimator.
> - **Greenwood**: $\mathrm{Var}\,\hat S\approx\hat S^2\sum d_j/[n_j(n_j-d_j)]$; prefer the **log-log** intervals, which stay within $[0,1]$.
> - The **median** is read off the curve; the **mean duration** is not defined if the curve does not go down to 0, hence the **RMST** (area up to a horizon $\tau$).
> - The **log-rank** test compares groups by accumulating, time after time, observed departures and those expected under $H_0$; it is most powerful under proportional hazards.
> - A **late entry** requires including a customer in the risk set only **after** they enter; forgetting this overestimates survival.
> - The tail of the curve is fragile (few customers at risk), and non-informative censoring is an assumption that can be put to the test with a sensitivity analysis.


## 5.3 The Cox proportional hazards model

> 💡 **Intuition.** Kaplan-Meier can compare two or three groups, but it cannot say *"at equal channel and offer, what does one more year of age change?"*. We need a **regression** model. David Cox (1972) had the brilliant idea of modeling the **hazard** rather than the duration, assuming only this: a customer's hazard is the hazard of a "reference" customer, multiplied by a factor that depends on their characteristics, **the same at every age of the relationship**. The shape of the reference hazard remains free, which makes the model very robust. And, miraculously, the factors can be estimated *without ever estimating this reference hazard*.

### 5.3.1 The model

For a customer with characteristics $x=(x_1,\dots,x_p)$, the **Cox model** is written
$$\boxed{\ h(t\mid x)=h_0(t)\,\exp(\beta_1x_1+\dots+\beta_px_p)=h_0(t)\,e^{x^\top\beta}\ }$$
- $h_0(t)$ is the **baseline hazard**: the hazard of a customer whose characteristics are all 0. **No shape is imposed on it**: this is the "nonparametric" part of the model. The model is therefore called **semiparametric**.
- $e^{x^\top\beta}$ is the **multiplicative factor**: it does not depend on $t$.

**How to read a coefficient.** Take two customers who are identical except for the variable $x_j$, which is $a+1$ for one and $a$ for the other. The ratio of their hazards is
$$\frac{h(t\mid x_j=a+1)}{h(t\mid x_j=a)}=\frac{h_0(t)\,e^{\beta_j(a+1)+\dots}}{h_0(t)\,e^{\beta_ja+\dots}}=e^{\beta_j}.$$
The term $h_0(t)$ has **canceled out**: this ratio does not depend on $t$. It is the **hazard ratio** (HR):

- $\mathrm{HR}=e^{\beta_j}<1$: the variable **reduces** the hazard of leaving at every moment (protective);
- $\mathrm{HR}>1$: it **increases** it;
- $\mathrm{HR}=1$ ($\beta_j=0$): no effect.

**A numerical example.** If $\mathrm{HR}=0.67$ for the welcome offer, it means: *at any age of the relationship, of two identical customers who are still there, the one who had the offer has a hazard of leaving equal to 67% of that of the customer who did not*, a hazard reduced by a third.

> ⚠️ **A hazard ratio is not a ratio of probabilities.** "The hazard is reduced by a third" does not mean "a third fewer departures over 3 years": the hazard and the cumulative proportion of departures are two different things. It is the **survival curve** (section 5.3.7) that translates the HR into percentages of customers kept.

### 5.3.2 The partial likelihood: estimating $\beta$ without knowing $h_0$

How can we estimate $\beta$ if $h_0(t)$ is unknown? Cox's idea is to use a **conditional argument**, which is best understood on an example.

Take our eight customers again (section 5.1.1) and suppose that C, E, F and G received the offer ($x=1$) and A, B, D, H did not ($x=0$). At time $t=3$, **one** departure happens, and all eight customers are at risk. *Given that a departure happens at this moment*, what is the probability that it is A? Each customer $k$ at risk has a hazard $h_0(3)e^{\beta x_k}$: the probability that it is A is A's share of the total hazard,
$$\frac{h_0(3)\,e^{\beta x_A}}{\sum_{k\in\text{at risk}}h_0(3)\,e^{\beta x_k}}=\frac{e^{\beta x_A}}{\sum_{k\in\text{at risk}}e^{\beta x_k}}.$$
**The baseline hazard $h_0(3)$ has canceled out**, top and bottom! The same happens at every departure time. Multiplying these conditional probabilities over all the departures, we obtain Cox's **partial likelihood**:
$$\boxed{\ L_p(\beta)=\prod_{i:\ \delta_i=1}\frac{e^{x_i^\top\beta}}{\sum_{k\in R_i}e^{x_k^\top\beta}}\ }\qquad\ell_p(\beta)=\sum_{i:\ \delta_i=1}\Big[x_i^\top\beta-\ln\sum_{k\in R_i}e^{x_k^\top\beta}\Big]$$
where $R_i$ is the **risk set** at the time when customer $i$ leaves (those still under observation just before). Censored customers have no factor of their own, but they appear in the risk sets as long as they are observed.

By hand, for our eight customers (writing $u=e^\beta$):

| Departure | $t$ | Risk set | Factor of $L_p$ |
|---|---|---|---|
| A ($x=0$) | 3 | A to H: 4 with offer, 4 without | $\dfrac{1}{4+4u}$ |
| B ($x=0$) | 5 | B, C, D, E, F, G, H: 4 with, 3 without | $\dfrac{1}{3+4u}$ |
| D ($x=0$) | 8 | D, E, F, G, H: 3 with, 2 without | $\dfrac{1}{2+3u}$ |
| F ($x=1$) | 12 | F, G, H: 2 with, 1 without | $\dfrac{u}{1+2u}$ |

Hence $\ell_p(\beta)=-\ln(4+4u)-\ln(3+4u)-\ln(2+3u)+\beta-\ln(1+2u)$. Where is its maximum? To find it, we differentiate. The **score** and the **information** have a simple interpretation (case of a single variable):
$$U(\beta)=\ell_p'(\beta)=\sum_{i:\,\delta_i=1}\big[x_i-\bar x_{R_i}(\beta)\big],\qquad I(\beta)=-\ell_p''(\beta)=\sum_{i:\,\delta_i=1}\mathrm{Var}_{R_i}(x;\beta),$$
where $\bar x_{R_i}(\beta)=\sum_{k\in R_i}x_ke^{\beta x_k}/\sum_{k\in R_i}e^{\beta x_k}$ is the **weighted mean** of $x$ in the risk set (the weights are the relative hazards $e^{\beta x_k}$), and $\mathrm{Var}_{R_i}$ the corresponding weighted variance. At each departure, the score compares the value of $x$ for the customer who left with the "expected" value: if those who leave systematically have a larger $x$ than the average of the risk set, $\beta$ must be positive. The terms $x_i-\bar x_{R_i}$ are called the **Schoenfeld residuals**; we will meet them again in 5.3.5.


Three lessons.

1. **Newton's method** converges in four iterations (the fifth decimal digit no longer moves afterwards) to $\hat\beta\approx-1.46$, so $\widehat{\mathrm{HR}}=e^{-1.46}\approx0.23$: the offer would seem to divide the hazard by four. But this is only a toy example with eight customers; the standard error is $1/\sqrt{I}\approx1.16$, so a confidence interval would go from $e^{-1.46-1.96\times1.16}\approx0.02$ to $e^{-1.46+1.96\times1.16}\approx2.3$.
2. The score statistic at $\beta=0$ is exactly $1.87$: this is **the chi-squared of the log-rank test** in section 5.2.5.
3. This is no coincidence.

> 📐 **The log-rank test is the score test of the Cox model.** At $\beta=0$, $e^{\beta x_k}=1$ for everyone: the weighted mean $\bar x_{R_i}(0)$ is the **proportion of group 1 customers** in the risk set ($n_{1j}/n_j$), and the score is $\sum_j(d_{1j}-d_jn_{1j}/n_j)=O_1-E_1$. The information is, when there are no ties, the variance of the hypergeometric distribution. In other words, testing $H_0:\beta=0$ with the score amounts to computing the log-rank. The log-rank test is therefore exactly what the Cox model "gives" when the group is the only variable.


![Cox partial log-likelihood for the eight customers, as a function of the coefficient β of the offer: the maximum is at β ≈ −1.46 and the curve is very flat around it, a sign of great uncertainty.](figures/ch05-cox-likelihood.png)

The curve is **flat** around its maximum: many values of $\beta$ are almost as likely. This is the graphical translation of the high standard error.

### 5.3.3 Fitting the model on the 2,000 customers

For several variables, the same formulas are written with vectors: the score is $U(\beta)=\sum_i[x_i-\bar x_{R_i}]$ (a vector) and the information $I(\beta)$ is a matrix (weighted variances and covariances in the risk sets). The estimator $\hat\beta$ is asymptotically normal with covariance matrix $I(\hat\beta)^{-1}$, like any maximum likelihood estimator (Volume I, section 3.2).

We wrote this estimator by hand (the vectorized code is in the workbook, application 5.4): it maximizes the partial likelihood and handles simultaneous departures (*ties*) with the **Breslow** correction (see 5.3.4). Here is the result on the 2,000 customers, with the shop as the reference category for the channel:


| Variable | Coefficient | Standard error | Hazard ratio | 95% CI of the ratio | $p$ |
|---|---:|---:|---:|---|---|
| welcome offer | −0.4061 | 0.0645 | 0.666 | [0.587, 0.756] | < 0.001 |
| age (per year) | −0.0136 | 0.0030 | 0.987 | [0.981, 0.992] | < 0.001 |
| Social channel (ref. Shop) | 0.6351 | 0.0842 | 1.887 | [1.600, 2.226] | < 0.001 |
| Website channel (ref. Shop) | 0.3258 | 0.0887 | 1.385 | [1.164, 1.648] | 0.0002 |


We checked these values with `statsmodels` (`PHReg`) and with **R** (`coxph`), the reference.


The three calculations agree to the fifth decimal place. In practice, one library call is enough:

```python
from statsmodels.duration.hazard_regression import PHReg

cox_sm = PHReg(y, X, status=d, ties="efron").fit()   # y: durations, d: departure observed, X: offer, age, channel
print(np.exp(cox_sm.params).round(3))                # hazard ratios (offer, age, Social, Website)
```
<!--output-->
```text
[0.666 0.986 1.887 1.385]
```

Let us read the table.

- **Welcome offer**: $\widehat{\mathrm{HR}}\approx0.67$ (95% CI: 0.59 to 0.76). At equal age and channel, the offer reduces the hazard of leaving by about **a third**, at any age of the relationship. Since the offer is **assigned at random**, the causal interpretation is legitimate; the interval clearly excludes 1.
- **Age**: $\widehat{\mathrm{HR}}\approx0.986$ **per year**: each additional year of age reduces the hazard by about 1.4%. To talk to the owner, we express the effect over a wider step: *ten more years* correspond to $\mathrm{HR}=e^{10\hat\beta}$, about $0.87$ (95% CI: 0.82 to 0.93).
- **Channel**: compared with the shop (reference), a customer who arrived through **Social** has a hazard about **1.9 times as high**, and a customer who arrived through the **website**, about **1.4 times as high**. This is consistent with the curves in section 5.2.


> 💡 **The three classic tests.** For a maximum likelihood model, we can test $H_0:\beta=0$ in three ways: with the **likelihood ratio** (compare $\ell_p(\hat\beta)$ with $\ell_p(0)$), with the **Wald** test ($\hat\beta^\top I\hat\beta$, which is $z^2$ for a single coefficient), or with the **score** test (evaluate the score at $\beta=0$: this is the log-rank). They are asymptotically equivalent and give identical conclusions here: likelihood ratio $112.0$, Wald $110.3$, score $111.8$, all with 4 degrees of freedom ($p<10^{-22}$). R prints all three.

### 5.3.4 Ties: Breslow, Efron and the others

If two customers leave at exactly the same time, the partial likelihood does not say in what order: the factors of the formula are no longer well defined. There are three approaches:

- **Breslow**: treat all the tied departures as if the risk set were *the same* for each of them (the one just before that time). Simple, but approximate when ties are numerous. This is what we coded.
- **Efron**: gradually remove the customers who left simultaneously from the risk set, on average. More accurate; this is the **default in R** (`coxph`) and in `lifelines`.
- **Exact**: sum over all possible orders. Accurate but costly when ties are numerous.

In our data, measured to a hundredth of a month, there are few ties (91 times out of 882 have several departures); the difference is **negligible**: the coefficient of the offer is $-0.40616$ with Efron and $-0.40612$ with Breslow.


But let us see what happens when we **round** the durations up to the next month, as a database that stores only whole months would do: the ties become massive.


After rounding, the 977 departures are spread over only 75 times (about a dozen ties per time on average). Breslow then pulls each coefficient **toward zero** (its coefficient is smaller in absolute value than Efron's, by about 1% here: $-0.403$ against $-0.408$ for the offer), whereas without rounding the two methods coincided to about the fourth decimal place. The gap stays modest because the ties are, here, a small fraction of each risk set (a few dozen out of several hundred); it would become large if the fraction of customers leaving at each time were large. The practical rule: **use Efron by default**.

### 5.3.5 Checking the assumption: are the hazards really proportional?

The whole model rests on *a single* bet: the effect of a variable is **the same at every age of the relationship**. Does the welcome offer multiply the hazard by 0.67 in the first month just as in the third year? If not, the estimated coefficient is only an **average**, and a potentially misleading one. We have to **check**.

**(a) The log-log plot.** If the hazards are proportional, $H(t\mid x)=H_0(t)e^{x^\top\beta}$, so $\ln\big(-\ln S(t\mid x)\big)=\ln H_0(t)+x^\top\beta$: if we plot $\ln(-\ln\hat S)$ against $\ln t$ for several groups, we should get **parallel** curves (shifted by $x^\top\beta$).

**(b) The Schoenfeld residuals.** The residual of customer $i$, who left at $t_i$, is $r_i=x_i-\bar x_{R_i}(\hat\beta)$ (5.3.2). If the effect of $x_j$ were constant, these residuals would show no trend over time. If they increase with $t$, the real effect of $x_j$ grows with time; if they decrease, it falls. Grambsch and Therneau turn this idea into a **score test**: we add to the model a term $\theta_j\,x_j\,g(t)$, where $g$ is a function of time (here, the **rank** of the duration), and we test $\theta_j=0$ at the point $(\hat\beta,\ \theta=0)$. The ingredients are computed with the same sums as before: the score $U_{\theta_j}=\sum_ig(t_i)\,r_{ij}$, and the information matrix of the extended model.


| Variable | $\chi^2$ | $p$ |
|---|---:|---:|
| welcome offer | 0.56 | 0.45 |
| age | 0.73 | 0.39 |
| Social channel | 2.21 | 0.14 |
| Website channel | 0.01 | 0.90 |
| **global** (4 df) | 4.95 | 0.29 |


Our test by hand and R's `cox.zph` give the **same** statistics. No p-value is small: proportional hazards are **plausible**. This is no surprise: the data were simulated with a Weibull model, which has proportional hazards (we will prove it in 5.4).

What happens when the assumption is **false**? Let us simulate two groups of 750 customers: in group A, the hazard of leaving **decreases** with time (Weibull with shape 0.8); in group B, it **increases** (shape 1.8). Their hazards cross.


The overall HR (0.73) is an average that describes **no real period**: group B is much better protected at the beginning (HR $\approx0.43$ over the first 25 months), then becomes worse than A (HR $\approx2.2$ afterwards). The proportionality test detects it at once (very large $\chi^2$). Let us visualize it, with both plots (survival curves that cross; log-log plot):


![On the left: log-log plot of the shop's three channels (almost parallel curves). In the center and on the right: two simulated groups whose hazards cross (survival curves that intersect, log-log curves that are not parallel).](figures/ch05-cox-loglog.png)

**What should we do when the hazards are not proportional?** Several remedies, from the simplest to the most refined:

1. **Stratify** on the offending variable: each stratum (for example each channel) has its own baseline hazard $h_{0s}(t)$, but the other coefficients are shared. We no longer get a coefficient for the stratification variable, but we are freed from the assumption for it.
2. **Estimate an effect that changes with time**: $\beta_j(t)=\beta_j+\theta_jg(t)$, or a different coefficient per period (as above).
3. **Change the summary**: compare restricted mean survival times (5.2.4), which do not require proportionality.


The coefficients of the offer and of age change little (offer: $-0.407$ with stratification, $-0.395$ without); the difference comes mainly from the fact that the channel, an important factor of the hazard, is omitted from the second model.

> ⚠️ **A non-significant test does not prove proportionality.** With few data, the test lacks power; with many, it detects gaps of no practical importance. Combine the test with the **plot**, and ask yourself about the **mechanism**: is it plausible that a welcome offer has the same relative effect in the first month and in the fifth year?

### 5.3.6 Variables that change over time, and the "immortality" trap

So far, every variable was fixed at signup. But some of them evolve: a customer receives a loyalty card in month 12, moves to a premium subscription in month 20, and so on. The Cox model accepts **time-dependent covariates** $x(t)$; we represent them by cutting the customer's life into **episodes** $(\text{start},\text{end}]$, on each of which the covariate is constant: this is the **"counting process" format**.

| Customer | Episode | start | end | loyalty card | departure at the end of the episode? |
|---|---|---|---|---|---|
| Z (got the card in month 12, left in month 30) | 1 | 0 | 12 | 0 | no |
| | 2 | 12 | 30 | 1 | yes |
| W (never had a card, left in month 8) | 1 | 0 | 8 | 0 | yes |

In the partial likelihood, at each departure time, a customer is at risk **with the value of their covariate at that very moment**. The start date of the episode plays the role of a **late entry** (as in 5.2.6).

> ⚠️ **Immortal time bias.** Here is the most frequent mistake, and the most misleading one. The owner wants to know whether the **loyalty card** (given to customers still there in month 12) reduces departures. She creates a column "has the card" = 1 for all those who received it **at some point**, and fits a Cox model. The problem: to get the card, you had to **still be a customer in month 12**. The cardholders have therefore, by construction, **survived 12 months**: they are "immortal" during that period. The variable contains information that comes from the future.

Let us simulate a situation where the card has **strictly no effect** (everyone's hazard is constant, 3% per month) and compare two analyses.


The naive analysis "discovers" that the card divides the hazard by more than two (HR ≈ 0.46) although it has **no effect at all**; the correct analysis finds an HR close to 1, with a confidence interval that contains 1. This mistake is famous (it has distorted entire medical studies, for example on the benefits of a treatment received "at some point"). **Rule**: any variable whose value is known only *after* some survival time must be treated as time-dependent.

### 5.3.7 Predicting: the survival curve of a given customer

The baseline hazard $h_0$ disappeared from the likelihood, but we can estimate it *afterwards*. For a customer with profile $x$, $S(t\mid x)=\exp\big(-H_0(t)\,e^{x^\top\beta}\big)$, where the **cumulative baseline hazard** $H_0(t)$ is estimated by the **Breslow estimator**:
$$\hat H_0(t)=\sum_{j:\,t_j\le t}\frac{d_j}{\sum_{k\in R_j}e^{x_k^\top\hat\beta}}.$$
This is a "weighted" version of the Nelson-Aalen estimator $\sum d_j/n_j$ (if $\beta=0$, the two coincide). Each jump is the number of departures divided by the **sum of the relative hazards** of the customers at risk.


| Profile | 12 months | 24 months | 36 months | 60 months |
|---|---:|---:|---:|---:|
| A: Social, 25 years old, without offer | 0.711 | 0.438 | 0.230 | 0.069 |
| B: Social, 25 years old, with offer | 0.797 | 0.577 | 0.375 | 0.168 |
| C: Shop, 45 years old, with offer | 0.912 | 0.801 | 0.673 | 0.487 |


The predictions by hand and those from R are identical. They translate into percentages of customers: a customer who arrived through Social at the age of 25 **without the offer** has about a 44% chance of still being there at 24 months, against 58% **with** the offer; for a 45-year-old customer who arrived through the shop with the offer, it is 80%. Let us draw these curves:


![Survival curves predicted by the Cox model for three profiles of the shop's customers.](figures/ch05-cox-profiles.png)

### 5.3.8 Does the model separate customers well? The concordance index

Is a survival model any good? A widely used measure is Harrell's **concordance index** (C-index): among all the **comparable pairs** of customers (those for whom we know who left first), what proportion does the model put in the right order, that is, by giving the **higher risk** to the one who left earlier? A pair $(i,j)$ is comparable if $y_i<y_j$ and $i$ is an observed departure (customer $j$ may well be censored: we know that they stayed longer). This is the extension of Volume I's "AUC" to censored durations: 0.5 = chance, 1 = perfect ordering.


The C-index is about **0.605**, identical to R's. That is **modest**, and it is normal: we have only three variables, and above all, the duration of an individual customer contains a very large share of chance. The model explains the **differences between groups** well (the HR of 0.67 is highly significant) but predicts the fate of a *particular* customer poorly. This distinction is crucial in practice: *a significant result is not a model that predicts well* (Volume I, section 3.5.3).

### 5.3.9 A second dataset: repeat offending (Rossi)

To make sure that the model does not only work on data that we simulated, let us try a classic **real** dataset, shipped with the `lifelines` library (so it can be used offline). It comes from the study by **Rossi, Berk and Lenihan (1980)**: 432 men released from prison in Maryland, followed for 52 weeks; the event is a **new arrest**. Half of them, drawn at random, received **financial aid** (variable `fin`) during their release period. The other variables: age, race (`race`), work experience (`wexp`), married (`mar`), parole (`paro`), number of prior convictions (`prio`).


The two libraries give the same results. **Financial aid** (`fin`, assigned at random) reduces the hazard of a new arrest by about **32%** ($\mathrm{HR}\approx0.68$), an effect on the edge of significance ($p\approx0.047$: with only 114 arrests, precision is limited); each prior conviction increases it by about 10%; each additional year of age reduces it by nearly 6%. Notice that, as for our welcome offer, the variable of interest was **randomized**: this is what allows the causal reading (chapter 7 of this volume goes further).

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercises 5.7, 5.8, 5.10 and 5.13.

> ✅ **Key takeaways**
> - The Cox model: $h(t\mid x)=h_0(t)e^{x^\top\beta}$. The baseline hazard $h_0$ is **free**; each coefficient gives a **hazard ratio** $\mathrm{HR}=e^{\beta}$, constant over time.
> - The **partial likelihood** $\prod_i e^{x_i^\top\beta}/\sum_{k\in R_i}e^{x_k^\top\beta}$ does not contain $h_0$. Its score is $\sum_i(x_i-\bar x_{R_i})$ (the Schoenfeld residuals); **the log-rank test is the score test** of the model with a single group variable.
> - For **ties**, prefer **Efron** to Breslow, especially when durations are rounded.
> - The **proportionality** assumption is checked with the log-log plot and with the Grambsch-Therneau score test (here with the rank of the duration); if it is violated: stratify, introduce an effect that varies over time, or change the summary.
> - A variable known only **after** some survival time must be treated as **time-dependent** (episode format), otherwise we fall into **immortal time bias**.
> - The **baseline hazard** is estimated afterwards with Breslow; from it we deduce $S(t\mid x)=\exp[-H_0(t)e^{x^\top\beta}]$ for any profile.
> - The **concordance index** measures the ability to rank customers; a highly significant effect can go with a modest C-index.


## 5.4 Parametric duration models

> 💡 **Intuition.** The Cox model is elegant because it says nothing about the shape of the baseline hazard. But this silence has a price: we can say nothing **beyond** what we observed. The owner would like to know how much a customer brings in *in total*, including during the years to come that nobody has lived through yet. To extrapolate, we have to **bet on a shape** for the distribution. Parametric models make this bet: they describe the duration with a known distribution (exponential, Weibull, log-normal…) whose parameters depend on the customer's characteristics. In exchange for the bet, we get smooth curves, mean durations, extrapolations, and more precise estimates *if the shape is right*.

### 5.4.1 The accelerated failure time model

Parametric models are most naturally written on the **logarithm of the duration** (the logarithm turns a positive, skewed quantity into a more symmetric one, as in the linear regression at the start of this volume):
$$\boxed{\ \ln T=\mu(x)+\sigma\,W,\qquad \mu(x)=x^\top\gamma\ }$$
where $W$ is a random variable with a **fixed** distribution (the "noise") and $\sigma>0$ a **scale** parameter. This is the **accelerated failure time** (AFT) model. The choice of the distribution of $W$ determines the family:

| Distribution of $W$ | Distribution of $T$ | $S(t\mid x)$, with $z=(\ln t-\mu)/\sigma$ | Shape of the hazard $h(t)$ |
|---|---|---|---|
| $\sigma=1$, extreme value | **exponential** | $\exp(-e^{z})$ | constant |
| extreme value (Gumbel for the minimum) | **Weibull** | $\exp(-e^{z})$ | monotonic: increasing if $\sigma<1$, decreasing if $\sigma>1$ |
| normal | **log-normal** | $1-\Phi(z)$ | rises then falls |
| logistic | **log-logistic** | $1/(1+e^{z})$ | rises then falls (or only falls if $\sigma\ge1$) |

(We recognize the Weibull form of 5.1.3, with **shape** $k=1/\sigma$ and **scale** $e^{\mu}$.)

**Interpretation: the "acceleration".** Write $T=e^{x^\top\gamma}\,T_0$, where $T_0=e^{\sigma W}$ is the duration of a "reference" customer ($x=0$). A customer with characteristics $x$ lives **$e^{x^\top\gamma}$ times as long**: the covariates **speed up or slow down the clock**:
$$S(t\mid x)=S_0\big(t\,e^{-x^\top\gamma}\big).$$
The factor $e^{\gamma_j}$ is the **acceleration factor**: if it is 1.37 for the welcome offer, everything happens as if time passed 1.37 times more slowly for a customer who received it; their **median** duration (and their mean duration) is 37% longer. This language speaks more clearly than the hazard ratio: *"the offer makes the relationship 37% longer"*.

> ⚠️ **Watch the direction of the coefficients.** In an AFT model, a **positive** coefficient means a **longer** duration (protective). In the Cox model, a **positive** coefficient means a **higher** hazard (harmful). The signs are opposite! To compare what Cox does with what an AFT model does, we have to convert (we will do so in 5.4.2).

### 5.4.2 The Weibull: both "proportional hazards" and "accelerated time"

Among all distributions, the Weibull has a unique property: it belongs to **both** families. Let us show it. With $k=1/\sigma$ and $\lambda(x)=e^{x^\top\gamma}$,
$$S(t\mid x)=\exp\!\Big[-\Big(\frac{t}{\lambda(x)}\Big)^{k}\Big],\qquad H(t\mid x)=\Big(\frac{t}{\lambda(x)}\Big)^{k}=t^{k}\,e^{-k\,x^\top\gamma}.$$
Differentiate to get the hazard:
$$h(t\mid x)=k\,t^{k-1}\,e^{-k\,x^\top\gamma}=\underbrace{k\,t^{k-1}}_{h_0(t)}\ \cdot\ e^{x^\top\beta}\qquad\text{with}\quad\boxed{\ \beta=-k\,\gamma=-\gamma/\sigma\ }.$$
This is exactly the form of the Cox model, with an **imposed** baseline hazard $h_0(t)=kt^{k-1}$. The coefficients of the two models can be deduced from each other. It makes an excellent consistency test: *if the data are really Weibull, a Cox model and a Weibull AFT model must give the same effects*.

### 5.4.3 Maximum likelihood, written by hand

For an AFT model, the likelihood with censoring (5.1.5) is written with $z_i=(\ln y_i-x_i^\top\gamma)/\sigma$, $f_W$ the density and $S_W$ the survival function of $W$:
$$\ell(\gamma,\sigma)=\sum_i\Big[\delta_i\big(\ln f_W(z_i)-\ln\sigma-\ln y_i\big)+(1-\delta_i)\ln S_W(z_i)\Big].$$
(The density of $T=e^{\mu+\sigma W}$ is $f_W(z)/(\sigma t)$: this is the usual change of variable.) For the Weibull, $\ln f_W(z)=z-e^z$ and $\ln S_W(z)=-e^z$; for the log-normal, $f_W=\varphi$ and $S_W=1-\Phi$; for the log-logistic, $\ln f_W(z)=z-2\ln(1+e^z)$ and $\ln S_W(z)=-\ln(1+e^z)$. We programmed these three likelihoods, maximized them numerically and computed the standard errors from the numerical **Hessian** of $-\ell$ (the inverse of the information, as in Volume I, section 3.2): the code is in the workbook, application 5.5. Here is the Weibull fit on the 2,000 customers.


| Parameter | $\gamma$ | Standard error | Acceleration factor $e^{\gamma}$ |
|---|---:|---:|---:|
| constant | 3.5257 | 0.0970 | 33.98 |
| welcome offer | 0.3132 | 0.0489 | 1.368 |
| age (per year) | 0.0102 | 0.0023 | 1.010 |
| Social channel (ref. Shop) | −0.4799 | 0.0636 | 0.619 |
| Website channel (ref. Shop) | −0.2452 | 0.0671 | 0.783 |

The estimated scale is $\hat\sigma=0.7563$, that is a shape $k=1/\hat\sigma=1.3223$ (log-likelihood: $-4{,}657.38$).


These results are identical to those of **R** (`survreg`, the reference) and `lifelines`: same coefficients, same scale, same log-likelihood.


With `lifelines`, the fit takes three lines (`df_ll` gathers the duration, the observed departure and the explanatory variables):

```python
from lifelines import WeibullAFTFitter

aft = WeibullAFTFitter().fit(df_ll, "tenure_months", "churn")
print(aft.params_["lambda_"].round(3))                      # gamma coefficients of ln(duration)
```
<!--output-->
```text
covariate
acquisition_channel_Social    -0.480
acquisition_channel_Website   -0.245
age                            0.010
welcome_offer                  0.313
Intercept                      3.526
dtype: float64
```


How to read it:

- **Welcome offer**: acceleration factor $e^{0.313}\approx1.37$: the lifetime of a customer who received it is **37% longer** (at equal age and channel).
- **Channel**: compared with the shop, a customer who arrived through Social has a lifetime **38% shorter** ($e^{-0.48}\approx0.62$) and a customer who arrived through the website, **22% shorter** ($e^{-0.245}\approx0.78$).
- **Age**: each additional year lengthens the duration by about 1%.
- **Shape**: $k\approx1.32>1$: the hazard **increases** with tenure, which confirms what the comparison of Kaplan-Meier with the exponential showed (5.2.2).

**The cross-check with Cox.** Let us convert these AFT coefficients into hazard coefficients with $\beta=-\gamma/\sigma$ and compare them with the Cox model of section 5.3:


| Variable | Converted Weibull ($-\gamma/\sigma$) | Cox (5.3.3) |
|---|---:|---:|
| welcome offer | −0.4141 | −0.4061 |
| age | −0.0135 | −0.0136 |
| Social channel | 0.6346 | 0.6351 |
| Website channel | 0.3242 | 0.3258 |


The two series are almost identical: the data are indeed compatible with a Weibull. The standard errors are close too (about 0.065 for the offer in both cases, converting the AFT one with $0.0489/0.756$). When the parametric shape is right, we might hope for a gain in precision over Cox; here it is negligible: with 977 departures, the baseline hazard is already estimated very precisely, and Cox loses almost nothing.

### 5.4.4 Choosing between several distributions

All these models have the same number of parameters except the exponential (one fewer); we can therefore compare them with the **likelihood** and the **Akaike criterion** (AIC $=2k-2\ell$, see section 1.4 of this volume; smaller = better).


| Distribution | Parameters | Log-likelihood | AIC |
|---|---:|---:|---:|
| **Weibull** | 6 | −4,657.38 | **9,326.76** |
| log-logistic | 6 | −4,663.73 | 9,339.45 |
| log-normal | 6 | −4,697.20 | 9,406.40 |
| exponential | 5 | −4,710.58 | 9,431.17 |

The likelihood ratio test of the exponential against the Weibull gives $\chi^2=106.4$ (1 degree of freedom, $p=6\times10^{-25}$).


The **Weibull** is clearly the best; the log-logistic comes second (13 AIC points behind), the log-normal third, the exponential last. The likelihood ratio test rejects the exponential overwhelmingly: the hazard is not constant. The values agree with R's.

An AIC compares models **with each other**; it does not say whether the best one is *good*. To judge the fit, we use the **Cox-Snell residuals**.

> 📐 **Cox-Snell residuals.** If $T$ has survival function $S$, then $S(T)$ follows a uniform distribution (probability integral transform), and so $H(T)=-\ln S(T)$ follows an **exponential distribution with parameter 1**. For a correct model, the residuals $r_i=\hat H(y_i\mid x_i)$ behave like a **censored** sample from an exponential(1) distribution. We therefore estimate the cumulative hazard of these residuals with Kaplan-Meier (keeping the censoring, $\delta_i$): the plot of this cumulative hazard against $r$ must follow the **diagonal**.

Let us put side by side the overall comparison (marginal survival predicted by each model, against Kaplan-Meier) and the Cox-Snell residuals, for the Weibull and for the exponential:


![On the left: Kaplan-Meier survival of the 2,000 customers and mean survival predicted by four parametric models. On the right: Cox-Snell residuals of the Weibull model and of the exponential model with covariates; the better model follows the diagonal.](figures/ch05-parametric-fit.png)

On the left, the four models are almost indistinguishable from Kaplan-Meier up to about 35 months, except the exponential, which predicts too many departures at the very beginning (the pattern of section 5.2.2). Beyond 40 months, the curves separate: the Weibull follows Kaplan-Meier until about 55 months, then runs **slightly below** it; the three other distributions stay **above** it. On the right, the Cox-Snell residuals of the Weibull model follow the diagonal up to $r\approx1.5$ (beyond that, there are only a few residuals and the line is unstable), while those of the exponential model move away from it as soon as $r$ exceeds about 0.7.

### 5.4.5 Extrapolating and putting a figure on it: customer lifetime value

The owner wants to know **how much a customer brings in on average over their whole life**. For this, she needs the survival *beyond* the observed window (84 months at most). Only a parametric model can provide this extrapolation.

The **mean lifetime** of a customer with profile $x$ in a Weibull model is $E[T\mid x]=\lambda(x)\,\Gamma(1+1/k)$ (section 5.1.3). The discounted **customer lifetime value** (CLV) combines this survival with an income:
$$\mathrm{CLV}(x)=m\sum_{t=0}^{T_{\max}}\frac{S(t\mid x)}{(1+r)^{t}}$$
where $m$ is the **monthly margin** per customer still active, $r$ the monthly discount rate (a dollar in a year is worth less than a dollar today), and $S(t\mid x)$ the probability of still being a customer in month $t$.

> 🧭 **Assumptions, not data.** Our files contain **neither margins nor costs**. The three figures below are assumptions that the owner should replace with her own: a margin of **\$6 per month** per active customer, a discount rate of **1% per month** (about 13% per year) and a horizon of 20 years (240 months). The aim is to show the **mechanics** of the calculation, not really to value the shop.


| Group | Customers | Mean duration (months) | Survival at 36 months | CLV (\$) | Share of the CLV after 84 months |
|---|---:|---:|---:|---:|---:|
| all customers | 2,000 | 41.3 | 0.453 | 186.1 | 3.7% |
| without offer | 985 | 35.2 | 0.384 | 165.8 | 2.2% |
| with offer | 1,015 | 47.3 | 0.521 | 205.8 | 5.0% |
| Shop | 504 | 53.2 | 0.574 | 223.5 | 6.4% |
| Website | 680 | 42.1 | 0.471 | 189.8 | 3.5% |
| Social | 816 | 33.4 | 0.364 | 160.0 | 1.7% |


A few common-sense checks. The model's mean survival at 36 months (0.453) recovers the Kaplan-Meier value of section 5.2 (0.453) to three decimal places, which confirms that the model sticks to the observed data. A customer's mean duration is **41 months**, whereas the Kaplan-Meier mean duration *restricted* to 60 months was 34 months: the gap (7 months) is the part of the lifetime *beyond 60 months*, which Kaplan-Meier cannot quantify and which the model extrapolates. And the **exponential** mean duration of section 5.1.5 (48 months) was too optimistic.

**Was the welcome offer worth it?** It raises the CLV from \$166 to \$206 per customer, a discounted gain of **\$40**. If the offer costs, by assumption, \$10 per customer, the net gain is \$30 per customer. Since the offer is randomized, this difference is an estimate of **the causal effect** of the offer on value. Let us see whether the result depends on the assumptions.


Net gain per customer (CLV with offer $-$ CLV without offer $-$ cost of \$10), in dollars, under different assumptions:

| Discount rate | margin \$3/month | margin \$6/month | margin \$9/month |
|---|---:|---:|---:|
| 0.5% per month | 16.5 | 42.9 | 69.4 |
| 1.0% per month | 10.0 | 30.0 | 50.0 |
| 2.0% per month | 2.4 | 14.7 | 27.1 |


The net gain stays **positive in all nine cases tested**, but its size varies by a factor of 30: from \$69 per customer (margin of \$9, low discounting) to only \$2.40 (margin of \$3, discounting of 2% per month), which is almost nothing. The conclusion "the offer is profitable" is therefore **robust**; the conclusion "it brings in \$30 per customer" is not. This is exactly the kind of information that is useful: we can tell the owner that the offer does not lose money within this range of assumptions, and ask her for her true margin to put a figure on the gain.

> ⚠️ **The limits of extrapolation.** The CLV depends on the survival *beyond* the data, and so on the assumed shape of the distribution. The last column of the first table measures this dependence: the share of the value located **after 84 months** is only about 4% for all customers (6% for the shop), because **discounting** crushes the distant months and many customers have already left. The CLV is therefore not very sensitive to the extrapolation. This is not true of the **mean duration**, which is not discounted: that is the figure that demands extrapolation (7 months more than the RMST at 60 months). Two distributions that fit almost equally well over 84 months can extrapolate very differently: the figure in 5.4.4 shows it, with a Weibull that runs below Kaplan-Meier from month 55 and log-logistic and log-normal distributions that stay above it. The right reflex: redo the calculation with another distribution (log-logistic) and compare; and never read a CLV as a certainty.

### 5.4.6 A missing variable: the service

Our models know nothing about the quality of the service received, or about the customer's satisfaction. But the satisfaction survey (`data/satisfaction_survey.csv`) measures part of it: the ratings `q5` to `q8` are about service and delivery. About 60% of the customers answered. What happens if we add their **mean service rating** to the survival model, on the respondents?


On the 1,212 respondents, adding the service rating raises the log-likelihood from $-2{,}785.8$ to $-2{,}750.2$ (likelihood ratio: $\chi^2=71.2$ with 1 degree of freedom, $p=3\times10^{-17}$); its coefficient is 0.262 (standard error 0.031) per standard deviation of the rating.

A customer whose service rating is **one standard deviation above the mean** stays on average about **30% longer** (factor 1.30): service matters, and the likelihood ratio test confirms it. This is a concrete example of what **relevant explanatory variables** bring (and of the work of building indicators in section 3.2 of this volume, factor analysis, which condenses eight ratings into two scores, one of them for service).

### 5.4.7 Revealing the truth

Since the data are simulated, we can now compare our estimates with the distribution that generated them (documented at the top of `build/shop_data2.py`). The durations follow a **Weibull distribution with shape 1.35**, with
$$\ln T=3.6+0.30\,F_2+0.35\,\mathrm{offer}+\big\{\text{Shop }{+}0.30,\ \text{Website }0,\ \text{Social }{-}0.15\big\}+0.008\,(\mathrm{age}-36)+\sigma W,$$
where $F_2$ is a factor of **sensitivity to service** (standard normal distribution) **that the file does not contain**, and where $\sigma=1/1.35\approx0.74$. We can even rebuild this missing factor with the data generator, and fit the "oracle" model that knows it:


| Parameter | Truth | Estimate without $F_2$ | Standard error | Gap (in standard errors) | "Oracle" model (with $F_2$) |
|---|---:|---:|---:|---:|---:|
| constant | 3.612 | 3.526 | 0.097 | −0.89 | 3.562 |
| welcome offer | 0.350 | 0.313 | 0.049 | −0.75 | 0.299 |
| age | 0.008 | 0.010 | 0.002 | 0.96 | 0.009 |
| Social channel | −0.450 | −0.480 | 0.064 | −0.47 | −0.486 |
| Website channel | −0.300 | −0.245 | 0.067 | 0.82 | −0.242 |
| shape $k=1/\sigma$ | 1.350 | 1.322 | | | 1.400 |
| missing factor $F_2$ | 0.300 | | | | 0.310 |

What does this comparison show?

1. **All the coefficients of the realistic model are within one standard error of the truth** ("gap / SE" column): the method recovers what we programmed (effect of the offer: $+0.31$ estimated against $+0.35$; the channels and age as well).
2. The **oracle** model, which knows the missing factor, recovers **its coefficient** ($\approx0.31$ for a truth of 0.30). It also estimates a shape of $1.40$, against $1.32$ for the model without $F_2$: the true value (1.35) lies between the two, and the gap between the two estimates is in the direction that the next point predicts. (Similarly, on the survey respondents, the shape goes from 1.31 to 1.37 when we add the service rating.)
3. The **shift in the shape** is a classic phenomenon: when a variable that affects the hazard is **omitted**, the hazard observed for the whole population is a **mixture** of individual hazards; the most fragile customers leave first, so the survivors are more and more robust. The population seems to have a hazard that increases **more slowly** than that of each individual. In modeling terms, this is called **unobserved heterogeneity** (or *frailty*). It is inevitable: there are always variables that we do not measure.

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercises 5.9 and 5.11.

> ✅ **Key takeaways**
> - A **parametric** model bets on the distribution of the duration. It lets us **extrapolate**, compute mean durations and be more precise than Cox *if the shape is right*.
> - The **AFT** model is written $\ln T=x^\top\gamma+\sigma W$: the covariates **speed up or slow down time**; $e^{\gamma}$ is the acceleration factor (**opposite sign** to Cox).
> - The **Weibull** is both AFT and proportional hazards, with $\beta=-\gamma/\sigma$: an excellent consistency test against Cox.
> - The likelihood with censoring can be written by hand for each distribution; the result must agree with R's `survreg`. We choose between distributions with the **AIC** and check the **goodness of fit** with the **Cox-Snell residuals**.
> - The **customer lifetime value** $\sum_t S(t\mid x)\,m/(1+r)^t$ rests on explicit assumptions (margin, discounting, horizon) and on an extrapolation: present it with a sensitivity analysis, never as a certainty.
> - An **omitted** relevant variable (unobserved heterogeneity) shifts the apparent shape of the hazard; we can never rule out that there is one.


## 5.5 ➕ Going further: competing risks

> 🧭 **Optional section.** It extends the chapter to the case where **several events** can end the duration and rule each other out. Sections 5.1 to 5.4 can be read without it.

> 💡 **Intuition.** So far, there was only one way to "exit": the customer left, or we had not yet seen them leave. But in the life of a shop, an account can also be **closed by force** (unpaid bills, suspected fraud, invalid address). Once an exit of this kind happens, the customer **can no longer leave voluntarily**: the two events are in **competition**, and the first to arrive eliminates the other. If we forget this competition, we overestimate the probability of each cause.

### 5.5.1 Two ways to exit

Back to the shop. A customer can:

- **cause 1: leave voluntarily** (they stop ordering and unsubscribe);
- **cause 2: have their account closed by force** (a payment incident, for example).

We observe only one of these events, **the first**. Let $T_1$ and $T_2$ be the "potential" durations until each cause (the second is never observed if the first happens before it); the observed duration is $T=\min(T_1,T_2)$ (or the censoring time, as before) and the **cause** is the one that wins.

The objects of 5.1 generalize:

- the **cause-specific hazard** of cause $k$, the rate of exit through cause $k$ among those still there:
$$h_k(t)=\lim_{\Delta t\to0}\frac{P(t\le T<t+\Delta t,\ \text{cause}=k\mid T\ge t)}{\Delta t};$$
- the total hazard $h(t)=h_1(t)+h_2(t)$: the hazards **add up**, and so the survival ("remaining a customer, whatever the cause of exit") is
$$S(t)=\exp\!\Big[-\int_0^t\big(h_1(u)+h_2(u)\big)du\Big]=\exp\big[-H_1(t)-H_2(t)\big];$$
- the **cumulative incidence function** (CIF) of cause $k$: the **probability** of having exited *through cause $k$* by time $t$,
$$\boxed{\ F_k(t)=P(T\le t,\ \text{cause}=k)=\int_0^t h_k(u)\,S(u)\,du\ }$$

> 📐 **Why this formula?** To exit through cause $k$ **between** $u$ and $u+du$, two things are needed: still being there at $u$ (probability $S(u)$), then exiting through cause $k$ at that moment (probability $h_k(u)\,du$). We add up over all moments. The crucial point is that **$S(u)$ is the *overall* survival**: it depends on *both* hazards. The probability of one cause therefore depends on the other. Moreover, since every customer is in one of three states (still there, exited through 1, exited through 2),
> $$S(t)+F_1(t)+F_2(t)=1\quad\text{at every moment.}$$

### 5.5.2 Why "1 − Kaplan-Meier" misleads

The temptation is to treat cause 2 as mere *censoring*: "to estimate voluntary departure, we count forced closures as customers lost to follow-up". And then to estimate the probability of leaving voluntarily by $1-\hat S_{KM}(t)$. This is **wrong**: it estimates the probability of voluntary departure *in an imaginary world where no forced closure would exist*, a world that we have never observed. Let us see it on ten customers.

| Customer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Month | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 |
| Outcome | left (1) | closed (2) | left (1) | censored | closed (2) | left (1) | censored | left (1) | closed (2) | censored |

**The Aalen-Johansen estimator** of the CIF of cause $k$ applies the previous formula in a "step" version:
$$\hat F_k(t)=\sum_{j:\,t_j\le t}\hat S(t_{j}^{-})\,\frac{d_{kj}}{n_j}$$
where $n_j$ is the size of the risk set at $t_j$, $d_{kj}$ the number of exits through cause $k$ at $t_j$, and $\hat S(t_j^-)$ the **overall** Kaplan-Meier survival (all causes combined) just before $t_j$. Let us compute it by hand:

| $t_j$ | $n_j$ | $d_{1j}$ | $d_{2j}$ | $\hat S(t_j^-)$ | added to $\hat F_1$ | $\hat F_1$ | added to $\hat F_2$ | $\hat F_2$ | $\hat S(t_j)$ |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 10 | 1 | 0 | 1.000 | $1/10=0.100$ | 0.100 | 0 | 0 | 0.900 |
| 3 | 9 | 0 | 1 | 0.900 | 0 | 0.100 | $0.9/9=0.100$ | 0.100 | 0.800 |
| 4 | 8 | 1 | 0 | 0.800 | $0.8/8=0.100$ | 0.200 | 0 | 0.100 | 0.700 |
| 6 | 6 | 0 | 1 | 0.700 | 0 | 0.200 | $0.7/6=0.117$ | 0.217 | 0.583 |
| 7 | 5 | 1 | 0 | 0.583 | $0.583/5=0.117$ | 0.317 | 0 | 0.217 | 0.467 |
| 9 | 3 | 1 | 0 | 0.467 | $0.467/3=0.156$ | 0.472 | 0 | 0.217 | 0.311 |
| 10 | 2 | 0 | 1 | 0.311 | 0 | 0.472 | $0.311/2=0.156$ | 0.372 | 0.156 |

(The censored customers of months 5, 8 and 12 reduce $n_j$ without producing a row.) At the end, $0.156+0.472+0.372=1$: the property $S+F_1+F_2=1$ holds. Let us compare with the "1 − KM" obtained by treating the closures as censoring.


The "1 − KM" gives 0.58 for the probability of voluntary departure by 9 months, whereas the correct cumulative incidence is 0.47. It is **too large**: it acts as if the customers whose accounts have already been closed (in months 3 and 6) had remained exposed to voluntary departure.

> ⚠️ **Competing risks do not add up like 1 − KM values.** With the wrong method, the sum of the two exit "probabilities" can exceed 1, which is absurd. With cumulative incidences, the sum $F_1+F_2$ is always $1-S\le1$.

### 5.5.3 A simulation with a known truth

To see all this at full scale, let us simulate 6,000 customers with two causes. We choose the hazards so that:

- **cause 1 (voluntary departure)**: the duration follows a Weibull distribution (shape 1.3), lengthened by the welcome offer (offer drawn at random);
- **cause 2 (forced closure)**: a **constant** hazard of 0.6% per month, multiplied by 2.2 for customers who arrived through Social, and with **no effect of the offer**;
- censoring is uniform between 12 and 72 months.


Counts by outcome: 2,079 censored customers, 2,655 voluntary departures, 1,266 forced closures.

| Horizon | $\hat S$ (still a customer) | $\hat F_1$ (voluntary departure) | $\hat F_2$ (forced closure) | naive "1 − KM" (cause 1) |
|---|---:|---:|---:|---:|
| 12 months | 0.762 | 0.143 | 0.095 | 0.151 |
| 24 months | 0.538 | 0.299 | 0.163 | 0.335 |
| 36 months | 0.367 | 0.422 | 0.211 | 0.494 |
| 48 months | 0.251 | 0.514 | 0.235 | 0.627 |


These estimates agree with those of **R** (`cmprsk::cuminc`, which reads the file `data/ch05-competing-risks.csv` written by the simulation) and of `lifelines`, called like this:


```python
from lifelines import AalenJohansenFitter

aj = AalenJohansenFitter(calculate_variance=False, seed=1).fit(rc["duration"], rc["cause"], event_of_interest=1)
print(round(float(aj.cumulative_density_.loc[:36].iloc[-1, 0]), 4))      # incidence of voluntary departure at 36 months
```
<!--output-->
```text
0.4217
```


The three methods give the same incidences (0.4217 at 36 months, for example). Look at the last column of the table: the naive "1 − KM" systematically **overestimates** the probability of voluntary departure (for example 0.49 against 0.42 at 36 months, and 0.63 against 0.51 at 48 months). The simulation even lets us compare with the **truth**: for a given group, $F_k(t)=\int_0^th_k(u)S(u)\,du$ is evaluated with a numerical integral, mixing the customers from Social (45%) and from the other channels.


![Estimated (solid lines) and true (dotted lines) cumulative incidences of the two causes of exit, by welcome offer: on the left voluntary departure, on the right forced closure.](figures/ch05-competing-risks.png)

Look at **cause 2**, on the right. The offer has *no effect on the hazard of closure* (we simulated it that way). And yet the two curves do not coincide: customers with the offer have a **higher** incidence of closure (Gray's test, below, rejects the equality of the two curves with $p\approx3\times10^{-4}$). Why? Because they leave voluntarily less often, and so **remain exposed longer** to the risk of closure. The probability of one cause depends on the other: this is competition.

### 5.5.4 Modeling: two questions, two models

We can run a regression on each cause in two ways, which answer **two different questions**.

**The cause-specific Cox model.** We fit a Cox model for cause $k$, treating the exits through the *other* causes as censoring. The coefficients are ratios of **cause-specific hazards**: *"among the customers still there, how does the variable change the rate of exit through cause $k$?"*. This is the right question for **understanding the mechanism** (does the offer reduce voluntary departure?).

**The Fine and Gray model.** It models the **subdistribution hazard** directly: the rate of exit through cause $k$ among those who *have not yet experienced cause $k$* (those who experienced the other cause stay in the risk set, with a weight that decreases). The coefficient then describes the effect of the variable **on the CIF** itself. This is the right question for **predicting probabilities** (what share of our customers will leave voluntarily within three years?).


Let us read these two families of results together.

- **Cause 1 (voluntary departure).** The offer reduces the hazard specific to cause 1: $\widehat{\mathrm{HR}}\approx0.58$ (95% CI: 0.54 to 0.63), which recovers the programmed effect ($e^{-0.40\times1.3}\approx0.59$; see the AFT ↔ proportional hazards conversion in 5.4.2). The Fine and Gray model gives a subdistribution hazard ratio of the same order (about 0.60): the reduction in hazard translates into a reduction in incidence.
- **Cause 2 (forced closure).** Customers from **Social** have a cause-specific hazard multiplied by about **2.3** (95% CI: 2.07 to 2.60; the programmed value is $e^{0.8}\approx2.2$). And the **offer** has **no effect on the hazard** of closure: HR $=1.03$ (95% CI: 0.93 to 1.15). But in the Fine and Gray model, the offer **significantly increases the incidence** of cause 2: subdistribution hazard ratio of about **1.22** (95% CI: 1.09 to 1.36). This is exactly the competition effect shown by the figure: the offer does not change the hazard of closure but, by keeping customers longer, it exposes them longer to this risk.
- **Social and cause 1: the trap.** In the cause-specific model, Social has **no effect** on voluntary departure: HR $=0.97$ (95% CI: 0.90 to 1.05), and that is the truth. But in the Fine and Gray model, its subdistribution hazard ratio is **0.79** (95% CI: 0.73 to 0.86), **significantly below 1**: customers from Social have a *lower cumulative incidence of voluntary departure*. It is not that they are more loyal: they are **more often eliminated first** by forced closure, which prevents them from leaving voluntarily. The Fine and Gray coefficient mixes the direct effect on the cause with the effect of the competition.

> 💡 **Which question are you asking?**
> - *"Why do customers leave?"* (etiology, mechanism): **cause-specific models**. They show the effect of each variable on each cause, all else being equal.
> - *"How many customers will be lost through each cause?"* (prognosis, planning): **cumulative incidences** (Aalen-Johansen) and the **Fine and Gray model**.
> - When in doubt, present **both**, with their interpretations.

### 5.5.5 Pitfalls

> ⚠️ **The independence of the causes cannot be tested.** We can only observe the first of the two durations $T_1,T_2$: their **joint** distribution is not identifiable from the data. The cause-specific model does not need this assumption to estimate the *cause-specific hazards*; but any sentence of the kind "what would happen if we abolished forced closure?" does need it, and it is unverifiable. This is the deep reason why "$1-\mathrm{KM}$" makes no sense here.

> ⚠️ **Do not declare cause 2 "censored" to compute a probability.** This is valid for estimating a *hazard*, never for estimating a *cumulative probability*. If you want a probability, use the cumulative incidence.

> ⚠️ **Composite event.** Another option is to group the causes together ("any exit, voluntary or forced") and to apply the methods of sections 5.1 to 5.4: this is legitimate if the question is about "remaining a customer" and not about the mechanism. In that case, it is safer to **say so**.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercise 5.12.

> ✅ **Key takeaways**
> - With several **competing** causes of exit, we observe only the first. The cause-specific hazards $h_k$ add up; $S=e^{-H_1-H_2}$; the **CIF** of cause $k$ is $F_k(t)=\int_0^th_k(u)S(u)\,du$ and $S+F_1+F_2=1$.
> - **1 − Kaplan-Meier** (with the other causes treated as censoring) **overestimates** the probability of a cause. Use the **Aalen-Johansen** estimator $\hat F_k(t)=\sum_{t_j\le t}\hat S(t_j^-)\,d_{kj}/n_j$.
> - The **cause-specific Cox model** estimates the effect on the **hazard** (mechanism); the **Fine and Gray** model estimates the effect on the **cumulative incidence** (prognosis). The two can diverge: a variable with no direct effect on a cause can change its incidence through competition.
> - The dependence between causes is not identifiable: avoid sentences such as "if the other cause did not exist".


## Chapter 5 summary

You can now:

- **recognize censoring** and explain why the mean of all durations, the mean of the events alone and the proportion of events are all **biased**; tell apart right, left and interval censoring and **truncation** (late entry); state the assumption of **non-informative censoring**;
- handle the three functions of a duration, **survival** $S(t)$, **hazard** $h(t)$ and **cumulative hazard** $H(t)$, linked by $S=e^{-H}$, and the formula $E[T]=\int_0^\infty S(t)\,dt$;
- write the **likelihood with censoring** $\ell=\sum[\delta_i\ln h(y_i)-H(y_i)]$ and derive from it the constant rate $\hat\lambda=D/\sum y_i$;
- compute the **Kaplan-Meier estimator** by hand and in code, its confidence intervals (**Greenwood**, log-log), the **median** and the **restricted mean survival time**; compare groups with the **log-rank** test and its variants;
- fit and interpret a **Cox model**: partial likelihood, hazard ratios, **ties** (Breslow, Efron), **checking proportionality** (log-log plot, Grambsch-Therneau score test), **time-dependent covariates** and **immortal time bias**, predicted survival curves, **concordance index**;
- fit **parametric models** (Weibull, log-normal, log-logistic) by maximum likelihood, read an **acceleration factor**, move from AFT to proportional hazards ($\beta=-\gamma/\sigma$ for the Weibull), choose with the **AIC** and **Cox-Snell residuals**, **extrapolate** and compute a **customer lifetime value** with a sensitivity analysis;
- (optionally) handle **competing risks**: **Aalen-Johansen** cumulative incidences, why "1 − KM" is wrong, the **cause-specific model** versus **Fine and Gray**.

Two messages to keep in mind. **A survival figure only means something together with its treatment of censoring and its assumptions** (non-informative censoring, proportionality, shape of the distribution): we state them, we check them when possible, and otherwise we measure their influence. And **randomization remains the strongest weapon**: the welcome offer has a measurable causal effect because it was assigned at random; for the variables that were not randomized (the channel, the age), the results are **associations**.

> 📒 **Practice.** The workbook (chapter 5) gathers six guided applications and thirteen solved exercises.

Chapter 6 changes perspective: instead of looking for *one* estimate and its uncertainty, **Bayesian statistics** assigns a **probability distribution** to the parameters themselves, and **simulation** (Monte Carlo, MCMC) makes it possible to compute what algebra cannot.
