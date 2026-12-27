# Chapter 4: MLOps

> "A model that lives only in a notebook has not helped anyone yet."

The three previous volumes taught you to **build** good models: estimate them, validate them, explain them. This chapter answers the next question, the one people usually discover the hard way: **what happens the day after the model is good?** It has to be made usable by others (an application, a retention team, a sales team), kept reproducible, replaced without breaking whatever uses it, and we have to notice when it stops telling the truth. These practices as a whole have a name, **MLOps** (*machine learning operations*), by analogy with DevOps in software.


## The path through this chapter

- **4.1 Pipelines and automation**: from the notebook to a reproducible project, the pipeline that is fitted once, tests of data and models, the pitfall of the skew between training and serving.
- **4.2 Deployment and serving**: the four ways to serve a model, serialization (and its dangers), a scoring API, and how to replace a model without breaking the service.
- **4.3 Monitoring**: what to watch, logging, living with labels that arrive late, tuning alerts that do not wear people out.
- ➕ **4.4 Orchestration**: task graphs, retries, idempotence, with a mini-orchestrator you can run.
- ➕ **4.5 Experiment tracking**: MLflow, the model registry, versioning data.
- ➕ **4.6 CI/CD, Docker, Kubernetes, REST APIs**: automating delivery, packaging, exposing a service cleanly.
- ➕ **4.7 Model monitoring and drift detection**: PSI, the Kolmogorov-Smirnov test, and a simulated month in production.

## The common thread: the churn model, from notebook to service

We go back to the **churn model** of Volume III (section 2.4): predict, for each of the shop's 12,000 customers, whether they will have stopped ordering within 90 days (`churn_90d`, 14.0% of churners). The columns that are targets or leaks (`spend_6m`, `true_segment`, and above all `orders_after_target`, the data leakage of Volume III, section 1.1) are excluded from the start: 19 input features remain. The data are **simulated** (fixed seeds); the models are the ones you know:

- **version 1**, a logistic regression with imputation, scaling and one-hot encoding, with an AUC of 0.867 on the test set;
- **version 2**, a histogram gradient boosting model that handles missing values and categories natively, with an AUC of 0.893.

For the needs of the chapter, the 12,000 customers are split into three sets that do not overlap: **7,200 for training**, **2,400 for testing** (used to judge once), and **2,400 in a "production pool"**, which will be our source of "new" customers in the sections on deployment and monitoring.

> 💡 **Intuition.** A model is a **function**; an ML system is a **production line**. The function is judged on a test set. The line is judged on its **reliability** (it runs every day), its **reproducibility** (we can build the same model again), its **traceability** (we know which version produced which decision) and its **vigilance** (it notices when the world changes). The next figure shows the five links of the chain; the chapter goes through them in order, then adds the tools that automate them.

![The links of an ML system: data, training pipeline, versioned model, service, decisions. Monitoring observes the whole; the labels that arrive later (here after 90 days) let us measure the real performance and retrain.](figures/ch04-mlops-chain.png)

## What is executed, and what is not

This book only shows examples that teach something. Everything that runs here runs **offline and inside the Python process**: the API is queried by a test client (no network port is opened), experiment tracking uses a temporary SQLite database, the orchestrator is a small Python program. On the other hand, **Airflow, Prefect, dbt, Docker, Kubernetes, CI/CD workflows, DVC and Flask** are not among the tools this book executes (they are not installed on the machine that produced it, or are not among its dependencies): their examples are given **not executed**, and marked as such, each time with a minimal equivalent you can run when there is one. The names of commercial tools are examples, not recommendations; their interfaces change fast (**check their documentation** before relying on them).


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


The first run, on a test batch that is as expected:

```text
valid batch:
  passed  test_schema
  passed  test_ranges
  passed  test_determinism
  passed  test_no_leakage
  passed  test_non_regression
```

Then the same batch, after a typical **production incident**: an upstream system changed its export and now sends the share of purchases on promotion as a percentage (0 to 100) instead of a fraction (0 to 1), and a forbidden column has slipped into the file.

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


![The training pipeline as a graph: two control steps (red) can stop the chain, the configuration feeds the training, and only a model that passes the evaluation reaches the registry.](figures/ch04-pipeline-dag.png)

> 📒 **Practice.** The workbook has you write a set of tests for data and models (application 4.1), find what is missing to reproduce a model (exercise 4.1) and measure a training-serving skew (exercise 4.2).


## 4.2 Deployment and serving

A model that has been trained and tested is still useless as long as it is not **served**: as long as its predictions do not reach, on time and in the right form, the people who use them. **Deployment** is the set of choices that make this possible: *when* the prediction is computed, *where* the model runs, *in what format* it is saved, and *how* we replace it with a better one without interrupting the service.

### Four ways to serve a model

The choice depends first of all on one question: **how long can we wait for the prediction?**

| Mode | Principle | When to use it | Example (shop) |
|---|---|---|---|
| **Batch** | a program computes the prediction for **all** customers at a set time and writes it to a table | the decision is not immediate; we want the highest throughput at the lowest cost | every Monday, list the customers to contact |
| **Online** | a service answers **one request at a time**, within a few tens of milliseconds | the decision is made during the interaction | display an offer while the customer browses |
| **Streaming** | the prediction is computed as a **stream of events** flows in (chapter 3) | we must react within seconds to a sequence of events | detect an abandoned cart |
| **Embedded** | the model runs **on the user's side** (phone, cash register, browser) | no network, or data that must not leave the device | local suggestions in the mobile app |

> 🧭 **In practice.** The simplest option that fits is almost always the right one. Batch mode is the cheapest, the easiest to test and to rerun, and the least prone to failures; it is enough for many cases that we believe to be "real time". We only go online when **the value of the decision fades with the delay**.

**Latency and throughput budgets.** Two numbers decide the architecture: the **latency** (the time one request takes, written $W$) and the **throughput** (the number of requests per second, written $\lambda$). Their link with the number of requests **being processed at the same time**, $L$, is **Little's law**:
$$
L = \lambda \, W .
$$
If the website sends 200 requests per second to the service and each one takes 50 ms (0.05 s), there are on average $L = 200 \times 0.05 = 10$ requests in progress at any time: a service that only handles 4 at once **builds up a queue**, and latency explodes. To cope, we must either reduce $W$ (a lighter model, fewer features to compute) or multiply the serving processes (*workers*).

The gain of **batch** processing comes from a similar effect: applying the model to a table of customers in one go spreads the fixed costs (function call, type conversion) over all the rows.


On this model, scoring 300 customers one by one takes **more than ten times** as long as scoring them in a single call (we check this with an assertion every time the book is run, because the order of magnitude is stable while the exact times depend on the machine: so we do not quote them).

### Serializing the model: three formats and their conditions

Saving the model to a file is called **serializing** it. Three families of formats are common:

| Format | Strengths | Limits |
|---|---|---|
| **`pickle` / `joblib`** | immediate, keeps the whole scikit-learn pipeline | Python only; **tied to the versions** of scikit-learn and NumPy; **loading an untrusted file executes code** |
| **`skops`** | a variant of `joblib` that **refuses by default** any object not declared safe | same dependence on versions |
| **ONNX** | open format, **independent of the language**; a light runtime is enough (no scikit-learn in production) | only the operations known to the format can be exported; data preparation has to be exported too |

The danger of the first format deserves a demonstration, harmless here. Reading a `pickle` file means **executing** the instructions it contains; an attacker who can get you to load a "model" can therefore make you execute whatever they want. Here is a "model" that merely displays a message when it is loaded:

```python
import pickle

class Trap:
    def __reduce__(self):                       # instruction executed by pickle at loading time
        return (print, ("  ← some code has just been executed during loading",))

pickle.loads(pickle.dumps(Trap()))
```
<!--output-->
```text
  ← some code has just been executed during loading
```

**Rule**: we only load a `pickle` or `joblib` file if it comes from a source **we control** (our own registry, see 4.5), never from a download or an open file share. And we save with the model the **versions** of scikit-learn and NumPy that produced it (that is the role of the fingerprint of 4.1): a file loaded with another version can give a different result, without any error.

**The ONNX format** (*Open Neural Network Exchange*) represents a model as a **computation graph**: nodes (operations) linked by tensors. A logistic model is a graph with two nodes: a matrix product with a bias (`Gemm`, which computes $ZW + b$), then the sigmoid function. Here it is built by hand, from the coefficients learned by our pipeline:

```python
import onnx, onnxruntime as ort
from onnx import helper, TensorProto, numpy_helper
Z = v1.named_steps["pre"].transform(Xte); Z = Z.toarray() if hasattr(Z, "toarray") else Z
clf = v1.named_steps["clf"]; W, b = clf.coef_.T.astype(np.float32), clf.intercept_.astype(np.float32)
graph = helper.make_graph(
    [helper.make_node("Gemm", ["Z", "W", "b"], ["lin"]), helper.make_node("Sigmoid", ["lin"], ["p"])], "churn",
    [helper.make_tensor_value_info("Z", TensorProto.FLOAT, [None, W.shape[0]])],
    [helper.make_tensor_value_info("p", TensorProto.FLOAT, [None, 1])],
    [numpy_helper.from_array(W, "W"), numpy_helper.from_array(b, "b")])
```


The `onnxruntime` engine loads this 0.3 KB file **without scikit-learn** and returns the same probabilities to within $1.9\times10^{-7}$ on the 2,400 test customers (the computations are done in single precision, hence a gap of the order of $10^{-7}$ and not zero): the **parity** test seen in 4.1 also applies after a conversion. Two honest remarks. Here only the linear part is exported, and the preparation (imputation, scaling, encoding) still has to be done beforehand to produce the 49 columns of $Z$ (which reopens the door to the skew of 4.1). A dedicated converter (`skl2onnx`) exports the whole pipeline, at the price of limits on the transformations it accepts, **to be checked in its documentation** for each version.

### A prediction service with FastAPI

For online mode, the model is wrapped in a small **web service**. **FastAPI** is a Python library that exposes functions as HTTP *endpoints* and validates the inputs automatically with **pydantic**, which describes each expected field (type, bounds). The core of the service fits in about ten lines:

```python
class Customer(BaseModel):                     # the input contract: one line per feature
    age: int = Field(ge=18, le=100)
    promo_share: float = Field(ge=0, le=1)
    ...                                        # 19 fields in all, with their bounds

model = joblib.load(MODEL_PATH)                # loaded ONCE, at startup
app = FastAPI(title="Churn risk")

@app.post("/predict")
def predict(c: Customer):
    df = pd.DataFrame([c.model_dump()])[COLUMNS]
    return {"probability": float(model.predict_proba(df)[0, 1]), "version": VERSION}
```

The complete service (the 19 validated fields, `/health`, `/predict`, `/predict_batch`) is in `build/tools_ch04.py`; it is **executed** below. Instead of opening a network port, we query it with a **test client** (`TestClient`), which sends real HTTP requests to the program inside the same process: this is the standard way to test an API.

```python
from fastapi.testclient import TestClient
path_v2 = os.path.join(WORK, "churn_v2.joblib"); joblib.dump(v2, path_v2)
api = TestClient(create_app(path_v2, COLUMNS, version="2.0.0"))
print(api.get("/health").json())
customer = row_json(Xte.iloc[0])
response = api.post("/predict", json=customer)
print(response.status_code, response.json())
```
<!--output-->
```text
{'status': 'ok', 'version': '2.0.0'}
200 {'probability': 0.0049, 'version': '2.0.0'}
```


The answer of the service matches the offline prediction (**parity**: a maximum gap of 0.0000 on a batch of 50 customers sent to `/predict_batch`, up to rounding). The **input contract** is what protects the model from the absurd inputs of 4.1: an invalid request is refused **before** it reaches the model, with an error code 422 ("unprocessable entity") and a message, written by pydantic, that says which field is at fault.

```python
for name, request in [("17 years old", {**customer, "age": 17}), ("missing field", {k: v for k, v in customer.items() if k != "city"})]:
    r = api.post("/predict", json=request)
    error = r.json()["detail"][0]
    print(f"{name:14s} → {r.status_code} · field {error['loc'][-1]} · {error['msg']}")
```
<!--output-->
```text
17 years old   → 422 · field age · Input should be greater than or equal to 18
missing field  → 422 · field city · Field required
```

> ⚠️ **Pitfall.** Pydantic validation stops **impossible** values (a negative age, a fraction of 90); it does not stop values that are **plausible but wrong** (a recency in weeks instead of days is still a valid integer). The drift checks of 4.3 and 4.7 are there for that.

**Real-life serving.** In real life, this program is launched by a server (for example `uvicorn service:app --workers 4`) that opens a port, and several **processes** run in parallel to absorb the throughput (Little's law above). Each process loads **its own copy** of the model in memory: so we load it at startup and not on every request (repeated loading costs far more than the prediction), and we count the memory of one model times the number of processes. A `/health` route tells orchestration systems whether the service is ready: it must answer "ok" only **once the model is loaded**.

### Replacing a model without breaking the service

The version 2 model is better than version 1 on the test set. Should we swap them in one go? No, for two reasons: the test set is not production (the data may have changed, the inputs go through another computation path), and a defect would only show afterwards, on all customers at once. So we introduce the new model in **stages**, with three strategies that can be combined:

- **shadow mode**: version 2 receives **the same requests** and computes its scores, but its answers are **thrown away** (only logged); this is the least risky test, and it detects crashes, slow answers and large differences from version 1;
- **canary deployment**: a **small share** of the traffic (5%, 10%) is really served by version 2; we watch the indicators, then we increase the share or go back;
- **the A/B test**: two versions are compared on **groups drawn at random**, until the difference on a business metric is statistically established (Volume I, section 3.4.5; design of experiments in Volume II, chapter 8).

In every case, the decision of **who gets which version** must be **deterministic**: a given customer must always see the same version, otherwise their experience flips back and forth and the groups contaminate each other. We get this with a hash function applied to the identifier (the same principle as the hash of 4.1):

```python
import hashlib

def served_version(customer_id, canary_share, alias):
    draw = int(hashlib.sha256(str(customer_id).encode()).hexdigest(), 16) % 100     # stable integer between 0 and 99
    return alias["canary"] if draw < canary_share else alias["champion"]
```


On the 2,400 customers of the production pool, stages announced at 5, 10 and 25% really send 5.2, 10.4 and 25.5% of the customers to version 2: hashing spreads them evenly, with no state to store. The groups are **nested** (all the customers of the 10% stage are still in the 25% stage), which avoids switching customers back and forth as we scale up.

**Rollback** is the indispensable counterpart. It is only possible if two conditions were met beforehand: the old versions of the model are **kept, immutable and identified** (version number, hash of the file), and the service selects the version through an **alias** ("champion", "canary") rather than a file name written in the code. Going back then amounts to changing one line of configuration (here `alias["canary"] = "1.0.0"`: the canary points to version 1 again, and no customer receives version 2 any more), without rebuilding anything. Section 4.5 shows a model registry that provides exactly this.

**How many customers does it take to decide?** Suppose the retention offer is sent to the 10% of customers with the highest scores, and that we compare the **precision** of this targeting (the share of targeted customers who really churn) for the two versions. On the pool, where we know all the labels, the scores give:


Version 1 targets with a precision of 59.6% and version 2 with 67.5%: a real but **modest** advantage (7.9 points), all the more so as the two versions pick 65% of the same customers. To establish it with an 80% chance, we will need a large number of customers. The sample size formula for a test that compares two proportions (Volume I, chapter 3) is
$$
m \approx \frac{(z_{1-\alpha/2} + z_{1-\beta})^{2}\,\bigl[p_1(1-p_1) + p_2(1-p_2)\bigr]}{(p_2 - p_1)^{2}}
$$
with $z_{1-\alpha/2} = 1.96$ (5% level) and $z_{1-\beta} = 0.84$ (80% power), that is $m \approx 576$ **targeted** customers per group, and, since only 10% of customers are targeted, about **5,800 customers per group**. The simulation confirms it: when we draw groups of $n$ customers from the pool and test the difference, version 2 is recognized as better in 18% of the trials with 500 customers per group, 36% with 2,000, and 94% with 8,000.


![Left: a router sends a small share of the traffic to the new version (canary) and a copy to the shadow version. Right: probability of concluding that one version is better, by number of customers per group; the dashed line marks 80% and the blue line the size given by the formula.](figures/ch04-deployment.png)

> 💡 **Intuition.** Gradual deployment **buys information**: a 10% canary for one week measures the same effect as a full deployment, at one tenth of the risk. But information has a price in **time**: as long as the labels (here churn at 90 days) have not arrived, we can only judge on indirect indicators (latency, error rate, distribution of the scores, agreement with version 1). **Shadow mode** gives these indicators without risk; the canary adds the risk, but also measures the effect of the decision.

> ⚠️ **Pitfall.** In an A/B test of a model that triggers an action (a reminder, a discount), the metric is not the precision of the prediction but **the effect of the action on customers** (the retention obtained). A model that is very good at pointing out the customers who will leave is not necessarily the one that points out those whom an offer can keep: this is the distinction between prediction and causal effect, at the heart of Volume II, chapter 7.

> 📒 **Practice.** The workbook has you build and test the scoring API (application 4.2), convert a model to ONNX and check parity (exercise 4.3), and simulate a canary deployment with rollback (application 4.3).


## 4.3 Monitoring

Ordinary software fails **loudly**: an exception, an error screen, a service that no longer answers. An ML model fails **silently**: it keeps answering, in the right format, on time, with probabilities that no longer mean anything. We saw it in 4.1 with the unit errors; and the world also changes on its own (seasonality, new customers, a competitor, a campaign run by the company itself). **Monitoring** is the set of measurements that let us notice **in time**.

### Four layers of monitoring

We do not monitor "the model": we monitor four layers, which differ in what they measure and in **how long it takes before we know**.

| Layer | Examples of indicators | Available | What it detects |
|---|---|---|---|
| **System** | latency (median, p95), error rate, memory, availability | immediately | failures, saturation |
| **Data** | schema, missing values, ranges, distribution of each feature | immediately | a changed export, an upstream bug, the skew of 4.1 |
| **Model** | distribution of the scores, share of positive decisions, mean score | immediately | input drift, a model that has become extreme |
| **Business** | real churn rate, precision, gain from the retention offers | **after the label delay** (here 90 days) | the model no longer tells the truth |

The first three layers are visible right away but prove nothing about whether the model is right; the fourth is the only one that measures it, but it comes late. The whole difficulty of monitoring a model lies in this time lag, and the rest of the chapter comes back to it.

> 💡 **Intuition.** The first three layers are the **dashboard of the car** (speed, temperature); the last one is **the finish of the race**: we only know it at the end, so we must rely on the first three to know **sooner** whether something is going wrong.

**Latency: look at the tail, not the mean.** For the system layer, the mean is misleading: a few very slow requests go unnoticed in the mean and spoil the experience of the people who suffer them. We track **percentiles**: the *p95* is the time within which 95% of the requests are served. On a series of 20,000 simulated latencies (log-normal distribution, fixed seed):


```text
   indicator  latency (ms)
        mean            48
median (p50)            40
         p95           107
         p99           160
```

The mean latency is 48 ms and the median 40 ms, but **1 request in 20 takes more than 107 ms** and 1 in 100 more than 160 ms. A service commitment is therefore stated on a percentile ("95% of the answers in less than 100 ms"), never on the mean.

### Logging the predictions

No monitoring is possible without a **trace** of what the model received and answered. Every prediction in production is recorded: an identifier, the date, the **version of the model**, the inputs (or those used for monitoring), the output. This log has three uses: watching the distributions, **replaying** an incident ("what happened for this customer?"), and later **matching** each prediction with what really happened. A simple format will do: one JSON line per prediction.

```python
def log_prediction(file, pred_id, day, customer, proba, version):
    line = {"id": pred_id, "day": day, "version": version, "proba": round(proba, 4),
            "inputs": {k: customer[k] for k in ("recency_days", "average_satisfaction", "promo_share")}}
    with open(file, "a") as f:
        f.write(json.dumps(line) + "\n")
```

> ⚠️ **Pitfall.** The log contains customer data: it falls under data protection rules (retention period, restricted access, pseudonymization of the identifier, as few fields as possible). We only write what is useful for monitoring.

Let us simulate 60 days of production: every day, 40 customers from the production pool request a score (2,400 customers in all, the whole pool, once each), and the service logs them.


### Labels arrive late

The log contains 2,400 predictions over 60 days. To know whether they were **right**, we need the label: here, churn within the 90 days that follow the prediction. So a prediction made on day $t$ can only be judged from day $t + 90$ on. The performance of a model in production is thus **always one quarter late**, and during that time the model can degrade without anyone knowing.

Let us see what we know on three observation dates: on day 100 (the predictions of days 0 to 10 have matured), on day 120 (those of the first month), and on day 150 (all of them). We match the log with the labels available and compute the AUC with a confidence interval obtained by resampling (*bootstrap*, Volume I):


```text
 observation day  labeled predictions   AUC  lower bound  upper bound
             100                  440 0.884        0.834        0.925
             120                 1240 0.874        0.851        0.903
             150                 2400 0.888        0.869        0.905
```

On day 100, only 440 predictions have a label, and the estimated AUC (0.884) comes with an interval 0.092 wide; on day 150, with 2,400 predictions, the interval is 0.036 wide. Even when the labels finally start to arrive, **the beginning of the period is judged on few cases**: we only conclude that the model has degraded if the drop clearly exceeds the statistical uncertainty.

### Estimating performance without labels

Can we do without the label? Not entirely, but **part of the information is in the scores themselves**. If the model is **well calibrated** (a probability of 0.3 means that about 30% of these customers churn, Volume III, section 5.2), then among the customers the model flags, the expected number of churners is the **sum of the probabilities**, and the **expected precision** of the list is their mean. This is the principle of *confidence-based performance estimation* (CBPE):

$$
\text{expected precision} \;=\; \frac{1}{|S|}\sum_{i \in S} \hat p_i ,
\qquad S = \{ i : \hat p_i \ge s \}.
$$

```python
def expected_precision(p, threshold=0.30):
    flagged = p >= threshold
    return p[flagged].mean()
```

Let us compare this estimate, computed **without any label**, with the precision really observed in three situations: the test set (no change), a drift of the **inputs** (the population changes, the relationship between features and churn stays the same), and a drift of the **concept** (the population does not change, but the relationship does: here, a retention campaign keeps part of the customers the model flags; section 4.7 describes these scenarios in detail).


```text
                 situation  expected precision (scores)  real precision (labels)
test set (nothing changes)                        0.600                    0.609
      input drift (week 4)                        0.637                    0.552
    concept drift (week 4)                        0.633                    0.100
```

When nothing changes, the estimate without labels sticks to reality (60% expected against 61% observed on the test set). With input drift, it keeps the right order of magnitude (64% against 55% in week 4); the gap exceeds the standard error of the observed precision (3 points for 210 flagged customers), a reminder that calibration is never perfect, especially in regions the model has seen little of. With concept drift, it is **blind**: it still announces 63% while the real precision falls to 10%. This is logical: the estimator assumes that the relationship between features and churn has not moved; when that relationship is precisely what changes, the scores know nothing about it.

> 🧭 **In practice.** Estimation without labels is a valuable **early signal** against input drift and data bugs, and it is **useless** against concept drift. So we use it alongside the real measurement (late labels, a sample labeled by hand, a control group), never instead of it.

### Tuning alerts that do not wear people out

An indicator is only useful if it triggers **an action**. A badly tuned alert produces either too many false alarms (people end up ignoring them: this is **alert fatigue**), or too few (we miss the real failure). Take the mean score of the day as an indicator. We compute its mean $\mu$ and its standard deviation $\sigma$ over a **reference period** of 30 days without incident, then every day we look at the standardized deviation
$$
z_t = \frac{m_t - \mu}{\sigma},
$$
and we raise the alert if $|z_t|$ exceeds a threshold (2 or 3 standard deviations). For a normal variable, a threshold of 2 standard deviations is exceeded by chance about **one day in twenty** (5%). Over 60 days, the probability of at least one false alarm is therefore
$$
1 - 0.95^{60} \;\approx\; 0.95,
$$
almost certain, and with 20 indicators each monitored with this threshold, we expect on average $20 \times 60 \times 0.05 = 60$ false alarms per period. This is the problem of **multiple comparisons** (Volume I), here in an operational form.

Let us simulate 90 days of production with 200 customers per day, drawn from the pool. The first 60 days are without change (the first 30 serve as the reference); **from day 61 on, the population drifts** (more customers who are sensitive to promotions, fewer satisfied customers). We compare three rules on 300 simulated histories:

```python
def alert(z, rule):
    if rule == "2σ":        return np.abs(z) > 2
    if rule == "3σ":        return np.abs(z) > 3
    if rule == "2σ two days in a row":
        a = np.abs(z) > 2;  return a & np.r_[False, a[:-1]]
```


```text
                rule  false alarms (30 quiet days)  drift detected (%)  median delay (days)
                  2σ                           1.8                98.3                  4.0
                  3σ                           0.2                63.7                  9.0
2σ two days in a row                           0.1                59.0                 12.0
```

Over the 30 quiet days that follow the reference, the rule at 2 standard deviations gives 1.8 false alarms on average, the one at 3 standard deviations 0.2, and the "two days in a row" rule 0.1. After the drift begins (a moderate one: the mean score moves by about one daily standard deviation), these three rules detect it within 30 days in 98%, 64% and 59% of the histories, with a median delay of 4, 9 and 12 days. (Part of the 98% is luck: a rule that goes off 1.8 times in 30 quiet days also goes off by chance during a drift.) **No rule wins everywhere**: a stricter threshold reduces false alarms but delays or misses the detection. The setting is chosen knowing the **cost of each error** (a false alarm costs half an hour of analysis; an unseen drift costs badly targeted offers for a whole quarter).


![Left: daily mean score of a simulated history of 90 days; the gray area is the reference period, the markers show the alerts of two rules, and the red line the start of the drift. Right: expected precision from the scores alone, compared with the real precision in three situations.](figures/ch04-monitoring.png)

### Service level objectives and error budget

For alerts to mean anything, we decide beforehand what an **acceptable** service is. A **service level objective** (SLO) is a promise in numbers about an indicator, measured over a period: for example "99.5% of the requests succeed, measured over 30 days" or "the p95 latency stays below 100 ms". The gap between the promise and 100% is the **error budget**: what we allow ourselves to miss. For 99.5% availability over 30 days, the budget is
$$
(1 - 0.995) \times 30 \times 24 \times 60 \;=\; 216 \text{ minutes of downtime}.
$$
As long as the budget is not used up, we can deploy new versions without qualms; once it is, we freeze changes and repair. It is a way to put numbers on the tension between "move fast" and "break nothing", which exists in every team anyway.


A **useful** alert follows a few simple rules: it is **actionable** (a text says what to look at first: a *runbook*), **urgent** (if it can wait until Monday, it is a report, not an alert), **rare** (an alert that rings every day is background noise), and **addressed** to someone in particular. For a model, we usually distinguish **immediate** alerts (service down, inputs out of range, error rate), **daily** alerts (distribution of the scores, missing values) and a **periodic report** (performance measured on the labels that have arrived).

> 📒 **Practice.** The workbook has you set up the prediction log and the tracking with delayed labels (application 4.4), compute latency, throughput and error budget (exercise 4.4) and choose an alert rule by weighing false alarms against detection delay (exercise 4.5). Section 4.7 extends this section to **drift**: how to quantify it (PSI, Kolmogorov-Smirnov test), and what to do once it is confirmed.


## ➕ 4.4 Orchestration

*Supplementary section: it extends 4.1 (the pipeline as a graph), and the rest of the chapter does not depend on it.*

So far, each step has been launched by hand. In production, **the same steps run every day** (extract the customers of the day, validate, compute the features, score, publish), and someone has to take care of what can go wrong: a source that is unavailable, a step that fails, a missed day to catch up on. This function is called **orchestration**: a tool, the **orchestrator**, knows the graph of tasks, starts them at the planned time in the right order, retries them when they fail, keeps a trace of what happened and sends an alert if needed. The best known is **Apache Airflow**; there are others (Prefect, Dagster, managed services from cloud providers, see chapter 6), and the principle is the same.

> 💡 **Intuition.** An orchestrator **computes** nothing: it is a site foreman who knows in what order the trades must come in, who calls the electrician back if they did not show up, and who notes down what is done. The work itself (validation, training, scoring) stays in your Python, SQL or Spark functions.

### The concepts: task, graph, logical day

- a **task** is a unit of work that succeeds or fails ("validate the data of the day");
- a **task graph** (DAG) says which task depends on which other; two tasks with no dependency between them can run **in parallel**;
- a **run** is an instance of the graph for a given **logical day**: "the processing of March 12", launched perhaps on March 13. The distinction is essential: the graph receives **the date it must process**, not the date on which it happens to run;
- each task of a run has a **state**: scheduled, running, succeeded, failed, retried, or **skipped** (because a task it depends on failed).

The execution order follows from the graph: it is a **topological sort**, an order in which each task comes after all those it depends on. Python's standard library provides one (`graphlib`). Take the shop's daily scoring, with a quality alert task that depends on the validation, just like the computation of the features:

```python
from graphlib import TopologicalSorter
deps = {"validate": {"extract"}, "features": {"validate"}, "quality_alert": {"validate"},
        "score": {"features"}, "publish": {"score"}}
ts = TopologicalSorter(deps); ts.prepare()
while ts.is_active():
    ready = ts.get_ready(); print(sorted(ready)); ts.done(*ready)
```
<!--output-->
```text
['extract']
['validate']
['features', 'quality_alert']
['score']
['publish']
```

Each line is a **level**: the tasks of one level do not depend on one another and can run at the same time (here, the computation of the features and the quality alert). This is the parallelism that the orchestrator exploits, and it is also what makes **explicit dependencies** valuable: without them, we do not know what can safely be rerun.

### Retries, idempotence and backfill

Three properties separate a pipeline that "works" from a pipeline **that holds up in production**.

**Retries.** Many failures are **transient** (a dropped connection, a database that is overloaded for a moment): running the task again a few seconds later is enough. If each attempt fails independently with probability $q$, the probability that at least one of the $r+1$ attempts succeeds is
$$
1 - q^{\,r+1}.
$$
For $q = 0.1$ and two retries ($r = 2$), this gives $1 - 0.1^{3} = 0.999$: a frequent transient failure becomes almost invisible. We space the attempts further and further apart (**exponential backoff**: 30 s, 1 min, 2 min...) to let the system recover. But beware: a retry **only cures random failures**. A deterministic error (invalid data, a bug) fails on every attempt, and the retries merely delay the alert.

**Idempotence.** A task is **idempotent** if running it twice (or ten times) has the same effect as running it once. This is the condition for retries and backfills to be safe: if a task fails halfway and is then rerun, it must not leave the same rows twice. We almost always get this in one of three ways: **overwrite** the output of the day rather than add rows to it (one partition per day), do an **upsert** (insert or update according to a key), or write to a temporary file and then **rename** it in one go (an atomic operation).

**Backfill.** When we put a new pipeline into service, or correct an error, we have to **replay past days**. An orchestrator can launch the graph for each logical day of a range; this is where idempotence and the logical day described above pay off.

### A mini-orchestrator you can run

Airflow is not run in this book (see below), but **its principles fit in about thirty lines of Python**, and that is the best way to see them. The small orchestrator of `build/tools_ch04.py` (class `MiniOrchestrator`) does exactly what we have just described: it goes through the tasks in topological order, reruns those that fail (at most 2 times), marks as "skipped" any task with a dependency that failed, and keeps a **log** of every attempt. We declare the four tasks of the daily scoring: each one receives the **logical day** as its argument.


```python
orch = MiniOrchestrator(retries=2)

@orch.task("extract")
def extract(day):
    call_unstable_source(day)                      # fails twice on day 1 (simulated transient failure)
    write_raw(day)
@orch.task("validate", depends_on=["extract"])
def validate(day):
    assert read_raw(day)["promo_share"].between(0, 1).all(), "promo share outside [0, 1]"
@orch.task("score", depends_on=["validate"])
def score(day):
    write_scores(day)
@orch.task("publish", depends_on=["score"])
def publish(day):
    publish_partition(day)
```

Let us run the graph for the first six days. Day 1 suffers two transient failures; on day 3, the source sends a broken export (the promotion share as a percentage, as in 4.1).

```python
states = {day: orch.run(day) for day in range(6)}
log = pd.DataFrame(orch.log, columns=["day", "task", "attempt", "state"])
print(log[((log["day"] == 1) & (log["task"] == "extract")) | ((log["day"] == 3) & (log["task"] != "extract"))].to_string(index=False))
```
<!--output-->
```text
 day     task  attempt                    state
   1  extract        1 failed (ConnectionError)
   1  extract        2 failed (ConnectionError)
   1  extract        3                       ok
   3 validate        1  failed (AssertionError)
   3 validate        2  failed (AssertionError)
   3 validate        3  failed (AssertionError)
   3    score        0                  skipped
   3  publish        0                  skipped
```

On day 1, the extraction failed twice and then succeeded on the third attempt: **the retries absorbed the failure**. On day 3, the validation failed three times in a row (retries are no help against a deterministic error); the orchestrator then **skipped** the next two tasks rather than score wrong data. This is the behavior we want: a data test that fails **blocks** what follows (4.1). Here is an overview of the final state of each task, day by day:


```text
      extract validate    score  publish
day 0      ok       ok       ok       ok
day 1      ok       ok       ok       ok
day 2      ok       ok       ok       ok
day 3      ok   failed  skipped  skipped
day 4      ok       ok       ok       ok
day 5      ok       ok       ok       ok
```

Out of 24 tasks, 21 succeeded, 1 failed and 2 were skipped: the incident is **contained** within one day and leaves the others intact, since the days are independent.

### Correct and catch up: idempotence put to the test

The source is repaired; we still have to **replay day 3**, and to be on the safe side we even replay the whole period. The mini-orchestrator is unchanged: it is the property of the tasks (overwriting the partition of the day) that prevents duplicates. To convince ourselves, let us compare with a publication **by appending**, which is not idempotent:


After the correction, the published table contains 240 rows (6 days × 40 customers = 240, as expected); **replaying the six days** changes nothing (240 rows). By contrast, publishing day 0 alone twice by appending gives 80 rows for 40 customers: each retry would have **duplicated** the data. This is why we design tasks to be idempotent **before** handing them over to an orchestrator.


![Left: the graph of day 3, where the validation failed and the next two tasks are skipped. Right: the final state of each task for the first six days (the number of attempts is shown when it is greater than one), before the correction.](figures/ch04-orchestration.png)

### The real tools

In a real project, we do not write our own orchestrator; we declare the same graph in a tool. Here is the same scoring in **Airflow** and in **Prefect**, **not executed** (these libraries are not installed on the machine that produced this book): their interfaces evolve from one major version to the next, so **check the documentation** of the version you use.

```python
# Airflow: not executed (do not copy as is: the API varies with the version)
from airflow.decorators import dag, task
from datetime import datetime

@dag(schedule="@daily", start_date=datetime(2026, 1, 1), catchup=True,
     default_args={"retries": 2})
def daily_scoring():
    @task
    def extract(ds=None): ...          # ds: the logical day, supplied by Airflow
    @task
    def validate(ds=None): ...
    extract() >> validate()            # ">>": "validate depends on extract"

daily_scoring()
```

```python
# Prefect: not executed
from prefect import flow, task

@task(retries=2, retry_delay_seconds=30)
def extract(day): ...

@flow
def daily_scoring(day):
    extract(day)
```

Airflow's `catchup=True` parameter is the backfill: if the graph is activated with a start date in the past, it launches a run for **each missed day**. Another tool, **dbt**, orchestrates SQL transformations: each model is a query, and the dependencies are declared by the `ref` function; from them dbt deduces the graph, the order and the data tests (non-null column, unique values).

```sql
-- dbt model "daily_scores": not executed
select c.customer_id, s.proba, s.day
from {{ ref('valid_customers') }} c
join {{ ref('raw_scores') }} s using (customer_id)
```

> 🧭 **In practice.** We do not choose an orchestrator for its features but for **what we know how to operate**. For a single daily pipeline, a simple scheduled job (`cron`) with logs and an alert on the exit code is enough, and will be more reliable than a heavy system that is poorly administered. The orchestrator becomes useful when **dependencies** multiply, when we have to **backfill** days, or when several teams share data. And the orchestrator itself must be **monitored**: a scheduler that has stopped without anyone knowing produces the worst of incidents, the one where nothing runs and nothing raises an alert.

> 📒 **Practice.** The workbook has you orchestrate a training pipeline with retries and backfill (application 4.5) and make idempotent a task that duplicates its outputs (exercise 4.6).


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


The model reloaded through the alias returns **the same probabilities** as that of the run (maximum gap 0.0). And from any version in the registry, we can go back to the original run and then to the data (the hash `97dda0f4…` of the current champion): this is the **traceability** that 4.1 asked for. In case of a dispute ("why was this customer contacted in March?"), we know which version was "champion" that day, with which parameters, trained on which data.

> ⚠️ **Pitfall.** MLflow has had several systems for managing the life cycle of a model: the old "stages" (*Staging*, *Production*) are deprecated in favor of **aliases**, used here. Since the interfaces of these tools change fast, **check the documentation** of the installed version.

### Versioning data

Git versions code well, and large files badly (each version is stored in full, and repositories swell). For data, we use **content-addressed storage**: a file is stored under the name of its hash. Two identical files have the same name, so they are stored only once; two different versions have different names. In Git, we only version a small **pointer** (name of the file, hash, size); an up-to-date pointer is enough to find exactly the right version of the data. This is the principle of **DVC** (*data version control*), whose commands are the following (**not executed**: the tool is not installed here).

```bash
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


```text
  version                    file         hash    size
  current        customers_ml.csv 97dda0f4b5f2 1103295
corrected customers_corrected.csv cffd12d7f3bf 1103295
```

Three calls, but only **2 objects** in the store: saving the current version a second time added nothing (same hash, same object). The hash of the current version starts with `97dda0f4b5f2` and that of the corrected version with `cffd12d7f3bf`; restoring a pointer gives back a file with the same hash, and refuses an altered object. The data hash recorded in the MLflow runs above is precisely the beginning of this one: **the model registry and the data store agree with each other**.


![Left: the chain of traceability, from the alias "champion" to the version of the model, to the run that produced it, to the data and the code. Right: cross-validated AUC (used to choose) and test AUC (used to check) of the four runs; the two measures rank the runs in the same order; the test is a little higher, probably because cross-validation trains each model on only two thirds of the training set.](figures/ch04-tracking.png)

> 📒 **Practice.** The workbook has you track a small hyperparameter search with MLflow and promote a model through an alias (application 4.6), and see what the hash reveals when five values in the data change (exercise 4.7).


## ➕ 4.6 CI/CD, containers, Kubernetes and REST APIs

*Supplementary section: it extends 4.2 (deploying a service) and 4.1 (tests that block).*

Knowing how to train, test and serve a model is not enough: **every change** (a feature added, a library updated) must follow the same automatic path to production, without someone running by hand a list of commands and forgetting a step. This section brings together the four tools that make this path reliable: **delivery automation** (CI/CD), **containers** (Docker), **running them at scale** (Kubernetes) and the **way to expose** the service (REST API), with its security basics. The CI/CD, Docker, Kubernetes and Flask examples are given **not executed**; what can be executed here (quality gate, configuration, contract test of the API, authentication) is.

### Continuous integration and delivery (CI/CD)

- **continuous integration** (CI) runs the tests of 4.1 **automatically** at every change of the code: if one of them fails, the change is refused;
- **continuous delivery** (CD) prepares, for every approved change, a **deliverable package** (a container image, a model version) and deploys it, possibly after human approval; **continuous deployment** removes that approval.

The principle is that of a chain with **gates**: we only move forward once the previous gate has been passed. Here is a **GitHub Actions** file (an automation service attached to a Git repository) that runs the tests and builds the image every time code is pushed; it is **not executed** here, and the syntax of these files evolves: **check the documentation** of the service.

```yaml
name: integration
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.13"}
      - run: pip install -r requirements.txt
      - run: pytest tests/ -q                       # a failing test blocks the merge
      - run: docker build -t churn:${{ github.sha }} .
```

For an ML project, the most important gate is not a code test but a **model** test: a candidate is only published if it is good enough **and** no worse than the one in production (the non-regression of 4.1). This gate is written like any other function; the CI only has to call it, and to fail if it says no:

```python
def quality_gate(candidate, champion, batch, y, floor=0.85, tolerance=0.005):
    auc_c, auc_p = (roc_auc_score(y, m.predict_proba(batch)[:, 1]) for m in (candidate, champion))
    verdicts = {f"AUC ≥ {floor}": auc_c >= floor, f"no regression of more than {tolerance}": auc_c >= auc_p - tolerance}
    return all(verdicts.values()), auc_c, verdicts
```


Let us apply it to two candidates, against the version 1 logistic model, taken as the "champion":

```text
                candidate  test AUC  decision                               rule(s) broken
     boosting (version 2)     0.893 published                                            -
logistic on 300 customers     0.818   REFUSED AUC ≥ 0.85, no regression of more than 0.005
```

The boosting model (AUC 0.893) passes the gate; the model trained on only 300 customers (AUC 0.818) is **refused**, and the chain stops without human intervention, with a message that says which rule failed. In a real chain, this refusal becomes a nonzero exit code of the program, which the CI tool recognizes as a failure.

> ⚠️ **Pitfall.** The gate compares models on the test set. If we go through many candidates and keep only those that pass, the test set gets contaminated in the long run (Volume III): we renew it from time to time, and we set aside a set that is **never used to decide**.

### Containers with Docker

"It works on my machine." A **container** is the systematic answer to this sentence: a box that carries the program **and its environment** (Python version, libraries, files) and that runs in the same way on any machine with a container engine. We describe it in a file, the **Dockerfile**, which produces an **image** (the template of the box); each launch of the image is a **container**. Here is the Dockerfile of the service of 4.2 (**not executed**: Docker is not installed here):

```dockerfile
# base image, fixed version (never "latest")
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
# slow step: placed before the code so that it is cached
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY model/ model/
# do not run as administrator
RUN useradd --create-home service
USER service
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request as u; u.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "src.service:app", "--host", "0.0.0.0", "--port", "8000"]
```

A few rules follow directly from this file:

- **fixed versions everywhere**: the base image and the libraries (`requirements.txt` with exact versions, 4.1), otherwise the same build done two months later gives a different image;
- **the order of the instructions matters**: Docker caches each step; since the requirements are copied first and the code afterwards, a change in the code does not reinstall the libraries;
- **the model** is either copied into the image (simple, but the image has to be rebuilt for each new model), or **downloaded at startup** from the registry through its alias (4.5): the second choice lets us change models without rebuilding;
- **no secret in the image**: anyone who can read the image can read what it contains.

### Configuration through the environment

An image must be **the same** in testing and in production; what changes (address of the registry, alert threshold, access key) is supplied **from the outside**, through **environment variables**. This is one of the principles of the **twelve-factor app** method: the code contains no configuration, and a secret is never written in the repository. Loading the configuration is itself a function we can test:

```python
def load_config(env):
    return {"alias": env.get("MODEL_ALIAS", "champion"),                   # safe default value
            "threshold": float(env.get("ALERT_THRESHOLD", "0.30")),
            "registry": env["REGISTRY_URL"]}                              # no default: KeyError if missing
```


Without the address of the registry, the function **fails immediately and loudly** ("incomplete configuration: variable 'REGISTRY_URL' is missing") rather than start with an invented value; with a complete configuration, the values left out take their default (alias "champion") and those supplied are read as they are (threshold 0.25).

### Kubernetes: running many containers

One container is no longer enough when the service has to carry the load (several copies, Little's law of 4.2), survive failures (restart a container that goes down) and be updated without interruption. **Kubernetes** is the system that manages a fleet of containers: you **declare the desired state** ("three copies of this image, ready before they receive traffic"), and it acts constantly to bring the real state closer to it. Three objects are enough to understand it:

- a **pod**: one or more containers that run together (usually just one);
- a **Deployment**: the desired number of copies of a pod, and the way to replace them during an update (**rolling update**: a few pods at a time, without interruption);
- a **Service**: a stable address in front of these copies, which spreads the requests among those that are ready.

The manifest below (**not executed**) declares the scoring service: three copies, bounded resources, and two **probes** that query the `/health` route of 4.2. The **liveness** probe restarts a pod that is stuck; the **readiness** probe sends traffic only to pods whose model is loaded.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: churn}
spec:
  replicas: 3
  selector: {matchLabels: {app: churn}}
  template:
    metadata: {labels: {app: churn}}
    spec:
      containers:
        - name: service
          image: registry.example/churn:2.0.0
          resources: {requests: {cpu: "500m", memory: "512Mi"}, limits: {memory: "1Gi"}}
          livenessProbe: {httpGet: {path: /health, port: 8000}, initialDelaySeconds: 30}
          readinessProbe: {httpGet: {path: /health, port: 8000}}
          env: [{name: MODEL_ALIAS, value: champion}]
```

The number of copies follows from Little's law: at 200 requests per second of 50 ms each, there are on average 10 requests at once; if a pod handles 4 at a time, we need at least $\lceil 10/4 \rceil = 3$, and with a margin of 30% for peaks, $\lceil 13/4 \rceil = 4$.


Kubernetes can also **adjust the number of copies to the load** (autoscaling, see chapter 6) and apply the strategies of 4.2 (canary, rollback); but it is **considerably complex** to operate. For a scoring service with a few requests per second, a simple container on a managed service from a cloud provider is often the best choice. We only take on Kubernetes for the problems it solves (several services, variable load, a team that knows how to operate it).

### Designing the API: the REST principles

The interface between the model and those who use it is an **API** (*application programming interface*). The most common style for a web API is **REST**: we handle **resources**, designated by addresses (URLs), with a small number of standard **actions**, the HTTP methods, and we read the outcome in a **status code**.

| Method | Meaning | Example | Safe to repeat? |
|---|---|---|---|
| `GET` | read | `GET /health` | yes |
| `POST` | create / request a computation | `POST /predict` | not in general |
| `PUT` | replace | `PUT /models/churn/alias/champion` | yes |
| `DELETE` | delete | `DELETE /predictions/42` | yes |

| Code | Meaning | When |
|---|---|---|
| 200 | success | the prediction is returned |
| 400 / 422 | malformed / invalid request | unreadable JSON, a 17-year-old customer |
| 401 / 403 | not authenticated / not authorized | missing key / insufficient rights |
| 404 / 405 | unknown / method not allowed | nonexistent URL, `GET` on `/predict` |
| 429 | too many requests | quota exceeded |
| 500 / 503 | server error / unavailable | bug, model not loaded yet |

A few design rules save years of trouble: **nouns** (in the plural) rather than verbs in URLs, a **version number** in the address (`/v1/predict`) so that the API can evolve without breaking its users, **structured** and stable **responses** (always the same JSON schema), and **accurate status codes** (a validation error is not a code 200 with a message inside). The API describes its own **contract**: FastAPI automatically generates a description in the **OpenAPI** format, from which we get interactive documentation and tests. The contract is checked by a test, which we run on the service of 4.2:

```python
requests = [("GET", "/health", None, 200), ("POST", "/predict", customer, 200), ("POST", "/predict", {**customer, "age": 17}, 422),
            ("POST", "/predict", "not json", 422), ("GET", "/predict", None, 405), ("GET", "/nonexistent", None, 404)]
report = []
for method, url, body, expected in requests:
    r = api.request(method, url, json=body) if not isinstance(body, str) else api.request(method, url, content=body)
    report.append((method, url, expected, r.status_code, "yes" if r.status_code == expected else "NO"))
print(pd.DataFrame(report, columns=["method", "URL", "expected", "obtained", "as agreed"]).to_string(index=False))
```
<!--output-->
```text
method          URL  expected  obtained as agreed
   GET      /health       200       200       yes
  POST     /predict       200       200       yes
  POST     /predict       422       422       yes
  POST     /predict       422       422       yes
   GET     /predict       405       405       yes
   GET /nonexistent       404       404       yes
```


The six behaviors are as agreed, and the generated OpenAPI description contains exactly the expected routes: /health, /predict, /predict_batch. Writing this kind of test **before** deploying a new version guarantees that an internal change has not altered the contract that other programs rely on.

**Flask, the other common library.** Many existing ML services are written with Flask, which is older and more minimal: it does not validate the inputs (you have to do it by hand) and does not produce an OpenAPI description, but it is very widespread. The same service would be written like this (**not executed**, since Flask is not a dependency of this book):

```python
from flask import Flask, request, jsonify

app = Flask(__name__)
model = joblib.load(MODEL_PATH)

@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if data is None or not is_valid(data):              # you have to write the validation yourself
        return jsonify(error="invalid input"), 422
    p = model.predict_proba(pd.DataFrame([data])[COLUMNS])[0, 1]
    return jsonify(probability=float(p), version=VERSION)
```

### Security basics

A prediction service is an exposed program: it must be protected like any other service, and the model adds a few risks of its own. The basic measures, in order of importance:

| Risk | Measure |
|---|---|
| access by anyone | **authentication** (API key, token), encrypted traffic (HTTPS) |
| access to someone else's data | **authorization** (who may call what), least privilege |
| abuse, overload | **rate limiting** (code 429), timeouts |
| malicious or absurd inputs | **strict validation** (pydantic, 4.2), maximum request size |
| secrets in the code or the image | environment variables, **secret manager**, automatic scan of the repository |
| vulnerable libraries | regular updates, **image scanning** |
| leaks through the logs | do not log personal data that is not needed (4.3) |
| booby-trapped downloaded model | `pickle`/`joblib` only from a source you control (4.2) |
| model copied, or queried to infer the data | limit the number of requests, return only what is needed (no internal scores) |

Here is a minimal implementation of two of these measures, authentication and rate limiting: a small service where every call must present a key, and which limits each key to three calls. The key is written in clear here **for the sake of the example**; in production, it would be read from the environment or from a secret manager, as above.

```python
from fastapi import FastAPI, Header, HTTPException
protected, calls = FastAPI(), {}
KEYS = {"test-key"}                                          # example only: never a secret in the code

@protected.get("/score")
def score(x_api_key: str = Header(default="")):
    if x_api_key not in KEYS:
        raise HTTPException(401, "missing or invalid key")
    calls[x_api_key] = calls.get(x_api_key, 0) + 1
    if calls[x_api_key] > 3:
        raise HTTPException(429, "too many requests")
    return {"ok": True}
```


```text
         call  code
       no key   401
    wrong key   401
right key (1)   200
right key (2)   200
right key (3)   200
right key (4)   429
```

With no key or a wrong key, the service answers 401 without computing anything; with the right key, the first three calls go through, and **the fourth receives 429**. Note that the **refusal comes before any computation**: a service that checks after computing has already lost the resource we wanted to protect.


![Top: the delivery chain, with its gates (tests, model quality), each of which can stop the chain, and the rollback when the indicators degrade after deployment. Bottom: a Kubernetes Service that spreads the requests among several ready copies of the container.](figures/ch04-cicd.png)

> 🧭 **In practice.** We automate **in this order**: first the tests (4.1), then the reproducible build of the image, then the deployment, and only last the heavy orchestration. A chain that is simple but complete is better than a sophisticated platform that nobody knows how to repair.

> 📒 **Practice.** The workbook has you write a quality gate, test it on candidates and protect a service with a key (application 4.7), test the edge cases of an API (exercise 4.8) and limit the rate of requests per time window (exercise 4.9).


## ➕ 4.7 Model monitoring and drift detection

*Supplementary section: it extends 4.3 (monitoring) by quantifying drift and deciding what to do about it.*

A model is trained on the **past** and applied to the **future**; it only stays right as long as the future resembles the past. **Drift** is any change that breaks this resemblance. Section 4.3 showed that we detect it late through the labels, and earlier, but imperfectly, through the inputs and the scores. Here we will distinguish its forms, build two measuring tools (the PSI and the Kolmogorov-Smirnov test), simulate a month in production, and see what to conclude from it.

### Three forms of drift

A churn model learns, roughly speaking, a relationship between features $x$ (recency, satisfaction, number of orders...) and a label $y$ (churns or not). The whole dataset comes down to the joint distribution, which factors in two ways:
$$
P(x, y) \;=\; P(y \mid x)\, P(x) \;=\; P(x \mid y)\, P(y).
$$
The first factorization points to two places where the world can change, and the second to a third one.

| Form | What changes | Example in the shop | Visible without labels? | Effect on the model |
|---|---|---|---|---|
| **Feature drift** (*covariate shift*) | $P(x)$: the customers are no longer the same | arrival of customers attracted by promotions | **yes** (the inputs change) | often moderate, if $P(y \mid x)$ remains true; strong if we leave the region covered in training |
| **Label drift** (*label shift*) | $P(y)$: the churn rate changes | a competitor opens, churn goes from 14% to 20% | partly (the scores rise) | calibration distorted, ranking sometimes preserved |
| **Concept drift** | $P(y \mid x)$: **the relationship** changes | a retention campaign keeps the customers the model flags; a change of returns policy | **no** | the model becomes wrong, without the inputs moving |

The last one is the most dangerous and the most subtle: it happens in particular **when the model is used to act**. If the shop contacts the customers with a high score, and the contact works, these customers do not churn in the end: **the model has changed the world it predicts**, and the relationship that its training data described no longer exists. We simulate this below.

### Measuring a change in distribution: the PSI

The **population stability index** (PSI) compares the distribution of a feature in the reference population (the training one) with that of a recent period. We first cut the range of the feature into $k$ **bins** (usually the 10 deciles of the reference), so that each holds 10% of the reference. If $p_i$ is the share of the reference in bin $i$ and $q_i$ that of the recent period, the PSI is
$$
\text{PSI} \;=\; \sum_{i=1}^{k} (q_i - p_i)\,\ln\frac{q_i}{p_i}.
$$
This formula is not arbitrary: it is the sum of the two **Kullback-Leibler divergences**, one in each direction, because
$$
\underbrace{\sum_i q_i \ln\frac{q_i}{p_i}}_{\mathrm{KL}(q \,\|\, p)} + \underbrace{\sum_i p_i \ln\frac{p_i}{q_i}}_{\mathrm{KL}(p \,\|\, q)} \;=\; \sum_i (q_i - p_i)\ln\frac{q_i}{p_i}.
$$
The PSI is therefore **symmetric**, zero if the two distributions are identical and positive otherwise, and each term $(q_i - p_i)\ln(q_i/p_i)$ is itself nonnegative (the two factors have the same sign), which lets us see **which bin** contributes the most. An example by hand, with three bins: the reference has shares $(0.5,\ 0.3,\ 0.2)$ and the recent period $(0.3,\ 0.3,\ 0.4)$.


The three terms are $(0.3-0.5)\ln(0.3/0.5) = 0.1022$, $0$ (the middle bin has not moved) and $(0.4-0.2)\ln(0.4/0.2) = 0.1386$, for a PSI of **0.2408**. The usual conventions (inherited from credit scoring, and to be taken as **rules of thumb** rather than laws) read: PSI below 0.1: stable; between 0.1 and 0.25: moderate change, worth a look; above 0.25: major change. Two precautions: the PSI depends on the **binning** (10 bins or 20) and it is noisy on small samples; and a feature that changes a lot but **carries little weight** in the model matters less than an important feature that changes a little.

### Testing a change in distribution: Kolmogorov-Smirnov

The two-sample **Kolmogorov-Smirnov test** (Volume I) compares two **empirical cumulative distribution functions** $F_{\text{ref}}$ and $F_{\text{new}}$. Its statistic is the largest vertical gap between them:
$$
D = \sup_x \bigl| F_{\text{ref}}(x) - F_{\text{new}}(x) \bigr|.
$$
To compute it, it is enough to look at the gaps at the points of the pooled sample.

```python
def ks_stat(a, b):
    pooled = np.sort(np.concatenate([a, b]))
    Fa = np.searchsorted(np.sort(a), pooled, side="right") / len(a)
    Fb = np.searchsorted(np.sort(b), pooled, side="right") / len(b)
    return np.abs(Fa - Fb).max()
```


On two samples of 800 values, with expected values 0 and 0.3 (standard deviation 1), our function gives $D = 0.1612$, exactly the value returned by `scipy.stats.ks_2samp`; the distribution of $D$ under the hypothesis "same distributions" gives the p-value. The p-value says whether the gap is **statistically distinguishable from chance**, not whether it is **important**. The contrast is clear when the sample grows: a tiny shift (0.05 standard deviation) always ends up being "significant", while the PSI remains negligible:


```text
 size of each sample KS p-value    PSI
                 500       0.96 0.0277
                5000       0.12 0.0032
               50000      7e-06 0.0015
```

With 500 values per sample, the test sees nothing (p = 0.96); with 50,000, it rejects equality ($p \approx 7\times10^{-6}$) for a PSI of 0.0015, well below any threshold of concern. **So in production we look at the size of the change (PSI, difference in means), and we keep the test for small samples**, where it prevents us from reacting to noise.

### A simulated month in production

Let us go back to the version 2 model and simulate four weeks of 800 customers drawn from the production pool, in two scenarios, with a drift that grows stronger from one week to the next:

- **feature drift**: the population changes (more customers who are sensitive to promotions, fewer satisfied customers), the relationship between features and churn stays the same;
- **concept drift**: the population is identical, but a retention campaign keeps a growing share of the customers **the model flags** (score of at least 0.30): they do not churn in the end.

For each week, we measure the PSI of two features against the training data, the p-value of the KS test on the share of purchases on promotion, the precision expected without labels (4.3), and, once the labels have arrived, the real precision and the AUC.


**Feature** drift (the population changes):

```text
 week  PSI promo  PSI satisf. KS p (promo)  expected prec.  real prec.   AUC
    1      0.015        0.014        9e-02           0.618       0.655 0.876
    2      0.106        0.074        1e-12           0.609       0.553 0.859
    3      0.345        0.384        4e-45           0.635       0.571 0.869
    4      0.795        0.713       7e-103           0.637       0.552 0.857
```

**Concept** drift (the population is the same, the relationship changes):

```text
 week  PSI promo  PSI satisf. KS p (promo)  expected prec.  real prec.   AUC
    1      0.015        0.014        9e-02           0.618       0.655 0.876
    2      0.023        0.008        8e-01           0.655       0.467 0.847
    3      0.008        0.007        5e-01           0.647       0.269 0.808
    4      0.002        0.006        9e-01           0.633       0.100 0.776
```

The two scenarios tell **opposite stories**.

- When the **population changes**, the PSI of the promotion share climbs from 0.02 to 0.79 in four weeks: the alarm is unmistakable. But **the AUC hardly moves** (0.876, then 0.857): the model has learned a relationship that remains true, and it applies it to different customers. The drift is real but **without serious consequence**; there is no need to rush into retraining, the main thing is to keep watching.
- When the **concept changes**, the PSI stays below 0.03: **no alarm on the inputs**. The estimate without labels still announces a precision of about 63%, while the real precision of week 4 is 10% and the AUC falls from 0.876 to 0.776. This is the blind spot of input monitoring: **the most costly drift is precisely the one it does not see**.


![Left: PSI of the share of purchases on promotion over four weeks for the two scenarios, with the conventional thresholds of 0.1 and 0.25. Center: AUC measured once the labels have arrived. Right: distribution of this feature in training and in week 4 of the feature drift scenario.](figures/ch04-drift.png)

> 💡 **Intuition.** The inputs answer the question "**have the customers changed?**", the labels the question "**is the model wrong?**". The two questions are independent: the answers can be yes/no, no/yes, yes/yes or no/no. Hence the rule: we monitor **both**, and we only trigger a costly action on the second, or on the first **together with** a sign of impact (estimate without labels, important feature).

### What to do about a confirmed drift?

Observing the drift is only half of the work. Before retraining, we **diagnose**: is it an upstream **bug** (a unit that changed, as in 4.1)? In that case we fix the source; we do not retrain on wrong data. Is it a **real change**? Only then do we choose a retraining policy:

| Policy | Principle | Strengths | Limits |
|---|---|---|---|
| **Scheduled** | retrain every month / quarter | simple, predictable | wasteful if nothing has changed; too slow if there is a sudden break |
| **Triggered** | when the measured or estimated performance falls below a threshold, or a major PSI hits an important feature | reacts to what matters | needs good monitoring (4.3) and well-tuned thresholds |
| **Continuous** | the model is updated gradually with each new batch | adapts fast | risk of instability, harder to test |

A retrained model is still a **new model**: it goes back through the quality gate of 4.6 and through a gradual deployment (4.2). Let us test this on the concept drift scenario: the frozen model (trained on the original data) is compared with two versions retrained with the labels that **arrived in the meantime** (weeks 2 and 3), all evaluated on week 4, then on customers that none of them has ever seen.


```text
                          model  AUC week 4  AUC customers never seen
         frozen (original data)       0.776                     0.768
retrained: original + weeks 2-3       0.891                     0.782
      retrained: weeks 2-3 only       0.909                     0.745
```

At first sight, retraining brings the AUC back up from 0.776 to 0.891 (or 0.909 with the recent weeks alone). **This success is an illusion**, and once again it is data leakage: the four weeks are drawn from the same pool, and 389 of the 800 rows of week 4 concern customers who were **already there, with their labels, in weeks 2 and 3**. The retrained models have memorized them. The last column repeats the measurement on the 1,248 customers of the pool that they have never seen, put through the same campaign (average over 200 draws): the gain melts to almost nothing (from 0.768 to 0.782), and the model trained on the recent weeks alone, with 1,600 rows, does **no better** than the old one (0.745 here; when the experiment is repeated on 30 other draws, the two come out about level). In production, where the same customers come back from one week to the next, we therefore always evaluate a retrained model on customers it has not seen.

**There is a second reason to be wary.** The labels of these weeks are the ones that **the retention campaign has changed**: the customers the old model flagged were kept, and so labeled "did not churn". The new model learns to recognize this pattern: among the never-seen customers whom the old model flagged, the mean score goes from 59% to 52% with the original data plus the recent weeks, and to 23% with the recent weeks alone, below the 30% threshold that triggers the retention offer. The more weight the recent data carry, the more the model predicts **what happened after the campaign**, and not **who would be likely to leave without a campaign**. Used to target retention, it would stop pointing out the very customers we want to keep: this is a **feedback loop**.

> ⚠️ **Pitfall.** When the model triggers an action that changes the outcome, the labels collected afterwards no longer measure the original risk. The classic remedy is to **set aside at random a small control group** (5%, for example) that never receives the action, and to use only that group to measure the real performance and to retrain. This is the causal reasoning of Volume II, chapter 7: we are after the effect of the offer, and not just the prediction of the observed outcome.

> 🧭 **In practice.** Complete monitoring comes down to four elements: **tracking the inputs** (PSI on the important features, tuned thresholds), **tracking the scores** (distribution, estimate without labels), **tracking the labels** when they arrive (with a control group if the model acts), and a **written decision process** (who is alerted, who diagnoses, who decides to retrain, with which gates).

> 📒 **Practice.** The workbook has you simulate a month in production while measuring PSI, KS and AUC (application 4.8), compute a PSI by hand and show that it splits into two Kullback-Leibler divergences (exercise 4.10), and write a retraining policy with a control group (exercises 4.11 and 4.12).


## Chapter 4 summary

You can now:

- **make a model reproducible**: seeds, versions, data fingerprint, configuration, and a single **pipeline** that chains preparation and model;
- **test an ML system**: tests of data (schema, ranges), of behavior (determinism, no leakage) and of non-regression, which must **block** something when they fail;
- **recognize training-serving skew** and measure its effect: a unit error crashes nothing, it silently degrades the decision;
- **choose a serving mode** (batch, online, streaming, embedded), reason about **latency** (percentiles) and **throughput** (Little's law $L=\lambda W$), **serialize** (the danger of `pickle`, ONNX parity) and **expose** a model through a validated API;
- **introduce a version in stages** (shadow, canary, A/B test) with deterministic routing, **size** an A/B test and **roll back** through an alias;
- **monitor** four layers (system, data, scores, business), **log** the predictions, live with **late labels**, estimate performance **without labels** (and know when this estimate is blind) and **tune alerts** knowing the price of false alarms;
- (optionally) **orchestrate** a task graph with retries, **idempotence** and backfill, **track runs** and manage a **model registry**, **version data** by its fingerprint, **automate delivery** (CI/CD, containers, Kubernetes), design a secure **REST API**, and **measure drift** (PSI, Kolmogorov-Smirnov) while telling feature drift from concept drift.

The chapter put some numbers on ideas that often remain abstract:

| What we saw | Measured on churn |
|---|---|
| A unit defect in the input of the service | the AUC falls from 0.867 to 0.538 without any visible error |
| How many customers to tell two versions apart | about 5,800 customers per group for a gap of 7.9 points of precision |
| Estimate without labels, concept drift | 63% announced, 10% real |
| Feature drift, four weeks | PSI from 0.02 to 0.79, but AUC from 0.876 to 0.857 |
| Concept drift, four weeks | PSI always below 0.03, but AUC from 0.876 to 0.776 |

Four lessons go beyond this chapter. **An ML model fails silently**: it always answers, and serious errors come with neither exception nor alarm; this is why we test the inputs and monitor the outputs. **Everything that is learned or computed must go through a single path**: one pipeline for training and serving, one registry that links a version to its data and its code. **To introduce is to measure, and measuring takes time and volume**: a canary buys information at the price of some risk, and the real performance only arrives after the label delay. Finally, **the most costly drift is often the one we do not see in the inputs**, especially when the model is used to act and itself changes what it predicts: the only remedy is to **keep an independent measurement** (a control group).

> 🧭 **In practice: checklist before putting into production.**
> 1. The training can be redone identically (seeds, versions, hash of the data, 4.1).
> 2. Preparation and model are **a single object**, checked by a parity test (4.1).
> 3. The inputs of the service are **validated** (type and bounds, 4.2) and the contract of the API is tested (4.6).
> 4. The model is only loaded from a source we control (4.2); access is authenticated and rate-limited (4.6).
> 5. The deployment is **gradual** (shadow, canary) with a **rollback** through an alias (4.2, 4.5).
> 6. Each prediction is **logged** with the version of the model (4.3).
> 7. **Tuned** alerts exist on the inputs, the scores and the errors, with an owner and a runbook (4.3).
> 8. The real performance is measured **when the labels arrive**, with a **control group** if the model acts (4.3, 4.7).
> 9. A written **retraining policy** says when, with which data, and through which quality gate (4.6, 4.7).

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.9 (set of tests, scoring API, canary with rollback, log and late labels, orchestration with retries, MLflow tracking, quality gate, simulated month in production, and a **complete chain** from end to end) and exercises 4.1 to 4.12.

Chapter 5 goes upstream of all this: before the model, there is **the data**, and the quality of what it brings depends on **data engineering** (extraction, transformation, loading, quality tests). Chapter 6 places these building blocks within the services of a **cloud provider** (scaling, costs, security), and chapter 7 shows how to present a served model, like the one in this chapter, in an **application** that non-specialists can use.

