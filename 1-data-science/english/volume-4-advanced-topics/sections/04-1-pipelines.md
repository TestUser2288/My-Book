## 4.1 Pipelines and automation

### From the notebook to a reproducible project

A notebook is an excellent tool for exploration and a poor tool for production: the order in which cells are run matters but is written nowhere, hidden state (a variable changed three cells up) alters the result, and nobody can say with which data or which library versions the model was produced. **Reproducibility** is the property that lets someone else (or yourself in six months) **build exactly the same model again**. It rests on five items, which you can tick off one by one:

| Item | Risk if it is missing | How to fix it |
|---|---|---|
| **Random seeds** | two training runs give two different models | one seed per random component (split, model, subsampling) |
| **Library versions** | an update silently changes a computation | requirements file with exact versions, isolated environment |
| **Data fingerprint** | nobody knows any more which data were used | checksum (hash) of the file or table, saved with the model |
| **Configuration** | parameters scattered through the code | a single configuration file, under version control |
| **Code** | "it worked on my machine" | Git repository; a commit identifies the exact code |

The safest habit is to write this information in a small **fingerprint** file, saved next to the model. Here, four lines are enough to capture what it would take to redo the training:

```python
import platform, sklearn
config = {"seed": 0, "test_share": 0.4, "model": "logistic", "C": 1.0}
fingerprint = {"data": hash_file("data/customers_ml.csv"), "config": config,
               "python": platform.python_version(), "numpy": np.__version__,
               "pandas": pd.__version__, "sklearn": sklearn.__version__}
print(json.dumps(fingerprint, indent=1))
```
<!--output-->
```text
{
 "data": "97dda0f4b5f2",
 "config": {
  "seed": 0,
  "test_share": 0.4,
  "model": "logistic",
  "C": 1.0
 },
 "python": "3.13.3",
 "numpy": "2.5.3",
 "pandas": "3.0.6",
 "sklearn": "1.9.1"
}
```

The hash is a "signature" of the file: changing **a single byte** changes the signature completely (this is the principle of cryptographic hash functions, which we will meet again in 4.5 to version data). So before any training, we can **check that the file really is the one we think it is**.

```python hide
copy = os.path.join(WORK, "customers_modified.csv")
shutil.copy("data/customers_ml.csv", copy)
with open(copy, "a") as f:
    f.write("\n")                                                  # a single extra byte
NUM("hash_orig", hash_file("data/customers_ml.csv", 8))
NUM("hash_modif", hash_file(copy, 8))
assert hash_file("data/customers_ml.csv") != hash_file(copy)

from sklearn.ensemble import RandomForestClassifier
Xn_tr = Xtr[d["num"]].fillna(Xtr[d["num"]].median()); Xn_te = Xte[d["num"]].fillna(Xtr[d["num"]].median())
def forest(seed):
    return RandomForestClassifier(n_estimators=60, max_depth=6, random_state=seed, n_jobs=1).fit(Xn_tr, ytr).predict_proba(Xn_te)[:, 1]
a, b = forest(1), forest(2)                                        # with no fixed seed, the seed is drawn at random: it is like two different seeds
NUM("gap_without", round(float(np.abs(a - b).max()), 3))
a, b = forest(0), forest(0)
NUM("gap_with", float(np.abs(a - b).max()))
assert float(np.abs(a - b).max()) == 0.0
```
<!--output-->
```text
NUM hash_orig 97dda0f4
NUM hash_modif 6fdebe4d
NUM gap_without 0.132
NUM gap_with 0.0
```

With no fixed seed, the seed is drawn at random on every run: training the same random forest twice in a row on the same data amounts to using two different seeds (here 1 and 2), and gives probabilities that differ by **up to 0.132** for the same customer; with the same seed, the gap is exactly 0.0. And one byte added at the end of the data file (here a simple line break) changes the start of the hash from `97dda0f4` to `6fdebe4d`.

> ⚠️ **Pitfall.** "Fixing the seed" is not always enough: on a GPU or in parallel, the order of floating-point additions can vary from one run to the next; some libraries have several seeds (one for NumPy, one for the library, one for the split). We aim for reproducibility **up to negligible numerical differences**, we check it with a test (below), and we write down the rare known exceptions.

### The pipeline: a single object to train, save and serve

Between the raw data and the probability of churn, there are preparation steps (imputing missing values, scaling, encoding categories) and a model. If these steps are written by hand in the notebook and **written again** in the application, they will end up diverging (see below). The solution is to gather them in **a single object**. In scikit-learn, it is a `Pipeline` (steps in series) that contains a `ColumnTransformer` (different steps for different columns), both seen in Volume III:

```python
print([(name, type(step).__name__) for name, step in v1.steps])
print([(name, type(t).__name__) for name, t, _ in v1.named_steps["pre"].transformers])
```
<!--output-->
```text
[('pre', 'ColumnTransformer'), ('clf', 'LogisticRegression')]
[('num', 'Pipeline'), ('cat', 'OneHotEncoder')]
```

Two properties make this choice valuable. First, **everything that is learned from the data** (medians for imputation, means and standard deviations for standardization, the list of categories) is learned **on the training set only** and then frozen: at any time, the object applies to a new customer the transformation
$$
z = \frac{x - \mu_{\text{train}}}{\sigma_{\text{train}}},
$$
never the new data's own statistics. This is what prevents the data leakage of Volume III. Second, the whole object is **serialized into one file** with `joblib`; loading it back gives a function that takes raw customers and returns a probability.

```python hide
path_v1 = os.path.join(WORK, "churn_v1.joblib")
joblib.dump(v1, path_v1)
reloaded = joblib.load(path_v1)
gap_reload = float(np.abs(reloaded.predict_proba(Xte)[:, 1] - v1.predict_proba(Xte)[:, 1]).max())
NUM("gap_reload", gap_reload); NUM("size_v1_kb", round(os.path.getsize(path_v1) / 1024))
assert gap_reload == 0.0
```
<!--output-->
```text
NUM gap_reload 0.0
NUM size_v1_kb 6
```

Once saved in a 6 KB file and loaded back, the model returns **exactly** the same probabilities as the original object (maximum gap: 0.0). This **parity** test is the first in a series that we are going to make systematic.

> 💡 **Intuition.** The pipeline is the **complete recipe**, not just the model: in production we do not say "here are the coefficients", we say "here is a function that takes a raw customer and returns a probability". As long as a preparation step lives outside this function, it is technical debt.

### The structure of a project

A reproducible project separates what changes fast (experiments) from what must stay stable (production code). Here is a common layout, found with variations in most teams:

```text
churn-project/
├── config/training.yaml         parameters: seed, hyperparameters, thresholds
├── data/                        raw data (never edited by hand); hash recorded
├── src/
│   ├── data.py                  loading + validation
│   ├── features.py              preparation (ColumnTransformer)
│   ├── training.py              fitting + evaluation + saving
│   └── service.py               scoring API (section 4.2)
├── tests/                       tests of data, code, model
├── notebooks/                   exploration only, nothing depends on it
├── requirements.txt             exact versions
└── Makefile                     "make test", "make train", "make serve"
```

The rule that matters is the one on the `notebooks/` line: **nothing must depend on a notebook**. A notebook may call the code in `src/`, never the other way round.

### Testing an ML system

Ordinary software is tested with assertions ("this function returns 4 for 2+2"); an ML model has no exact answer, but it has **invariants** that we can check. There are four families of tests, three of them specific to ML:

1. **code tests**: the preparation functions return the right type and the right shape (as in any software);
2. **data tests**: the *schema* (columns, types), the *ranges* of values and the missing values are as expected;
3. **behavior tests**: the model is deterministic, does not depend on the order of the rows, reacts in the right direction (more product returns, more risk of churn, all else being equal);
4. **non-regression tests**: the new model does no worse than a threshold, or than the model in production.

These tests are written as short functions that raise an error if the invariant is violated; the `pytest` tool finds them and runs them (we saw how to use it in Volume I). To stay inside the book's process, we write a small runner, and three representative tests:

```python
def test_schema(batch):
    assert list(batch.columns) == COLUMNS, "columns differ from those used in training"

def test_ranges(batch):
    assert batch["age"].between(18, 100).all(), "age outside [18, 100]"
    assert batch["promo_share"].dropna().between(0, 1).all(), "promo share outside [0, 1]"

def test_non_regression(batch, model, threshold=0.85):
    auc = roc_auc_score(yte, model.predict_proba(batch)[:, 1])
    assert auc >= threshold, f"AUC {auc:.3f} below the threshold {threshold}"
```

```python hide
def run_tests(tests, **ctx):
    for t in tests:
        names = t.__code__.co_varnames[:t.__code__.co_argcount]
        try:
            t(**{k: v for k, v in ctx.items() if k in names})
            print(f"  passed  {t.__name__}")
        except AssertionError as e:
            print(f"  FAILED  {t.__name__}: {e}")

def test_determinism(model, batch):
    p = pd.Series(model.predict_proba(batch)[:, 1], index=batch.index)
    shuffled = batch.sample(frac=1, random_state=0)                 # same customers, another order
    p_s = pd.Series(model.predict_proba(shuffled)[:, 1], index=shuffled.index).loc[batch.index]
    assert np.allclose(p, p_s, rtol=0, atol=1e-12), "depends on the order of the rows"

def test_no_leakage(batch):
    forbidden = {"churn_90d", "orders_after_target", "true_segment", "spend_6m", "customer_id"}
    assert not forbidden & set(batch.columns), f"forbidden column: {forbidden & set(batch.columns)}"
```

The first run, on a test batch that is as expected:

```python hide-code
print("valid batch:")
run_tests([test_schema, test_ranges, test_determinism, test_no_leakage, test_non_regression], batch=Xte, model=v1)
```
<!--output-->
```text
valid batch:
  passed  test_schema
  passed  test_ranges
  passed  test_determinism
  passed  test_no_leakage
  passed  test_non_regression
```

Then the same batch, after a typical **production incident**: an upstream system changed its export and now sends the share of purchases on promotion as a percentage (0 to 100) instead of a fraction (0 to 1), and a forbidden column has slipped into the file.

```python hide-code
broken_batch = Xte.copy()
broken_batch["promo_share"] = broken_batch["promo_share"] * 100
broken_batch["orders_after_target"] = 0
print("broken batch:")
run_tests([test_schema, test_ranges, test_determinism, test_no_leakage], batch=broken_batch, model=v1)
```
<!--output-->
```text
broken batch:
  FAILED  test_schema: columns differ from those used in training
  FAILED  test_ranges: promo share outside [0, 1]
  passed  test_determinism
  FAILED  test_no_leakage: forbidden column: {'orders_after_target'}
```

The range test and the schema test catch the anomaly **before** the model produces a single prediction, and that is their whole point: a model that receives absurd inputs almost never crashes; it answers something, and that "something" is silently wrong. A non-regression test sits at the end of the chain: if the new model falls below the threshold, we **refuse to publish it**.

> 🧭 **In practice.** A test that fails must **block** something: the training, the publication of the model, the release to production. A test that blocks nothing is a comment.

### Training-serving skew

The most frequent defect of ML systems in production has a name: **training-serving skew**. The model was trained on features computed in a certain way; in service, they are computed **differently**. The usual causes are mundane:

- the preparation code is **written twice** (in Python for training, in another language or by another team for serving);
- a **unit** changes (days/weeks, fraction/percentage, dollars/cents);
- a **default** value for missing data differs;
- a feature is computed with data **that do not exist yet** at prediction time (a leak through time, which the test set does not reveal).

Let us measure the effect of two unit errors, without touching the model: recency received in **weeks** instead of days, and the share of purchases on promotion received as a **percentage** instead of a fraction.

```python hide
def evaluate(batch):
    p = v1.predict_proba(batch)[:, 1]
    return roc_auc_score(yte, p), p.mean()

rows = []
for name, change in [("no defect", lambda x: x),
                     ("recency in weeks (÷ 7)", lambda x: x.assign(recency_days=x["recency_days"] / 7)),
                     ("promo share in % (× 100)", lambda x: x.assign(promo_share=x["promo_share"] * 100))]:
    auc, avg = evaluate(change(Xte))
    rows.append((name, auc, avg))
skew = pd.DataFrame(rows, columns=["input sent to the service", "AUC", "mean probability"])
for k, (name, auc, avg) in enumerate(rows):
    NUM(f"skew_auc{k}", round(auc, 3)); NUM(f"skew_mean{k}", round(100 * avg, 1))
NUM("test_rate", round(100 * yte.mean(), 1))
```
<!--output-->
```text
NUM skew_auc0 0.867
NUM skew_mean0 13.1
NUM skew_auc1 0.837
NUM skew_mean1 6.7
NUM skew_auc2 0.538
NUM skew_mean2 89.7
NUM test_rate 14.0
```

```python hide-code
print(skew.round(3).to_string(index=False))
```
<!--output-->
```text
input sent to the service   AUC  mean probability
                no defect 0.867             0.131
   recency in weeks (÷ 7) 0.837             0.067
 promo share in % (× 100) 0.538             0.897
```

Without any defect, the mean predicted probability (13.1%) is close to the observed rate (14.0%). With recency in weeks, the AUC falls from 0.867 to 0.837 and the mean probability to 6.7%: **the system does not crash, it gets things wrong**. The error on the promotion share is even more striking (AUC 0.538, mean probability 89.7%). No system alert goes off: the service answers within milliseconds, in the right format.

The remedies are well known, and all of them come down to **having a single computation path**:

1. **a single object** for the preparation and the model (the pipeline above), served as is;
2. **parity tests**: a batch of customers goes through both the training code and the service, and the outputs must match;
3. **range tests** on the inputs of the service (section 4.2);
4. for features computed from the history (number of orders over twelve months), a shared **feature store**, computed **once** and read by both training and serving;
5. **logging** the inputs actually received in production (section 4.3), so that their distribution can be compared with that of the training data.

### Thinking in graphs: the pipeline as a sequence of steps

A complete training pipeline is not a single function but a **sequence of steps**, each of which consumes the outputs of the previous ones: load, validate, prepare, train, evaluate, publish. Drawing it as a **directed acyclic graph** (DAG) brings three things: we see what depends on what (and therefore what can run in parallel), we can **restart from a given step** rather than start all over, and each step becomes **testable** on its own. Section 4.4 makes this idea precise and builds a version of it that runs.

```python hide
fig, ax = plt.subplots(figsize=(10.4, 3.9)); ax.set_xlim(0, 10.4); ax.set_ylim(0, 3.9); ax.axis("off")
nodes = {"dat": (1.0, 2.9, "Raw\ndata", MUTED), "val": (3.0, 2.9, "Validation\n(data\ntests)", RED), "fea": (5.0, 2.9, "Features\n(pipeline)", BLUE),
         "tra": (7.0, 2.9, "Training", BLUE), "eva": (9.0, 2.9, "Evaluation\n(non-\nregression)", RED),
         "cfg": (7.0, 0.9, "Configuration\n+ seed", MUTED), "reg": (9.0, 0.9, "Registry:\nversioned\nmodel", AQUA)}
for k, (x, y, t, c) in nodes.items():
    box(ax, x, y, 1.55, 1.1, t, c)
for a, b in [("dat", "val"), ("val", "fea"), ("fea", "tra"), ("tra", "eva")]:
    arrow(ax, (nodes[a][0] + 0.8, nodes[a][1]), (nodes[b][0] - 0.8, nodes[b][1]))
arrow(ax, (7.0, 1.5), (7.0, 2.33), MUTED, ls="--")
arrow(ax, (9.0, 2.33), (9.0, 1.47), AQUA)
ax.text(8.9, 1.9, "only if passed", fontsize=8.5, color=AQUA, ha="right")
arrow(ax, (3.0, 2.33), (3.0, 1.5), RED, ls=":")
ax.text(3.0, 1.2, "a data test fails:\nthe chain stops, alert sent", fontsize=8.5, color=RED, ha="center", va="center")
ax.text(5.2, 3.75, "A training pipeline is a graph: each arrow is a dependency", fontsize=10.5, ha="center", color=INK)
style.save(fig, "ch04-pipeline-dag.png")
```
<!--output-->
```text
figure: ch04-pipeline-dag.png
```

![The training pipeline as a graph: two control steps (red) can stop the chain, the configuration feeds the training, and only a model that passes the evaluation reaches the registry.](figures/ch04-pipeline-dag.png)

> 📒 **Practice.** The workbook has you write a set of tests for data and models (application 4.1), find what is missing to reproduce a model (exercise 4.1) and measure a training-serving skew (exercise 4.2).
