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

```python hide
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
style.setup()
RNG_INFO = "the seeds are stated in each computation block"
```
