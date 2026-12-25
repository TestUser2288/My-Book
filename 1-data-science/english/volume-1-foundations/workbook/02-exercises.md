# Chapter 2: Probability — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book (probability, distributions, expected value and variance, the law of large numbers, the central limit theorem). The **applications** are small guided studies with code; the **exercises** are worked out by hand first, then checked by computer. You will need Python with NumPy and SciPy. ⭐ = direct application, ⭐⭐ = reasoning, ⭐⭐⭐ = synthesis.

## Applications

### Application 2.1 — Classifying customer reviews with Bayes' theorem

**Context.** The owner receives dozens of reviews a week. She has read and labeled 40 of them: 28 positive and 12 negative. For three keywords, she counted how many reviews of each type contain them:

| Word | Positive reviews (out of 28) | Negative reviews (out of 12) |
|---|---:|---:|
| "broken" | 2 | 9 |
| "fast" | 18 | 2 |
| "disappointed" | 1 | 8 |

**Goal.** Compute the probability that a new review is negative, based on the words it contains.

**Step 1: a single word, by hand.** A review contains "broken". With $P(\text{neg})=12/40=0.3$, $P(\text{broken}\mid\text{neg})=9/12$ and $P(\text{broken}\mid\text{pos})=2/28$, Bayes' theorem gives

$$P(\text{neg}\mid\text{broken})=\frac{0.75\times0.3}{0.75\times0.3+\tfrac{2}{28}\times0.7}=\frac{0.225}{0.225+0.05}\approx0.818.$$

**Step 2: several words at once.** The **naive** Bayes filter assumes that the words are independent *given the class*: we multiply the likelihoods of the words, also taking into account the words that are **absent** (probability $1-p$). Then we compare the two classes. Let us write it in a few lines:

```python
import numpy as np
n_pos, n_neg = 28, 12
seen = {"broken": (2, 9), "fast": (18, 2), "disappointed": (1, 8)}      # (positive reviews, negative reviews)

def prob_negative(present, smoothing=0):
    """P(negative | words present), the other words of the dictionary being absent."""
    likelihood = {"pos": n_pos / 40, "neg": n_neg / 40}                # priors
    for word, (kp, kn) in seen.items():
        pp = (kp + smoothing) / (n_pos + 2 * smoothing)
        pn = (kn + smoothing) / (n_neg + 2 * smoothing)
        likelihood["pos"] *= pp if word in present else 1 - pp
        likelihood["neg"] *= pn if word in present else 1 - pn
    return likelihood["neg"] / (likelihood["pos"] + likelihood["neg"])

print('"broken" and "disappointed", without "fast":', round(prob_negative({"broken", "disappointed"}), 4))
print('"fast" only                                :', round(prob_negative({"fast"}), 4))
```
<!--output-->
```text
"broken" and "disappointed", without "fast": 0.9949
"fast" only                                : 0.0102
```

The first review has a 99.5% chance of being negative; the second, only 1.0% (so it is almost certainly positive). Both the words that are present *and* the words that are absent weigh in the balance.

**Step 3: the zero trap.** A new word, "refund", appears in 0 positive reviews and 3 negative ones. Its likelihood for the positive class is 0: a single word like this is enough to crush all the information carried by the others, and the product is zero. The classic remedy is **Laplace smoothing**: we add 1 "fictitious" review to each count (and 2 to the total), so that no probability is ever left at zero.

```python
seen["refund"] = (0, 3)
review = {"broken", "fast", "refund"}
print("without smoothing:", round(prob_negative(review), 4))
print("with smoothing   :", round(prob_negative(review, smoothing=1), 4))
```
<!--output-->
```text
without smoothing: 1.0
with smoothing   : 0.7726
```

Without smoothing, the word never seen in a positive review forces a 100% probability of being negative, whatever the word "fast" says. With smoothing, we get 77%: a nuanced verdict, where the contradiction between "fast" and "refund" finally shows.

**Going further.** What happens when you change the prior (for example 50/50 instead of 70/30)? How sensitive is the result to the smoothing (try `smoothing=0.1`)?

### Application 2.2 — Seeing is believing: three results by simulation

**Context.** Three results in the chapter can seem unbelievable. Simulation is the best way to convince yourself: we play the game thousands of times and count.

**Part A — Monty Hall.** Three doors, one car; you choose door 0; the host opens a door without the car among the two others. Do you win more often by switching?

```python
import numpy as np
rng = np.random.default_rng(3)
car = rng.integers(0, 3, size=100_000)         # winning door in each game
# we always chose door 0; if we switch, we win exactly when 0 was wrong
print("wins when staying  :", round((car == 0).mean(), 3))
print("wins when switching:", round((car != 0).mean(), 3))
```
<!--output-->
```text
wins when staying  : 0.333
wins when switching: 0.667
```

**Part B — Birthdays.** In a group of $n$ people, what is the probability that at least two share a birthday? We compare the exact formula (using the complement) with a simulation of 20,000 groups.

```python
def exact(n):
    return 1 - np.prod([(365 - i) / 365 for i in range(n)])

rng = np.random.default_rng(7)
for n in (10, 23, 40):
    groups = rng.integers(0, 365, size=(20_000, n))
    simulated = np.mean([len(set(g)) < n for g in groups])       # is there a duplicate?
    print(f"n = {n:>2}: exact = {exact(n):.3f}   simulated = {simulated:.3f}")
```
<!--output-->
```text
n = 10: exact = 0.117   simulated = 0.119
n = 23: exact = 0.507   simulated = 0.503
n = 40: exact = 0.891   simulated = 0.892
```

**Part C — A Poisson process built from its waiting times.** Orders arrive at a rate of 3 per hour. We build the process **only** from exponential waiting times, then count the orders in each hour and compare with the Poisson distribution with parameter 3.

```python
from scipy import stats
rng = np.random.default_rng(15)
lam, n_hours = 3, 20_000
counts = np.empty(n_hours, dtype=int)
for h in range(n_hours):
    t, k = rng.exponential(1 / lam), 0
    while t <= 1.0:                       # as long as we are within the hour
        k += 1
        t += rng.exponential(1 / lam)     # waiting time until the next order
    counts[h] = k
print("mean, variance of the counts:", counts.mean().round(3), counts.var().round(3), "(theory: 3 and 3)")
for k in range(5):
    print(f"P(N = {k}): simulated = {(counts == k).mean():.4f}   Poisson(3) = {stats.poisson(3).pmf(k):.4f}")
```
<!--output-->
```text
mean, variance of the counts: 2.998 2.932 (theory: 3 and 3)
P(N = 0): simulated = 0.0493   Poisson(3) = 0.0498
P(N = 1): simulated = 0.1479   Poisson(3) = 0.1494
P(N = 2): simulated = 0.2207   Poisson(3) = 0.2240
P(N = 3): simulated = 0.2313   Poisson(3) = 0.2240
P(N = 4): simulated = 0.1688   Poisson(3) = 0.1680
```

Landmarks: in B, the gap between exact and simulated is never more than 0.004; in C, the mean of the counts is 2.998 and their variance 2.93.

**Questions.** (1) How large are the gaps between simulation and theory, and how do they change if you multiply the number of repetitions by 100? (2) In part C, is the observed variance close to the mean? What does that tell you about the Poisson distribution?

### Application 2.3 — Choosing a sample size: Chebyshev versus the CLT

**Context.** The shop wants to estimate its conversion rate (close to 0.205) to within ±2 points with 95% confidence. How many visitors must it observe? The book gives two answers: Chebyshev's bound (valid for any distribution, hence pessimistic) and that of the central limit theorem. Let us see what these two bounds are really worth.

**Step 1: the two sizes.**

```python
import numpy as np
p, eps = 0.205, 0.02
n_cheb = p * (1 - p) / (0.05 * eps**2)
n_clt = (1.96 / eps) ** 2 * p * (1 - p)
print(f"Chebyshev: {n_cheb:,.0f} visitors    CLT: {n_clt:,.0f} visitors    ratio: {n_cheb / n_clt:.2f}")
```
<!--output-->
```text
Chebyshev: 8,149 visitors    CLT: 1,565 visitors    ratio: 5.21
```

**Step 2: the actual coverage.** For a given size $n$, we simulate 100,000 samples and compute the proportion of them whose observed rate is within 2 points of the truth. This proportion should exceed 95%.

```python
rng = np.random.default_rng(6)
for n in (500, 1000, 1565, 3000, 8150):
    rates = rng.binomial(n, p, size=100_000) / n
    print(f"n = {n:>5}: coverage = {(np.abs(rates - p) <= eps).mean():.4f}")
```
<!--output-->
```text
n =   500: coverage = 0.7321
n =  1000: coverage = 0.8827
n =  1565: coverage = 0.9508
n =  3000: coverage = 0.9932
n =  8150: coverage = 1.0000
```

**Reading and questions.** Coverage goes from 73% with 500 visitors to 95.1% with 1,565: that is the CLT's prediction. At 8,150, it is 100% (to the precision of the simulation).

(1) What size is really needed? Is Chebyshev "wrong"? (2) At $n=8{,}150$, what is the coverage? What does "pessimistic bound" mean? (3) If the owner wants a margin of ±1 point instead of ±2, by how much must $n$ be multiplied? Check with the formula, then by simulation.

### Application 2.4 — A Markov chain: the long-run value of a customer

**Context.** Each month, a customer is Active (A), Occasional (O) or Inactive (I). The owner has estimated the transition matrix $\mathbf{P}$ (rows: current state; columns: next month's state) and the average monthly contribution of each state: \$30, \$10 and \$0. She is considering a win-back campaign that would raise the Inactive→Active probability from 0.10 to 0.20.

**Step 1: the current situation.** We compute the stationary distribution and the average monthly revenue it gives.

```python
import numpy as np
P = np.array([[0.80, 0.15, 0.05],
              [0.30, 0.50, 0.20],
              [0.10, 0.20, 0.70]])
value = np.array([30, 10, 0])

def stationary(P):
    """Eigenvector of P^T for the eigenvalue 1, normalized to sum to 1."""
    w, V = np.linalg.eig(P.T)
    pi = np.real(V[:, np.argmin(np.abs(w - 1))])
    return pi / pi.sum()

pi = stationary(P)
print("stationary distribution:", pi.round(3), f"  average monthly revenue: ${pi @ value:.2f}")
```
<!--output-->
```text
stationary distribution: [0.5  0.25 0.25]   average monthly revenue: $17.50
```

**Step 2: the win-back campaign.** We change the "Inactive" row (0.20 to Active, 0.20 to Occasional, so 0.60 of staying inactive) and recompute.

```python
P_campaign = P.copy()
P_campaign[2] = [0.20, 0.20, 0.60]
gain = stationary(P_campaign) @ value - pi @ value
print(f"new revenue: ${stationary(P_campaign) @ value:.2f}; gain: ${gain:.2f} per customer per month")
print(f"with 2,000 customers: ${gain * 2000:,.0f} per month")
```
<!--output-->
```text
new revenue: $19.30; gain: $1.80 per customer per month
with 2,000 customers: $3,596 per month
```

**Step 3: how far is the campaign worth pushing?** We vary the Inactive→Active probability from 0.10 to 0.40 (taking what we add away from "staying inactive").

```python
for q in (0.10, 0.20, 0.30, 0.40):
    Pq = P.copy(); Pq[2] = [q, 0.20, 0.80 - q]
    print(f"Inactive→Active = {q:.2f}: average monthly revenue = ${stationary(Pq) @ value:.2f}")
```
<!--output-->
```text
Inactive→Active = 0.10: average monthly revenue = $17.50
Inactive→Active = 0.20: average monthly revenue = $19.30
Inactive→Active = 0.30: average monthly revenue = $20.43
Inactive→Active = 0.40: average monthly revenue = $21.20
```

The successive gains get smaller: going from 0.10 to 0.20 brings in \$1.80 per customer per month, from 0.20 to 0.30 only \$1.13, and from 0.30 to 0.40 only \$0.77.

**Questions.** (1) What does each eigenvalue of $\mathbf{P}$ other than 1 represent? (2) If the campaign costs \$1.50 per customer per month, is it profitable for $q=0.20$? For $q=0.15$? (3) The model assumes that the transition probabilities are constant. Give two reasons why this is debatable.

### Application 2.5 — Diversification and the covariance matrix

**Context.** Two products have daily sales with mean 50 and standard deviation 10. The more negatively their sales are correlated, the more stable the total. We check the formula $\operatorname{Var}(X+Y)=\operatorname{Var}X+\operatorname{Var}Y+2\operatorname{Cov}(X,Y)$ over a range of correlations, then read a covariance matrix on simulated data.

**Part A — How the variability of the total depends on the correlation.**

```python
import numpy as np
rng = np.random.default_rng(8)
print("   rho   theoretical std   simulated std")
for rho in (-0.8, -0.5, 0.0, 0.5, 0.8):
    cov = [[100, rho * 100], [rho * 100, 100]]
    total = rng.multivariate_normal([50, 50], cov, size=100_000).sum(axis=1)
    print(f"{rho:+6.1f}   {np.sqrt(200 + 200 * rho):15.2f}   {total.std():13.2f}")
```
<!--output-->
```text
   rho   theoretical std   simulated std
  -0.8              6.32            6.34
  -0.5             10.00            9.97
  +0.0             14.14           14.14
  +0.5             17.32           17.30
  +0.8             18.97           18.97
```

**Part B — A covariance matrix with three variables.** Over 365 days, temperature influences visits, which influence sales.

```python
rng = np.random.default_rng(2)
n = 365
temperature = rng.normal(25, 6, n)
visits = 80 + 3 * temperature + rng.normal(0, 15, n)
sales = 0.2 * visits + rng.normal(0, 3, n)
data = np.column_stack([temperature, visits, sales])
print("covariances:\n", np.cov(data.T).round(1))
print("correlations:\n", np.corrcoef(data.T).round(2))
```
<!--output-->
```text
covariances:
 [[ 36.7 106.2  22.6]
 [106.2 529.4 107.1]
 [ 22.6 107.1  31.1]]
correlations:
 [[1.   0.76 0.67]
 [0.76 1.   0.84]
 [0.67 0.84 1.  ]]
```

The more negative the correlation, the more stable the total: the standard deviation goes from 18.97 for $\rho=+0.8$ to 6.32 for $\rho=-0.8$, and the simulation matches the theory to within 0.03.

**Questions.** (1) For what value of $\rho$ is the variability of the total smallest, and what is it? (2) In part B, explain why the temperature-sales correlation (0.67) is weaker than the two others. (3) Compute $\operatorname{Var}(\text{visits}+\text{sales})$ by hand from the covariance matrix, then check with `np.var(data[:,1]+data[:,2], ddof=1)`.

### Application 2.6 — Spending "with zeros": a mixed distribution

**Context.** A visitor spends \$0 with a probability of 70%; otherwise their spending follows an exponential distribution with mean \$80. We compute the summaries of this mixed distribution by hand, then check them by simulation and see why a single number is not enough.

**By hand.** $E[X]=0.3\times80=24$. For the variance: $E[X^2]=0.3\times E[Y^2]$ with $Y\sim\text{Exp}$ of mean 80, so $E[Y^2]=2\times80^2=12{,}800$ and $E[X^2]=3{,}840$; hence $\operatorname{Var}(X)=3{,}840-24^2=3{,}264$ and $\sigma\approx57.1$.

```python
import numpy as np
rng = np.random.default_rng(31)
n = 500_000
buys = rng.random(n) < 0.3
spending = np.where(buys, rng.exponential(80, size=n), 0.0)
print("share of zeros    :", round((spending == 0).mean(), 4))
print("mean, std         :", spending.mean().round(2), spending.std().round(2), "(theory: 24 and 57.1)")
print("median            :", np.median(spending).round(2))
print("mean among buyers :", spending[buys].mean().round(2))
```
<!--output-->
```text
share of zeros    : 0.6998
mean, std         : 24.03 57.09 (theory: 24 and 57.1)
median            : 0.0
mean among buyers : 80.04
```

The simulation gives 70.0% of zeros, a mean of 24.03 and a standard deviation of 57.09 (theory: 24 and 57.1); the median is zero, and the average spending of buyers alone is 80.04.

**Questions.** (1) What is the median of $X$ in theory? Why do the mean and the median tell opposite stories? (2) How would you present this spending to the owner in two numbers rather than one? (3) What share of total revenue comes from the 10% of customers who spend the most? Estimate it with `np.sort` and `cumsum`.

## Exercises

### Exercise 2.1 ⭐ — Union (section 2.1)
For a newsletter: $P(\text{opens})=0.35$, $P(\text{clicks})=0.25$, $P(\text{opens and clicks})=0.10$. What is the probability that a recipient does **at least one** of the two? That they do **neither**?

### Exercise 2.2 ⭐⭐ — Bayes (section 2.1)
At a supplier, 2% of items are defective. An automatic inspection flags 90% of defective items, but also 4% of good items. An item is flagged: what is the probability that it really is defective? Interpret the result.

### Exercise 2.3 ⭐ — "At least one" (section 2.1)
Each parcel has a 2% chance of being damaged, independently of the others. (a) Probability that at least one parcel is damaged out of 50? (b) How many parcels does it take for this probability to exceed 90%?

### Exercise 2.4 ⭐ — Binomial (section 2.2)
Out of 15 visitors from an ad, each one buys with probability 0.3. Compute $P(X=5)$, the expected value and standard deviation of $X$, and $P(X\ge8)$.

### Exercise 2.5 ⭐⭐ — Poisson and exponential (section 2.2)
Customer service receives 4 calls per hour on average (Poisson process). (a) Probability of receiving **no** calls during half an hour? (b) The waiting time between two calls is exponential: what is its mean, and what is the probability of waiting more than 20 minutes? (c) You have already waited 10 minutes without a call: what is the probability of waiting **another** 20 minutes?

### Exercise 2.6 ⭐⭐ — Normal (section 2.2)
The weight of shipped parcels follows $\mathcal N(500\text{ g},\ 40^2)$. (a) Probability that a parcel weighs less than 450 g? (b) Between 460 and 540 g? (c) What weight is exceeded by only 1% of parcels?

### Exercise 2.7 ⭐⭐ — Expected value and variance (section 2.3)
A loyalty game pays out: \$0 with probability 0.80; \$10 with probability 0.15; \$50 with probability 0.05. Compute the expected value, variance and standard deviation of the winnings. If it costs \$5 to play, is the game favorable to the customer? And if the customer plays 100 times, what are the expected value and standard deviation of the total winnings?

### Exercise 2.8 ⭐⭐ — Covariance (section 2.3)
Five customers reported their delivery time ($x=1,2,3,4,5$ days) and their satisfaction ($y=2,4,5,4,5$ out of 5). Compute by hand the covariance (dividing by $n$), the variance of each variable and the correlation. Check with NumPy.

### Exercise 2.9 ⭐⭐⭐ — Central limit theorem (section 2.4)
A customer's basket has a mean of \$45 and a standard deviation of \$30 (a very skewed distribution). We observe 100 customers. (a) What is the approximate distribution of the mean? (b) Probability that the mean exceeds \$50? (c) How many customers must we observe for the standard error of the mean to be below \$1? (d) Check (b) by simulation. Careful: an exponential distribution with mean 45 has a standard deviation of 45, not 30; which skewed distribution with mean 45 and standard deviation 30 can you use instead?

### Exercise 2.10 ⭐⭐⭐ — Markov chain (section 2.6)
Each day, a machine is either **working** (W) or **down** (D). If it is working, it breaks down the next day with probability 0.1. If it is down, it is repaired the next day with probability 0.4. (a) Write the transition matrix. (b) If it is working today, what is the probability that it will be working the day after tomorrow? (c) What proportion of the time is it down in the long run?

## Solutions

### Solution 2.1
$P(\text{at least one})=0.35+0.25-0.10=0.50$. Neither: $1-0.50=0.50$. (We subtract the intersection so as not to count it twice; the complement of "at least one" is "neither".)

### Solution 2.2
Out of 10,000 items: 200 defective, of which 180 are flagged; 9,800 good, of which 392 are flagged by mistake. Total flagged: 572, of which 180 rightly so: $180/572\approx0.315$.

```python
p_def, sens, false_alarm = 0.02, 0.90, 0.04
p_flag = sens * p_def + false_alarm * (1 - p_def)
print("P(defective | flagged) =", round(sens * p_def / p_flag, 4))
```
<!--output-->
```text
P(defective | flagged) = 0.3147
```

Only **31.5%**: even with a good inspection, **two flagged items out of three are fine**, because defects are rare (base rate fallacy). A flag justifies a second check rather than automatic rejection.

### Solution 2.3
(a) $1-0.98^{50}\approx0.636$. (b) We want $1-0.98^n>0.9\iff0.98^n<0.1\iff n>\dfrac{\ln0.1}{\ln0.98}\approx113.97$, so **114 parcels**.

```python
import numpy as np
from scipy import stats
print("(a)", round(1 - 0.98**50, 4))
print("(b)", np.log(0.1) / np.log(0.98), "-> n =", int(np.ceil(np.log(0.1) / np.log(0.98))))
```
<!--output-->
```text
(a) 0.6358
(b) 113.97408559184939 -> n = 114
```

### Solution 2.4
$P(X=5)=\binom{15}5\,0.3^5\,0.7^{10}$. $E[X]=np=4.5$; $\sigma=\sqrt{np(1-p)}=\sqrt{3.15}\approx1.775$; $P(X\ge8)=1-P(X\le7)$.

```python
X = stats.binom(15, 0.3)
print("P(X=5)  =", round(X.pmf(5), 4))
print("E, sigma=", X.mean(), round(X.std(), 3))
print("P(X>=8) =", round(X.sf(7), 4))
```
<!--output-->
```text
P(X=5)  = 0.2061
E, sigma= 4.5 1.775
P(X>=8) = 0.05
```

### Solution 2.5
(a) Over half an hour, $N\sim\text{Poisson}(4\times0.5=2)$: $P(N=0)=e^{-2}\approx0.135$. (b) The waiting time is $\text{Exp}(4/\text{h})$, with mean $1/4$ h $=15$ min. 20 min $=1/3$ h: $P(T>1/3)=e^{-4/3}\approx0.264$. (c) By the memoryless property, the probability is the same: **0.264**.

```python
print("(a)", round(np.exp(-2), 4), round(stats.poisson(2).pmf(0), 4))
T = stats.expon(scale=1 / 4)               # unit: hour
print("(b)", round(T.sf(1 / 3), 4))
print("(c)", round(T.sf(10 / 60 + 1 / 3) / T.sf(10 / 60), 4))
```
<!--output-->
```text
(a) 0.1353 0.1353
(b) 0.2636
(c) 0.2636
```

### Solution 2.6
(a) $z=(450-500)/40=-1.25$, $P=\Phi(-1.25)\approx0.106$. (b) $z$ from $-1$ to $+1$: $\approx0.683$. (c) $z_{0.99}\approx2.326$, so $500+2.326\times40\approx593$ g.

```python
W = stats.norm(500, 40)
print("(a)", round(W.cdf(450), 4))
print("(b)", round(W.cdf(540) - W.cdf(460), 4))
print("(c)", round(W.ppf(0.99), 1))
```
<!--output-->
```text
(a) 0.1056
(b) 0.6827
(c) 593.1
```

### Solution 2.7
$E=0.15\times10+0.05\times50=1.5+2.5=4$ dollars. $E[X^2]=0.15\times100+0.05\times2500=15+125=140$, $\operatorname{Var}=140-16=124$, $\sigma\approx11.1$ dollars. At \$5 a game, the expected **net gain** is $4-5=-1$ dollar: unfavorable on average (it favors the shop). Over 100 (independent) games: expected value $100\times4=400$ dollars, variance $100\times124=12{,}400$, standard deviation $\sqrt{12400}\approx111$ dollars. Notice that the relative standard deviation shrinks: 111/400 = 28% against 11.1/4 = 278% for a single game.

```python
winnings = np.array([0, 10, 50]); probs = np.array([0.8, 0.15, 0.05])
E = (winnings * probs).sum(); V = (winnings**2 * probs).sum() - E**2
print("E =", E, " Var =", round(V, 2), " sigma =", round(np.sqrt(V), 2))
print("100 games: E =", 100 * E, " sigma =", round(np.sqrt(100 * V), 1))
```
<!--output-->
```text
E = 4.0  Var = 124.0  sigma = 11.14
100 games: E = 400.0  sigma = 111.4
```

### Solution 2.8
Means $\bar x=3$, $\bar y=4$. Deviations: $x-\bar x=(-2,-1,0,1,2)$, $y-\bar y=(-2,0,1,0,1)$. Products: $4,0,0,0,2$, which add up to 6, so $\operatorname{Cov}=6/5=1.2$. $\operatorname{Var}(x)=(4+1+0+1+4)/5=2$; $\operatorname{Var}(y)=(4+0+1+0+1)/5=1.2$. $\rho=\dfrac{1.2}{\sqrt{2\times1.2}}=\dfrac{1.2}{1.549}\approx0.775$. Reading: the correlation is *positive*: the slower the delivery, the higher the satisfaction? That is not plausible: with only five points, it is probably an accident of the sample. In chapter 3 we will see how to test whether an observed correlation is significant.

```python
x = np.array([1, 2, 3, 4, 5.0]); y = np.array([2, 4, 5, 4, 5.0])
print("cov =", ((x - x.mean()) * (y - y.mean())).mean(), "  var x, y =", x.var(), y.var())
print("rho =", round(np.corrcoef(x, y)[0, 1], 4))
```
<!--output-->
```text
cov = 1.2   var x, y = 2.0 1.2
rho = 0.7746
```

### Solution 2.9
(a) By the CLT, $\bar X_{100}\approx\mathcal N(45,\ 30^2/100)=\mathcal N(45,\ 3^2)$: a standard error of \$3. (b) $z=(50-45)/3\approx1.667$, $P(\bar X>50)\approx0.048$. (c) $\sigma/\sqrt n<1\iff n>900$, so at least 901 customers. (d) For the simulation, an exponential with mean 45 has a standard deviation of **45** (not 30), so it will not do. We use a Gamma distribution with mean 45 and standard deviation 30 (shape $k=(45/30)^2=2.25$, scale $\theta=30^2/45=20$). The simulation gives 5.1% against 4.8% from the CLT: the gap comes from the skewness that remains at $n=100$.

```python
print("(b) CLT:", round(stats.norm(45, 3).sf(50), 4))
rng = np.random.default_rng(9)
samples = rng.gamma(shape=2.25, scale=20, size=(100_000, 100))
print("mean, std of the simulated basket:", samples.mean().round(2), samples.std().round(2))
print("(b) simulated:", round((samples.mean(axis=1) > 50).mean(), 4))
print("(c) n must exceed:", (30 / 1) ** 2)
```
<!--output-->
```text
(b) CLT: 0.0478
mean, std of the simulated basket: 45.01 30.0
(b) simulated: 0.0512
(c) n must exceed: 900.0
```

### Solution 2.10
(a) $\mathbf{P}=\begin{pmatrix}0.9&0.1\\0.4&0.6\end{pmatrix}$ (rows W, D). (b) $\mathbf{P}^2_{WW}=0.9\times0.9+0.1\times0.4=0.85$. (c) We look for $\boldsymbol\pi=(\pi_W,\pi_D)$ with $\boldsymbol\pi\mathbf P=\boldsymbol\pi$: from the second column, $0.1\pi_W+0.6\pi_D=\pi_D$, that is $0.1\pi_W=0.4\pi_D$, so $\pi_W=4\pi_D$; with $\pi_W+\pi_D=1$: $\pi_D=0.2$. The machine is down **20% of the time** in the long run.

```python
P = np.array([[0.9, 0.1], [0.4, 0.6]])
print("P^2[W,W] =", np.linalg.matrix_power(P, 2)[0, 0].round(4))
w, V = np.linalg.eig(P.T)
pi = np.real(V[:, np.argmin(np.abs(w - 1))]); pi /= pi.sum()
print("stationary distribution:", pi.round(3))
```
<!--output-->
```text
P^2[W,W] = 0.85
stationary distribution: [0.8 0.2]
```
