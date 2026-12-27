## 9.4 From Q-learning to deep learning

This section is for **reading**: it explains what changes when we leave the table behind, without running anything (neither PyTorch nor TensorFlow is installed for this book). The methods described here are those behind the great media successes (video games, Go, robots); they are also the ones that call for the most caution, and we take the opportunity to discuss the precautions to take.

### 9.4.1 When the table explodes

Q-learning stores one value per (state, action) pair. For the stock of a single item, that means 15 values. Now imagine that the owner manages **ten items**, each with a stock of 0 to 20 units: the state is the list of the ten stocks, and there are $21^{10}=16{,}679{,}880{,}978{,}201$ states, that is, nearly **17 trillion**. Add the day of the week (7 values): a number of the order of $10^{14}$. No table fits in memory, and above all **no agent can visit every state**: most situations will never occur twice.

```python hide
print("states for ten items, stocks from 0 to 20:", 21 ** 10)
print("with the day of the week:", 7 * 21 ** 10)
```
<!--output-->
```text
states for ten items, stocks from 0 to 20: 16679880978201
with the day of the week: 116759166847407
```

We have to **generalize**: estimate the value of a situation never seen before from similar situations already seen. This is exactly what supervised learning does (chapters 1 and 2). So we replace the table with a **parameterized function** $Q_\theta(s,a)$ (a regression, a tree, a neural network), which we fit so that it respects the Bellman equation.

### 9.4.2 Approximating the value function: the principle of DQN

The idea of **DQN** (*deep Q-network*, Mnih et al., 2015) is to train a neural network $Q_\theta$ with the same target as Q-learning. After a transition $(s,a,r,s')$, we try to reduce the error
$$L(\theta)=\Big(r+\gamma\max_{a'}Q_{\theta^-}(s',a')-Q_\theta(s,a)\Big)^2.$$
Two ingredients make the training workable:

- the **replay buffer**: we store past transitions and train on **mini-batches drawn at random** from this buffer. Without it, successive examples are highly correlated (day $t+1$ looks like day $t$), which violates the "independent examples" assumption of supervised learning (chapter 1);
- the **target network** $\theta^-$: a *frozen* copy of the network, rarely updated, used to compute the target. Without it, the target moves at every step, since it depends on the very parameters we are changing.

```python noexec
# Not run: PyTorch is not installed in this book's environment.
q_net, q_target = QNetwork(), QNetwork()                      # two networks with the same architecture
for step in range(n_steps):
    a = epsilon_greedy(q_net, s)                               # explore from time to time
    s2, r, done = env.step(a)                                  # the environment responds
    buffer.add((s, a, r, s2, done))                            # keep the transition in memory
    s_b, a_b, r_b, s2_b, done_b = buffer.sample(64)            # mini-batch drawn at random
    target = r_b + gamma * (1 - done_b) * q_target(s2_b).max(dim=1).values
    loss = ((q_net(s_b).gather(1, a_b) - target.detach()) ** 2).mean()
    optimizer.zero_grad(); loss.backward(); optimizer.step()
    if step % 1000 == 0: q_target.load_state_dict(q_net.state_dict())   # periodic copy
```

### 9.4.3 Optimizing the policy directly

Another family does not go through $Q$: it **parameterizes the policy** $\pi_\theta(a\mid s)$ itself (for example, a network that returns action probabilities) and climbs along the gradient of the expected reward $J(\theta)$. The **policy gradient theorem** gives the expression of this gradient:
$$\nabla_\theta J(\theta)=\mathbb E_{\pi_\theta}\!\Big[\nabla_\theta\ln\pi_\theta(a\mid s)\;Q^{\pi_\theta}(s,a)\Big].$$
The intuition is simple: **raise the probability of the actions that led to a good return, lower that of the others**. The **REINFORCE** algorithm estimates this expected value from observed returns, at the price of a high variance; we reduce it by subtracting a **baseline** from $Q$. When this baseline is itself a learned value function, we get **actor-critic** methods: an "actor" (the policy) and a "critic" (the value) learn together. The most widely used modern algorithms (PPO, SAC) are variants of this idea.

### 9.4.4 Why learning becomes unstable

With a table, the convergence of Q-learning is guaranteed (9.3.6). With an approximate function, it no longer is. Sutton and Barto speak of the **deadly triad**: three ingredients whose **combination** can make learning diverge, although each one on its own is harmless.

1. **function approximation** (the network), which means that updating one state changes the value of neighboring states;
2. **bootstrapping**: the target depends on the estimate itself;
3. **off-policy** learning: we learn from data produced by another policy.

DQN's replay buffer and target network are **patches** meant to contain this risk, not guarantees. In practice, deep reinforcement learning is known to be **sensitive**: small changes in hyperparameters, or in the seed, produce very different results, and comparing algorithms requires many repetitions (the experimental rigor of section 1.4 applies here with particular force).

### 9.4.5 Learning from data already collected

A shop has **years of history**: which offers were sent to which customers, with what results. Can we learn a policy from this log, **without** experimenting on real customers? This is **offline reinforcement learning** (*offline RL*). It is attractive and difficult, for a fundamental reason: the log contains only the decisions that **were made**. For an action never tried in a given state, no data tell us what would have happened, and a naive algorithm will tend to **overestimate** precisely these unknown actions (and so pick ideas that only look good).

There are two kinds of remedies: **stay close to the historical policy** (so-called conservative methods), and **evaluate first, deploy later**: we estimate the value of a new policy from the data of the old one by **inverse probability weighting** (Volume II, section 7.2), provided that we recorded the probabilities with which the actions were chosen. This is the same problem as causal inference from observational data (Volume II, chapter 7): we want to know the effect of an action that was not always taken.

### 9.4.6 The reward, or what we are really asking for

The agent does not maximize what we **want**, but what we **measure**. If the reward is badly specified, the agent will find the loophole. This is a well-documented phenomenon, under various names (*reward hacking*, or Goodhart's law: "when a measure becomes a target, it ceases to be a good measure").

In our small world, it would be enough for the reward of the inventory problem to count only **the number of items sold**, forgetting the costs: the agent would learn to **restock almost every day** so as never to miss a sale, whatever the price, and the shop would lose money (\$1.45 per day instead of earning \$0.27). The workbook checks this by calculation (application 9.6). A few real situations of the same kind:

- a recommender rewarded by the **click** learns to produce clickbait headlines;
- a discount policy rewarded by **revenue** gives the margins away;
- an agent rewarded by **reported satisfaction** learns to survey only satisfied customers.

### 9.4.7 Safety, ethics, and responsibility

An agent that **learns by acting** acts on real people while it learns. Three points to keep in mind:

- **Exploring has a human cost.** Testing a bad offer on a customer has a real cost, sometimes an irreversible one (a lost customer). Exploration must be bounded, supervised, and limited to actions whose worst consequences are acceptable. It is the same caution as SARSA's in 9.3.4.
- **Fairness does not come for free.** An agent that maximizes profit may offer prices or deals that **differ between groups** of customers, without anyone having asked for it. The auditing tools of section 5.4 also apply to learned policies.
- **Manipulation.** A policy optimized for attention or impulse purchases can exploit customers' cognitive biases. The fact that an algorithm manages to do so does not mean we should allow it.

### 9.4.8 When should you use reinforcement learning?

Most problems in a shop **do not need** reinforcement learning. Here is a decision guide:

| Your situation | Suitable tool |
|---|---|
| Predict an outcome from data already collected (churn, spend) | **supervised learning** (chapters 1 to 5) |
| Choose among a few options **without** long-term effects (a banner, the subject line of an email) | **bandit** (9.2) or A/B test |
| The same, with **contexts** (visitor profile) | **contextual bandit** |
| A chain of decisions whose **effects last** (inventory, life cycle, dynamic pricing), with a reliable **simulator** or model | **reinforcement learning** (9.1 to 9.3; deep if the state is rich) |
| The same decisions, **without a simulator**, with only a log | **offline RL**: with extreme caution (9.4.5) |
| A small problem with a known model | exact **dynamic programming** (9.1), often enough |

> ✅ **Key takeaways**
> - When the state space explodes, we replace the table with an **approximate function** (a neural network): this is the idea of **DQN**, which adds a replay buffer and a target network. **Policy gradients** and **actor-critic** methods optimize the policy directly.
> - Approximate function + bootstrapping + off-policy = possible **instability**; deep reinforcement learning is sensitive to hyperparameters and seeds.
> - **Offline learning** learns from a log, but cannot judge actions that were never tried.
> - **The reward is the specification**: a badly specified reward is exploited to the letter; learning by acting carries a **responsibility** toward the people concerned.

> 📒 **Practice.** Workbook, chapter 9: application 9.6 (a badly specified reward).
