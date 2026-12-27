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
