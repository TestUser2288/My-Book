# Chapter 6: ➕ Anomaly and Fraud Detection

> "Looking for a needle in a haystack, without knowing what the needle looks like."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for readers who want to see how machine learning applies to one particular and very common problem: spotting what is out of the ordinary.

An online shop receives hundreds of orders every day. The vast majority are normal. A few, about one in a hundred, are fraudulent: a stolen card, a hacked account, a throwaway delivery address. Each fraud costs the amount of the order (the shop refunds the victim and loses the goods); each manual check costs time. The owner cannot look at every order; she can examine a few dozen a day. **Which ones?**

This is the problem of **anomaly detection**: ranking the observations from the most suspicious to the least suspicious, so that by looking at the first ones, we find far more frauds than by chance. Three features set it apart from the classification problems of chapter 2:

- **the interesting cases are extremely rare** (fewer than one order in a hundred), which changes the way we judge a model;
- **we do not always know what a fraud looks like**: fraudsters change their methods, and what has never been seen does not appear in any label;
- **mistakes are expensive in both directions**: missing a fraud costs the order, casting the net too wide costs checking time and bothers honest customers.

## The path through this chapter

- **6.1 The problem and its evaluation**: what an anomaly is, why supervised learning is not always enough, and above all how to **measure** a detector when 99% of the cases are normal (accuracy no longer means anything).
- **6.2 Statistical methods, distances, and densities**: the z-score and its robust version, the Mahalanobis distance, the nearest neighbors, and the *Local Outlier Factor* (LOF). The oldest ideas, and often the most solid.
- **6.3 The isolation forest**: isolating a point with random cuts, and the reason why anomalies are isolated quickly.
- **6.4 Autoencoders**: learning to reconstruct normal data, and measuring the reconstruction error. Followed by an **honest comparison** of all the methods of the chapter.
- **Chapter summary** and pointers to the workbook.

> 📒 **Practice.** Each section of this chapter ends with a pointer to chapter 6 of the volume's **workbook** of exercises and applications.

## The data and the protocol

We work on the file `data/transactions.csv`: **60,000 online orders** of the shop, with, for each one, the amount, the hour, the channel, the payment method, and a few behavioral clues.

| Variable | Meaning |
|---|---|
| `amount` | amount of the order, in \$ |
| `hour`, `weekday` | when the order was placed |
| `known_device` | 1 if the device has already been used to order on this account |
| `billing_shipping_distance_km` | distance between the billing address and the delivery address |
| `orders_24h` | number of orders placed by the account in the previous 24 hours |
| `account_age_days` | age of the account, in days |
| `foreign_ip` | 1 if the country of the IP address differs from the billing country |
| `hours_since_last_order` | hours elapsed since the account's last order |
| `items`, `payment_method`, `channel` | size of the order, means of payment, channel |
| `fraud`, `fraud_type` | **the label** (0/1) and the type of fraud (0: none; 1: new account; 2: account takeover) |

The data are **simulated** (fixed seed): the shop and its customers are fictitious, and we know how the frauds were made. The file contains **486 frauds** out of 60,000 orders, or **0.81%**, of two types:

- **type 1, "new account"**: an account created only recently places a large order, often at night, with a delivery address far from the billing address;
- **type 2, "account takeover"**: an old account is hacked; the fraudster orders from an unknown device, from an IP address in another country, in rapid bursts.

Real frauds disguise themselves: none of the clues above is infallible, and many **normal** orders look like frauds (a customer on a trip, a new account buying a gift). This is deliberate.

> 💡 **The protocol of the whole chapter.** We set aside 30% of the orders (18,000, including 146 frauds) as a **test set**, used only to **judge**. The **unsupervised** methods are fitted on the remaining 70% **without ever seeing the label**; so they have no advantage over real life, where the fraud is not known in advance. Among these 42,000 training orders, 10,000 form a **reference sample** (used to fit the neighborhood methods and the autoencoders) and the other 32,000 a **labeled validation set** (246 frauds), used to **choose the settings** (the number of neighbors, the architecture of a network, and so on). Choosing a setting on the test set would make it useless for judging: this is the rigorous evaluation of chapter 1 (sections 1.1 and 1.4). As for the training data, they contain frauds themselves (0.8%): a real unsupervised detector is also trained on "contaminated" data.


## 6.1 The problem and its evaluation

Before looking for *how* to detect anomalies, we have to agree on what we are looking for and on how to know whether we have succeeded. This section is the most important of the chapter: it explains why the reflexes of the previous chapters (accuracy, a simple training/test split) are no longer enough when 99% of the cases are normal.

### 6.1.1 What is an anomaly?

An **anomaly** is an observation that departs so much from what is usual that it seems to come from a different mechanism. There are three kinds, depending on what is strange:

| Type | What is strange | Example in the shop |
|---|---|---|
| **Point anomaly** | the observation, taken alone | an order of \$2,400 when the usual order is \$60 |
| **Contextual anomaly** | the observation *in its context* | an order of \$80 at three in the morning, placed from an account created the day before; the same order at noon, from an old account, is ordinary |
| **Collective anomaly** | a group of observations, each one ordinary | fifteen orders of \$20, within ten minutes, on the same account |

In our data, each row is an order, but several columns summarize its context (the age of the account, the number of orders in the last 24 hours): this is how a contextual or collective anomaly is turned into a *point anomaly in a space of good features*. Choosing these features is, here as elsewhere, half the work (chapter 4).

> ⚠️ **An anomaly is not a fraud.** An anomaly is a **statistical** fact ("it is rare"); a fraud is a **business** fact ("it is dishonest"). A loyal customer who buys a \$900 gift is an anomaly that is not a fraud (false alarm); a careful fraudster who orders \$40 worth of goods from an old hacked account is a fraud that is not an anomaly (missed fraud). An anomaly detector only ever produces **leads**: it is the check that settles the matter.

The figure below shows why the problem is hard. The two types of fraud differ from normal orders on several variables, but **the distributions overlap widely**: no single variable is enough.


![Distribution of the amount, of the distance between the addresses, and of the age of the account (logarithmic scales) for normal orders (gray) and the two types of fraud (orange and violet). The frauds are shifted, but their distributions overlap that of the normal orders.](figures/ch06-fraud-types.png)

### 6.1.2 Why supervised learning is not always enough

If we have labels ("fraud" or "normal"), why not simply train a classifier, as in chapter 2? It works, and we will do it in 6.1.4: when labels are plentiful and representative, it is often the **best** solution. But several obstacles arise, and they explain why a whole field of unsupervised methods exists:

1. **The extreme imbalance.** Out of 60,000 orders, 486 are frauds: about **one in 123**. The model sees very few positive examples, and a classifier that answers "normal" everywhere is hardly ever wrong (6.1.3). Chapter 4 (section 4.3) presents the remedies (weighting, resampling).
2. **The delay of the labels.** A fraud is only *confirmed* when the victim disputes the charge, often **one to three months later**. The labels therefore describe the world of two months ago: the model learns the past.
3. **The adversary adapts.** Fraudsters change their methods as soon as they get caught. A model trained on yesterday's frauds recognizes yesterday's frauds.
4. **The frauds never seen before.** A classifier only recognizes what looks like labeled examples. An anomaly detector flags *everything that is unusual*, including a brand new type of fraud.
5. **The labels are biased.** Only orders that were **examined** or **disputed** receive a label; the frauds that were never discovered appear in the data as "normal" (a selection bias, in the sense of Volume II, section 7.1).

None of these difficulties rules out supervised learning; but they justify having **several tools**, knowing how to compare them, and combining them (6.4.5).

### 6.1.3 Accuracy no longer means anything

Imagine a lazy detector that answers "normal" to every order. On our test set, its **accuracy** (the proportion of correct answers) is high:


The accuracy of the lazy detector is **99.19%**: nothing extraordinary there, it is simply the share of normal orders (1 − 0.0081). Yet it detects **no** fraud at all. A measure that gives 99.19% to a useless detector cannot be used to choose a detector.

A second, subtler pitfall concerns the **probability that an alert is correct**. Suppose we have a rather good detector: it spots **80%** of the frauds (recall) and raises a false alarm on only **1%** of the normal orders (false alarm rate). Out of 100,000 orders with one fraud in 123 orders (0.8%), how many alerts are real frauds? By Bayes' theorem (Volume I, section 2.1.6), with $F$ = "the order is a fraud" and $A$ = "the detector raises an alert":

$$P(F\mid A)=\frac{P(A\mid F)\,P(F)}{P(A\mid F)\,P(F)+P(A\mid \bar F)\,P(\bar F)}=\frac{0.80\times0.008}{0.80\times0.008+0.01\times0.992}=\frac{0.0064}{0.01632}\approx 0.39.$$

**Fewer than four alerts in ten are real frauds**, even though the detector is excellent on paper. The reason is the same as for the medical tests of Volume I: when the event is rare, even a low false alarm rate on the immense normal majority produces many more false alarms than true ones. That is why we must reason in terms of **precision** ("among the alerts, what share is correct?"), and not only in terms of error rates.

> 💡 **Remember this for any rare problem.** Accuracy mostly measures the majority class. We need two complementary questions: *"how many of the frauds do we find?"* (**recall**) and *"among the alerts, how many are real frauds?"* (**precision**).

### 6.1.4 A supervised reference model

Before looking at the unsupervised methods, let us set a point of comparison: a **supervised classifier** trained with the labels of the training set. It is the method of chapter 2 (gradient boosting, section 2.4), with **class weighting** to compensate for the imbalance (section 4.3). The details of such a model are those of chapters 2 and 4; here, all we need is to fit it and score the test set:

```python
from sklearn.ensemble import HistGradientBoostingClassifier

model = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0)
model.fit(X_train, y_train)                           # the labels are used here
scores_gbm = model.predict_proba(X_test)[:, 1]        # estimated probability of fraud
```


On the test set, this reference model reaches an area under the ROC curve of **0.971**: a result that looks almost perfect. We will see that this measure is misleading (6.1.5), because reality is much more modest: at the budget of 180 alerts (1% of the orders), **55%** of the alerts are real frauds and **68%** of the test frauds are found.

### 6.1.5 The right measuring tools

A detector produces a **score** (the higher it is, the more suspicious the order); we raise an alert above a threshold. For each threshold, we count four numbers: the true alerts ($TP$), the false alarms ($FP$), the missed frauds ($FN$), and the normal orders let through ($TN$). Here is an example by hand, with 10,000 orders including 80 frauds, and a detector that raises 100 alerts, 40 of them correct:

| | Fraud | Normal | Total |
|---|---:|---:|---:|
| **Alert** | $TP=40$ | $FP=60$ | 100 |
| **No alert** | $FN=40$ | $TN=9{,}860$ | 9,900 |
| **Total** | 80 | 9,920 | 10,000 |

- **Accuracy**: $(40+9{,}860)/10{,}000=99.0\%$ (worse than that of the lazy detector, 99.2%, although this one is far more useful).
- **Precision**: $TP/(TP+FP)=40/100=40\%$: out of ten alerts, four are correct.
- **Recall**: $TP/(TP+FN)=40/80=50\%$: half of the frauds are found.
- **F1 score** (the harmonic mean of the two): $2\times0.4\times0.5/(0.4+0.5)\approx 0.44$.

Precision and recall move in opposite directions when we shift the threshold: lowering the threshold raises recall (we find more frauds) but lowers precision (we raise more false alarms). The **precision-recall curve** (PR curve) traces this tension for all thresholds, and its area is the **average precision** (AP). The **ROC** curve, seen in chapter 5 (section 5.1), plots recall against the false alarm rate, and its area is the AUC.

> ⚠️ **On imbalanced data, the AUC is too optimistic.** The false alarm rate is computed relative to the 59,500 or so normal orders: even 1,000 false alarms are only about 2% of that total, and the ROC curve stays glued to the upper left corner. Precision, on the other hand, is computed relative to the **alerts**: 1,000 false alarms swamp the few hundred true ones. The PR curve is therefore much harsher, and so more informative. A **random** detector has an AUC of 0.5 but an AP equal to the prevalence (here 0.008): the AP is read against this floor.


![The same supervised detector, seen through the ROC curve (left) and through the precision-recall curve (right). The AUC of 0.971 suggests an almost perfect detector, whereas precision drops as soon as we want to find more than half of the frauds. The orange point is the operating point at the budget of 180 alerts.](figures/ch06-pr-roc.png)

The same detector gets an AUC of **0.971** and an AP of **0.646**. At the budget of 180 alerts, we have only 99 true alerts and 81 false ones: the false alarm rate is just **0.45%** (which looks negligible on the ROC curve), whereas **45% of the alerts are false** (which is what matters to the owner). It is the PR curve that tells the operational truth.

Three measures are used throughout the chapter, with a detector evaluated **at a fixed budget**:

- the **AP** (average precision), which summarizes the whole PR curve;
- the **precision at $k$**: the share of real frauds among the $k$ most suspicious orders, where $k$ is the number of frauds in the test set;
- the **recall at the budget**: the share of the frauds found among the 180 alerts (1% of the orders), broken down by type of fraud.

### 6.1.6 From score to money

The alert budget is a constraint of the owner, not a law of nature. The right number of alerts depends on the **costs**. Let us make simple assumptions:

- an undetected fraud **costs the amount of the order** (refund and lost goods);
- an alert **costs \$4** of checking (whether the order is fraudulent or not, someone has to look at it);
- a detected fraud is blocked: it costs nothing more than its check.

If we raise the $n$ most suspicious alerts, the total cost is the sum of the amounts of the frauds that slip through the net, plus $4n$. We can plot this cost as a function of $n$:


![Total cost (missed frauds plus checks) as a function of the number of alerts examined, with the supervised detector. With no alert at all, the shop loses the full amount of the frauds. The cost goes through a minimum, then climbs again when the checks cost more than the frauds they find.](figures/ch06-cost.png)

With no alert at all, the frauds of the test set cost **\$14,404**. With the 180 alerts of the budget, the cost falls to **\$5,230**; it is lowest at **461 alerts** (about 2.6% of the orders), at **\$4,453**, or **69% less** than without a detector. Beyond that, each additional alert costs more (\$4) than it brings in (the further down the list we go, the less likely the alerts are to be frauds).

Two remarks about this curve. It depends entirely on the **assumptions** (the cost of a check, the cost of a missed fraud): the owner knows them better than the modeler, and we have to ask her. And it tells us where to stop: a threshold is chosen on the **cost**, not on an abstract statistical measure (chapter 5, section 5.1, discusses the choice of a threshold for a classifier).

> ✅ **Key takeaways.**
> - An anomaly is a statistical fact ("it is rare"); a fraud is a business fact. The detector produces ranked **leads**, which we then check.
> - Supervised learning is often the best choice when labels are plentiful; it suffers from the imbalance, the delay of the labels, the adaptation of the fraudsters, and brand new frauds.
> - **Accuracy is useless** (99.19% for a detector that detects nothing). We need **precision** and **recall**, summarized by the PR curve and the **AP**, compared with the floor given by the prevalence.
> - The ROC curve is too optimistic when positive cases are extremely rare.
> - A threshold is chosen by comparing the **costs** (missed fraud versus check).

> 📒 **Practice.** Workbook, chapter 6: application 6.1, exercises 6.1 to 6.4.


## 6.2 Statistical methods, distances, and densities

The oldest methods of anomaly detection rest on a simple idea: **an observation is suspicious if it is far from the others**. The whole art lies in defining "far". This section presents four increasingly refined definitions: the distance **to the median**, the distance that **takes correlations into account** (Mahalanobis), the distance **to the nearest neighbors**, and the distance **relative to the local density** (LOF). These methods never use the label: they learn what a "normal" order is from the features alone.


### 6.2.1 The z-score, and why it sometimes has to be made robust

The **z-score** of a value $x$ measures its distance from the mean in standard deviations: $z=(x-\bar x)/s$. A value whose $|z|$ exceeds 3 is considered abnormal. But the mean and the standard deviation are themselves **sensitive to anomalies**.

Take seven order amounts from the same account: 12, 15, 14, 13, 16, 15, and **480** dollars. The mean is \$80.70 and the standard deviation \$176.10: the anomaly has inflated the two measures that were supposed to spot it. Its z-score is only $(480-80.7)/176.1=\mathbf{2.27}$, **below the usual threshold of 3**: the classical z-score does not see the \$480 order. This is the phenomenon of **masking**: the anomaly hides behind its own influence.

The remedy is to replace the mean with the **median** and the standard deviation with the **median absolute deviation** (MAD):

$$\mathrm{MAD}=\operatorname{median}\bigl(|x_i-\operatorname{median}(x)|\bigr),\qquad z^{\text{rob}}=\frac{x-\operatorname{median}(x)}{1.4826\ \mathrm{MAD}}.$$

On our seven amounts: the median is 15, the absolute deviations from 15 are 3, 0, 1, 2, 1, 0, and 465, sorted 0, 0, 1, 1, 2, 3, 465, with median **1**. The MAD is 1 and the robust z-score of 480 is $465/(1.4826\times1)\approx\mathbf{314}$: the anomaly jumps out. The median and the MAD hardly move when we add an extreme value: they are said to be **robust**.

> 📐 **Where does the constant 1.4826 come from?** It makes the MAD comparable to a standard deviation. For a normal distribution $\mathcal N(\mu,\sigma^2)$, half of the values lie within $a\sigma$ of the median, where $a$ satisfies $P(|Z|\le a)=\tfrac12$, that is, $a=\Phi^{-1}(0.75)\approx 0.6745$. So $\mathrm{MAD}\approx0.6745\,\sigma$ and $\sigma\approx\mathrm{MAD}/0.6745=1.4826\ \mathrm{MAD}$.


**Several variables.** Our orders have ten features. For a continuous or count variable, we compute the z-score of each variable, then add up the absolute values: a fraud that is *moderately* strange on several variables gets a high score, even if no single variable exceeds the threshold. Binary variables (unknown device, foreign IP) have no meaningful z-score; here we use only the six continuous or count variables: amount, distance between the addresses, number of orders in the last 24 hours, age of the account, time since the last order, and number of items (on a logarithmic scale for the amount, the distance, the age of the account, and the time since the last order, because they are very skewed: chapter 4, section 4.1).

> ⚠️ **The zero-MAD pitfall.** If more than half of the values are equal (and therefore equal to the median), the MAD is **zero** and the robust z-score is undefined. This is exactly the case of the number of orders in the last 24 hours: **74%** of the orders have no other order from the same account in the previous 24 hours, so the median is 0 and the MAD is 0. If we ignore this variable (or leave it at zero), the "robust" detector becomes blind to **bursts of orders**, which are precisely the sign of account takeovers. A classical solution, when the MAD is zero, is to use the **mean absolute deviation** from the median multiplied by 1.2533 (the constant that makes it comparable to a standard deviation for a normal distribution: $E|X-\mu|=\sigma\sqrt{2/\pi}$, so $\sigma\approx1.2533\,E|X-\mu|$).


The three variants give **very different** results (average precision AP, and share of the frauds of each type found among the 180 alerts):

| z-score (sum of the deviations) | AP | recall type 1 | recall type 2 |
|---|---:|---:|---:|
| classical | 0.433 | 0.46 | 0.48 |
| robust, MAD only | 0.296 | 0.57 | 0.17 |
| robust, with fallback | 0.331 | 0.22 | 0.60 |

We should not conclude that "robust" is a flaw, but that **choosing the scale amounts to choosing the weight of each variable**. The MAD alone ignores bursts of orders (the variable with zero MAD): it finds type 1 frauds (new account) well but few of type 2 (account takeover). The fallback gives bursts a narrow scale (0.38, against 0.8 to 1.5 for the other variables): the slightest excess of orders weighs heavily, account takeovers stand out, and type 1 frauds fade into the background. The classical z-score, with its wide scales, balances the two. Here the contamination (0.8%) is too low to distort the mean and the standard deviation noticeably, which explains why the classical version does well. Robustness is an **insurance policy**: it costs a little when there is no accident, and it saves you when there is one.

One fundamental flaw remains: the z-score looks at **each variable separately**. An order can have an ordinary amount, an ordinary hour, and an ordinary distance, and still be unusual because of the **combination** (for example, a small amount, at night, from a two-day-old account). The next section takes these relationships into account.

### 6.2.2 The Mahalanobis distance

Consider two correlated variables, for example the amount and the number of items: large orders usually contain more items. A point (large order, few items) is unusual *because it goes against the correlation*, without being extreme on any variable. The Euclidean distance does not see it; the **Mahalanobis distance** does, because it measures the deviation while taking the shape of the cloud into account:

$$d_M^2(x)=(x-\mu)^\top\Sigma^{-1}(x-\mu),$$

where $\mu$ is the vector of means and $\Sigma$ the covariance matrix.

**Worked by hand.** Two standardized variables (mean 0, variance 1) with correlation $\rho=0.9$: $\Sigma=\begin{pmatrix}1&0.9\\0.9&1\end{pmatrix}$, with inverse $\Sigma^{-1}=\dfrac{1}{0.19}\begin{pmatrix}1&-0.9\\-0.9&1\end{pmatrix}$ (the determinant is $1-0.81=0.19$). Let us compare two points at the same Euclidean distance from the origin:

- $x=(2,\,2)$, which follows the correlation: $d_M^2=\dfrac{1}{0.19}\bigl(4-2\times0.9\times4+4\bigr)=\dfrac{0.8}{0.19}\approx\mathbf{4.21}$;
- $x=(2,\,-2)$, which goes against it: $d_M^2=\dfrac{1}{0.19}\bigl(4+2\times0.9\times4+4\bigr)=\dfrac{15.2}{0.19}=\mathbf{80}$.

Both points are at Euclidean distance $\sqrt 8$ from the origin, but one is perfectly ordinary and the other extremely rare. Mahalanobis says that the first is inside the cloud and the second far outside it.

> 📐 **Why this formula, and which threshold?** Write the Cholesky decomposition $\Sigma=LL^\top$ and set $y=L^{-1}(x-\mu)$. If $x\sim\mathcal N(\mu,\Sigma)$, then $y\sim\mathcal N(0,I_p)$: we have "whitened" the variables, which become independent with variance 1. Now $y^\top y=(x-\mu)^\top L^{-\top}L^{-1}(x-\mu)=(x-\mu)^\top\Sigma^{-1}(x-\mu)=d_M^2$. It is therefore a sum of $p$ squares of independent standard normal variables, which follows a **$\chi^2$ distribution with $p$ degrees of freedom**. A point is "to be rejected" at the 99.9% level if $d_M^2$ exceeds the 0.999 quantile of this distribution: 13.8 for $p=2$, 29.6 for $p=10$ (our ten features).

This theory assumes Gaussian data, which is not the case of our orders (some variables are binary, others very skewed). On the test set, **2.3%** of the normal orders exceed the threshold of 29.6, whereas the theory would predict 0.1%. The theoretical threshold is therefore **not calibrated**; we do not use it to decide, but we do use the distance to **rank** (we keep the 180 orders with the largest distance).


**Masking, again.** The mean $\mu$ and the covariance $\Sigma$ are **estimated on the data**, and therefore distorted by the anomalies themselves. When anomalies are numerous or clustered, they inflate $\Sigma$ and their distances shrink. The **minimum covariance determinant** estimator (MCD) computes $\mu$ and $\Sigma$ on the subset of $h\approx90\%$ of the points whose covariance has the smallest determinant: the points that stretch the cloud are left out. The figure shows the effect on a simulated example where 20% of the points form a distant group.


![A simulated example: 800 correlated normal points (gray) and 200 contaminating points (red). The classical ellipse (orange), estimated on all the points, is stretched towards the contaminating points and swallows them; the robust MCD ellipse (blue) hugs the normal points and leaves the contaminating points outside.](figures/ch06-masking.png)

The classical ellipse, stretched by the contaminating points, **swallows them**: **none** of them (0%) exceeds the threshold, against 100% with the robust estimator. On our transactions, however, frauds make up only 0.8% of the data: there is no masking to fear, and the robust estimator does not add much (average precision of 0.410 against 0.382 for the classical version, with a much longer computing time). **Robustness has a cost, which is worth paying only if the contamination justifies it**: the more numerous or clustered the anomalies are in the training data, the more necessary it becomes.


### 6.2.3 The nearest neighbors

The Mahalanobis distance assumes a single cloud with an elliptical shape. Real data often have several groups, curved shapes, empty areas. The idea of the **nearest neighbors** frees itself from any shape: *an order is suspicious if its neighbors are far away*. For each order, we compute the **average distance to its $k$ nearest neighbors** in a reference sample of orders (assumed to be mostly normal); the larger it is, the more isolated the order.

The number of neighbors $k$ is a **setting**. With $k=1$, a single close neighbor is enough to "clear" an order, and the score is noisy; with a very large $k$, we compare the order with the whole mass of orders, and lose the fine detail. We choose it **on the validation set** (never on the test set), among 1, 3, 5, 10, 30, and 100:

```text
   k   validation AP   test AP
   1           0.261     0.303
   3           0.321     0.378
   5           0.350     0.411
  10           0.382     0.444
  30           0.400     0.460
 100           0.399     0.448
k chosen on the validation set: 30
```


The average precision on the validation set goes from 0.261 for $k=1$ to **0.400 for $k=30$**, then levels off (0.399 for $k=100$): we keep $k=30$. The test set ranks the settings in the same way (0.303 for $k=1$, 0.460 for $k=30$), which is reassuring about the choice.

```python
from sklearn.neighbors import NearestNeighbors

neighbors = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[reference])  # 10,000 reference orders, standardized features
distances, _ = neighbors.kneighbors(Z_test)
score_knn = distances.mean(axis=1)                                       # average distance to the k nearest neighbors
```


A few points of method:

- **The features must be on comparable scales** (chapter 4, section 4.1): otherwise, the feature with the largest scale decides the distances on its own. Standardization is the default choice, and we apply it to all the detectors of this chapter so as to compare them on an equal footing. Yet it is not always the best choice: here our features have already been put on a logarithmic scale and have similar spreads, whereas the two binary features (foreign IP, unknown device) have a small standard deviation (0.20 and 0.30, against 0.56 to 1.22 for the others): standardizing **multiplies them by 5 and 3.3** and gives them a much greater weight in the distance. With the raw features, the average precision of the same neighbors rises to **0.511** (against 0.460); by standardizing only the continuous features and leaving the two binary ones as 0/1, we get **0.513**, which confirms the explanation. Application 6.3 of the workbook reproduces these calculations.
- **The computing cost.** Comparing each order with all the others is quadratic; we use a **reference sample** of 10,000 orders, which is enough to describe normal behavior (application 6.3 shows that the average precision goes from 0.37 with 500 reference orders to 0.46 with 2,000, then improves only slowly, up to 0.48 with 20,000). Index structures (trees, approximate neighborhood graphs) speed up the calculation when the dimension is modest.

This very simple method reaches an average precision of **0.460** on the test set, and finds **69%** of the type 2 frauds in the 180 alerts (against 26% of those of type 1). It rests on very few assumptions, and this is one of the reasons why it remains an excellent first try.

### 6.2.4 The local outlier factor (LOF)

One limitation of the distances to the neighbors: they assume that the **density is the same everywhere**. Imagine two groups of customers, one very concentrated (very regular buying habits) and the other very spread out. A point located 1.3 units from the center of the concentrated group is a **real anomaly for that group**, but its distance to its neighbors is *smaller* than that of many ordinary points of the spread-out group. A global distance drowns it.

The **LOF** (*Local Outlier Factor*) compares the density around a point with that of its neighbors. Here are the definitions, for an integer $k$:

1. the **$k$-distance** $d_k(p)$: the distance from $p$ to its $k$-th nearest neighbor; $N_k(p)$ is the set of its $k$ nearest neighbors;
2. the **reachability distance** of $p$ from $o$: $\operatorname{rd}_k(p,o)=\max\{d_k(o),\,d(p,o)\}$ (we never go below the $k$-distance of the neighbor, which smooths out the fluctuations);
3. the **local reachability density**: $\operatorname{lrd}_k(p)=\Bigl(\dfrac{1}{|N_k(p)|}\sum_{o\in N_k(p)}\operatorname{rd}_k(p,o)\Bigr)^{-1}$, the inverse of the average reachability distance;
4. the **outlier factor** $\mathrm{LOF}_k(p)=\dfrac{1}{|N_k(p)|}\sum_{o\in N_k(p)}\dfrac{\operatorname{lrd}_k(o)}{\operatorname{lrd}_k(p)}$: the ratio between the density of the neighbors and that of $p$.

A $\mathrm{LOF}$ close to **1** means that $p$ is as dense as its neighbors; a $\mathrm{LOF}$ **well above 1** means that $p$ is more isolated than its neighbors.

**Worked by hand: six points on a line**, at positions $0,\ 1,\ 3,\ 4.4,\ 6.1,\ 10$, with $k=2$. The table gives, for each point, its two neighbors, its 2-distance, its density, and its LOF (computed row by row with the formulas above, then checked with `scikit-learn`):

```text
position   neighbors (positions)   2-distance   lrd density   LOF
    0.0   [1.0, 3.0]                  3.0        0.4000   1.176
    1.0   [0.0, 3.0]                  2.0        0.4000   1.176
    3.0   [4.4, 1.0]                  2.0        0.5405   0.733
    4.4   [3.0, 6.1]                  1.7        0.3922   1.220
    6.1   [4.4, 3.0]                  3.1        0.4167   1.119
   10.0   [6.1, 4.4]                  5.6        0.2105   1.921
(check: same LOFs as scikit-learn)
```

How to read it: the point at position **10**, isolated at the end of the line, has a LOF of **1.92**; the points in the middle of the group (3, 4.4, and 6.1) have LOFs fairly close to 1 (0.73, 1.22, and 1.12); point 3, which is well surrounded, is even denser than its neighbors (0.73).


![Six points on a line. The area of each disk is proportional to the square of the outlier factor (LOF): the isolated point at 10 has the highest LOF (1.92).](figures/ch06-lof-toy.png)

Now for the advantage of the LOF over the distance to the neighbors, on a simulated example: a concentrated group of 200 points (standard deviation 0.25), a spread-out group of 100 points (standard deviation 1.5), and a point **added 1.3 units** from the center of the concentrated group (orange circle).


![Two groups of different densities. The points are colored by the average distance to the neighbors (left) or by the LOF (right); the darker the color, the higher the score. The point added near the concentrated group (orange circle) is drowned among the points of the spread-out group on the left, and it is the most abnormal on the right.](figures/ch06-lof-densities.png)

According to the distance to the neighbors, the added point only comes in **26th place** out of 301: the points of the spread-out group, naturally further from one another, dominate it (the largest distance in the spread-out group exceeds 4). According to the LOF, it comes **first**, with a LOF of about 5: relative to its neighbors, it is five times less dense.

The LOF also depends on a setting $k$, and much more so than the plain neighbors. We choose it on the validation set, among 10, 30, 100, and 300:

```text
   k   validation AP   test AP
  10           0.114     0.113
  30           0.243     0.306
 100           0.408     0.471
 300           0.433     0.492
k chosen on the validation set: 300
```

The average precision on the validation set goes from **0.114** for $k=10$ to **0.433** for $k=300$: a carelessly tuned LOF is a very poor detector, a well-tuned LOF is one of the best. The reason is that the "local" density estimated with few neighbors is very noisy; with 300 neighbors, it becomes stable. The best $k$ is at the edge of the grid: a wider grid might have done better, which we have not explored.

```python
from sklearn.neighbors import LocalOutlierFactor

lof = LocalOutlierFactor(n_neighbors=k_lof, novelty=True).fit(Z_train[reference])
score_lof = -lof.score_samples(Z_test)               # novelty=True: we score new points
```


On our transactions, the LOF tuned to $k=300$ reaches an average precision of **0.492** on the test set, better than the plain neighbors (0.460); it finds **52%** of the type 1 frauds and **49%** of those of type 2. The LOF spots orders that are isolated *relative to their neighborhood*, which suits frauds that depart locally from the usual habits without being extreme in absolute terms.

### 6.2.5 What these methods see, and what they miss

All the methods of this section are fitted without labels, on the same training set (or on a sample of it). The table summarizes their performance on the test set.

```text
                                  AUC     AP  precision at k  recall type 1  recall type 2
Classical z-score               0.939  0.433           0.452          0.457          0.477
Robust z-score (with fallback)  0.930  0.331           0.342          0.222          0.600
Mahalanobis                     0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)        0.949  0.410           0.404          0.235          0.677
Nearest neighbors (k = 30)      0.959  0.460           0.432          0.259          0.692
LOF (k = 300)                   0.944  0.492           0.493          0.519          0.492
```

Two lessons, which section 6.4.5 will take up again with the methods that follow:

1. **Each method defines "normal" differently**, and therefore finds different frauds. Mahalanobis and the neighbors (with 69%) mostly find type 2 and little of type 1 (from 20 to 26%); the classical z-score balances them (0.46 and 0.48); and the LOF tuned to $k=300$ finds the two types in roughly equal shares (52% and 49%). There is no "best method" in absolute terms.
2. **The tuning matters as much as the method.** The LOF goes from an average precision of 0.11 (with 10 neighbors) to 0.49 (with 300); the plain neighbors vary from 0.30 to 0.46 depending on $k$. No setting is universal, and without labels we cannot know which one is suitable: that is why we keep a **labeled validation set**, even a small one, for tuning, and a test set for judging.

> ✅ **Key takeaways.**
> - The **z-score** judges each variable on its own; the mean and the standard deviation are distorted by the anomalies (**masking**): the median and the **MAD** (constant 1.4826) are robust. Beware of the **zero MAD** (more than half of the values identical).
> - The **Mahalanobis distance** $d_M^2=(x-\mu)^\top\Sigma^{-1}(x-\mu)$ takes correlations into account; under the Gaussian assumption it follows a $\chi^2_p$. The robust version (MCD) is only useful if the contamination is substantial.
> - The **distance to the $k$ nearest neighbors** assumes no shape; it needs features on comparable scales and a $k$ **chosen on a validation set**.
> - The **LOF** compares the density of a point with that of its neighbors: it detects **local** anomalies when densities vary; it is **very sensitive to $k$** (average precision from 0.11 to 0.49 depending on the setting).
> - None of these methods is the best everywhere; each has its favorite frauds.

> 📒 **Practice.** Workbook, chapter 6: applications 6.2 and 6.3, exercises 6.5 to 6.7.


## 6.3 The isolation forest

The methods of the previous section first describe what is **normal** (a center, a covariance, a density), then declare abnormal whatever departs from it. They do unnecessary work: our aim is not to describe normal orders well, but to spot the rare ones that are not normal. The **isolation forest** (Liu, Ting, and Zhou, 2008) tackles the problem the other way round: instead of describing what is normal, it measures **how easily each point can be isolated**.


### 6.3.1 The idea: isolate rather than describe

Here are eight values: seven close to one another (2, 3, 3.5, 4, 4.5, 5, 5.5) and one very far away (30). Let us play a game: we draw a **random cut** between the minimum and the maximum, which splits the values into two groups; we keep the group that contains the value under study, we start again, and we count the number of cuts needed to **leave it alone**.

- For the value 30, the first cut isolates it as soon as it falls between 5.5 and 30: this happens with probability $(30-5.5)/(30-2)=\mathbf{87.5\%}$. **One or two cuts** are enough.
- For the value 4, in the middle of the group, it usually takes **five cuts**: it is surrounded by neighbors that have to be pushed aside one by one.

By repeating this game with 5,000 sequences of random cuts, we get the average number of cuts needed to isolate each value:

```text
value   average cuts to isolate it
  2.0    2.95
  3.0    4.19
  3.5    4.70
  4.0    4.76
  4.5    4.70
  5.0    4.40
  5.5    3.55
 30.0    1.14
probability that 30 is isolated by the 1st cut (simulation): 0.869 ; exact calculation: 0.875
```

The value 30 is isolated in **1.14 cuts** on average, against 4.4 to 4.8 for the central values. **Anomalies are few and different: they are isolated quickly.** That is the whole principle of the method: the average length of the "path" that leads to an observation is a measure of abnormality, without our ever having had to describe what normality is.

> 💡 **Why it works.** Normal points lie in dense regions: it takes many cuts to separate them from their neighbors. An isolated point has empty space around it: almost any cut separates it from the rest.

### 6.3.2 The path length and the anomaly score

This idea extends to several variables: at each step, we choose **a variable at random**, then a **random cut** between the minimum and the maximum of that variable in the current group. We repeat until each point is alone (or until a maximum height is reached). The result is an **isolation tree**; the **path length** $h(x)$ of a point $x$ is the number of cuts that isolate it. A **forest** of many trees, each built on a subsample, gives an average length $E[h(x)]$.

To turn this length into a score that is comparable from one dataset to another, we normalize it. An isolation tree with $n$ points has the same structure as a **binary search tree**, in which the average length of a path is known. It is that of an unsuccessful search, namely

$$c(n)=2H(n-1)-\frac{2(n-1)}{n},\qquad H(i)\approx\ln(i)+0.5772\ \ (\text{Euler's constant}),$$

where $H(i)$ is the $i$-th harmonic number. We then define the **anomaly score**

$$\boxed{\ s(x,n)=2^{-E[h(x)]/c(n)}\ }$$

The score is always between 0 and 1, and reads as follows:

- if $E[h(x)]$ is **very small** (isolated almost immediately), $s\to 1$: strong anomaly;
- if $E[h(x)]=c(n)$ (an average point), $s=2^{-1}=\mathbf{0.5}$: nothing special;
- if $E[h(x)]$ is **large** (deeply buried), $s\to 0$: a very normal point.

```text
n      c(n)
    2   1.000
    8   3.296
   16   4.696
   64   7.472
  256  10.245
 1000  12.970

score for n = 256 (c = 10.24): {'E[h] = 2': 0.873, 'E[h] = 4': 0.763, 'E[h] = 10.2': 0.502, 'E[h] = 20': 0.258}
```

For $n=256$ points, $c(256)\approx10.2$: a point isolated in 2 cuts has a score of 0.87, a point isolated in 4 cuts 0.76, an average point 0.50, and a point that takes 20 cuts to isolate 0.26.

> ⚠️ **An approximation, not an identity.** The normalization $c(n)$ is an *analogy* with search trees (this is the argument of the original paper). Our cuts are drawn uniformly between the minimum and the maximum, and not according to the ranks, which slightly changes the structure of the trees. By directly simulating uniform cuts on samples of $n$ normal values, we find an average depth slightly greater than $c(n)$ (7 to 10% more, for $n=8$, 64, and 256). This does not change the **order** of the scores, which is what we use to rank the alerts; only the balance point at 0.5 is slightly shifted.


### 6.3.3 From the tree to the forest

In practice, the isolation forest builds **$t$ trees** (200 in our trials). Each one is built on a **small subsample** of $\psi$ points drawn at random (256 by default), with a maximum height of $\lceil\log_2\psi\rceil=8$: there is no point in growing the tree deeper, since anomalies are isolated well before that. These choices give it three valuable properties:

- **It computes no distance** and estimates neither a mean nor a covariance: its building cost hardly depends on the size $n$ of the dataset (each tree uses only $\psi$ points), and scoring one point costs $t\log\psi$ operations. It scales to millions of rows.
- **Subsampling protects it from masking and from *swamping***: with few points per tree, anomalies are no longer drowned in dense regions of neighboring normal points, and normal points are no longer mistaken for anomalies because they lie next to them.
- **It is invariant to linear changes of scale** of each variable (the cut is drawn within the range of the variable), but not to nonlinear transformations such as the logarithm: that is why our very skewed variables (amount, distance, account age, time since the last order) are put on a logarithmic scale first (chapter 4, section 4.1).

The choices of $t$ and $\psi$ matter. Here is the average precision (AP) obtained on the test set for different values, averaged over three seeds:

```text
number of trees (psi = 256): {10: 0.216, 50: 0.318, 200: 0.366}
size of the subsample psi (100 trees): {32: 0.287, 64: 0.3, 256: 0.355, 1024: 0.373, 4096: 0.398}
```

With too few trees (10), the score is noisy; beyond 100 trees, we gain little. As for the subsample, here, **the larger, the better** (from 0.29 for $\psi=32$ to 0.40 for $\psi=4096$): the value of 256 recommended by the original paper is a reasonable default, not an optimum. As always, these settings are better decided with a few labels to evaluate them.

### 6.3.4 The contamination parameter and the threshold

The forest produces a **score**, not a decision. To decide, `scikit-learn` offers a `contamination` parameter: the assumed proportion of anomalies in the data. It sets the **threshold** at the corresponding quantile of the training scores. Its default value, `"auto"`, uses a fixed threshold (a score of 0.5) taken from the original paper.


On our data, the default threshold raises an alert on **20.5%** of the orders (3,699 alerts): we find **92.5%** of the frauds, but precision falls to **3.6%**, and the owner would be buried under the checks. By setting `contamination = 0.0081` (the true proportion of frauds), we get 150 alerts, with a precision of **34%** and a recall of **35%**.

This example says something important: **the contamination is not a statistical parameter that the data reveal, it is an operational choice.** In practice we do not know the proportion of frauds; what we do know is the **alert budget** we can handle. That is why we always rank the orders by score and keep the 180 most suspicious (1% of the test set), rather than trusting a theoretical threshold.

### 6.3.5 On our transactions

```python
from sklearn.ensemble import IsolationForest

forest = IsolationForest(n_estimators=200, random_state=0).fit(Z_train)  # no labels
isolation_score = -forest.score_samples(Z_test)                          # score s: higher = more abnormal
```


![Left, the small example with eight values: average number of cuts needed to isolate each one (the value 30, in red, is isolated in about one cut). Right, the distribution of the isolation forest scores on the test set for normal orders (gray) and the two types of fraud; the dashed line marks the threshold that keeps 180 alerts.](figures/ch06-isolation.png)

The isolation forest reaches an average precision of **0.332**: well below the neighbors (0.460) and the LOF (0.492), and a little below Mahalanobis (0.382). Its strength is that it is **fast and needs no delicate tuning**. But as the figure on the right shows, its scores separate **type 2** frauds well (their average score of 0.626 is well above that of normal orders, 0.459) and **type 1** frauds much less well (0.555): 68% of the type 2 frauds are in the 180 alerts, against only 12% of those of type 1.

Why this difference? It is not for lack of extreme values: the check above shows that **78%** of the type 1 frauds have at least one feature more than 3 standard deviations out (against 89% for type 2 and 10% for normal orders), and that on average they are more than 1.5 standard deviations out on 3 features (3.6 for type 2). Both types are therefore quite far from normal, type 2 a little more so. We have **not demonstrated** why this is enough to place type 2 frauds much higher in the ranking of the forest. One hypothesis, which we have not tested, is that the features typical of type 2 (unknown device, foreign IP address, bursts of orders) are rare and take discrete values, so that a single cut is enough to isolate them, whereas those of type 1 (amount, distance) have heavy tails that make many **normal** orders almost as easy to isolate. The only established fact is empirical: on these data, the forest ranks type 2 well and type 1 badly.

> ✅ **Key takeaways.**
> - The isolation forest measures **how easily** a point can be isolated by random cuts: anomalies, being rare and different, are isolated quickly.
> - The score $s=2^{-E[h(x)]/c(n)}$ is 0.5 for an average point and tends to 1 for an anomaly; $c(n)=2H(n-1)-2(n-1)/n$ is an approximate normalization.
> - It is **fast**, with no distance and no distributional assumption, and it scales thanks to subsampling.
> - The **contamination** is an operational choice (the alert budget), not a statistical truth: the default threshold can give thousands of false alarms.
> - Its quality depends on the nature of the anomalies: here it finds type 2 frauds well and type 1 frauds badly.

> 📒 **Practice.** Workbook, chapter 6: application 6.4, exercises 6.8 and 6.9.


## 6.4 Autoencoders, and a comparison of the methods

The isolation forest measures how easy it is to *isolate* a point. An **autoencoder** follows the opposite logic: it learns to *reproduce* its inputs after compressing them, and we call abnormal whatever it fails to reproduce. This section presents the idea, its exact link with PCA, an example with `scikit-learn`, and its pitfalls. It ends with the **honest comparison** of all the methods of the chapter.


### 6.4.1 The idea: compress, then reconstruct

An **autoencoder** is a neural network made of two parts:

- an **encoder** $f$ that turns an order $x\in\mathbb R^p$ into a small summary $z=f(x)\in\mathbb R^q$ with $q<p$ (the **bottleneck**);
- a **decoder** $g$ that reconstructs $\hat x=g(z)$, of the same size as $x$.

It is trained to minimize the **reconstruction error** $\sum_i\lVert x_i-g(f(x_i))\rVert^2$ on data, **without any label**. Since the bottleneck is narrow, the network cannot copy its inputs: it has to retain what is **typical** (the regularities of most orders). A normal order is reconstructed well, with a small error. An order that does not follow these regularities is reconstructed badly: its **reconstruction error** is large, and that is our **anomaly score**.

> 💡 **The portrait artist.** An artist who is shown a face for three seconds remembers the usual features (two eyes, a nose, a mouth) and draws an average face that looks right. If the face has three eyes, the drawing will not reproduce them: the gap between the face and the drawing gives the anomaly away. This only works if the artist's memory is **limited**: with a perfect memory, they would copy the third eye too.

### 6.4.2 PCA is a linear autoencoder

If the encoder and the decoder are **linear**, finding the best matrices amounts to finding the rank-$q$ approximation of the data table that is closest in the least squares sense. The **Eckart-Young theorem** (Volume I, section 1.1.4 on the singular value decomposition) says that this best approximation is the projection onto the first $q$ principal directions: this is exactly **PCA** (Volume II, section 3.1, and in particular 3.1.7 on compression and reconstruction). A linear autoencoder is therefore nothing but a PCA; nonlinear autoencoders generalize it to curved surfaces.

**Worked by hand.** Let us go back to the two standardized variables with correlation $\rho=0.9$ of section 6.2.2. The principal directions are $(1,1)/\sqrt2$ (variance $\lambda_1=1.9$) and $(1,-1)/\sqrt2$ (variance $\lambda_2=0.1$). With a single component ($q=1$), each point is reconstructed by its projection onto $(1,1)/\sqrt2$.

- The point $x=(2,2)$ is **on** this direction: its reconstruction is exact, **error 0**.
- The point $x=(2,-2)$ is **perpendicular** to it: the projection is zero, the reconstruction is the origin, and the squared error is $\lVert x\rVert^2=8$. Its coordinate on the second direction is $y_2=(2+2)/\sqrt2=2.83$, hence $y_2^2=8$.

This is the same verdict as Mahalanobis (section 6.2.2, where the two points had squared distances 4.21 and 80), and the link is exact: $d_M^2=\sum_j y_j^2/\lambda_j$, which for the second point gives $8/0.1=80$. The reconstruction error of PCA keeps only the components that were **left out**, **without dividing them by their variance** ($8$ instead of $80$). The Mahalanobis distance weights them by the inverse of their variance: it is more sensitive to the small directions.

Let us apply this to our transactions, reconstructing them with $k=1$ to $9$ components. The number of components plays the role of the size of the bottleneck; we **choose it on the validation set**, and then look at what the test set gives:


The result is counterintuitive: **the best PCA is the one that keeps a single component**, and the quality collapses after that (on the test set, the average precision goes from 0.39 for one component to 0.14 for two, then to 0.02-0.06 for three or more, against a floor of 0.008). The validation set chooses the same value, one component, even though it explains only **12.8%** of the variance: our ten features are weakly correlated with one another, so there is little linear structure to compress, and the reconstruction error with one component is almost the sum of the squares of the ten standardized features, that is, a distance to the center (close to the classical z-score of section 6.2.1). With few components, the reconstruction error aggregates many directions: it is large as soon as the order departs from the main pattern. With more components, the model becomes able to reconstruct the **directions in which the frauds lie** as well: the anomaly "hides" in the learned subspace. This is the **central pitfall of reconstruction**: *a model that is too rich also reconstructs the anomalies*, so its capacity must be **constrained**.

### 6.4.3 A nonlinear autoencoder with `scikit-learn`

`scikit-learn` has no autoencoder library, but a regression neural network (`MLPRegressor`) trained to predict **its own inputs** is one: hidden layers of decreasing then increasing sizes, with a bottleneck in the middle. The network below has three hidden layers of 6, 3, and 6 neurons (a bottleneck of 3 for 10 features):

```python
from sklearn.neural_network import MLPRegressor

ae = MLPRegressor(hidden_layer_sizes=(6, 3, 6), activation="tanh", max_iter=100, random_state=0)
ae.fit(Z_train[reference], Z_train[reference])                     # learn to reconstruct its own inputs
error = ((ae.predict(Z_test) - Z_test) ** 2).sum(axis=1)           # reconstruction error = anomaly score
```

Three choices of method deserve attention:

- **The training data are contaminated.** The network is trained on orders that contain about 0.8% of frauds. As long as they are rare, it treats them as noise and does not learn them; if they were numerous, it would learn to reconstruct them.
- **The features must be standardized**, otherwise the features with the largest scale dominate the reconstruction error.
- **The architecture is a setting that must not be tried out on the test set.** It is very tempting to try several sizes, look at which one gives the best average precision on the test set, and present it as the result. This is exactly the methodological mistake that chapter 1 condemns (section 1.4): the test set would have been used to choose, so it would no longer measure anything. We therefore use the **validation set** defined above.

We compare five architectures, each trained with **four random seeds** (the result of a network depends on its initialization), on the reference sample. For each seed, the reconstruction error is scaled with the mean and the standard deviation of the error **on the validation set** (no information from the test set), then the four scores are averaged: this is a small **committee** of networks.


![Left: average precision of PCA by number of components kept, on the validation set (orange, dashed) and the test set (blue). Right: average precision of five autoencoder architectures: the small gray points are the four individual seeds (test set), the blue diamond is the committee of four networks (test), and the empty orange diamond is the same committee on the validation set.](figures/ch06-autoencoder.png)

What the figure on the right shows is instructive and **cannot be summed up in a simple rule**:

- **The seeds matter.** For the architecture (6, 3, 6), the average precision of the four networks ranges from **0.24 to 0.49**: the same model, trained four times, gives detectors of very different quality. A single autoencoder is a lottery.
- **The committee stabilizes.** For all five architectures, averaging the four scores gives a better result than the four networks do on average; for (6, 3, 6), it even beats **each** of the four networks: **0.53 on the test set**.
- **Capacity is not monotonic.** The architecture (6, 3, 6) (committee at 0.53) does better than (5,) and (16, 8, 16) (committees at 0.14 and 0.15), but larger is not better (the network (64, 32, 64) gives 0.37), and neither is smaller ((2,) gives 0.32). We have **no simple explanation** for this lack of monotonicity. One natural hypothesis, that training was too short (100 iterations), is **ruled out**: when the two worst architectures are allowed 400 iterations, the average precision does not change (workbook, application 6.5). Networks converge to different solutions depending on their initialization and their size, and a network is not good or bad *on principle*.
- **The validation set points to the right architecture.** The one it chooses, (6, 3, 6), is also the best on the test set: we can therefore report its result as an honest estimate (no information from the test set was used to choose).

This last point still calls for a caveat: **a labeled validation set** (here 246 frauds) is needed to choose. An unsupervised detector does not need labels to *work*, but it needs them to *be tuned*. A few hundred confirmed examples are enough, and the owner has them after a few months.

> ⚠️ **The pitfalls of the autoencoder.**
> - *A bottleneck that is too wide*: the network copies everything, including the anomalies (small error everywhere).
> - *Training data that are too contaminated*: the network learns to reconstruct the frauds.
> - *Instability from one seed to another*: always **average several networks**.
> - *A score that adds up errors of features of different scales or kinds* (continuous, binary): rare binary features weigh heavily when they take their rare value. Standardizing does not solve everything.

### 6.4.4 The PyTorch version

In practice, autoencoders are usually written with a deep learning library, which allows richer architectures (convolutions for images, recurrent layers for sequences), batch training on a graphics card, and fine control of the optimization (early stopping, regularization). Here is the PyTorch equivalent of the previous network. **This code is not run in this book**: PyTorch is not installed in the environment that produced the outputs.

```python
import torch
from torch import nn

autoencoder = nn.Sequential(
    nn.Linear(10, 6), nn.Tanh(), nn.Linear(6, 3), nn.Tanh(),     # encoder: 10 -> 3
    nn.Linear(3, 6), nn.Tanh(), nn.Linear(6, 10))                 # decoder: 3 -> 10
optimizer = torch.optim.Adam(autoencoder.parameters(), lr=1e-3)
X_train_t = torch.tensor(Z_train[reference], dtype=torch.float32)
for epoch in range(100):
    optimizer.zero_grad()
    loss = ((autoencoder(X_train_t) - X_train_t) ** 2).sum(dim=1).mean()   # reconstruction error
    loss.backward(); optimizer.step()
```

> *Not run.* The figures quoted in this section come exclusively from `MLPRegressor`; the PyTorch code above is given as an illustration.

### 6.4.5 Comparing the methods honestly

We now have all the methods. So as not to fool ourselves, let us recall the protocol: all the unsupervised methods were fitted **without labels** on the training set; their settings were **chosen on the validation set** (number of neighbors, number of neighbors of the LOF, number of components of the PCA, architecture of the autoencoder) or **fixed in advance** with no tuning (z-scores, Mahalanobis, 200 trees for the isolation forest); the test set was only used to judge them. The last row is a **combination** fixed in advance, with no tuning at all: we rank the orders with each of the three detectors from different families (neighbors, isolation forest, autoencoder) and take the **mean of the ranks**.


```text
                                  AUC     AP  precision at k  recall type 1  recall type 2
Gradient boosting (supervised)  0.971  0.646           0.616          0.716          0.631
Classical z-score               0.939  0.433           0.452          0.457          0.477
Mahalanobis                     0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)        0.949  0.410           0.404          0.235          0.677
Nearest neighbors (k = 30)      0.959  0.460           0.432          0.259          0.692
LOF (k = 300)                   0.944  0.492           0.493          0.519          0.492
Isolation forest                0.937  0.332           0.342          0.123          0.677
PCA (reconstruction error)      0.946  0.391           0.363          0.198          0.615
Autoencoder (committee of 4)    0.962  0.526           0.514          0.519          0.677
Mean rank (3 families)          0.958  0.438           0.404          0.259          0.662
```


![Left: average precision of each method (the dotted line is the floor of a random score). Right: for each method, the share of the type 1 frauds (orange circles) and type 2 frauds (violet squares) found among the 180 alerts of the budget.](figures/ch06-comparison.png)

What can we read in this table?

1. **Supervised learning wins when we have labels**: average precision of 0.65, against 0.53 for the best unsupervised detector (the committee of autoencoders) and 0.49 for the tuned LOF. The gap is the price of not knowing the fraud: it is modest, and the supervised detector will struggle with a brand new fraud.
2. **The unsupervised methods do far better than chance** (floor at 0.008): an average precision of 0.33 to 0.53 is 41 to 65 times better.
3. **They do not find the same frauds.** Mahalanobis, the neighbors, the isolation forest, and PCA mostly find type 2 (from 0.62 to 0.69, against 0.12 to 0.26 for type 1); the classical z-score balances them (0.46 and 0.48); the **two best unsupervised detectors, the committee of autoencoders (0.52 and 0.68) and the tuned LOF (0.52 and 0.49), find both types well**.
4. **The best detectors are also the most delicate to tune.** The LOF is at 0.11 with 10 neighbors and 0.49 with 300; the architecture (5,) gives 0.14 and (6, 3, 6) gives 0.53. The simple methods (the classical z-score at 0.43, the neighbors at 0.46) are much less sensitive to their settings. Sophistication can pay off, but **only if you have a validation set for tuning**, and it is better to **try the simple methods first**.
5. **A combination is not magic.** The mean rank of three families (neighbors, isolation forest, autoencoder) reaches an average precision of 0.44: **less** than its best member (the committee of autoencoders, 0.53). The other two members, which find type 1 badly, pull the average ranking down. A combination helps when its members are of comparable quality and truly complementary; it does not replace measurement.

> ⚠️ **The limits of this comparison.** (i) The data are **simulated**: the frauds were made in a certain way, and the rankings could change on real frauds. (ii) There is a single test set, with 146 frauds: differences of a few hundredths are not significant (another seed for the split would change some ranks). (iii) The detectors are compared only at the **same alert budget** and with a simple cost structure. (iv) None is evaluated on a drift over time, which is the real challenge of real fraud.

In practice, what to take away from this chapter is an approach more than a method:

- **start simple** (distance to the neighbors or Mahalanobis, plus a supervised reference model if you have labels);
- **evaluate under imbalance** with the AP, the recall at the budget, and the cost, never with accuracy;
- **do not tune on the test set**: keep a labeled validation set, even a small one;
- **test combinations** of families of detectors, without assuming that they help (see above), and use their scores as input features of a supervised model when labels exist;
- **monitor over time**: fraud evolves, and so does the quality of the detector (a regular check on the confirmed alerts will show it);
- remember that a detector only produces **leads**: the last word belongs to a human check, whose time is the real budget.

> ✅ **Key takeaways.**
> - An **autoencoder** learns to reconstruct normal data through a narrow bottleneck; the **reconstruction error** is the anomaly score. When it is linear, it is **equivalent to PCA**.
> - A model that is too rich also reconstructs the anomalies: the **capacity must be constrained** (few components, narrow bottleneck), and the right setting is **chosen on a validation set**, never on the test set.
> - A single network is unstable from one seed to another: we **average a committee**.
> - Each method finds different frauds; supervised learning is the best when labels exist; a naive **combination** does not necessarily beat its best member.
> - Comparisons on a simulated dataset and a single test set are **indications**, not laws.

> 📒 **Practice.** Workbook, chapter 6: applications 6.5 and 6.6, exercises 6.10 to 6.12.


## Chapter 6 summary

You can now:

- **distinguish** point, contextual, and collective anomalies, and **not confuse** an anomaly (a statistical fact) with a fraud (a business fact);
- **explain** why supervised learning is rarely enough (extreme imbalance, delayed labels, an adversary who adapts, brand new frauds, biased labels) and when it remains the best choice;
- **evaluate a detector under extreme imbalance**: accuracy is misleading (99.19% for a useless detector), Bayes' theorem explains why precision is low, the **precision-recall curve** and the **AP** replace the ROC curve, and the **alert budget** and the **cost** set the threshold;
- **use the z-score** and its **robust** version (median, MAD with its constant 1.4826, zero-MAD pitfall), the **Mahalanobis distance** ($\chi^2$ distribution, masking, MCD), the **distance to the nearest neighbors**, and the **LOF** (local density);
- **understand the isolation forest**: path length, score $s=2^{-E[h]/c(n)}$, subsampling, and why the contamination is an operational choice;
- **build an autoencoder** with `scikit-learn`, knowing that **it is equivalent to PCA when it is linear**, that its capacity must be constrained, that a single network is unstable, and that a committee of networks stabilizes it;
- **compare** several detectors **honestly**: a labeled validation set for tuning, the test set only for judging, and a healthy distrust of naive combinations, which do not necessarily beat their best member.

The common thread of the chapter is the same as that of the volume: **rigorous evaluation matters more than a sophisticated model**. The distances and densities of section 6.2 are old ideas that compete with recent methods; the autoencoder, the most modern one, came out ahead only because we tuned it on a validation set and averaged it over several seeds. On a problem where mistakes cost money, the right question is never "what is the best algorithm?", but "*how much money do we save for a given checking budget, and how do we know it without fooling ourselves?*".

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.12.

Chapter 7 (also supplementary) changes the problem: instead of flagging what is strange, the task is to **recommend** to each customer the products they will like, based on the purchases of all customers.
