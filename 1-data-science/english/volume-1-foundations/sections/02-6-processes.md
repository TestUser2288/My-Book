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

```python hide
# Checks every number quoted in section 2.6.
import numpy as np
from scipy import stats
rng = np.random.default_rng(14)
end = rng.choice([-1, 1], size=(20_000, 100)).sum(axis=1)
print("walk: mean", round(end.mean(), 3), "| std", round(end.std(), 3), "| P(|S|<=10) =", round((np.abs(end) <= 10).mean(), 3))
P = np.array([[0.80, 0.15, 0.05], [0.30, 0.50, 0.20], [0.10, 0.20, 0.70]])
print("rows:", P.sum(axis=1), "| P^2 =", np.linalg.matrix_power(P, 2).round(3).tolist())
for n in (1, 3, 6, 12, 24):
    Pn = np.linalg.matrix_power(P, n)
    print(f"n={n:>2} Active {Pn[0].round(4)} | Inactive {Pn[2].round(4)}")
w, V = np.linalg.eig(P.T)
pi = np.real(V[:, np.argmin(np.abs(w - 1))]); pi /= pi.sum()
print("pi =", pi.round(4), "| eigenvalues of P:", np.round(np.sort(np.real(w))[::-1], 3), "| revenue =", round(pi @ np.array([30, 10, 0]), 2))
print("pi P = pi?", np.allclose(pi @ P, pi))
rng = np.random.default_rng(15)
lam, n_h = 3, 50_000
counts = np.empty(n_h, dtype=int)
for h in range(n_h):
    t, k = 0.0, 0
    while True:
        t += rng.exponential(1 / lam)
        if t > 1.0:
            break
        k += 1
    counts[h] = k
print("simulated Poisson: mean", round(counts.mean(), 3), "| variance", round(counts.var(), 3))
print([round((counts == k).mean(), 4) for k in range(7)], [round(stats.poisson(3).pmf(k), 4) for k in range(7)])
```
<!--output-->
```text
walk: mean 0.082 | std 10.076 | P(|S|<=10) = 0.723
rows: [1. 1. 1.] | P^2 = [[0.69, 0.205, 0.105], [0.41, 0.335, 0.255], [0.21, 0.255, 0.535]]
n= 1 Active [0.8  0.15 0.05] | Inactive [0.1 0.2 0.7]
n= 3 Active [0.624 0.227 0.149] | Inactive [0.298 0.266 0.436]
n= 6 Active [0.5368 0.2448 0.2183] | Inactive [0.4366 0.2581 0.3053]
n=12 Active [0.5034 0.2495 0.247 ] | Inactive [0.4941 0.2508 0.2551]
n=24 Active [0.5  0.25 0.25] | Inactive [0.4999 0.25   0.25  ]
pi = [0.5  0.25 0.25] | eigenvalues of P: [1.    0.673 0.327] | revenue = 17.5
pi P = pi? True
simulated Poisson: mean 3.005 | variance 2.98
[np.float64(0.0492), np.float64(0.1491), np.float64(0.2228), np.float64(0.2241), np.float64(0.1687), np.float64(0.1023), np.float64(0.0511)] [np.float64(0.0498), np.float64(0.1494), np.float64(0.224), np.float64(0.224), np.float64(0.168), np.float64(0.1008), np.float64(0.0504)]
```
