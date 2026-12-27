# Chapter 8: ➕ Semi-Supervised and Active Learning

> 🧭 **Additional chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for anyone who runs into a very common practical problem: **plenty of data, but very few labels**.

> "Data comes in floods; labels are paid for drop by drop."

Throughout this volume, we have assumed that each row of the table came with its **answer**: did this customer leave or not, does this image show a 3 or an 8, is this order a fraud. In real life, that answer often has a **price**:

- to know whether a customer has left, you have to **wait** three months, or call them (a few dollars per call);
- to know whether an image shows a given digit, or a given defect on a product, a **human** has to look at it;
- to know whether an order is fraudulent, you need an **investigation**.

The shop has tens of thousands of rows of *raw* data (customers, images, orders) but only a few dozen *labeled* rows. Two families of methods respond to this situation, with two different questions:

| | **Question asked** | **What to remember** |
|---|---|---|
| **Semi-supervised learning** | "Can the **unlabeled** data I already have help me learn better from few labels?" | make use of what you have **for free** |
| **Active learning** | "If I can only pay for $b$ labels, **which ones** should I ask for?" | choose what you **buy** |

> 💡 **Intuition.** Imagine you are learning to recognize mushrooms. An expert is available for one hour. You can (1) *look at thousands of photos without captions* and tell yourself "these two look alike, so they are probably the same species": that is **semi-supervised** learning; or (2) *choose carefully the ten mushrooms you will show the expert*, bringing the ones that make you hesitate the most: that is **active** learning. The two can be combined.

## The path of this chapter

- **8.1 Why, and under which assumptions**: what unlabeled data *can* bring, the four assumptions that make it possible, the cases where it **hurts**, and the only honest evaluation tool of this chapter, the **learning curve by label budget**.
- **8.2 Self-training and label propagation**: two concrete methods, one that labels the easy cases by itself, the other that lets the labels "flow" along a similarity graph.
- **8.3 Active learning**: the loop "train, choose, ask, start again", the selection criteria (uncertainty, margin, entropy, committee, density), the **sampling bias trap**, the **cold start** and a small cost calculation.

> 📒 **Practice.** The workbook for this chapter contains eight guided applications (learning curves, self-training, propagation, co-training, an active loop written by hand, committee, sampling bias, cost calculation) and twelve solved exercises. Each section of the book points to the ones that extend it.

## The data of the chapter

Two datasets will serve from start to finish, **with nothing to download**:

| Dataset | Nature | Size | Role |
|---|---|---|---|
| **Handwritten digits** (`load_digits` from scikit-learn) | **real**: 8 × 8 pixel images of handwritten digits, 10 classes | 1,797 images; we keep 1,347 of them as a **pool** to be labeled and 450 as a **test set** | well-grouped classes: the case where the methods of this chapter shine |
| **Customers of the shop** (`data/customers_ml.csv`, Volume III) | **simulated**: 12,000 customers, churn at 90 days (14%) | 9,000 in the pool, 3,000 in the test set | mixed features (numbers, categories) and overlapping classes: the case where these methods **disappoint** |

The labels of these two datasets are in fact all known: this is what lets us **simulate** a limited label budget (we "hide" almost all the labels, then measure what the methods can do) and check, at the end, whether they guessed right. The customers are harder: features of different natures and overlapping classes, as in real life.

> ⚠️ **A convention to know.** In scikit-learn, an observation **without a label** is marked by the value `-1` in the label vector. Semi-supervised methods receive the *whole* feature table $X$, and a vector $y$ in which only a few entries are filled in.

```python
y_partial = np.full(len(y), -1)              # -1 = "no label"
y_partial[labeled_indices] = y[labeled_indices]
```


## 8.1 Why, and under which assumptions

Before presenting any method, we need to understand **why** unlabeled data could help, under which **conditions**, and how to **check honestly** that it does. This section sets the framework; the next two use it.

### 8.1.1 The problem of expensive labels

Let us take up the notation of this volume. We have two batches of data:

- a small **labeled** set $\mathcal L=\{(x_i,y_i)\}_{i=1}^{n_\ell}$, where the answer $y_i$ is known;
- a large **unlabeled** set $\mathcal U=\{x_j\}_{j=1}^{n_u}$, where only the features $x_j$ are known.

The typical situation is $n_u\gg n_\ell$: a few dozen labeled examples, thousands of others with no answer. There are three ways to deal with it:

| Paradigm | What is used | What is produced |
|---|---|---|
| **Supervised** | only $\mathcal L$ | a model $f$ that predicts $y$ from $x$ |
| **Unsupervised** | only the $x$ | clusters, axes, a structure (chapter 3) |
| **Semi-supervised** | $\mathcal L$ **and** $\mathcal U$ | a model $f$, learned with the help of the structure of $\mathcal U$ |

Two shades of vocabulary are useful for reading the literature:

- learning is **transductive** when the only goal is to label the points of $\mathcal U$ that we *already* have at hand (typically: the 5,000 customers in the database to be qualified);
- it is **inductive** when we want a model $f$ able to predict on **new** points (tomorrow's customers).

> 💡 **The only measure of success.** A semi-supervised method is worth something only if it does better than the **supervised model trained on the same labels** $\mathcal L$. Comparing it with a model that had *more* labels would make no sense: what matters is precisely what is gained **for the same label budget**.

### 8.1.2 What unlabeled data brings

A point $x_j$ without a label tells us nothing, on its own, about its class. So how could it help? Because **all the** $x_j$ **together** tell us about the distribution of the features, $p(x)$: where the data concentrate, where the gaps are, what shape the clusters have. If this structure is **linked** to the class, the information is valuable.

**A tiny example, entirely by hand.** One feature $x$, two classes A and B. Only two customers are labeled:

- customer A is at $x=-1.4$;
- customer B is at $x=+0.6$.

Trained on these two points, a "nearest center" classifier puts its boundary in the middle: $(-1.4+0.6)/2=-0.4$. But six other customers, **without labels**, have been observed:

$$-2.1,\quad -1.8,\quad -1.2,\qquad +1.3,\quad +1.7,\quad +2.0.$$

They **clearly form two bunches**, one to the left and one to the right of an empty gap around $0$. The boundary at $-0.4$ passes closer to the left bunch than to the right one: it is suspicious. Let us correct it in one step:

1. **Provisionally label** each unlabeled point according to the current boundary ($-0.4$): the three on the left are classified as A, the three on the right as B.
2. **Recompute the centers** with all the points: $\bar x_A=\dfrac{-1.4-2.1-1.8-1.2}{4}=-1.625$ and $\bar x_B=\dfrac{0.6+1.3+1.7+2.0}{4}=1.4$.
3. **Recompute the boundary**: $\dfrac{-1.625+1.4}{2}=-0.1125$.

If the two classes are bells of the same width, placed symmetrically on either side of $0$, the true boundary is at $0$. The boundary has moved from $-0.4$ to $-0.11$: **it has come closer to the middle of the gap**, thanks to the six unlabeled points.


> 📐 **The principle behind the example: the mixed likelihood.** Suppose a generative model $p(x,y\mid\theta)=p(y)\,p(x\mid y,\theta)$ (for example, two normal distributions). For a labeled point, the contribution to the log-likelihood is $\log p(x_i,y_i\mid\theta)$. For an **unlabeled** point, we do not see $y_j$; we **sum** over all its possible values:
> $$\ell(\theta)=\sum_{i\in\mathcal L}\log p(x_i,y_i\mid\theta)\;+\;\sum_{j\in\mathcal U}\log\sum_{c}p(y_j=c)\,p(x_j\mid y_j=c,\theta).$$
> The second term is exactly that of a **mixture of distributions** (we met Gaussian mixtures in section 3.3 of this volume). It is maximized with the **EM** algorithm: the **E** step computes, for each unlabeled point, the probability $r_{jc}=P(y_j=c\mid x_j,\theta)$ ("how much does this point belong to class $c$?"); the **M** step re-estimates $\theta$ by counting each point in proportion to these probabilities, the labeled points counting for 1 in their class. The example above is a **hard** version of EM: the probabilities $r_{jc}$ are 0 or 1.
>
> **What to remember**: unlabeled points act only through the term $\log p(x_j\mid\theta)$, that is, through what they say about **the distribution of the $x$**. They can help **only if** this distribution contains information about the boundary between classes.

### 8.1.3 The four assumptions that make it possible

The theory and practice of semi-supervised learning rest on a few **assumptions about the world**, never verifiable with 100% certainty:

| Assumption | In one sentence | What it allows |
|---|---|---|
| **Smoothness** | two points that are **close** in a **dense** region probably have the same label | passing a label on to the neighbors |
| **Cluster** | the points of the **same cluster** share the same class | labeling a whole cluster from a single one of its points |
| **Low density** | the boundary between classes runs through a **sparsely populated** region | moving the boundary toward the gaps (our example by hand) |
| **Manifold** | the data live near a surface of low dimension, and what counts is distance **along that surface** | using a neighborhood graph rather than the distance "as the crow flies" |

Let us see them at work on two sets of 300 points in two dimensions. At the top, two interleaved "moons": the clusters are sharp, the natural boundary runs through the gap. At the bottom, two clouds that **overlap**: there is no gap, and the structure of $p(x)$ says nothing more than the labels do. In both cases, we give only **three labels per class**.


![At the top, two interleaved moons: with three labels per class, a supervised model draws a straight boundary; propagation, which relies on the shape of the clusters, follows the gap between the moons over most of its length. At the bottom, two overlapping clouds: there is no gap to exploit, and propagation brings nothing. The colored points are the six labeled points, the gray points are the others. Each row shows a representative draw (the one whose gain is closest to the mean gain over 20 draws).](figures/ch08-assumptions-moons.png)

Over 20 different draws of the six labels, the mean accuracy on the moons goes from **0.82** (supervised) to **0.90** (propagation): a clear gain, which comes from the fact that the method has *seen* the shape of the two crescents. On the overlapping clouds, it **does not move** (0.59 for the supervised model, 0.57 for propagation, a difference much smaller than the standard deviation from one draw to the next).

> ⚠️ **Same algorithm, two opposite results.** Nothing in the method warned it of what was going to happen. The **structure of the data** decides. Before turning to semi-supervised learning, always ask yourself: *is it plausible that the shape of $p(x)$ says something about the boundary between classes?*

### 8.1.4 When it helps, when it hurts

There is no "free lunch": unlabeled data is not always a good deal. Here are the situations to watch for.

| Situation | Effect | Why |
|---|---|---|
| **The assumption is true** (sharp clusters, manifold) | a **gain**, often large when labels are very rare | the information in $p(x)$ is useful |
| **The assumption is false** (overlapping classes, heterogeneous features) | **no gain**, or even a **loss** | the method "follows" a structure unrelated to the classes |
| **The available labels are imbalanced or not very representative** | the method **amplifies** the flaw | it extends what it thinks it knows to all the neighbors |
| **The unlabeled data comes from elsewhere** (another period, another population) | a **loss** is likely | $p(x)$ is no longer that of the target problem |
| **A model that is wrongly sure of itself** (self-training) | **drift** | it feeds on its own errors (section 8.2.2) |

Here is a numerical example of the third case, on our handwritten digits. We draw 50 labels, but in an **imbalanced** way: each image of a 0 is six times more likely to be drawn than an image of any other digit. On average, 39% of the labels are then "0"s, against the 10% expected.


With these badly distributed labels, the supervised model reaches an accuracy of **0.70**; propagation (which relies on the neighborhood graph) remains robust, at **0.89**; but **self-training** *drops* to **0.65**, below the supervised model: it takes its own prejudices for certainties. We will look at the mechanism in 8.2.2.

> 💡 **Rule of thumb.** If in doubt, start with the **unsupervised** method of your choice (chapter 3): see whether clusters exist and whether they resemble your classes on the small labeled sample. If so, semi-supervised learning has a good chance of helping; if not, go straight to active learning (section 8.3), which does not make this bet.

### 8.1.5 Evaluating at a fixed label budget: the learning curve

The right way to measure the value of a method of this chapter is to draw a **learning curve by label budget**: we vary the number $n_\ell$ of available labels, and for each value we measure quality on a labeled **test set**, kept apart. The protocol is strict:

1. **A fixed test set**, drawn at random, never used to learn or to choose anything (section 1.1). Here: 450 images, **all** labeled.
2. **A pool** in which almost all the labels are "hidden" (here 1,347 images).
3. For each budget $n_\ell$: draw **several** different sets of labels (here 10, with fixed seeds), because a single draw is misleading when $n_\ell$ is small.
4. **The same labels for all the methods**: the comparison is then **paired**, and the difference is due to the method and not to the luck of the draw.
5. Report **the mean and the standard deviation** (or an interval) over the draws, not a single value.
6. **No fine-tuning** on the test set. And be careful: with 10 labels, no serious cross-validation is possible. If you set labels aside to tune a hyperparameter, **they count in the budget**.

Here is the curve of the **supervised model alone** (a logistic regression) on the digits. It is the baseline to beat.


![Accuracy of a logistic regression on the test set of handwritten digits, by number of labeled images (mean and standard deviation over 10 draws; logarithmic scale on the horizontal axis). The curve rises very fast with the first labels, then flattens toward the value obtained with all the labels.](figures/ch08-supervised-curve.png)

Three ways to read this curve:

- **It is very steep at the start.** With 10 labels, accuracy is **0.43**; with 50, **0.78**; with 100, **0.87**. This is the regime where the methods of this chapter have the most to offer.
- **It then flattens.** With 200 labels, **0.93**; with all 1,347, **0.97**. Past a certain budget, additional labels bring little: active learning (8.3) tries to *reach this plateau sooner*.
- **The spread between draws is huge at small budgets**: **± 0.08** with 10 labels, against ± 0.01 with 100. Over our ten draws of 10 labels, accuracy goes from **0.33** to **0.57**: a single draw could make us believe any value in that range. This is why we **repeat** the draws.

> ✅ **Key takeaways.**
> - Semi-supervised learning uses the **unlabeled** points to learn the shape of $p(x)$; active learning chooses **which points to have labeled**.
> - Unlabeled data helps only if $p(x)$ says something about the classes: the **smoothness**, **cluster**, **low density** and **manifold** assumptions. Same method, same budget: a gain on interleaved moons, nothing on overlapping clouds.
> - A method is only worth what it adds to the **supervised model trained on the same labels**. Badly distributed labels can make a method **lose** what it used to gain.
> - The measuring tool is the **learning curve by label budget**: fixed test set, repeated draws, **same labels** for all the methods, mean and standard deviation.

> 📒 **Practice.** Workbook, chapter 8: application 8.1, exercises 8.1 to 8.3.


## 8.2 Self-training and label propagation

Two concrete families of methods make use of unlabeled points. **Self-training** lets the model label by itself the cases it is sure of, then train on them. **Label propagation**, on the other hand, lets the known labels "flow" along a similarity graph. We build both by hand, then measure them on our two datasets, with the learning curves of section 8.1.5.

### 8.2.1 Self-training

The idea is that of the good student who corrects their own work: train a first model on the few labels, have it **predict** the unlabeled points, keep the predictions it is **very sure** of, add them to the training set as if they were true (these are called **pseudo-labels**), and start again.

> 📐 **Self-training algorithm**, with a confidence threshold $\tau\in(0,1)$:
> 1. Train the model $f$ on $\mathcal L$.
> 2. For each $x_j\in\mathcal U$, compute the predicted class $\hat y_j$ and the confidence $p_j=\max_c P(c\mid x_j)$.
> 3. For each $j$ such that $p_j\ge\tau$: add $(x_j,\hat y_j)$ to $\mathcal L$ and remove $x_j$ from $\mathcal U$.
> 4. Go back to step 1 until no point exceeds the threshold (or a maximum number of rounds is reached).

The base model can be **any** classifier able to give probabilities. In scikit-learn, self-training is a wrapper around this model, and all you need to do is pass the whole table with the partial labels (the `-1` convention, introduction of the chapter):


```python
from sklearn.semi_supervised import SelfTrainingClassifier

base = LogisticRegression(max_iter=2000)
auto = SelfTrainingClassifier(base, threshold=0.9).fit(Xp, y_partial)
alone = LogisticRegression(max_iter=2000).fit(Xp[labeled_indices], yp[labeled_indices])
print("self-training:", round(auto.score(Xt, yt), 3), "| supervised alone:", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
self-training: 0.831 | supervised alone: 0.831
```

On this draw of 50 labels, self-training does **exactly as well** as the supervised model alone (0.831 on both sides): it brought nothing. A single draw proves nothing, one way or the other. Let us measure over 10 draws, varying the threshold. For each threshold, we also give **how many** pseudo-labels were added and **what share was correct** (we know it, because we hid the true labels without losing them).


| Threshold $\tau$ | Accuracy on the test set | Pseudo-labels added (mean) | Share of pseudo-labels that are correct |
|---:|---:|---:|---:|
| 0.60 | 0.759 | 1,216 | 0.783 |
| 0.80 | 0.593 | 888 | 0.734 |
| 0.90 | 0.706 | 176 | 0.912 |
| 0.95 | 0.781 | 2 | 1.000 |
| 0.99 | 0.782 | 0 | (none) |

The supervised model alone, with the same 50 labels, reaches **0.782**. No threshold does **better**. The two extremes are instructive:

- at $\tau=0.99$ and $\tau=0.95$, the model is never sure enough of itself: almost no pseudo-label is added, and the result is that of the supervised model alone (**0.78**);
- at $\tau=0.6$ or $0.8$, the model adds **hundreds** of pseudo-labels, of which **about a fifth to a quarter are wrong** (0.78 and 0.73 correct): it learns from its own errors.

The intermediate threshold of 0.90 is the most deceptive: 91% of the 176 pseudo-labels are correct, but the wrong ones are **wrong with confidence**, and the final accuracy still drops to 0.71.

### 8.2.2 Why self-training can fool itself

What we have just seen is not an accident of tuning: it is the **confirmation bias** of the method. Three mechanisms add up.

1. **Confidence is not a probability of being right.** Trained on 50 images, our logistic model starts out rather cautious: on the test set, it announces a confidence of 52% on average, and it is right 78% of the time. But once retrained on hundreds of its own predictions, it becomes **too sure of itself**: with $\tau=0.8$, on the images where the final model announces more than 0.9 (0.97 on average), it is wrong one time in four. A threshold of 0.9 on a badly calibrated probability (section 5.2) is not a threshold of 90% success.
2. **The error becomes data.** A wrong pseudo-label enters the training set with the same weight as a true label. In the next round, the model adapts to it, and becomes *more* sure of itself on neighboring points: the error is **reinforced** instead of being corrected.
3. **The class that is already in the majority spreads.** Let us go back to the imbalanced set of labels of 8.1.4 (39% of "0" among the labels, against 10% in the population) and look at the classes of the pseudo-labels that are added.


On average, **88%** of the pseudo-labels added are "0"s (and 85% of these points really are 0s: the model does not make many mistakes on them), whereas "0"s make up only 10% of the images. The points the model considers safe are, by very far, those of the class it has seen the most: it adds them in bulk to its training set, the initial imbalance **gets worse** (this is the most plausible explanation, which we have not isolated with a dedicated experiment), and accuracy falls to 0.65 (section 8.1.4).

> ⚠️ **When self-training can work.** It has its good cases: when the initial model is already **good** (around 90% accuracy) and the clusters are well separated, adding its easy cases widens the base a little without polluting it. But that is exactly the case where you *least* need semi-supervised learning. With very few labels and a mediocre model, it is at its most dangerous.

Some usual safeguards: a **high** threshold; a **calibrated** probability (section 5.2); adding pseudo-labels **class by class**, in proportion to their expected frequency, rather than with a global threshold; never evaluating yourself on the pseudo-labels; and above all **comparing with the supervised model alone on the same labels**.

### 8.2.3 Co-training

**Co-training** is a variant that limits confirmation bias by having **two** models help each other. We assume that each observation has **two "views"** $x=(x^{(1)},x^{(2)})$, that is, two sets of features, and that:

1. **each view is sufficient** to predict the class (each carries enough information for a decent model);
2. the two views are **independent given the class**.

We train one model per view; each one labels the unlabeled points it is most sure of, and **these pseudo-labels are used to train the other**. The idea is that an error of the first model is, by independence, an "ordinary" case for the second, which can correct it.

The classic example is a web page, described by its **text** and by the **links that point to it**. For the shop, we could imagine describing a customer by their **purchasing behavior** on one side and by their **declared profile** (age, city) on the other, if each were enough to predict an attribute.

The conditions are **demanding** and rarely met. On our handwritten digits, we can try taking as views the **top half** and the **bottom half** of the image: neither half is sufficient on its own, and they are strongly dependent (they describe the same pen stroke). The workbook offers this attempt (application 8.4); it ends in an **instructive failure**, much worse than the supervised model alone. This is the lesson to remember: a method whose assumptions do not hold is not "a little less effective", it can be downright harmful.

### 8.2.4 Propagating labels along a graph

Let us change our point of view. Instead of a model that learns from its own predictions, let us build a **similarity graph** between *all* the points (labeled or not) and let the labels **spread** from neighbor to neighbor, like ink in a network of channels.

**The graph.** Each observation is a **node**. We connect two nodes that are close: for example, each point to its $k$ nearest neighbors. We obtain a matrix of **weights** $W$ ($W_{ij}>0$ if $i$ and $j$ are neighbors, 0 otherwise, $W$ symmetric), the **degrees** $d_i=\sum_jW_{ij}$, and the normalized matrix
$$S=D^{-1/2}\,W\,D^{-1/2},\qquad S_{ij}=\frac{W_{ij}}{\sqrt{d_i\,d_j}}.$$

**The spreading.** Let $Y$ be the label matrix ($n\times c$): row $i$ is the indicator vector of the class if $i$ is labeled, and zero otherwise. We start from $F^{(0)}=Y$ and repeat
$$F^{(t+1)}=\alpha\,S\,F^{(t)}+(1-\alpha)\,Y,\qquad \alpha\in(0,1).$$
In each round, each node receives a weighted sum of its neighbors' scores (the term $\alpha SF$), while keeping a share $(1-\alpha)$ of its original label (which prevents the known labels from being diluted). At the end, each node receives the class with the **highest score**: $\hat y_i=\arg\max_c F_{ic}$. This is the **propagation** algorithm (more precisely, *label spreading*) of Zhou et al.

> 📐 **Why it converges, and to what.** The key point is that the eigenvalues of $S$ lie in $[-1,1]$. Indeed, $S=D^{-1/2}WD^{-1/2}$ is **similar** to $P=D^{-1}W$ (since $S=D^{1/2}PD^{-1/2}$), and $P$ is a **stochastic** matrix (its rows are nonnegative and sum to 1), whose eigenvalues have modulus at most 1. The spectral radius of $\alpha S$ is therefore at most $\alpha<1$. Unrolling the recurrence:
> $$F^{(t)}=(\alpha S)^tY+(1-\alpha)\sum_{s=0}^{t-1}(\alpha S)^sY\ \xrightarrow[t\to\infty]{}\ F^*=(1-\alpha)\,(I-\alpha S)^{-1}\,Y,$$
> because $(\alpha S)^t\to0$ and the Neumann series $\sum_s(\alpha S)^s$ converges to $(I-\alpha S)^{-1}$. **So there is no need to iterate**: solving one linear system is enough.
>
> **What is being minimized.** $F^*$ is the unique minimizer of
> $$J(F)=\tfrac12\sum_{i,j}W_{ij}\Bigl\|\tfrac{F_i}{\sqrt{d_i}}-\tfrac{F_j}{\sqrt{d_j}}\Bigr\|^2+\mu\,\|F-Y\|_F^2,\qquad \mu=\tfrac{1-\alpha}{\alpha}.$$
> The first term is a **smoothness** term: it is small when two close nodes have close scores (this is the smoothness assumption of 8.1.3). The second is a **fidelity** term: it asks us not to stray too far from the known labels. Expanding, the first term equals $\operatorname{tr}\bigl(F^\top(I-S)F\bigr)$, and setting the gradient to zero gives $(I-S)F+\mu(F-Y)=0$, that is, $F=\frac{\mu}{1+\mu}\bigl(I-\frac{1}{1+\mu}S\bigr)^{-1}Y$, which is exactly $F^*$ with $\alpha=1/(1+\mu)$.

**Worked by hand: six nodes.** Two triangles connected by a single edge: nodes $1,2,3$ on one side, $4,5,6$ on the other, and the edge $3$–$4$ in the middle. Node 1 is labeled **A**, node 6 is labeled **B**, the other four are not labeled. The degrees are $d=(2,2,3,3,2,2)$. The normalized weights we need are

$$S_{12}=\frac1{\sqrt{2\cdot2}}=0.5,\qquad S_{13}=S_{23}=\frac1{\sqrt{2\cdot3}}\approx0.408,\qquad S_{34}=\frac1{\sqrt{3\cdot3}}=\tfrac13,$$

and symmetrically on the other side ($S_{56}=0.5$, $S_{45}=S_{46}\approx0.408$). Take $\alpha=0.5$. Let us compute the first round for the column of class A, starting from $F^{(0)}_A=(1,0,0,0,0,0)$:

- node 1: $0.5\cdot(S_{12}\cdot0+S_{13}\cdot0)+0.5\cdot1=0.5$;
- node 2: $0.5\cdot S_{21}\cdot1+0=0.5\cdot0.5=0.25$;
- node 3: $0.5\cdot S_{31}\cdot1=0.5\cdot0.408\approx0.204$;
- nodes 4, 5, 6: no neighbor has an A score yet: $0$.

The A score has moved from node 1 to its two neighbors, **weakened** by the distance. In the second round, it reaches node 4 (through the edge $3$–$4$), still very faintly. The two columns are computed together; letting the process converge (or solving directly for $F^*$), we get:


| Node | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| A score | 0.577 | 0.177 | 0.159 | 0.030 | 0.008 | 0.008 |
| B score | 0.008 | 0.008 | 0.030 | 0.159 | 0.177 | 0.577 |
| **Class** | A | A | A | B | B | B |

![Label propagation on six nodes: two triangles connected by one edge. Only nodes 1 (class A) and 6 (class B) are labeled. The final scores (A and B) are shown next to each node; the intensity of the color follows the highest score.](figures/ch08-graph-propagation.png)

The class given to each node matches the **shape of the graph**: the three nodes of the left triangle receive A, those on the right receive B. Notice that node 3, a direct neighbor of node 4 and therefore exposed to both classes, still leans (0.159 against 0.030) toward its own triangle: the label spread **inside** the clusters much more than **between** them, because there are many links within each triangle and only one in the middle. This is exactly the cluster assumption of 8.1.3.

### 8.2.5 Propagation on handwritten digits

Now for practice. For the digits, the graph connects each image to its **7 nearest neighbors** (Euclidean distance between the 64 pixels). Here is the call, similar to the one for self-training:

```python
from sklearn.semi_supervised import LabelSpreading

prop = LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2).fit(Xp, y_partial)
print("propagation:", round(prop.score(Xt, yt), 3), "| self-training:", round(auto.score(Xt, yt), 3), "| supervised alone:", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
propagation: 0.949 | self-training: 0.831 | supervised alone: 0.831
```

On this same draw of 50 labels, propagation reaches an accuracy of **0.95**, against 0.83 for the supervised model alone and for self-training. A single draw proves nothing: here is the full learning curve, with the **same labels** for the three methods and 10 draws per budget.


![Accuracy on the test set of handwritten digits by number of labels, for the supervised model alone, self-training and label propagation (mean and standard deviation over 10 draws, same labels for the three methods). Propagation clearly dominates at small budgets; self-training does no better than the supervised model.](figures/ch08-semi-curves.png)

| Labels | 10 | 20 | 50 | 100 | 200 |
|---|---:|---:|---:|---:|---:|
| Supervised alone | 0.429 | 0.577 | 0.782 | 0.874 | 0.927 |
| Self-training ($\tau=0.9$) | 0.429 | 0.577 | 0.706 | 0.840 | 0.923 |
| **Propagation** | **0.540** | **0.779** | **0.913** | **0.940** | **0.966** |

Four observations:

- With **20 labels**, propagation gains **20 points** of accuracy over the supervised model (0.78 against 0.58); with 50, **13 points**. This is considerable, and the gain is **largest where the supervised curve is steepest** (8.1.5).
- The gain **shrinks as the budget grows**: with 200 labels, 4 points. When labels are plentiful, the structure of the graph no longer teaches much that is new.
- Propagation does better than the supervised model in **all 10 draws, at each of the five budgets**.
- Self-training **never does better** than the supervised model: it ties at small budgets (the model is almost never sure of itself), then does worse.

**Transductive or inductive?** With 50 labels, the accuracy of propagation on the unlabeled points *of the pool* (the **transductive** use) and on the test set (the **inductive** use, through `predict`) are very close: 0.90 and 0.91 on average, respectively. For a model meant to predict new customers tomorrow, you have to plan **to propagate again** (or to replace propagation with a classifier trained on its labels): the graph exists only on the points it contains.


**The settings matter, above all the number of neighbors.** With 20 labels, here is the accuracy by $k$ (number of neighbors) and $\alpha$:

```text
             α = 0.2  α = 0.9
neighbors k                  
3              0.290    0.309
7              0.779    0.780
15             0.785    0.780
30             0.775    0.754
60             0.739    0.685
```


- **$k=3$ is catastrophic** (0.29). The scikit-learn graph is **directed**: each image looks only at its own $k$ neighbors (and it counts itself among them, so $k=3$ leaves two real neighbors), and a label can reach an image only if one of those neighbors has already been reached. With $k=3$ and 20 labels, **86%** of the unlabeled images receive **no score at all** (13% with $k=7$, 0.5% with $k=15$): the method has nothing left to say. (A **symmetrized** graph, where two images are connected as soon as one is a neighbor of the other, does not suffer from this defect: see application 8.3 of the workbook.)
- **From $k=7$ to $k=30$**, the result is stable and good (between 0.75 and 0.79). This is the zone where the labels reach almost all the images without mixing the classes.
- **At $k=60$**, the neighbors become too distant: links cross the boundaries between digits and accuracy falls (0.74 for $\alpha=0.2$, 0.69 for $\alpha=0.9$).
- The parameter $\alpha$ matters little as long as $k$ is reasonable.

> ⚠️ **The cost.** A graph with a Gaussian kernel on $n$ points is a dense $n\times n$ matrix: for $n=100{,}000$, that is $10^{10}$ numbers, out of reach. The **$k$-nearest-neighbor** kernel (used here) is **sparse** and scales up. As for the choice of $k$, it cannot be tuned by validation on 20 labels: we choose it on principle (a connected graph, $k$ around 7 to 15) and check it with the diagnostic of the next section.

### 8.2.6 When the graph says nothing: the customers of the shop

Propagation shines on the digits. What about the **customers of the shop**, where we want to predict churn at 90 days with very few labels? Same protocol: labels drawn in their proportions (14% churn; at least 2 positives), quality measured by the **area under the ROC curve** (AUC, section 5.1) since the classes are imbalanced.


| Labels | Supervised (AUC, test) | Self-training (AUC, test) | Supervised (AUC, points reached) | **Propagation** (AUC, points reached) | Share of the pool reached |
|---:|---:|---:|---:|---:|---:|
| 30 | 0.719 | 0.718 | 0.705 | **0.510** | 74% |
| 100 | 0.734 | 0.731 | 0.727 | **0.527** | 96% |
| 300 | 0.791 | 0.792 | 0.787 | **0.577** | 100% |

(Propagation is evaluated on the unlabeled customers that the labels have reached, with the supervised model evaluated on these same customers for comparison: its result there is roughly the same as on the test set.)

The verdict is clear: self-training **changes nothing**, and propagation is **barely better than chance** (AUC from 0.51 to 0.58, against 0.5 for a coin toss) where the supervised model reaches 0.71 to 0.79. Why? Because the assumption of 8.1.3 is false here. A simple diagnostic shows it: **to what extent do the neighbors of a point share its label?**


| | Neighbors with the same label | Share expected by chance |
|---|---:|---:|
| **Digits** (7 neighbors) | **96.9%** | 10.0% |
| **Customers** (7 neighbors) | 80.5% | 75.9% |

On the digits, **97%** of the 7 nearest neighbors of an image show the same digit: the graph is almost perfectly "clean". On the customers, only **80.5%**, barely more than the **75.9%** we would get by choosing neighbors at random (since 86% of the customers do not churn). Among the customers who churn, only 27% of their neighbors also churn (for a base rate of 14%): the link exists, but it is weak. The distance between two customers, computed on 49 features (including 34 dummy columns for cities, channels, devices and categories) of very different natures, **does not reflect what makes customers leave**: a threshold on recency, an interaction between support tickets and returns, that is, thresholds and interactions that the trees of chapter 2 can capture, but a distance cannot. The graph connects customers who look alike *on the surface*, not customers who are alike *in their risk*.

> 💡 **A test to run before propagating.** Even with few labels, you can estimate this rate of **homophily**: among the *labeled* points that are neighbors of each other, what share has the same label? Compare it with the share expected by chance. If the two are close, do not count on propagation. Another avenue is to **first** learn a suitable representation (for example a supervised model on the available labels, then a graph built on its outputs), but this is beyond the scope of this chapter.

> ✅ **Key takeaways.**
> - **Self-training** adds the pseudo-labels the model is sure of. With few labels and a mediocre model, it confirms its own errors and **does not beat** the supervised model alone (digits, 50 labels: never better than 0.78).
> - Errors **reinforce themselves** (confirmation bias); a class already in the majority spreads. Safeguards: a high threshold, calibrated probabilities, a systematic comparison with the supervised model on the same labels.
> - **Co-training** requires two sufficient and independent views: a condition rarely met.
> - **Label propagation** spreads the labels over a similarity graph; it has a closed form, $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$, and minimizes smoothness + fidelity. On the digits, **+20 points** with 20 labels; the choice of $k$ is critical (with $k=3$, most images are never reached).
> - It assumes that **neighbors are alike in their class**: on the customers (80.5% of neighbors with the same label against 75.9% by chance), it fails. **Measure homophily before propagating.**

> 📒 **Practice.** Workbook, chapter 8: applications 8.2 to 8.5, exercises 8.4 to 8.6.


## 8.3 Active learning

Semi-supervised learning makes use of what we already have. **Active learning** asks the other question: *since each label has to be paid for, which ones should we buy?* Instead of having examples drawn at random labeled, we let the **model choose** the ones it has the most to learn from.

### 8.3.1 The idea and the loop

Imagine a student preparing for an exam with a teacher who is available for one hour. A passive student listens to what the teacher chooses to say. An **active** student asks questions about what they do not understand yet. In the same time, they learn faster. Active learning applies this idea to a model: it asks for the labels of the points that, it believes, will teach it the most.

There are three settings; we will work in the first, the most common:

| Setting | Principle | Example |
|---|---|---|
| **Pool-based** | we have a large unlabeled set; in each round, we choose from this set what to have labeled | the 9,000 customers whose future behavior is unknown |
| **Stream-based** | the points arrive one by one; we decide on the fly whether or not to ask for their label | transactions going by |
| **Query synthesis** | the model *invents* the point whose label it wants | rarely possible: a human must be able to label a point that does not exist |

> 📐 **The active learning loop** (pool-based, in batches of $b$ points):
> 1. Choose a small **initial set** and have it labeled; train a model $f$.
> 2. For each unlabeled point $x$, compute a **usefulness score** $u(x)$ (we will see several in 8.3.2 to 8.3.4).
> 3. Have the $b$ points with the **highest scores** labeled; add them to the labeled set.
> 4. Retrain $f$. If the budget is not spent, go back to step 2.

The whole art lies in the choice of the score $u$. For the margin strategy (8.3.2), step 2 comes down to a few lines:

```python
P = model.predict_proba(X_free)                     # model probabilities on the unlabeled points
s = np.sort(P, axis=1)
margin = s[:, -1] - s[:, -2]                        # gap between the two most probable classes
to_ask = free[np.argsort(margin)[:10]]              # the 10 points on which the model hesitates the most
```

> ⚠️ **Two precautions from the start.** A model learned on *chosen* points is no longer learned on a representative sample: this has consequences for the measurement of its quality and for its probabilities (8.3.6). And at the beginning, a model that knows almost nothing does not know what would inform it: this is the cold start problem (8.3.7).

### 8.3.2 Measuring uncertainty

The most natural criterion: ask for the points on which the model **hesitates**. For a point $x$, the model gives probabilities $P(c\mid x)$ for each class $c$. There are three ways to measure hesitation:

| Criterion | Formula (large = more uncertain) | Idea |
|---|---|---|
| **Least confidence** | $1-\max_cP(c\mid x)$ | is the best class improbable? |
| **Margin** | $-\bigl(P(c_1\mid x)-P(c_2\mid x)\bigr)$, where $c_1,c_2$ are the two most probable classes | does the model hesitate **between two** classes? |
| **Entropy** | $-\sum_cP(c\mid x)\ln P(c\mid x)$ | are the probabilities **spread out** over all the classes? |

For two classes, the three criteria are **equivalent**: they rank the points in the same order (the most uncertain is the one whose probability is closest to $1/2$). With three classes or more, they can **diverge**. Here are three candidates for labeling, in a problem with three classes:

| Candidate | Probabilities | $1-\max$ | Gap between the two best | Entropy |
|---|---|---:|---:|---:|
| **a** | $(0.50,\ 0.45,\ 0.05)$ | 0.50 | **0.05** | 0.856 |
| **b** | $(0.40,\ 0.30,\ 0.30)$ | **0.60** | 0.10 | **1.089** |
| **c** | $(0.60,\ 0.20,\ 0.20)$ | 0.40 | 0.40 | 0.950 |

(For example, for candidate a: $-\bigl(0.5\ln0.5+0.45\ln0.45+0.05\ln0.05\bigr)=0.347+0.359+0.150=0.856$.) The three criteria give **three different rankings**:

- **least confidence** puts b first (its best class only has 0.40), then a, then c;
- the **margin** puts **a** first (for the model it is almost a coin toss between two classes: 0.50 against 0.45), then b, then c;
- **entropy** puts b first (probabilities very spread out), then c, then a: it judges candidate a *less* uncertain than c, because the third class is almost ruled out.


Which one should you choose? The **margin** aims precisely at the **decision boundary**: a point with two classes tied is exactly a point that would move the boundary if we knew its true class. When there are many classes (10 digits), entropy, on the other hand, can be high simply because small probabilities are scattered over many unlikely classes, even if the model barely hesitates about the best one: part of the label we "buy" is wasted on irrelevant classes. We will compare the criteria in 8.3.5.

### 8.3.3 The committee of models

Another way to spot a useful point: **ask several models for their opinion** and see whether they disagree. This is the **committee** strategy (*query by committee*).

We build a committee of $M$ models (here $M=5$), all trained on the **current labeled set**, but made different: each one is learned on a **resample with replacement** of the labeled set (bootstrap, Volume I, section 3.3.5). Each model **votes** for a class. The **disagreement** is measured by the **vote entropy**: if $v_c$ is the share of the models that vote for class $c$, the score is $-\sum_cv_c\ln v_c$.

For a committee of five models and two classes:

| Split of the votes | Share of the votes | Vote entropy |
|---|---|---:|
| 5 to 0 | $(1,\ 0)$ | 0 |
| 4 to 1 | $(0.8,\ 0.2)$ | 0.500 |
| 3 to 2 | $(0.6,\ 0.4)$ | 0.673 |

Unanimity gives a score of zero; the most even split gives the highest. So we ask for the labels of the cases that **decide between** the models still plausible: since it reduces the number of models compatible with the data, each label is useful.

The committee has an **advantage** over the margin: it measures the uncertainty *of the model* (what it does not know, for lack of data) and not only the uncertainty *of the data* (a point that is intrinsically ambiguous, where no label will reduce the doubt). Its **cost**: $M$ trainings per round instead of one.

### 8.3.4 Density and representativeness

Uncertainty criteria have a known flaw: they can point to **outliers**. A very atypical point, far from all the other data, puzzles the model; but labeling it teaches almost nothing about the common cases, which make up most of what we want to predict.

To limit this risk, we weight uncertainty by **density**: the value of a point is its uncertainty *multiplied* by its mean similarity to the rest of the pool. A point that is both **uncertain** and **typical** is the best candidate:
$$u(x)=\underbrace{H(x)}_{\text{uncertainty}}\times\Bigl(\underbrace{\tfrac1n\sum_{x'}\operatorname{sim}(x,x')}_{\text{density}}\Bigr)^{\beta}.$$
Here, similarity is the cosine of the angle between two vectors, and $\beta=1$. Another family of criteria, which we will not compute, aims to **estimate directly the reduction in error** that each label would bring (*expected error reduction*): very expensive, because it requires retraining the model for each candidate point and each possible label.

> 💡 **Representative or informative?** **Uncertainty** looks for *informative* points (those that would move the boundary); **density** looks for *representative* points (those that resemble the bulk of the data). Neither is enough on its own. In practice we combine them, or alternate: every other round, a few points drawn at random to stay in touch with the real distribution.

### 8.3.5 Comparing the strategies

Let us compare six strategies on the **handwritten digits**, with the protocol of 8.1.5: the same initial set of 10 images drawn at random for all the strategies, 10 different draws, batches of 10 images, up to 150 labels, accuracy measured on the test set of 450 images. The model is logistic regression.


![Accuracy on the test set of handwritten digits by number of labels asked for, for six selection strategies (mean over 10 draws; bands: standard deviation for random drawing and for the margin). The margin clearly dominates; entropy and entropy weighted by density do worse than random drawing.](figures/ch08-active-digits.png)

| Strategy | 30 labels | 60 | 100 | 150 | First budget where mean accuracy reaches 0.90 |
|---|---:|---:|---:|---:|---:|
| Random | 0.673 | 0.815 | 0.890 | 0.919 | 130 |
| Least confidence | 0.607 | 0.808 | 0.901 | 0.938 | 100 |
| **Margin** | **0.744** | **0.886** | **0.928** | **0.950** | **80** |
| Entropy | 0.576 | 0.755 | 0.864 | 0.917 | 140 |
| Committee | 0.655 | 0.833 | 0.898 | 0.931 | 110 |
| Entropy × density | 0.527 | 0.718 | 0.842 | 0.901 | 150 |

What do we read?

- **The margin is the big winner.** With 60 labels, it beats random drawing by **7 points** (0.886 against 0.815), and it does so in **all 10 draws**. It reaches an accuracy of 0.90 with **80 labels**, against **130** for random drawing: **38% fewer labels**. It is also more **consistent**: the standard deviation from one draw to the next with 60 labels is 0.014, against 0.048 for random drawing.
- **Several strategies are worse than random at the start.** With 30 labels, least confidence (0.607), entropy (0.576) and entropy weighted by density (0.527) are **below** random drawing (0.673), and so is the committee, by a little (0.655). Least confidence overtakes random at the checkpoints of 100 and 150 labels (0.901 against 0.890, then 0.938 against 0.919); entropy never overtakes it in this window (0.917 against 0.919 with 150).
- **The committee then settles in between**: a little better than random with 60 labels (0.833 against 0.815), but far from the margin, at the price of five trainings per round.
- **Density does not help here.** Entropy weighted by density is the **worst** of all. Handwritten digits have almost no outliers: the safeguard costs more than it brings. On noisy data, the verdict could be reversed.

> ⚠️ **Why can a reasonable criterion lose to random?** At the start, the model has seen only a few images of a few digits. Its "uncertainties" are those of an ignorant model: entropy over ten classes, for example, is high for *almost* any image that is not close to a known example, that is, for many very different images, without saying which would be the most instructive. This is a plausible explanation, which these experiments do not prove; what is established is the ranking, measured on the same draws. Above all, remember that **you have to measure**: no strategy is guaranteed to beat random.

### 8.3.6 The sampling bias trap

Let us move on to the **customers of the shop**, where we try to predict churn at 90 days. We start with 40 labels (drawn in proportion to the churn rate, with at least 2 churners), in batches of 20 up to 400. The model is a logistic regression; quality is measured by the AUC on a test set of 3,000 customers drawn at random.


![Left: AUC on the test set by number of labels, for four strategies on the customers of the shop (mean of 10 draws). Right: share of churners among the labeled customers; random drawing stays at the true rate of 14%, the active strategies move far away from it.](figures/ch08-active-customers.png)

Two lessons.

**1. Active learning helps, modestly.** With 400 labels, the AUC is **0.845** for least confidence and **0.843** for the committee, against **0.827** for random. To reach an AUC of 0.80, it takes **200** random labels but **140** with either of these active strategies (30% fewer). Density, here again, hardly helps (180 labels, and only 0.821 with 400).

**2. But the labeled set is no longer representative, and neither are its probabilities.** The graph on the right shows it: among the 400 customers labeled by the least confidence strategy, **38%** are churners, whereas the true rate is **14%**. This is to be expected: by asking for the "borderline" customers, we ended up with many intermediate cases. Random drawing stays faithful (14.5%). A concrete consequence for the **predicted probabilities**: the mean churn probability predicted on the test set is **0.078** for the active model, whereas the truth is **0.14**: the model **underestimates** the risk by 44%. The one trained at random gives 0.142. The ordering of the customers (the AUC) is better; the **levels** of probability are wrong.

> ⚠️ **Three rules of hygiene.**
> 1. **The test set must be drawn at random** and must *never* have been used to choose points. Evaluating an active model on actively chosen points would be doubly misleading.
> 2. **You cannot estimate a rate (of churn, of fraud, etc.) on the labeled set.** It was **chosen** to be atypical.
> 3. **If you need reliable probabilities**, you must **recalibrate** them (section 5.2) on a small labeled sample **drawn at random**.

Let us try rule 3: we have **300 more customers labeled, at random**, and we readjust the probabilities of the model with a one-variable logistic regression ("Platt scaling", section 5.2). After recalibration, the mean probability of the active model goes from **0.078 to 0.141** (the true rate is 0.14), and its **Brier score** (the mean squared error of the probabilities, section 5.1) from **0.1040 to 0.0920**. The model trained at random goes from 0.1014 to 0.0959: once recalibrated, the active model is the better of the two. But these 300 labels have a **cost**: we come back to it in 8.3.8.

### 8.3.7 The cold start

There remains the question of the **first batch**. A model without data does not know what it does not know. Two phenomena combine.

**Classes are missing.** On the digits, 10 images drawn at random cover on average only **6.5 digits out of 10**; the model simply cannot predict classes it has never seen, and its initial accuracy is only **0.37**. On the customers, the probability that a draw of 10 customers contains **no churner** is $0.86^{10}\approx0.22$: training would fail one time in five.

**A simple remedy: medoids.** We first cluster the unlabeled data with k-means (Volume II, section 3.3), then, for each cluster, we have the image **closest to its center** labeled (the *medoid*). With 10 clusters on the digits, the 10 medoids cover on average **9.2 digits** and give a starting accuracy of **0.71**, against 0.37 for 10 random labels.


But what follows is more nuanced. If we then continue with the margin strategy, the advantage of the medoids **melts away quickly**:

| Labels | 10 | 30 | 60 | 100 |
|---|---:|---:|---:|---:|
| Margin, random start | 0.374 | 0.744 | 0.886 | 0.928 |
| Margin, medoid start | 0.713 | 0.781 | 0.887 | 0.926 |

With 60 labels, the two starts are **tied**: the active strategy corrects a bad start by itself in a few rounds. The cold start therefore matters mostly when the budget is **very** small, or when a **rare class** is missing (such as the churners) that the strategy is unlikely to discover by itself: we then guarantee its presence by including, for example, a few customers already known to have left.

### 8.3.8 How much does it bring in?

Active learning is not free: it takes a system able to **retrain** and to **serve** questions to annotators who are waiting, and each round is a trip back and forth. To know whether it is worth it, we reason in **dollars**.

**Assumptions for the calculation** (invented for illustration, to be replaced with your real costs): having one digit image labeled costs **\$0.40**; having one customer labeled (by a phone call) costs **\$4**.


| | Labels to reach the goal | Labeling cost |
|---|---:|---:|
| **Digits**, accuracy $\ge0.90$: random drawing | 130 | \$52 |
| **Digits**, accuracy $\ge0.90$: margin | 80 | \$32 |
| **Customers**, AUC $\ge0.80$: random drawing | 200 | \$800 |
| **Customers**, AUC $\ge0.80$: least confidence | 140 | \$560 |

The savings: **\$20** (38%) on the digits, **\$240** (30%) on the customers. But let us look at the trap of 8.3.6: if you need **calibrated probabilities**, the active model requires 300 additional random labels, that is, **\$1,200**, far more than the \$240 saved. The model trained at random is already right on average (a mean probability of 0.142). The conclusion therefore depends on the **use**:

- if you only want to **rank** the customers (call the 10% most at risk), the AUC is enough, and active learning **saves money**;
- if you want to **put a number** on the risk (compute an expected loss in dollars), the cost of recalibration can **cancel out** the gain.

**When should you stop?** The accuracy gain per label decreases: the further you go, the less an additional label brings. On the digits, here is the gain per batch of 10 labels:

| Batch | 60 → 70 | 100 → 110 | 140 → 150 |
|---|---:|---:|---:|
| Random drawing | +2.6 points | +0.7 point | +0.5 point |
| Margin | +1.2 points | +0.6 point | +0.2 point |

(The gain of the margin is smaller in absolute value because it already starts from higher up.) A simple rule: **continue as long as the expected gain is worth more than the cost**. Suppose that one more point of accuracy is worth **\$5** (an assumption): ten labels cost \$4, so we need a gain of **at least 0.8 point** per 10 labels. With the margin, at 60 labels the gain (1.2 points, or \$5.90) exceeds the cost (\$4): we continue; at 100 labels (0.6 point, or \$2.80), it does not: we stop, somewhere around **80 to 100 labels**.

> ✅ **Key takeaways.**
> - **Active learning** has the most useful points labeled: a loop of *train, score, ask, start again*. It aims for the same level with **fewer labels**.
> - **Criteria**: least confidence, **margin** (hesitation between two classes), entropy, **committee** (disagreement between models), weighting by **density** (to avoid outliers). The criteria differ as soon as there are three classes; on the digits, the **margin** clearly wins (80 labels to reach 0.90 instead of 130), while entropy and density do **worse than random**.
> - The labeled set is not a representative sample: a **random** test set, no estimation of rates on the labeled set, **recalibration** on a small random sample (mean probability 0.078 before, 0.141 after).
> - **Cold start**: 10 random labels cover 6.5 classes out of 10; **medoids** (9.2 classes) help mostly at very small budgets.
> - Reason in **dollars**: the savings on labels can be canceled out by the cost of recalibration; stop when the expected gain no longer covers the cost.

> 📒 **Practice.** Workbook, chapter 8: applications 8.6 to 8.8, exercises 8.7 to 8.12.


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
