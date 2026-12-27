## 7.1 Why an application?

Before choosing a tool, we need to know **what we want to get** from an application. This section answers three questions: what a demo is for (and what it is not for), how to design an interface that does not lie, and how an interface "knows" that it must recompute when the user touches a slider.

```python hide
write("counters.py", """
    trainings = 0
    runs = 0
    steps = {"load": 0, "filter": 0, "aggregate": 0, "smooth": 0}
""")
write("churn_model.py", '''
    import numpy as np
    import pandas as pd
    import lightgbm as lgb

    FEATURES = ["recency_days", "orders_12m", "average_satisfaction", "support_tickets_12m",
                "loyalty_program", "promo_share", "email_open_rate", "tenure_months"]

    def train(path):
        """Trains the model on 70% of the customers; the remaining 30% are used to judge the uncertainty."""
        d = pd.read_csv(path)
        X, y = d[FEATURES], d["churn_90d"]
        n = int(0.7 * len(d))
        m = lgb.LGBMClassifier(n_estimators=120, learning_rate=0.05, num_leaves=15, min_child_samples=40,
                               random_state=0, verbose=-1, n_jobs=1).fit(X.iloc[:n], y.iloc[:n])
        return {"model": m, "val_scores": m.predict_proba(X.iloc[n:])[:, 1],
                "y_val": y.iloc[n:].to_numpy(), "median": X.iloc[:n].median()}

    def profile(median, **values):
        """One customer: the medians, modified by the values entered."""
        x = median.to_dict()
        x.update(values)
        return pd.DataFrame([x])[FEATURES]

    def neighbors(val_scores, y_val, p, k=200):
        """Churn rate observed among the k validation customers with the closest score, with a 95% Wilson interval."""
        idx = np.argsort(np.abs(val_scores - p))[:k]
        n, f, z = len(idx), float(y_val[idx].mean()), 1.96
        center = (f + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(f * (1 - f) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return n, f, center - half, center + half

    def contributions(model, x):
        """Contribution of each feature to the log-odds (the last value is the constant term)."""
        return model.predict(x, pred_contrib=True)[0]
''')
write("app_churn.py", '''
    import os, sys
    import numpy as np
    import pandas as pd
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    import churn_model as cm

    @st.cache_resource
    def load(path):
        counters.trainings += 1
        return cm.train(path)

    st.title("Churn risk within 90 days")
    M = load(os.environ["APP_DATA"])
    with st.sidebar:
        rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
        nb = st.number_input("Orders over 12 months", 0, 60, 3, key="orders")
        sat_na = st.checkbox("Satisfaction not available", key="sat_na")
        sat = st.slider("Average satisfaction", 1.0, 5.0, 4.0, 0.1, key="satisfaction", disabled=sat_na)
        tick = st.number_input("Support tickets (12 months)", 0, 20, 0, key="tickets")
        loy = st.checkbox("Loyalty program", key="loyalty")
    x = cm.profile(M["median"], recency_days=rec, orders_12m=nb,
                   average_satisfaction=np.nan if sat_na else sat,
                   support_tickets_12m=tick, loyalty_program=int(loy))
    p = float(M["model"].predict_proba(x)[:, 1][0])
    n, rate, low, high = cm.neighbors(M["val_scores"], M["y_val"], p)
    st.metric("Churn probability", f"{100 * p:.1f}%")
    st.caption(f"Among the {n} customers with the closest scores, {100 * rate:.1f}% churned "
               f"(95% interval: {100 * low:.1f} to {100 * high:.1f}%).")
    st.info("Suggestion: contact." if p >= 1 / 6 else "Suggestion: no priority contact.")
    st.caption("The decision remains the owner's. Demo model, simulated data.")
    c = cm.contributions(M["model"], x)[:-1]
    st.bar_chart(pd.Series(c, index=cm.FEATURES), horizontal=True)
''')
import churn_model as cm
M = cm.train(os.environ["APP_DATA"])
from sklearn.metrics import roc_auc_score
customers = pd.read_csv(os.environ["APP_DATA"])
NUM("n_customers", len(customers), 0)
NUM("churn_rate", 100 * customers["churn_90d"].mean(), 1, "%")
NUM("n_val", len(M["y_val"]), 0)
NUM("auc", roc_auc_score(M["y_val"], M["val_scores"]), 3)
NUM("threshold", 100 / 6, 1, "%")
NUM("n_low_sat", (customers["average_satisfaction"] < 2).sum(), 0)
NUM("n_big", (customers["orders_12m"] > 20).sum(), 0)
NUM("n_combo", ((customers["average_satisfaction"] < 2) & (customers["orders_12m"] > 20)).sum(), 0)
```
<!--output-->
```text
NUM n_customers 12,000
NUM churn_rate 14.0%
NUM n_val 3,600
NUM auc 0.849
NUM threshold 16.7%
NUM n_low_sat 103
NUM n_big 31
NUM n_combo 0
```

### 7.1.1 What a demo application is

People often speak of three objects that are better not confused.

| Object | Question it answers | Who uses it | What we require of it |
|---|---|---|---|
| **Demo** | "What is this model like when I try it?" | a handful of people, with the author beside them | that it be **clear** and **honest** |
| **Prototype** | "Does this interface suit real use?" | a few pilot users | that it be **usable** without the author |
| **Product** | "Can I rely on it every day?" | the whole organization | reliability, security, monitoring, maintenance |

This chapter aims at the first row and prepares the second. The third is a matter of putting into production (chapter 4). A demo has **no duty to be robust**: it crashes if you feed it nonsense, it loses its state if you refresh the page, it keeps no trace. That is what makes it so quick to build; it is also why **we must never let it become a product by inertia**. We will come back to this trap in 7.4.

> 💡 **The right reflex.** At the top of the application, write a sentence that says what it is: *"Demo model, simulated data."* It costs one line, and it keeps a probability displayed on a screen from being taken for a commitment.

### 7.1.2 Why trying beats reading

A description says what the model **should** do. An application shows what it **does**, and reveals things that the metrics hide. Our model reaches an AUC of 0.849 on 3,600 held-out customers: this is a good score, and it says nothing about how the model behaves on one particular customer. Let us ask the application a few questions, as the owner would.

```python hide
def scenario(**v):
    x = cm.profile(M["median"], **v)
    return float(M["model"].predict_proba(x)[:, 1][0])

cases = [("Reference profile (medians)", {}),
         ("No order for 300 days", dict(recency_days=300)),
         ("Low satisfaction (2.0)", dict(average_satisfaction=2.0)),
         ("Both at once", dict(recency_days=300, average_satisfaction=2.0)),
         ("Both, with the loyalty program", dict(recency_days=300, average_satisfaction=2.0, loyalty_program=1)),
         ("300 days, satisfaction not available", dict(recency_days=300, average_satisfaction=np.nan)),
         ("Recency 30 days, 8 orders", dict(recency_days=30, orders_12m=8))]
res = pd.DataFrame({"scenario": [c[0] for c in cases], "risk (%)": [100 * scenario(**c[1]) for c in cases]})
print(res.round({"risk (%)": 1}).to_string(index=False))
for name, (lab, v) in zip(["p_ref", "p_rec", "p_sat", "p_both", "p_loy", "p_na", "p_good"], cases):
    NUM(name, 100 * scenario(**v), 1, "%")
NUM("med_rec", M["median"]["recency_days"], 0, " days")
NUM("med_nb", M["median"]["orders_12m"], 0)
NUM("med_sat", M["median"]["average_satisfaction"], 1)
NUM("joint_effect", 100 * (scenario(recency_days=300, average_satisfaction=2.0) - scenario()), 1, " points")
NUM("separate_sum", 100 * ((scenario(recency_days=300) - scenario()) + (scenario(average_satisfaction=2.0) - scenario())), 1, " points")
```
<!--output-->
```text
                            scenario  risk (%)
         Reference profile (medians)       3.1
               No order for 300 days      11.5
              Low satisfaction (2.0)       4.2
                        Both at once      57.4
      Both, with the loyalty program      46.3
300 days, satisfaction not available      10.1
           Recency 30 days, 8 orders       0.9
NUM p_ref 3.1%
NUM p_rec 11.5%
NUM p_sat 4.2%
NUM p_both 57.4%
NUM p_loy 46.3%
NUM p_na 10.1%
NUM p_good 0.9%
NUM med_rec 53 days
NUM med_nb 3
NUM med_sat 3.7
NUM joint_effect 54.3 points
NUM separate_sum 9.5 points
```

The table below gives what the application displays, scenario by scenario (the reference profile takes the medians of the dataset: 53 days since the last order, 3 orders over twelve months, satisfaction of 3.7).

| Scenario | Churn risk |
|---|---|
| Reference profile | 3.1% |
| No order for 300 days | 11.5% |
| Low satisfaction (2.0) | 4.2% |
| **Both at once** | **57.4%** |
| Both, with the loyalty program | 46.3% |
| 300 days, satisfaction not available | 10.1% |
| Recency of 30 days, 8 orders | 0.9% |

Three lessons, which only an interface lets you **feel**.

1. **Effects do not add up.** A long absence alone adds 8.4 points of risk, low satisfaction alone 1.1 points; but the two together bring the risk to 57.4%. The gap between the reference profile and the combined scenario (54.3 points) is much larger than the sum of the two effects taken separately (9.5 points). This is exactly the **interaction** that Volume III (section 2.2.6) saw in trees: a linear model would not have written it.
2. **A model reacts to what is missing.** When satisfaction is not available, the risk becomes 10.1%: the model does not "guess" anything, it applies what it learned about customers who do not answer surveys (in Volume III, section 4.1.5, this missingness was judged *probably not at random*: dissatisfied customers answer less often). An interface that forced the user to enter a value would hide this behavior.
3. **The loyalty program partly compensates**: the risk goes from 57.4% down to 46.3%, without returning to its starting level.

> ⚠️ **These scenarios describe the model, not the customers.** Going from 57.4% to 46.3% by ticking a box does not say that *enrolling* the customer in the loyalty program would reduce her risk of leaving: it is an **association** learned from customers, not a causal effect (Volume II, chapter 7).

### 7.1.3 Designing the inputs: few, bounded, with well-chosen defaults

Our model uses eight features. The application exposes only **five** of them, and this is a design choice: we leave out those that the person in front of the screen will not know offhand (the share of purchases on promotion, the email open rate, the tenure) and replace them with the **medians** of the dataset. The next figure is the **mockup** of the resulting screen (drawn with matplotlib: it is not a screenshot).

```python hide
fig, ax = plt.subplots(figsize=(12.6, 5.4))
ax.set_xlim(-3.0, 13.2); ax.set_ylim(0, 5.6); ax.axis("off"); ax.grid(False)
def box(x, y, w, h, fc="#fcfcfb", ec="#c3c2b7", lw=1.2):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw))
box(0.1, 0.1, 10.0, 5.4)
box(0.1, 0.1, 3.0, 5.4, fc="#f1f0ec")
ax.text(0.35, 5.15, "Inputs", fontsize=11, fontweight="bold", color=INK)
inputs = [("Days since the last order", 0.25), ("Orders over 12 months", 0.45), ("Satisfaction not available", None),
          ("Average satisfaction", 0.8), ("Support tickets", 0.1), ("Loyalty program", None)]
y = 4.65
for lab, pos in inputs:
    ax.text(0.35, y, lab, fontsize=6.5, color=INK2)
    if pos is None:
        ax.add_patch(plt.Rectangle((0.35, y - 0.33), 0.2, 0.2, fc="white", ec=INK2, lw=1))
    else:
        ax.plot([0.35, 2.85], [y - 0.25, y - 0.25], color="#c3c2b7", lw=3, solid_capstyle="round")
        ax.plot([0.35, 0.35 + 2.5 * pos], [y - 0.25, y - 0.25], color=BLUE, lw=3, solid_capstyle="round")
        ax.plot([0.35 + 2.5 * pos], [y - 0.25], "o", color=BLUE, ms=8)
    y -= 0.78
ax.text(3.45, 5.12, "Churn risk within 90 days", fontsize=14, fontweight="bold", color=INK)
ax.text(3.45, 4.35, "Churn probability", fontsize=9, color=INK2)
ax.text(3.45, 3.8, fmt(100 * scenario(), 1) + "%", fontsize=24, fontweight="bold", color=BLUE)
ax.text(3.45, 3.3, "Among 200 neighbors, …% churned (95% interval: … to …%).", fontsize=7.8, color=MUTED)
box(3.45, 2.55, 6.3, 0.5, fc="#e8f0fb", ec="#bcd3f3")
ax.text(3.6, 2.72, "Suggestion: no priority contact. The decision remains human.", fontsize=8.2, color=INK)
ax.text(3.45, 2.2, "Contribution of each feature (in log-odds)", fontsize=9, color=INK2)
for i, v in enumerate([0.9, -0.5, 0.35, -0.2, 0.15, -0.1]):
    ax.add_patch(plt.Rectangle((6.2 + (0 if v > 0 else 3.2 * v / 2), 1.8 - i * 0.28), 3.2 * abs(v) / 2, 0.19, fc=ORANGE if v > 0 else BLUE))
ax.plot([6.2, 6.2], [0.3, 2.05], color=MUTED, lw=0.8)
callouts = [(-2.9, 4.0, 0.1, 3.9, "1  Bounded inputs,\n    with a default\n    value"), (10.4, 3.95, 5.0, 3.95, "2  Result as a number"),
            (10.4, 3.33, 10.1, 3.33, "3  Uncertainty"), (10.4, 2.8, 10.1, 2.8, "4  Suggestion,\n    not a decision"), (10.4, 1.2, 9.6, 1.2, "5  Explanation")]
for xt, yt, xc, yc, t in callouts:
    ax.annotate(t, (xc, yc), xytext=(xt, yt), fontsize=8.6, color=VIOLET, fontweight="bold", ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=VIOLET, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=VIOLET, lw=0.8))
style.save(fig, "ch07-app-mockup.png")
```
<!--output-->
```text
figure: ch07-app-mockup.png
```

![Mockup of the churn application (drawn with matplotlib, not a screenshot). On the left, the inputs; on the right, the result, its uncertainty, a suggestion and the explanation. The five numbered callouts correspond to the principles of the following subsections.](figures/ch07-app-mockup.png)

The principles behind the choices of this mockup:

- **Few inputs, and inputs the user knows.** Every field we ask for is a chance to make a mistake and to grow tired. The abstract or technical features are taken from the reference dataset.
- **Bounds.** A recency of −5 days or of 4,000 days makes no sense: the slider forbids these values. A check placed in the interface is better than a check forgotten in the code.
- **Default values that are decisions.** The application opens on a starting profile; it is commonly observed that people stay close to what they are offered, so the default steers the reading. Here, we start from values **close to the medians** (a typical customer) rather than from a flattering or alarming case.
- **Missing is an allowed answer.** The "Satisfaction not available" box exists because satisfaction is often missing from the data: the interface must be able to represent what the model saw during training (Volume III, section 4.1).
- **Combinations never seen in the dataset, flagged.** 103 customers have a satisfaction below 2, 31 have more than 20 orders over twelve months, and **none** has both. If the user enters this combination, the model **extrapolates**: it is better to display a warning and stop than to return a probability with no support in the data. The test of section 7.2.5 checks this guardrail; we will program it in the workbook.

### 7.1.4 State the uncertainty, not just the probability

A probability displayed with one decimal ("5.3%") gives an impression of precision that the model does not have. What do we really know about a customer whose score is 5%? We know what we **observed** among the validation customers whose scores were close to it. This is exactly what the application's caption displays: the churn rate really observed among the 200 validation customers with the closest scores, together with its **confidence interval** (Wilson, 95%).

```python hide
sv, yv = M["val_scores"], M["y_val"]
bounds = np.quantile(sv, np.linspace(0, 1, 16))
rows = []
for a, b in zip(bounds[:-1], bounds[1:]):
    idx = (sv >= a) & (sv <= b)
    n_, f_ = idx.sum(), yv[idx].mean()
    z = 1.96
    center = (f_ + z * z / (2 * n_)) / (1 + z * z / n_)
    half = z * np.sqrt(f_ * (1 - f_) / n_ + z * z / (4 * n_ * n_)) / (1 + z * z / n_)
    rows.append((sv[idx].mean(), f_, center - half, center + half, n_))
L = np.array(rows)
fig, ax = plt.subplots(figsize=(7.4, 4.4))
ax.plot([0, 1], [0, 1], color=MUTED, lw=1, ls="--")
ax.errorbar(L[:, 0], L[:, 1], yerr=[L[:, 1] - L[:, 2], L[:, 3] - L[:, 1]], fmt="o", color=BLUE, capsize=3, lw=1.4, ms=5)
ax.set_xlabel("predicted score (group mean)"); ax.set_ylabel("observed churn rate")
ax.set_xlim(-0.02, 1.0); ax.set_ylim(-0.03, 1.03)
ax.text(0.58, 0.14, "diagonal: perfectly calibrated score", color=MUTED, fontsize=8.5)
ax.set_title("Every point carries an error bar: the score is an order of magnitude")
style.save(fig, "ch07-uncertainty.png")
widths = 100 * (L[:, 3] - L[:, 2]) / 2
NUM("n_group", L[:, 4].mean(), 0)
NUM("half_min", widths.min(), 1, " points")
NUM("half_max", widths.max(), 1, " points")
n_, f_, low_, high_ = cm.neighbors(sv, yv, scenario())
NUM("neigh_n", n_, 0)
NUM("neigh_rate", 100 * f_, 1, "%")
NUM("neigh_low", 100 * low_, 1, "%")
NUM("neigh_high", 100 * high_, 1, "%")
n2, f2, b2, h2 = cm.neighbors(sv, yv, scenario(recency_days=300, average_satisfaction=2.0))
NUM("neigh2_rate", 100 * f2, 1, "%")
NUM("neigh2_low", 100 * b2, 1, "%")
NUM("neigh2_high", 100 * h2, 1, "%")
```
<!--output-->
```text
figure: ch07-uncertainty.png
NUM n_group 240
NUM half_min 0.8 points
NUM half_max 5.8 points
NUM neigh_n 200
NUM neigh_rate 5.0%
NUM neigh_low 2.7%
NUM neigh_high 9.0%
NUM neigh2_rate 55.0%
NUM neigh2_low 48.1%
NUM neigh2_high 61.7%
```

![Reliability of the model on the validation customers, in 15 score groups of equal size: observed churn rate against the mean score of the group, with a 95% (Wilson) confidence interval. The points follow the diagonal (the model is well calibrated, Volume III, section 5.2) but the bars show that every estimate remains approximate.](figures/ch07-uncertainty.png)

For the reference profile, the model announces 3.1%; among the 200 validation customers with the closest scores, 5.0% really churned, with an interval from 2.7% to 9.0%. For the combined scenario (recency of 300 days and satisfaction of 2.0), the model announces 57.4% and we observe 55.0% (interval from 48.1% to 61.7%). In the figure, the half-width of the intervals varies from 0.8 points to 5.8 points depending on the group (about 240 customers per group).

There are two practical consequences. First, the application **must not display more digits than the model deserves**: one decimal is enough, and the range must be visible. Second, two customers whose scores differ by a few points **cannot be told apart**: ranking customers to the nearest point is an exercise in illusory precision. This reasoning extends the caution of Volume III about calibration and confidence intervals (sections 5.2 and 1.4).

> 💡 **The right format.** "3.1% (among 200 comparable customers, 5.0% churned; from 2.7 to 9.0%)" is a sentence the owner can use. "0.03088" is not.

### 7.1.5 Explaining the prediction on display

A score without a reason pushes people toward blind obedience or rejection. The contributions of each feature to the prediction (Volume III, section 5.3: Shapley values for trees) answer the question: *what, in this customer, pushes the score up or down?* LightGBM provides them directly: for one customer, the sum of the contributions and of a constant term is **exactly** the log-odds of the predicted probability.

```python hide
def profile_contrib(**v):
    x = cm.profile(M["median"], **v)
    c = cm.contributions(M["model"], x)
    p_ = float(M["model"].predict_proba(x)[:, 1][0])
    return c, p_
gaps = []
for v in [{}, dict(recency_days=300), dict(recency_days=300, average_satisfaction=2.0), dict(average_satisfaction=np.nan)]:
    c, p_ = profile_contrib(**v)
    gaps.append(abs(c.sum() - np.log(p_ / (1 - p_))))
NUM("efficiency_gap", max(gaps), 8)
labels = {"recency_days": "recency (days)", "orders_12m": "orders over 12 months", "average_satisfaction": "satisfaction",
          "support_tickets_12m": "support tickets", "loyalty_program": "loyalty program",
          "promo_share": "promo share", "email_open_rate": "email open rate", "tenure_months": "tenure"}
fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), sharex=True)
for ax, (title, v) in zip(axes, [("Reference profile", {}), ("Recency 300 days, satisfaction 2.0", dict(recency_days=300, average_satisfaction=2.0))]):
    c, p_ = profile_contrib(**v)
    s = pd.Series(c[:-1], index=[labels[k] for k in cm.FEATURES]).sort_values()
    ax.barh(s.index, s.values, color=[ORANGE if t > 0 else BLUE for t in s.values], height=0.65)
    ax.axvline(0, color=MUTED, lw=0.8); ax.set_title(f"{title}: risk {fmt(100 * p_, 1)}%", fontsize=10)
    ax.set_xlabel("contribution to the log-odds (to the right = more risk)"); ax.grid(axis="y", visible=False)
plt.tight_layout()
style.save(fig, "ch07-explanation.png")
c_both, _ = profile_contrib(recency_days=300, average_satisfaction=2.0)
order = np.argsort(-np.abs(c_both[:-1]))
NAME1, NAME2 = labels[cm.FEATURES[order[0]]], labels[cm.FEATURES[order[1]]]
NUM("contrib1", c_both[order[0]], 2)
NUM("contrib2", c_both[order[1]], 2)
for k_, v_ in (("name1", NAME1), ("name2", NAME2)):
    NUMS[k_] = v_
    print("NUM", k_, v_)
```
<!--output-->
```text
NUM efficiency_gap 0.00000000
figure: ch07-explanation.png
NUM contrib1 1.89
NUM contrib2 1.30
NUM name1 recency (days)
NUM name2 satisfaction
```

![Contributions of the features to the prediction for two profiles: on the left the reference profile, on the right a customer absent for 300 days and not very satisfied. The orange bars push the risk up, the blue bars push it down.](figures/ch07-explanation.png)

For the customer absent for 300 days and not very satisfied, the two strongest contributions are those of **recency (days)** (1.89) and **satisfaction** (1.30): the explanation points to the features that matter, and it matches what the owner would expect. The **efficiency** check passes: the largest gap between the sum of the contributions and the log-odds of the prediction, over four profiles, is below $10^{-8}$, that is, of the order of the rounding error.

> ⚠️ **Reminder.** This explanation is the **model's**. It does not say what would happen if we acted on the feature (Volume III, section 5.3.7). An application that displays "If you reduced the recency, the risk would fall" promises a causal effect that nothing guarantees.

### 7.1.6 Helping to decide, without deciding instead

The application displays a **suggestion** ("contact" or "no priority contact") based on the cost threshold of Volume III: contact as soon as the probability exceeds 16.7% when a missed churner costs five times more than an unnecessary contact (Volume III, section 5.1.7). But three guardrails are needed.

1. **A suggestion is not an action.** The application triggers no contact: a person looks, decides and takes responsibility. The more the decision affects people (credit, employment, health), the truer this is, and it is in fact a legal requirement in many contexts.
2. **The assumed cost is written on the screen.** A threshold that depends on an assumption (here, 5 to 1) must show that assumption; otherwise the user takes it for a fact.
3. **No manipulation.** An interface can push toward a conclusion (garish red, alarming default value, order of the information). For an honest demo, we choose neutral colors and present the number first, then its uncertainty, then the explanation.

### 7.1.7 Two ways to make an interface "live"

When the user moves a slider, something must be recomputed. The two main families of tools answer differently.

- **Rerun the script.** At every interaction, the tool **runs the program again from top to bottom**. This is **Streamlit's** model: very simple to reason about (the script is the truth), but we must avoid redoing the expensive computations (the cache, section 7.2.4).
- **Follow a dependency graph.** The tool knows which values depend on which inputs, and **recomputes only what has been invalidated**. This is **Shiny's** model: more economical by construction, but it asks you to think in terms of dependencies (section 7.3).

We are going to see these two models at work on the same application, and **count** the computations that are really redone.

> ✅ **Key takeaways.**
> - A **demo** is neither a prototype nor a product: write it on the screen.
> - Trying a model reveals what the metrics hide: **interactions**, behavior in the face of **missing values**.
> - A good interface has **few inputs, bounded, with well-chosen defaults**, and accepts missing values.
> - Display the **uncertainty** (rate observed among comparable cases, interval) and an **explanation**; do not display more digits than the model deserves.
> - Offer a **suggestion**, not a decision, and show the cost assumption.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 and 7.2, exercises 7.1 to 7.3.
