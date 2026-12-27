## ➕ 4.5 Experiment tracking and model registry

*Supplementary section: it extends 4.1 (reproducibility) and 4.2 (aliases, rollback).*

In a few weeks, an ML project produces dozens of models: we try a parameter, a feature, another algorithm. Without a method, we end up with files called `model_final.joblib`, `model_final_v2.joblib`, `model_final_ok.joblib`, and nobody knows any more which one is in production, with which parameters it was trained, or on which data. **Experiment tracking** solves this by recording, for each trial, everything needed to understand it and to redo it; the **model registry** manages, among these trials, the ones that are allowed to go to production.

### What we record for each trial

A trial (*run*) gathers:

- the **parameters**: hyperparameters, seed, choice of features, **data fingerprint** (4.1);
- the **metrics**: cross-validated AUC, test AUC, duration;
- the **artifacts**: the model itself, the list of columns, the charts;
- some **tags**: who launched it, version of the code (the Git commit number).

The runs that share a goal are grouped in an **experiment**. **MLflow** is the most widely used tool for this: a Python library that writes this information to a **tracking store** (a SQLite database locally, PostgreSQL or a managed service for a team) and exposes it through a web interface or through code. Everything below runs on a **temporary SQLite database**: no server is started, and nothing is kept after the run.

```python hide
import logging, mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.base import clone
from sklearn.model_selection import cross_val_score
logging.getLogger("mlflow").setLevel(logging.ERROR)
# types that skops agrees to reload, declared after review (it refuses any undeclared object)
APPROVED = ["numpy.dtype", "functools.partial", "sklearn.utils.validation.check_array",
            "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"]
```

We compare four candidates for churn prediction: two logistic regressions with different regularization, two boosting models with different learning rates. Each run records the parameters, the **cross-validated** AUC (on the training set: this is the one used to choose), the test AUC (used to judge once, Volume III), and the model.

```python
mlflow.set_tracking_uri(f"sqlite:///{WORK}/mlflow.db")
mlflow.create_experiment("churn", artifact_location=f"file://{WORK}/artifacts"); mlflow.set_experiment("churn")
FITTED = {}

def record_run(name, model, params):
    with mlflow.start_run(run_name=name):
        mlflow.log_params({**params, "seed": 0, "data_hash": hash_file("data/customers_ml.csv")})
        mlflow.log_metric("auc_cv", cross_val_score(model, Xtr, ytr, cv=3, scoring="roc_auc").mean())
        mlflow.log_metric("auc_test", roc_auc_score(yte, model.fit(Xtr, ytr).predict_proba(Xte)[:, 1]))
        mlflow.sklearn.log_model(model, name="model", skops_trusted_types=APPROVED)
    FITTED[name] = model

for name, base, params in [("logistic C=0.1", v1, {"clf__C": 0.1}), ("logistic C=1", v1, {"clf__C": 1.0}),
                           ("boosting lr=0.05", v2, {"clf__learning_rate": 0.05}), ("boosting lr=0.1", v2, {"clf__learning_rate": 0.1})]:
    record_run(name, clone(base).set_params(**params), params)
```

The file created by `log_model` is saved in the **skops** format, the cautious variant of `joblib` from 4.2: it refuses to reload any object that has not been **declared safe** (here the `APPROVED` list, drawn up after review). This is the logical answer to the danger of `pickle`. Now let us query the store: the runs are ranked from best to worst by cross-validated AUC.

```python
runs = mlflow.search_runs(experiment_names=["churn"], order_by=["metrics.auc_cv DESC"])
print(runs[["tags.mlflow.runName", "metrics.auc_cv", "metrics.auc_test"]].round(4).rename(columns=lambda c: c.split(".")[-1]).to_string(index=False))
```
<!--output-->
```text
         runName  auc_cv  auc_test
boosting lr=0.05  0.8907    0.8977
 boosting lr=0.1  0.8835    0.8926
    logistic C=1  0.8604    0.8674
  logistic C=0.1  0.8601    0.8672
```

```python hide
best = runs.iloc[0]
NUM("best_name", best["tags.mlflow.runName"]); NUM("auc_cv_best", round(best["metrics.auc_cv"], 3)); NUM("n_runs", len(runs))
assert best["tags.mlflow.runName"].startswith("boosting")
```
<!--output-->
```text
NUM best_name boosting lr=0.05
NUM auc_cv_best 0.891
NUM n_runs 4
```

The best run by cross-validation is "boosting lr=0.05" (AUC 0.891), and we choose **on the cross-validation, not on the test set**: choosing the model on the test set would contaminate it (Volume III). The test AUC, recorded alongside, serves as a final check. The 4 runs remain available, comparable and reproducible: the `data_hash` parameter says which data were used, and the model parameters say what was tuned.

> 🧭 **In practice.** Recording **everything** automatically costs little and saves a lot. A useful rule: a run whose data, code and environment cannot be recovered is not reproducible, and therefore does not exist. So we include the hash of the data, the Git commit and the requirements file (4.1). We **never** include a secret (password, access key).

### The model registry: aliases and promotion

Among all the runs, a few models deserve to go to production. The **model registry** names them and **versions** them: the model "churn" will have a version 1 and a version 2, each pointing back to the run that produced it. We add **aliases**, movable labels such as "champion" (the version in production) or "challenger" (the one being tested). The service of 4.2 loads `models:/churn@champion`: promoting a model or rolling back amounts to **moving the alias**, without touching the code of the service.

Let us register two versions (the best logistic regression and the best boosting model), and suppose that the logistic regression is currently in production.

```python
reg = MlflowClient()
run_ids = {r["tags.mlflow.runName"]: r["run_id"] for _, r in runs.iterrows()}
v_log = mlflow.register_model(f"runs:/{run_ids['logistic C=1']}/model", "churn").version
v_boost = mlflow.register_model(f"runs:/{run_ids['boosting lr=0.05']}/model", "churn").version
reg.set_registered_model_alias("churn", "champion", v_log)
reg.set_registered_model_alias("churn", "challenger", v_boost)
print({a: reg.get_model_version_by_alias("churn", a).version for a in ("champion", "challenger")})
```
<!--output-->
```text
{'champion': 1, 'challenger': 2}
```

Promotion and rollback are simple moves of an alias, and we always load through the alias:

```python
reg.set_registered_model_alias("churn", "champion", v_boost)          # promotion
in_prod = mlflow.sklearn.load_model("models:/churn@champion")
print("champion = version", reg.get_model_version_by_alias("churn", "champion").version)
reg.set_registered_model_alias("churn", "champion", v_log)            # rollback
print("champion = version", reg.get_model_version_by_alias("churn", "champion").version)
```
<!--output-->
```text
champion = version 2
champion = version 1
```

```python hide
gap_registry = float(np.abs(in_prod.predict_proba(Xte)[:, 1] - FITTED["boosting lr=0.05"].predict_proba(Xte)[:, 1]).max())
NUM("gap_registry", gap_registry)
assert gap_registry < 1e-12
v_champion = reg.get_model_version_by_alias("churn", "champion")
run_champion = reg.get_run(v_champion.run_id)
assert run_champion.data.params["data_hash"] == hash_file("data/customers_ml.csv")
NUM("hash_champion", run_champion.data.params["data_hash"][:8])
```
<!--output-->
```text
NUM gap_registry 0.0
NUM hash_champion 97dda0f4
```

The model reloaded through the alias returns **the same probabilities** as that of the run (maximum gap 0.0). And from any version in the registry, we can go back to the original run and then to the data (the hash `97dda0f4…` of the current champion): this is the **traceability** that 4.1 asked for. In case of a dispute ("why was this customer contacted in March?"), we know which version was "champion" that day, with which parameters, trained on which data.

> ⚠️ **Pitfall.** MLflow has had several systems for managing the life cycle of a model: the old "stages" (*Staging*, *Production*) are deprecated in favor of **aliases**, used here. Since the interfaces of these tools change fast, **check the documentation** of the installed version.

### Versioning data

Git versions code well, and large files badly (each version is stored in full, and repositories swell). For data, we use **content-addressed storage**: a file is stored under the name of its hash. Two identical files have the same name, so they are stored only once; two different versions have different names. In Git, we only version a small **pointer** (name of the file, hash, size); an up-to-date pointer is enough to find exactly the right version of the data. This is the principle of **DVC** (*data version control*), whose commands are the following (**not executed**: the tool is not installed here).

```bash noexec
dvc init                                          # once per repository
dvc add data/customers_ml.csv                     # creates customers_ml.csv.dvc (the pointer), makes Git ignore the file
git add data/customers_ml.csv.dvc .gitignore      # we version the pointer
git commit -m "Data of October 5"
dvc push                                          # sends the file to the configured remote storage
dvc checkout                                      # restores the version that matches the current commit
```

The mechanism can be rewritten by hand in a few lines, and that is the best way to understand it:

```python
def store(path, storage):
    h = hash_file(path, 64)                                         # full fingerprint (SHA-256)
    target = os.path.join(storage, h[:2], h)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if not os.path.exists(target):
        shutil.copy(path, target)                                   # an identical object is stored only once
    return {"file": os.path.basename(path), "hash": h, "size": os.path.getsize(path)}   # the pointer

def restore(pointer, storage, destination):
    source = os.path.join(storage, pointer["hash"][:2], pointer["hash"])
    assert hash_file(source, 64) == pointer["hash"], "corrupted object in the store"
    shutil.copy(source, destination)
```

Let us store the current version of the data, then a corrected version (a few values amended), then the current version a second time:

```python hide
storage = os.path.join(WORK, "storage")
corrected = os.path.join(WORK, "customers_corrected.csv")
tab = pd.read_csv("data/customers_ml.csv"); tab.loc[:4, "age"] = tab.loc[:4, "age"] + 1; tab.to_csv(corrected, index=False)
p1 = store("data/customers_ml.csv", storage)
p2 = store(corrected, storage)
p1_again = store("data/customers_ml.csv", storage)
n_objects = sum(len(fs) for _, _, fs in os.walk(storage))
restored = os.path.join(WORK, "restored.csv"); restore(p1, storage, restored)
assert hash_file(restored, 64) == p1["hash"] == p1_again["hash"] != p2["hash"] and n_objects == 2
assert p1["hash"].startswith(run_champion.data.params["data_hash"])
NUM("n_objects", n_objects); NUM("hash_p1", p1["hash"][:12]); NUM("hash_p2", p2["hash"][:12])
```
<!--output-->
```text
NUM n_objects 2
NUM hash_p1 97dda0f4b5f2
NUM hash_p2 cffd12d7f3bf
```

```python hide-code
print(pd.DataFrame([{"version": "current", **{k: (v[:12] if k == "hash" else v) for k, v in p1.items()}},
                    {"version": "corrected", **{k: (v[:12] if k == "hash" else v) for k, v in p2.items()}}]).to_string(index=False))
```
<!--output-->
```text
  version                    file         hash    size
  current        customers_ml.csv 97dda0f4b5f2 1103295
corrected customers_corrected.csv cffd12d7f3bf 1103295
```

Three calls, but only **2 objects** in the store: saving the current version a second time added nothing (same hash, same object). The hash of the current version starts with `97dda0f4b5f2` and that of the corrected version with `cffd12d7f3bf`; restoring a pointer gives back a file with the same hash, and refuses an altered object. The data hash recorded in the MLflow runs above is precisely the beginning of this one: **the model registry and the data store agree with each other**.

```python hide
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.0), gridspec_kw={"width_ratios": [1.2, 1]})
a.set_xlim(0, 10); a.set_ylim(0, 5); a.axis("off")
box(a, 1.3, 3.8, 2.2, 0.9, "Data\nhash a1b2…", MUTED, size=9)
box(a, 1.3, 1.7, 2.2, 0.9, "Code\ncommit 7f3c…", MUTED, size=9)
box(a, 4.8, 2.75, 2.2, 1.3, "Run\nparameters,\nmetrics", BLUE, size=9)
box(a, 7.7, 3.8, 2.0, 0.9, "Model\nversion", AQUA, size=9)
box(a, 7.7, 1.7, 2.0, 0.9, "alias\n\"champion\"", ORANGE, size=9)
arrow(a, (2.45, 3.8), (3.7, 3.05)); arrow(a, (2.45, 1.7), (3.7, 2.45)); arrow(a, (5.95, 3.0), (6.7, 3.7))
arrow(a, (7.7, 2.17), (7.7, 3.33), ORANGE, ls="--")
a.text(5.0, 4.7, "Traceability: from the alias to the data", ha="center", fontsize=10.5, color=INK)
colors = [BLUE if n.startswith("logistic") else ORANGE for n in runs["tags.mlflow.runName"]]
b.scatter(runs["metrics.auc_cv"], runs["metrics.auc_test"], c=colors, s=60, zorder=3)
for _, r in runs.iterrows():
    b.annotate(r["tags.mlflow.runName"], (r["metrics.auc_cv"], r["metrics.auc_test"]), textcoords="offset points", xytext=(-30, 9) if r["tags.mlflow.runName"] == "logistic C=0.1" else (5, -10), fontsize=7.5, color=INK2)
lim = [runs[["metrics.auc_cv", "metrics.auc_test"]].min().min() - 0.01, runs[["metrics.auc_cv", "metrics.auc_test"]].max().max() + 0.01]
b.plot(lim, lim, color=MUTED, ls="--", lw=1); b.set_xlim(lim); b.set_ylim(lim)
b.set_xlabel("cross-validated AUC (choice)"); b.set_ylabel("test AUC (check)"); b.set_title("The four recorded runs", fontsize=10.5)
fig.tight_layout(); style.save(fig, "ch04-tracking.png")
```
<!--output-->
```text
figure: ch04-tracking.png
```

![Left: the chain of traceability, from the alias "champion" to the version of the model, to the run that produced it, to the data and the code. Right: cross-validated AUC (used to choose) and test AUC (used to check) of the four runs; the two measures rank the runs in the same order; the test is a little higher, probably because cross-validation trains each model on only two thirds of the training set.](figures/ch04-tracking.png)

> 📒 **Practice.** The workbook has you track a small hyperparameter search with MLflow and promote a model through an alias (application 4.6), and see what the hash reveals when five values in the data change (exercise 4.7).
