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

```python hide
sub = Xte.iloc[:300]
t0 = time.perf_counter(); v1.predict_proba(sub); t_batch = time.perf_counter() - t0
t0 = time.perf_counter()
for i in range(len(sub)):
    v1.predict_proba(sub.iloc[[i]])
t_row = time.perf_counter() - t0
assert t_row > 10 * t_batch, "batch processing should be more than ten times faster per customer"
```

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

```python hide
onnx_model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)]); onnx_model.ir_version = 8
onnx.checker.check_model(onnx_model)
onnx_path = os.path.join(WORK, "churn_v1.onnx")
with open(onnx_path, "wb") as f:
    f.write(onnx_model.SerializeToString())
session = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
p_onnx = session.run(None, {"Z": Z.astype(np.float32)})[0][:, 0]
gap_onnx = float(np.abs(p_onnx - v1.predict_proba(Xte)[:, 1]).max())
m_o, e_o = f"{gap_onnx:.1e}".split("e"); NUM("gap_onnx_m", m_o); NUM("gap_onnx_e", int(e_o)); NUM("n_inputs_onnx", Z.shape[1]); NUM("size_onnx_kb", round(os.path.getsize(onnx_path) / 1024, 1))
assert gap_onnx < 1e-5
```
<!--output-->
```text
NUM gap_onnx_m 1.9
NUM gap_onnx_e -7
NUM n_inputs_onnx 49
NUM size_onnx_kb 0.3
```

The `onnxruntime` engine loads this 0.3 KB file **without scikit-learn** and returns the same probabilities to within $1.9\times10^{-7}$ on the 2,400 test customers (the computations are done in single precision, hence a gap of the order of $10^{-7}$ and not zero): the **parity** test seen in 4.1 also applies after a conversion. Two honest remarks. Here only the linear part is exported, and the preparation (imputation, scaling, encoding) still has to be done beforehand to produce the 49 columns of $Z$ (which reopens the door to the skew of 4.1). A dedicated converter (`skl2onnx`) exports the whole pipeline, at the price of limits on the transformations it accepts, **to be checked in its documentation** for each version.

### A prediction service with FastAPI

For online mode, the model is wrapped in a small **web service**. **FastAPI** is a Python library that exposes functions as HTTP *endpoints* and validates the inputs automatically with **pydantic**, which describes each expected field (type, bounds). The core of the service fits in about ten lines:

```python noexec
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

```python hide
p_offline = round(float(v2.predict_proba(Xte.iloc[[0]])[0, 1]), 4)
assert response.json()["probability"] == p_offline
batch = [row_json(Xte.iloc[i]) for i in range(50)]
batch_resp = api.post("/predict_batch", json=batch).json()["probabilities"]
gap_api = float(np.abs(np.array(batch_resp) - v2.predict_proba(Xte.iloc[:50])[:, 1]).max())
NUM("gap_api", round(gap_api, 4)); NUM("n_batch_api", len(batch_resp))
assert gap_api < 1e-4
```
<!--output-->
```text
NUM gap_api 0.0
NUM n_batch_api 50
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

```python hide
alias = {"champion": "1.0.0", "canary": "2.0.0"}
ids = np.arange(len(Xpool))
for share in (5, 10, 25):
    served = np.array([served_version(i, share, alias) for i in ids])
    NUM(f"canary_share_{share}", round(100 * (served == "2.0.0").mean(), 1))
stable = all(served_version(i, 10, alias) == served_version(i, 10, alias) for i in ids)
assert stable
served10 = np.array([served_version(i, 10, alias) for i in ids])
served25 = np.array([served_version(i, 25, alias) for i in ids])
NUM("nested", bool(np.all(served25[served10 == "2.0.0"] == "2.0.0")))
alias["canary"] = "1.0.0"                                                         # rollback: we change the alias, not the code
assert all(served_version(i, 10, alias) == "1.0.0" for i in ids)
```
<!--output-->
```text
NUM canary_share_5 5.2
NUM canary_share_10 10.4
NUM canary_share_25 25.5
NUM nested True
```

On the 2,400 customers of the production pool, stages announced at 5, 10 and 25% really send 5.2, 10.4 and 25.5% of the customers to version 2: hashing spreads them evenly, with no state to store. The groups are **nested** (all the customers of the 10% stage are still in the 25% stage), which avoids switching customers back and forth as we scale up.

**Rollback** is the indispensable counterpart. It is only possible if two conditions were met beforehand: the old versions of the model are **kept, immutable and identified** (version number, hash of the file), and the service selects the version through an **alias** ("champion", "canary") rather than a file name written in the code. Going back then amounts to changing one line of configuration (here `alias["canary"] = "1.0.0"`: the canary points to version 1 again, and no customer receives version 2 any more), without rebuilding anything. Section 4.5 shows a model registry that provides exactly this.

**How many customers does it take to decide?** Suppose the retention offer is sent to the 10% of customers with the highest scores, and that we compare the **precision** of this targeting (the share of targeted customers who really churn) for the two versions. On the pool, where we know all the labels, the scores give:

```python hide
s1, s2 = v1.predict_proba(Xpool)[:, 1], v2.predict_proba(Xpool)[:, 1]
ypool = d["ypool"]
target1, target2 = s1 >= np.quantile(s1, 0.9), s2 >= np.quantile(s2, 0.9)
p1, p2 = ypool[target1].mean(), ypool[target2].mean()
overlap = (target1 & target2).sum() / target1.sum()
NUM("gap_prec", round(100 * (p2 - p1), 1)); NUM("prec1", round(100 * p1, 1)); NUM("prec2", round(100 * p2, 1)); NUM("overlap", round(100 * overlap))
z_a, z_b = 1.96, 0.84
m_targeted = (z_a + z_b) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
n_formula = m_targeted / 0.10
NUM("m_targeted", round(m_targeted)); NUM("n_formula", round(n_formula, -2))

rng = np.random.default_rng(7)
def detects(n, rep=600):
    ok = 0
    for _ in range(rep):
        ia, ib = rng.integers(0, len(ypool), n), rng.integers(0, len(ypool), n)
        ya, yb = ypool[ia][target1[ia]], ypool[ib][target2[ib]]
        pa, pb = ya.mean(), yb.mean()
        pp = (ya.sum() + yb.sum()) / (len(ya) + len(yb))
        se = np.sqrt(pp * (1 - pp) * (1 / len(ya) + 1 / len(yb)))
        ok += (pb - pa) / se > 1.96
    return ok / rep
sizes = [500, 1000, 2000, 4000, 8000, 12000]
power = [detects(n) for n in sizes]
for n, pw in zip(sizes, power):
    NUM(f"power_{n}", round(100 * pw))
```
<!--output-->
```text
NUM gap_prec 7.9
NUM prec1 59.6
NUM prec2 67.5
NUM overlap 65
NUM m_targeted 576
NUM n_formula 5800.0
NUM power_500 18
NUM power_1000 23
NUM power_2000 36
NUM power_4000 61
NUM power_8000 94
NUM power_12000 98
```

Version 1 targets with a precision of 59.6% and version 2 with 67.5%: a real but **modest** advantage (7.9 points), all the more so as the two versions pick 65% of the same customers. To establish it with an 80% chance, we will need a large number of customers. The sample size formula for a test that compares two proportions (Volume I, chapter 3) is
$$
m \approx \frac{(z_{1-\alpha/2} + z_{1-\beta})^{2}\,\bigl[p_1(1-p_1) + p_2(1-p_2)\bigr]}{(p_2 - p_1)^{2}}
$$
with $z_{1-\alpha/2} = 1.96$ (5% level) and $z_{1-\beta} = 0.84$ (80% power), that is $m \approx 576$ **targeted** customers per group, and, since only 10% of customers are targeted, about **5,800 customers per group**. The simulation confirms it: when we draw groups of $n$ customers from the pool and test the difference, version 2 is recognized as better in 18% of the trials with 500 customers per group, 36% with 2,000, and 94% with 8,000.

```python hide
fig, (a, b) = plt.subplots(1, 2, figsize=(10.8, 4.0), gridspec_kw={"width_ratios": [1.15, 1]})
a.set_xlim(0, 10); a.set_ylim(0, 6); a.axis("off")
box(a, 1.0, 3.0, 1.5, 1.0, "Customer\nrequests", MUTED)
box(a, 3.6, 3.0, 1.6, 1.0, "Router\n(hash of\nthe ID)", BLUE)
box(a, 7.0, 4.8, 2.9, 1.0, "v1 \"champion\"\n(90% of traffic)", BLUE)
box(a, 7.0, 3.0, 2.9, 1.0, "v2 \"canary\"\n(10% of traffic)", ORANGE)
box(a, 7.0, 1.2, 2.9, 1.0, "v2 in shadow mode\n(copy, answer\nthrown away)", MUTED)
arrow(a, (1.8, 3.0), (2.75, 3.0)); arrow(a, (4.4, 3.2), (5.5, 4.7)); arrow(a, (4.4, 3.0), (5.5, 3.0)); arrow(a, (4.4, 2.8), (5.5, 1.3), MUTED, ls="--")
a.text(5.0, 5.75, "Three ways to introduce a new version", ha="center", fontsize=10.5, color=INK)
b.plot(sizes, [100 * x for x in power], "o-", color=ORANGE, lw=2)
b.axhline(80, color=MUTED, ls="--", lw=1); b.axvline(n_formula, color=BLUE, ls=":", lw=1.5)
b.text(n_formula * 1.04, 12, "formula", color=BLUE, fontsize=9, rotation=90)
b.set_xlabel("customers per group (n)"); b.set_ylabel("probability of concluding (%)"); b.set_ylim(0, 105)
b.set_title("Power of the A/B test (simulation)", fontsize=10.5)
fig.tight_layout(); style.save(fig, "ch04-deployment.png")
```
<!--output-->
```text
figure: ch04-deployment.png
```

![Left: a router sends a small share of the traffic to the new version (canary) and a copy to the shadow version. Right: probability of concluding that one version is better, by number of customers per group; the dashed line marks 80% and the blue line the size given by the formula.](figures/ch04-deployment.png)

> 💡 **Intuition.** Gradual deployment **buys information**: a 10% canary for one week measures the same effect as a full deployment, at one tenth of the risk. But information has a price in **time**: as long as the labels (here churn at 90 days) have not arrived, we can only judge on indirect indicators (latency, error rate, distribution of the scores, agreement with version 1). **Shadow mode** gives these indicators without risk; the canary adds the risk, but also measures the effect of the decision.

> ⚠️ **Pitfall.** In an A/B test of a model that triggers an action (a reminder, a discount), the metric is not the precision of the prediction but **the effect of the action on customers** (the retention obtained). A model that is very good at pointing out the customers who will leave is not necessarily the one that points out those whom an offer can keep: this is the distinction between prediction and causal effect, at the heart of Volume II, chapter 7.

> 📒 **Practice.** The workbook has you build and test the scoring API (application 4.2), convert a model to ONNX and check parity (exercise 4.3), and simulate a canary deployment with rollback (application 4.3).
