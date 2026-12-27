# Chapter 9: ➕ Foundations of Reinforcement Learning — exercises and applications

> 🧭 This workbook chapter goes with chapter 9 of the book (a supplementary chapter). It contains six guided **applications**, which rebuild the book's environments step by step (the inventory problem, the four banners, the warehouse corridor), and twelve solved **exercises**. Everything is simulated, with fixed seeds, and the chapter is **self-contained**: it redoes its imports and redefines its functions. Read the applications in order: some of them reuse functions defined earlier.

## Applications

### Setup (run this first)

We start with the book's **inventory problem** (section 9.1.9): five stock levels (0 to 4), an order before opening, a random demand of 0 to 3 customers. The economic parameters are gathered in a dictionary, so that we can vary them.

```python
import numpy as np
import pandas as pd
from scipy import stats

dem = np.array([0.2, 0.4, 0.3, 0.1])        # demand probabilities: 0, 1, 2 or 3 customers
S = 5                                         # possible stocks: 0 to 4

def parameters(fee=4.0, price=3.0, purchase=1.0, holding=0.5, shortage=1.0):
    return dict(fee=fee, price=price, purchase=purchase, holding=holding, shortage=shortage)

def reward(s, a, d, p):
    """The day's reward and tomorrow's stock: stock s, order a, demand d."""
    stock = s + a; sold = min(stock, d); left = stock - sold
    gain = (p["price"] * sold - p["purchase"] * a - p["fee"] * (a > 0)
            - p["holding"] * left - p["shortage"] * max(d - stock, 0))
    return gain, left
```

Two functions: **value iteration** (the exact solution) and the **mean gain** of a policy, measured by simulation.

```python
def value_iteration(p, gamma=0.95, tol=1e-9):
    """Returns V*, Q* and the optimal policy (quantity ordered for each stock)."""
    V = np.zeros(S)
    while True:
        Q = np.full((S, S), -np.inf)
        for s in range(S):
            for a in range(S - s):                       # the stock cannot exceed 4
                Q[s, a] = sum(dem[d] * (lambda r, nx: r + gamma * V[nx])(*reward(s, a, d, p)) for d in range(4))
        Vn = Q.max(1)
        if np.abs(Vn - V).max() < tol: return Vn, Q, Q.argmax(1)
        V = Vn

def mean_gain(policy, p, days=100000, seed=1):
    rng = np.random.default_rng(seed); s = 2; total = 0.0
    for d in rng.choice(4, size=days, p=dem):
        r, s = reward(s, policy[s], d, p); total += r
    return total / days
```

### Application 9.1 — Solve the inventory problem and measure the effect of the fixed fee (section 9.1.9)

**Context.** The owner hesitates about her ordering policy. The book showed that, with a delivery fee of \$4, it is better to **wait for the stockout, then refill**. But what happens if the carrier changes its rates, or if the owner gives less value to the future?

**Step 1: the reference solution.** Let us solve the problem with the book's parameters and check the values.

```python
p0 = parameters()
V, Q, pi = value_iteration(p0)
print("optimal values V*:", V.round(2))
print("optimal policy (quantity to order for a stock of 0 to 4):", pi.tolist())
print("mean gain per day:", round(mean_gain(pi.tolist(), p0), 3))
```
<!--output-->
```text
optimal values V*: [ 2.05  4.14  6.73  8.62 10.05]
optimal policy (quantity to order for a stock of 0 to 4): [4, 0, 0, 0, 0]
mean gain per day: 0.269
```

**Step 2: vary the fixed fee.** For each delivery rate, we recompute the optimal policy and its gain.

```python
rows = []
for fee in [0.0, 1.0, 2.0, 4.0, 6.0]:
    p = parameters(fee=fee)
    _, _, pol = value_iteration(p)
    rows.append({"fixed fee ($)": fee, "policy": pol.tolist(), "mean gain per day ($)": round(mean_gain(pol.tolist(), p), 3)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 fixed fee ($)          policy  mean gain per day ($)
           0.0 [2, 1, 0, 0, 0]                  1.900
           1.0 [3, 2, 0, 0, 0]                  1.270
           2.0 [4, 0, 0, 0, 0]                  0.851
           4.0 [4, 0, 0, 0, 0]                  0.269
           6.0 [4, 0, 0, 0, 0]                 -0.313
```

**Reading.** With no delivery fee, the agent orders **little and often**: the policy `[2, 1, 0, 0, 0]` amounts to "top up to 2 items". With a fee of \$1, it goes back up to 3 items as soon as the stock falls to 1 or less (`[3, 2, 0, 0, 0]`). From \$2 on, the policy becomes "wait for the stockout, then refill to 4". The higher the fixed fee, the more it pays to **group** the orders, even if it means accepting stockouts. This is the classic structure of an **(s, S)** policy.

**Step 3: vary the discounting.** The factor $\gamma$ measures the value the owner gives to the future.

```python
for gamma in [0.5, 0.8, 0.9, 0.95, 0.99]:
    _, _, pol = value_iteration(p0, gamma=gamma)
    print(f"gamma = {gamma:4.2f} -> policy {pol.tolist()}")
```
<!--output-->
```text
gamma = 0.50 -> policy [0, 0, 0, 0, 0]
gamma = 0.80 -> policy [4, 0, 0, 0, 0]
gamma = 0.90 -> policy [4, 0, 0, 0, 0]
gamma = 0.95 -> policy [4, 0, 0, 0, 0]
gamma = 0.99 -> policy [4, 0, 0, 0, 0]
```

**Reading.** With $\gamma=0.5$, the agent is **myopic**: it **never orders** (`[0, 0, 0, 0, 0]`), because the \$4 fee is paid right away and its benefit comes later. From $\gamma=0.8$ on, it finds the "wait, then refill" policy again. Too low a discount factor is therefore not a technical detail: it changes the decision.

**Going further.** Change the holding cost (`holding`) and the shortage penalty (`shortage`): from what penalty on does the agent stop accepting stockouts?

### Application 9.2 — The four banners: comparing bandit strategies (section 9.2)

**Context.** The owner has four banners, with unknown conversion rates (4.0, 5.2, 5.8, and 7.0%). We want to compare the A/B test, ε-greedy, UCB, and Thompson over 10,000 visitors, with 200 repetitions to estimate the mean **regret**.

**Step 1: the simulator.** To go fast, the function processes the 200 repetitions **in parallel** (each row of an array is an independent repetition).

```python
P = np.array([0.040, 0.052, 0.058, 0.070])         # true rates: unknown to the algorithms

def play(algo, P=P, T=10000, R=200, seed=900, c=2.0, commit=2000, eps=0.1):
    rng = np.random.default_rng(seed); K = len(P)
    n = np.zeros((R, K)); s = np.zeros((R, K)); regret = np.zeros((R, T)); rr = np.arange(R)
    for t in range(T):
        avg = s / np.maximum(n, 1)                           # observed rates
        if algo == "ab":                                     # rotate equally, then commit once and for all
            if t == commit: choice = np.argmax(avg, axis=1)
            a = np.full(R, t % K) if t < commit else choice
        elif algo == "eps":                                  # ε-greedy
            a = np.where(rng.random(R) < eps, rng.integers(0, K, R), np.argmax(avg + (n == 0) * 1e9, axis=1))
        elif algo == "ucb":                                  # index = observed rate + bonus
            a = np.full(R, t) if t < K else np.argmax(avg + np.sqrt(c * np.log(t + 1) / np.maximum(n, 1)), axis=1)
        else:                                                # Thompson: one draw from each Beta distribution
            a = np.argmax(rng.beta(1 + s, 1 + n - s), axis=1)
        x = rng.random(R) < P[a]; n[rr, a] += 1; s[rr, a] += x
        regret[:, t] = P.max() - P[a]
    return np.cumsum(regret, axis=1), n
```

**Step 2: run the five strategies** (about 40 seconds) and summarize their final regret.

```python
strategies = {"A/B (2,000 visitors)": dict(algo="ab"), "ε-greedy": dict(algo="eps"),
              "UCB1 (c = 2)": dict(algo="ucb", c=2.0), "reduced UCB (c = 0.1)": dict(algo="ucb", c=0.1), "Thompson": dict(algo="ts")}
rows = []
for name, kw in strategies.items():
    cr, n = play(**kw); f = cr[:, -1]
    rows.append({"strategy": name, "mean regret": f.mean().round(1), "std deviation": f.std().round(1),
                 "90th percentile": np.quantile(f, 0.9).round(1), "wrong arm played most (%)": round(100 * float((np.argmax(n, axis=1) != 3).mean()), 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
             strategy  mean regret  std deviation  90th percentile  wrong arm played most (%)
 A/B (2,000 visitors)         63.8           51.2            126.0                       31.5
             ε-greedy         64.6           50.9            138.6                       28.0
         UCB1 (c = 2)        123.4            5.3            130.3                        1.0
reduced UCB (c = 0.1)         56.6           14.6             74.9                        1.0
             Thompson         46.2           23.2             74.1                        7.0
```

**Reading.** You find the book's figures again: Thompson (46.2) has the lowest mean regret, ahead of reduced UCB (56.6); the A/B test (63.8) picks the wrong banner in 31.5% of the repetitions, and its 90th percentile (126.0) is far higher than Thompson's (74.1); UCB1 is the most expensive (123.4) because its bonus is too large for rates of around 5%; reduced to $c=0.1$, it becomes competitive again.

**Step 3: the effect of the gap between the banners.** When the banners are closer together, the problem becomes harder. Let us repeat the experiment with rates of 5.0, 5.5, 6.0, and 6.5% for three strategies (about 20 seconds).

```python
P_close = np.array([0.050, 0.055, 0.060, 0.065])
rows = []
for name, kw in {"A/B (2,000 visitors)": dict(algo="ab"), "reduced UCB (c = 0.1)": dict(algo="ucb", c=0.1), "Thompson": dict(algo="ts")}.items():
    cr, n = play(P=P_close, **kw); f = cr[:, -1]
    rows.append({"strategy": name, "mean regret": f.mean().round(1), "90th percentile": np.quantile(f, 0.9).round(1),
                 "wrong arm played most (%)": round(100 * float((np.argmax(n, axis=1) != 3).mean()), 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
             strategy  mean regret  90th percentile  wrong arm played most (%)
 A/B (2,000 visitors)         49.6             95.0                       56.5
reduced UCB (c = 0.1)         46.5             63.3                       21.0
             Thompson         40.9             61.8                       30.5
```

**Reading.** With banners this close, no strategy can reliably identify the best one in 10,000 visitors: the percentage of repetitions where the wrong banner is played most rises from 1.0 to 21.0% for reduced UCB, from 7.0 to 30.5% for Thompson, and from 31.5 to 56.5% for the A/B test, which is now wrong more often than right. Yet the mean regret does not rise, because confusing 6.0% with 6.5% costs little. Notice above all that **the strategies move closer together**: Thompson remains the lowest (40.9), but it loses only about 9 fewer conversions than the A/B test (49.6), against about 18 in step 2. When the gaps are tiny, there is less to gain from adapting. The strategies are not ranked once and for all; their advantage depends on the gap between the options.

**Going further.** Plot the mean cumulative regret against the number of visitors for each strategy (`cr.mean(0)`), and check that Thompson's gradually slows down.

### Application 9.3 — A contextual bandit based on the arrival channel (section 9.2.8)

**Context.** The best choice depends on the visitor's arrival channel. We compare a Thompson algorithm that is **blind** to the channel with one that holds **one belief per channel**, over 10,000 visitors and 200 repetitions (seed 77).

**Step 1: the rates per channel.** Each row is a channel (Shop, Website, Social), each column a banner.

```python
Pc = np.array([[0.060, 0.040, 0.030, 0.045],       # Shop: banner A is the best
               [0.040, 0.045, 0.070, 0.050],       # Website: banner C
               [0.035, 0.040, 0.045, 0.075]])      # Social: banner D
pc = np.array([0.3, 0.4, 0.3])                      # share of visitors per channel
print("best single banner:", ["A", "B", "C", "D"][int(np.argmax(pc @ Pc))], "| mean rate:", round(float((pc @ Pc).max()), 4))
print("best banner per channel: mean rate", round(float(pc @ Pc.max(1)), 4))
```
<!--output-->
```text
best single banner: D | mean rate: 0.056
best banner per channel: mean rate 0.0685
```

**Step 2: the contextual simulator.** For each visitor, we draw their channel, then the banner according to the belief (global, or specific to the channel).

```python
def play_ctx(mode, T=10000, R=200, seed=77):
    rng = np.random.default_rng(seed); n = np.zeros((R, 3, 4)); s = np.zeros((R, 3, 4)); regret = np.zeros(R); rr = np.arange(R)
    for t in range(T):
        ctx = rng.choice(3, R, p=pc)
        N = n.sum(1) if mode == "blind" else n[rr, ctx]         # global belief or one per channel
        Sc = s.sum(1) if mode == "blind" else s[rr, ctx]
        a = np.argmax(rng.beta(1 + Sc, 1 + N - Sc), axis=1)
        x = rng.random(R) < Pc[ctx, a]
        n[rr, ctx, a] += 1; s[rr, ctx, a] += x
        regret += Pc[ctx].max(1) - Pc[ctx, a]                    # regret relative to the channel's best choice
    return regret

for mode in ("blind", "contextual"):
    r = play_ctx(mode); print(f"{mode:11s} mean regret {r.mean():6.1f}  standard deviation {r.std():5.1f}")
```
<!--output-->
```text
blind       mean regret  164.5  standard deviation  16.0
contextual  mean regret   80.1  standard deviation  20.5
```

**Reading.** The blind Thompson accumulates about 164 conversions of regret, the contextual one about 80: knowing the channel **halves the regret**.

**Going further.** What happens if the three channels have **the same** rates? Does the contextual bandit lose anything compared with the blind one? (Replace `Pc` with three identical rows.)

### Application 9.4 — Q-learning on the inventory problem (section 9.3)

**Context.** The agent does not know the distribution of the demand; it learns its policy by playing 300,000 simulated days. We compare a **constant** learning rate with a **decreasing** one, and set the learned table against the exact solution $Q^*$ of application 9.1.

**Step 1: precompute the rewards and the transitions** (to go fast), then write the learning loop.

```python
REW = [[[reward(s, a, d, p0)[0] for d in range(4)] if a < S - s else None for a in range(S)] for s in range(S)]
NXT = [[[reward(s, a, d, p0)[1] for d in range(4)] if a < S - s else None for a in range(S)] for s in range(S)]
LEG = [list(range(S - s)) for s in range(S)]               # possible orders for each stock
gamma = 0.95
```

```python
def q_learning(steps=300000, seed=5, mode="decreasing", alpha=0.1, k=50, every=5000):
    rng = np.random.default_rng(seed); Qt = [[0.0] * S for _ in range(S)]; N = [[0] * S for _ in range(S)]; s = 2
    dem_t = rng.choice(4, size=steps, p=dem).tolist(); u = rng.random(steps).tolist(); tr = rng.random(steps).tolist()
    times, errors = [], []
    for t in range(steps):
        eps = max(0.05, 1 - t / (0.5 * steps)); L = LEG[s]                # decreasing exploration
        a = L[int(tr[t] * len(L)) % len(L)] if u[t] < eps else max(L, key=Qt[s].__getitem__)
        d = dem_t[t]; r = REW[s][a][d]; nx = NXT[s][a][d]
        N[s][a] += 1; al = alpha if mode == "constant" else 1.0 / (1.0 + N[s][a] / k)
        Qt[s][a] += al * (r + gamma * max(Qt[nx][x] for x in LEG[nx]) - Qt[s][a]); s = nx
        if (t + 1) % every == 0:
            times.append(t + 1); errors.append(max(abs(Qt[x][y] - Q[x, y]) for x in range(S) for y in LEG[x]))
    return np.array(Qt), np.array(times), np.array(errors)
```

**Step 2: learn with the two settings** and compare with the exact solution (`Q` and `pi` come from application 9.1).

```python
for mode in ("constant", "decreasing"):
    Qm, times, err = q_learning(mode=mode); pol = Qm.argmax(1).tolist()
    print(f"{mode:12s} policy {pol} (optimal: {pi.tolist()}) | mean gain {mean_gain(pol, p0):.3f}")
    print("   max error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps:", [round(float(err[times == k][0]), 2) for k in (10000, 50000, 150000, 300000)])
```
<!--output-->
```text
constant     policy [4, 0, 0, 0, 0] (optimal: [4, 0, 0, 0, 0]) | mean gain 0.269
   max error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps: [0.55, 0.71, 1.22, 0.79]
decreasing   policy [4, 0, 0, 0, 0] (optimal: [4, 0, 0, 0, 0]) | mean gain 0.269
   max error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps: [1.02, 0.24, 0.16, 0.25]
```

**Step 3: robustness, with 10 different seeds.**

```python
for mode in ("constant", "decreasing"):
    good, errors = 0, []
    for seed in range(10):
        Qg, _, e = q_learning(seed=100 + seed, mode=mode, every=300000)
        good += Qg.argmax(1).tolist() == pi.tolist(); errors.append(e[-1])
    print(f"{mode:12s} optimal policy found {good}/10 | average maximum error ${np.mean(errors):.2f}")
```
<!--output-->
```text
constant     optimal policy found 8/10 | average maximum error $1.22
decreasing   optimal policy found 10/10 | average maximum error $0.20
```

**Reading.** With a decreasing step, the agent finds the optimal policy every time (10 out of 10) with a value error of about \$0.20, whereas with a constant step the error stays around \$1.20 and the optimal policy is found only 8 times out of 10. **When the value gap between two actions is of the same order as the residual noise**, a constant step can confuse them; a decreasing step ends up damping this noise.

**Going further.** Divide the number of steps by ten (30,000): how many seeds still find the optimal policy? From how many simulated days on is the policy reliable?

### Application 9.5 — SARSA against Q-learning in the warehouse corridor (section 9.3.4)

**Context.** The agent crosses a corridor of $4\times10$ cells, from the start S to the dock G; the bottom row is a danger zone (−100 and back to the start), and each step costs −1. The agent **does not know the map** and learns it by exploring with $\varepsilon=0.1$.

**Step 1: the grid and its rules.**

```python
H, W = 4, 10; start, goal = (3, 0), (3, 9); danger = {(3, c) for c in range(1, 9)}
moves = [(-1, 0), (0, 1), (1, 0), (0, -1)]                 # up, right, down, left

def grid_step(s, a):
    r, c = min(max(s[0] + moves[a][0], 0), H - 1), min(max(s[1] + moves[a][1], 0), W - 1)
    if (r, c) in danger: return start, -100.0, False        # danger zone: back to the start
    return (r, c), -1.0, (r, c) == goal
```

**Step 2: temporal difference learning**, with a single function for both algorithms: the only difference is the **target**.

```python
def td_corridor(algo, episodes=500, seed=3, alpha=0.5, eps=0.1):
    rng = np.random.default_rng(seed); Qg = np.zeros((H, W, 4)); returns = []
    choose = lambda s: int(rng.integers(4)) if rng.random() < eps else int(np.argmax(Qg[s]))
    for _ in range(episodes):
        s = start; a = choose(s); G = 0.0
        for _ in range(500):
            s2, r, done = grid_step(s, a); G += r; a2 = choose(s2)
            target = r + (0.0 if done else (Qg[s2][a2] if algo == "sarsa" else Qg[s2].max()))   # SARSA: a2; Q-learning: the max
            Qg[s][a] += alpha * (target - Qg[s][a]); s, a = s2, a2
            if done: break
        returns.append(G)
    return Qg, np.array(returns)

def greedy_path(Qg):
    s = start; path = [s]
    for _ in range(40):
        s, _, done = grid_step(s, int(np.argmax(Qg[s]))); path.append(s)
        if done: break
    return path
```

**Step 3: compare the two methods** (mean of 10 seeds for the return during learning, one seed for the paths).

```python
for algo in ("sarsa", "q"):
    returns = np.mean([td_corridor(algo, seed=k)[1] for k in range(10)], axis=0)
    path = greedy_path(td_corridor(algo, seed=3)[0])
    print(f"{algo:6s} mean return (last 100 episodes): {returns[-100:].mean():6.1f} | greedy path: {len(path) - 1} steps, highest row: {min(p[0] for p in path)}")
```
<!--output-->
```text
sarsa  mean return (last 100 episodes):  -26.6 | greedy path: 15 steps, highest row: 0
q      mean return (last 100 episodes):  -39.5 | greedy path: 11 steps, highest row: 2
```

**Reading.** You find the book's result again (rows are numbered from the top, starting at 0): SARSA obtains a better return **during** learning (about −27 against −40) because it avoids the edge of the danger zone, while Q-learning learns the shortest path (11 steps), which runs along it.

**Step 4: the effect of exploration.** What becomes of the difference when $\varepsilon$ varies? We compare the return during learning (mean of 5 seeds).

```python
rows = []
for eps in (0.01, 0.1, 0.3):
    row = {"ε": eps}
    for algo in ("sarsa", "q"):
        row[algo] = round(float(np.mean([td_corridor(algo, seed=k, eps=eps)[1][-100:].mean() for k in range(5)])), 1)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
   ε  sarsa      q
0.01  -14.5  -12.5
0.10  -23.2  -38.1
0.30  -55.1 -124.7
```

**Reading.** The larger $\varepsilon$ is, the more Q-learning **suffers** from walking along the cliff, and the wider the gap with SARSA becomes (−124.7 against −55.1 for $\varepsilon=0.3$). Conversely, for $\varepsilon=0.01$, Q-learning is even **slightly better** (−12.5 against −14.5): its slips are so rare that the short path costs almost nothing. The difference between the two methods comes from exploration, not from any intrinsic superiority of one of them. (This experiment uses 5 seeds, hence the slightly different values from step 3 for $\varepsilon=0.1$.)

### Application 9.6 — A badly specified reward (section 9.4.6)

**Context.** "The agent maximizes what we measure, not what we want." Let us take the inventory problem again and change the **reward**, then evaluate the resulting policies with the **true** measure (profit).

**Step 1: reward = number of items sold** (we forget all the costs), then a reward **with all the costs except the fixed delivery fee**.

```python
p_sales = parameters(fee=0.0, purchase=0.0, holding=0.0, shortage=0.0)     # reward = $3 per item sold
p_no_fee = parameters(fee=0.0)                                             # we only forgot the fixed fee
_, _, pi_sales = value_iteration(p_sales)
_, _, pi_no_fee = value_iteration(p_no_fee)
print("policy if the reward = sales only   :", pi_sales.tolist())
print("policy if we forget the fixed fee   :", pi_no_fee.tolist())
```
<!--output-->
```text
policy if the reward = sales only   : [3, 2, 1, 0, 0]
policy if we forget the fixed fee   : [2, 1, 0, 0, 0]
```

**Step 2: evaluate each policy with the true profit** (`p0`).

```python
for name, pol in [("optimal policy (true reward)", pi), ("reward = sales only", pi_sales), ("fixed fee forgotten", pi_no_fee)]:
    print(f"{name:32s} true mean gain per day ($): {mean_gain(pol.tolist(), p0):6.3f}")
```
<!--output-->
```text
optimal policy (true reward)     true mean gain per day ($):  0.269
reward = sales only              true mean gain per day ($): -1.451
fixed fee forgotten              true mean gain per day ($): -1.302
```

**Reading.** The agent whose reward counts only sales learns to **restock almost every day** up to 3 items (enough to meet all possible demand), because ordering costs it nothing: in reality it loses about \$1.45 per day. Forgetting **only** the fixed fee is enough to turn a gain of \$0.27 into a loss of \$1.30 per day. The algorithm did nothing "wrong": it perfectly optimized the wrong reward.

**Going further.** Add the forgotten costs one by one (purchase, holding, shortage, fixed fee) and follow the true gain of the learned policy: which missing cost does the most damage?

## Exercises

### Exercise 9.1 ⭐ — Discounted return (section 9.1.2)
(a) A sequence of rewards is $2, 0, 5, 1$, then nothing more. Compute the return $G_0$ with $\gamma=0.9$. (b) A constant reward of \$3 per day forever, with $\gamma=0.95$: what is the return? What is the effective horizon?

### Exercise 9.2 ⭐⭐ — Evaluating two policies (section 9.1.5)
In the book's customer life cycle (3 states, $\gamma=0.9$), compute the value of each state for (a) the policy "always wait"; (b) the policy "offer, except to a loyal customer". Which policy is better, and in which states?

### Exercise 9.3 ⭐⭐ — Value iteration by hand (section 9.1.7)
Two states, A and B, $\gamma=0.5$. In A: action *x* gives \$2 and stays in A; action *y* gives \$0 and moves to B. In B: action *x* gives \$1 and moves to A; action *y* gives \$3 and stays in B. Do three value iterations from $V_0=(0,0)$, then find $V^*$ by solving the optimality equations.

### Exercise 9.4 ⭐⭐⭐ — How many iterations? (section 9.1.8)
In the customer life cycle, the error of value iteration after $k$ iterations is exactly $40\times0.9^k$. How many iterations are needed for the error to fall below 0.01? What bound does the Bellman contraction give? Check by calculation.

### Exercise 9.5 ⭐ — Computing a regret (section 9.2.2)
The four banners have rates of 4.0, 5.2, 5.8, and 7.0%. A strategy showed banner A 300 times, B 200 times, C 100 times, and D 400 times. What is its regret?

### Exercise 9.6 ⭐⭐ — The UCB index (section 9.2.5)
At visitor $t=500$, three banners A, B, and C have been shown 100, 150, and 250 times, for 5, 9, and 22 conversions. Compute the UCB1 indices (bonus $\sqrt{2\ln t/n}$) and say which banner is chosen. Same question with a reduced bonus $\sqrt{0.1\ln t/n}$. Comment.

### Exercise 9.7 ⭐⭐ — Thompson by hand (section 9.2.6)
Banner A got 12 conversions in 200 displays, banner B 9 in 100. With a uniform prior, give the posterior distributions and the posterior means, and estimate the probability that B is better than A. How often will Thompson show B?

### Exercise 9.8 ⭐⭐⭐ — A/B test against bandit (sections 9.2.3 and 9.2.9)
Two banners, C (5.8%) and D (7.0%). (a) How many visitors in total does a classic A/B test need (5% risk, 80% power)? (b) If these visitors are split equally, how many conversions do we lose, on average, compared with showing only D? (c) Compare with the mean regret of Thompson over the same number of visitors. (d) What do we lose, in exchange, in terms of inference?

### Exercise 9.9 ⭐ — The temporal difference error (section 9.3.2)
$V(s)=5$; we observe the reward $r=2$ and the next state $s'$ with $V(s')=6$. With $\gamma=0.9$ and $\alpha=0.1$, compute the temporal difference error $\delta$ and the new value of $V(s)$. Was the state better or worse than expected?

### Exercise 9.10 ⭐⭐ — Q-learning or SARSA? (sections 9.3.3 and 9.3.4)
We are in state $s$, we play action $a$, and we observe $r=-1$ and state $s'$. We have $Q(s,a)=4$, and in $s'$: $Q(s',\text{left})=3$, $Q(s',\text{right})=7$. The agent explores and then plays $a'=\text{left}$. With $\gamma=0.9$ and $\alpha=0.5$, compute the update of $Q(s,a)$ (a) by Q-learning; (b) by SARSA. Why do they differ?

### Exercise 9.11 ⭐⭐ — Which learning rates guarantee convergence? (section 9.3.6)
For each of the steps $\alpha_n=1/n$, $1/\sqrt n$, $1/n^{0.7}$, and $0.1$, say whether the Robbins-Monro conditions ($\sum\alpha_n=\infty$, $\sum\alpha_n^2<\infty$) are satisfied. Illustrate with the partial sums up to $n=100{,}000$.

### Exercise 9.12 ⭐⭐⭐ — The curse of dimensionality (sections 9.3.8 and 9.4.1)
(a) Ten items each have a stock from 0 to 20. How many states? (b) If the agent visits one new state per day, how many years would it take to see them all once? (c) How many parameters does the following linear model have?
$$Q_\theta(s,a)=\theta_0+\sum_{j=1}^{10}\theta_j\,\text{stock}_j+\sum_{j=1}^{10}\theta_{10+j}\,\text{order}_j$$
What do we gain, and what do we risk?

## Solutions

### Solution 9.1

(a) $G_0=2+0.9\times0+0.9^2\times5+0.9^3\times1=2+0+4.05+0.729=6.779$. (b) $G=3/(1-0.95)=60$ dollars, with an effective horizon of $1/(1-0.95)=20$ days.

```python
print("(a)", 2 + 0.9 * 0 + 0.9 ** 2 * 5 + 0.9 ** 3 * 1, "| (b)", 3 / (1 - 0.95), "| horizon", 1 / (1 - 0.95))
```
<!--output-->
```text
(a) 6.779000000000001 | (b) 59.99999999999995 | horizon 19.999999999999982
```

### Solution 9.2

We solve the linear system $(I-\gamma P_\pi)V=r_\pi$ (the Bellman expectation equation), where $P_\pi$ is the transition matrix under the policy.

```python
nxt3 = np.array([[0, 1], [1, 2], [2, 2]])                     # next state [state, action] (0 wait, 1 offer)
rew3 = np.array([[0.0, -1.0], [1.0, 0.0], [4.0, 3.0]])        # reward [state, action]
for name, pol in [("always wait", [0, 0, 0]), ("offer except loyal", [1, 1, 0])]:
    P = np.zeros((3, 3)); r = np.zeros(3)
    for s in range(3): P[s, nxt3[s, pol[s]]] = 1; r[s] = rew3[s, pol[s]]
    print(f"{name:20s} V =", np.linalg.solve(np.eye(3) - 0.9 * P, r).round(3))
```
<!--output-->
```text
always wait          V = [ 0. 10. 40.]
offer except loyal   V = [31.4 36.  40. ]
```

(a) "Always wait": $V=(0,\,10,\,40)$ (a regular customer who waits is worth $1/(1-0.9)=10$, a loyal one 40, an occasional one 0). (b) "Offer except loyal": $V=(31.4,\,36,\,40)$. The second is better in the first **two** states (a gain of \$31.40 for the occasional customer, \$26 for the regular one) and equal for the loyal one.

### Solution 9.3

$V_1$: in A, $x$ gives $2+0.5\times0=2$, $y$ gives $0$: max **2**; in B, $x$ gives $1$, $y$ gives $3$: max **3**. $V_1=(2,3)$.

$V_2$: in A, $x$: $2+0.5\times2=3$; $y$: $0+0.5\times3=1.5$: max **3**. In B, $x$: $1+0.5\times2=2$; $y$: $3+0.5\times3=4.5$: max **4.5**. $V_2=(3,\,4.5)$.

$V_3$: in A, $x$: $2+0.5\times3=3.5$; $y$: $0+0.5\times4.5=2.25$: max **3.5**. In B, $x$: $1+0.5\times3=2.5$; $y$: $3+0.5\times4.5=5.25$: max **5.25**. $V_3=(3.5,\,5.25)$.

Optimality: we guess $x$ in A and $y$ in B, so $V^*(A)=2+0.5V^*(A)\Rightarrow V^*(A)=4$ and $V^*(B)=3+0.5V^*(B)\Rightarrow V^*(B)=6$. Check: in A, $y$ would be worth $0+0.5\times6=3<4$; in B, $x$ would be worth $1+0.5\times4=3<6$. The policy "$x$ in A, $y$ in B" is therefore indeed optimal, and $V^*=(4,6)$.

```python
V = np.zeros(2)
for k in range(1, 4):
    V = np.array([max(2 + 0.5 * V[0], 0 + 0.5 * V[1]), max(1 + 0.5 * V[0], 3 + 0.5 * V[1])]); print(f"V_{k} =", V)
```
<!--output-->
```text
V_1 = [2. 3.]
V_2 = [3.  4.5]
V_3 = [3.5  5.25]
```

### Solution 9.4

We need $40\times0.9^k<0.01$, that is, $k>\ln(0.01/40)/\ln(0.9)\approx78.7$: **79 iterations**. The Bellman contraction gives exactly this bound, $\|V_k-V^*\|\le\gamma^k\|V_0-V^*\|$, reached here because the error is dominated by the loyal state.

```python
print("smallest k:", int(np.ceil(np.log(0.01 / 40) / np.log(0.9))))
print("error at k = 78:", round(40 * 0.9 ** 78, 5), "| at k = 79:", round(40 * 0.9 ** 79, 5))
```
<!--output-->
```text
smallest k: 79
error at k = 78: 0.01079 | at k = 79: 0.00971
```

### Solution 9.5

The gaps to the best banner are $\Delta_A=0.030$, $\Delta_B=0.018$, $\Delta_C=0.012$, $\Delta_D=0$. The regret is
$$300\times0.030+200\times0.018+100\times0.012+400\times0=9+3.6+1.2=\mathbf{13.8}$$
lost conversions.

### Solution 9.6

```python
t = 500; n = np.array([100, 150, 250]); conv = np.array([5, 9, 22])
for c in (2.0, 0.1):
    index = conv / n + np.sqrt(c * np.log(t) / n)
    print(f"c = {c:3.1f}: indices {index.round(3)} -> banner chosen: {'ABC'[int(np.argmax(index))]}")
```
<!--output-->
```text
c = 2.0: indices [0.403 0.348 0.311] -> banner chosen: A
c = 0.1: indices [0.129 0.124 0.138] -> banner chosen: C
```

With the classic bonus, the indices are about 0.403, 0.348, and 0.311: we show **A**, the least displayed, despite an observed rate of only 5% (its bonus is the largest). With $c=0.1$, they are about 0.129, 0.124, and 0.138: we show **C**, the best observed (8.8%). The size of the bonus determines the behavior: with a large $c$, we explore the least known banner; with a small $c$, we exploit the best one.

### Solution 9.7

Posterior distributions: A follows $\mathrm{Beta}(13,\,189)$ (mean $13/202\approx0.064$), B follows $\mathrm{Beta}(10,\,92)$ (mean $10/102\approx0.098$).

```python
rng = np.random.default_rng(3)
a = rng.beta(13, 189, 200000); b = rng.beta(10, 92, 200000)
print("posterior means:", round(13 / 202, 4), round(10 / 102, 4), "| P(B > A) =", round(float((b > a).mean()), 3))
```
<!--output-->
```text
posterior means: 0.0644 0.098 | P(B > A) = 0.842
```

We find $P(\text{B better})\approx0.84$: Thompson will show B about **84% of the time** and A 16%. B is probably better, but the uncertainty (only 100 displays) justifies keeping an eye on A.

### Solution 9.8

(a) With $p_1=0.058$, $p_2=0.070$, $\bar p=0.064$: $n=2(1.96+0.84)^2\bar p(1-\bar p)/(p_2-p_1)^2\approx6{,}530$ per banner, that is, about **13,060** visitors in total (13,061 without the intermediate rounding). (b) Half of the visitors see C, which loses $0.012$ conversions per visitor: $6{,}530\times0.012\approx\mathbf{78}$ conversions lost. (c) Let us simulate Thompson over the same number of visitors (200 repetitions):

```python
n_arm = 2 * (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) ** 2 * 0.064 * 0.936 / 0.012 ** 2
print("visitors per banner:", round(n_arm), "| total:", round(2 * n_arm), "| regret of the A/B test:", round(n_arm * 0.012, 1))
cr, _ = play("ts", P=np.array([0.058, 0.070]), T=int(2 * n_arm), R=200, seed=12)
print("mean regret of Thompson over the same number of visitors:", round(float(cr[:, -1].mean()), 1))
```
<!--output-->
```text
visitors per banner: 6530 | total: 13061 | regret of the A/B test: 78.4
mean regret of Thompson over the same number of visitors: 22.3
```

Thompson loses far fewer conversions: about 22 on average, against 78 for the A/B test. (d) In exchange, it provides **weaker inference**: banner C is shown much less, its rate is estimated less precisely, and the estimation bias of adaptive allocation (section 9.2.9) complicates the formal comparison. If the decision must be **justified** to third parties, the A/B test remains the right tool.

### Solution 9.9

$\delta=r+\gamma V(s')-V(s)=2+0.9\times6-5=2.4$. New value: $V(s)=5+0.1\times2.4=5.24$. $\delta>0$: the state was **better than expected**, so we raise its value (by a tenth of the surprise).

### Solution 9.10

(a) **Q-learning**: target $=r+\gamma\max_{a'}Q(s',a')=-1+0.9\times7=5.3$, so $Q(s,a)\leftarrow4+0.5\times(5.3-4)=4.65$.

(b) **SARSA**: target $=r+\gamma Q(s',a')=-1+0.9\times3=1.7$, so $Q(s,a)\leftarrow4+0.5\times(1.7-4)=2.85$.

They differ because Q-learning assumes that the agent will play **the best move** (right) at the next step, whereas SARSA takes into account the action **actually played** (left, a weaker, exploratory move). This is exactly the source of the difference in caution observed in the corridor.

### Solution 9.11

- $\alpha_n=1/n$: $\sum1/n=\infty$ (harmonic series) and $\sum1/n^2=\pi^2/6<\infty$: **suitable**.
- $\alpha_n=1/\sqrt n$: $\sum\alpha_n=\infty$, but $\sum\alpha_n^2=\sum1/n=\infty$: **not suitable** (the noise does not die out fast enough).
- $\alpha_n=1/n^{0.7}$: $\sum\alpha_n=\infty$ (exponent $<1$) and $\sum\alpha_n^2=\sum n^{-1.4}<\infty$ (exponent $>1$): **suitable**.
- $\alpha_n=0.1$: $\sum\alpha_n=\infty$ but $\sum\alpha_n^2=\infty$: **not suitable**.

```python
steps = {"1/n": lambda k: 1 / k, "1/sqrt(n)": lambda k: k ** -0.5, "1/n^0.7": lambda k: k ** -0.7, "constant 0.1": lambda k: 0.1}
for name, f in steps.items():
    print(f"{name:13s} sum of the steps: {sum(f(k) for k in range(1, 100001)):9.2f} | sum of the squares: {sum(f(k) ** 2 for k in range(1, 100001)):9.4f}")
```
<!--output-->
```text
1/n           sum of the steps:     12.09 | sum of the squares:    1.6449
1/sqrt(n)     sum of the steps:    631.00 | sum of the squares:   12.0901
1/n^0.7       sum of the steps:    102.63 | sum of the squares:    3.0805
constant 0.1  sum of the steps:  10000.00 | sum of the squares: 1000.0000
```

The sum of the squares settles down (1.64 and 3.08) for the steps that are suitable, and keeps growing (12.09 and 1,000) for the others.

### Solution 9.12

(a) $21^{10}=16{,}679{,}880{,}978{,}201$ states, nearly 17 trillion. (b) At one state per day, it would take about $1.67\times10^{13}/365\approx4.6\times10^{10}$ years (46 billion years) to see them all **just once**. (c) The linear model has $1+10+10=21$ parameters. We **gain** the ability to generalize: the experience acquired in a few states informs us about the others. We **risk** a model that is too simple (the true value is not linear: think of the threshold effect in the stock) and the **instability** of the deadly triad (section 9.4.4), since function approximation is combined with bootstrapping and off-policy learning.

```python
print("states:", 21 ** 10, "| years to see everything once:", f"{21 ** 10 / 365:.2e}", "| parameters:", 1 + 10 + 10)
```
<!--output-->
```text
states: 16679880978201 | years to see everything once: 4.57e+10 | parameters: 21
```
