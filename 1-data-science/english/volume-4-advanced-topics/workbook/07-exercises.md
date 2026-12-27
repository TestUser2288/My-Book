# Chapter 7: ➕ Demo Applications — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book (demo applications with Streamlit and Shiny). Like the chapter, it is **optional**. The **applications** build the book's churn application step by step and add tests, measurements and a log to it; the **exercises** are worked out by hand first, and their **solutions** come at the end. Each exercise names the section of the book that it practices.

> ⚠️ **Everything happens without a browser.** The Streamlit applications are written to a temporary folder and run with the testing tool `AppTest`; the book's Shiny for R is not taken up here. The data (`data/customers_ml.csv`, `data/daily_sales.csv`) are **simulated**.

## Setup

A single cell sets up the environment: libraries, the temporary folder where the applications will be written, paths to the data, and a small function `write` that saves an application file (the pieces of code passed to `write` are joined end to end).

```python
import os, sys, json, tempfile, textwrap, warnings, logging
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
logging.getLogger("streamlit").setLevel(logging.CRITICAL)
from streamlit.testing.v1 import AppTest

TMP = tempfile.mkdtemp(prefix="wb7_", dir=os.environ.get("TMPDIR"))
sys.path.insert(0, TMP)
os.environ["APP_DATA"] = os.path.abspath("data/customers_ml.csv")
os.environ["APP_SALES"] = os.path.abspath("data/daily_sales.csv")

def block(text):
    return textwrap.dedent(text).lstrip("\n")

def write(name, *pieces):
    with open(os.path.join(TMP, name), "w", encoding="utf-8") as f:
        f.write("".join(block(m) for m in pieces))
    return os.path.join(TMP, name)
print("ready")
```
<!--output-->
```text
ready
```

The **model's module** contains the training and the construction of a customer profile (the medians of the dataset, modified by the values typed in). The applications will import it: the model's code stays **outside** the interface.

```python
write("churn_model.py", '''
    import numpy as np
    import pandas as pd
    import lightgbm as lgb

    FEATURES = ["recency_days", "orders_12m", "average_satisfaction", "support_tickets_12m",
                "loyalty_program", "promo_share", "email_open_rate", "tenure_months"]

    def train(path):
        """70% of the customers to learn, 30% to judge the uncertainty."""
        d = pd.read_csv(path)
        X, y = d[FEATURES], d["churn_90d"]
        n = int(0.7 * len(d))
        m = lgb.LGBMClassifier(n_estimators=120, learning_rate=0.05, num_leaves=15, min_child_samples=40,
                               random_state=0, verbose=-1, n_jobs=1).fit(X.iloc[:n], y.iloc[:n])
        return {"model": m, "val_scores": m.predict_proba(X.iloc[n:])[:, 1],
                "y_val": y.iloc[n:].to_numpy(), "median": X.iloc[:n].median()}

    def profile(median, **values):
        x = median.to_dict()
        x.update(values)
        return pd.DataFrame([x])[FEATURES]
''')
```

A small module of counters is used for the measurements; then we train the model once to check that it behaves as in the book.

```python
write("counters.py", "trainings = 0\nsteps = {'load': 0, 'filter': 0, 'aggregate': 0, 'smooth': 0}\n")
import churn_model as cm, counters
from sklearn.metrics import roc_auc_score
M = cm.train(os.environ["APP_DATA"])
print("validation customers:", len(M["y_val"]), "| AUC:", round(roc_auc_score(M["y_val"], M["val_scores"]), 3))
```
<!--output-->
```text
validation customers: 3600 | AUC: 0.849
```

The columns that leak the future (`orders_after_target`) or reveal the programmed truth (`true_segment`) are not among the model's eight features, as in Volume III.

## Applications

### Application 7.1 — Building the churn application step by step (sections 7.1 and 7.2)

**Goal.** Start from an application with a single slider and arrive at the book's application, testing each step without a browser.

**Step 1: a slider and a result.** This is the minimal application: it trains the model, reads the recency, displays the probability.

```python
write("app_v1.py", '''
    import os, sys
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import churn_model as cm

    st.title("Churn risk within 90 days")
    M = cm.train(os.environ["APP_DATA"])
    rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
    x = cm.profile(M["median"], recency_days=rec)
    p = float(M["model"].predict_proba(x)[:, 1][0])
    st.metric("Churn probability", f"{100 * p:.1f}%")
''')
at = AppTest.from_file(os.path.join(TMP, "app_v1.py"), default_timeout=120).run()
print("at the start:", at.metric[0].value)
for r in (10, 200, 365):
    at.slider(key="recency").set_value(r).run()
    print(f"recency {r:3d} days:", at.metric[0].value)
```
<!--output-->
```text
at the start: 3.1%
recency  10 days: 3.4%
recency 200 days: 6.5%
recency 365 days: 11.5%
```

The probability hardly moves between 10 and 60 days (3.4%, then 3.1%), then **increases with recency** (6.5% at 200 days, 11.5% at 365 days), which is the direction we expect.

**Step 2: all the inputs, missing values, the suggestion.** The code is written in three pieces (inputs, computation, display) that we can recombine later. The first one also contains the model's **cache**: without it, every click would train a new model.

```python
PART_A = '''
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
        tick = st.number_input("Support tickets", 0, 20, 0, key="tickets")
        loy = st.checkbox("Loyalty program", key="loyalty")
'''
```

```python
PART_B = '''
    x = cm.profile(M["median"], recency_days=rec, orders_12m=nb,
                   average_satisfaction=np.nan if sat_na else sat,
                   support_tickets_12m=tick, loyalty_program=int(loy))
    p = float(M["model"].predict_proba(x)[:, 1][0])
    st.metric("Churn probability", f"{100 * p:.1f}%")
    st.info("Suggestion: contact." if p >= 1 / 6 else "Suggestion: no priority contact.")
'''
write("app_v2.py", PART_A, PART_B)
at = AppTest.from_file(os.path.join(TMP, "app_v2.py"), default_timeout=120).run()
print("start          :", at.metric[0].value, "|", at.info[0].value)
at.slider(key="recency").set_value(300).run()
at.slider(key="satisfaction").set_value(2.0).run()
print("300 d, sat. 2.0:", at.metric[0].value, "|", at.info[0].value)
at.checkbox(key="sat_na").check().run()
print("sat. missing   :", at.metric[0].value, "| slider disabled:", at.slider(key="satisfaction").disabled)
```
<!--output-->
```text
start          : 2.8% | Suggestion: no priority contact.
300 d, sat. 2.0: 57.4% | Suggestion: contact.
sat. missing   : 10.1% | slider disabled: True
```

The "Satisfaction not available" box disables the slider and sends a **missing value** to the model, which met such values during training: the probability (10.1%) is not that of a satisfaction of 2.0 (57.4%).

**Step 3: the cache, measured.** We count the trainings for the start and three slider moves, with the cache, then without it.

```python
import streamlit as st

def count_trainings(source):
    st.cache_resource.clear()                       # the cache is shared by functions with the same code: we start from zero
    counters.trainings = 0
    path = write("app_measure.py", source)
    a = AppTest.from_file(path, default_timeout=120).run()
    for v in (300, 150, 60):
        a.slider(key="recency").set_value(v).run()
    return counters.trainings

with_cache = block(PART_A) + block(PART_B)
without = with_cache.replace("@st.cache_resource\n", "")
print("with cache:", count_trainings(with_cache), "training(s) |", "without cache:", count_trainings(without), "training(s)")
```
<!--output-->
```text
with cache: 1 training(s) | without cache: 4 training(s)
```

With the cache, the model is trained **once** for the four runs of the script; without it, **four times**.

**What to do next.** Change `n_estimators` in the module (to 600, for example) and measure the duration: the cost of forgetting the cache grows with the size of the model.

### Application 7.2 — Uncertainty and explanation (sections 7.1.4 and 7.1.5)

**Goal.** Add to the application two elements that make it honest: the rate observed among comparable customers, with its interval, and the contributions of the features to the score.

**Step 1: two more functions in the module.** `neighbors` returns the churn rate observed among the `k` validation customers with the closest scores, with a 95% Wilson interval; `contributions` returns each feature's share of the **log-odds** of the prediction.

```python
write("churn_model.py", open(os.path.join(TMP, "churn_model.py"), encoding="utf-8").read(), '''
    def neighbors(val_scores, y_val, p, k=200):
        idx = np.argsort(np.abs(val_scores - p))[:k]
        n, f, z = len(idx), float(y_val[idx].mean()), 1.96
        center = (f + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(f * (1 - f) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return n, f, center - half, center + half

    def contributions(model, x):
        """Last value: constant term. Sum = log-odds of the prediction."""
        return model.predict(x, pred_contrib=True)[0]
''')
import importlib; importlib.reload(cm)
x = cm.profile(M["median"], recency_days=300, average_satisfaction=2.0)
p = float(M["model"].predict_proba(x)[:, 1][0])
n, f, low, high = cm.neighbors(M["val_scores"], M["y_val"], p)
print(f"profile 300 d / sat. 2.0: p = {100*p:.1f}%; among {n} neighbors, {100*f:.1f}% churned [{100*low:.1f}, {100*high:.1f}]")
```
<!--output-->
```text
profile 300 d / sat. 2.0: p = 57.4%; among 200 neighbors, 55.0% churned [48.1, 61.7]
```

**Step 2: the identity to check.** The sum of the contributions (constant term included) must give back the log-odds of the score, and therefore the probability through the logistic function. We check it on five profiles drawn at random from the dataset.

```python
d = pd.read_csv(os.environ["APP_DATA"])[cm.FEATURES].sample(5, random_state=0)
c = cm.contributions(M["model"], d)
p_model = M["model"].predict_proba(d)[:, 1]
p_sum = 1 / (1 + np.exp(-M["model"].predict(d, pred_contrib=True).sum(axis=1)))
print("largest gap between the two probabilities:", float(np.abs(p_model - p_sum).max()))
```
<!--output-->
```text
largest gap between the two probabilities: 2.498001805406602e-16
```

**Step 3: the complete application.** The third piece adds the uncertainty, the statement of the cost assumption and the chart of the contributions.

```python
PART_C = '''
    n, rate, low, high = cm.neighbors(M["val_scores"], M["y_val"], p)
    st.caption(f"Among the {n} customers with the closest scores, {100 * rate:.1f}% churned "
               f"(95% interval: {100 * low:.1f} to {100 * high:.1f}%).")
    st.caption("Contact threshold 1/6: a missed churner costs 5 times an unnecessary contact (assumption).")
    c = cm.contributions(M["model"], x)[:-1]
    st.bar_chart(pd.Series(c, index=cm.FEATURES), horizontal=True)
'''
write("app_v3.py", PART_A, PART_B, PART_C)
at = AppTest.from_file(os.path.join(TMP, "app_v3.py"), default_timeout=120).run()
print("exceptions:", len(at.exception), "| captions:", len(at.caption), "| charts:", len(at.get("vega_lite_chart")))
print(at.caption[0].value)
```
<!--output-->
```text
exceptions: 0 | captions: 2 | charts: 1
Among the 200 customers with the closest scores, 5.0% churned (95% interval: 2.7 to 9.0%).
```

The identity of step 2 holds to floating-point precision (the gap is of the order of $10^{-16}$): the explanation displayed **reproduces the score exactly**.

**What to do next.** Compare the interval of the starting profile (2.7 to 9.0%, that is, 6.3 points wide) with that of the profile with 300 days and a satisfaction of 2.0 (48.1 to 61.7%, that is, 13.6 points). The number of neighbors is the same (200); yet the uncertainty is **larger near 50%**, because the variance of a proportion is largest at 50%.

### Application 7.3 — Writing the test suite (section 7.2.5)

**Goal.** Protect the application against regressions, and check that a test really **detects** an error.

**Step 1: a guardrail to test.** Between the inputs and the computation, we insert a consistency check: a satisfaction below 2 with more than 20 orders is a combination that is **absent from the data**.

```python
GUARD = '''
    if not sat_na and sat < 2 and nb > 20:
        st.warning("Combination absent from the training data: unreliable prediction.")
        st.stop()
'''
path_v4 = write("app_v4.py", PART_A, GUARD, PART_B, PART_C)
d = pd.read_csv(os.environ["APP_DATA"])
print("customers with this combination in the dataset:", int(((d.average_satisfaction < 2) & (d.orders_12m > 20)).sum()))
```
<!--output-->
```text
customers with this combination in the dataset: 0
```

**Step 2: the tests.** Each test opens the application, handles the widgets like a user and checks what is displayed. They are written as plain functions; a test **fails** when an assertion is false.

```python
def open_app(path):
    return AppTest.from_file(path, default_timeout=120).run()

def pct(a):
    return float(a.metric[0].value.replace("%", ""))

def test_start(path):
    a = open_app(path)
    assert not a.exception and len(a.metric) == 1

def test_recency_raises_the_risk(path):
    a = open_app(path)
    low = pct(a.slider(key="recency").set_value(10).run())
    high = pct(a.slider(key="recency").set_value(300).run())
    assert high > low, f"{high} <= {low}"
```

Two more tests: one checks an **expected effect** (loyalty lowers the risk), the other the **guardrail**.

```python
def test_loyalty_lowers_the_risk(path):
    a = open_app(path)
    a.slider(key="recency").set_value(300).run()
    a.slider(key="satisfaction").set_value(2.0).run()
    without = pct(a)
    with_loyalty = pct(a.checkbox(key="loyalty").check().run())
    assert with_loyalty < without, f"{with_loyalty} >= {without}"

def test_guardrail(path):
    a = open_app(path)
    a.slider(key="satisfaction").set_value(1.5)
    a.number_input(key="orders").set_value(30)
    a.run()
    assert len(a.warning) == 1 and len(a.metric) == 0
```

```python
TESTS = [test_start, test_recency_raises_the_risk, test_loyalty_lowers_the_risk, test_guardrail]

def run_tests(path):
    for t in TESTS:
        try:
            t(path)
            print("OK    ", t.__name__)
        except AssertionError as e:
            print("FAILED", t.__name__, "-", e)

run_tests(path_v4)
```
<!--output-->
```text
OK     test_start
OK     test_recency_raises_the_risk
OK     test_loyalty_lowers_the_risk
OK     test_guardrail
```

**Step 3: a test that detects nothing is useless.** We break the application on purpose (the loyalty program is no longer passed to the model) and run the suite again: one test must turn red.

```python
broken = block(PART_A) + block(GUARD) + block(PART_B).replace("loyalty_program=int(loy)", "loyalty_program=0") + block(PART_C)
run_tests(write("app_broken.py", broken))
```
<!--output-->
```text
OK     test_start
OK     test_recency_raises_the_risk
FAILED test_loyalty_lowers_the_risk - 57.4 >= 57.4
OK     test_guardrail
```

Only the test that looks at loyalty detects this failure; without it, the broken application would have looked normal (it starts, it displays a number). A test is worth what it **checks**, not the fact that it runs.

### Application 7.4 — Measuring the effect of the cache on a pipeline (section 7.2.4)

**Goal.** Count the steps really run by a sales application with four steps, with and without a cache, then discover a pitfall of the cache.

**Step 1: the application and its counter.** Each step increments a counter; the environment variable `WITH_CACHE` chooses whether or not to decorate the functions.

```python
SALES_A = '''
    import os, sys
    import pandas as pd
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    cache = st.cache_data if os.environ.get("WITH_CACHE") == "1" else (lambda f: f)

    @cache
    def load(path):
        counters.steps["load"] += 1
        return pd.read_csv(path, parse_dates=["date"])

    @cache
    def filter_year(d, year):
        counters.steps["filter"] += 1
        return d[d["date"].dt.year == year]

    @cache
    def aggregate(d):
        counters.steps["aggregate"] += 1
        return d.set_index("date")["sales"].resample("W").sum()
'''
```

Then the screen: a year selector, a smoothing slider, and the chain of steps.

```python
SALES_B = '''
    year = st.selectbox("Year", [2023, 2024, 2025], index=2, key="year")
    window = st.slider("Smoothing (weeks)", 1, 12, 4, key="window")
    s = aggregate(filter_year(load(os.environ["APP_SALES"]), year))
    counters.steps["smooth"] += 1
    st.line_chart(s.rolling(window, min_periods=1).mean())
'''
write("app_sales.py", SALES_A, SALES_B)
```

**Step 2: the sequence of interactions.** Start, three slider moves, one change of year. The table gives, for each interaction, the steps that ran.

```python
STEPS = ["load", "filter", "aggregate", "smooth"]

def count_steps(with_cache):
    os.environ["WITH_CACHE"] = "1" if with_cache else "0"
    for k in STEPS: counters.steps[k] = 0
    a = AppTest.from_file(os.path.join(TMP, "app_sales.py"), default_timeout=60).run()
    rows, prev = [dict(counters.steps)], dict(counters.steps)
    for target, v in [("window", 2), ("window", 6), ("window", 9), ("year", 2024)]:
        if target == "window":
            a.slider(key="window").set_value(v).run()
        else:
            a.selectbox(key="year").select(v).run()
        rows.append({k: counters.steps[k] - prev[k] for k in STEPS}); prev = dict(counters.steps)
    return pd.DataFrame(rows, index=["start", "smoothing 2", "smoothing 6", "smoothing 9", "year 2024"])

for name, flag in [("without cache", False), ("with cache", True)]:
    t = count_steps(flag)
    print(name, "- total:", int(t.to_numpy().sum()))
    print(t.to_string())
```
<!--output-->
```text
without cache - total: 20
             load  filter  aggregate  smooth
start           1       1          1       1
smoothing 2     1       1          1       1
smoothing 6     1       1          1       1
smoothing 9     1       1          1       1
year 2024       1       1          1       1
with cache - total: 10
             load  filter  aggregate  smooth
start           1       1          1       1
smoothing 2     0       0          0       1
smoothing 6     0       0          0       1
smoothing 9     0       0          0       1
year 2024       0       1          1       1
```

**Step 3: the cache key pitfall.** `st.cache_data` recognizes a computation already done **from its arguments**, not from the content of the file. If the file changes but its path does not, the cache returns the old version. A version that also passes the file's **modification date** avoids the pitfall.

```python
write("app_stale.py", '''
    import os
    import pandas as pd
    import streamlit as st

    @st.cache_data
    def read(path):
        return pd.read_csv(path)

    @st.cache_data
    def read_versioned(path, version):
        return pd.read_csv(path)

    path = os.environ["TEST_CSV"]
    st.write(f"without version: {len(read(path))} rows")
    st.write(f"with version: {len(read_versioned(path, os.path.getmtime(path)))} rows")
''')
os.environ["TEST_CSV"] = os.path.join(TMP, "small.csv")
pd.DataFrame({"x": [1, 2, 3]}).to_csv(os.environ["TEST_CSV"], index=False)
a = AppTest.from_file(os.path.join(TMP, "app_stale.py"), default_timeout=60).run()
print("before the update:", [m.value for m in a.markdown])
pd.DataFrame({"x": range(10)}).to_csv(os.environ["TEST_CSV"], index=False)
os.utime(os.environ["TEST_CSV"], (2_000_000_000, 2_000_000_000))     # a different modification date, without waiting
print("after the update :", [m.value for m in a.run().markdown])
```
<!--output-->
```text
before the update: ['without version: 3 rows', 'with version: 3 rows']
after the update : ['without version: 3 rows', 'with version: 10 rows']
```

### Application 7.5 — Extending the mini reactive system (section 7.3.2)

**Goal.** Take the book's miniature again, check that it never computes the same node twice in a **diamond** graph, and that a node nobody asks for is **never** computed.

**Step 1: the miniature.** This is the book's code, in two blocks.

```python
class Node:
    """An input (f=None) or a computation that depends on other nodes."""
    active = None
    def __init__(self, f=None, value=None):
        self.f, self.value, self.valid = f, value, f is None
        self.readers = set()
    def __call__(self):
        if Node.active is not None:
            self.readers.add(Node.active)
        if not self.valid:
            before, Node.active = Node.active, self
            self.value, self.valid = self.f(), True
            Node.active = before
        return self.value
    def invalidate(self):
        self.valid = self.f is None
        readers, self.readers = self.readers, set()
        for n in readers:
            if n.valid:
                n.invalidate()
```

```python
OUTPUTS = []
def output(f):
    n = Node(f); OUTPUTS.append(n); return n
def set_input(n, value):
    if value != n.value:
        n.value = value
        n.invalidate()
def refresh():
    for s in OUTPUTS:
        if not s.valid:
            s()
```

**Step 2: a diamond.** The input `a` feeds two computations `b` and `c`, which both feed `d`, which is displayed. A fifth node, `unused`, depends on `a` but is read by nobody.

```python
calls = {k: 0 for k in "bcdu"}
a = Node(value=1)
def calc_b(): calls["b"] += 1; return a() + 1
def calc_c(): calls["c"] += 1; return a() * 2
b, c = Node(calc_b), Node(calc_c)
def calc_d(): calls["d"] += 1; return b() + c()
def calc_u(): calls["u"] += 1; return a() * 100
d, unused = output(calc_d), Node(calc_u)

refresh()
print("start        : d =", d.value, "| calls:", calls)
set_input(a, 5); refresh()
print("a becomes 5  : d =", d.value, "| calls:", calls)
set_input(a, 5); refresh()
print("a stays at 5 : d =", d.value, "| calls:", calls)
```
<!--output-->
```text
start        : d = 4 | calls: {'b': 1, 'c': 1, 'd': 1, 'u': 0}
a becomes 5  : d = 16 | calls: {'b': 2, 'c': 2, 'd': 2, 'u': 0}
a stays at 5 : d = 16 | calls: {'b': 2, 'c': 2, 'd': 2, 'u': 0}
```

Each computation of the diamond runs **once** per change, and `d` is not computed twice although it has two parents; `unused`, which nobody reads, is **never** computed (counter `u` at zero); finally, setting `a` to the same value again **triggers nothing**.

**What to do next.** Add a second output `e` that reads `b`: does a change of `a` recompute `b` once or twice? (Expected answer: once, because `b` is memoized.)

### Application 7.6 — Preparing to go live (sections 7.4.1 to 7.4.4 and 7.4.7)

**Goal.** Put the four basic practices to work: a configuration read from outside and **validated**, a log without values in the clear, pinned versions, a license inventory.

**Step 1: a configuration that fails clearly.** The function reads environment variables, applies default values and cleanly refuses an invalid value; we test it in four situations.

```python
def read_config(env):
    cfg = {"data": env.get("APP_DATA"), "threshold": env.get("APP_THRESHOLD", "0.1667")}
    if not cfg["data"]:
        raise ValueError("APP_DATA is missing: give the data file.")
    try:
        cfg["threshold"] = float(cfg["threshold"])
    except ValueError:
        raise ValueError(f"APP_THRESHOLD is invalid: {cfg['threshold']!r} is not a number.") from None
    if not 0 < cfg["threshold"] < 1:
        raise ValueError("APP_THRESHOLD must be strictly between 0 and 1.")
    return cfg

for name, env in [("valid", {"APP_DATA": "d.csv"}), ("missing file", {}), ("unreadable threshold", {"APP_DATA": "d.csv", "APP_THRESHOLD": "abc"}), ("threshold off limits", {"APP_DATA": "d.csv", "APP_THRESHOLD": "1.5"})]:
    try:
        print(f"{name:20s}: {read_config(env)}")
    except ValueError as e:
        print(f"{name:20s}: error - {e}")
```
<!--output-->
```text
valid               : {'data': 'd.csv', 'threshold': 0.1667}
missing file        : error - APP_DATA is missing: give the data file.
unreadable threshold: error - APP_THRESHOLD is invalid: 'abc' is not a number.
threshold off limits: error - APP_THRESHOLD must be strictly between 0 and 1.
```

**Step 2: a log without values in the clear, then its use.** The session identifier is hashed, the values are reduced to ranges; we then read the log to count the events.

```python
import hashlib, time
from collections import Counter

def log_event(path, event, session, **fields):
    row = {"ts": time.time(), "event": event,
           "session": hashlib.sha256(session.encode()).hexdigest()[:8], **fields}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def to_range(v, bounds):
    return next((f"<{b}" for b in bounds if v < b), f">={bounds[-1]}")

path = os.path.join(TMP, "log.jsonl")
rng = np.random.default_rng(0)
for i in range(40):
    r, p = int(rng.integers(0, 366)), float(rng.beta(1, 6))
    log_event(path, "simulation", f"session-{i % 7}", recency=to_range(r, [90, 180]), risk=to_range(p, [0.1, 0.3]))
log_event(path, "error", "session-3", type="input out of bounds")
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
print("events:", dict(Counter(l["event"] for l in rows)))
print("distinct sessions:", len({l["session"] for l in rows}))
print("risks by range:", dict(sorted(Counter(l.get("risk") for l in rows if l["event"] == "simulation").items())))
```
<!--output-->
```text
events: {'simulation': 40, 'error': 1}
distinct sessions: 7
risks by range: {'<0.1': 19, '<0.3': 15, '>=0.3': 6}
```

**Step 3: pinned versions and licenses.** A single table for both: the installed version (to be copied into `requirements.txt`) and the declared license, with a flag for so-called **copyleft** licenses (the GPL family), which deserve a careful reading before you distribute software.

```python
from importlib import metadata as md

def license_of(name):
    m = md.metadata(name)
    classes = [c.split("::")[-1].strip() for c in (m.get_all("Classifier") or []) if c.startswith("License ::")]
    field = (m.get("License") or "").strip().splitlines()
    return m.get("License-Expression") or " ; ".join(classes) or (field[0][:40] if field else "not declared")

names = ["streamlit", "lightgbm", "pandas", "numpy", "scikit-learn", "matplotlib"]
inv = pd.DataFrame({"version": [md.version(n) for n in names], "license": [license_of(n) for n in names]}, index=names)
inv["copyleft?"] = inv["license"].str.contains("GPL", case=False)
print(inv.to_string())
```
<!--output-->
```text
             version                                             license  copyleft?
streamlit     1.65.0                                          Apache-2.0      False
lightgbm       4.7.0                                                 MIT      False
pandas         3.0.6                                         BSD License      False
numpy          2.5.3  BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0      False
scikit-learn   1.9.1                                        BSD-3-Clause      False
matplotlib    3.11.2                  Python Software Foundation License      False
```

A "not declared" license does **not** mean "free of rights": it means that you must look for the information elsewhere (the project's repository, a `LICENSE` file).

### Application 7.7 — Application or API? (section 7.4.9)

**Goal.** Separate the model from the interface: a small prediction service (a function that receives a request and returns a response, with validation), then an application that no longer knows the model.

**Step 1: the service.** It loads the model **once**, validates the request, returns the probability and the **version** of the model. Errors are returned as a list, as an API would do.

```python
write("scoring_service.py", '''
    import os
    import numpy as np
    import churn_model as cm

    VERSION = "churn-2026.10"
    BOUNDS = {"recency_days": (0, 365), "orders_12m": (0, 60), "average_satisfaction": (1.0, 5.0),
              "support_tickets_12m": (0, 20), "loyalty_program": (0, 1)}
    _M = cm.train(os.environ["APP_DATA"])          # loaded only once, at import time

    def score(request):
        errors = [f"{k} outside {b}" for k, b in BOUNDS.items()
                  if k in request and request[k] is not None and not b[0] <= request[k] <= b[1]]
        errors += [f"unknown field: {k}" for k in request if k not in BOUNDS]
        if errors:
            return {"version": VERSION, "errors": errors}
        x = cm.profile(_M["median"], **{k: (np.nan if v is None else v) for k, v in request.items()})
        return {"version": VERSION, "probability": float(_M["model"].predict_proba(x)[:, 1][0]), "errors": []}
''')
import scoring_service as svc
for request in [{"recency_days": 300, "average_satisfaction": 2.0}, {"recency_days": 900}, {"color": "blue"}]:
    print(request, "->", svc.score(request))
```
<!--output-->
```text
{'recency_days': 300, 'average_satisfaction': 2.0} -> {'version': 'churn-2026.10', 'probability': 0.5735396712863174, 'errors': []}
{'recency_days': 900} -> {'version': 'churn-2026.10', 'errors': ['recency_days outside (0, 365)']}
{'color': 'blue'} -> {'version': 'churn-2026.10', 'errors': ['unknown field: color']}
```

**Step 2: an application that no longer embeds the model.** It sends the values typed in to the service and displays the response. We check that it displays **the same number** as the standalone application of application 7.1.

```python
write("app_client.py", '''
    import streamlit as st
    import scoring_service as svc

    st.title("Churn risk within 90 days (client of the service)")
    rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
    sat = st.slider("Average satisfaction", 1.0, 5.0, 4.0, 0.1, key="satisfaction")
    r = svc.score({"recency_days": rec, "average_satisfaction": sat})
    if r["errors"]:
        st.error("; ".join(r["errors"]))
        st.stop()
    st.metric("Churn probability", f"{100 * r['probability']:.1f}%")
    st.caption(f"Model {r['version']}")
''')
client = AppTest.from_file(os.path.join(TMP, "app_client.py"), default_timeout=120).run()
client.slider(key="recency").set_value(300).run()
client.slider(key="satisfaction").set_value(2.0).run()
standalone = AppTest.from_file(os.path.join(TMP, "app_v2.py"), default_timeout=120).run()
standalone.slider(key="recency").set_value(300).run()
standalone.slider(key="satisfaction").set_value(2.0).run()
print("client application    :", client.metric[0].value, client.caption[0].value)
print("standalone application:", standalone.metric[0].value)
```
<!--output-->
```text
client application    : 57.4% Model churn-2026.10
standalone application: 57.4%
```

Both display the same probability (the default values of the standalone application's other inputs equal the medians that the service uses for the features not entered). The interface has lost all knowledge of the model: we can change the model by changing only the **version** of the service.

**Step 3: the decision grid.** Four signs (section 7.4.9) turn the question "application or API?" into a simple rule that we apply to situations.

```python
signs = ["another program calls the model", "several teams or interfaces", "independent model updates", "availability required"]
situations = {
    "demo for the owner": [0, 0, 0, 0],
    "the website must display a score": [1, 0, 0, 0],
    "CRM software + website + application": [1, 1, 0, 0],
    "customer service tool, open all day": [0, 0, 1, 1],
}
def recommendation(v):
    n = sum(v)
    return "stay with the application" if n == 0 else "API to be considered" if n == 1 else "API recommended"
grid = pd.DataFrame(situations, index=signs).T
grid["recommendation"] = [recommendation(v) for v in situations.values()]
print(grid.to_string())
```
<!--output-->
```text
                                      another program calls the model  several teams or interfaces  independent model updates  availability required             recommendation
demo for the owner                                                  0                            0                          0                      0  stay with the application
the website must display a score                                    1                            0                          0                      0       API to be considered
CRM software + website + application                                1                            1                          0                      0            API recommended
customer service tool, open all day                                 0                            0                          1                      1            API recommended
```

The grid is deliberately simple: it does not replace judgment, but it forces you to **name** the signs before deciding.

## Exercises

### Exercise 7.1 ⭐ — Demo, prototype or product? (section 7.1.1)

Classify each situation as a **demo**, a **prototype** or a **product**, and say which requirement is still missing, according to the table of section 7.1.1: (a) a tool that twelve account managers open every morning; (b) a notebook in which the author moves the sliders in front of the owner; (c) a page that three pilot users try without the author.

### Exercise 7.2 ⭐⭐ — An absent combination (section 7.1.3)

With `customers_ml.csv`, count the customers who have both more than 10 orders over twelve months and more than 240 days since their last order. What can we conclude for a guardrail of the application? Propose a rule based on the **data** (a percentile), not on intuition.

### Exercise 7.3 ⭐⭐ — Reading the interval (section 7.1.4)

Program the 95% Wilson interval for an observed proportion of 20% and samples of 50, 200, 800 and 3,200 customers. Compute the width of each interval. How does it change when the number of customers is **multiplied by four**?

### Exercise 7.4 ⭐ — How many runs? (sections 7.2.1 and 7.2.2)

A Streamlit application contains a slider and a button, and a counter increments at each run of the script. The user opens the page, moves the slider three times and clicks the button twice. How many times did the script run? Check with `AppTest`.

### Exercise 7.5 ⭐⭐ — `cache_data` or `cache_resource`? (section 7.2.4)

For each of the following objects, choose `cache_data`, `cache_resource` or **no cache**, and justify your choice: (a) a sales DataFrame read from a file; (b) the trained model; (c) a connection to a database; (d) the list of values typed in by the current user; (e) the result of an aggregation that depends on the chosen year. Then demonstrate with a small application that modifying in place a DataFrame returned by `cache_data` does not modify the cache.

### Exercise 7.6 ⭐⭐ — Writing a test (section 7.2.5)

Write two tests for the application of application 7.2: (1) ticking "Satisfaction not available" disables the satisfaction slider; (2) for a recency of 300 days and a satisfaction of 2.0, the suggestion is "contact", whereas for 10 days and a satisfaction of 4.5 it is not.

### Exercise 7.7 ⭐⭐⭐ — The counter that stays at 1 (section 7.2.6)

The script below should count the clicks on a button, but however many times you click, it displays 1. Explain why, correct it with `st.session_state`, and show with `AppTest` that three clicks do give 3.

```python noexec
import streamlit as st
n = 0
if st.button("Add", key="add"):
    n += 1
st.write("clicks:", n)
```

### Exercise 7.8 ⭐ — Streamlit, Shiny or something else? (section 7.3.5)

For each situation, name the most suitable tool and say why: (a) showing the owner, this afternoon, the churn model written in Python; (b) a dashboard with fifteen interdependent filters, maintained by a team that works in R; (c) a system that must be called by the company's website.

### Exercise 7.9 ⭐⭐ — What is recomputed? (sections 7.3.1 and 7.3.2)

A graph contains the inputs `a` and `b`, the computations `c = f(a)` and `d = g(b, c)`, and two outputs: `s1` reads `d` and `s2` reads `c`. When only `b` changes, which nodes are recomputed? And when `a` changes? Predict, then check with the miniature of application 7.5.

### Exercise 7.10 ⭐⭐⭐ — Reading without depending (section 7.3.4)

Add to the miniature a function `isolate(node)` that returns the value of a node **without** creating a dependency (the equivalent of Shiny's `isolate()`). Show that an output that reads `x` directly is recomputed when `x` changes, and that an output that reads `x` through `isolate(x)` is not.

### Exercise 7.11 ⭐ — What should go in the log? (section 7.4.4)

For each of these fields, say whether it should be **kept as it is**, **hashed**, **reduced to a range** or **not logged**: (a) the timestamp; (b) the session identifier; (c) the recency typed in; (d) the identifier of the customer queried; (e) the version of the model; (f) the message of an exception; (g) the platform's API key.

### Exercise 7.12 ⭐⭐ — Choosing the text color (section 7.4.6)

For each color of the palette `{blue: #2a78d6, orange: #eb6834, aqua: #1baf7a, violet: #4a3aa7, red: #e34948}`, compute the contrast ratio of **white** text (#ffffff) and **black** text (#0b0b0b) on this background, then choose the better text color automatically. How many backgrounds reach the 4.5:1 threshold with their better text?

### Exercise 7.13 ⭐⭐ — Spotting the licenses to examine (section 7.4.7)

Write a function that, for a list of installed packages, returns those whose declared license is **not** in a list of permissive licenses (MIT, BSD, Apache, PSF, Zlib…). Apply it to ten packages of the environment. What are the **limits** of this automatic detection?

### Exercise 7.14 ⭐⭐⭐ — Application or API: the decision paper (section 7.4.9)

A team of forty advisers has been using the churn application for three months. The online sales department now asks for the **website** to display a score as well. Write, in one page, the decision paper: situation, signs present (grid of application 7.7), proposed architecture, what stays in the application, what moves to the service, and three risks to watch.

## Solutions

### Solution 7.1

- (a) **Product**: twelve users, every day. It needs **reliability**, **security** (access, secrets), **monitoring** and **maintenance**: a demo has none of these.
- (b) **Demo**: the author is there and knows what not to touch. The requirement is that the screen be **clear** and **honest** (assumptions, simulated data).
- (c) **Prototype**: the challenge is to be **usable without the author**, hence clear error messages, default values, bounds.

### Solution 7.2

```python
d = pd.read_csv("data/customers_ml.csv")
combo = (d.orders_12m > 10) & (d.recency_days > 240)
print("customers with > 10 orders AND > 240 days since the last one:", int(combo.sum()))
print("customers with > 10 orders:", int((d.orders_12m > 10).sum()), "| with > 240 days:", int((d.recency_days > 240).sum()))
print("99th percentile of the orders:", d.orders_12m.quantile(0.99))
```
<!--output-->
```text
customers with > 10 orders AND > 240 days since the last one: 2
customers with > 10 orders: 766 | with > 240 days: 2182
99th percentile of the orders: 17.0
```

Only **2** customers out of 12,000 combine the two, whereas 766 have more than 10 orders and 2,182 have gone more than 240 days without ordering: a very active customer has, almost always, ordered recently. A rule based on the data: **warn** when a value exceeds the observed 99th percentile, and when a **combination** has no representative in the dataset. The model has learned nothing about these zones; it **extrapolates** there.

### Solution 7.3

```python
def wilson(f, n, z=1.96):
    center = (f + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(f * (1 - f) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return center - half, center + half

width = {}
for n in (50, 200, 800, 3200):
    low, high = wilson(0.20, n)
    width[n] = high - low
    print(f"n = {n:4d}: [{100 * low:.1f}, {100 * high:.1f}]%, width {100 * width[n]:.1f} points")
print("ratio of the widths when n is multiplied by 4:", [round(float(width[a] / width[b]), 2) for a, b in [(50, 200), (200, 800), (800, 3200)]])
```
<!--output-->
```text
n =   50: [11.2, 33.0]%, width 21.8 points
n =  200: [15.0, 26.1]%, width 11.0 points
n =  800: [17.4, 22.9]%, width 5.5 points
n = 3200: [18.7, 21.4]%, width 2.8 points
ratio of the widths when n is multiplied by 4: [1.97, 1.99, 2.0]
```

The width is **divided by about 2** (from 1.97 to 2.00) when the sample is multiplied by 4, which is the $1/\sqrt{n}$ law: an estimate twice as precise costs four times as much data.

### Solution 7.4

```python
write("app_ex74.py", '''
    import os, sys
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    counters.runs = getattr(counters, "runs", 0) + 1
    v = st.slider("Value", 0, 10, 5, key="v")
    if st.button("Submit", key="b"):
        st.write("submitted", v)
''')
counters.runs = 0
a = AppTest.from_file(os.path.join(TMP, "app_ex74.py"), default_timeout=60).run()
for v in (2, 7, 9):
    a.slider(key="v").set_value(v).run()
for _ in range(2):
    a.button(key="b").click().run()
print("runs:", counters.runs)
```
<!--output-->
```text
runs: 6
```

One run at the start, plus one per interaction (three slider moves, two clicks): the script reruns at **every** interaction, whether the user changed a value or clicked.

### Solution 7.5

| Object | Choice | Justification |
|---|---|---|
| (a) sales DataFrame | `cache_data` | **data**: each caller receives their own copy, with no risk of one caller's changes reaching another |
| (b) trained model | `cache_resource` | a heavy, read-only **resource**, shared by everyone |
| (c) connection to a database | `cache_resource` | an object that cannot be copied; a single one for all users |
| (d) values typed in by the user | **no cache**: `st.session_state` | specific to one person; a shared cache would leak them |
| (e) aggregation for the chosen year | `cache_data` | a result that depends on arguments (the year); one result per year |

```python
write("app_ex75.py", '''
    import streamlit as st
    import pandas as pd

    @st.cache_data
    def table():
        return pd.DataFrame({"x": [1, 2, 3]})

    t = table()
    t.loc[0, "x"] = 99                  # in-place modification of the object received
    st.write("value read again from the cache:", int(table().loc[0, "x"]))
''')
a = AppTest.from_file(os.path.join(TMP, "app_ex75.py"), default_timeout=60).run()
print(a.markdown[0].value)
```
<!--output-->
```text
value read again from the cache: `1`
```

The value read again is still the original one: with `cache_data`, the caller works on a **copy**. With `cache_resource`, the modification would be visible to everyone.

### Solution 7.6

```python
def test_missing_satisfaction_box(path):
    a = AppTest.from_file(path, default_timeout=120).run()
    assert not a.slider(key="satisfaction").disabled
    a.checkbox(key="sat_na").check().run()
    assert a.slider(key="satisfaction").disabled

def test_suggestion(path):
    a = AppTest.from_file(path, default_timeout=120).run()
    a.slider(key="recency").set_value(300).run()
    a.slider(key="satisfaction").set_value(2.0).run()
    assert a.info[0].value == "Suggestion: contact."
    a.slider(key="recency").set_value(10).run()
    a.slider(key="satisfaction").set_value(4.5).run()
    assert "no priority contact" in a.info[0].value

for t in (test_missing_satisfaction_box, test_suggestion):
    t(path_v4)
    print("OK", t.__name__)
```
<!--output-->
```text
OK test_missing_satisfaction_box
OK test_suggestion
```

### Solution 7.7

The script **reruns** at every click: the ordinary variable `n` is created again at 0 on every run, then incremented by 1 when the button has just been clicked. So it can only be 0 or 1. The counter must be stored in `st.session_state`, which survives reruns.

```python
bug = '''
    import streamlit as st
    n = 0
    if st.button("Add", key="add"):
        n += 1
    st.write("clicks:", n)
'''
fixed = '''
    import streamlit as st
    if "n" not in st.session_state:
        st.session_state.n = 0
    if st.button("Add", key="add"):
        st.session_state.n += 1
    st.write("clicks:", st.session_state.n)
'''
for name, src in [("faulty version", bug), ("corrected version", fixed)]:
    a = AppTest.from_file(write("app_ex77.py", src), default_timeout=60).run()
    for _ in range(3):
        a.button(key="add").click().run()
    print(name, "->", a.markdown[-1].value)
```
<!--output-->
```text
faulty version -> clicks: `1`
corrected version -> clicks: `3`
```

### Solution 7.8

- (a) **Streamlit**: the model is in Python, this is a demo, one page is enough; it is the quickest tool to get started with.
- (b) **Shiny for R**: an R team, and interdependent filters, which the reactive graph handles naturally (each filter invalidates only what depends on it).
- (c) **Neither**: this need calls for a scoring **API** (chapter 4, section 4.2), called by a program and not by a person.

### Solution 7.9

When only `b` changes, only `d` depends on `b`: `d` and `s1` are recomputed; `c` and `s2` are **not**. When `a` changes, `c` is out of date, and therefore so are `d` (which reads `c`), `s1` and `s2`: everything is recomputed except `b` (an input).

```python
cnt = {k: 0 for k in "cd"} | {"s1": 0, "s2": 0}
ea, eb = Node(value=1), Node(value=1)
def f_c(): cnt["c"] += 1; return ea() + 1
nc = Node(f_c)
def f_d(): cnt["d"] += 1; return eb() + nc()
nd = Node(f_d)
OUTPUTS.clear()
def f_s1(): cnt["s1"] += 1; return nd()
def f_s2(): cnt["s2"] += 1; return nc()
output(f_s1); output(f_s2); refresh()
def after(name, target, v):
    before = dict(cnt); set_input(target, v); refresh()
    print(name, {k: cnt[k] - before[k] for k in cnt})
after("b changes:", eb, 5)
after("a changes:", ea, 5)
```
<!--output-->
```text
b changes: {'c': 0, 'd': 1, 's1': 1, 's2': 0}
a changes: {'c': 1, 'd': 1, 's1': 1, 's2': 1}
```

### Solution 7.10

It is enough to read the node while **suspending** the "active" node: with no current reader, no dependency is recorded.

```python
def isolate(n):
    before, Node.active = Node.active, None
    try:
        return n()
    finally:
        Node.active = before

OUTPUTS.clear()
x = Node(value=1)
runs = {"direct": 0, "isolated": 0}
def read_direct(): runs["direct"] += 1; return x()
def read_isolated(): runs["isolated"] += 1; return isolate(x)
output(read_direct); output(read_isolated); refresh()
set_input(x, 2); refresh()
set_input(x, 3); refresh()
print("runs after two changes of x:", runs, "(the start counts for 1)")
```
<!--output-->
```text
runs after two changes of x: {'direct': 3, 'isolated': 1} (the start counts for 1)
```

The output that reads `x` directly is recomputed at every change; the one that goes through `isolate` is computed only at the start, which is exactly what we want for a value "read at the moment of the click" (and not "followed all the time").

### Solution 7.11

| Field | Treatment | Why |
|---|---|---|
| (a) timestamp | **keep** | essential, no personal data |
| (b) session identifier | **hash** | lets us count the sessions without identifying anyone |
| (c) recency typed in | **range** | the exact value adds nothing to the monitoring |
| (d) identifier of the customer queried | **do not log** (or hash, with a written reason) | personal data; the log would become a sensitive file |
| (e) version of the model | **keep** | essential for interpreting an anomaly |
| (f) exception message | **keep, after checking** | useful for diagnosis, but it may contain paths or values |
| (g) API key | **never log** | a secret written in a log is a lost secret |

### Solution 7.12

```python
def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)

backgrounds = {"blue": "#2a78d6", "orange": "#eb6834", "aqua": "#1baf7a", "violet": "#4a3aa7", "red": "#e34948"}
rows = []
for name, f in backgrounds.items():
    b, n = contrast("#ffffff", f), contrast("#0b0b0b", f)
    rows.append((name, round(b, 2), round(n, 2), "white" if b >= n else "black", max(b, n) >= 4.5))
t = pd.DataFrame(rows, columns=["background", "white", "black", "better text", "≥ 4.5"]).set_index("background")
print(t.to_string())
print("backgrounds that reach 4.5 with their better text:", int(t["≥ 4.5"].sum()), "out of", len(t))
```
<!--output-->
```text
            white  black better text  ≥ 4.5
background                                 
blue         4.42   4.46       black  False
orange       3.20   6.15       black   True
aqua         2.82   6.99       black   True
violet       8.56   2.30       white   True
red          3.95   4.98       black   True
backgrounds that reach 4.5 with their better text: 4 out of 5
```

**Blue** narrowly fails with both texts (4.42 in white, 4.46 in black): in that case the **background must be darkened or lightened**. For orange, aqua and red, **black** text is the right choice, contrary to the intuition that calls for white on a bright color.

### Solution 7.13

```python
PERMISSIVE = ("MIT", "BSD", "APACHE", "PSF", "PYTHON SOFTWARE FOUNDATION", "ZLIB", "ISC", "0BSD", "CC0")

def to_examine(packages):
    """Packages whose declared license contains no word from the permissive list."""
    return {name: license_of(name) for name in packages if not any(p in license_of(name).upper() for p in PERMISSIVE)}

ten = ["streamlit", "lightgbm", "pandas", "numpy", "scikit-learn", "matplotlib", "certifi", "tqdm", "psutil", "protobuf"]
print({name: license_of(name) for name in ["certifi", "tqdm"]})
print("to examine:", to_examine(ten))
```
<!--output-->
```text
{'certifi': 'Mozilla Public License 2.0 (MPL 2.0)', 'tqdm': 'MPL-2.0 AND MIT'}
to examine: {'certifi': 'Mozilla Public License 2.0 (MPL 2.0)'}
```

`certifi` (MPL-2.0) is indeed flagged. But `tqdm`, whose license is `MPL-2.0 AND MIT`, **is not**: the word "MIT" is enough to let it through. This is the first limit: the detection relies on **free text** that each project fills in its own way, and a **compound** license containing a permissive word wrongly passes. The other limits: a "not declared" license is flagged but not resolved; a package's license says nothing about that of **its dependencies**, nor about that of the **data** and the **model**. The tool sorts, it does not judge.

### Solution 7.14

An acceptable paper contains the following elements.

- **Situation.** Forty advisers have been using the application for three months; the online sales department wants a score on the website.
- **Signs present.** *Another program calls the model* (the website) and *several interfaces*: two signs out of four, hence "API recommended" with the grid of application 7.7. Availability will become a requirement as soon as the website depends on the service.
- **Architecture.** A **prediction service** (an API) loads a **versioned** model; the advisers' application and the website are two **clients** of it.
- **Stays in the application.** The interface, the explanations displayed, the suggestion and the warning about combinations never seen before.
- **Moves to the service.** The loading of the model, the **validation of requests**, the version, the **log** and the monitoring.
- **Three risks.** (1) A website that calls the service with out-of-range or missing values: the validation must answer with a clear error. (2) A **drift** of the data (chapter 4, section 4.7) that degrades the model without anyone seeing it. (3) **Downtime** of the service which, with no fallback planned, leaves the website unable to display a score: plan a default behavior.
