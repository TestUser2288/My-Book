# Chapter 4: MLOps — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** go back, step by step and with the code, over what the book only summarized (a set of tests, a scoring API, a canary deployment with rollback, a log and late labels, orchestration, experiment tracking, a quality gate, a simulated month of production) and end with a **complete chain** from end to end; the **exercises** are solved at the end. Read it **from top to bottom**: the objects created in the "Setup" section are used everywhere. Everything runs **offline and inside the Python process** (the API is queried by a test client, experiments are tracked in a temporary SQLite database); the examples of Docker, Kubernetes, Airflow or GitHub Actions are not executed (see the book). The data are those of the book: `customers_ml.csv`, the customers of a simulated shop, with 90-day churn, `churn_90d`, as the target.

## Setup

A single cell loads the libraries, the data, the split into three sets (60% training, 20% test, 20% "production pool") and the chapter's two models. The utility functions (`load_data`, `model_v1`, `model_v2`, `psi`, `week`, `create_app`, `MiniOrchestrator`...) are in `build/tools_ch04.py`; their code is the one whose principle the book describes. A temporary folder `WORK` receives every file we create; it is **deleted at the end**. The columns `spend_6m`, `true_segment` and `orders_after_target` are **never** features.

```python
import atexit, hashlib, json, math, os, shutil, sys, tempfile, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.metrics import roc_auc_score
from tools_ch04 import load_data, model_v1, model_v2, hash_file, psi, week, create_app, row_json, MiniOrchestrator

WORK = tempfile.mkdtemp(prefix="wb04_", dir=os.environ.get("TMPDIR"))
atexit.register(shutil.rmtree, WORK, ignore_errors=True)
d = load_data()
v1, v2 = model_v1(d), model_v2(d)
Xtr, Xte, Xpool, ytr, yte = d["Xtr"], d["Xte"], d["Xpool"], d["ytr"], d["yte"].to_numpy()
COLUMNS = list(d["X"].columns)
s1_te, s2_te = v1.predict_proba(Xte)[:, 1], v2.predict_proba(Xte)[:, 1]
print(len(Xtr), "training customers,", len(Xte), "test customers,", len(Xpool), "in the pool; test AUC:",
      round(roc_auc_score(yte, s1_te), 3), "(v1),", round(roc_auc_score(yte, s2_te), 3), "(v2)")
```
<!--output-->
```text
7200 training customers, 2400 test customers, 2400 in the pool; test AUC: 0.867 (v1), 0.893 (v2)
```

```python hide
def NUM(key, value):
    print("NUM", key, value)
```

## Applications

### Application 4.1 — A set of tests for a batch of data

*Section 4.1 of the book.* **Goal**: write the tests that protect the model, try them on realistic **incidents**, and discover that range tests alone are never enough.

**Step 1: the fingerprint of a training run.** Before testing anything, we record what would let us redo the training: the hash of the data, the configuration, the versions.

```python
import platform, sklearn
fingerprint = {"data": hash_file("data/customers_ml.csv"), "config": {"seed": 0, "test_share": 0.4},
               "python": platform.python_version(), "sklearn": sklearn.__version__, "pandas": pd.__version__}
print(json.dumps(fingerprint))
```
<!--output-->
```text
{"data": "97dda0f4b5f2", "config": {"seed": 0, "test_share": 0.4}, "python": "3.13.3", "sklearn": "1.9.1", "pandas": "3.0.6"}
```

**Step 2: the tests.** A test is a function that returns true or false. We write five of them: the schema, the ranges, the absence of any forbidden column, independence from the order of the rows, and the **stability of the distribution** (the PSI of each numeric feature, relative to the training set, stays below 0.25).

```python
FORBIDDEN = {"churn_90d", "orders_after_target", "true_segment", "spend_6m", "customer_id"}

def check(batch, model):
    res = {"schema": list(batch.columns) == COLUMNS, "no forbidden column": not (FORBIDDEN & set(batch.columns))}
    if not res["schema"]:
        return {**res, "ranges": None, "row order": None, "distribution": None}              # no point in going further
    res["ranges"] = bool(batch["age"].between(18, 100).all() and batch["promo_share"].dropna().between(0, 1).all()
                         and batch["recency_days"].between(0, 365).all())
    p = model.predict_proba(batch)[:, 1]
    m = batch.sample(frac=1, random_state=0)                                                 # same customers, another order
    res["row order"] = bool(np.allclose(pd.Series(model.predict_proba(m)[:, 1], index=m.index).loc[batch.index], p))
    res["distribution"] = bool(max(psi(Xtr[c], batch[c]) for c in d["num"]) < 0.25)
    return res
```

**Step 3: four batches.** One valid batch, then three incidents: the promotion share sent as a percentage, the recency sent **in weeks**, a column that disappears from the export.

```python
batches = {"valid": Xte,
           "promo share in %": Xte.assign(promo_share=Xte["promo_share"] * 100),
           "recency in weeks": Xte.assign(recency_days=Xte["recency_days"] // 7),
           "missing column": Xte.drop(columns=["city"])}
tab = pd.DataFrame({name: check(batch, v2) for name, batch in batches.items()}).T
print(tab.map(lambda v: "—" if v is None else ("yes" if v else "NO")).to_string())
```
<!--output-->
```text
                 schema no forbidden column ranges row order distribution
valid               yes                 yes    yes       yes          yes
promo share in %    yes                 yes     NO       yes           NO
recency in weeks    yes                 yes    yes       yes           NO
missing column       NO                 yes      —         —            —
```

**Reading the result.** The valid batch passes every test. The **promotion share as a percentage** is stopped both by the range test and by the distribution test. The **recency in weeks** is the instructive case: the values (from 0 to 52) stay **inside the allowed range** (from 0 to 365); only the distribution test sees it. As for the missing column, it is stopped at the schema, before any computation.

```python hide
assert tab.loc["valid"].all() and not tab.loc["promo share in %", "ranges"] and tab.loc["recency in weeks", "ranges"] and not tab.loc["recency in weeks", "distribution"]
assert not tab.loc["missing column", "schema"]
```

**Going further.** Add a **non-regression** test (the AUC on the test set must not fall below 0.85) and a **behavior** test: with an identical profile, a customer who returns more products must not have a lower risk under the logistic regression `v1`. Which test would fail if we replaced `v1` with a model trained on shuffled labels?

### Application 4.2 — A scoring API, from the request to the error

*Section 4.2 of the book.* **Goal**: serve `v2` through an API, check parity with the offline prediction, provoke errors, and measure the order of magnitude of the latency.

**Step 1: the service.** We save the model, build the application, and query it with a test client (no network port is opened).

```python
from fastapi.testclient import TestClient
path_v2 = os.path.join(WORK, "churn_v2.joblib"); joblib.dump(v2, path_v2)
api = TestClient(create_app(path_v2, COLUMNS, version="2.0.0"))
customer = row_json(Xte.iloc[0])
print(api.get("/health").json())
r = api.post("/predict", json=customer)
print(r.status_code, r.json(), "| offline:", round(float(v2.predict_proba(Xte.iloc[[0]])[0, 1]), 4))
```
<!--output-->
```text
{'status': 'ok', 'version': '2.0.0'}
200 {'probability': 0.0049, 'version': '2.0.0'} | offline: 0.0049
```

**Step 2: parity on a batch.** We send 100 customers to `/predict_batch` and compare with the probabilities computed directly.

```python
batch = [row_json(Xte.iloc[i]) for i in range(100)]
resp = np.array(api.post("/predict_batch", json=batch).json()["probabilities"])
gap = np.abs(resp - v2.predict_proba(Xte.iloc[:100])[:, 1]).max()
print("largest gap between the API and the model:", round(float(gap), 5))
```
<!--output-->
```text
largest gap between the API and the model: 5e-05
```

The difference comes only from the **rounding to 4 decimals** of the JSON response (the gap cannot exceed $0.5\times10^{-4}$).

**Step 3: provoking errors.** Four invalid requests: an age out of range, a missing field, a wrong type, a fraction outside $[0,1]$. For each one, we print the status code and the field it points to.

```python
attempts = {"age of 17": {**customer, "age": 17}, "missing city": {k: v for k, v in customer.items() if k != "city"},
            "age in words": {**customer, "age": "twenty"}, "promo share of 90": {**customer, "promo_share": 90}}
for name, body in attempts.items():
    e = api.post("/predict", json=body)
    err = e.json()["detail"][0]
    print(f"{name:18s}→ {e.status_code} · field {err['loc'][-1]:12s} · {err['type']}")
```
<!--output-->
```text
age of 17         → 422 · field age          · greater_than_equal
missing city      → 422 · field city         · missing
age in words      → 422 · field age          · int_parsing
promo share of 90 → 422 · field promo_share  · less_than_equal
```

**Step 4: latency.** We time 200 calls in a row. The durations depend on the machine: we do not print their values, only whether the **service objective** (95% of the responses under 500 ms, very generous for this test) is met; the percentile of the latency is computed by `np.percentile`.

```python
durations = []
for i in range(200):
    t0 = time.perf_counter(); api.post("/predict", json=row_json(Xte.iloc[i])); durations.append(time.perf_counter() - t0)
p50, p95 = np.percentile(durations, [50, 95])
print("p95 under 500 ms:", bool(p95 < 0.5), "| p95 larger than the median:", bool(p95 >= p50))
```
<!--output-->
```text
p95 under 500 ms: True | p95 larger than the median: True
```

**Questions.** (a) Why does the response contain only the probability and the version, and not the list of features? (b) What would happen if the model were reloaded **at every request**? (c) A customer is sent with `"device": null`: is the request accepted? Why? *(Answers: (a) to minimize what goes out (security, 4.6); (b) loading costs far more than predicting, which is why the model is loaded once, at startup; (c) yes, `device` is optional in the contract, and the model handles the missing value.)*

### Application 4.3 — A canary deployment with automatic rollback

*Section 4.2 of the book.* **Goal**: simulate a canary week in which the new version has a **defect** in its data preparation, spot the defect with an indicator, and roll back by changing the alias.

**Step 1: routing.** Each customer is sent to the "champion" or the "canary" version by the hash of their identifier; we check that the actual share is close to the announced one.

```python
def in_canary(customer_id, canary_share):
    return int(hashlib.sha256(str(customer_id).encode()).hexdigest(), 16) % 100 < canary_share

def served_version(customer_id, canary_share, alias):
    return alias["canary"] if in_canary(customer_id, canary_share) else alias["champion"]

alias = {"champion": "1.0.0", "canary": "2.0.0"}
served = np.array([served_version(i, 10, alias) for i in range(len(Xpool))])
print("share actually served by the canary:", f"{100 * (served == '2.0.0').mean():.1f}% (announced: 10%)")
```
<!--output-->
```text
share actually served by the canary: 10.4% (announced: 10%)
```

**Step 2: a week of traffic.** Every day, 2,000 customers are drawn (with replacement) from the pool. The champion (`v1`) answers the customers routed to it; the canary (`v2`) answers the others. **From day 4 on**, a bug introduced by the team makes the canary receive the recency **in weeks** (as in 4.1). The indicator we monitor is the gap between the mean score of the canary and that of the champion; the rule: if the gap exceeds 0.03 **two days in a row**, we roll back.

```python
rng = np.random.default_rng(42)
rows, alert_yesterday = [], False
for day in range(1, 8):
    idx = rng.integers(0, len(Xpool), 2000)
    batch = Xpool.iloc[idx]
    is_canary = np.array([in_canary(i, 10) for i in idx])
    canary_model = v2 if alias["canary"] == "2.0.0" else v1                                  # what the alias points to
    batch_c = batch[is_canary]
    if day >= 4 and canary_model is v2:
        batch_c = batch_c.assign(recency_days=batch_c["recency_days"] / 7)                    # the bug of version 2
    m_champ = v1.predict_proba(batch[~is_canary])[:, 1].mean()
    m_can = canary_model.predict_proba(batch_c)[:, 1].mean()
    gap = abs(m_can - m_champ)
    alert = bool(gap > 0.03)
    if alert and alert_yesterday and canary_model is v2:
        alias["canary"] = "1.0.0"                                                           # rollback: we move the alias
    rows.append((day, round(100 * is_canary.mean(), 1), round(m_champ, 3), round(m_can, 3), round(gap, 3), alert, alias["canary"]))
    alert_yesterday = alert
print(pd.DataFrame(rows, columns=["day", "% canary", "champion score", "canary score", "gap", "alert", "canary alias after"]).to_string(index=False))
```
<!--output-->
```text
 day  % canary  champion score  canary score   gap  alert canary alias after
   1       9.8           0.138         0.136 0.002  False              2.0.0
   2       9.4           0.141         0.136 0.005  False              2.0.0
   3      10.8           0.144         0.124 0.020  False              2.0.0
   4       9.9           0.137         0.053 0.083   True              2.0.0
   5      10.1           0.132         0.063 0.069   True              1.0.0
   6       9.6           0.129         0.148 0.019  False              1.0.0
   7      10.8           0.130         0.149 0.020  False              1.0.0
```

```python hide
tab_canary = pd.DataFrame(rows, columns=["day", "pct", "champ", "can", "gap", "alert", "alias"])
rollback_day = int(tab_canary.loc[tab_canary["alias"] == "1.0.0", "day"].min())
NUM("rollback_day", rollback_day)
assert rollback_day in (5, 6) and not tab_canary.loc[:2, "alert"].any()
```
<!--output-->
```text
NUM rollback_day 5
```

**Reading the result.** For the first three days, the gap is of the order of the sampling noise (the canary sees only about 200 customers a day): no alert. On day 4, the bug makes the canary's mean score collapse; a single alert may be noise, **two days in a row** is a signal, and the alias is moved back to version 1 on day 5. On the following days, every customer is served by the champion: the service was never interrupted and **no code was changed**.

**Going further.** (1) Replace the rule "0.03 two days in a row" with "0.02 on a single day": how many false alarms do you get before day 4 over 200 simulated histories? (2) Lower the canary's share to 2%: is the bug still detected, and in how many days? Relate the answer to the calculation of the number of customers needed given in the book.

### Application 4.4 — The prediction log and the late labels

*Section 4.3 of the book.* **Goal**: log sixty days of predictions, measure performance **as the labels arrive**, and compare it with the estimate made without labels.

**Step 1: logging.** Every day, 40 customers from the pool ask for a score. The service writes one JSON line per prediction: identifier, day, version, probability, a few inputs to monitor.

```python
def log_prediction(file, pred_id, day, customer, proba, version):
    line = {"id": pred_id, "day": day, "version": version, "proba": round(proba, 4),
            "inputs": {k: customer[k] for k in ("recency_days", "average_satisfaction", "promo_share")}}
    with open(file, "a") as f:
        f.write(json.dumps(line) + "\n")

log_file = os.path.join(WORK, "log.jsonl")
sp = v2.predict_proba(Xpool)[:, 1]
for i in range(len(Xpool)):
    log_prediction(log_file, i, i // 40, row_json(Xpool.iloc[i]), float(sp[i]), "2.0.0")
log = pd.read_json(log_file, lines=True)
print(len(log), "lines over", log["day"].nunique(), "days; columns:", list(log.columns))
```
<!--output-->
```text
2400 lines over 60 days; columns: ['id', 'day', 'version', 'proba', 'inputs']
```

**Step 2: the labels arrive 90 days later.** We define a function that matches the log with the labels available **on a given observation date** (only predictions at least 90 days old have their label) and returns the AUC with a bootstrap confidence interval.

```python
labels = pd.Series(d["ypool"])
rng = np.random.default_rng(1)

def performance_on_date(obs, rep=300):
    mature = log[log["day"] + 90 <= obs]
    y_m, p_m = labels.loc[mature["id"]].to_numpy(), mature["proba"].to_numpy()
    bs = [roc_auc_score(y_m[k], p_m[k]) for k in (rng.integers(0, len(y_m), len(y_m)) for _ in range(rep))]
    return len(mature), roc_auc_score(y_m, p_m), *np.percentile(bs, [2.5, 97.5])

dates = [100, 110, 120, 130, 140, 150]
res = pd.DataFrame([(o, *performance_on_date(o)) for o in dates], columns=["observation day", "labeled", "AUC", "low", "high"])
res["width"] = res["high"] - res["low"]
print(res.round(3).to_string(index=False))
```
<!--output-->
```text
 observation day  labeled   AUC   low  high  width
             100      440 0.884 0.834 0.925  0.092
             110      840 0.871 0.837 0.904  0.067
             120     1240 0.874 0.849 0.897  0.048
             130     1640 0.874 0.849 0.898  0.049
             140     2040 0.881 0.858 0.899  0.041
             150     2400 0.888 0.871 0.907  0.036
```

```python hide
first = res.loc[res["width"] < 0.06, "observation day"].min()
NUM("first_date", int(first)); NUM("width_100", round(res.loc[0, "width"], 3)); NUM("width_150", round(res.loc[5, "width"], 3))
assert res["width"].is_monotonic_decreasing or res.loc[0, "width"] > res.loc[5, "width"]
```
<!--output-->
```text
NUM first_date 120
NUM width_100 0.092
NUM width_150 0.036
```

**Reading the result.** The interval narrows as predictions mature: from a width of 0.092 on day 100 to 0.036 on day 150; we have an interval narrower than 0.06 from day 120 on. **This is the delay of the real metric**: a model deployed on day 0 can be judged reliably only after more than three months.

**Step 3: the estimate without labels, week by week.** We compare the expected precision of the flagged customers (score of at least 0.30; the mean of their probabilities) with the precision actually observed **once all the labels have arrived**.

```python
log["churned"] = labels.loc[log["id"]].to_numpy()
log["week"] = log["day"] // 7
flagged = log[log["proba"] >= 0.30]
by_week = flagged.groupby("week").agg(flagged=("proba", "size"), expected=("proba", "mean"), actual=("churned", "mean")).round(3)
print(by_week.to_string())
```
<!--output-->
```text
      flagged  expected  actual
week                           
0          34     0.606   0.618
1          40     0.601   0.500
2          35     0.631   0.657
3          42     0.609   0.786
4          34     0.623   0.500
5          41     0.581   0.561
6          44     0.637   0.477
7          42     0.626   0.643
8          29     0.601   0.621
```

**Question.** The columns `expected` and `actual` vary from one week to the next; is the gap between them larger than what chance explains with about forty flagged customers? Compute the standard error $\sqrt{p(1-p)/n}$ for one week and compare. *(With $p\approx0.6$ and $n\approx40$, the standard error is about 0.08: gaps of 5 to 15 points prove nothing. Only weeks 3 and 6, with 18 and 16 points, slightly exceed two standard errors, one upward and the other downward: over nine weeks, that deserves a look, not an alarm.)*

### Application 4.5 — Orchestrating a training pipeline

*Sections 4.4 and 4.1 of the book.* **Goal**: declare the graph "load → validate → train → evaluate → publish" in the mini-orchestrator, observe retries, skipped tasks and backfilling, and check that publishing is idempotent.

**Step 1: the tasks.** Each run ("logical day") trains a logistic regression on a snapshot of the training data. Two incidents are scheduled: on day 1, loading fails twice (a transient outage); on day 2, the snapshot is **truncated** (150 customers instead of 3,000), too small to give a good model. Publishing writes to a JSON registry by **updating by key** (idempotent).

```python
ORCH = os.path.join(WORK, "orch"); os.makedirs(ORCH, exist_ok=True)
registry_json = os.path.join(ORCH, "registry.json")
TRUNCATED, OUTAGES, attempts_made, trained = {2}, {1: 2}, {}, {}

def snapshot(day):
    n = 150 if day in TRUNCATED else 3000
    return Xtr.sample(n, random_state=day)

orch = MiniOrchestrator(retries=2)

@orch.task("load")
def load(day):
    attempts_made[day] = attempts_made.get(day, 0) + 1
    if attempts_made[day] <= OUTAGES.get(day, 0):
        raise ConnectionError("warehouse unreachable")
    snapshot(day).to_csv(os.path.join(ORCH, f"snap_{day}.csv"))

@orch.task("validate", depends_on=["load"])
def validate(day):
    assert len(pd.read_csv(os.path.join(ORCH, f"snap_{day}.csv"))) >= 1000, "snapshot too small"

@orch.task("train", depends_on=["validate"])
def train(day):
    snap = pd.read_csv(os.path.join(ORCH, f"snap_{day}.csv"), index_col=0)
    trained[day] = model_v1(dict(d, Xtr=snap, ytr=ytr.loc[snap.index]))

@orch.task("evaluate", depends_on=["train"])
def evaluate(day):
    auc = roc_auc_score(yte, trained[day].predict_proba(Xte)[:, 1])
    assert auc >= 0.85, f"AUC {auc:.3f} below the threshold"

@orch.task("publish", depends_on=["evaluate"])
def publish(day):
    reg = json.load(open(registry_json)) if os.path.exists(registry_json) else {}
    reg[str(day)] = {"auc": round(roc_auc_score(yte, trained[day].predict_proba(Xte)[:, 1]), 4)}       # key = day: overwrites, does not append
    json.dump(reg, open(registry_json, "w"))
```

**Step 2: four days of runs.**

```python
states = {j: orch.run(j) for j in range(4)}
print(pd.DataFrame(states).T.to_string())
orch_log = pd.DataFrame(orch.log, columns=["day", "task", "attempt", "state"])
print(orch_log[(orch_log["day"] == 1) & (orch_log["task"] == "load")].to_string(index=False))
```
<!--output-->
```text
  load validate    train evaluate  publish
0   ok       ok       ok       ok       ok
1   ok       ok       ok       ok       ok
2   ok   failed  skipped  skipped  skipped
3   ok       ok       ok       ok       ok
 day task  attempt                    state
   1 load        1 failed (ConnectionError)
   1 load        2 failed (ConnectionError)
   1 load        3                       ok
```

**Reading the result.** Day 1 succeeded in spite of the outage (three attempts for `load`); day 2 is stopped by the validation (**no retry can fix** a snapshot that is too small) and the three tasks that follow are skipped: no model trained on 150 customers was published.

**Step 3: fix and backfill.** The source is repaired. We rerun day 2 **only**; then, to check idempotence, we replay **all** the days and look at the registry.

```python
TRUNCATED.clear()
print("day 2 after the fix:", orch.run(2))
before = json.load(open(registry_json))
for j in range(4):
    orch.run(j)
after = json.load(open(registry_json))
print("registry keys:", sorted(after), "| identical after a full replay:", before == after)
```
<!--output-->
```text
day 2 after the fix: {'load': 'ok', 'validate': 'ok', 'train': 'ok', 'evaluate': 'ok', 'publish': 'ok'}
registry keys: ['0', '1', '2', '3'] | identical after a full replay: True
```

```python hide
assert sorted(after) == ["0", "1", "2", "3"] and before == after
```

**Going further.** Replace the publishing task with a version that **appends** a line to a file at each call: replay the four days and count the lines. Which design rule of the book (4.4) does this illustrate?

### Application 4.6 — Tracking a hyperparameter search with MLflow

*Section 4.5 of the book.* **Goal**: record six runs, choose by **cross-validation**, register two versions in the registry, move an alias, and trace the chain back to the hash of the data.

**Step 1: the tracking store** (a temporary SQLite database) and the function that records a run. The model is saved in the `skops` format, which requires us to **declare** the types we accept to reload.

```python
import logging, mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.base import clone
from sklearn.model_selection import cross_val_score
logging.getLogger("mlflow").setLevel(logging.ERROR)
APPROVED = ["numpy.dtype", "functools.partial", "sklearn.utils.validation.check_array",
            "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"]
mlflow.set_tracking_uri(f"sqlite:///{WORK}/mlflow.db")
mlflow.create_experiment("search", artifact_location=f"file://{WORK}/artifacts"); mlflow.set_experiment("search")

def record_run(name, model, params):
    with mlflow.start_run(run_name=name):
        mlflow.log_params({**params, "seed": 0, "data_hash": hash_file("data/customers_ml.csv")})
        mlflow.log_metric("auc_cv", cross_val_score(model, Xtr, ytr, cv=3, scoring="roc_auc").mean())
        mlflow.log_metric("auc_test", roc_auc_score(yte, model.fit(Xtr, ytr).predict_proba(Xte)[:, 1]))
        mlflow.sklearn.log_model(model, name="model", skops_trusted_types=APPROVED)
```

**Step 2: six runs drawn at random** from a grid (learning rate × maximum number of leaves).

```python
grid = [(lr, nl) for lr in (0.03, 0.05, 0.1, 0.2) for nl in (7, 15, 31)]
choice = np.random.default_rng(0).choice(len(grid), 6, replace=False)
for k in choice:
    lr, nl = grid[k]
    record_run(f"hgb lr={lr} leaves={nl}", clone(v2).set_params(clf__learning_rate=lr, clf__max_leaf_nodes=nl),
               {"clf__learning_rate": lr, "clf__max_leaf_nodes": nl})
runs = mlflow.search_runs(experiment_names=["search"], order_by=["metrics.auc_cv DESC"])
print(runs[["tags.mlflow.runName", "metrics.auc_cv", "metrics.auc_test"]].round(4).rename(columns=lambda c: c.split(".")[-1]).to_string(index=False))
```
<!--output-->
```text
              runName  auc_cv  auc_test
 hgb lr=0.05 leaves=7  0.8953    0.9044
 hgb lr=0.03 leaves=7  0.8932    0.9005
hgb lr=0.05 leaves=15  0.8930    0.9023
hgb lr=0.05 leaves=31  0.8907    0.8977
hgb lr=0.03 leaves=31  0.8901    0.8952
 hgb lr=0.1 leaves=15  0.8879    0.9000
```

**Step 3: the registry.** We register the best and the second-best run as versions 1 and 2 of the model `churn_hgb`, give the alias `champion` to version 1 and `challenger` to version 2, promote the challenger, then roll back.

```python
reg = MlflowClient()
v_a = mlflow.register_model(f"runs:/{runs.loc[0, 'run_id']}/model", "churn_hgb").version
v_b = mlflow.register_model(f"runs:/{runs.loc[1, 'run_id']}/model", "churn_hgb").version
reg.set_registered_model_alias("churn_hgb", "champion", v_a); reg.set_registered_model_alias("churn_hgb", "challenger", v_b)
aliases = lambda: {a: reg.get_model_version_by_alias("churn_hgb", a).version for a in ("champion", "challenger")}
print("start    :", aliases())
reg.set_registered_model_alias("churn_hgb", "champion", v_b); print("promotion:", aliases())
reg.set_registered_model_alias("churn_hgb", "champion", v_a); print("rollback :", aliases())
```
<!--output-->
```text
start    : {'champion': 1, 'challenger': 2}
promotion: {'champion': 2, 'challenger': 2}
rollback : {'champion': 1, 'challenger': 2}
```

**Step 4: tracing the chain back.** Starting from the alias `champion`, we find the run, its parameters and the hash of the data; we compare that hash with the one of the current file, and check that the model reloaded through the alias gives the same probabilities as the run's model.

```python
vc = reg.get_model_version_by_alias("churn_hgb", "champion")
run = reg.get_run(vc.run_id)
print("parameters:", {k: v for k, v in run.data.params.items() if k.startswith("clf")}, "| identical data:",
      run.data.params["data_hash"] == hash_file("data/customers_ml.csv"))
loaded = mlflow.sklearn.load_model("models:/churn_hgb@champion")
print("largest gap with the run's model:", float(np.abs(loaded.predict_proba(Xte)[:, 1] - mlflow.sklearn.load_model(f"runs:/{vc.run_id}/model").predict_proba(Xte)[:, 1]).max()))
```
<!--output-->
```text
parameters: {'clf__learning_rate': '0.05', 'clf__max_leaf_nodes': '7'} | identical data: True
largest gap with the run's model: 0.0
```

```python hide
assert aliases() == {"champion": int(v_a), "challenger": int(v_b)} and run.data.params["data_hash"] == hash_file("data/customers_ml.csv")
assert runs.loc[0, "metrics.auc_test"] == runs["metrics.auc_test"].max()
```

**Questions.** (a) Is the best run in cross-validation also the best on the test set? If it were not, which one should we believe, and why? (b) What is still missing from this chain for the run to be **fully** reproducible (4.1)? *(Answers: (a) yes, here; if the two disagreed, we would believe cross-validation, because the test set is there to judge **once**; (b) the version of the code (the commit number) and that of the environment, which should be added as tags of the run.)*

### Application 4.7 — A quality gate, a "continuous integration" and a protected service

*Section 4.6 of the book.* **Goal**: write the gate that decides whether a candidate is published, run it the way a CI tool would (a program whose **exit code** says whether all is well), load the configuration from the environment, and protect an API with a key and a rate limit.

**Step 1: the gate.** A candidate is published if it reaches a floor **and** does not regress relative to the champion.

```python
def quality_gate(candidate, champion, batch, y, floor=0.85, tolerance=0.005):
    auc_c, auc_p = (roc_auc_score(y, m.predict_proba(batch)[:, 1]) for m in (candidate, champion))
    verdicts = {f"AUC ≥ {floor}": auc_c >= floor, f"regression ≤ {tolerance}": auc_c >= auc_p - tolerance}
    return all(verdicts.values()), round(auc_c, 3), verdicts

weak = model_v1(dict(d, Xtr=Xtr.iloc[:300], ytr=ytr.iloc[:300]))                         # trained on 300 customers only
for name, cand in [("boosting (v2)", v2), ("logistic on 300 customers", weak)]:
    ok, auc, verdicts = quality_gate(cand, v1, Xte, yte)
    print(f"{name:26s} AUC {auc} → {'published' if ok else 'REJECTED'}  {verdicts}")
```
<!--output-->
```text
boosting (v2)              AUC 0.893 → published  {'AUC ≥ 0.85': True, 'regression ≤ 0.005': True}
logistic on 300 customers  AUC 0.818 → REJECTED  {'AUC ≥ 0.85': False, 'regression ≤ 0.005': False}
```

**Step 2: like a CI tool.** A continuous integration tool does not read a printout: it launches a program and looks at its **exit code** (0: all is well; anything else: failure, the chain stops). We write the check in a small script, which we run in a **separate process** for each of the two candidates.

```python
import subprocess
script = os.path.join(WORK, "check.py")
open(script, "w").write('''import sys, joblib
sys.path.insert(0, "build")
from tools_ch04 import load_data
from sklearn.metrics import roc_auc_score
d = load_data()
auc = roc_auc_score(d["yte"], joblib.load(sys.argv[1]).predict_proba(d["Xte"])[:, 1])
print(f"AUC {auc:.3f}")
sys.exit(0 if auc >= 0.85 else 1)
''')
for name, cand in [("boosting", v2), ("weak", weak)]:
    path = os.path.join(WORK, f"cand_{name}.joblib"); joblib.dump(cand, path)
    r = subprocess.run([sys.executable, script, path], capture_output=True, text=True)
    print(f"{name:9s} → exit code {r.returncode} ({r.stdout.strip()})")
```
<!--output-->
```text
boosting  → exit code 0 (AUC 0.893)
weak      → exit code 1 (AUC 0.818)
```

**Step 3: configuration through the environment.** The values that change between test and production are read from the environment; if a required value is missing, that is an **immediate error**.

```python
def load_config(env):
    return {"alias": env.get("MODEL_ALIAS", "champion"), "threshold": float(env.get("ALERT_THRESHOLD", "0.30")),
            "registry": env["REGISTRY_URL"]}

for env in ({"REGISTRY_URL": "sqlite:///example", "ALERT_THRESHOLD": "0.25"}, {"MODEL_ALIAS": "challenger"}):
    try:
        print(load_config(env))
    except KeyError as e:
        print("incomplete configuration, missing variable:", e)
```
<!--output-->
```text
{'alias': 'champion', 'threshold': 0.25, 'registry': 'sqlite:///example'}
incomplete configuration, missing variable: 'REGISTRY_URL'
```

**Step 4: a protected API.** Every call must present a key; each key is limited to three calls.

```python
from fastapi import FastAPI, Header, HTTPException
protected, calls = FastAPI(), {}
KEYS = {"test-key"}                                                       # example only: never put a secret in the code

@protected.get("/score")
def score(x_api_key: str = Header(default="")):
    if x_api_key not in KEYS:
        raise HTTPException(401, "missing or invalid key")
    calls[x_api_key] = calls.get(x_api_key, 0) + 1
    if calls[x_api_key] > 3:
        raise HTTPException(429, "too many requests")
    return {"ok": True}

cp = TestClient(protected)
codes = [cp.get("/score").status_code, cp.get("/score", headers={"x-api-key": "wrong"}).status_code]
codes += [cp.get("/score", headers={"x-api-key": "test-key"}).status_code for _ in range(4)]
print(codes)
```
<!--output-->
```text
[401, 401, 200, 200, 200, 429]
```

```python hide
assert codes == [401, 401, 200, 200, 200, 429]
```

**Reading the result.** The candidate trained on 300 customers is rejected both by the floor and by the non-regression rule; the CI script exits with code 1 and the chain stops. The 401 is returned **before** any computation, the 429 **from the fourth** valid call on.

### Application 4.8 — A month of production: which features drifted, and does it matter?

*Section 4.7 of the book.* **Goal**: find which features drift (PSI), **weight** them by their importance, compare the alert on the inputs with the alert on performance, and measure how sensitive the PSI is to the binning.

**Step 1: the PSI of each feature, week 4, feature drift (scenario `covariate`).**

```python
Xw, yw = week(d, v2, 4, "covariate")
psis = pd.Series({c: psi(Xtr[c], Xw[c]) for c in d["num"]}).sort_values(ascending=False)
print(psis.round(3).head(6).to_string())
```
<!--output-->
```text
promo_share             0.795
average_satisfaction    0.713
promos_received_12m     0.460
average_order           0.258
support_tickets_12m     0.169
email_open_rate         0.161
```

**Step 2: weighting by importance.** A feature that drifts but weighs little in the model matters less. We measure importance by **permutation** on the test set (the drop in AUC when we shuffle the feature, Volume III).

```python
from sklearn.inspection import permutation_importance
imp = pd.Series(permutation_importance(v2, Xte, yte, scoring="roc_auc", n_repeats=3, random_state=0).importances_mean, index=COLUMNS)
tab = pd.DataFrame({"PSI": psis, "importance": imp[psis.index]}).head(8)
print(tab.round(3).to_string())
```
<!--output-->
```text
                        PSI  importance
promo_share           0.795       0.017
average_satisfaction  0.713       0.039
promos_received_12m   0.460       0.002
average_order         0.258       0.001
support_tickets_12m   0.169       0.000
email_open_rate       0.161      -0.000
spend_12m             0.101       0.055
age                   0.097       0.060
```

```python hide
top2 = imp.sort_values(ascending=False).index[:2]
assert psis[top2].max() < 0.2 and psis.iloc[0] > 0.5
assert list(top2) == ["recency_days", "age"]
NUM("imp_recency", round(imp["recency_days"], 3)); NUM("psi_recency", round(psis["recency_days"], 3)); NUM("psi_age", round(psis["age"], 3))
```
<!--output-->
```text
NUM imp_recency 0.081
NUM psi_recency 0.017
NUM psi_age 0.097
```

**Reading the result.** The features that drift the most (the share of purchases on promotion, satisfaction) are **not** the most important ones for the model. Those are recency, absent from this table because it barely moves (importance 0.081, PSI 0.017), and then age (PSI 0.097). A very high PSI on an unimportant feature is a signal to watch, not a reason to panic: weighting by importance avoids needless alerts.

**Step 3: alert on the inputs versus alert on performance.** For each scenario and each week, we raise an "input" alert if the PSI of the share of purchases on promotion exceeds 0.25, and a "performance" alert if the AUC (labels arrived) has lost more than 0.05 compared with week 1.

```python
rows = []
for scenario in ("covariate", "concept"):
    auc1 = None
    for k in range(1, 5):
        Xw, yw = week(d, v2, k, scenario)
        auc = roc_auc_score(yw, v2.predict_proba(Xw)[:, 1]); auc1 = auc1 or auc
        rows.append((scenario, k, round(psi(Xtr["promo_share"], Xw["promo_share"]), 3), round(auc, 3),
                     psi(Xtr["promo_share"], Xw["promo_share"]) > 0.25, auc < auc1 - 0.05))
res = pd.DataFrame(rows, columns=["scenario", "week", "PSI promo", "AUC", "input alert", "performance alert"])
print(res.to_string(index=False))
```
<!--output-->
```text
 scenario  week  PSI promo   AUC  input alert  performance alert
covariate     1      0.015 0.876        False              False
covariate     2      0.106 0.859        False              False
covariate     3      0.345 0.869         True              False
covariate     4      0.795 0.857         True              False
  concept     1      0.015 0.876        False              False
  concept     2      0.023 0.847        False              False
  concept     3      0.008 0.808        False               True
  concept     4      0.002 0.776        False               True
```

```python hide
cov, con = res[res["scenario"] == "covariate"], res[res["scenario"] == "concept"]
assert cov["input alert"].any() and not cov["performance alert"].any() and con["performance alert"].any() and not con["input alert"].any()
```

**Reading the result.** Under feature drift, the alert on the inputs goes off and the alert on performance **does not**: the model is still good. Under concept drift, it is the other way around: **no alert on the inputs**, but performance collapses. Neither alert is enough on its own; both must be monitored.

**Step 4: the PSI depends on the binning.** Same feature, same week, three numbers of bins.

```python
Xw, _ = week(d, v2, 4, "covariate")
print({k: round(psi(Xtr["promo_share"], Xw["promo_share"], k=k), 3) for k in (5, 10, 20)})
```
<!--output-->
```text
{5: 0.753, 10: 0.795, 20: 0.815}
```

**Question.** Are the thresholds of 0.1 and 0.25 laws? What should change if we go from 10 to 20 bins? *(No: they are conventional benchmarks, calibrated for about 10 bins and samples of at least a few hundred; finer binning increases the PSI for the same sample sizes, and the thresholds must be recalibrated on quiet periods.)*

### Application 4.9 — A complete chain, from training to monitoring

*Sections 4.1 to 4.7 of the book.* **Goal**: assemble the chapter's building blocks into a single path: a candidate is trained, tested, put through the quality gate, registered, served by an API, logged in production, then judged when the labels arrive. Each step **stops** if its check fails.

```python
report = {}
# 1. candidate and data tests
candidate = clone(v2).set_params(clf__learning_rate=0.05)
test_results = check(Xte, v2)
report["data tests"] = all(v for v in test_results.values() if v is not None)
# 2. quality gate (against the champion v1)
candidate.fit(Xtr, ytr)
gate_ok, auc_cand, _ = quality_gate(candidate, v1, Xte, yte)
report["quality gate"] = gate_ok
assert all(report.values()), report                                             # otherwise the chain stops here
```

```python
# 3. registration in the registry (tracking + version + alias)
mlflow.create_experiment("chain", artifact_location=f"file://{WORK}/artifacts_chain"); mlflow.set_experiment("chain")
record_run("candidate lr=0.05", clone(v2).set_params(clf__learning_rate=0.05), {"clf__learning_rate": 0.05})
run_id = mlflow.search_runs(experiment_names=["chain"]).loc[0, "run_id"]
version = mlflow.register_model(f"runs:/{run_id}/model", "churn_chain").version
reg.set_registered_model_alias("churn_chain", "champion", version)
report["registry: champion alias"] = reg.get_model_version_by_alias("churn_chain", "champion").version == version
# 4. service: the model is loaded from the alias, then served by the API
in_service = mlflow.sklearn.load_model("models:/churn_chain@champion")
service_path = os.path.join(WORK, "service.joblib"); joblib.dump(in_service, service_path)
api2 = TestClient(create_app(service_path, COLUMNS, version=f"registry-v{version}"))
report["service: /health"] = api2.get("/health").status_code == 200
```

```python
# 5. production: 300 logged requests (days 0 to 5, 50 customers a day)
log2 = os.path.join(WORK, "log2.jsonl")
for i in range(300):
    resp = api2.post("/predict", json=row_json(Xpool.iloc[i])).json()
    log_prediction(log2, i, i // 50, row_json(Xpool.iloc[i]), resp["probability"], resp["version"])
j2 = pd.read_json(log2, lines=True)
# 6. the labels arrive: real performance and input drift
y_prod = d["ypool"][j2["id"].to_numpy()]
auc_prod = roc_auc_score(y_prod, j2["proba"])
psi_max = max(psi(Xtr[c], Xpool.iloc[:300][c]) for c in d["num"])
report["real performance ≥ 0.80"] = bool(auc_prod >= 0.80)
report["input drift (max PSI < 0.25)"] = bool(psi_max < 0.25)
print(pd.Series(report).to_string())
print(f"Test AUC of the candidate: {auc_cand} | AUC on 300 labeled predictions: {auc_prod:.3f} | largest PSI: {psi_max:.3f}")
```
<!--output-->
```text
data tests                      True
quality gate                    True
registry: champion alias        True
service: /health                True
real performance ≥ 0.80         True
input drift (max PSI < 0.25)    True
Test AUC of the candidate: 0.898 | AUC on 300 labeled predictions: 0.901 | largest PSI: 0.079
```

```python hide
assert all(report.values())
```

**Reading the result.** The path passes every check. Notice two things. First, the AUC on **only 300 predictions** carries a large uncertainty (application 4.4): it serves to check that nothing has collapsed, not to rank two versions. Second, each line of the report corresponds to a section of the chapter: tests and gate (4.1, 4.6), registry (4.5), service (4.2), log and labels (4.3), drift (4.7).

**Going further.** Break one step on purpose (send the recency in weeks at step 5; train the candidate on 300 customers; change `0.80` to `0.95`) and note **which line of the report fails first**, and whether it is the one you expected.

## Exercises

### Exercise 4.1 ⭐ — What is missing to reproduce it? (section 4.1)

For each of the three situations, say which of the five items on the reproducibility list (seeds, versions, fingerprint of the data, configuration, code) is missing. (a) When last week's model is retrained on the same data with the same code, a random forest returns slightly different probabilities. (b) After an update of the environment, the AUC drops by 0.01 although nothing has changed in the code or in the data. (c) A data file was corrected by hand on someone's computer; nobody knows whether a given model was trained before or after the correction.

### Exercise 4.2 ⭐⭐ — A satisfaction scale that changes (section 4.1)

Average satisfaction is rated from 1 to 5 at training time. A new export channel sends it **as a percentage** (rating × 20). Measure, for the logistic regression `v1` and for the boosting `v2`, the AUC and the mean predicted probability on the test set. Which of the two models is more sensitive to this error, and why?

### Exercise 4.3 ⭐⭐ — Exporting the logistic regression to ONNX (section 4.2)

Build by hand the ONNX graph of the linear part of `v1` (matrix product with bias, then sigmoid), run it with `onnxruntime` on the **prepared** features, and measure the gap with `predict_proba`. What happens if we send the graph the **unprepared** features (without imputation or scaling)?

### Exercise 4.4 ⭐⭐ — Latency, throughput, availability (sections 4.2 and 4.3)

(a) The website sends 300 requests per second, each one takes 80 ms, and a pod handles 5 at a time. How many pods are needed, with a 25% margin? (b) An availability objective of 99.9% over 30 days: how many minutes of downtime does the error budget allow? (c) A page makes three successive calls to the service; each call has a 95% chance of being under the p95 percentile (by definition). What is the probability that all three are, assuming the calls are independent? What does this tell us about the service commitment?

### Exercise 4.5 ⭐⭐⭐ — Choosing the cheapest alert rule (section 4.3)

We monitor the daily mean score of a service (200 customers a day). The first 30 days serve as the reference; a moderate drift starts on day 61 (the one in the book). Compare five rules: $|z|>2$, $|z|>2.5$, $|z|>3$, and the first two required **two days in a row**. Each false alarm (over the 30 quiet days that follow the reference) costs 1 unit, each day of detection delay costs 3 units. Which rule minimizes the mean cost over 150 simulated histories?

### Exercise 4.6 ⭐⭐ — Making a publication idempotent (section 4.4)

A "publish" task appends the scores of the day to the end of a single file. After a retry, the scores of the day appear twice. Write two versions of the task, the old one and an **idempotent** one (one partition per day, which we overwrite), then prove the difference by running each version twice for the same day.

### Exercise 4.7 ⭐⭐ — A single byte changes everything... or almost (section 4.5)

Create a copy of the data file in which the age of five customers is increased by 1. Compare the hashes of the two files, then train `v1` on each of the two versions: by how much do the test AUC and the predicted probabilities change? What do you conclude about the usefulness of the hash, rather than a comparison of performance, for traceability?

### Exercise 4.8 ⭐⭐ — Testing the edge cases of an API (section 4.6)

Write contract tests for `/predict_batch`: (a) an empty list, (b) a single customer, (c) a list of 10 customers of whom the **fourth** is invalid (17 years old), (d) a customer with an extra, unknown field. Which status codes do you expect? For (c), where does the error message point to the faulty item?

### Exercise 4.9 ⭐⭐ — Limiting the rate per time window (section 4.6)

Write a **fixed-window** rate limiter: at most 3 calls per key and per 60-second window. So that it can be tested without waiting, the function receives the current time as an argument. Check: three calls accepted, the fourth refused, then accepted again in the next window.

### Exercise 4.10 ⭐⭐ — A PSI by hand (section 4.7)

The reference has shares $p=(0.4,\,0.3,\,0.2,\,0.1)$ in four bins, the recent period $q=(0.25,\,0.25,\,0.25,\,0.25)$. Compute the PSI and the contribution of each bin, and check that the PSI is the sum of $\mathrm{KL}(q\|p)$ and $\mathrm{KL}(p\|q)$. Which bin contributes the most?

### Exercise 4.11 ⭐⭐⭐ — Feedback loop and control group (section 4.7)

On the test set, simulate a retention campaign: the customers to whom `v2` gives a score of at least 0.30 are retained (and therefore labeled "did not churn") with a probability of 75%, **except** a control group of 10% drawn at random, which does not receive the campaign. Compare the AUC of `v2` measured (a) on the original labels (no campaign), (b) on the labels of all customers after the campaign, (c) on the control group only. Which measure is the least biased, and why?

### Exercise 4.12 ⭐⭐⭐ — Writing a retraining policy (section 4.7)

Propose a retraining rule based on measured performance (AUC lost compared with week 1) and apply it to the book's two scenarios (feature drift, concept drift): in which week does it trigger? Complete it with the four items that a **written** policy must contain.

## Solutions

### Solution 4.1

(a) **The seeds**: without a fixed seed, the randomness of the forest (bootstrap samples, features drawn) changes at each training. (b) **The versions** of the libraries: an update changed a calculation (an optimization algorithm, a default value) although the code did not move. (c) **The fingerprint of the data**: without a hash recorded with the model, we cannot tell which version of the file produced it.

### Solution 4.2

```python
Xs = Xte.assign(average_satisfaction=Xte["average_satisfaction"] * 20)
rows = []
for name, m in (("v1 (logistic)", v1), ("v2 (boosting)", v2)):
    p0, p1 = m.predict_proba(Xte)[:, 1], m.predict_proba(Xs)[:, 1]
    rows.append((name, roc_auc_score(yte, p0), roc_auc_score(yte, p1), p0.mean(), p1.mean()))
print(pd.DataFrame(rows, columns=["model", "correct AUC", "AUC with ×20", "correct mean proba", "mean proba with ×20"]).round(3).to_string(index=False))
```
<!--output-->
```text
        model  correct AUC  AUC with ×20  correct mean proba  mean proba with ×20
v1 (logistic)        0.867         0.699               0.131                0.013
v2 (boosting)        0.893         0.858               0.119                0.097
```

```python hide
for name, a0, a1, m0, m1 in rows:
    NUM(f"auc_before_{name[:2]}", round(a0, 3)); NUM(f"auc_after_{name[:2]}", round(a1, 3)); NUM(f"mean_after_{name[:2]}", round(100 * m1, 1))
sat = Xtr["average_satisfaction"]
NUM("z_times20", round((20 * sat.mean() - sat.mean()) / sat.std(), 1))
```
<!--output-->
```text
NUM auc_before_v1 0.867
NUM auc_after_v1 0.699
NUM mean_after_v1 1.3
NUM auc_before_v2 0.893
NUM auc_after_v2 0.858
NUM mean_after_v2 9.7
NUM z_times20 97.6
```

Logistic regression is **linear** in the scaled feature: an average satisfaction multiplied by 20 lands about 98 standard deviations above the training mean, instead of within a few standard deviations of it; the model **extrapolates** linearly, and this one term crushes all the others (AUC of 0.699 instead of 0.867, mean probability of 1.3%). The trees of the boosting, for their part, **saturate**: any value above the maximum seen in training falls beyond the last split, and the prediction stops changing (AUC of 0.858 instead of 0.893). A tree-based model is therefore more **robust** to this type of error, but not immune: it now treats every customer with a rating as perfectly satisfied.

### Solution 4.3

```python
import onnx, onnxruntime as ort
from onnx import helper, TensorProto, numpy_helper
Z = v1.named_steps["pre"].transform(Xte); Z = Z.toarray() if hasattr(Z, "toarray") else Z
clf = v1.named_steps["clf"]; W, b = clf.coef_.T.astype(np.float32), clf.intercept_.astype(np.float32)
graph = helper.make_graph([helper.make_node("Gemm", ["Z", "W", "b"], ["lin"]), helper.make_node("Sigmoid", ["lin"], ["p"])], "churn",
                          [helper.make_tensor_value_info("Z", TensorProto.FLOAT, [None, W.shape[0]])],
                          [helper.make_tensor_value_info("p", TensorProto.FLOAT, [None, 1])],
                          [numpy_helper.from_array(W, "W"), numpy_helper.from_array(b, "b")])
onnx_model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)]); onnx_model.ir_version = 8
onnx.checker.check_model(onnx_model)
session = ort.InferenceSession(onnx_model.SerializeToString(), providers=["CPUExecutionProvider"])
p_onnx = session.run(None, {"Z": Z.astype(np.float32)})[0][:, 0]
gap = float(np.abs(p_onnx - v1.predict_proba(Xte)[:, 1]).max())
raw = Xte[d["num"]].fillna(0).to_numpy(np.float32)                                       # raw numeric features, no imputation or scaling
raw = np.column_stack([raw, np.zeros((len(raw), Z.shape[1] - raw.shape[1]), np.float32)])
p_raw = session.run(None, {"Z": raw})[0][:, 0]
print("largest gap with predict_proba:", f"{gap:.1e}", "| AUC of the graph on raw inputs:", round(roc_auc_score(yte, p_raw), 3))
```
<!--output-->
```text
largest gap with predict_proba: 1.9e-07 | AUC of the graph on raw inputs: 0.713
```

```python hide
NUM("onnx_gap", f"{gap:.1e}"); NUM("auc_raw", round(roc_auc_score(yte, p_raw), 3)); NUM("mean_raw", round(100 * p_raw.mean(), 1))
```
<!--output-->
```text
NUM onnx_gap 1.9e-07
NUM auc_raw 0.713
NUM mean_raw 47.9
```

On the **prepared** features, the graph returns the same probabilities as scikit-learn to within 1.9e-07 (single precision). On the **unprepared** features, the output no longer means anything (AUC of 0.713, mean probability of 47.9%): the graph contains only the linear part; **the preparation is part of the model** and must be exported, or redone identically when serving (4.1).

### Solution 4.4

```python
L = 300 * 0.080
pods = math.ceil(1.25 * L / 5)
budget = (1 - 0.999) * 30 * 24 * 60
p_three = 0.95 ** 3
print(f"(a) simultaneous requests L = {L:.0f}; pods = ceil(1.25 × {L:.0f} / 5) = {pods}")
print(f"(b) error budget = {budget:.1f} minutes")
print(f"(c) probability that all three calls are under the p95 = {p_three:.3f}")
```
<!--output-->
```text
(a) simultaneous requests L = 24; pods = ceil(1.25 × 24 / 5) = 6
(b) error budget = 43.2 minutes
(c) probability that all three calls are under the p95 = 0.857
```

(a) Little's law gives $L=\lambda W=300\times0.08=24$ simultaneous requests; at 5 per pod with a 25% margin, $\lceil 1.25\times24/5\rceil=6$ pods. (b) $0.001\times30\times24\times60=43.2$ minutes per month: going from 99.5% to 99.9% divides the budget by five. (c) $0.95^3\approx0.857$: even if each call meets its objective 95 times out of 100, **the whole page meets it only 86 times out of 100**. A service commitment must therefore be set on the **complete journey** the user goes through, not only on each call.

### Solution 4.5

```python
s2all = v2.predict_proba(Xpool)[:, 1]
def zs(s):
    s = s.fillna(s.median()); return ((s - s.mean()) / s.std()).to_numpy()
w_drift = np.exp(0.15 * (zs(Xpool["promo_share"]) - zs(Xpool["average_satisfaction"]))); w_drift /= w_drift.sum()

def history(seed):
    rng = np.random.default_rng(seed)
    m = np.array([s2all[rng.choice(len(Xpool), 200, p=None if t < 60 else w_drift)].mean() for t in range(90)])
    return (m - m[:30].mean()) / m[:30].std(ddof=1)

RULES = {"2σ": (2, 1), "2.5σ": (2.5, 1), "3σ": (3, 1), "2σ two days": (2, 2), "2.5σ two days": (2.5, 2)}
def triggers(z, threshold, consec):
    a = np.abs(z) > threshold
    return a if consec == 1 else a & np.r_[False, a[:-1]]

results = {r: [] for r in RULES}
for h in range(150):
    z = history(9000 + h)
    for r, (threshold, consec) in RULES.items():
        a = triggers(z, threshold, consec)
        pos = np.flatnonzero(a[60:])
        results[r].append((a[30:60].sum(), pos[0] + 1 if len(pos) else 30))     # (false alarms, delay; 30 if not detected)
avg = pd.DataFrame({r: np.mean(v, axis=0) for r, v in results.items()}, index=["false alarms", "delay (days)"]).T
for name, (c_false, c_delay) in {"cost A (1 per false alarm, 3 per day of delay)": (1, 3), "cost B (30 per false alarm, 3 per day of delay)": (30, 3)}.items():
    avg[name.split(' (')[0]] = c_false * avg["false alarms"] + c_delay * avg["delay (days)"]
print(avg.round(1).to_string())
```
<!--output-->
```text
               false alarms  delay (days)  cost A  cost B
2σ                      1.7           5.9    19.4    68.9
2.5σ                    0.5          11.1    33.8    48.9
3σ                      0.2          17.7    53.4    58.6
2σ two days             0.1          19.9    59.8    62.3
2.5σ two days           0.0          26.5    79.5    79.9
```

```python hide
NUM("rule_A", avg["cost A"].idxmin()); NUM("cost_A", round(avg["cost A"].min(), 1))
NUM("rule_B", avg["cost B"].idxmin()); NUM("cost_B", round(avg["cost B"].min(), 1))
assert avg["cost A"].idxmin() != avg["cost B"].idxmin()
```
<!--output-->
```text
NUM rule_A 2σ
NUM cost_A 19.4
NUM rule_B 2.5σ
NUM cost_B 48.9
```

With the costs of the exercise (cost A), the rule that minimizes the mean cost is "2σ" (mean cost 19.4). **The result depends on the costs**: if a false alarm costs 30 units (a night on call) instead of 1 (cost B), the best rule is no longer the same: "2.5σ" (mean cost 48.9). There is no "right threshold" as such, only a threshold suited to the relative cost of the two errors: change the costs in the code to check it.

### Solution 4.6

```python
folder = os.path.join(WORK, "ex46"); os.makedirs(os.path.join(folder, "partitions"), exist_ok=True)
single_file = os.path.join(folder, "scores.csv")
day_scores = pd.DataFrame({"id": range(40), "proba": v2.predict_proba(Xpool.iloc[:40])[:, 1]})

def publish_append(day, df):                                                  # not idempotent: appends at the end
    df.assign(day=day).to_csv(single_file, mode="a", header=not os.path.exists(single_file), index=False)

def publish_partition(day, df):                                               # idempotent: overwrites the day's partition
    df.assign(day=day).to_csv(os.path.join(folder, "partitions", f"day={day}.csv"), index=False)

for _ in range(2):
    publish_append(0, day_scores); publish_partition(0, day_scores)
n_append = len(pd.read_csv(single_file))
n_part = sum(len(pd.read_csv(os.path.join(folder, "partitions", f))) for f in os.listdir(os.path.join(folder, "partitions")))
print("rows after two runs of day 0: by appending", n_append, "| by partition", n_part)
```
<!--output-->
```text
rows after two runs of day 0: by appending 80 | by partition 40
```

The appending version contains **80 rows** for 40 customers: each retry duplicates the data. The partition version contains **40**, however many times it runs. The three ways to obtain idempotence (book, 4.4) are: overwrite the output of the day, do an *upsert* by key, or write to a temporary file and then rename it in one go.

### Solution 4.7

```python
copy = os.path.join(WORK, "customers_modified.csv")
tab = pd.read_csv("data/customers_ml.csv"); tab.loc[:4, "age"] += 1; tab.to_csv(copy, index=False)
h0, h1 = hash_file("data/customers_ml.csv", 16), hash_file(copy, 16)
d1 = load_data(copy); v1b = model_v1(d1)
p0 = v1.predict_proba(Xte)[:, 1]
p1 = v1b.predict_proba(d1["Xte"])[:, 1]
print("original hash:", h0, "| modified hash:", h1)
print("gap in test AUC:", round(roc_auc_score(yte, p0) - roc_auc_score(d1["yte"], p1), 5), "| largest gap in probability:", round(float(np.abs(p0 - p1).max()), 5))
```
<!--output-->
```text
original hash: 97dda0f4b5f2e993 | modified hash: cffd12d7f3bfc05c
gap in test AUC: -4e-05 | largest gap in probability: 0.00642
```

The two hashes have **nothing in common**, whereas the test AUC and the probabilities are almost identical: comparing performance does **not** tell us which version of the data was used, while the hash says so without ambiguity. This is why we record the hash of the data with each model (4.5): traceability is a property of **identity**, not of performance.

### Solution 4.8

```python
api8 = TestClient(create_app(path_v2, COLUMNS, version="2.0.0"))
customers10 = [row_json(Xte.iloc[i]) for i in range(10)]
cases = {"(a) empty list": [], "(b) one customer": customers10[:1],
         "(c) fourth one invalid": [{**c, "age": 17} if i == 3 else c for i, c in enumerate(customers10)],
         "(d) unknown field": [{**customers10[0], "unknown_field": 1}]}
for name, body in cases.items():
    r = api8.post("/predict_batch", json=body)
    detail = r.json().get("detail")
    print(f"{name:24s}→ {r.status_code}", "| loc:", detail[0]["loc"] if detail else "", "| probabilities:", len(r.json().get("probabilities", [])))
```
<!--output-->
```text
(a) empty list          → 200 | loc:  | probabilities: 0
(b) one customer        → 200 | loc:  | probabilities: 1
(c) fourth one invalid  → 422 | loc: ['body', 3, 'age'] | probabilities: 0
(d) unknown field       → 200 | loc:  | probabilities: 1
```

Expected: (a) 200 with an empty list (an empty batch is legitimate); (b) 200 with one probability; (c) **422**, and the error path `['body', 3, 'age']` points to the item in **position 3** (the fourth one): the message says exactly where the fault is; (d) 200, because pydantic **ignores** extra fields by default. This last behavior is a choice of contract: if we prefer a refusal, we must ask for it explicitly (`extra="forbid"`). An untested edge case (here, the empty list) is often the one that brings the service down in production.

### Solution 4.9

```python
class WindowLimiter:
    def __init__(self, max_calls=3, window=60):
        self.max, self.window, self.state = max_calls, window, {}

    def allow(self, key, now):
        start, n = self.state.get(key, (now, 0))
        if now - start >= self.window:                                      # new window
            start, n = now, 0
        if n >= self.max:
            self.state[key] = (start, n); return False
        self.state[key] = (start, n + 1); return True

lim = WindowLimiter()
sequence = [lim.allow("k", t) for t in (0, 10, 20, 30, 59)] + [lim.allow("k", t) for t in (61, 62)]
print(sequence)
assert sequence == [True, True, True, False, False, True, True]
```
<!--output-->
```text
[True, True, True, False, False, True, True]
```

Three calls go through, the fourth and the fifth (in the same 60-second window) are refused (the HTTP code would be 429), then calls go through again as soon as the next window opens. This version has a known flaw: a burst straddling two windows can let through **twice** the quota in a short time. A **sliding window** or a **token bucket** fixes this, at the price of a little more state to keep.

### Solution 4.10

```python
p = np.array([0.4, 0.3, 0.2, 0.1]); q = np.array([0.25, 0.25, 0.25, 0.25])
terms = (q - p) * np.log(q / p)
kl_qp, kl_pq = (q * np.log(q / p)).sum(), (p * np.log(p / q)).sum()
print("contributions:", terms.round(4), "| PSI =", round(terms.sum(), 4))
print("KL(q||p) + KL(p||q) =", round(kl_qp + kl_pq, 4), "| bin that contributes the most:", int(terms.argmax()) + 1)
assert abs(kl_qp + kl_pq - terms.sum()) < 1e-12
```
<!--output-->
```text
contributions: [0.0705 0.0091 0.0112 0.1374] | PSI = 0.2282
KL(q||p) + KL(p||q) = 0.2282 | bin that contributes the most: 4
```

The contributions are all positive (the two factors $(q_i-p_i)$ and $\ln(q_i/p_i)$ have the same sign), the PSI is their sum, and it coincides with $\mathrm{KL}(q\|p)+\mathrm{KL}(p\|q)$. Bin 4 contributes the most: its share goes from 10% to 25%, a ratio of 2.5, and the logarithm of the ratio is large even though the absolute gap (15 points) is the same as for bin 1 (which goes from 40% to 25%).

### Solution 4.11

```python
rng = np.random.default_rng(11)
s = v2.predict_proba(Xte)[:, 1]
is_flagged = s >= 0.30
control = rng.random(len(yte)) < 0.10
retained = is_flagged & ~control & (rng.random(len(yte)) < 0.75)
y_after = yte.copy(); y_after[retained] = 0
auc_original = roc_auc_score(yte, s); auc_all = roc_auc_score(y_after, s); auc_control = roc_auc_score(y_after[control], s[control])
print(pd.Series({"(a) original labels (no campaign)": auc_original, "(b) everyone, after the campaign": auc_all, "(c) control group only": auc_control}).round(3).to_string())
```
<!--output-->
```text
(a) original labels (no campaign)    0.893
(b) everyone, after the campaign     0.797
(c) control group only               0.853
```

```python hide
NUM("auc_original", round(auc_original, 3)); NUM("auc_all", round(auc_all, 3)); NUM("auc_control", round(auc_control, 3)); NUM("n_control", int(control.sum())); NUM("churners_control", int(y_after[control].sum()))
```
<!--output-->
```text
NUM auc_original 0.893
NUM auc_all 0.797
NUM auc_control 0.853
NUM n_control 240
NUM churners_control 39
```

Measure (b) falls to 0.797 although the model has not changed: the campaign **modified the labels** of the customers the model flags, and these retention "successes" are counted as errors of the model. Measure (c), made on the control group only (240 customers who did not receive the campaign), comes back to a value close to (a) (0.853 against 0.893), up to sampling noise (the group has only 240 customers, 39 of whom churned, so the AUC is not very precise there): it is the **only** one that estimates the model's performance as a predictor of risk in the absence of intervention. Hence the rule: set aside a small random control group (4.7), whose labels are used for measurement and for retraining.

### Solution 4.12

```python
rows = []
for scenario in ("covariate", "concept"):
    aucs = []
    for k in range(1, 5):
        Xw, yw = week(d, v2, k, scenario)
        aucs.append(roc_auc_score(yw, v2.predict_proba(Xw)[:, 1]))
    triggered = [k + 1 for k, a in enumerate(aucs) if a < aucs[0] - 0.05]
    rows.append((scenario, [round(a, 3) for a in aucs], triggered[0] if triggered else "never"))
print(pd.DataFrame(rows, columns=["scenario", "AUC by week", "first week triggered"]).to_string(index=False))
```
<!--output-->
```text
 scenario                  AUC by week first week triggered
covariate [0.876, 0.859, 0.869, 0.857]                never
  concept [0.876, 0.847, 0.808, 0.776]                    3
```

```python hide
for sc, _, wk in rows:
    NUM(f"week_{sc}", wk)
```
<!--output-->
```text
NUM week_covariate never
NUM week_concept 3
```

The rule "retrain as soon as the measured AUC has lost more than 0.05 compared with week 1" **never** triggers for feature drift (the model is still good: no need to pay for a retraining) and triggers in week 3 for concept drift. Be careful: that week is the one whose **labels have arrived**; in real life, with a 90-day delay, the decision is made only long after the drift began, hence the value of adding alerts on the inputs and on the score. A **written** policy must contain at least: (1) **the triggers** and their thresholds (performance, PSI on important features); (2) **the prior diagnosis** (an upstream bug or a real change?) and who makes it; (3) **the data** used (a recent window, a control group to avoid the feedback loop); (4) **the gates** the new model must pass (quality gate, progressive deployment, rollback), and who decides.
