# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume IV. It contains the **volume project**: take the churn model of Volume III and turn it into a **system** (a reproducible, tested pipeline, experiment tracking, a service that validates its inputs, monitoring that detects drift), then the **self-assessment**. It asks for no new concept: each step points to the section of the book that explains it. Everything runs **offline**, in temporary folders.

## Volume project

### P.1 The brief

In Volume III, the owner obtained a model that predicts which customers will place no order within the next 90 days. She now wants the customer relations team to receive these scores **every morning**. She sets five requirements:

1. **Reproducible**: it must be possible to retrain the model and get the same results.
2. **Versioned and traceable**: at any moment, we must know which model is serving, trained with which data and which settings.
3. **Served through an API** that **refuses** invalid data instead of producing an absurd score.
4. **Monitored**: she must be warned if today's customers no longer look like those of the training.
5. **Replaceable without risk**: a new model must go into service only if it is better, and we must be able to roll back.

The method follows eight steps, each one supported by a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Structure | Where do the code, the configuration and the seeds live? | 4.1 |
| P.3 Tested pipeline | Are the data sound? Is the model reproducible? | 4.1 |
| P.4 Track | Which model, which settings, which metrics? | 4.5 |
| P.5 Serve | How do we expose the model without accepting just anything? | 4.2, 4.6 |
| P.6 Log and monitor | Are the customers changing? | 4.3, 4.7 |
| P.7 Decide on retraining | Does the drift damage the performance? | 4.7, 4.3 |
| P.8 Automate | How do we replay all this without intervention? | 4.4, 4.6 |
| P.9 Report | Can we go into production? | 4.1 to 4.3 |

> 📦 **The data.** We use the file `data/customers_ml.csv` of Volume III again (12,000 customers, target `churn_90d`), which is **simulated**. An important reminder: the column `orders_after_target` is the **data leakage** of Volume III (it describes the future) and `true_segment` is a hidden truth: neither may enter the model. Part of the work in this study is to **prevent them mechanically** from getting in.

### P.2 Step 1: structure and configure

We start by separating what **changes** (the configuration) from what **does not change** (the code). All the rest of the project reads this configuration.

```python
import json, os, tempfile, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
WORK = tempfile.mkdtemp(prefix="mlops_project_")          # everything the project writes lives here, then disappears

CONFIG = {
    "seed": 7,
    "excluded_columns": ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"],
    "target": "churn_90d",
    "test_share": 0.25,
    "psi_alert_threshold": 0.2,
    "decision_threshold": 0.20,
}
data = pd.read_csv("data/customers_ml.csv")
print(data.shape, "| churn rate:", round(data[CONFIG["target"]].mean(), 3))
```
<!--output-->
```text
(12000, 24) | churn rate: 0.14
```

### P.3 Step 2: a tested pipeline

**Check the data before modeling** (book, section 4.1). These checks are functions: they run at every training and **stop** the pipeline if something is wrong.

```python
def check_data(df, cfg):
    problems = []
    if df["customer_id"].duplicated().any():
        problems.append("duplicate customer identifiers")
    if not df[cfg["target"]].isin([0, 1]).all():
        problems.append("target is not binary")
    if not df["age"].between(15, 100).all():
        problems.append("age outside [15, 100]")
    if (df["recency_days"] < 0).any() or (df["spend_12m"] < 0).any():
        problems.append("impossible negative values")
    inputs = [c for c in df.columns if c not in cfg["excluded_columns"]]
    forbidden = {"orders_after_target", "true_segment"} & set(inputs)
    if forbidden:
        problems.append(f"forbidden columns among the inputs: {sorted(forbidden)}")
    return problems, inputs

problems, INPUTS = check_data(data, CONFIG)
print("problems detected:", problems or "none", "|", len(INPUTS), "input features")
```
<!--output-->
```text
problems detected: none | 19 input features
```

We also check that **the guardrail works**: a test that never detects anything proves nothing (book, section 4.1).

```python
faulty = data.copy()
faulty.loc[0, "age"] = 250
cheater = data.assign(orders_after_target=data["orders_after_target"])
lax_cfg = {**CONFIG, "excluded_columns": ["customer_id", "churn_90d", "spend_6m"]}      # we "forget" to exclude the two columns
print("impossible age       :", check_data(faulty, CONFIG)[0])
print("leak not excluded    :", check_data(cheater, lax_cfg)[0])
```
<!--output-->
```text
impossible age       : ['age outside [15, 100]']
leak not excluded    : ["forbidden columns among the inputs: ['orders_after_target', 'true_segment']"]
```

The **model pipeline** applies every transformation **inside** the cross-validation and inside the service (Volume III, section 4.1): imputation with missingness indicators, encoding of the categories, then a boosting model.

```python
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import roc_auc_score, average_precision_score

X, y = data[INPUTS], data[CONFIG["target"]]
CATEGORICAL = ["city", "acquisition_channel", "device", "preferred_category"]
NUMERIC = [c for c in INPUTS if c not in CATEGORICAL]

def make_pipe(model):
    prep = ColumnTransformer([
        ("num", SimpleImputer(strategy="median", add_indicator=True), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), CATEGORICAL)])
    return Pipeline([("prep", prep), ("model", model)])

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=CONFIG["test_share"], random_state=CONFIG["seed"], stratify=y)
pipe = make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"])).fit(X_tr, y_tr)
p_te = pipe.predict_proba(X_te)[:, 1]
print(f"test AUC = {roc_auc_score(y_te, p_te):.4f} | average precision = {average_precision_score(y_te, p_te):.4f}")
```
<!--output-->
```text
test AUC = 0.8800 | average precision = 0.6105
```

**Model tests** complete the checks on the data: among other things, the pipeline must be **deterministic** (same seed, same scores) and must not fall below a minimum score.

```python
pipe2 = make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"])).fit(X_tr, y_tr)
tests = {
    "determinism (same seed, same scores)": bool(np.allclose(pipe2.predict_proba(X_te)[:, 1], p_te)),
    "AUC above the floor of 0.85": roc_auc_score(y_te, p_te) > 0.85,
    "scores in [0, 1]": bool(((p_te >= 0) & (p_te <= 1)).all()),
    "tolerates a missing value": bool(np.isfinite(pipe.predict_proba(X_te.head(1).assign(average_satisfaction=np.nan))[:, 1]).all()),
}
for name, ok in tests.items():
    print("OK  " if ok else "FAIL", name)
assert all(tests.values())
```
<!--output-->
```text
OK   determinism (same seed, same scores)
OK   AUC above the floor of 0.85
OK   scores in [0, 1]
OK   tolerates a missing value
```

### P.4 Step 3: track the experiments

We do not keep a model "because the notebook said so": we compare candidates and we **record** what we did (book, section 4.5). **MLflow** saves the parameters, the metrics and the model; here, with a temporary SQLite database.

```python
import logging, mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.linear_model import LogisticRegression

logging.getLogger("mlflow").setLevel(logging.ERROR)
mlflow.set_tracking_uri(f"sqlite:///{WORK}/mlflow.db")
mlflow.set_experiment("churn")

candidates = {
    "logistic": make_pipe(LogisticRegression(max_iter=2000)),
    "boosting": make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"])),
}
for name, model in candidates.items():
    with mlflow.start_run(run_name=name):
        model.fit(X_tr, y_tr)
        p = model.predict_proba(X_te)[:, 1]
        mlflow.log_param("family", name)
        mlflow.log_param("seed", CONFIG["seed"])
        mlflow.log_metric("auc_test", roc_auc_score(y_te, p))
        mlflow.log_metric("average_precision_test", average_precision_score(y_te, p))
        mlflow.sklearn.log_model(model, name="model", serialization_format="cloudpickle")
runs = mlflow.search_runs(experiment_names=["churn"], order_by=["metrics.auc_test DESC"])
print(runs[["tags.mlflow.runName", "params.family", "metrics.auc_test", "metrics.average_precision_test"]].round(4).to_string(index=False))
```
<!--output-->
```text
tags.mlflow.runName params.family  metrics.auc_test  metrics.average_precision_test
           boosting      boosting            0.8800                          0.6105
           logistic      logistic            0.8527                          0.5519
```

> ⚠️ **Serializing is not harmless.** The `cloudpickle` format chosen here saves the Python object as it is; **loading a file of this type runs the code** it contains. So we load **only models we produced ourselves** or that come from a trusted source. By default, MLflow offers a safer format (`skops`), which refuses the model here because it contains a type it does not know: this refusal is the behavior we want from a cautious tool, and the reason why we name the format explicitly (book, section 4.2).

We **register the best one** in the model registry under a "production" alias. The service will fetch the model through this alias: changing models means moving the alias, and so does rolling back.

```python
client = MlflowClient()
best = runs.iloc[0]["run_id"]
version = mlflow.register_model(f"runs:/{best}/model", "churn_model")
client.set_registered_model_alias("churn_model", "production", version.version)
mv = client.get_model_version_by_alias("churn_model", "production")
print("version in production:", mv.version, '| from the "boosting" run:', mv.run_id == best)
```
<!--output-->
```text
version in production: 1 | from the "boosting" run: True
```

### P.5 Step 4: serve through an API that validates its inputs

The service (book, sections 4.2 and 4.6) loads the model **by alias**, defines an input **schema** (types, bounds) and returns the **version of the model** along with the score. An invalid input is refused with a 422 error: this validation is what protects the owner from an absurd score.

```python
from typing import Literal, Optional
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

class Customer(BaseModel):
    age: int = Field(ge=15, le=100)
    city: str
    acquisition_channel: Literal["Shop", "Website", "Social"]
    device: Optional[Literal["mobile", "pc", "tablet"]] = None
    tenure_months: int = Field(ge=0)
    orders_12m: int = Field(ge=0)
    average_order: Optional[float] = Field(default=None, ge=0)
    spend_12m: float = Field(ge=0)
    recency_days: int = Field(ge=0, le=365)
    returns_12m: int = Field(ge=0)
    average_satisfaction: Optional[float] = Field(default=None, ge=1, le=5)
    support_tickets_12m: int = Field(ge=0)
    loyalty_program: Literal[0, 1]
    promos_received_12m: int = Field(ge=0)
    promo_share: float = Field(ge=0, le=1)
    email_open_rate: float = Field(ge=0, le=1)
    average_delivery_days: Optional[float] = Field(default=None, ge=0)
    preferred_category: Literal["A", "B", "C", "D"]
    area_income: float

prod_model = mlflow.sklearn.load_model("models:/churn_model@production")
app = FastAPI(title="Churn score")

@app.get("/health")
def health():
    return {"status": "ok", "model_version": int(mv.version)}

@app.post("/predict")
def predict(c: Customer):
    row = pd.DataFrame([c.model_dump()])[INPUTS]
    return {"score": round(float(prod_model.predict_proba(row)[0, 1]), 6), "model_version": int(mv.version)}

api = TestClient(app)
print(api.get("/health").json())
```
<!--output-->
```text
{'status': 'ok', 'model_version': 1}
```

We **test the contract** of the API: a valid customer, an invalid customer, a missing optional value, and above all the **parity** with the offline calculation (the service must not compute anything other than what the notebook computes).

```python
example = X_te.iloc[0].to_dict()
example = {k: (None if isinstance(v, float) and np.isnan(v) else (v.item() if hasattr(v, "item") else v)) for k, v in example.items()}
resp = api.post("/predict", json=example)
print("valid customer     :", resp.status_code, resp.json())
print("offline parity     :", abs(resp.json()["score"] - float(pipe.predict_proba(X_te.iloc[[0]])[0, 1])) < 1e-4)

invalid = {**example, "age": 250, "acquisition_channel": "Other"}
r = api.post("/predict", json=invalid)
print("invalid customer   :", r.status_code, "| fields refused:", sorted(e["loc"][-1] for e in r.json()["detail"]))

no_satisfaction = {**example, "average_satisfaction": None}
print("missing value      :", api.post("/predict", json=no_satisfaction).status_code)
```
<!--output-->
```text
valid customer     : 200 {'score': 0.017973, 'model_version': 1}
offline parity     : True
invalid customer   : 422 | fields refused: ['acquisition_channel', 'age']
missing value      : 200
```

### P.6 Step 5: log and monitor

A model in production has to be **watched**: we log each prediction, then we compare what the model sees today with what it saw in training (book, sections 4.3 and 4.7). Let us simulate **eight weeks** of operation. The customers of each week are drawn from the test set; from week 5 on, a **promotion campaign** changes the clientele: we oversample customers who are very sensitive to promotions and not very satisfied (this is a **feature drift**, also called covariate drift: the customers change, not the rule that links their characteristics to churn).

```python
rng = np.random.default_rng(CONFIG["seed"])
base = X_te.copy()
base["actual"] = y_te.to_numpy()

def week(i, n=500):
    weights = np.ones(len(base))
    if i >= 5:                                             # promotion campaign from week 5 on
        intensity = 1 + 2.5 * (i - 4) / 4
        weights = np.exp(intensity * (2.0 * (base["promo_share"].to_numpy() - 0.3) - 0.6 * (np.nan_to_num(base["average_satisfaction"].to_numpy(), nan=3.5) - 3.5)))
    idx = rng.choice(len(base), n, replace=False if i < 5 else True, p=weights / weights.sum())
    return base.iloc[idx].copy().assign(week=i)

log = pd.concat([week(i) for i in range(1, 9)], ignore_index=True)
log["score"] = pipe.predict_proba(log[INPUTS])[:, 1]
print(log.groupby("week")[["promo_share", "score"]].mean().round(3).T.to_string())
```
<!--output-->
```text
week             1      2      3      4      5      6      7      8
promo_share  0.274  0.289  0.300  0.274  0.572  0.684  0.748  0.799
score        0.127  0.130  0.134  0.132  0.188  0.233  0.249  0.311
```

To **measure** the drift of a feature, we use the **population stability index** (PSI), written by hand: we cut the feature into bins based on the **training** set, then we compare the proportions observed today with yesterday's.

$$\text{PSI}=\sum_{k}(a_k-e_k)\ln\frac{a_k}{e_k}$$

where $e_k$ is the expected share (training) in bin $k$ and $a_k$ the current share. The usual rule: below 0.1, stable; from 0.1 to 0.25, to be watched; above 0.25, marked drift.

```python
def psi(expected, current, bins=10):
    expected, current = np.asarray(expected, float), np.asarray(current, float)
    edges = np.unique(np.quantile(expected[~np.isnan(expected)], np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    e = np.histogram(expected[~np.isnan(expected)], edges)[0] / np.sum(~np.isnan(expected))
    a = np.histogram(current[~np.isnan(current)], edges)[0] / np.sum(~np.isnan(current))
    e, a = np.clip(e, 1e-4, None), np.clip(a, 1e-4, None)
    return float(np.sum((a - e) * np.log(a / e)))

watched = ["promo_share", "average_satisfaction", "recency_days", "orders_12m", "age", "spend_12m"]
table = pd.DataFrame({f"w{i}": {v: psi(X_tr[v], log.loc[log.week == i, v]) for v in watched} for i in range(1, 9)})
scores_tr = pipe.predict_proba(X_tr)[:, 1]
table.loc["model score"] = [psi(scores_tr, log.loc[log.week == i, "score"]) for i in range(1, 9)]
print(table.round(3).to_string())
```
<!--output-->
```text
                         w1     w2     w3     w4     w5     w6     w7     w8
promo_share           0.017  0.031  0.026  0.009  0.963  1.864  2.812  4.083
average_satisfaction  0.011  0.009  0.020  0.009  0.539  1.191  1.724  3.016
recency_days          0.014  0.007  0.003  0.022  0.064  0.118  0.201  0.462
orders_12m            0.010  0.011  0.008  0.013  0.091  0.077  0.146  0.229
age                   0.025  0.021  0.025  0.009  0.169  0.449  0.515  0.992
spend_12m             0.013  0.031  0.020  0.030  0.170  0.296  0.421  0.601
model score           0.009  0.026  0.030  0.048  0.229  0.357  0.604  0.910
```

An **alert rule** turns these numbers into action: here, we raise an alert if the PSI of at least **two** features, or that of the **score**, exceeds the threshold in the configuration.

```python
def alert(column, threshold=CONFIG["psi_alert_threshold"]):
    v = table.drop(index="model score")[column]
    return bool((v > threshold).sum() >= 2 or table.loc["model score", column] > threshold)

state = pd.DataFrame({"week": range(1, 9), "alert": [alert(f"w{i}") for i in range(1, 9)]})
print(state.T.to_string(header=False))
print("first alert in week:", int(state.loc[state["alert"], "week"].min()) if state["alert"].any() else "none")
```
<!--output-->
```text
week       1      2      3      4     5     6     7     8
alert  False  False  False  False  True  True  True  True
first alert in week: 5
```

### P.7 Step 6: does the drift damage the performance?

A drift alert is **not** a performance alert (book, section 4.7). The labels (did the customer leave?) arrive only **after 90 days**: in the meantime, we are blind. Once the labels are known, we can measure.

```python
perf = log.groupby("week").apply(lambda g: pd.Series({"AUC": roc_auc_score(g["actual"], g["score"]), "churn rate": g["actual"].mean(), "mean score": g["score"].mean()}))
print(perf.round(3).T.to_string())
```
<!--output-->
```text
week            1      2      3      4      5      6      7      8
AUC         0.875  0.908  0.863  0.853  0.779  0.811  0.830  0.823
churn rate  0.138  0.140  0.158  0.154  0.212  0.274  0.254  0.304
mean score  0.127  0.130  0.134  0.132  0.188  0.233  0.249  0.311
```

In our simulation, the drift is a pure **feature drift**: the customers change, but the relationship between their characteristics and churn stays the same. Two findings, both instructive:

- **The AUC falls** (about 0.875 on average over weeks 1 to 4, about 0.81 over weeks 5 to 8) **although the rule has not changed**. The clientele has become more homogeneous (many customers sensitive to promotions) and is simply **harder to rank**: the AUC depends on the population on which it is measured, and cannot be compared from one population to another.
- **The calibration holds**: the observed churn rate follows the mean score (for example 0.304 observed for 0.311 predicted in week 8). The model does not get the level "wrong"; there are just more customers at risk.

So a fall in AUC is **not** in itself proof that the model is broken. Let us now look at the situation where **the rule itself changes** (concept drift): from week 5 on, customers who are sensitive to promotions leave **more than the model expects** (simulation: their actual probability of churn is multiplied by two).

```python
rng2 = np.random.default_rng(11)
j2 = log.copy()
sensitive = (j2["promo_share"] > 0.5) & (j2["loyalty_program"] == 0)
doubled = (j2["week"] >= 5) & sensitive
p_actual = np.clip(j2["score"].to_numpy() * np.where(doubled, 2.0, 1.0), 0, 0.98)
j2["actual_concept"] = np.where(j2["week"] >= 5, rng2.binomial(1, p_actual), j2["actual"])
perf2 = j2.groupby("week").apply(lambda g: pd.Series({"AUC": roc_auc_score(g["actual_concept"], g["score"]), "gap (observed - predicted)": g["actual_concept"].mean() - g["score"].mean()}))
print(perf2.round(3).T.to_string())
```
<!--output-->
```text
week                            1      2      3      4      5      6      7      8
AUC                         0.875  0.908  0.863  0.853  0.917  0.932  0.934  0.952
gap (observed - predicted)  0.011  0.010  0.024  0.022  0.098  0.129  0.123  0.127
```

```python hide
# where does the rise in AUC come from? same draw of the labels from the scores, but WITHOUT the doubling
rng3 = np.random.default_rng(11)
no_doubling = np.where(j2["week"] >= 5, rng3.binomial(1, np.clip(j2["score"].to_numpy(), 0, 0.98)), j2["actual"])
auc_no_doubling = [round(roc_auc_score(no_doubling[j2["week"] == i], j2.loc[j2["week"] == i, "score"]), 3) for i in range(5, 9)]
print("AUC weeks 5 to 8, labels drawn from the scores, without doubling:", auc_no_doubling)
assert min(auc_no_doubling) > 0.88 and perf2["AUC"].loc[5:].mean() > np.mean(auc_no_doubling)
```
<!--output-->
```text
AUC weeks 5 to 8, labels drawn from the scores, without doubling: [0.903, 0.907, 0.891, 0.915]
```

In this scenario, the AUC **signals nothing**: it even rises (from 0.85-0.91 in weeks 1 to 4 to 0.92-0.95 afterward). Most of this rise comes from our simulation: from week 5 on, the labels are drawn from the model's own scores, which therefore rank well by construction (an AUC of about 0.90 even without the doubling); the doubling, which widens the gap between the sensitive customers and the others, does the rest. Only the **gap between the observed rate and the mean score** (the calibration defect, Volume III, section 5.2) reveals the problem: it goes from about 0.01-0.02 to about 0.10-0.13. Hence the practical rule: monitor **both** the drift of the inputs (immediate, without labels) and the **calibration** as soon as the labels arrive; the AUC alone can reassure wrongly just as it can alarm wrongly.

**Retraining.** Once the decision is made, we retrain on a **recent window**, we compare the candidate with the old model on **recent** data, and we promote the candidate only if it is better (**promotion gate**).

```python
recent = j2[j2["week"].between(5, 6)]
to_retrain = recent.drop(columns=["actual", "score", "week", "actual_concept"])
new = make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"], max_iter=60)).fit(pd.concat([X_tr, to_retrain]), pd.concat([y_tr, recent["actual_concept"]]))
eval_ = j2[j2["week"].between(7, 8)]
old_auc = roc_auc_score(eval_["actual_concept"], pipe.predict_proba(eval_[INPUTS])[:, 1])
new_auc = roc_auc_score(eval_["actual_concept"], new.predict_proba(eval_[INPUTS])[:, 1])
print(f"weeks 7-8: AUC of the old model {old_auc:.4f} | of the candidate {new_auc:.4f}")
print("promote the candidate:", "YES" if new_auc > old_auc + 0.005 else "NO (gain too small)")
```
<!--output-->
```text
weeks 7-8: AUC of the old model 0.9439 | of the candidate 0.9381
promote the candidate: NO (gain too small)
```

```python hide
# weeks 5 to 8 are drawn with replacement from the same 3,000 customers: how many of weeks 7-8 did the candidate see?
ids = pd.util.hash_pandas_object(j2[INPUTS], index=False).to_numpy()
seen = np.isin(ids[eval_.index], ids[recent.index])
v, p_old, p_new = eval_["actual_concept"].to_numpy(), pipe.predict_proba(eval_[INPUTS])[:, 1], new.predict_proba(eval_[INPUTS])[:, 1]
print(f"weeks 7-8: {seen.sum()} rows out of {len(seen)} already in weeks 5-6; on the {(~seen).sum()} others: old {roc_auc_score(v[~seen], p_old[~seen]):.4f}, candidate {roc_auc_score(v[~seen], p_new[~seen]):.4f}")
```
<!--output-->
```text
weeks 7-8: 822 rows out of 1000 already in weeks 5-6; on the 178 others: old 0.8921, candidate 0.8809
```

The gate refuses the promotion: the candidate, trained with few recent data, **does no better** than the old model (its AUC is even slightly lower). The comparison actually favored it: our weeks are drawn from the same 3,000 customers, and 822 of the 1,000 rows of weeks 7-8 concern customers it had already met in weeks 5-6. On the other 178, it does no better either (0.881 against 0.892). In real life, always evaluate a retrained model on customers it has not seen (book, section 4.7). But the real problem in this scenario is a **calibration defect**, and there is a remedy far cheaper than retraining: **recalibrate** the scores of the old model on the recent data (Platt scaling, Volume III, section 5.2).

```python
from sklearn.linear_model import LogisticRegression as LR

def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p)).reshape(-1, 1)

platt = LR(C=1e6).fit(logit(recent["score"].to_numpy()), recent["actual_concept"])
s78 = eval_["score"].to_numpy()
recal = platt.predict_proba(logit(s78))[:, 1]
print(f"weeks 7-8: observed rate {eval_['actual_concept'].mean():.3f} | mean score before {s78.mean():.3f} | after recalibration {recal.mean():.3f}")
print(f"AUC before {roc_auc_score(eval_['actual_concept'], s78):.4f} | after {roc_auc_score(eval_['actual_concept'], recal):.4f}  (the ranking does not change: the transformation is increasing)")
```
<!--output-->
```text
weeks 7-8: observed rate 0.405 | mean score before 0.280 | after recalibration 0.404
AUC before 0.9439 | after 0.9439  (the ranking does not change: the transformation is increasing)
```

Recalibration brings the mean score back to the level of the observed rate **without touching the ranking**: it is the first answer to try when only the calibration drifts. It still has to go through the same promotion gate, and it is versioned like a model.

### P.8 Step 7: automate

It must be possible to **replay** everything above **without intervention**. We write it as commands and configuration files. They are **not executed here** (neither Docker nor a continuous integration service is available in our environment); each line is explained in the book, sections 4.4 and 4.6.

```dockerfile noexec
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY service/ service/
ENV MODEL_ALIAS=production
EXPOSE 8000
CMD ["uvicorn", "service.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml noexec
# .github/workflows/ci.yml: on every change, test before being allowed to deliver
name: ci
on: [push, pull_request]
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: pip install -r requirements.txt
      - run: pytest -q                       # tests of the data, the model and the API contract
```

### P.9 Step 8: the go-live report

We finish with a **decision list** (go / no-go), generated from the results: putting a model into production is justified by written criteria, not by a feeling.

```python
criteria = {
    "data validated (no problem detected)": not problems,
    "model tests passed": all(tests.values()),
    "test AUC above 0.85": roc_auc_score(y_te, p_te) > 0.85,
    "API: invalid input refused (422)": r.status_code == 422,
    "API: parity with the offline calculation": abs(resp.json()["score"] - float(pipe.predict_proba(X_te.iloc[[0]])[0, 1])) < 1e-4,
    'model registered under the "production" alias': mv.aliases == ["production"] or "production" in mv.aliases,
    "monitoring: the alert rule detects the simulated drift (week 5)": bool(state["alert"].any()) and int(state.loc[state["alert"], "week"].min()) == 5,
}
for name, ok in criteria.items():
    print("OK    " if ok else "REVIEW", name)
print("\nDecision:", "GO for production" if all(criteria.values()) else "NO-GO")
```
<!--output-->
```text
OK     data validated (no problem detected)
OK     model tests passed
OK     test AUC above 0.85
OK     API: invalid input refused (422)
OK     API: parity with the offline calculation
OK     model registered under the "production" alias
OK     monitoring: the alert rule detects the simulated drift (week 5)

Decision: GO for production
```

> ✅ **Key takeaways.** A model in production is **a tested pipeline, a versioned model, an API that validates, monitoring that watches and a way to roll back**. The model is only one of the building blocks; most failures come from elsewhere: data that change, invalid inputs, a new version that was not tested, labels that arrive too late.

### P.10 The limits of the study

- **A simulated production.** The "eight weeks" are drawn (with replacement from week 5 on) from the 3,000 customers of the test set; the drift is manufactured. In real production, drift is less clear-cut and its causes have to be found (a change in data collection, the season, a campaign, a faulty sensor).
- **No real service.** The API is tested **in memory** (`TestClient`): we did not measure its behavior under load, nor its security (authentication, rate limiting), nor the containerized deployment.
- **No orchestration.** Retraining is triggered by hand in this project; an orchestrator (book, section 4.4) would trigger it when a criterion is met.
- **An assumed decision threshold.** The threshold of 0.20 in the configuration was not optimized: it depends on the real costs of customer relations (Volume III, section 4.3.5).
- **Fairness and privacy are not treated here**: a churn score used to target customers raises these questions (Volume III, section 5.4; chapter 5 of this volume, section 5.4).

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections to reread are given in the answers. Thirty-five correct answers out of forty are the sign of a volume well learned; the questions on the optional parts (➕ 1.6, 2.5, 3.3, 4.4 to 4.7, 5.4, 6 and 7) count only if you have read them.

### Deep learning (chapter 1)

1. How many parameters does a dense network 784 → 128 → 10 have (biases included)?
2. Why is a neuron with a sigmoid output, trained with the logistic loss, "a logistic regression"?
3. A convolutional layer takes a 28 × 28 image with one channel and applies 8 filters of size 3 × 3 without padding. How many parameters does it have, and what is the size of the output map?
4. Why do gradients vanish in a deep network with sigmoid activations? Give an order of magnitude for 10 layers, and two remedies.
5. For a sigmoid neuron and the logistic loss, what is the gradient of the loss with respect to the pre-activation $z$ when the predicted probability is 0.8 and the label is 1?
6. Your network has a training loss that keeps falling and a validation loss that starts rising again. What is your diagnosis, and what can you do about it?
7. What does the forget gate of an LSTM do, and which problem of the simple recurrent network does the LSTM reduce?
8. On the customer table (churn), the network gets an AUC of 0.869 and boosting 0.896. What do you conclude, and what must you check before generalizing?

### NLP and language models (chapter 2)

9. Compute the TF-IDF weight ($\text{tf}\cdot\ln\frac N{\text{df}}$) of a word that appears twice in a review and in only one of the three reviews of the corpus.
10. What is the cosine between the count vectors $(1,0,1)$ and $(1,1,0)$?
11. A sentiment classifier gets 94% on a test cast in the same mold as the training data. Why can this figure mislead, and how do you check it?
12. Why do we divide the attention scores by $\sqrt{d_k}$? What is the standard deviation of the raw scores if $d_k=64$ and the components are independent with variance 1?
13. Roughly how many parameters does a transformer block of dimension $d=256$ have (order of magnitude $12\,d^2$)?
14. Why does attention cost "the square of the length", and what happens to the cost when we double the length of the sequence?
15. What does the temperature do in decoding? Give the probabilities of $\text{softmax}(2,1,0)$ at $T=1$ and at $T=0.5$.
16. A RAG system gives a false answer with confidence. Which links do you examine, and in which order?

### Big data and distributed computing (chapter 3)

17. What is the maximum speedup of a program 90% of whose time can be parallelized, on 10 machines and then on an infinite number?
18. Name three situations in which we should **not** distribute the computation.
19. Why can a mean not simply be combined as a "mean of means" in a MapReduce, and how do you rewrite it?
20. What is key skew in a join or a group-by, and how does salting correct it?
21. What is lazy evaluation in Spark, and what does an `Exchange` in a plan tell you?
22. A message consumer offers the "at least once" guarantee. What must the processing do for the result to stay correct?

### MLOps (chapter 4)

23. A service receives 50 requests per second and each request takes 0.2 s on average. How many requests are in progress on average (Little's law)?
24. Why should a model serialized with `pickle` be loaded only from a trusted source?
25. What is training-serving skew? Give an example that crashes no program.
26. What is the difference between a shadow deployment and a canary deployment?
27. Compute the PSI for a feature whose expected distribution is (0.5, 0.5) and whose observed distribution is (0.3, 0.7).
28. Tell feature drift from concept drift: which indicator detects each one?
29. Why can an estimate of performance without labels be blind? Quote the case seen in the chapter.
30. How do you go back to the previous version of a model in less than a minute?

### Data engineering (chapter 5)

31. A file has 19,700 rows, including 1,700 duplicates and 782 rejects. How many clean rows do you expect, and why is this "equation" a test?
32. Why does replaying a batch inflate the table with a simple append, and not with a merge (*upsert*)?
33. How many pairs would have to be compared for 5,000 customers without blocking? What is blocking for?
34. Why does a fingerprint of the email address (SHA-256 without a key) not protect people? What should you do instead?
35. Name four dimensions of data quality and, for two of them, a rule written as a small function.

### Cloud platforms (chapter 6)

36. Two components with 99.9% availability in series, then the same component doubled (in parallel): what availability does each architecture give?
37. A reserved machine costs 60% of the on-demand rate, whether you use the machine or not. From what usage rate does the reservation pay off?
38. Why can egress fees change the choice of a provider?

### Demo applications (chapter 7)

39. A Streamlit application retrains a model on every click. What is the cause, and how do you fix it?
40. When should the application be replaced with an API?

## Solutions to the questions

For the numerical questions, let us **compute** rather than trust our memory.

```python
import numpy as np

print("Q1  parameters:", 784 * 128 + 128 + 128 * 10 + 10)
print("Q3  filters:   ", 8 * (3 * 3 * 1) + 8, "parameters; map", 28 - 3 + 1, "x", 28 - 3 + 1)
print("Q4  0.25^10 =", f"{0.25**10:.2e}")
print("Q5  p - y =", round(0.8 - 1, 1))
print("Q9  TF-IDF =", round(2 * np.log(3 / 1), 3))
a, b = np.array([1, 0, 1]), np.array([1, 1, 0])
print("Q10 cosine =", round(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)), 2))
print("Q12 standard deviation of the scores =", np.sqrt(64))
print("Q13 12 d^2 =", 12 * 256**2)
softmax = lambda z, T: np.round(np.exp(np.array(z) / T) / np.exp(np.array(z) / T).sum(), 3)
print("Q15 T=1:", softmax([2, 1, 0], 1), " T=0.5:", softmax([2, 1, 0], 0.5))
print("Q17 Amdahl:", round(1 / (0.1 + 0.9 / 10), 2), "on 10; ceiling", 1 / 0.1)
print("Q23 Little: L =", 50 * 0.2)
ps, qs = np.array([0.5, 0.5]), np.array([0.3, 0.7])
print("Q27 PSI =", round(float(((qs - ps) * np.log(qs / ps)).sum()), 4))
print("Q31 clean rows =", 19700 - 1700 - 782)
print("Q33 pairs =", 5000 * 4999 // 2)
print("Q36 series =", round(0.999 * 0.999 * 100, 4), "%; parallel =", round((1 - 0.001**2) * 100, 4), "%")
```
<!--output-->
```text
Q1  parameters: 101770
Q3  filters:    80 parameters; map 26 x 26
Q4  0.25^10 = 9.54e-07
Q5  p - y = -0.2
Q9  TF-IDF = 2.197
Q10 cosine = 0.5
Q12 standard deviation of the scores = 8.0
Q13 12 d^2 = 786432
Q15 T=1: [0.665 0.245 0.09 ]  T=0.5: [0.867 0.117 0.016]
Q17 Amdahl: 5.26 on 10; ceiling 10.0
Q23 Little: L = 10.0
Q27 PSI = 0.1695
Q31 clean rows = 17218
Q33 pairs = 12497500
Q36 series = 99.8001 %; parallel = 99.9999 %
```

**1.** $784\times128+128+128\times10+10=101{,}770$ (code above): one weight matrix and one bias vector per layer. (1.1.3)

**2.** A neuron computes $\sigma(w\cdot x+b)$, exactly the form of logistic regression, and the logistic loss is the same: only the **algorithm** changes (gradient descent rather than a dedicated solver). (1.1.1, 1.1.4)

**3.** $8\times(3\times3\times1)+8=80$ parameters, whatever the size of the image; the output map measures $28-3+1=26$ by 26 (per filter). The **sharing** of the filters explains this low count. (1.2.2, 1.2.4)

**4.** The derivative of the sigmoid is at most 0.25; multiplied across 10 layers, it gives at best $0.25^{10}\approx10^{-6}$: the first layers hardly learn any more. Remedies: **ReLU** (derivative of 1 for positive values), **He initialization**, normalization, residual connections. (1.1.6)

**5.** For the sigmoid and the logistic loss, $\partial L/\partial z=p-y=0.8-1=-0.2$: the gradient is the difference between the probability and the label, with no unwanted factor. (1.1.5)

**6.** **Overfitting.** What you can do: **early stopping**, **weight decay**, **dropout**, a smaller network, data **augmentation**, more data; judge over **several seeds**, not on a single run. (1.1.8)

**7.** At each step, the forget gate decides what fraction of the cell's memory is **kept**. By letting the signal through almost intact, the LSTM reduces the **vanishing of the gradient over time** in the simple recurrent network. (1.3.2, 1.3.3)

**8.** On this table, **boosting does better** (0.896 against 0.869): the network is not the right default tool for tabular data of this size. Before generalizing, **repeat over several seeds and splits**, compare with a **paired test**, and check that the network was tuned as seriously as the boosting model. (1.6.3)

**9.** $\text{tf}\cdot\ln(N/\text{df})=2\ln3\approx2.197$ (code above): a word that is rare in the corpus weighs more than a word found everywhere, for which $\ln(N/N)=0$. (2.1.3)

**10.** Dot product 1; norms $\sqrt2$ each; cosine $=1/2=0.5$. (2.1.3)

**11.** A test **cast in the same mold** (same templates, same turns of phrase) measures mostly the memorization of the template. We need a test **written by hand, outside the templates**: in the chapter, the same method falls from 94.1% to 58.3%. (2.1.4, 2.1.5)

**12.** The dot product of two random vectors of dimension $d_k$ has a variance equal to $d_k$; without the division, the softmax **saturates** (one probability close to 1) and the gradients collapse. Standard deviation for $d_k=64$: $\sqrt{64}=8$. (2.2.3)

**13.** About $12\times256^2=786{,}432$ parameters: $4d^2$ for the attention (queries, keys, values, output) and $8d^2$ for the feed-forward network that follows it, with an expansion factor of 4. (2.2.5)

**14.** Each token is compared with **all** the others: $n^2$ scores. Doubling the length therefore multiplies the cost by **four**. (2.2.6)

**15.** The temperature **divides the logits** before the softmax: when it is low, it concentrates the mass on the most probable token; when it is high, it spreads it out. Results above: at $T=1$, $(0.665,\ 0.245,\ 0.090)$; at $T=0.5$, the top of the distribution climbs to $0.867$. (2.3.4)

**16.** From start to finish: **retrieval** (are the right passages found?), then **the context supplied** (is it complete, free of contradictions?), then **generation** (does the answer stay faithful to the passages?), with citations for checking. One faulty link gives an answer that is false and confident. (2.5.3)

**17.** $S(10)=1/(0.1+0.09)\approx5.26$; ceiling $1/(1-p)=10$ whatever the number of machines, and the cost of the shuffle lowers these values further. (3.1.5)

**18.** When the data **fit in the memory** of one machine, when the **coordination time** exceeds the gain, when an **SQL query on a Parquet file** with DuckDB answers in seconds, when the team does not have the means to **operate** a cluster. (3.1.10, 3.2.11)

**19.** The mean is not **associative**: the mean of the means of groups of different sizes is wrong. We combine **sums and counts**: each partition returns $(\text{sum},\text{count})$, then we divide at the end. (3.1.4)

**20.** A few keys gather a large share of the rows: one partition works much harder than the others and slows everything down. **Salting** adds a random suffix to the key, spreads the hot key over several partitions, then recombines. (3.2.9)

**21.** **Transformations** compute nothing; they build a plan, which only an **action** triggers. An `Exchange` marks a **shuffle**: data travel between machines, and this is where performance is paid for. (3.2.3, 3.2.4)

**22.** Be **idempotent**: processing the same message twice must not change the result (message key, merge rather than append). (3.3.3, 5.1.7)

**23.** $L=\lambda W=50\times0.2=10$ requests in progress on average: enough to size the number of processes. (4.2)

**24.** Loading a `pickle` file **runs code** chosen by its author: a booby-trapped file takes control of the machine. Load only files from a source you control, or prefer a format that runs nothing (ONNX, declared formats). (4.2, 4.5)

**25.** The data seen by the service are not prepared as they were in training. Example from the chapter: a **unit error** in one input crashes nothing but makes the AUC fall from 0.867 to 0.538 without any visible error. (4.1)

**26.** In **shadow** mode, the new version receives the same requests but **its answers are not used**: we compare without risk. In **canary** mode, a small fraction of the real traffic is served by the new version: we **measure** before widening. (4.2)

**27.** $\sum(q-p)\ln(q/p)=0.1695$ (code above), that is, between 0.1 and 0.25: a **moderate** change by the usual convention. (4.7)

**28.** **Feature drift**: the distribution of the inputs changes; the **PSI** or the Kolmogorov-Smirnov test spots it. **Concept drift**: the link between inputs and outcome changes while the inputs stay the same (PSI below 0.03 in the chapter); only the **performance** or the **calibration gap** spots it. (4.7, project P.7)

**29.** The estimate rests on the assumption that **the link between the features and the target has not changed**: if the concept drifts, it stays wrongly confident. In the chapter: 63% announced, 10% real. (4.3)

**30.** The service loads the model through an **alias** ("production") of the registry: rolling back means **moving the alias** to the previous version, without redeploying the code. (4.2, 4.5)

**31.** $19{,}700-1{,}700-782=17{,}218$ clean orders (code above). Every row read must end up **somewhere** (clean, duplicate, rejected): if the equation does not balance, the pipeline is losing or inventing rows in silence. (5.1.4)

**32.** A simple append **copies** the rows of the replayed batch again (17,218 → 23,111 in the chapter). A **merge** identifies the row by its key: the existing row is replaced, nothing is duplicated. (5.1.7)

**33.** $5{,}000\times4{,}999/2=12{,}497{,}500$ pairs, that is, about 12.5 million. **Blocking** compares only the records that share a key (in the chapter: same first name, same city, same signup date): 828 pairs, for a recall that must be **measured**. (5.3.5)

**34.** A fingerprint without a key can be **recovered with a dictionary**: hash the possible addresses and compare (4,200 addresses recovered out of 4,200 in the chapter). We need a **secret key** (HMAC), stored separately, and we must remember that **quasi-identifiers** re-identify. (5.4.5)

**35.** For example: **completeness**, **validity**, **uniqueness**, **consistency**, **accuracy**, **freshness**. A validity rule: `def valid_age(x): return 18 <= x <= 110`; a uniqueness rule: `def unique_ids(df): return df["id"].is_unique`. (5.2.2, 5.2.3)

**36.** In series: $0.999^2=99.8001\%$, **less** than each link; in parallel (redundancy whose failover works correctly): $1-0.001^2=99.9999\%$. A single link caps the whole. (6.1.4)

**37.** We pay $0.6$ for every hour of the year, used or not; on demand, we pay 1 per hour of use, that is, $u$ per hour of the year if the machine is used a fraction $u$ of the time: the reservation pays off as soon as $u>60\%$. With the invented prices of the chapter, the threshold is 62.5%. (6.3.1)

**38.** We pay for data **going out** (and not for data coming in): when the outgoing volumes are large, these fees can amount to **ten times** the compute, and make migration expensive (**data gravity**). (6.1.6, 6.3.3)

**39.** Streamlit **reruns the script** at each interaction: without a cache, the training is done again on every click. We put it in a function decorated with `cache_resource` (or `cache_data` for data) so that we pay for it only once. (7.2.1, 7.2.4)

**40.** When **another program** has to call the model, when **several teams** share it, when the model is **versioned** or there is an **availability requirement**: an application is made for a human, an API for programs. (7.4.9, 4.6)

## Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Compute a backpropagation, count parameters | 1.1 |
| Tune the optimizer and the regularization, judge over several seeds | 1.1.7, 1.1.8 |
| Explain convolution, pooling, recurrence, LSTM | 1.2, 1.3 |
| Compare a network with a baseline on a table | 1.6 |
| Represent a text and build a solid baseline | 2.1 |
| Compute attention, describe a transformer | 2.2 |
| Tune a decoding, know the limits of language models | 2.3 |
| Build and evaluate a RAG, an agent | 2.5 |
| Decide whether to distribute, put a bound on a gain | 3.1 |
| Read a Spark plan, handle skew and small files | 3.2 |
| Tell batch from stream, write idempotent processing | 3.3 |
| Make a model reproducible, test it, serve it | 4.1, 4.2 |
| Monitor, tune alerts, measure drift | 4.3, 4.7 |
| Orchestrate, track runs, automate delivery | 4.4, 4.5, 4.6 |
| Design a replayable ETL and measure its quality | 5.1, 5.2 |
| Reconcile records, protect people | 5.3, 5.4 |
| Reason about costs and security in the cloud | 6 |
| Design, test and publish a demo application | 7 |
| Deploy and monitor a model end to end | Volume project |
