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

```python hide
# Checks every number quoted in section 2.1.
import math
import numpy as np
print("at least one damaged parcel out of 30:", round(1 - 0.98 ** 30, 4))
p_f, sens, false_alarm = 0.01, 0.95, 0.05
p_alert = sens * p_f + false_alarm * (1 - p_f)
print("P(alert) =", round(p_alert, 4), "| P(fraud | 1 alert) =", round(sens * p_f / p_alert, 4))
p = p_f
for i in range(1, 4):
    p = sens * p / (sens * p + false_alarm * (1 - p))
    print(f"after {i} alert(s): {p:.4f}")
prior = {"pos": 14 / 20, "neg": 6 / 20}; likelihood = {"pos": 1 / 14, "neg": 5 / 6}
nn = {c: prior[c] * likelihood[c] for c in prior}; t = sum(nn.values())
print('review with "broken":', {c: round(v / t, 3) for c, v in nn.items()})
rng = np.random.default_rng(3)
car = rng.integers(0, 3, size=100_000)
print("Monty Hall: stay", round((car == 0).mean(), 3), "| switch", round((car != 0).mean(), 3))
def p_birthday(n):
    q = 1.0
    for i in range(n):
        q *= (365 - i) / 365
    return 1 - q
print("birthdays:", {n: round(p_birthday(n), 3) for n in (10, 23, 40, 70)}, "| C(23,2) =", math.comb(23, 2))
print("visits table: P(purchase) =", 205 / 1000, "| P(social | purchase) =", round(60 / 205, 3))
print("Simpson:", [round(a / b, 4) for a, b in [(20, 100), (210, 700), (230, 800), (150, 700), (40, 100), (190, 800)]])
```
<!--output-->
```text
at least one damaged parcel out of 30: 0.4545
P(alert) = 0.059 | P(fraud | 1 alert) = 0.161
after 1 alert(s): 0.1610
after 2 alert(s): 0.7848
after 3 alert(s): 0.9858
review with "broken": {'pos': 0.167, 'neg': 0.833}
Monty Hall: stay 0.333 | switch 0.667
birthdays: {10: 0.117, 23: 0.507, 40: 0.891, 70: 0.999} | C(23,2) = 253
visits table: P(purchase) = 0.205 | P(social | purchase) = 0.293
Simpson: [0.2, 0.3, 0.2875, 0.2143, 0.4, 0.2375]
```
