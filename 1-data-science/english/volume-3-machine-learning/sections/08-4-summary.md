## Chapter 8 summary

You can now:

- **place** the two families of methods that respond to the problem of **expensive labels**: **semi-supervised** learning, which makes use of data already available but unlabeled, and **active learning**, which chooses which labels to buy;
- **state** the assumptions that allow unlabeled points to help (smoothness, cluster, low density, manifold), see on an example worked by hand how they move a boundary, and **recognize the cases where they hurt** (overlapping classes, imbalanced labels, heterogeneous features);
- **evaluate honestly** a method with a **learning curve by label budget**: a random and fixed test set, repeated draws, **the same labels** for all the methods, a comparison with the supervised model alone;
- **explain** **self-training** and its confirmation bias, **co-training** and its conditions, and **label propagation** (spreading over a graph, the closed form $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$, the minimization of a criterion of smoothness and fidelity), and compute it **by hand** on six nodes;
- **diagnose** with **homophily** (the share of neighbors with the same label) whether a graph is likely to help: yes on the digits (97%), no on the customers of the shop (80.5% against 75.9% by chance);
- **write** the active learning loop, **compute** the uncertainty criteria (least confidence, **margin**, entropy), the **committee** and the weighting by **density**, and measure which one is best *on your problem* (digits: the margin, 80 labels to reach 0.90 instead of 130);
- **avoid** the traps of active learning: an unrepresentative labeled set and distorted probabilities (0.078 predicted for a true 0.14), a test set that must be drawn at random, the **cold start**;
- **reason in terms of cost**: savings on labels against the cost of recalibration, and the stopping rule "continue as long as the expected gain is worth more than the cost".

Two messages to keep. **Semi-supervised and active learning are not magic wands**: each rests on an assumption about the data, and the only way to know whether it holds is to **measure** at an equal label budget. And **data are not labels**: all the work of this chapter comes down to what you know how to *do* with what you have (the structure) and what you *decide to buy* (the labels).

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.8 and exercises 8.1 to 8.12.

Chapter 9, also optional, changes the scene: instead of learning from labeled examples, an agent learns to **decide** by interacting with an environment. This is reinforcement learning. Multi-armed bandits bring back an idea from this chapter: choosing *what to try* in order to learn as fast as possible.
