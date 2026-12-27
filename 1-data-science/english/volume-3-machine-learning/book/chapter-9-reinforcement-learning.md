# Chapter 9: ➕ Foundations of Reinforcement Learning

> "Nobody learns to ride a bike by reading a manual: you fall, you adjust, you start again."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: you can read the volume without it. It assumes chapter 1 (how to evaluate a model) and relies on three results from the earlier volumes: Markov chains (Volume I, section 2.6.2), the A/B test (Volume I, section 3.4.5), and the Bayesian update of a probability (Volume II, section 6.1). It does not depend on chapters 2 to 8.

So far in this volume, a model received a **ready-made table of data** and learned to predict one column. Nobody asked *how* those data had been produced. Yet in the life of a shop, many questions are of a different kind:

- **Which banner should we show** on the home page, when we do not know in advance which one converts best, and every display "wasted" on a bad banner costs sales?
- **When should we order, and how much,** to avoid running out of stock without tying up goods that will not sell?
- **Which offer should we send** to which customer, and at what point in the life cycle, so that they become loyal?

In each case we **act**, the world **responds** (a sale, a stockout, a customer who gives up), and the response depends on what we did. The data we will collect tomorrow depend on the decisions we make today. This is the territory of **reinforcement learning** (RL): learning, by trial and error, **a way of acting** that maximizes a cumulative reward.

## The path through this chapter

- **9.1 Markov decision processes**: the vocabulary (agent, state, action, reward), the notion of **discounted return**, the **Bellman equations** with their proof, and a first algorithm, **value iteration**, computed by hand on an example with three states.
- **9.2 Multi-armed bandits**: the simplest case, with no state, where the only issue is the **explore or exploit** dilemma. We compare the A/B test, ε-greedy, UCB, and Thompson sampling on four banners.
- **9.3 Q-learning**: learning without knowing the rules of the game. We derive the update rule, contrast **Q-learning and SARSA**, and learn to manage a small inventory.
- **9.4 From Q-learning to deep learning**: why the table is no longer enough, what neural networks change, and the precautions to take (badly specified rewards, safety, ethics). A section to read, with nothing to run.

## What changes compared with supervised learning

| | Supervised learning (chapters 1 to 5) | Reinforcement learning |
|---|---|---|
| **What we receive** | labeled examples: the input **and** the right answer | a **reward** after the action, often delayed and partial |
| **Where the data come from** | they already exist (the table is given) | they depend on the **decisions made**: the agent influences what it observes |
| **What we learn** | a function that predicts | a **policy**: which action to take in which state |
| **Its own difficulty** | overfitting | **credit assignment** (which past action explains this gain?) and **exploration** |
| **Evaluation** | a test set kept aside | the cumulative reward obtained **by acting** |

The starting point is the same (data, an objective), but two new difficulties appear: **feedback is delayed** (the order placed today only shows its effect three days from now), and **the data are biased by our own choices** (we do not observe what would have happened with the other banner).

## Three small worlds for the whole chapter

The earlier chapters worked on tables of customers. Here, reinforcement learning needs an **environment** to interact with. No dedicated library is required: we write three simple environments by hand. They are **simulated** (fixed seeds, stated each time), so we know the true parameters, and this lets us check what the algorithm learns.

| Environment | Section | Question | Seed(s) |
|---|---|---|---|
| **Four banners** | 9.2 | which one should we show, when the conversion rates (4.0, 5.2, 5.8, and 7.0%) are unknown? | 900 (200 repetitions), 4, 1, and 77 |
| **The life cycle of a customer** (3 states) and **the inventory** (5 states) | 9.1, 9.3 | which action in which state? | 1 (evaluation), 5 and 100 to 109 (learning) |
| **A warehouse corridor** (4 × 10 grid) | 9.1, 9.3 | how can we cross it without stepping into the danger zone? | 0 to 9, and 3 |

> 📦 **No data to load.** This chapter uses no file: everything is simulated in the text and in the computation blocks. The same environments, with their full code, are rebuilt step by step in the workbook.

> ⚠️ **An introductory chapter, not an engineering manual.** Reinforcement learning "for real" (robotics, games, large-scale online recommendation) requires simulators, a lot of computation, and great caution. Our aim here is to understand **the ideas** and their limits, on problems small enough to be solved **exactly**, so that we can compare the exact solution with what learning finds.


## 9.1 Markov decision processes

This section sets up the language of the whole chapter. We start from a very simple loop (the agent acts, the world responds), we define what the agent tries to maximize, and then we prove the two equations that let us compute it: the **Bellman** equations. They are the thread that leads us all the way to Q-learning.

### 9.1.1 Learning by acting: the agent-environment loop

A reinforcement learning problem is described by two actors and a repeated exchange:

- the **agent** (the one who decides: the owner, or the program that assists her);
- the **environment** (everything else: customers, suppliers, chance).

At each time $t = 0, 1, 2, \dots$:

1. the agent observes the **state** $S_t$ of the situation (the stock level, the type of customer);
2. it chooses an **action** $A_t$ (order 3 units, send an offer);
3. the environment responds with a **reward** $R_{t+1}$ (the day's gain, in \$) and a **new state** $S_{t+1}$.

This gives a trajectory $S_0, A_0, R_1, S_1, A_1, R_2, S_2, \dots$. The agent's goal is not to maximize the next reward: it is to maximize **the total of future rewards**. Ordering a lot today is expensive right away and only pays off over the following days; a good policy accepts this tradeoff.

> 💡 **Intuition.** A chess player does not only look at the pawn that can be taken now: they sometimes sacrifice a piece for a winning position ten moves later. Reinforcement learning formalizes exactly this idea: **a small immediate reward can be better than an immediate gain that leads to a dead end**.

### 9.1.2 Reward, return, and discounting

To compare sequences of decisions, we sum up the future in a single number, the **return** from time $t$ on:

$$G_t \;=\; R_{t+1} + \gamma\,R_{t+2} + \gamma^2 R_{t+3} + \cdots \;=\; \sum_{k=0}^{\infty} \gamma^{k}\,R_{t+k+1}, \qquad 0\le\gamma<1.$$

The **discount factor** $\gamma$ weights the future: a dollar received one step later is worth only $\gamma$ dollars, and $k$ steps later only $\gamma^k$ dollars. It plays two roles:

- an **economic** role: a dollar now is worth more than a dollar in a year (we met this idea, as a discount rate, in the project of Volume II);
- a **mathematical** role: it guarantees that the infinite sum is finite, as long as the rewards stay bounded.

If the reward always equals $r$, the series is geometric, and

$$G_t = r\,(1+\gamma+\gamma^2+\cdots) = \frac{r}{1-\gamma}.$$

This formula gives the **effective horizon**: with $\gamma=0.9$ we "see" about $1/(1-\gamma)=10$ steps ahead; with $\gamma=0.95$, about 20. At the end of this horizon, the weight of a reward has been divided by almost three (the exact values, computed below, are $0.9^{10}\approx0.35$ and $0.95^{20}\approx0.36$).

> ⚠️ **Choosing $\gamma$ is not neutral.** A $\gamma$ close to 0 produces a **myopic** agent (it only looks at the current day and will never order for tomorrow); a $\gamma$ close to 1 produces a **patient** agent, but one that learns more slowly and less stably. In practice, $\gamma$ expresses the value the business gives to the future: it is not a technical setting.

### 9.1.3 States, actions, transitions: the Markov decision process

To compute anything, we need a precise framework. A **Markov decision process** (MDP) consists of:

- a set of **states** $\mathcal S$ and a set of **actions** $\mathcal A$;
- **transition probabilities** $P(s'\mid s,a)$: the probability of landing in $s'$ when we take action $a$ in state $s$;
- a **reward** $r(s,a)$ (or its expected value);
- a discount factor $\gamma$.

The word "Markov" carries the essential assumption: **the future depends on the past only through the present state**. This is the property of the Markov chains of Volume I (section 2.6.2), to which we have simply added decisions: a different Markov chain for each action. This assumption is a modeling choice: if the state "stock = 2" does not contain the information "a public holiday is coming", the property is violated, and the state must be enriched.

Our first MDP is deliberately tiny, so that every calculation can be done by hand. It represents the **life cycle of a customer**:

- three **states**: *occasional*, *regular*, *loyal* customer;
- two **actions** in each period: *wait*, or *send an offer*;
- the transitions are **deterministic**: an offer moves a customer from occasional to regular (at the cost of a \$1 discount), then from regular to loyal; waiting leaves the state unchanged; a loyal customer stays loyal;
- the rewards (net margin per period) are \$0 (occasional, waiting), +\$1 (regular, waiting), +\$4 (loyal, waiting); the offer costs \$1 with an occasional customer (reward −\$1), brings in \$0 with a regular one, and loses \$1 of margin with a loyal one (+\$3 instead of +\$4);
- the discount factor is $\gamma=0.9$.

The figure below sums up this MDP; it also shows, on the right, the result of the algorithm we are about to run.

### 9.1.4 Policies and value functions

A **policy** $\pi$ is a decision rule: $\pi(a\mid s)$ is the probability of choosing action $a$ in state $s$ (a **deterministic** policy assigns one action to each state). To judge a policy, we define two functions.

The **value of a state** under policy $\pi$ is the expected return when we start from $s$ and follow $\pi$:
$$V^{\pi}(s) \;=\; \mathbb E_\pi\!\left[\,G_t \mid S_t=s\,\right].$$

The **value of an action** (the $Q$ function) is the expected return when we start from $s$, take action $a$ **first**, and then follow $\pi$:
$$Q^{\pi}(s,a) \;=\; \mathbb E_\pi\!\left[\,G_t \mid S_t=s,\,A_t=a\,\right].$$

$V^\pi(s)$ answers the question "how much is situation $s$ worth if I carry on like this?"; $Q^\pi(s,a)$ answers "how much would it be worth if I did $a$ first?". The objective is to find the **best** policy: the one whose value is highest in every state.

### 9.1.5 The Bellman equations: a proof

The return obeys an obvious **recursive** relation: today's return is the next reward, plus tomorrow's return, discounted,
$$G_t = R_{t+1} + \gamma\,(R_{t+2}+\gamma R_{t+3}+\cdots) = R_{t+1} + \gamma\,G_{t+1}.$$

> 📐 **Bellman expectation equation.** For every policy $\pi$ and every state $s$,
> $$V^\pi(s)=\sum_{a}\pi(a\mid s)\Big[r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,V^\pi(s')\Big].$$
>
> *Proof.* We start from the definition and apply the recursive relation:
> $$V^\pi(s)=\mathbb E_\pi[G_t\mid S_t=s]=\mathbb E_\pi[R_{t+1}+\gamma G_{t+1}\mid S_t=s]=\mathbb E_\pi[R_{t+1}\mid S_t=s]+\gamma\,\mathbb E_\pi[G_{t+1}\mid S_t=s].$$
> The first term equals $\sum_a\pi(a\mid s)\,r(s,a)$. For the second, we condition on the next state (law of total expectation):
> $$\mathbb E_\pi[G_{t+1}\mid S_t=s]=\sum_a\pi(a\mid s)\sum_{s'}P(s'\mid s,a)\;\mathbb E_\pi[G_{t+1}\mid S_{t+1}=s'].$$
> Now, by the **Markov property**, the expected value of $G_{t+1}$ given $S_{t+1}=s'$ does not depend on what happened before: it is exactly $V^\pi(s')$. Collecting the terms gives the equation. $\blacksquare$

In words: *the value of a state is the average immediate reward, plus the discounted value of the state where we land.* If we know tomorrow's value, we know today's. For a fixed policy, this is a **linear system** (one equation per state): we can solve it directly or by iteration.

### 9.1.6 The optimality equation

Among all policies, there exists (for a finite MDP with $\gamma<1$) an **optimal** policy $\pi^*$ whose value $V^*(s)=\max_\pi V^\pi(s)$ is at least as good as that of any other, **in all states at once**. Its value obeys the "max" version of the Bellman equation:

$$V^*(s)=\max_{a}\Big[r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,V^*(s')\Big],$$

$$Q^*(s,a)=r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,\max_{a'}Q^*(s',a').$$

The argument is Bellman's **principle of optimality**: from any given state, an optimal policy must choose the action that maximizes "immediate reward + optimal value of what follows"; it cannot do better by spoiling what follows. And once we know $Q^*$, the optimal policy is immediate: **in each state, choose the action with the highest $Q^*$**,
$$\pi^*(s)=\arg\max_a Q^*(s,a).$$

This is what makes the $Q$ function so convenient: we read the decision straight from it, without needing to know the transition probabilities.

### 9.1.7 Value iteration: an example worked by hand

The optimality equation is a **fixed point** equation: $V^*$ is the function that no longer changes when we apply the right-hand side to it. The simplest idea for finding it is to start from any value (for example $V_0=0$) and apply the equation **again and again**,
$$V_{k+1}(s)=\max_a\Big[r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,V_k(s')\Big].$$
This is **value iteration**. Let us do it by hand on the customer life cycle. In this deterministic MDP, the sum over $s'$ reduces to a single term, so $V_{k+1}(s)=\max_a[r(s,a)+0.9\,V_k(\text{next state})]$.

**Iteration 1** (from $V_0=(0,0,0)$ for occasional, regular, loyal).
- Loyal: waiting gives $4+0.9\times0=4$; the offer gives $3$. The max is **4**.
- Regular: waiting $1+0=1$; offer $0+0=0$. The max is **1**.
- Occasional: waiting $0$; offer $-1$. The max is **0**.

**Iteration 2** (from $V_1=(0,1,4)$).
- Loyal: waiting $4+0.9\times4=7.6$. Regular: waiting $1+0.9\times1=1.9$; **offer** $0+0.9\times4=3.6$: the max is **3.6**. Occasional: waiting $0+0.9\times0=0$; offer $-1+0.9\times1=-0.1$: the max is **0**.

**Iteration 3** (from $V_2=(0,\,3.6,\,7.6)$).
- Loyal: $4+0.9\times7.6=10.84$. Regular: offer $0+0.9\times7.6=6.84$ (against $1+0.9\times3.6=4.24$ when waiting). Occasional: **offer** $-1+0.9\times3.6=2.24$, which finally beats waiting ($0$).

Here are the first iterations, with the policy that is **greedy with respect to $V_k$**: the one that, in each state, picks the action with the best result according to $V_k$ (it is precisely the one used to compute $V_{k+1}$):

| iteration $k$ | $V_k$(occasional) | $V_k$(regular) | $V_k$(loyal) | greedy policy (occasional, regular, loyal) |
|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | wait, wait, wait |
| 1 | 0 | 1 | 4 | wait, offer, wait |
| 2 | 0 | 3.6 | 7.6 | offer, offer, wait |
| 3 | 2.24 | 6.84 | 10.84 | offer, offer, wait |
| 4 | 5.156 | 9.756 | 13.756 | offer, offer, wait |


Two lessons, confirmed by the figure. **First**, the greedy policy is correct from $V_2$ on: the choice "offer, offer, wait" does not change afterwards, although the values are still very far from their limit. **Second**, the values climb steadily toward a ceiling, which we can compute exactly. A loyal customer who is left alone brings in \$4 per period forever, so $V^*(\text{loyal})=4/(1-0.9)=40$. A regular customer who is sent the offer brings in \$0, then becomes loyal: $V^*(\text{regular})=0+0.9\times40=36$ (better than waiting forever, which would bring $1/(1-0.9)=10$). An occasional customer who is sent the offer: $V^*(\text{occasional})=-1+0.9\times36=31.4$. The optimal value is therefore $(31.4,\;36,\;40)$, which is what the algorithm finds.

![Left: the MDP of the customer life cycle (three states, two actions). Right: value iteration, climbing toward the optimal values 31.4, 36, and 40.](figures/ch09-three-state-mdp.png)

> 💡 **The value of a state is its future.** A "loyal" customer is worth \$40, an "occasional" one \$31.40, even though the latter brings in nothing right now: their value comes from what they can become. The offer, which costs \$1 today, is an **investment** that the algorithm knows how to justify. This is the customer value calculation of the Volume II project, seen as a decision problem.

### 9.1.8 Why the iteration converges: a contraction argument

Value iteration does not converge by luck. Let $T$ be the operator that turns a value function $V$ into the function $TV$ given by the right-hand side of the optimality equation. We measure the distance between two value functions by their largest gap $\|V-W\|_\infty=\max_s|V(s)-W(s)|$.

> 📐 **Theorem.** For all $V,W$: $\;\|TV-TW\|_\infty\le\gamma\,\|V-W\|_\infty$. We say that $T$ is a **contraction** with ratio $\gamma$.
>
> *Proof.* We use the inequality $\big|\max_a x_a-\max_a y_a\big|\le\max_a|x_a-y_a|$ (if the maximum of $x$ is reached at $a_0$, then $\max y\ge y_{a_0}\ge x_{a_0}-\max|x-y|$, and symmetrically). For each state $s$,
> $$|(TV)(s)-(TW)(s)|\le\max_a\Big|\gamma\sum_{s'}P(s'\mid s,a)\big(V(s')-W(s')\big)\Big|\le\gamma\,\|V-W\|_\infty,$$
> because a weighted average of numbers whose absolute value is at most $\|V-W\|_\infty$ cannot exceed that maximum. $\blacksquare$

The **Banach fixed point theorem** follows: $T$ has a unique fixed point, it is $V^*$, and the iteration converges to it **whatever the starting value**, with the guarantee
$$\|V_k-V^*\|_\infty\le\gamma^{\,k}\,\|V_0-V^*\|_\infty.$$
In our example, the error is dominated by the loyal state, whose starting value is 0 for a limit of 40, that is, $40\times0.9^k$: 36 after 1 iteration, 32.4 after 2, 29.16 after 3, about 23.6 after 5, 13.9 after 10, and 4.9 after 20. Convergence is **geometric**, but **slow when $\gamma$ is close to 1**: that is the price of patience.

> 📒 **Practice.** Workbook, chapter 9: application 9.1, exercises 9.1 to 9.4.

### 9.1.9 The inventory problem

Let us move on to a more realistic problem, which we will meet again in 9.3. Every morning, the owner looks at the **stock** of one item, between 0 and 4 units (the shelf holds 4 at most), and decides **how many to order** (from 0 up to the space left); delivery is immediate. During the day, **demand** is random: 0, 1, 2, or 3 customers want the item, with probabilities 0.2, 0.4, 0.3, and 0.1 (that is, 1.3 customers per day on average). The day's reward is made up of:

- +\$3 per item sold;
- −\$1 per item ordered (its purchase price);
- −\$4 of **fixed delivery fee**, as soon as an order is placed, whatever the quantity;
- −\$0.50 per item unsold at the end of the day (holding cost);
- −\$1 per customer who finds the shelf empty (a disappointed customer costs some loyalty).

The state is the morning stock (5 values), the action is the quantity ordered, and we take $\gamma=0.95$. The transitions are random (because of demand), but **known** here, so we can solve the problem exactly by value iteration. For comparison, we also evaluate three simple rules by simulating them over 100,000 days (seed 1).


The optimal values are \$2.05, \$4.14, \$6.73, \$8.62, and \$10.05 for a stock of 0, 1, 2, 3, or 4 at the start of the day; 372 iterations are enough for two successive iterations to differ by less than a billionth of a dollar. The optimal policy is:

> **Wait until the shelf is empty, then fill it completely** (order 4 if the stock is 0, nothing otherwise).

This rule may come as a surprise: it accepts stockouts. The explanation is the **fixed delivery fee**: by ordering rarely but in large quantities, we spread it over many items. Let us see what the four policies earn on average per day:

| Policy | Mean gain per day |
|---|---:|
| Never order | −\$1.30 |
| Refill the shelf every day | −\$1.95 |
| If the stock is 0 or 1, go back up to 3 | −\$0.33 |
| **Optimal policy** (wait for the stockout, refill to 4) | **+\$0.27** |

The first figure can be checked by hand: if we never order, we sell nothing and pay the shortage penalty for every customer, that is, $1.3\times1=1.3$ dollars lost per day. The second shows that "refill every day" is ruinous: we pay the fixed fee almost every day (four days out of five, whenever at least one item was sold the day before). The common-sense rule on the third line ("as soon as it gets low, go back up to 3") still loses money: the exact calculation finds something better.

![Left: optimal value according to the starting stock. Right: mean gain per day of four policies (100,000 simulated days).](figures/ch09-inventory-values-rules.png)

> ⚠️ **Discounted value and mean gain are not the same thing.** The bars on the left are **discounted** values (with $\gamma=0.95$); those on the right are mean gains **per day**, without discounting. Nothing guarantees that the two measures rank two policies in the same order: too small a $\gamma$ could even make us prefer a myopic policy. When you evaluate a policy, always say **which** measure you use.

### 9.1.10 A warehouse corridor: value as distance to the goal

One last example, on a grid, makes the notion of value very visual. An order picker crosses a corridor of $4\times10$ cells, from the starting point **S** (bottom left corner) to the shipping dock **G** (bottom right corner). The bottom row, between the two, is a **cart loading area**: stepping into it costs \$100 (an accident narrowly avoided) and sends the picker back to the start. Each step costs \$1, there is no discounting, and the moves are deterministic (up, right, down, left).

Value iteration gives the optimal value of each cell: it is simply **minus the number of steps** of the best path to G. From the start, 11 steps are needed (one cell up, 9 cells along, one cell down), so $V^*(\text{S})=-11$. The figure shows the values as colors and the optimal policy as arrows: **skirting the danger zone**, as closely as possible, is optimal because the moves involve no chance.


![The warehouse corridor: optimal value of each cell (the darker the cell, the farther it is from dock G) and optimal policy (arrows). The black area is the dangerous loading area.](figures/ch09-corridor-values.png)

In 9.3, we will use this corridor again for a precise reason: when the agent has to **learn** its route, making mistakes along the way, walking along the edge of the cliff is no longer so innocent.

> ✅ **Key takeaways**
> - An **MDP** is made of states, actions, transitions, and rewards, with the Markov property; the objective is to maximize the **discounted return** $G_t=\sum_k\gamma^kR_{t+k+1}$.
> - The **value** $V^\pi(s)$ and the action value $Q^\pi(s,a)$ sum up the future; the **Bellman equations** link them to the value of the next state.
> - The **optimal policy** chooses $\arg\max_aQ^*(s,a)$; **value iteration** converges to $V^*$ at rate $\gamma^k$ because the Bellman operator is a contraction.
> - When the MDP is **known** and small, we solve it exactly. The rest of the chapter answers the next question: *what do we do when we do not know the transition probabilities?*

> 📒 **Practice.** Workbook, chapter 9: application 9.1 (solve the inventory problem and measure the effect of the fixed fee), exercises 9.1 to 9.4.


## 9.2 Multi-armed bandits

This section isolates the most famous difficulty of reinforcement learning: the **dilemma between exploring and exploiting**. To see it in its pure form, we remove everything else: no state, no future that depends on the action, just a repeated decision and an immediate result. This is called a **multi-armed bandit** problem, after the slot machines nicknamed "one-armed bandits".

Our testing ground: the shop's home page can show **four banners** (A, B, C, D). Each visitor sees one banner and converts (buys) or not. The true conversion rates, **which the algorithm does not know**, are:

| Banner | A | B | C | D |
|---|---:|---:|---:|---:|
| Conversion rate | 4.0% | 5.2% | 5.8% | 7.0% |

The best banner is D. Over 10,000 visitors, knowing this in advance would bring in $0.07\times10{,}000=700$ conversions on average. But the owner does not know it: she has to find out **by showing** the banners, and every display of a bad banner is probably a lost conversion.


### 9.2.1 The exploration-exploitation dilemma

With every visitor, two temptations compete:

- **exploit**: show the banner that has worked best so far, to earn now;
- **explore**: show another banner, to find out whether it might be better, at the risk of losing now.

Neither attitude works in its pure form. An agent that never exploits wastes its visitors on trials. An agent that never explores can lock itself onto a bad banner: if, by bad luck, D converts poorly on its first ten displays, a pure exploiter will never give it another chance. The whole theory of bandits is about **dosing** exploration, and making it fade as we learn more.

### 9.2.2 Measuring the cost of ignorance: regret

To compare strategies, we define the **regret**: what we lose, on average, compared with someone who knows the best banner. If $\mu^*$ is the rate of the best banner and $\mu_{a_t}$ that of the banner shown to the $t$-th visitor, the **cumulative regret** after $T$ visitors is

$$R_T \;=\; \sum_{t=1}^{T}\big(\mu^*-\mu_{a_t}\big) \;=\; T\mu^*-\sum_{t=1}^T\mu_{a_t}.$$

It is a number of **lost conversions** (in expected value). A strategy that learns nothing (random display) has a regret that grows **linearly**: each visitor costs on average $0.07-0.055=0.015$ conversions, that is, 150 conversions lost over 10,000 visitors. A good strategy has a regret that grows **more and more slowly**, because it ends up showing the right banner almost all the time. It can even be proved that no strategy can do better, in general, than a regret that grows like $\ln T$ (a result of Lai and Robbins, 1985).

Regret can only be measured in a simulation (it requires knowing $\mu^*$). We therefore compute it over **200 repetitions** of 10,000 visitors (seed 900), for each strategy.

### 9.2.3 The A/B test, seen as a strategy

The classic method is the **A/B test** (Volume I, section 3.4.5): split the visitors **equally** between the banners during a test period, then adopt the winner. How many visitors do we need? To tell D (7.0%) from C (5.8%) with a 5% risk and 80% power, the formula of Volume I gives about **6,530 visitors per banner**, so **26,121 visitors in total** for the four. That is more than twice our budget of 10,000 visitors: a rigorous test with four banners **is not possible** in this setting, and we would have paid dearly for exploration, since three visitors out of four would have seen an inferior banner.

We can still turn the A/B test into a strategy, with a smaller exploration budget: **test 2,000 visitors** (500 per banner), then **commit** to the banner that converted best (this is called *explore-then-commit*). The mean regret is then about 64 conversions, but the outcome is very uneven: the test itself costs 30 conversions, and in 31.5% of the repetitions **the wrong banner is chosen**, which brings the regret to at least 126. The test is too short to tell apart banners that are this close.

> ⚠️ **The A/B test is not "bad", it answers another question.** It is designed to **conclude** ("D is better than C, with this level of confidence"), not to **earn while learning**. If the goal is a final decision backed by evidence, it is the right tool; if the goal is to maximize sales while we search, bandits are more efficient. The two objectives are not fully compatible, as we will see in 9.2.9.

### 9.2.4 The ε-greedy strategy

The simplest rule for mixing exploration and exploitation: with probability $\varepsilon$ (here $0.1$), show a banner **at random**; otherwise, show the one with the best observed rate. The idea is appealing, but it has two flaws. First, the exploration is **constant**: even when D is obviously the best, 10% of visitors see a banner drawn at random, which costs, per visitor, $0.1\times0.015=0.0015$ conversions, that is, 15 conversions lost per 10,000 visitors, **forever**. Second, it is **blind**: it explores the banners that look bad just as much as the promising ones.

The result: a mean regret of about 65 conversions, with a large spread (standard deviation 51), and in 28% of the repetitions the banner shown most often **is not** D: the greedy rule locked itself onto a bad banner after an unlucky start.

### 9.2.5 UCB: optimism in the face of uncertainty

The idea of **UCB** (*upper confidence bound*) is to choose **the banner that could be the best**, giving it the benefit of the doubt in proportion to our uncertainty. For each visitor $t$, we compute an **index** for each banner:

$$\text{index}_a \;=\; \underbrace{\hat\mu_a}_{\text{observed rate}} \;+\; \underbrace{\sqrt{\frac{2\ln t}{n_a}}}_{\text{uncertainty bonus}},$$

where $n_a$ is the number of times $a$ has been shown. We show the banner with the highest index. A banner that has rarely been shown has a large bonus and will therefore be tried; as we get to know it better, the bonus shrinks and only the observed rate counts. Exploration **regulates itself**, banner by banner.

> 📐 **Where does the bonus come from?** From **Hoeffding's** inequality: for a rate observed over $n$ trials, $P(\mu\ge\hat\mu+\varepsilon)\le e^{-2n\varepsilon^2}$ (valid for outcomes between 0 and 1). The bonus is the value of $\varepsilon$ for which this error probability equals $t^{-4}$, that is, $e^{-2n\varepsilon^2}=t^{-4}$, which gives $\varepsilon=\sqrt{2\ln t/n}$. The index is therefore a **plausible upper bound** on the true rate: the probability that it falls below that rate is tiny. Auer, Cesa-Bianchi, and Fischer (2002) proved that this strategy, called UCB1, has a regret that grows like $\ln T$, with the bound
> $$\sum_{a\neq a^*}\Big(\frac{8\ln T}{\Delta_a}+\Big(1+\frac{\pi^2}{3}\Big)\Delta_a\Big),$$
> where $\Delta_a=\mu^*-\mu_a$ is the gap to the best banner.

**Worked by hand.** At visitor number $t=1{,}000$, banner A has been shown 400 times for 20 conversions (5.0%), and banner B 100 times for 6 conversions (6.0%). The bonuses are
$$\sqrt{\tfrac{2\ln1000}{400}}\approx0.186\quad(\text{A}),\qquad\sqrt{\tfrac{2\ln1000}{100}}\approx0.372\quad(\text{B}),$$
so the indices are $0.050+0.186=0.236$ for A and $0.060+0.372=0.432$ for B. We show **B**: little known, it gets a large benefit of the doubt.

But notice the **order of magnitude**: the bonus (0.19 to 0.37) is **several times larger** than the rates themselves (5 to 6%). The formula allows for outcomes spread over the whole interval $[0,1]$, whereas our conversions are rare. The result is **too much exploration**: UCB1 shows D only 35% of the time, and its mean regret (**123 conversions**) is the **worst** of all the strategies, although it is very consistent (standard deviation 5). The theoretical bound of 12,690 is true, but very pessimistic.

The classic remedy is to **reduce the bonus**: replace the 2 with a constant $c$ to be tuned. The mean regret is 123.4 for $c=2$, 99.2 for $c=0.5$, **56.6 for $c=0.1$**, and 38.8 for $c=0.05$. In the table that follows, we keep $c=0.1$. Be careful, though: choosing $c$ by looking at the regret on *the same simulation* is a form of cheating (we already know that D wins). In practice, $c$ is a **hyperparameter**, to be tuned with the rigor of chapter 1 (section 1.5).

### 9.2.6 Thompson sampling

The other great idea is Bayesian, and it is more elegant. For each banner, we maintain a **belief** about its conversion rate, in the form of a probability distribution. With a uniform prior and "conversion / no conversion" outcomes, this belief is a **Beta distribution** (Volume II, section 6.1.3): after $s$ conversions in $n$ displays, the rate follows a $\mathrm{Beta}(1+s,\,1+n-s)$ distribution. **Thompson sampling** (1933) then proceeds as follows, for each visitor:

1. for each banner, **draw a rate at random** from its Beta distribution;
2. show the banner whose drawn rate is the highest;
3. observe the result and update the distribution of that banner.

```python
# One round of Thompson (successes and trials: arrays of size 4; true_rates: unknown to the algorithm)
theta = rng.beta(1 + successes, 1 + trials - successes)   # one rate drawn from each Beta distribution
a = int(np.argmax(theta))                                 # show the banner with the highest drawn rate
x = rng.random() < true_rates[a]                          # does the visitor convert?
trials[a] += 1                                            # update: one more conversion, or not
successes[a] += x
```

The trick is that **the probability of showing a banner equals the probability that it is the best**, according to our beliefs (this is called *probability matching*). **Worked by hand**: at $t=1{,}000$, A (20 conversions out of 400) follows a $\mathrm{Beta}(21,\,381)$ distribution and B (6 out of 100) a $\mathrm{Beta}(7,\,95)$ distribution. Drawing many pairs of rates, we find that B's rate exceeds A's in **71% of cases**: if the choice were between these two banners only, B would be shown 71% of the time, and A 29%. Unlike UCB, the decision is **random**, and exploration naturally concentrates on the banners that are still plausible.

The figure shows how the beliefs evolve in one repetition (seed 4). After 100 visitors, everything is blurry; after 1,000, D emerges; after 10,000, the belief about D is narrow (8,816 displays) while those about the other three are wide: we **stopped looking at them**, and that is perfectly reasonable, since we understood that they were not as good.

![Beliefs of the Thompson algorithm about the rate of each banner, after 100, 1,000, and 10,000 visitors (a single repetition). The vertical dotted lines mark the true rates, unknown to the algorithm.](figures/ch09-thompson-beliefs.png)

### 9.2.7 Comparing the strategies

Here are the five strategies on the same 200 repetitions (seed 900):

| Strategy | Mean regret | Standard deviation | 90th percentile | Share of displays on D | Repetitions where the banner shown most is not D |
|---|---:|---:|---:|---:|---:|
| A/B test (2,000 visitors, then the best) | 63.8 | 51.2 | 126.0 | 59.8% | 31.5% |
| ε-greedy ($\varepsilon=0.1$) | 64.6 | 50.9 | 138.6 | 61.8% | 28.0% |
| UCB1 (classic bonus) | 123.4 | 5.3 | 130.3 | 34.7% | 1.0% |
| UCB with reduced bonus ($c=0.1$) | 56.6 | 14.6 | 74.9 | 66.6% | 1.0% |
| **Thompson** | **46.2** | 23.2 | **74.1** | 71.5% | 7.0% |

![Mean cumulative regret (lost conversions) of five display strategies over 10,000 visitors, averaged over 200 repetitions.](figures/ch09-bandit-regret.png)

What to read in this table:

- **Thompson** has the best mean regret (46.2), ahead of reduced UCB (56.6) and of the A/B test (63.8). On the total number of conversions, the gap remains modest: 636 for the A/B test against 654 for Thompson, out of the 700 that perfect knowledge would have brought.
- The difference is sharper in the **tail of the distribution**: the A/B test has a 31.5% chance of picking the wrong banner and a 90th percentile of regret of 126, against 7% and 74 for Thompson. The first is a **gamble**; the second is **robust**.
- **UCB1** is very consistent (standard deviation 5) but expensive: its exploration is too cautious for rates this small. With a reduced bonus, it becomes competitive.
- **ε-greedy** is dominated by Thompson and reduced UCB: higher mean regret, larger spread, and 28% of repetitions locked onto a bad banner. It combines constant exploration *and* the risk of getting stuck, and does no better than the A/B test.

> 🧪 **Do not generalize this ranking.** It depends on the gap between the banners, on their number, on the number of visitors, and on the value of $c$. In this particular experiment (few visitors, low rates), Thompson loses about 18 fewer conversions than the A/B test; with 100,000 visitors, the advantage of adaptive methods would be much clearer, because a bad commitment is paid for with every visitor that follows. The message is not "Thompson wins", but **"an adaptive strategy reduces the cost and the variance of exploration"**.

### 9.2.8 When the best choice depends on the context

So far, the same banner was the best for all visitors. In reality, the best choice often depends on **who the visitor is**. A **contextual bandit** observes a **context** before choosing (the arrival channel, the device, the city) and learns one policy per context. Imagine that three arrival channels (Shop, Website, Social; 30, 40, and 30% of visitors) prefer different banners:

| Arrival channel | A | B | C | D | Best |
|---|---:|---:|---:|---:|:---:|
| Shop | 6.0% | 4.0% | 3.0% | 4.5% | A |
| Website | 4.0% | 4.5% | 7.0% | 5.0% | C |
| Social | 3.5% | 4.0% | 4.5% | 7.5% | D |

If we ignore the channel, the best **single** banner is D, with a mean rate of 5.6%; by choosing the right banner **for each channel**, we would reach 6.85%. Simulating Thompson (seed 77, 200 repetitions of 10,000 visitors), the algorithm that is **blind to the context** accumulates a mean regret of 164.5 conversions (compared with the ideal policy per channel), while the algorithm that maintains **one belief per channel** accumulates only 80.1. Knowing whom we are talking to halves the regret.

The full version of contextual bandits replaces the table "one channel = one row" with a **model** (logistic regression, a tree) that predicts the conversion probability from many variables; the best-known methods (LinUCB, Thompson with regression) derive from it. They are not run here.

### 9.2.9 Precautions

Bandits are powerful, and dangerous when we forget their assumptions.

- **Rates change.** A conversion rate varies with the season, promotions, the weather (Volume II, chapter 4). A bandit that has "finished exploring" no longer adapts; we must forget the past (sliding window, forgetting factor) or keep some residual exploration.
- **Results arrive late.** If we only find out after 10 days that an order has been returned, the bandit learns from incomplete signals.
- **We optimize what we measure.** If the reward is the click, the "clickbait" banner will win, even if it disappoints the customer afterwards.
- **Adaptive allocation biases the estimates.** A banner that is rarely shown is often one that **got off to a bad start**: its observed rate is therefore, on average, **underestimated**. In our 200 repetitions of Thompson, the mean estimated rates of banners A, B, C, and D are 3.43%, 4.64%, 5.31%, and 6.92%, against true rates of 4.0, 5.2, 5.8, and 7.0%. The three abandoned banners are all **underestimated**.
- **Randomization becomes an algorithmic choice.** A randomized A/B test gives a clean **causal** comparison (Volume II, chapter 7, section 7.1). The probabilities of a bandit change over time, which complicates inference: we can restore it by recording the display probabilities and weighting by them (Volume II, section 7.2), but it is no longer a simple calculation of means.

| | **A/B test** | **Bandit** |
|---|---|---|
| Objective | **conclude** with confidence | **earn** while learning |
| Allocation | fixed, equal | adaptive |
| Cost of exploration | high and known in advance | low, but variable |
| Quality of inference | excellent | degraded (estimation bias) |
| Use it when | the decision is final and must be justified | the context changes fast and every display counts |

> ✅ **Key takeaways**
> - A **bandit** is the simplest decision problem: no state, an immediate result, and an **explore / exploit** dilemma.
> - **Regret** measures the conversions lost compared with perfect knowledge; a good strategy has a regret that grows slowly (like $\ln T$).
> - **ε-greedy** explores at a constant rate; **UCB** explores where uncertainty is large (watch the constants); **Thompson** draws at random according to its Bayesian beliefs. The last two explore in a **directed** way.
> - **Context** reduces regret when the best choice depends on the visitor; an **A/B test** is still preferable when you need to **conclude**.

> 📒 **Practice.** Workbook, chapter 9: applications 9.2 and 9.3, exercises 9.5 to 9.8.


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

```python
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


## 9.4 From Q-learning to deep learning

This section is for **reading**: it explains what changes when we leave the table behind, without running anything (neither PyTorch nor TensorFlow is installed for this book). The methods described here are those behind the great media successes (video games, Go, robots); they are also the ones that call for the most caution, and we take the opportunity to discuss the precautions to take.

### 9.4.1 When the table explodes

Q-learning stores one value per (state, action) pair. For the stock of a single item, that means 15 values. Now imagine that the owner manages **ten items**, each with a stock of 0 to 20 units: the state is the list of the ten stocks, and there are $21^{10}=16{,}679{,}880{,}978{,}201$ states, that is, nearly **17 trillion**. Add the day of the week (7 values): a number of the order of $10^{14}$. No table fits in memory, and above all **no agent can visit every state**: most situations will never occur twice.


We have to **generalize**: estimate the value of a situation never seen before from similar situations already seen. This is exactly what supervised learning does (chapters 1 and 2). So we replace the table with a **parameterized function** $Q_\theta(s,a)$ (a regression, a tree, a neural network), which we fit so that it respects the Bellman equation.

### 9.4.2 Approximating the value function: the principle of DQN

The idea of **DQN** (*deep Q-network*, Mnih et al., 2015) is to train a neural network $Q_\theta$ with the same target as Q-learning. After a transition $(s,a,r,s')$, we try to reduce the error
$$L(\theta)=\Big(r+\gamma\max_{a'}Q_{\theta^-}(s',a')-Q_\theta(s,a)\Big)^2.$$
Two ingredients make the training workable:

- the **replay buffer**: we store past transitions and train on **mini-batches drawn at random** from this buffer. Without it, successive examples are highly correlated (day $t+1$ looks like day $t$), which violates the "independent examples" assumption of supervised learning (chapter 1);
- the **target network** $\theta^-$: a *frozen* copy of the network, rarely updated, used to compute the target. Without it, the target moves at every step, since it depends on the very parameters we are changing.

```python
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


## Chapter 9 summary

You can now:

- **formulate** a sequential decision problem as a **Markov decision process** (states, actions, transitions, rewards, discount factor), and explain why the Markov property is a modeling choice;
- **prove** the **Bellman equations** (expectation and optimality), compute a few steps of **value iteration** by hand, and justify its convergence with a **contraction** argument;
- read an **optimal policy** from $Q^*$, and compare a learned or computed policy with simple rules using a **simulated mean gain**;
- distinguish the **A/B test**, which serves to **conclude**, from **bandits**, which serve to **earn while learning**, and measure a **regret**; implement **ε-greedy**, **UCB** (and understand why its constants matter), and **Thompson sampling** (linked to the Bayesian inference of Volume II);
- recognize the value of a **context** (contextual bandit) and the **biases** created by adaptive allocation;
- write the update rules of **Q-learning** and **SARSA**, explain the difference between **off-policy** and **on-policy**, and state the **Robbins-Monro** convergence conditions;
- explain why the table is no longer enough, what **DQN** and **policy gradients** change, and why deep reinforcement learning is **fragile**;
- ask the right questions before deploying an agent: **does the reward measure what we want? Who pays the cost of exploration? Is there a simulator?**

Three ideas to take away. **First, acting and learning cannot be separated**: the data depend on the decisions, so evaluation must take place under real decision conditions (the test set kept aside in chapter 1 no longer exists). **Second, exploring has a price**: this is what the regret and the gaps between strategies measure. **Third, the reward is the specification**: the algorithm optimizes what we ask for, to the letter.

> 📒 **Practice.** Workbook, chapter 9: applications 9.1 to 9.6 and exercises 9.1 to 9.12.

This chapter was the last of the supplementary chapters. The **volume project**, in the workbook, brings chapters 1 to 5 together in a complete pipeline on a real dataset, from the baseline model to interpretation.
