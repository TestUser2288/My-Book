## 9.3 Q-learning: learning without knowing the rules

In 9.1, we **solved** the inventory problem because we knew the demand probabilities. In a real shop, nobody knows them: we only observe what happens when we act. This section shows how to learn a good policy **from experience alone**, that is, from sequences $(s,a,r,s')$: "I was in state $s$, I did $a$, I earned $r$, and I ended up in $s'$".

### 9.3.1 Learning without a model

There are two families of methods:

- **model-based** methods first estimate the transitions and the rewards from experience, then solve the estimated MDP (as in 9.1). They need many observations to estimate the whole model well;
- **model-free** methods learn the value of the actions directly, without ever writing down the model. This is the case of Q-learning.

A first model-free idea would be to play whole episodes, compute the return of each one, then **average** the returns observed from each state (the Monte Carlo method). It is correct, but slow: we have to wait for the end of the episode, and the variance of the returns is large. **Temporal difference** learning does better, by relying on the Bellman equation.

### 9.3.2 Temporal difference

The Bellman equation (9.1.5) says that $V^\pi(s)=\mathbb E\big[R_{t+1}+\gamma V^\pi(S_{t+1})\mid S_t=s\big]$. At each observed transition, the quantity $R_{t+1}+\gamma V^\pi(S_{t+1})$ is therefore **a random draw whose expected value is the right value**. We do not know $V^\pi$, so we replace it with our current estimate $V$, and we move $V(S_t)$ toward this draw by a small step $\alpha$:

$$V(S_t)\;\leftarrow\;V(S_t)+\alpha\,\underbrace{\big[R_{t+1}+\gamma V(S_{t+1})-V(S_t)\big]}_{\delta_t\ :\ \text{temporal difference error}}.$$

The **temporal difference error** $\delta_t$ is the **surprise**: the difference between what we have just observed (the reward, plus the value of what follows *as we estimate it*) and what we thought (the value of $S_t$). If $\delta_t>0$, the state was better than expected: we raise its value. The method is said to **bootstrap**: it corrects one estimate using another estimate, without waiting for the end of the story.

> 💡 **Why it works.** It is a **moving average**: if we replaced $\alpha$ with $1/n$ and the target with an independent draw, we would get exactly the arithmetic mean of the draws. The target $R+\gamma V(S')$ is not quite an independent draw (it contains our estimate $V$), but the Bellman contraction (9.1.8) guarantees that this feedback loop improves instead of running away.

### 9.3.3 Q-learning

To *choose* an action, we need the value of the **actions**, not only of the states. **Q-learning** (Watkins, 1989) applies temporal difference to the **optimality** equation (9.1.6): after observing $(s,a,r,s')$,

$$Q(s,a)\;\leftarrow\;Q(s,a)+\alpha\Big[\,r+\gamma\max_{a'}Q(s',a')-Q(s,a)\Big].$$

It is the same idea, with a max: the target is "the observed reward, plus the value of the **best** action available in the next state". Since the target is a draw whose expected value is $(TQ)(s,a)$, where $T$ is the Bellman optimality operator, and since $Q^*$ is its fixed point, the rule pushes $Q$ toward $Q^*$.

```python noexec
# One Q-learning update after observing (s, a, r, s2)
target = r + gamma * Q[s2].max()          # what we now think this action is worth, given what follows
Q[s, a] += alpha * (target - Q[s, a])     # move the estimate toward the target, by a step alpha
```

**Worked by hand.** In the inventory problem, suppose we are in $s=0$ (empty shelf), we order 4 items, and the day's demand is 2 customers. The reward is $2\times3$ (sales) $-4\times1$ (purchases) $-4$ (fixed fee) $-0.5\times2$ (two unsold items) $-0=-3$ dollars, and the next stock is $4-2=2$. Assume the current estimate is $Q(0,4)=3.0$ and the best known value in $s'=2$ is $\max_{a'}Q(2,a')=6.0$ (values chosen for illustration). With $\gamma=0.95$ and $\alpha=0.1$:

$$\text{target}=-3+0.95\times6.0=2.7,\qquad\delta=2.7-3.0=-0.3,$$

$$Q(0,4)\leftarrow3.0+0.1\times(-0.3)=2.97.$$

The surprise is slightly negative (the day went a little worse than expected), and the estimate drops by a tenth of that gap.

> 💡 **Q-learning is "off-policy".** It learns the value of the **greedy** policy (because of the max), while the actions *played* during learning are chosen by another policy, one that explores. This separation is precious: we can learn the optimal policy while behaving differently, or even from data collected by someone else.

### 9.3.4 SARSA, or learning while allowing for your own mistakes

A variant replaces the max with **the action actually chosen** next, $a'$:

$$Q(s,a)\leftarrow Q(s,a)+\alpha\big[r+\gamma\,Q(s',a')-Q(s,a)\big].$$

The name comes from the sequence $(S,A,R,S',A')$ it uses. SARSA is **on-policy**: it evaluates the policy it really follows, **exploration included**. The difference looks tiny, but it has visible consequences in the warehouse corridor of 9.1.10. This time, **the agent does not know the map**: it learns it by trial and error, with $\alpha=0.5$ and exploration $\varepsilon=0.1$ (10% of the steps are drawn at random), over 500 episodes. We repeat the experiment for 10 seeds.

```python hide
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
style.setup()
# ---- Q-learning on the inventory problem: precomputed reward and transition tables, seed 5
REW = [[[reward(s, a, d)[0] for d in range(4)] if a < S - s else None for a in range(S)] for s in range(S)]
NXT = [[[reward(s, a, d)[1] for d in range(4)] if a < S - s else None for a in range(S)] for s in range(S)]
LEG = [list(legal(s)) for s in range(S)]
def q_learning_stock(steps=300000, seed=5, mode="decreasing", alpha=0.1, k=50, every=5000):
    rng = np.random.default_rng(seed); Q = [[0.0] * S for _ in range(S)]; N = [[0] * S for _ in range(S)]; s = 2
    dem_t = rng.choice(4, size=steps, p=dem).tolist(); u = rng.random(steps).tolist(); tr = rng.random(steps).tolist()
    track_t, track_err = [], []
    for t in range(steps):
        eps = max(0.05, 1 - t / (0.5 * steps)); L = LEG[s]
        if u[t] < eps: a = L[int(tr[t] * len(L)) % len(L)]
        else: a = max(L, key=Q[s].__getitem__)
        d = dem_t[t]; r = REW[s][a][d]; nx = NXT[s][a][d]
        N[s][a] += 1; al = alpha if mode == "constant" else 1.0 / (1.0 + N[s][a] / k)
        Q[s][a] += al * (r + g * max(Q[nx][x] for x in LEG[nx]) - Q[s][a]); s = nx
        if (t + 1) % every == 0:
            track_t.append(t + 1); track_err.append(max(abs(Q[x][y] - Qstar[x, y]) for x in range(S) for y in LEG[x]))
    return np.array(Q), np.array(track_t), np.array(track_err)
results = {}
for mode in ("constant", "decreasing"):
    Qm, tt, err = q_learning_stock(mode=mode); results[mode] = (Qm, tt, err)
    pi_m = Qm.argmax(1).tolist()
    print(f"{mode:12s} learned policy: {pi_m} | mean gain per day: {mean_gain(pi_m):.3f} against {mean_gain(pistar.tolist()):.3f} (optimal)")
    print("   maximum error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps:", [round(float(err[tt == kk][0]), 2) for kk in (10000, 50000, 150000, 300000)])
overall = {}
for mode in ("constant", "decreasing"):
    good = 0; errors = []
    for seed in range(10):
        Qg_, _, e_ = q_learning_stock(seed=100 + seed, mode=mode, every=300000); good += Qg_.argmax(1).tolist() == pistar.tolist(); errors.append(e_[-1])
    overall[mode] = (good, float(np.mean(errors)))
    print(f"{mode:12s} over 10 seeds: optimal policy found {good} times, average maximum error ${np.mean(errors):.2f}")
pi_q = results["decreasing"][0].argmax(1).tolist()
fig, ax = plt.subplots(figsize=(8.5, 3.9))
for mode, col, name in (("constant", ORANGE, "constant step (α = 0.1)"), ("decreasing", AQUA, "decreasing step (α = 1/(1 + N/50))")):
    _, tt, err = results[mode]; ax.plot(tt, err, color=col, lw=2, label=name)
ax.set_yscale("log"); ax.legend(frameon=False); ax.set_xlabel("learning steps (simulated days)"); ax.set_ylabel("maximum error $|Q - Q^*|$ (\\$)"); ax.set_title("Q-learning on the inventory problem: the table approaches the truth")
ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
plt.tight_layout(); plt.savefig("figures/ch09-q-learning-inventory.png", dpi=200, bbox_inches="tight"); plt.close()

# ---- SARSA against Q-learning in the corridor (alpha = 0.5, epsilon = 0.1, 500 episodes, 10 seeds)
def td_corridor(algo, episodes=500, seed=3, alpha=0.5, eps=0.1):
    rng = np.random.default_rng(seed); Q = np.zeros((H, W, 4)); returns = []
    choose = lambda s: int(rng.integers(4)) if rng.random() < eps else int(np.argmax(Q[s]))
    for e in range(episodes):
        s = start; a = choose(s); G = 0.0
        for _ in range(500):
            s2, r, done = grid_step(s, a); G += r; a2 = choose(s2)
            target = r + (0.0 if done else (Q[s2][a2] if algo == "sarsa" else Q[s2].max()))
            Q[s][a] += alpha * (target - Q[s][a]); s, a = s2, a2
            if done: break
        returns.append(G)
    return Q, np.array(returns)
def greedy_path(Q):
    s = start; path = [s]
    for _ in range(40):
        s, _, done = grid_step(s, int(np.argmax(Q[s]))); path.append(s)
        if done: break
    return path
curves = {a: np.mean([td_corridor(a, seed=k)[1] for k in range(10)], axis=0) for a in ("sarsa", "q")}
for a in ("sarsa", "q"): print(f"{a:6s} mean return per episode over the last 100 episodes: {curves[a][-100:].mean():7.1f}")
paths = {a: greedy_path(td_corridor(a, seed=3)[0]) for a in ("sarsa", "q")}
for a, path in paths.items(): print(f"greedy path ({a}): {len(path) - 1} steps, highest row reached: {min(p[0] for p in path)}")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1.2, 1]})
smooth = lambda x, k=10: np.convolve(x, np.ones(k) / k, mode="valid")
for a, col, name in (("sarsa", AQUA, "SARSA"), ("q", ORANGE, "Q-learning")):
    y = smooth(curves[a]); ax.plot(np.arange(len(y)) + 10, y, color=col, lw=2); ax.text(505, y[-1], name, color=col, va="center", fontsize=9.5)
ax.set_ylim(-110, 0); ax.set_xlim(0, 560); ax.set_xlabel("episode"); ax.set_ylabel("return per episode (mean of 10 seeds)"); ax.set_title("During learning, SARSA is more cautious")
bx.imshow(np.zeros((H, W)), cmap="Greys", vmin=0, vmax=1, aspect="equal")
for (r, c) in danger: bx.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fc="#2b2b2b", ec="white"))
for a, col, name, dy in (("sarsa", AQUA, "SARSA", -0.08), ("q", ORANGE, "Q-learning", 0.08)):
    ys = [p[0] + dy for p in paths[a]]; xs_ = [p[1] + (0.06 if a == "q" else -0.06) for p in paths[a]]; bx.plot(xs_, ys, color=col, lw=2.6, marker="o", ms=3.5, label=name)
bx.text(-0.32, 3, "S", ha="center", va="center", color=INK2, fontsize=11, fontweight="bold"); bx.text(9.34, 3, "G", ha="center", va="center", color=INK2, fontsize=11, fontweight="bold")
bx.set_xticks([]); bx.set_yticks([]); bx.grid(False); bx.set_title("Greedy paths learned"); bx.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9)
plt.tight_layout(); plt.savefig("figures/ch09-sarsa-q-corridor.png", dpi=200, bbox_inches="tight"); plt.close()

# ---- numerical example of one update (by hand in the book): state 0, order 4, demand 2, alpha = 0.1
r_ex, nx_ex = reward(0, 4, 2)
print("example update: reward", r_ex, "next state", nx_ex)
print("300,000 simulated days represent", round(300000 / 365), "years in the life of the shop; number of entries in the Q table (stock x possible quantity):", sum(len(LEG[s]) for s in range(S)))
```
<!--output-->
```text
constant     learned policy: [4, 0, 0, 0, 0] | mean gain per day: 0.269 against 0.269 (optimal)
   maximum error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps: [0.55, 0.71, 1.22, 0.79]
decreasing   learned policy: [4, 0, 0, 0, 0] | mean gain per day: 0.269 against 0.269 (optimal)
   maximum error |Q - Q*| after 10,000, 50,000, 150,000, 300,000 steps: [1.02, 0.24, 0.16, 0.25]
constant     over 10 seeds: optimal policy found 8 times, average maximum error $1.22
decreasing   over 10 seeds: optimal policy found 10 times, average maximum error $0.20
sarsa  mean return per episode over the last 100 episodes:   -26.6
q      mean return per episode over the last 100 episodes:   -39.5
greedy path (sarsa): 15 steps, highest row reached: 0
greedy path (q): 11 steps, highest row reached: 2
example update: reward -3.0 next state 2
300,000 simulated days represent 822 years in the life of the shop; number of entries in the Q table (stock x possible quantity): 15
```

Two observations:

- **During learning**, SARSA obtains a mean return of $-26.6$ per episode (over the last 100), against $-39.5$ for Q-learning: Q-learning falls into the danger zone more often.
- **The paths learned**, if we then follow the greedy policy, are different: Q-learning finds the **shortest** path, which runs along the danger zone (11 steps, one row above it); SARSA finds a **longer but safer** path, which goes through the top row (15 steps).

![Left: return per episode during learning (mean of 10 seeds, smoothed over 10 episodes). Right: greedy paths learned by SARSA and by Q-learning; the black area is dangerous.](figures/ch09-sarsa-q-corridor.png)

The explanation lies in what each one **estimates**. Q-learning assumes that, from the next cell on, it will play as well as possible: the edge of the cliff therefore looks harmless. But **during learning**, it plays with $\varepsilon=0.1$: on the edge, one step in ten is drawn at random and may throw it over. SARSA learns the value of the policy **actually followed**, slips included; it concludes that the edge is risky, and moves away from it. When $\varepsilon$ tends to zero, the two methods converge to the same optimal path.

> ⚠️ **On-policy or off-policy: a question of safety.** If exploration mistakes are **costly or irreversible** (a robot near a staircase, a promotion that upsets a customer for good), SARSA's caution is desirable: the agent learns while allowing for the fact that it will make mistakes. If we learn in a **simulator** where mistakes cost nothing, Q-learning, which aims directly at the optimal policy, is preferable.

### 9.3.5 Exploring while learning

We already met the dilemma in 9.2; it comes back here, state by state. In our experiments, exploration is **ε-greedy with decay**: with probability $\varepsilon_t$, the agent picks a legal action at random; otherwise it picks the action with the largest $Q$. For the inventory, $\varepsilon$ decreases linearly from 1 to 0.05 during the first half of learning, then stays at 0.05. At the beginning, the agent therefore explores almost all the time; at the end, it exploits almost all the time.

Other techniques exist: **optimistic initialization** (we start from very high $Q$ values, so that every action tried "disappoints" and the others look more attractive); **exploration bonuses** inspired by UCB (9.2.5), which favor rarely visited pairs $(s,a)$; and exploration by adding **noise** to the parameters, in deep methods (9.4).

### 9.3.6 When Q-learning converges

Q-learning does not always converge. A theorem by **Watkins and Dayan (1992)** gives sufficient conditions: if every pair $(s,a)$ is visited **infinitely often**, and if the learning rate $\alpha_n$ used at the $n$-th update of that pair satisfies the **Robbins-Monro** conditions,
$$\sum_{n}\alpha_n=\infty\qquad\text{and}\qquad\sum_n\alpha_n^2<\infty,$$
then $Q$ converges to $Q^*$ with probability 1. The first condition guarantees that we can **go as far** as necessary; the second, that the **noise eventually dies out**. A step $\alpha_n=1/n$ satisfies them (the harmonic series diverges, the series of squares converges); a **constant** step does not satisfy the second: the table keeps moving at the whim of chance and never settles.

Let us measure this on the inventory problem (seed 5, 300,000 days), comparing a constant step $\alpha=0.1$ with a decreasing step $\alpha=1/(1+N/50)$, where $N$ is the number of times the pair has been visited. The maximum error between the learned table and the true function $Q^*$ (computed in 9.1), after 10,000, 50,000, 150,000, and 300,000 days, is:

| Learning rate | 10,000 | 50,000 | 150,000 | 300,000 |
|---|---:|---:|---:|---:|
| Constant ($\alpha=0.1$) | \$0.55 | \$0.71 | \$1.22 | \$0.79 |
| Decreasing | \$1.02 | \$0.24 | \$0.16 | \$0.25 |

The constant step **no longer improves anything**: the error oscillates around \$1. The decreasing step, slow at first, then **drops** by a factor of about 4. Over 10 seeds, the decreasing step finds the optimal policy **10 times out of 10** with an average maximum error of \$0.20, against **8 times out of 10** and \$1.22 for the constant step.

![Maximum error between the learned Q table and the true function Q* as learning proceeds, for a constant step and a decreasing step (logarithmic scale).](figures/ch09-q-learning-inventory.png)

> ⚠️ **In practice, a constant step is often used.** It adapts if the world changes (a decreasing step "falls asleep"). It is the right choice when the data evolve, at the price of a table that stays noisy: as always, the setting depends on the situation.

### 9.3.7 On the inventory problem

Without knowing the demand probabilities, Q-learning finds the optimal policy here: **wait for the stockout, then refill** (order 4 if the stock is 0, nothing otherwise). Its simulated mean gain is \$0.27 per day, identical to that of the exact solution, whereas the common-sense rule of 9.1.9 ("go back up to 3 if the stock is 0 or 1") loses \$0.33 per day. Learning has therefore discovered, **from experience alone**, that stockouts had to be accepted in order to spread the delivery fee, which no intuitive rule would have suggested.

### 9.3.8 The limits of the table

This success is misleading, for three reasons.

- **Experience is expensive.** Our 300,000 simulated days represent about **822 years** in the life of the shop. Learning only works in a **simulator** (or with huge volumes of historical data): we cannot let a real shop make 300,000 trials.
- **The table is tiny**: 15 pairs $(s,a)$ here. As soon as the state contains several variables (the stock of ten products, the day of the week, the weather), the number of states explodes: this is the subject of the next section.
- **Q-learning is unstable outside the table.** The convergence guarantees above assume an exact table; they disappear when we approximate $Q$ with a function (9.4).

> ✅ **Key takeaways**
> - **Temporal difference** learning corrects one estimate using another: $\delta=r+\gamma V(s')-V(s)$ measures the surprise.
> - **Q-learning** aims at $Q^*$ with the target $r+\gamma\max_{a'}Q(s',a')$; it is **off-policy**. **SARSA** uses the action actually played; it is **on-policy**, and more cautious when exploration is risky.
> - It converges if all pairs are visited infinitely often and if the step satisfies $\sum\alpha=\infty$, $\sum\alpha^2<\infty$; a constant step leaves residual noise.
> - On a small problem, it recovers the exact solution, but at the price of **a lot of experience**: this is why simulators exist.

> 📒 **Practice.** Workbook, chapter 9: applications 9.4 and 9.5, exercises 9.9 to 9.12.
