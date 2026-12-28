## 4.6 ➕ Anti-money laundering and fraud analytics

> 🧭 **Optional section.** Banks and insurers are required to **detect suspicious transactions** and report them. This is one of the areas where the modeler works most with rules written by experts, and where errors cost in both directions: a criminal who gets through, or hundreds of honest customers examined for nothing. On **simulated** transactions, we build detection by rules, by graphs, by anomalies, and then supervised, and we measure one thing above all: **how many human alerts each method costs**. The suspicious schemes in our data are programmed, hence clear-cut: the performance we measure is **much better than in reality**.

### 4.6.1 Money laundering, and what is expected of a bank

To **launder** money is to pass off as legitimate funds that come from an illegal activity. Three stages are classically described:

1. **placement**: bringing cash into the financial system (cash deposits split into small amounts);
2. **layering**: multiplying transactions to blur the origin (chains of transfers, circular transfers, shell companies);
3. **integration**: putting the funds back into the legal economy (purchases, investments).

The international framework, developed in particular by an intergovernmental body that serves as the reference, rests on a **risk-based approach**: the institution must identify its risks (customers, countries, products, channels), apply proportionate **due diligence** (knowing the customer, with enhanced due diligence for politically exposed persons and high-risk countries), **monitor** transactions, and **report** to the financial intelligence unit those it finds **suspicious** (a suspicious activity report), without telling the customer. Some countries also require every cash transaction above a threshold to be reported; we will take **\$10,000** as an illustrative threshold. The cornerstone of this framework is that **we do not judge an isolated transaction: we judge behavior over time**.

Our data set contains 110,223 transactions on 3,000 accounts over the year 2024. Among these accounts, **57** (1.9%) follow a programmed suspicious scheme:

| Scheme | Accounts | What we observe |
|----------------|------|----------------------------------------|
| **Structuring** (*smurfing*, placement) | 15 | 8 to 15 cash deposits of \$9,000 to \$9,900, within two weeks, just under the threshold |
| **Transit** (layering) | 15 | 10 to 19 small incoming transfers in three days, then an outflow of about 95% to a high-risk country |
| **Circular transfers** (layering) | 12 | groups of 4 accounts that send each other almost identical amounts in a loop (\$4,000 to \$8,000) |
| **To a high-risk country** | 15 | 6 to 13 transfers of \$2,000 to \$9,000 to two countries designated as high-risk |

Added to these are **40 legitimate businesses** that deposit a lot of cash, between \$5,000 and \$9,990 per deposit, sixty times a year: these are the **hard false positives**, as in real life, because a shopkeeper differs from a structurer only by the **rhythm** and the **concentration** of the deposits, not by their amount.

```python hide
import warnings
warnings.filterwarnings("ignore")
import networkx as nx
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
import lightgbm as lgb

tx = load("aml_transactions.csv")
accounts = load("aml_accounts.csv")
truth = load("aml_truth.csv")
print("transactions:", len(tx), "| accounts:", len(accounts), "| suspicious accounts:", int(truth["suspicious"].sum()))
print(truth["scheme"].value_counts().to_dict())
```
<!--output-->
```text
transactions: 110223 | accounts: 3000 | suspicious accounts: 57
{'none': 2943, 'transit': 15, 'structuring': 15, 'to_risk_country': 15, 'circular': 12}
```

### 4.6.2 Features per account

A monitoring rule does not read a transaction: it reads the **profile of an account** over a period. The first step is therefore to go from 110,000 rows of transactions to 3,000 rows of accounts, with the measures that translate the schemes we fear: the number of cash deposits just under the threshold (between 90% and 100% of \$10,000) and their **concentration in 14 days**, the largest number of incoming transfers in 3 days, the outflows to high-risk countries and their share of the inflows.

```python
F = account_features(tx, accounts).merge(truth, on="account_id")        # one row per account
```

Choosing the features is already an act of modeling: it is where we **encode what we know** about the typologies. A feature without a time window (the yearly number of deposits under the threshold) and the same feature with a window (the maximum over 14 sliding days) do not say the same thing, as we are about to see.

### 4.6.3 Rules: fast, readable... and short-sighted

Threshold rules are written in the language of the business. Here are four of them, with a measure of their effectiveness: the number of **alerts** they raise, the **precision** (share of alerts that are true cases), and the **recall** (share of the 57 true cases that they find).

```python
r_naive   = F["n_deposits_below"] >= 5                              # 5 deposits under the threshold in the year
r_window  = F["max_deposits_below_14d"] >= 5                        # 5 deposits under the threshold in 14 days
r_transit = (F["max_transfers_in_3d"] >= 8) & (F["risk_outflow_share"] >= 0.5)
r_country = F["n_out_risk_country"] >= 4                            # at least 4 outflows to high-risk countries
```

```python hide-code
def evaluate(flag, name):
    true = F["suspicious"] == 1
    tp = int((flag & true).sum())
    fp = int((flag & ~true).sum())
    return {"rule": name, "alerts": tp + fp, "true cases": tp, "false positives": fp,
            "precision": round(tp / max(tp + fp, 1), 2), "recall": round(tp / int(true.sum()), 2)}

union3 = r_window | r_transit | r_country
tab_rules = pd.DataFrame([evaluate(r_naive, "deposits below, year"), evaluate(r_window, "deposits below, 14 days"),
                          evaluate(r_transit, "burst + high-risk outflow"), evaluate(r_country, "outflows to risk countries"),
                          evaluate(union3, "union of the last three")])
print(tab_rules.to_string(index=False))
```
<!--output-->
```text
                      rule  alerts  true cases  false positives  precision  recall
      deposits below, year      54          16               38        0.3    0.28
   deposits below, 14 days      15          15                0        1.0    0.26
 burst + high-risk outflow      12          12                0        1.0    0.21
outflows to risk countries      15          15                0        1.0    0.26
   union of the last three      42          42                0        1.0    0.74
```

The result is instructive. **The rule without a window** (five deposits under the threshold in the year) raises **54 alerts for 16 true cases**: it takes the 38 others for structurers, legitimate shopkeepers included, a precision of 30%. **The same rule with a 14-day window** raises 15 alerts for 15 true cases: the shopkeepers deposit often, but **not in bursts**. A simple change of window takes the load from 38 false positives to zero. The three rules other than the first all have, in our simulated data, perfect precision; the transit rule is stricter than the others (it also requires an outflow to a high-risk country) and **misses 3 of the 15 transit accounts**. The union of the three rules, each aimed at one typology, finds **42 of the 57 cases** (a recall of 74%) with no false positive.

Fifteen cases are missing: the 12 circular-transfer accounts, which **no threshold rule on a single account** can see, since each account taken alone makes ordinary-looking transfers, and the 3 transit accounts left out by the strict rule. **A rule finds only what its author imagined**; its recall, on the schemes we do not know how to describe, is zero.

> ⚠️ **Pitfall: perfect precision is an artifact of the simulation.** In real data, no rule reaches 100% precision: the schemes programmed here are as clear-cut as possible, and the simulated legitimate businesses show **little variety** of behavior. Remember the **relative lesson** (window, typology, missed schemes), not the absolute values.

### 4.6.4 Graphs: seeing the relationships

A circular transfer is a **relationship between accounts**, not a property of one account. We see it by building a **directed graph**: one node per account, one edge from A to B for each transfer from A to B. Circular transfers form **short cycles**. A classic trap: with about 17,700 transfers between 3,000 accounts, the full graph contains **so many paths** that there is almost always some cycle (a dense random graph has a large strongly connected component); looking for cycles in the whole graph points to nobody. We have to **restrict** it: keep only the transfers of at least \$2,000 and look for cycles of length at most 4.

```python
large = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0) & (tx["amount"] >= 2000)]
G = nx.DiGraph(); G.add_edges_from(zip(large["account_id"], large["counterparty"]))
cycles = list(nx.simple_cycles(G, length_bound=4))
```

```python hide-code
cycle_accounts = set(c for cyc in cycles for c in cyc)
rings = set(truth.loc[truth["scheme"] == "circular", "account_id"])
print("transfers kept (>= $2,000):", G.number_of_edges(), "| cycles of length <= 4:", len(cycles), "| accounts involved:", len(cycle_accounts))
print("accounts of true rings found:", len(cycle_accounts & rings), "out of", len(rings), "| false positives:", len(cycle_accounts - rings))
```
<!--output-->
```text
transfers kept (>= $2,000): 226 | cycles of length <= 4: 3 | accounts involved: 12
accounts of true rings found: 12 out of 12 | false positives: 0
```

The three cycles found bring together **12 accounts, exactly the 12 of the programmed circular transfers**, with no false positive. In real life, cycles also appear by chance (a rent refunded, a repayment between friends), and the amounts are not so close; we would refine with a criterion of **similar amounts** and **closeness in time**, and we would also examine the accounts **next to** the cycles. The principle remains: **network features** (belonging to a cycle, number of distinct counterparties, centrality) enrich the features per account.

![The three cycles of four accounts that were detected. Each arrow is a transfer of \$2,000 or more, whose amount is almost the same from one link to the next: the sign of a programmed circular transfer.](figures/ch04-aml-rings.png)

```python hide
fig, ax = plt.subplots(figsize=(7.4, 2.8))
ax.set_xlim(0, 3); ax.set_ylim(0, 1); ax.axis("off")
for i, cyc in enumerate(cycles[:3]):
    cx, cy, rr = 0.5 + i, 0.5, 0.33
    pos = {c: (cx + rr * np.cos(np.pi / 2 - 2 * np.pi * k / len(cyc)), cy + rr * np.sin(np.pi / 2 - 2 * np.pi * k / len(cyc))) for k, c in enumerate(cyc)}
    for a_, b_ in zip(cyc, cyc[1:] + cyc[:1]):
        if G.has_edge(a_, b_):
            ax.annotate("", xy=pos[b_], xytext=pos[a_], arrowprops=dict(arrowstyle="-|>", color=style.RED, lw=1.4, shrinkA=14, shrinkB=14))
    for c, (x, y) in pos.items():
        ax.plot(x, y, "o", color=style.BLUE, ms=26)
        ax.text(x, y, str(c), color="white", ha="center", va="center", fontsize=7)
fig.savefig("figures/ch04-aml-rings.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

### 4.6.5 Detecting the unknown: anomalies

For schemes we have not described, we can look for **unusual** accounts. An **isolation forest** (Volume III, section 6.3) isolates rare observations with random splits; we give it the same features per account, on a log scale, without telling it who is suspicious.

```python hide-code
cols = ["n_tx", "total_amount", "n_deposits_below", "max_deposits_below_14d", "max_transfers_in_3d",
        "n_out_risk_country", "amount_risk_country", "risk_outflow_share"]
Xl = np.log1p(F[cols].values)
y_aml = F["suspicious"].values
iso = IsolationForest(n_estimators=200, random_state=0, contamination=0.02).fit(Xl)
score_if = -iso.score_samples(Xl)
top_if = np.argsort(-score_if)[:60]
print("isolation forest: AUC", round(roc_auc_score(y_aml, score_if), 3), "| average precision", round(average_precision_score(y_aml, score_if), 3))
print("top 60 accounts: precision", round(y_aml[top_if].mean(), 2), "| recall", round(y_aml[top_if].sum() / y_aml.sum(), 2))
print("composition of the top 60:", F.iloc[top_if]["scheme"].value_counts().to_dict())
print("business profiles among the false positives:", int(((F.iloc[top_if]["suspicious"] == 0) & (F.iloc[top_if]["profile"] == "business")).sum()))
```
<!--output-->
```text
isolation forest: AUC 0.986 | average precision 0.634
top 60 accounts: precision 0.57 | recall 0.6
composition of the top 60: {'none': 26, 'to_risk_country': 14, 'transit': 12, 'structuring': 8}
business profiles among the false positives: 26
```

The AUC is high (0.986): suspicious accounts have higher scores than the others. But the AUC does not say what the examination costs. The **average precision**, which rewards having the true cases **at the top of the list**, is 0.63, and among the 60 highest-ranked accounts, **only 57% are true cases**, with a recall of 60%. The 26 false positives are **all businesses** with a large volume of deposits: the algorithm found **unusual** accounts, not necessarily **suspicious** ones. Nor does it find a single circular transfer. Anomaly detection is a **complement** that guides investigations; it replaces neither rules nor labels.

### 4.6.6 When we have labels: supervised learning

If we have **labels** (here, the 57 confirmed accounts), we can learn to recognize them. With **only 57 positive cases**, we need **stratified cross-validation** and modest models: a logistic regression and a boosting with small trees, each evaluated on **unseen** accounts.

```python hide-code
cv = StratifiedKFold(5, shuffle=True, random_state=0)
Xs = (Xl - Xl.mean(axis=0)) / Xl.std(axis=0)
p_log = cross_val_predict(LogisticRegression(max_iter=5000), Xs, y_aml, cv=cv, method="predict_proba")[:, 1]
gbm = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=8, min_child_samples=5, verbose=-1, random_state=0, n_jobs=1)
p_gbm = cross_val_predict(gbm, Xl, y_aml, cv=cv, method="predict_proba")[:, 1]
in_cycle = F["account_id"].isin(cycle_accounts).astype(int).values
p_gbm_c = cross_val_predict(gbm, np.column_stack([Xl, in_cycle]), y_aml, cv=cv, method="predict_proba")[:, 1]
for name, p in (("logistic regression", p_log), ("boosting", p_gbm), ("boosting + cycle membership", p_gbm_c)):
    top = np.argsort(-p)[:60]
    print("%-28s AUC %.3f | average precision %.3f | top 60: precision %.2f, recall %.2f | circular transfers found: %d out of 12" % (
        name, roc_auc_score(y_aml, p), average_precision_score(y_aml, p), y_aml[top].mean(), y_aml[top].sum() / y_aml.sum(),
        int((F.iloc[top]["scheme"] == "circular").sum())))
```
<!--output-->
```text
logistic regression          AUC 0.999 | average precision 0.972 | top 60: precision 0.90, recall 0.95 | circular transfers found: 9 out of 12
boosting                     AUC 0.997 | average precision 0.969 | top 60: precision 0.92, recall 0.96 | circular transfers found: 10 out of 12
boosting + cycle membership  AUC 1.000 | average precision 0.995 | top 60: precision 0.93, recall 0.98 | circular transfers found: 12 out of 12
```

The two supervised models far outperform the isolation forest: an average precision of about 0.97 against 0.63. They still miss 2 or 3 of the 12 circular-transfer accounts among the top 60 (9 found by the logistic regression, 10 by boosting); **adding the network feature** "belongs to a cycle" lets boosting find them all (12 out of 12) and raises the average precision to 0.995: the graph **brought information** that the features per account did not have. This progression sums up the reasoning: *rules for what we know, graphs for relationships, anomalies for the unknown, supervised learning to combine them*.

This performance is **optimistic for three reasons**. First, the schemes are **programmed** and clear-cut. Second, the labels here are **the truth**; in reality they are analysts' decisions ("case closed" or "reported"), **biased** by the rules that raised the alert in the first place: a model trained on these labels mostly learns the rules already in place, and will not find what they missed. Third, criminals **adapt**: a scheme that is detected stops being used, and yesterday's data no longer describe tomorrow's (concept drift, Volume IV, section 4.7).

![Recall as a function of the number of alerts examined, by method (100 accounts examined at most). With 30 slots, the supervised methods and the rules reach the maximum possible; the difference appears with more capacity.](figures/ch04-aml-capacity.png)

```python hide
def curve(score, kmax=100):
    order = np.argsort(-score)
    return np.cumsum(y_aml[order])[:kmax] / y_aml.sum()

fig, ax = plt.subplots(figsize=(7.4, 3.6))
ks = np.arange(1, 101)
for score, name, col in ((score_if, "isolation forest", style.VIOLET), (p_gbm, "boosting", style.AQUA), (p_gbm_c, "boosting + cycle", style.BLUE)):
    ax.plot(ks, curve(score), color=col, lw=1.8)
    ax.text(101, curve(score)[-1] + (-0.03 if name == "boosting" else 0.0), name, color=col, fontsize=8.5, va="center")
rg = np.argsort(-(union3.astype(int) + 0.001 * F["n_tx"].values / F["n_tx"].max()))
ax.plot(ks, np.cumsum(y_aml[rg])[:100] / y_aml.sum(), color=style.ORANGE, lw=1.8)
ax.text(101, np.cumsum(y_aml[rg])[99] / y_aml.sum() - 0.03, "rules (union)", color=style.ORANGE, fontsize=8.5, va="center")
ax.axvline(30, color=style.MUTED, lw=0.9, ls="--")
ax.text(31, 0.05, "capacity: 30 alerts", color=style.MUTED, fontsize=8.5)
ax.set_xlim(0, 125); ax.set_ylim(0, 1.05)
ax.set_xlabel("number of accounts examined, by decreasing score")
ax.set_ylabel("recall (share of the 57 cases found)")
fig.savefig("figures/ch04-aml-capacity.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

```python hide-code
print("recall with 30 accounts examined:")
for name, score in (("isolation forest", score_if), ("boosting", p_gbm), ("boosting + cycle", p_gbm_c)):
    print("  %-20s %.2f" % (name, curve(score)[29]))
print("  %-20s %.2f" % ("rules (union)", np.cumsum(y_aml[rg])[29] / y_aml.sum()))
print("maximum possible recall with 30 slots: %.2f (30 out of %d cases)" % (30 / y_aml.sum(), y_aml.sum()))
```
<!--output-->
```text
recall with 30 accounts examined:
  isolation forest     0.37
  boosting             0.53
  boosting + cycle     0.53
  rules (union)        0.53
maximum possible recall with 30 slots: 0.53 (30 out of 57 cases)
```

### 4.6.7 The alert workload decides

A monitoring system is judged by the **workload** it imposes. Suppose the team can examine **30 accounts per month** (an illustrative value). With the isolation forest, 30 accounts examined find **37%** of the 57 cases; with boosting (with or without the graph), as with the union of the rules, **53%**, which is the **maximum possible** with 30 slots (30 cases out of 57): their first thirty alerts are all true cases. At this capacity, then, these three methods cannot be told apart; they separate as capacity grows. With 60 slots, the recall is 60% for the isolation forest, 95% and 96% for the logistic regression and boosting, and 98% for boosting enriched with the graph. This is why the **operational metric** is **recall at fixed capacity** (or the precision of the top $k$), not the AUC. And this is why the **threshold** is not chosen by the modeler alone: it depends on the team's budget, on the cost of a missed case (fine, reputational damage), and on the cost of an unnecessary examination.

A few principles complete the implementation:

- **Feedback loop**: the analysts' decisions (reported, closed) feed the labels of the next period; without it, the model ages.
- **Explainability**: an alert must come with **its reasons** ("11 deposits under the threshold in 9 days"): the analyst must justify the report, and the regulator asks for that justification. The methods of Volume III (section 5.3) apply; rules are naturally explainable, boosting models less so.
- **Fairness and privacy**: we do not profile on protected characteristics (origin, religion, nationality used as a proxy); we collect and keep the minimum data necessary, with restricted access; the **confidentiality** of an alert is strict (telling the customer is forbidden).
- **A global network**: most schemes cross several institutions: detection by a single institution sees only part of the story, which is one of the structural limits of the system.

**What about insurance fraud?** The same approach, other typologies: claims reported in bursts shortly after a policy is taken out, networks of repair shops or providers sharing the same beneficiaries, inflated invoices. Rules, graphs, and **anomalies** (Volume III, chapter 6) apply in the same way, and the **investigators' workload** decides the threshold. A fraud score used to **refuse** a claim engages the insurer's liability: the policyholder must be able to **contest** it, and it must be explained.

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (rules, graph, anomalies, and supervised learning, from end to end) and exercises 4.11 and 4.12.

> ✅ **Key takeaways.**
> - Money laundering is described in three stages (placement, layering, integration); we **judge behavior over time**, not a transaction.
> - Readable **rules** take business knowledge into account, but they find only what we have imagined: simply adding a **time window** took a rule from 38 false positives to zero.
> - **Graphs** detect relationships (circular transfers) that are invisible account by account, provided we **restrict** the graph.
> - **Anomalies** spot the unusual (average precision 0.63 here) without calling it suspicious; **supervised learning** (average precision 0.97, or 0.995 with the graph) requires labels that are themselves biased.
> - The operational criterion is **recall at fixed capacity**; the threshold is decided with the business; explainability, fairness, and confidentiality are requirements, not options.
> - Our performance figures are **optimistic**: programmed, clear-cut schemes and error-free labels.
