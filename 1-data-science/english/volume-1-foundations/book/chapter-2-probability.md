# Chapter 2: Probability

> "Chance is not disorder:
> it is an order that appears when you look **enough times**."

In chapter 1, all our numbers were known with certainty. Real data never are: tomorrow the owner may sell 12 items, or maybe 25. A customer will click on the ad, or not. A payment will be legitimate or fraudulent. **Probability** is the mathematical language of this uncertainty, and **statistics** (chapter 3) is its mirror image: starting from what we observe, work back to what is going on "behind the scenes".

## The path through this chapter

- **2.1 Probability and Bayes' theorem**: computing chances, and updating your beliefs when you learn something new. This is the heart of reasoning under uncertainty, and it is subtler than it looks.
- **2.2 Random variables and common distributions**: giving chance a "face" with the Bernoulli, binomial, Poisson, uniform, exponential and normal distributions, and knowing which one to choose.
- **2.3 Expected value, variance, covariance**: summing up a distribution in a few numbers, and measuring how two variables move together.
- **2.4 The law of large numbers and the central limit theorem**: the two results that make statistics possible. Why an average over many observations becomes reliable, and why the bell curve is everywhere.
- ➕ **Going further**: measure theory (what "probability" really means) and stochastic processes (chance that evolves over time).

> 💡 **Two ways to look at a probability.**
> - **Frequentist**: $P(\text{heads})=0.5$ means that, over a very large number of tosses, about half come up heads.
> - **Bayesian**: $P(\text{the delivery will arrive tomorrow})=0.8$ expresses a **degree of belief**, even for an event that will happen only once.
>
> The rules of calculation are the same in both cases. We will use both interpretations, depending on the situation.

> 💡 **Seeing is believing: simulation.** Many results in this chapter can be proved. But you can also **see them** by letting the computer "play" thousands of times: the proof helps you *understand why*, the simulation helps you *believe it*. The figures and orders of magnitude in this chapter come from such simulations, drawn with a fixed **seed**: with the same seed, you get exactly the same numbers. The book shows the results; the corresponding code is in the **Exercises and Applications Workbook**, which goes with every chapter.

> 📒 **Practice.** Chapter 2 of the workbook contains six guided applications (classifying reviews with Bayes, seeing the paradoxes by simulation, choosing a sample size, Markov chains, diversification, spending "with zeros") and ten solved exercises. Each section of this chapter ends by telling you which ones go with it.


## 2.1 Probability and Bayes' theorem

This section sets out the vocabulary and the rules of probability, then leads to Bayes' theorem, the tool that lets you **reverse** a condition: going from "if the payment is fraudulent, the alert goes off" to "since the alert went off, is the payment fraudulent?". Each idea is illustrated by a calculation done by hand.

### 2.1.1 The vocabulary: sample space, events, probability

> 💡 **Intuition.** A **random experiment** is a situation whose outcome is uncertain: rolling a die, watching whether a visitor buys, measuring the time until the next order. First we list **everything that can happen**, then we give each possibility a number between 0 and 1 that measures how likely it is.

- The **sample space** $\Omega$ (omega) is the set of all possible outcomes. For a die: $\Omega=\{1,2,3,4,5,6\}$.
- An **event** is a subset of $\Omega$: "rolling an even number" is $A=\{2,4,6\}$.
- The **probability** $P(A)$ is a number between 0 (impossible) and 1 (certain).

When all outcomes are **equally likely** (a fair die), we count:

$$P(A)=\frac{\text{number of favorable outcomes}}{\text{number of possible outcomes}}=\frac{|A|}{|\Omega|}.$$

Section 1.6 on counting is directly useful here: $P(\text{even})=3/6=0.5$.

**The three rules of the game.** All of probability theory follows from three rules (the *Kolmogorov axioms*):

1. $P(A)\ge 0$ for every event $A$.
2. $P(\Omega)=1$: *something* is bound to happen.
3. If $A$ and $B$ are **mutually exclusive** (they never happen together), then $P(A\cup B)=P(A)+P(B)$.

> 📐 **Three immediate consequences.**
>
> - **Complement**: $P(\bar{A})=1-P(A)$. *Proof*: $A$ and $\bar{A}$ are mutually exclusive and their union is $\Omega$, so $P(A)+P(\bar{A})=P(\Omega)=1$. $\blacksquare$
> - **Any union**: $P(A\cup B)=P(A)+P(B)-P(A\cap B)$. *Proof*: when we add $P(A)$ and $P(B)$, we count $A\cap B$ twice, so we remove the extra copy once. (Formally, write $A\cup B$ as the union of the three mutually exclusive pieces $A\setminus B$, $A\cap B$, $B\setminus A$.) $\blacksquare$
> - **Monotonicity**: if $A\subset B$ then $P(A)\le P(B)$.

**An example with numbers.** The owner sends out a promotion. The probability that a customer opens the email is $P(O)=0.4$, the probability that they visit the website is $P(V)=0.3$, and the probability that they do both is $P(O\cap V)=0.2$. What is the probability that they do **at least one** of the two?

$$P(O\cup V)=0.4+0.3-0.2=0.5.$$

Without subtracting 0.2, we would have found 0.7: the people who do both would have been counted twice.

### 2.1.2 Seeing a probability: simulation

A probability is the value that the **frequency** approaches when the experiment is repeated. Let us check this with a die, rolling it 10, 100, 1,000 and 100,000 times and recording the frequency of a "6" (which should be close to $1/6\approx0.1667$):

```python
import numpy as np
rng = np.random.default_rng(1)                    # the seed fixes the sequence of draws
for n in (10, 100, 1_000, 100_000):
    freq = (rng.integers(1, 7, size=n) == 6).mean()    # proportion of 6s among n rolls
    print(f"{n:>7} rolls: frequency of 6 = {freq:.4f}")
```
<!--output-->
```text
     10 rolls: frequency of 6 = 0.2000
    100 rolls: frequency of 6 = 0.1500
   1000 rolls: frequency of 6 = 0.1650
 100000 rolls: frequency of 6 = 0.1665
```

The gap to $1/6$ shrinks as $n$ grows. This phenomenon has a name, the **law of large numbers**; we will prove it in 2.4. Note the programming idiom: a comparison such as `(rolls == 6)` creates an array of true/false values whose **mean** is the proportion of "true", because true counts as 1 and false as 0. It is the standard way to estimate a probability by simulation.

### 2.1.3 Conditional probability: changing the information

> 💡 **Intuition.** Probabilities depend on what you know. The probability that a person picked at random buys is 20%. But if you **know** that they come from social media, the question is no longer the same: you restrict yourself to the population of that channel.

Here are the shop's last 1,000 visits, sorted by arrival channel and by result (purchase or not):

| | Purchase | No purchase | Total |
|---|---:|---:|---:|
| **Social media** | 60 | 340 | 400 |
| **Website (search)** | 70 | 280 | 350 |
| **Shop (walk-in)** | 75 | 175 | 250 |
| **Total** | 205 | 795 | 1,000 |

- $P(\text{purchase})=205/1000=0.205$.
- $P(\text{purchase and social})=60/1000=0.06$.
- Among the 400 visitors from social media, 60 buy: $P(\text{purchase}\mid\text{social})=60/400=0.15$.

This last quantity is written $P(A\mid B)$, "the probability of $A$ **given** $B$". Notice that we can recover it from the overall probabilities:

$$P(A\mid B)=\frac{P(A\cap B)}{P(B)}=\frac{0.06}{0.40}=0.15 .$$

This is the **definition** of conditional probability (valid if $P(B)>0$): we divide by $P(B)$ because we have **shrunk the sample space** to $B$. The two other channels give $70/350=0.20$ (website) and $75/250=0.30$ (shop). So the "Shop" channel converts twice as well as social media. But be careful not to mix up two things:

> ⚠️ **$P(A\mid B)\neq P(B\mid A)$.** Here, $P(\text{purchase}\mid\text{social})=0.15$, but $P(\text{social}\mid\text{purchase})=60/205\approx0.29$. Among buyers, 29% come from social media, whereas among that channel's visitors, only 15% buy. These are two different questions. Confusing them is the most widespread reasoning error, even among professionals (we will see a spectacular case below).

**The product rule.** Rearranging the definition:

$$P(A\cap B)=P(A\mid B)\,P(B).$$

For a visitor to be **both** from social media **and** a buyer, they must first come from that channel (0.40), then buy given that they do (0.15): $0.40\times0.15=0.06$ ✓.

### 2.1.4 Independence

Two events are **independent** if knowing one changes nothing about the probability of the other: $P(A\mid B)=P(A)$, which is equivalent to

$$P(A\cap B)=P(A)\,P(B).$$

In the table, are purchase and channel independent? If they were, we would have $P(\text{purchase}\mid\text{social})=P(\text{purchase})$. But $0.15\neq0.205$: **they are not independent**. The arrival channel *tells you something* about the probability of a purchase, and that is exactly what we look for in data analysis: variables that carry information about others.

> 🧪 **Independent ≠ mutually exclusive.** Two mutually exclusive events ($A\cap B=\emptyset$) with nonzero probabilities are, on the contrary, **strongly dependent**: if $A$ happens, you are *certain* that $B$ does not.

**An example of independent events.** Two coin tosses in a row: $P(\text{heads then heads})=0.5\times0.5=0.25$. More generally, for $n$ independent events, we multiply.

**Example: "at least one".** Each parcel has a 2% chance of being damaged, independently of the others. Out of 30 parcels, what is the probability that **at least one** is damaged? The complement is "none is damaged", with probability $0.98^{30}$. So

$$P(\text{at least one})=1-0.98^{30}\approx0.4545.$$

About 45%: with 30 parcels, having at least one problem is almost *as likely as not*, even though each parcel is 98% safe. Going through the complement is the reflex to have for any "at least one".

### 2.1.5 The law of total probability

> 💡 **Intuition.** To find the probability of an event, you can **split** the population into groups that do not overlap and together cover the whole sample space (a **partition**), compute the probability within each group, then take the average **weighted** by the size of the groups.

If $B_1,\dots,B_k$ form a partition of $\Omega$:

$$P(A)=\sum_{j=1}^{k}P(A\mid B_j)\,P(B_j).$$

> 📐 **Proof.** The events $A\cap B_j$ are pairwise mutually exclusive and their union is $A$. By axiom 3, $P(A)=\sum_j P(A\cap B_j)$. Then apply the product rule to each term: $P(A\cap B_j)=P(A\mid B_j)P(B_j)$. $\blacksquare$

**Example.** Back to the table: $P(\text{purchase})=0.15\times0.40+0.20\times0.35+0.30\times0.25=0.06+0.07+0.075=0.205$. We do recover 205/1000.

### 2.1.6 Bayes' theorem

Here is the most famous result in this chapter. We know $P(A\mid B)$ and we want to **reverse** the condition to get $P(B\mid A)$.

> 📐 **Bayes' theorem.** For $P(A)>0$ and $P(B)>0$,
>
> $$P(B\mid A)=\frac{P(A\mid B)\,P(B)}{P(A)}.$$
>
> *Proof.* The product rule can be written in two ways: $P(A\cap B)=P(A\mid B)P(B)=P(B\mid A)P(A)$. Dividing the second equality by $P(A)$ gives the formula. $\blacksquare$
>
> With the partition $B_1,\dots,B_k$ and the law of total probability in the denominator:
>
> $$P(B_i\mid A)=\frac{P(A\mid B_i)\,P(B_i)}{\sum_j P(A\mid B_j)\,P(B_j)}.$$

The three ingredients have names you will meet throughout data science:

| Term | Name | Meaning |
|---|---|---|
| $P(B)$ | **prior** | what you believed *before* observing |
| $P(A\mid B)$ | **likelihood** | how probable the observation is *if* $B$ is true |
| $P(B\mid A)$ | **posterior** | what you believe *after* observing |

**The founding example: the fraud alert.** The shop receives online payments. Among them, **1%** are fraudulent. The detection system goes off for **95%** of fraudulent payments (this is its *sensitivity*), but also for **5%** of legitimate payments (its *false alarms*). A payment triggers the alert. **What is the probability that it really is fraudulent?**

Think before you read on: many people answer "about 95%". Let us compute.

*The "natural frequencies" method* (the most intuitive one): imagine **10,000 payments**.

- 1% fraud: **100** fraudulent payments. The system catches 95% of them: **95** justified alerts.
- 99% legitimate: **9,900** payments. The system gets 5% of them wrong: **495** false alarms.
- In total: $95+495=590$ alerts, of which only 95 are justified.

$$P(\text{fraud}\mid\text{alert})=\frac{95}{590}\approx0.161.$$

**Just over 16%.** Only about one alert in six is a real fraud. Bayes' theorem gives exactly the same thing:

$$P(F\mid A)=\frac{P(A\mid F)\,P(F)}{P(A\mid F)\,P(F)+P(A\mid\bar{F})\,P(\bar{F})}=\frac{0.95\times0.01}{0.95\times0.01+0.05\times0.99}=\frac{0.0095}{0.0590}\approx0.161.$$

> 💡 **Why is this so counterintuitive?** Because fraud is **rare** (1%). Even a very good detector, faced with the huge mass of honest payments, produces far more false alarms than true ones. This is called the **base rate fallacy**. It explains why a medical test that is "95% reliable" for a rare disease gives mostly false positives, and why rare events (fraud, breakdowns, defects) are so hard to spot.

**Updating as you go.** Suppose the **same payment** is examined by a second, independent system, which also goes off. Yesterday's *posterior* becomes today's *prior*: we redo the same calculation with $0.161$ in place of $0.01$.

$$P(F\mid\text{2 alerts})=\frac{0.95\times0.161}{0.95\times0.161+0.05\times0.839}\approx0.785.$$

In the same way, a third alert brings the probability to about $0.986$. After one alert: 16%. After two: 78.5%. After three: 98.6%. Each new piece of information **shifts** the belief, and that is exactly what a Bayesian model does. This "prior → likelihood → posterior" pattern is the foundation of Bayesian inference.

### 2.1.7 A classifier by hand: the idea behind naive Bayes

The owner receives too many customer reviews to read them one by one. She wants to sort them automatically into "positive" and "negative". Here is a sample of 20 reviews that have already been labeled, noting whether the word **"broken"** appears in them:

| | Positive review | Negative review |
|---|---:|---:|
| Number of reviews | 14 | 6 |
| … of which contain "broken" | 1 | 5 |

A new review contains "broken". Is it positive or negative?

- Priors: $P(\text{pos})=14/20=0.7$ and $P(\text{neg})=0.3$.
- Likelihoods: $P(\text{broken}\mid\text{pos})=1/14$, $P(\text{broken}\mid\text{neg})=5/6$.

$$P(\text{neg}\mid\text{broken})=\frac{\tfrac56\times0.3}{\tfrac56\times0.3+\tfrac1{14}\times0.7}=\frac{0.25}{0.25+0.05}\approx0.833.$$

The review is negative with 83% confidence. The **naive Bayes classifier** extends this idea to dozens of words at once by assuming (naively) that the words are independent of one another *given the class*, which lets us **multiply** their likelihoods. Despite this false assumption, it works surprisingly well on text; we will meet it again in volume II.

### 2.1.8 Three paradoxes to teach you to distrust intuition

**The Monty Hall problem.** On a TV game show there are three doors: behind one, a car; behind the other two, a goat. You choose door 1. The host, who **knows** where the car is, opens a door with a goat behind it (say door 3) and offers you the chance to **switch** to door 2. Should you switch?

Many people think "it's 50/50, so it doesn't matter". Yet a simulation of 100,000 games gives about **1/3** wins when staying and **2/3** when switching. The explanation: your first choice has a 1/3 chance of being right, and the host does not change that. The remaining 2/3 is "concentrated" on the only other closed door. So switching wins exactly when the first choice was *wrong*, which happens 2 times out of 3. (The host brings information *because the door is not opened at random*: the host avoids the car.)

**The birthday paradox.** In a room of 23 people, what is the probability that at least two of them share a birthday? Say a number before reading on. Using the complement (and the multiplication principle from 1.6):

$$P(\text{coincidence})=1-\frac{365}{365}\cdot\frac{364}{365}\cdots\frac{365-n+1}{365}.$$

| People | 10 | 23 | 40 | 70 |
|---|---:|---:|---:|---:|
| $P(\text{at least one coincidence})$ | 0.117 | 0.507 | 0.891 | 0.999 |

With only **23** people, the probability passes **50%**; at 70, it is almost certain. It is counterintuitive because we think about *our own* birthday, when what counts is the $\binom{23}{2}=253$ **pairs**. For data science, this is the key to understanding **collisions** (two customers with the same hashed ID, two duplicate records): they happen much sooner than you would imagine.

**Simpson's paradox.** A trend seen in several groups can **reverse** when the groups are merged. Example: the owner tests two versions of a checkout page, A and B, with customers on mobile and on desktop.

| | Mobile | Desktop | Total |
|---|---:|---:|---:|
| **Page A** | 20 / 100 = 20% | 210 / 700 = 30% | 230 / 800 = 28.75% |
| **Page B** | 150 / 700 = 21.4% | 40 / 100 = 40% | 190 / 800 = 23.75% |

B is better on mobile (21.4% versus 20%) **and** on desktop (40% versus 30%), and yet A is better overall (28.75% versus 23.75%).

The explanation is that page A was shown mostly to desktop customers (who buy a lot, whatever the page), while B was shown mostly to mobile customers (who buy less). The total mixes the effect of the page with the effect of the device. The lesson is crucial: **an overall average can hide a variable that explains everything**. Before drawing a conclusion, always ask: "which hidden subgroups are being mixed here?". We will dig deeper into this idea of *confounding* in volume II (chapter 7, optional, on causal inference).

> ✅ **Key takeaways (probability and Bayes).**
>
> - A probability is a number between 0 and 1 that obeys 3 axioms; from them we get $P(\bar A)=1-P(A)$ and $P(A\cup B)=P(A)+P(B)-P(A\cap B)$.
> - For an "at least one", go through the **complement**.
> - $P(A\mid B)=P(A\cap B)/P(B)$; product rule $P(A\cap B)=P(A\mid B)P(B)$; independence $\iff P(A\cap B)=P(A)P(B)$.
> - **Total probability**: $P(A)=\sum_j P(A\mid B_j)P(B_j)$.
> - **Bayes**: $P(B\mid A)=\dfrac{P(A\mid B)P(B)}{P(A)}$; *posterior* ∝ *likelihood* × *prior*.
> - $P(A\mid B)\neq P(B\mid A)$, and beware of the **base rate fallacy** and **Simpson's paradox**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 and 2.2 (paradoxes by simulation), exercises 2.1 to 2.3.


## 2.2 Random variables and common distributions

Data are **numbers** (an amount, a number of orders, a waiting time), not events. This section introduces the idea of a random variable, then reviews the six distributions that cover most practical situations, each with a question to ask yourself so that you can recognize it.

### 2.2.1 What is a random variable?

> 💡 **Intuition.** So far we have talked about **events** ("the customer buys"). But data are **numbers**: the amount of a basket, the number of orders, the waiting time. A **random variable** (r.v.) is simply **a number whose value depends on chance**. We write it with a capital letter, $X$, and its possible values with lowercase letters, $x$.

Examples in the shop:

- $X$ = number of orders received between 2 p.m. and 3 p.m. (0, 1, 2, 3, …);
- $Y$ = amount in dollars of the next basket (any positive number);
- $B$ = 1 if the next visitor buys, 0 otherwise.

There are two families:

| | **Discrete** variable | **Continuous** variable |
|---|---|---|
| Values | a countable list: 0, 1, 2, … | a whole interval of real numbers |
| Example | number of orders | waiting time, exact amount |
| Description | **probability mass function** $P(X=k)$ | **density** $f(x)$ |
| Probability of an interval | sum of the $P(X=k)$ | **area** under the density (the integral from chapter 1) |

> ⚠️ **A pitfall to know right away.** For a continuous variable, the probability of an **exact** value is **zero**: $P(X=2.5\text{ min})=0$. Have you ever measured a waiting time of *exactly* 2.500000… minutes? Only **intervals** have a probability: $P(2\le X\le3)$. So the density $f(x)$ is *not* a probability: it is a probability *per unit of length* (just as population density is measured in people per km²).

**The cumulative distribution function.** For both families, we can define

$$F(x)=P(X\le x),$$

the probability of staying **at or below** the threshold $x$. It increases from 0 to 1. It is useful for everything: $P(a<X\le b)=F(b)-F(a)$, and the **probability of exceeding** a threshold is $P(X>x)=1-F(x)$. For a continuous variable, $F(x)=\int_{-\infty}^x f(t)\,dt$, and conversely $f=F'$: this is the fundamental theorem from 1.2.3.

To do these calculations without effort, we use the **SciPy** library (`scipy.stats`), which offers the same methods for every distribution:

| Method | Role |
|---|---|
| `.pmf(k)` / `.pdf(x)` | mass (discrete) or density (continuous) |
| `.cdf(x)` | cumulative distribution function $F(x)=P(X\le x)$ |
| `.sf(x)` | "survival" $P(X>x)=1-F(x)$ (more accurate than `1 - cdf`) |
| `.ppf(q)` | **quantile**: the value $x$ such that $F(x)=q$ (inverse of `cdf`) |
| `.rvs(size, random_state)` | **simulate** draws |
| `.mean()`, `.var()`, `.std()` | expected value, variance, standard deviation (section 2.3) |

### 2.2.2 The Bernoulli distribution: yes or no

This is the simplest one: an experiment with **two outcomes**, "success" (1) with probability $p$, "failure" (0) with probability $1-p$.

$$P(B=1)=p,\qquad P(B=0)=1-p.$$

A visitor from social media who buys with probability $p=0.15$ is a Bernoulli(0.15). We write $B\sim\text{Bern}(p)$ (the symbol $\sim$ reads "follows the distribution"). It is the building block of every "yes/no" prediction (click, purchase, fraud, churn).

**Example.** One visitor in five buys: $p=0.2$. Then $P(B=1)=0.2$ and $P(B=0)=0.8$. Notice two properties that will be useful in 2.3: since $B$ only takes the values 0 and 1, we have $B^2=B$, and the mean of $B$ over a large number of visitors is simply the **proportion of buyers**, that is, $p$. This is why a probability can also be read as an observed rate (a conversion rate, for example), and why the shop's decisions rest largely on estimating a single number, $p$.

### 2.2.3 The binomial distribution: counting successes

> 💡 **Intuition.** You repeat the same Bernoulli experiment **$n$ times**, **independently**; the binomial distribution describes the **number of successes**.

The owner receives 20 visitors from an ad; each one buys with probability $p=0.2$, independently of the others. Let $X$ be the number of buyers. What is the probability of getting **exactly 4 buyers**?

> 📐 **Building the formula.** Take one specific configuration, for example: the first 4 visitors buy, the next 16 do not. By independence, its probability is $p^4(1-p)^{16}$. But there are other configurations with 4 buyers: we choose **which** of the 20 visitors buy, which gives $\binom{20}{4}$ ways (section 1.6). Each has **the same** probability $p^4(1-p)^{16}$, and the configurations are mutually exclusive, so we add.
>
> $$P(X=k)=\binom{n}{k}\,p^k\,(1-p)^{n-k},\qquad k=0,1,\dots,n.$$

For $k=4$: $\binom{20}{4}=4845$, so $P(X=4)=4845\times0.2^4\times0.8^{16}\approx0.218$. With SciPy, the same distribution takes one line, and each method in the table answers a question:

```python
from scipy import stats
X = stats.binom(20, 0.2)          # number of buyers among 20 visitors
print("P(X = 4)  =", round(X.pmf(4), 4))
print("P(X >= 6) =", round(X.sf(5), 4))    # sf(5) = P(X > 5)
print("P(X <= 2) =", round(X.cdf(2), 4))
```
<!--output-->
```text
P(X = 4)  = 0.2182
P(X >= 6) = 0.1958
P(X <= 2) = 0.2061
```

Four buyers is the most frequent result (21.8%), which makes sense because $20\times0.2=4$. But **six buyers or more** happens with a probability of almost 20%: an "exceptional" day is not that exceptional. Here is the full shape:

![Binomial and Poisson distributions: the probability of each value.](figures/ch02-discrete-distributions.png)

If we simulate 100,000 days of 20 visitors, the observed frequencies land within a few thousandths of these theoretical values (21.95% of days with exactly 4 buyers, 19.56% with 6 or more).

### 2.2.4 The Poisson distribution: counting rare events

> 💡 **Intuition.** We count **events that occur at random in time or space**: calls to a switchboard, orders per hour, typos per page, breakdowns per month. All we know is the **average rate** $\lambda$ ("3 orders per hour on average").

$$P(X=k)=e^{-\lambda}\frac{\lambda^k}{k!},\qquad k=0,1,2,\dots$$

If the owner receives on average **3 orders per hour**, the probability of **receiving no** order during one hour is $e^{-3}\approx0.0498$, or 5%: about one hour in twenty is completely empty. The probability of receiving **exactly 3** is $e^{-3}\cdot3^3/3!\approx0.224$, and that of receiving **six or more** is about 8.4%: useful for deciding how many people should be packing.

> 📐 **Where the formula comes from: Poisson as a limit of the binomial.** Cut the hour into $n$ very small intervals (say $n=3600$ seconds). In each one, an order arrives with a tiny probability $p=\lambda/n$ (so that the mean $np$ stays equal to $\lambda$). The number of orders is then binomial$(n,\lambda/n)$ and
>
> $$P(X=k)=\binom nk\Bigl(\frac\lambda n\Bigr)^k\Bigl(1-\frac\lambda n\Bigr)^{n-k}
> =\frac{\lambda^k}{k!}\cdot\frac{n(n-1)\cdots(n-k+1)}{n^k}\cdot\Bigl(1-\frac\lambda n\Bigr)^{n}\Bigl(1-\frac\lambda n\Bigr)^{-k}.$$
>
> As $n\to\infty$: the fraction $\frac{n(n-1)\cdots(n-k+1)}{n^k}\to1$ (there are $k$ factors, each tending to 1); $(1-\lambda/n)^n\to e^{-\lambda}$ (the definition of the exponential); $(1-\lambda/n)^{-k}\to1$. What remains is $e^{-\lambda}\lambda^k/k!$. $\blacksquare$

A numerical check confirms that the convergence is fast: for $n=1000$ and $p=0.003$, the binomial and the Poisson distribution with parameter $\lambda=3$ are almost indistinguishable.

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Binomial$(1000,\,0.003)$ | 0.04956 | 0.14914 | 0.22415 | 0.22438 | 0.16828 | 0.10087 |
| Poisson$(3)$ | 0.04979 | 0.14936 | 0.22404 | 0.22404 | 0.16803 | 0.10082 |

**Rule of thumb**: when $n$ is large and $p$ small, you can replace Binomial$(n,p)$ with Poisson$(np)$.

### 2.2.5 Continuous variables: the density

For a continuous variable, the distribution is given by a **density** $f$: a nonnegative function whose total area is 1, with

$$P(a\le X\le b)=\int_a^b f(x)\,dx.$$

This is where the integral from chapter 1 comes into its own: a probability is an **area**. Three essential continuous distributions:

![Three continuous distributions: uniform, exponential, normal.](figures/ch02-continuous-distributions.png)

#### The uniform distribution: "no preference"

$X\sim\mathcal{U}(a,b)$: all values in $[a,b]$ are equally likely, with density $\frac1{b-a}$. A customer calls at a time uniformly spread between 0 and 10 minutes past the hour: $P(X\le3)=3/10$. The computer's random generator produces $\mathcal{U}(0,1)$ values; all the other distributions are made from them.

#### The exponential distribution: the waiting time

$X\sim\text{Exp}(\lambda)$ with density $f(x)=\lambda e^{-\lambda x}$ for $x\ge0$. It is the **waiting time** between two events of a Poisson process (we met it in 1.2.3). Its cumulative distribution function is $F(x)=1-e^{-\lambda x}$, so

$$P(X>x)=e^{-\lambda x}.$$

If customers arrive at a rate of $\lambda=0.5$ per minute (one every 2 minutes on average), the probability of waiting **more than 3 minutes** for the next customer is $e^{-0.5\times3}=e^{-1.5}\approx0.223$. The **median** waiting time is $\ln2/\lambda\approx1.39$ min: lower than the mean (2 min), because the exponential distribution is **skewed**, with a few very long waits that pull the mean upward. Nine waits out of ten last less than $\ln10/\lambda\approx4.61$ min.

> 📐 **The memoryless property.** If you have already waited 2 minutes without seeing a customer, the probability of waiting another 3 minutes is **the same** as if you had just arrived. Proof:
>
> $$P(X>s+t\mid X>s)=\frac{P(X>s+t)}{P(X>s)}=\frac{e^{-\lambda(s+t)}}{e^{-\lambda s}}=e^{-\lambda t}=P(X>t).\ \blacksquare$$
>
> The first equality is the definition of conditional probability (because $\{X>s+t\}\subset\{X>s\}$). The process "does not remember" what happened: there is no "delay" to make up. (Counterintuitive for a bus that is supposed to come every 10 minutes, but exact for truly random arrivals.)

#### The normal distribution: the bell curve

$X\sim\mathcal{N}(\mu,\sigma^2)$, with density

$$f(x)=\frac1{\sigma\sqrt{2\pi}}\exp\Bigl(-\frac{(x-\mu)^2}{2\sigma^2}\Bigr).$$

Two parameters: $\mu$ **centers** the bell, $\sigma$ (the standard deviation) measures its **spread**. You meet it everywhere: heights, measurement errors, sample means (we will see why in 2.4).

The shop's daily sales roughly follow $\mathcal{N}(\mu=120,\ \sigma=15)$. There is no closed formula for the cumulative distribution function: we use the computer (`stats.norm(120, 15).sf(150)`, for example). It gives $P(X>150)\approx0.0228$ (about two days in a hundred), $P(105<X<135)\approx0.683$, and 95% of days stay below 144.7 sales.

![Daily sales follow N(120, 15²). A day with more than 150 sales happens about 2 times in 100.](figures/ch02-normal-areas.png)

**Standardizing: the $z$-score.** How do we compare values from different distributions? We measure **how many standard deviations** away from the center we are:

$$z=\frac{x-\mu}{\sigma}.$$

If $X\sim\mathcal{N}(\mu,\sigma^2)$, then $Z=(X-\mu)/\sigma\sim\mathcal{N}(0,1)$, the **standard normal distribution**. A day with 150 sales corresponds to $z=(150-120)/15=2$: two standard deviations above the mean. All normal probabilities come down to those of $\mathcal{N}(0,1)$, for which three landmarks are worth remembering:

| Interval | Probability |
|---|---|
| $\mu\pm1\sigma$ | about **68%** (0.6827) |
| $\mu\pm2\sigma$ | about **95%** (0.9545) |
| $\mu\pm3\sigma$ | about **99.7%** (0.9973) |

The quantile that leaves 2.5% of probability on each side is **1.96**: this number will keep appearing in the confidence intervals of chapter 3.

> 🧪 **A quick "is this normal?" test.** A day with 190 sales ($z=4.67$) would be extraordinarily rare if the distribution really were normal (about 1 chance in 650,000 of being that high). If it happens, the distribution is probably the wrong one, or something special took place (a promotion, a holiday). Spotting values with a very large $|z|$ is the basic method of anomaly detection.

### 2.2.6 Which distribution should you choose?

| Situation | Distribution | Parameters |
|---|---|---|
| a yes/no | Bernoulli | $p$ |
| number of successes in $n$ independent trials | Binomial | $n,\ p$ |
| number of events in an interval, rate $\lambda$ | Poisson | $\lambda$ |
| waiting time between two events | Exponential | $\lambda$ |
| no preference over an interval | Uniform | $a,\ b$ |
| sum of many small effects, measurements | Normal | $\mu,\ \sigma$ |

> ✅ **Key takeaways (random variables and distributions).**
>
> - A random variable is a number that comes from chance. Discrete: we describe $P(X=k)$. Continuous: we describe a density, and probabilities are **areas**.
> - The cumulative distribution function is $F(x)=P(X\le x)$; with `scipy.stats`: `pmf/pdf`, `cdf`, `sf`, `ppf`, `rvs`.
> - Bernoulli (yes/no), binomial (counting successes, $\binom nk p^k(1-p)^{n-k}$), Poisson (rare events, $e^{-\lambda}\lambda^k/k!$).
> - Exponential: waiting time, memoryless. Normal: bell curve, $z$-score, 68-95-99.7 rule.
> - Simulate to check your formulas (see the workbook).

> 📒 **Practice.** Workbook, chapter 2: exercises 2.4 to 2.6.


## 2.3 Expected value, variance, covariance

A complete distribution (a curve, a table) is rich but cumbersome. In practice, we sum it up in **a few numbers**: where is its center? How far does it spread? How do two variables move together? This section defines these three summaries, proves their properties and applies them to decisions with real figures.

### 2.3.1 The expected value: the "long-run" average

> 💡 **Intuition.** The **expected value** $E[X]$ is the average value $X$ would take if the experiment were repeated a very large number of times. It is a **weighted average**: each value counts in proportion to its probability.

For a discrete variable and for a continuous variable (with density $f$):

$$E[X]=\sum_k k\,P(X=k)\qquad\text{and}\qquad E[X]=\int_{-\infty}^{+\infty}x\,f(x)\,dx.$$

**Example 1: the die.** $E[X]=1\cdot\tfrac16+2\cdot\tfrac16+\dots+6\cdot\tfrac16=\tfrac{21}6=3.5$. Notice that the expected value is **not** a possible value: you will never roll a 3.5. It is a center of gravity, not a result.

**Example 2: a decision.** The owner is wondering whether to launch a new lamp. She considers three scenarios for the profit of the first quarter:

| Scenario | Probability | Profit (\$) |
|---|---:|---:|
| Big success | 0.3 | +5,000 |
| Moderate success | 0.5 | +1,000 |
| Failure | 0.2 | −3,000 |

$$E[X]=0.3\times5000+0.5\times1000+0.2\times(-3000)=1500+500-600=1400.$$

The launch earns **on average** \$1,400. A safe alternative would earn \$1,200. Should she launch? The expected value alone says yes, but it says nothing about the **risk**: there is a 20% chance of losing money. That is exactly the role of the variance, below.

#### Properties of the expected value

> 📐 **Linearity.** For any variables $X$, $Y$ and constants $a$, $b$:
>
> $$E[aX+b]=aE[X]+b,\qquad E[X+Y]=E[X]+E[Y].$$
>
> *Proof of the first (discrete case).* $E[aX+b]=\sum_k(ak+b)P(X=k)=a\sum_k kP(X=k)+b\sum_kP(X=k)=aE[X]+b\cdot1$. $\blacksquare$
>
> The second is proved in the same way with a double sum. It is **always true, even if $X$ and $Y$ are dependent**: that is what makes it so powerful.

**Example of use.** If daily sales have an expected value of 120 items at \$25 each, the revenue $25X$ has expected value $25\times120=3{,}000$ dollars: we simply multiply.

**An elegant application: the expected value of a binomial.** A binomial $X\sim\text{Bin}(n,p)$ is the sum of $n$ Bernoulli variables: $X=B_1+\dots+B_n$, with $E[B_i]=1\cdot p+0\cdot(1-p)=p$. By linearity,

$$E[X]=E[B_1]+\dots+E[B_n]=np.$$

Without a single calculation involving $\binom nk$! For our 20 visitors at 20%: $E[X]=4$, as we had guessed.

| Distribution | Expected value |
|---|---|
| Bernoulli$(p)$ | $p$ |
| Binomial$(n,p)$ | $np$ |
| Poisson$(\lambda)$ | $\lambda$ |
| Exponential$(\lambda)$ | $1/\lambda$ |
| Uniform$(a,b)$ | $(a+b)/2$ |
| Normal$(\mu,\sigma^2)$ | $\mu$ |

> ⚠️ **Careful: $E[XY]\neq E[X]E[Y]$ in general**, and $E[f(X)]\neq f(E[X])$ in general. Example: for the die, $E[X^2]=\tfrac{91}6\approx15.17$, whereas $(E[X])^2=12.25$. The gap between these two numbers is precisely the **variance**.

### 2.3.2 The variance: measuring spread

Two shopkeepers each make an average profit of \$1,000 a month. For one, it is always between 950 and 1,050. For the other, it swings from −2,000 to +4,000. Same expected value, very different risks. The **variance** measures the typical distance from the center:

$$\operatorname{Var}(X)=E\bigl[(X-\mu)^2\bigr],\qquad \mu=E[X].$$

We take the **square** of the deviation so that positive and negative deviations do not cancel out. The **standard deviation** $\sigma=\sqrt{\operatorname{Var}(X)}$ brings the result back to the original unit (dollars, not dollars²).

> 📐 **Computing formula ("mean of the squares minus square of the mean").**
>
> $$\operatorname{Var}(X)=E[X^2]-\bigl(E[X]\bigr)^2.$$
>
> *Proof.* Expand the square: $(X-\mu)^2=X^2-2\mu X+\mu^2$. By linearity, $E[(X-\mu)^2]=E[X^2]-2\mu E[X]+\mu^2=E[X^2]-2\mu^2+\mu^2=E[X^2]-\mu^2$. $\blacksquare$

*(Reminder from the ➕ section on numerical analysis: this formula is perfect on paper, but dangerous on a computer if $\mu$ is large compared with $\sigma$.)*

**Back to the lamp.** Let us compute $E[X^2]$, then the variance:

$$E[X^2]=0.3\times5000^2+0.5\times1000^2+0.2\times3000^2=7.5\cdot10^6+0.5\cdot10^6+1.8\cdot10^6=9.8\cdot10^6,$$

$$\operatorname{Var}(X)=9.8\cdot10^6-1400^2=9.8\cdot10^6-1.96\cdot10^6=7.84\cdot10^6,\qquad\sigma=2800\ \text{dollars}.$$

The standard deviation (\$2,800) is **twice as large** as the expected value (\$1,400): this option is very risky. Compared with the safe option at \$1,200, the average gain is only \$200 higher while the risk is considerable. Many people (and many shop owners) would prefer the safe option. There is no mathematically "right" answer: the variance **quantifies** the risk so that the decision is an informed one.

#### Properties of the variance

> 📐 **Effect of a change of scale.** $\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.
>
> *Proof.* $E[aX+b]=a\mu+b$, so $(aX+b)-E[aX+b]=a(X-\mu)$ and $\operatorname{Var}(aX+b)=E[a^2(X-\mu)^2]=a^2\operatorname{Var}(X)$. $\blacksquare$
>
> Consequences: adding a constant ($+b$) does not change the spread; multiplying by $a$ multiplies the standard deviation by $|a|$. Converting dollars into another currency multiplies the standard deviation by the exchange rate, and that is all.

> 📐 **Sum of independent variables.** If $X$ and $Y$ are **independent**, $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)$. (We prove the general case in 2.3.3.)

**Variance of a binomial.** For a Bernoulli $B_i$: $E[B_i^2]=p$ (because $B_i^2=B_i$), so $\operatorname{Var}(B_i)=p-p^2=p(1-p)$. For $X=\sum B_i$ with independent $B_i$: $\operatorname{Var}(X)=np(1-p)$.

| Distribution | Variance |
|---|---|
| Bernoulli$(p)$ | $p(1-p)$ |
| Binomial$(n,p)$ | $np(1-p)$ |
| Poisson$(\lambda)$ | $\lambda$ (variance = expected value!) |
| Exponential$(\lambda)$ | $1/\lambda^2$ |
| Uniform$(a,b)$ | $(b-a)^2/12$ |
| Normal$(\mu,\sigma^2)$ | $\sigma^2$ |

A simulation of 200,000 draws from four of these distributions (binomial, Poisson, exponential and normal) recovers the values in these two tables to within 1% (for example, 4.004 for the expected value of a binomial$(20,\,0.2)$ against 4 in theory, and 3.209 for its variance against 3.2).

The **Poisson distribution** has the special property that its variance equals its expected value. If the owner's orders vary *much more* than their mean (this is called **overdispersion**), it is a sign that the Poisson model is too simple.

### 2.3.3 Covariance and correlation: moving together

> 💡 **Intuition.** On days when the owner spends more on advertising, does she sell more? We want to measure whether two variables **vary in the same direction**. Each day, we look at whether $X$ is above its mean and whether $Y$ is too: if the two deviations have **the same sign** most of the time, the covariance is positive.

$$\operatorname{Cov}(X,Y)=E\bigl[(X-\mu_X)(Y-\mu_Y)\bigr]=E[XY]-E[X]E[Y].$$

**Worked by hand.** Four weeks: advertising spend $x=(10,20,30,40)$ in dollars and sales $y=(12,18,26,32)$.

- Means: $\bar x=25$, $\bar y=22$.
- Deviations from the mean: $x-\bar x=(-15,-5,5,15)$ and $y-\bar y=(-10,-4,4,10)$.
- Products: $(150,\ 20,\ 20,\ 150)$, which add up to 340, so the covariance is $340/4=85$.

A programming pitfall lurks here: libraries do not all divide by the same number.

```python
import numpy as np
x = np.array([10, 20, 30, 40.0]); y = np.array([12, 18, 26, 32.0])
print("by hand (÷ n)   :", ((x - x.mean()) * (y - y.mean())).mean())
print("np.cov  (÷ n-1) :", np.cov(x, y)[0, 1].round(2))
```
<!--output-->
```text
by hand (÷ n)   : 85.0
np.cov  (÷ n-1) : 113.33
```

> ⚠️ **$n$ or $n-1$?** `np.cov` divides by $n-1$ (unbiased estimator, section 3.2) and gives 113.33; the formula for the **distribution** divides by $n$. For large samples the difference disappears; here, with $n=4$, it is visible. We will come back to this.

**The problem: covariance depends on the units.** If we measure the spending in cents, the covariance is multiplied by 100 even though the relationship has not changed! We **normalize** by dividing by the standard deviations, which gives Pearson's **correlation**:

$$\rho_{XY}=\frac{\operatorname{Cov}(X,Y)}{\sigma_X\,\sigma_Y}\in[-1,\ 1].$$

> 📐 **Why $\rho$ is always between −1 and 1.** This is exactly the Cauchy-Schwarz inequality from chapter 1! Put the deviations from the mean $(x_i-\bar x)$ in a vector $\mathbf{u}$ and $(y_i-\bar y)$ in $\mathbf{v}$. Then $\operatorname{Cov}\propto\mathbf{u}\cdot\mathbf{v}$, $\sigma_X\propto\lVert\mathbf{u}\rVert$, $\sigma_Y\propto\lVert\mathbf{v}\rVert$ (the factors of $1/n$ cancel out in the ratio), and
>
> $$\rho=\frac{\mathbf{u}\cdot\mathbf{v}}{\lVert\mathbf{u}\rVert\,\lVert\mathbf{v}\rVert}=\cos\theta\in[-1,1].$$
>
> **Correlation is the cosine of the angle between the two vectors of deviations.** $\rho=1$: same direction; $\rho=-1$: opposite directions; $\rho=0$: perpendicular (orthogonal) vectors. $\blacksquare$

Here, $\rho=\dfrac{85}{\sqrt{125\times58}}\approx0.998$, an almost perfectly linear relationship.

![Four scatter plots and their correlations. The last one shows that zero correlation does not imply independence.](figures/ch02-correlations.png)

> ⚠️ **Three essential warnings.**
>
> 1. **Correlation is not causation.** Ice cream sales and sunburns are correlated; neither causes the other: the heat explains both. (Volume II has an optional chapter on this, causal inference.)
> 2. **Independent ⇒ uncorrelated, but not the other way around.** The last scatter plot in the figure is a parabola: $Y$ is a **function** of $X$ (give or take a little noise), so it is strongly dependent, and yet $\rho\approx0$. This happens because $\rho$ only detects **linear** relationships.
> 3. **Always look at the scatter plot.** A single number can hide a very different structure (we will show it with the "quartet" in section 3.1).

> 📐 **Variance of a sum (general case).** $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)+2\operatorname{Cov}(X,Y)$.
>
> *Proof.* Let $\tilde X=X-\mu_X$ and $\tilde Y=Y-\mu_Y$. Then $\operatorname{Var}(X+Y)=E[(\tilde X+\tilde Y)^2]=E[\tilde X^2]+2E[\tilde X\tilde Y]+E[\tilde Y^2]$, which is indeed $\operatorname{Var}X+2\operatorname{Cov}(X,Y)+\operatorname{Var}Y$. $\blacksquare$
>
> If $X$ and $Y$ are independent, $\operatorname{Cov}=0$ and we recover the additivity of variances.

**Example: diversification.** The daily sales of two products, $X$ and $Y$, each have a mean of 50 and a standard deviation of 10. How variable are the **total** sales $X+Y$?

- If the two products are **positively correlated** ($\rho=+0.5$): $\operatorname{Var}=100+100+2\times0.5\times100=300$, so $\sigma\approx17.3$.
- If the two products are **negatively correlated** ($\rho=-0.5$: when one sells badly, the other sells well): $\operatorname{Var}=100+100-100=100$, so $\sigma=10$.

Same means, same individual standard deviations, but a total that is **much less variable** (a standard deviation of 10 instead of 17) when the products offset each other. This is the principle of **diversification**: we combine products (or investments) whose ups and downs do not coincide, to stabilize the whole. A simulation of 100,000 days confirms these two values (17.29 and 9.97).

#### The covariance matrix

With several variables, we put all the variances and covariances in a **covariance matrix** $\boldsymbol\Sigma$: variances on the diagonal, covariances elsewhere. It is **symmetric** and its eigenvalues are **never negative**; it is the matrix whose eigenvectors we computed in 1.1.3 (a preview of PCA).

The **correlation** matrix is its "normalized" version: 1s on the diagonal and everything between −1 and 1. Take three variables measured over 365 days: temperature, number of visits and sales. We get correlations of 0.76 between temperature and visits, 0.84 between visits and sales, and 0.67 between temperature and sales. The temperature-sales correlation, a little weaker, is an **indirect** effect: temperature acts on visits, which act on sales.

> ✅ **Key takeaways (expected value, variance, covariance).**
>
> - $E[X]$ = weighted long-run average; **linear**: $E[aX+b]=aE[X]+b$, and $E[X+Y]=E[X]+E[Y]$ always.
> - $\operatorname{Var}(X)=E[(X-\mu)^2]=E[X^2]-\mu^2$; $\sigma=\sqrt{\operatorname{Var}}$; $\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.
> - $\operatorname{Var}(X+Y)=\operatorname{Var}X+\operatorname{Var}Y+2\operatorname{Cov}(X,Y)$: the covariance measures how the variables combine.
> - $\rho=\operatorname{Cov}/(\sigma_X\sigma_Y)$ is a **cosine**: between −1 and 1, with no unit. It measures only the **linear** link, and never proves causation.
> - The covariance matrix holds all the covariances; it is the central object of PCA.

> 📒 **Practice.** Workbook, chapter 2: application 2.5 (diversification and covariance matrix), exercises 2.7 and 2.8.


## 2.4 The law of large numbers and the central limit theorem

These two results are the **reason statistics exists**. The first says: *with enough data, the observed mean gets close to the true value.* The second says: *and the error that remains almost always follows the same bell curve.* Together, they let us turn a sample into a numerical conclusion with a margin of error.

### 2.4.1 The sample mean is itself a random variable

Let us observe $n$ customers and write $X_1,\dots,X_n$ for the amounts of their baskets. These variables are **independent and identically distributed** (we write **i.i.d.**): independent of one another, and drawn from the same distribution, with expected value $\mu$ and variance $\sigma^2$. Their **sample mean** is

$$\bar X_n=\frac{X_1+\dots+X_n}{n}.$$

A crucial point that many beginners miss: **$\bar X_n$ is itself random**. If we take another sample of $n$ customers, we get another mean. What is its distribution? From the properties in section 2.3:

$$E[\bar X_n]=\frac1n\sum E[X_i]=\mu,\qquad \operatorname{Var}(\bar X_n)=\frac1{n^2}\sum\operatorname{Var}(X_i)=\frac{n\sigma^2}{n^2}=\frac{\sigma^2}{n}.$$

- The sample mean is **centered on the true mean** $\mu$ (we say it is **unbiased**).
- Its spread is $\sigma/\sqrt n$, called the **standard error**. It **decreases** as $n$ increases, but only like $1/\sqrt n$: to divide the error by 2, you need **4 times** more data; to divide it by 10, you need 100 times more.

> 💡 **Why is the variance divided by $n$?** When we average, one customer's positive deviations partly offset another's negative deviations. The randomness gets "diluted": it is the same phenomenon as the diversification seen in 2.3.3.

### 2.4.2 The law of large numbers

> 📐 **Statement (weak law of large numbers).** If $X_1,X_2,\dots$ are i.i.d. with expected value $\mu$ and finite variance, then for every $\varepsilon>0$,
>
> $$P\bigl(|\bar X_n-\mu|\ge\varepsilon\bigr)\xrightarrow[n\to\infty]{}0.$$
>
> In words: the probability that the observed mean strays from $\mu$ by $\varepsilon$ or more **tends to 0**.

Let us see it in action on the shop's conversion rate (true value $p=0.205$). Four independent "experiments" observe visitors one by one and record the proportion of buyers as they go:

![Left: the observed proportion settles on the true value, whatever the start. Right: with a Cauchy distribution, the mean never converges.](figures/ch02-lln.png)

At first, the curves are chaotic (with 3 visitors, the proportion is 0, 33% or 67%…); then they **flatten out** around 0.205. That is the law of large numbers.

> 📐 **Proof.** It rests on a very useful inequality.
>
> **Markov's inequality.** For a variable $Y\ge0$ and $a>0$: $P(Y\ge a)\le E[Y]/a$.
> *Proof.* $E[Y]\ge E[Y\cdot\mathbb 1_{Y\ge a}]\ge a\,P(Y\ge a)$. $\blacksquare$
>
> **Chebyshev's inequality.** Apply Markov to $Y=(X-\mu)^2$ with $a=\varepsilon^2$:
> $$P(|X-\mu|\ge\varepsilon)\le\frac{\operatorname{Var}(X)}{\varepsilon^2}.$$
>
> **Conclusion.** Applied to $\bar X_n$, whose variance is $\sigma^2/n$:
> $$P\bigl(|\bar X_n-\mu|\ge\varepsilon\bigr)\le\frac{\sigma^2}{n\,\varepsilon^2}\xrightarrow[n\to\infty]{}0.\ \blacksquare$$

The proof even gives **quantitative** information: the bound decreases like $1/n$. Let us use it. How many visitors must we observe for the measured proportion to be within **±2 points** of the truth with a probability of at least 95%? Here $\sigma^2=p(1-p)=0.163$ and $\varepsilon=0.02$; we want $\dfrac{0.163}{n\times0.0004}\le0.05$, that is

$$n\ \ge\ \frac{0.163}{0.05\times0.0004}=8{,}150.$$

So Chebyshev guarantees the result from about **8,150 visitors** on. This bound is **safe but very pessimistic** (it works for *any* distribution). The central limit theorem, below, will do much better.

> ⚠️ **The gambler's fallacy.** "The roulette wheel has landed on red 5 times, so black is *due*." Wrong: the law of large numbers does **not** say that chance "makes up for" the past. Each draw is independent. It says that the **proportion** settles down because the first draws are **diluted** in a mass of future draws, not because the future corrects the past.

> 🧪 **When it fails: the Cauchy distribution.** The graph on the right shows the running mean of draws from a Cauchy distribution, whose tails are so heavy that it **has no expected value**: gigantic values turn up regularly and wreck the mean. The mean *never* settles down. The moral: the assumptions of a theorem matter. In real data (incomes, file sizes, city populations), **extreme values** can make the mean unstable; we then use the **median**, which is more robust.

### 2.4.3 The central limit theorem

The law of large numbers says *where* the mean is going; the **central limit theorem** (CLT) says *how it fluctuates around that point*.

> 📐 **Statement.** Let $X_1,\dots,X_n$ be i.i.d. with expected value $\mu$ and finite variance $\sigma^2$. Then, when $n$ is large,
>
> $$\frac{\bar X_n-\mu}{\sigma/\sqrt n}\ \approx\ \mathcal N(0,1),\qquad\text{that is,}\qquad \bar X_n\approx\mathcal N\!\Bigl(\mu,\ \frac{\sigma^2}n\Bigr).$$

The reach of this result is astonishing: **whatever the original distribution** (skewed, discrete, strange), the mean of a large number of observations is **approximately normal**. This is why the bell curve is everywhere: *many phenomena are the sum of many small independent effects.*

**Let us see it.** Start from the exponential distribution (very skewed, see 2.2.5) and look at the distribution of the mean of $n=1,2,10,50$ observations, over 20,000 samples. The orange curve is the normal distribution predicted by the CLT.

![Distribution of the sample mean for exponential draws. At n = 1 we see the original distribution; by n = 10 the bell appears; at n = 50 it is almost perfect. The orange curve is the normal distribution predicted by the CLT.](figures/ch02-clt.png)

The same result can be measured with a single number, the **skewness** of the distribution, which is 0 for a perfect bell. On the same simulations (exponential with mean 1, so standard deviation 1):

| $n$ | 1 | 2 | 10 | 50 | 500 |
|---|---:|---:|---:|---:|---:|
| Mean of the means | 0.997 | 1.005 | 0.999 | 1.000 | 0.999 |
| Standard deviation of the means | 1.004 | 0.706 | 0.316 | 0.141 | 0.045 |
| Theory $1/\sqrt n$ | 1.000 | 0.707 | 0.316 | 0.141 | 0.045 |
| Skewness | +2.02 | +1.41 | +0.59 | +0.29 | +0.12 |

We observe three things: the mean stays at 1 (unbiased); the standard deviation follows the $1/\sqrt n$ law; the skewness fades away (from 2 at $n=1$ toward 0).

> 📐 **Idea of the proof (sketch).** We study the **moment generating function** $M(t)=E[e^{tZ}]$ of the standardized variable $Z_n=\sqrt n(\bar X_n-\mu)/\sigma$. By independence, $M_{Z_n}(t)=\bigl[M(t/\sqrt n)\bigr]^n$, where $M$ is that of a single standardized variable. A Taylor expansion gives $M(s)=1+\tfrac{s^2}2+o(s^2)$ (the term in $s$ disappears because the expected value is zero, and the coefficient of $s^2$ is $\operatorname{Var}/2=\tfrac12$). So $M_{Z_n}(t)=\bigl(1+\tfrac{t^2}{2n}+o(1/n)\bigr)^n\to e^{t^2/2}$, which is precisely the moment generating function of $\mathcal N(0,1)$. A complete proof, with characteristic functions, belongs to ➕ measure theory (section 2.5).

### 2.4.4 Three uses of the central limit theorem

**Use 1: a probability about a mean.** The shop's baskets are very skewed (many small purchases, a few big ones); suppose they are exponential with mean \$60, so with standard deviation \$60. The owner looks at the next 40 baskets. What is the probability that their **mean exceeds \$70**?

By the CLT, $\bar X_{40}\approx\mathcal N\bigl(60,\ 60^2/40\bigr)$, with standard error $60/\sqrt{40}\approx9.49$. The $z$-score is $(70-60)/9.49\approx1.05$, hence $P\approx0.146$. A simulation of 200,000 samples of 40 baskets gives 0.148: the normal approximation is very close (it very slightly underestimates the right tail, because of the skewness of the original distribution). Notice what the CLT has done: **without knowing the distribution of the baskets**, only their mean and standard deviation, we have answered a probability question.

**Use 2: how many visitors do we need?** Let us take up the question from 2.4.2 again, with the CLT. The observed proportion is $\hat p\approx\mathcal N\bigl(p,\ p(1-p)/n\bigr)$. With probability 95%, $\hat p$ is within $1.96$ standard errors of $p$ (the famous 1.96 from 2.2.5). So we want

$$1.96\sqrt{\frac{p(1-p)}n}\le\varepsilon\iff n\ge\Bigl(\frac{1.96}{\varepsilon}\Bigr)^2p(1-p)=\Bigl(\frac{1.96}{0.02}\Bigr)^2\times0.163\approx1{,}565.$$

The CLT asks for about **1,565 visitors** instead of 8,150: **5 times fewer**. This is the **sample size** formula used in surveys and A/B tests (chapter 3). A simulation checks that 1,570 visitors are indeed enough: the observed proportion falls within 2 points of the truth in 95.1% of samples.

**Use 3: the normal approximates the binomial.** A binomial is a sum of $n$ Bernoulli variables, so the CLT says that for large $n$, $\text{Bin}(n,p)\approx\mathcal N\bigl(np,\ np(1-p)\bigr)$. With 100 visitors and a 20% conversion rate, what is the probability of getting **at least 30 buyers**? The binomial gives exactly $0.0112$. The normal approximation $\mathcal N(20,\,4^2)$ gives $0.0062$ if we cut at 30, but $0.0088$ with the **continuity correction** (cutting at 29.5 rather than 30): we are replacing discrete bars with a continuous curve, and the "30" bar occupies the interval $[29.5,\,30.5]$, which noticeably improves the approximation.

### 2.4.5 A word of caution

The CLT is an **asymptotic** result: "$\approx$" becomes exact as $n\to\infty$. From what size on is it valid? It depends on the original distribution:

| Original distribution | Sufficient $n$ (rule of thumb) |
|---|---|
| symmetric (uniform, normal) | a few units to 10 |
| moderately skewed (exponential) | about thirty |
| very skewed, heavy tails | hundreds, or even never (if the variance is infinite) |

> ✅ **Key takeaways (LLN and CLT).**
>
> - $\bar X_n$ is a random variable: $E[\bar X_n]=\mu$, $\operatorname{Var}(\bar X_n)=\sigma^2/n$, **standard error** $=\sigma/\sqrt n$. The error decreases like $1/\sqrt n$: four times more data for half the error.
> - **LLN**: $\bar X_n\to\mu$ (proof by Chebyshev). It says nothing about chance "catching up".
> - **CLT**: $\dfrac{\bar X_n-\mu}{\sigma/\sqrt n}\approx\mathcal N(0,1)$ for *any* distribution with finite variance. It is the bridge between probability and statistics.
> - Uses: probabilities about means, sample size $n\ge(1.96/\varepsilon)^2p(1-p)$, normal approximation of the binomial.
> - The assumptions matter: with very heavy tails (Cauchy), none of this works.

> 📒 **Practice.** Workbook, chapter 2: application 2.3 (choosing a sample size), exercise 2.9.


## 2.5 ➕ Going further: measure theory (what "probability" really means)

> 🧭 **Optional section**, more abstract. You do not need it for the rest of the book. It answers a question that curious readers ask: *"so far, you have told us that a probability is a number between 0 and 1 that obeys certain rules, but for which events is it defined, and why these rules?"*

### 2.5.1 The problem: we cannot measure every set

For a die, everything is simple: $\Omega$ has six elements and we can assign a probability to **any** subset. But take a variable that is **uniform on $[0,1]$**: we would like the probability of an interval to be its **length** ($P([a,b])=b-a$). Can we extend this idea to **all** subsets of $[0,1]$ while keeping reasonable rules (translation invariance, countable additivity)?

**No.** In 1905, Giuseppe Vitali constructed "pathological" sets to which no consistent length can be assigned (the construction uses the axiom of choice). This is not a mere curiosity: it forces us to **limit** the events to which we assign a probability.

### 2.5.2 The framework: a probability space $(\Omega,\mathcal F,P)$

The modern theory (Kolmogorov, 1933) is built on three objects.

- $\Omega$: the **sample space** (all the outcomes).
- $\mathcal F$: a **σ-algebra**, that is, the family of events **we are able to talk about**. It must contain $\Omega$ and be closed under complement and under **countable union**. (For $[0,1]$, we take the **Borel** σ-algebra, generated by the intervals.)
- $P$: a **probability measure** on $\mathcal F$, with $P(\Omega)=1$ and **σ-additivity**: for pairwise mutually exclusive events $A_1,A_2,\dots$,

$$P\Bigl(\bigcup_{i=1}^{\infty}A_i\Bigr)=\sum_{i=1}^{\infty}P(A_i).$$

Note the difference from axiom 3 in 2.1.1: we require additivity for **countably infinite** unions, not only finite ones. This is what makes it possible to take limits (as in the law of large numbers).

> 💡 **Intuition.** The σ-algebra is the list of "allowed questions": "does the variable fall between 0.3 and 0.4?", "is it rational?", "is it in the union of a sequence of intervals?". The measure $P$ answers each one with a number.

### 2.5.3 A surprising consequence: events of probability 0 that do happen

Let $X$ be uniform on $[0,1]$. For every real number $x$, $P(X=x)=0$ (already seen in 2.2.1). And yet $X$ does take *some* value. So an event of probability zero is **not impossible**.

> 📐 **The rationals have probability zero.** The rational numbers in $[0,1]$ form a **countable** set: $q_1,q_2,q_3,\dots$. By σ-additivity,
>
> $$P(X\in\mathbb Q)=\sum_{i=1}^\infty P(X=q_i)=\sum_{i=1}^\infty 0=0.$$
>
> **Almost surely**, a number drawn at random from $[0,1]$ is irrational! (We say that an event is true **almost surely** (a.s.) when its probability is 1.)

### 2.5.4 The expected value as an integral

In measure theory, a **random variable** is a **measurable** function $X:\Omega\to\mathbb R$ (for every question "$X\le x$?", the answer is an event of the σ-algebra). Its expected value is the **Lebesgue integral**:

$$E[X]=\int_\Omega X\,dP .$$

This single definition covers the discrete ($\sum$) and continuous ($\int f$) cases from 2.3.1, but also the **mixed** cases that neither of them handles. Here is a practical example.

> 💡 **A real case: spending "with zeros".** A customer who visits the shop spends **\$0** with a probability of 70% (they look without buying); otherwise their spending follows an exponential distribution with mean \$80. This variable has **neither** a mass function (because it takes a continuum of values) **nor** a density (because it has an "atom" at 0: $P(X=0)=0.7>0$). It is a **mixed** distribution. But its expected value is easy to compute: we split it by case.

$$E[X]=0.7\times0+0.3\times80=24\ \text{dollars}.$$

A simulation of 500,000 customers confirms these figures: 70.0% of zero spending, average spending of \$24.03 (theory: 24), and a **median equal to 0** (70% of customers spend nothing).

Real sales data are very often of this type ("zero-inflated"), which is why you cannot always slap on a normal or exponential distribution without thinking.

> ⚠️ **A practical tip.** For a mixed distribution, the mean (24) and the median (0) tell completely different stories. Summing it up in a single number is misleading; report the share of zeros and the mean among those who buy.

### 2.5.5 Modes of convergence

When we say "$\bar X_n$ converges to $\mu$", we still have to say **in what sense**. For random variables there are several, from the strongest to the weakest:

| Mode | Notation | Meaning | Example |
|---|---|---|---|
| **Almost sure** | $X_n\xrightarrow{a.s.}X$ | for (almost) every "story" $\omega$, the sequence of numbers $X_n(\omega)$ converges in the usual sense | **strong law** of large numbers |
| **In probability** | $X_n\xrightarrow{P}X$ | $P(\lvert X_n-X\rvert>\varepsilon)\to0$ | **weak law** (proved in 2.4.2) |
| **In distribution** | $X_n\xrightarrow{d}X$ | the cumulative distribution functions converge | **CLT** |

We have: a.s. ⟹ in probability ⟹ in distribution (and never the reverse in general). The **strong law** of large numbers, harder to prove, states that for *almost* every sequence of observations, the running mean converges. This is what each of the curves in the figure of section 2.4.2 shows: each path settles down.

> 💡 **Why bother?** For a practitioner, the difference matters mostly in how guarantees are worded: "with 95% probability, my estimate is within ±2 points" is a statement **in probability/in distribution** about *one* sample; "my estimator will eventually give the right value" is an **almost sure** statement about an infinite sequence of data.

### 2.5.6 The density as the derivative of a measure

When do we say that a variable "has a density"? Answer: when its distribution $P_X$ is **absolutely continuous** with respect to Lebesgue measure ("length"), meaning that every set of zero length has zero probability. The **Radon-Nikodym theorem** then guarantees the existence of a density $f$ such that $P_X(A)=\int_Af(x)\,dx$. In the example of spending with zeros, $P_X(\{0\})=0.7$ although $\{0\}$ has zero length: no density, as we had noticed.

> ✅ **Key takeaways (measure theory).**
>
> - We cannot assign a probability to *every* subset: we restrict ourselves to a **σ-algebra** $\mathcal F$.
> - A probability space is $(\Omega,\mathcal F,P)$ with a **σ-additive** $P$.
> - An event of probability 0 is not impossible; "almost surely" = with probability 1.
> - Expected value = Lebesgue integral; it handles mixed distributions (atom + density).
> - Three kinds of convergence: almost sure ⟹ in probability ⟹ in distribution (strong LLN, weak LLN, CLT).

> 📒 **Practice.** Workbook, chapter 2: application 2.6 (spending "with zeros").


## 2.6 ➕ Going further: stochastic processes

> 🧭 **Optional section.** So far, a random variable was a number drawn **once**. A **stochastic process** is a random variable that **evolves over time**: $X_0,X_1,X_2,\dots$ Stock levels, active customers, the price of a share, the number of calls: all of these are sequences of random variables that depend on one another.

### 2.6.1 The random walk

> 💡 **Intuition.** Every day, the stock of a product changes by +1 or −1 at random. Where will it be after 100 days?

We start at $S_0=0$ and set $S_n=S_{n-1}+\xi_n$, where each step $\xi_n$ is $+1$ or $-1$ with probability $\tfrac12$. Since $E[\xi_n]=0$ and $\operatorname{Var}(\xi_n)=1$, the properties from 2.3 (sum of independent variables) give

$$E[S_n]=0,\qquad\operatorname{Var}(S_n)=n,\qquad\sigma(S_n)=\sqrt n.$$

So a random walk has **no trend**, but it strays from 0 by about $\sqrt n$. After 100 steps, we expect to be about 10 away from the origin, not 100! It is the same $\sqrt n$ law as for the standard error.

A simulation of 20,000 walks of 100 steps confirms the theory: the mean of the final positions is close to 0 (0.08) and their standard deviation is 10.08, against $\sqrt{100}=10$ in theory.

By the CLT, $S_n/\sqrt n\approx\mathcal N(0,1)$: about 68% of walks end within $\sqrt n$ of the origin (here, 72%: a little more than 68%, because the bound $\pm10$ is included and the walk only takes even values).

> 🧪 **The random walk is everywhere.** The price of a share is often modeled as a random walk (**Brownian motion** is the continuous limit of the walk when the steps become infinitely small). It also explains why long-term forecasts are so uncertain: uncertainty grows like $\sqrt{\text{time}}$.

### 2.6.2 Markov chains: the future depends only on the present

> 💡 **Intuition.** In a **Markov chain**, the probability of moving to the next state depends only on the **current state**, not on how we got there:
>
> $$P(X_{n+1}=j\mid X_n=i,\ X_{n-1},\dots,X_0)=P(X_{n+1}=j\mid X_n=i)=P_{ij}.$$

Each month, the owner sorts her customers into three states: **Active** (A: at least 2 purchases that month), **Occasional** (O: 1 purchase) and **Inactive** (I: no purchase). She has estimated the transitions from one month to the next:

| from ↓ / to → | Active | Occasional | Inactive |
|---|---:|---:|---:|
| **Active** | 0.80 | 0.15 | 0.05 |
| **Occasional** | 0.30 | 0.50 | 0.20 |
| **Inactive** | 0.10 | 0.20 | 0.70 |

We put these numbers in the **transition matrix** $\mathbf{P}$: each **row** is a probability distribution (it adds up to 1).

**Where will a customer be in 2 months?** A customer who is Active today can be Active in 2 months in several ways: A→A→A, A→O→A, A→I→A. The total probability is $0.8\times0.8+0.15\times0.3+0.05\times0.1=0.64+0.045+0.005=0.69$. But this is **exactly** the matrix product of row A and column A of $\mathbf{P}$! In general:

> 📐 **The $n$-step transition probabilities are the elements of $\mathbf{P}^n$.** (The same mechanism as for counting the paths of a graph in 1.6.3: the law of total probability makes the matrix product appear.)

With NumPy, a matrix power is one function call:

```python
import numpy as np
P = np.array([[0.80, 0.15, 0.05],       # rows: starting state (Active, Occasional, Inactive)
              [0.30, 0.50, 0.20],       # columns: arrival state
              [0.10, 0.20, 0.70]])
print(np.linalg.matrix_power(P, 2).round(3))
```
<!--output-->
```text
[[0.69  0.205 0.105]
 [0.41  0.335 0.255]
 [0.21  0.255 0.535]]
```

We find $0.69$ again in the top left corner: the probability of being Active in 2 months for a customer who is Active today.

**And in 12 months, or 2 years?** We compute higher powers. Here is the "Active" row of $\mathbf{P}^n$, that is, the distribution of the state of a customer who is **Active today**, after $n$ months, followed by that of a customer who is **Inactive** today:

| $n$ (months) | 1 | 3 | 6 | 12 | 24 |
|---|---|---|---|---|---|
| Starting **Active**: (A, O, I) | (0.800, 0.150, 0.050) | (0.624, 0.227, 0.149) | (0.537, 0.245, 0.218) | (0.503, 0.250, 0.247) | (0.500, 0.250, 0.250) |
| Starting **Inactive**: (A, O, I) | (0.100, 0.200, 0.700) | (0.298, 0.266, 0.436) | (0.437, 0.258, 0.305) | (0.494, 0.251, 0.255) | (0.500, 0.250, 0.250) |

Notice: as $n$ grows, **all the rows become identical**. The system "forgets" its starting point: whether a customer began Active or Inactive, the probability of being in each state in 2 years is the same. This limiting distribution $\boldsymbol\pi$ is called the **stationary distribution**.

**Computing it exactly: eigenvalues again!** The stationary distribution satisfies $\boldsymbol\pi\mathbf{P}=\boldsymbol\pi$: it no longer changes after a transition. Transposing, $\mathbf{P}^\top\boldsymbol\pi^\top=\boldsymbol\pi^\top$: it is an **eigenvector of $\mathbf{P}^\top$ for the eigenvalue 1** (section 1.1.3).

We can **check by hand** that $\boldsymbol\pi=(0.5,\ 0.25,\ 0.25)$ works. Active column: $0.5\times0.8+0.25\times0.3+0.25\times0.1=0.4+0.075+0.025=0.5$ ✓. Occasional column: $0.5\times0.15+0.25\times0.5+0.25\times0.2=0.075+0.125+0.05=0.25$ ✓. Inactive column: $0.5\times0.05+0.25\times0.2+0.25\times0.7=0.025+0.05+0.175=0.25$ ✓. To **find** it when we do not know it, we solve this linear system (with $\pi_A+\pi_O+\pi_I=1$), or we ask the computer for the eigenvector of $\mathbf{P}^\top$ for the eigenvalue 1.

In the long run, exactly **50%** of customers are Active, **25%** Occasional and **25%** Inactive. The two other eigenvalues of $\mathbf{P}$ (0.673 and 0.327, both smaller than 1 in absolute value) drive the **speed** of convergence: the smaller they are, the faster the system forgets its past.

**A business application: the long-run value of a customer.** Suppose an Active customer brings in on average \$30 a month, an Occasional one \$10, and an Inactive one \$0. In the long run, the average monthly revenue per customer is $\boldsymbol\pi\cdot\mathbf v=0.5\times30+0.25\times10+0.25\times0=15+2.5=17.5$, that is, **\$17.50 per customer per month**. This quantity lets us **put a figure** on the effect of a campaign: if a win-back campaign raises the Inactive→Active probability from 0.10 to 0.20, all we have to do is change $\mathbf{P}$ and recompute $\boldsymbol\pi$. It is a simple model, but the idea (states, transitions, steady state) is used in loyalty analysis and marketing, and it is the basis of the PageRank algorithm (the web is a Markov chain whose states are the pages).

> 📒 **Practice.** Application 2.4 in the workbook measures the effect of this win-back campaign on long-run revenue.

### 2.6.3 The Poisson process: arrivals at random

A **Poisson process** with rate $\lambda$ models events that arrive at random and independently: calls, orders, breakdowns. It has two **equivalent** faces, both of which we have already met:

- the **number** of events in a duration $t$ follows a **Poisson**$(\lambda t)$ distribution (2.2.4);
- the **waiting times** between successive events are **exponential**$(\lambda)$ and independent (2.2.5).

Let us check that these two faces match: we build the process **only** from its exponential waiting times (at a rate of 3 per hour), then count the arrivals in each hour. Over 50,000 simulated hours, the mean of the counts is 3.005 and their variance 2.98 (theory: 3 and 3, as it should be for a Poisson distribution). The observed frequencies match the Poisson(3) distribution closely:

| Number of orders $k$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Simulated frequency | 0.0492 | 0.1491 | 0.2228 | 0.2241 | 0.1687 | 0.1023 | 0.0511 |
| Poisson(3) | 0.0498 | 0.1494 | 0.2240 | 0.2240 | 0.1680 | 0.1008 | 0.0504 |

The two descriptions really are the same object. This is why queues (counters, servers, call centers) are almost always modeled with this process.

> ✅ **Key takeaways (stochastic processes).**
>
> - A stochastic process is a family $(X_t)$ of random variables indexed by time.
> - **Random walk**: $E[S_n]=0$, $\sigma(S_n)=\sqrt n$; uncertainty grows like $\sqrt{\text{time}}$.
> - **Markov chain**: the future depends only on the present; $n$-step probabilities $=\mathbf{P}^n$; **stationary distribution** = eigenvector of $\mathbf{P}^\top$ for the eigenvalue 1.
> - **Poisson process**: Poisson counts ⇔ exponential waiting times.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 (simulated Poisson process) and 2.4 (Markov chain), exercise 2.10.


## Chapter 2 summary

You can now:

- **compute** probabilities (complement, union, conditional) and **reverse** a condition with Bayes, while watching out for the base rate fallacy;
- **model** a phenomenon with the right distribution (Bernoulli, binomial, Poisson, exponential, normal) and compute probabilities with `scipy.stats`;
- **sum up** a distribution by its expected value and its variance, and measure the link between two variables with covariance and correlation;
- **understand** why a mean becomes reliable (LLN) and why its error is normal (CLT), with a standard error of $\sigma/\sqrt n$;
- (optionally) **place** all of this within the framework of measure theory and stochastic processes.

> 📒 **Practice.** Chapter 2 of the workbook gathers six guided applications and ten solved exercises, graded by difficulty (⭐, ⭐⭐, ⭐⭐⭐).

Chapter 3 turns the problem around: we no longer **know** the distribution, we only have **data**, and we must work out the distribution from them. That is statistics.
