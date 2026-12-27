## ➕ 4.6 CI/CD, containers, Kubernetes and REST APIs

*Supplementary section: it extends 4.2 (deploying a service) and 4.1 (tests that block).*

Knowing how to train, test and serve a model is not enough: **every change** (a feature added, a library updated) must follow the same automatic path to production, without someone running by hand a list of commands and forgetting a step. This section brings together the four tools that make this path reliable: **delivery automation** (CI/CD), **containers** (Docker), **running them at scale** (Kubernetes) and the **way to expose** the service (REST API), with its security basics. The CI/CD, Docker, Kubernetes and Flask examples are given **not executed**; what can be executed here (quality gate, configuration, contract test of the API, authentication) is.

### Continuous integration and delivery (CI/CD)

- **continuous integration** (CI) runs the tests of 4.1 **automatically** at every change of the code: if one of them fails, the change is refused;
- **continuous delivery** (CD) prepares, for every approved change, a **deliverable package** (a container image, a model version) and deploys it, possibly after human approval; **continuous deployment** removes that approval.

The principle is that of a chain with **gates**: we only move forward once the previous gate has been passed. Here is a **GitHub Actions** file (an automation service attached to a Git repository) that runs the tests and builds the image every time code is pushed; it is **not executed** here, and the syntax of these files evolves: **check the documentation** of the service.

```yaml noexec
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

```python hide
small = dict(d, Xtr=d["Xtr"].iloc[:300], ytr=d["ytr"].iloc[:300])
weak_candidate = model_v1(small)                                    # trained on 300 customers only
rows = []
for name, cand in [("boosting (version 2)", v2), ("logistic on 300 customers", weak_candidate)]:
    ok, auc, verdicts = quality_gate(cand, v1, Xte, yte)
    rows.append((name, round(auc, 3), "published" if ok else "REFUSED", ", ".join(k for k, v in verdicts.items() if not v) or "-"))
    NUM(f"gate_auc{len(rows) - 1}", round(auc, 3))
assert rows[0][2] == "published" and rows[1][2] == "REFUSED"
tab_gate = pd.DataFrame(rows, columns=["candidate", "test AUC", "decision", "rule(s) broken"])
```
<!--output-->
```text
NUM gate_auc0 0.893
NUM gate_auc1 0.818
```

Let us apply it to two candidates, against the version 1 logistic model, taken as the "champion":

```python hide-code
print(tab_gate.to_string(index=False))
```
<!--output-->
```text
                candidate  test AUC  decision                               rule(s) broken
     boosting (version 2)     0.893 published                                            -
logistic on 300 customers     0.818   REFUSED AUC ≥ 0.85, no regression of more than 0.005
```

The boosting model (AUC 0.893) passes the gate; the model trained on only 300 customers (AUC 0.818) is **refused**, and the chain stops without human intervention, with a message that says which rule failed. In a real chain, this refusal becomes a nonzero exit code of the program, which the CI tool recognizes as a failure.

> ⚠️ **Pitfall.** The gate compares models on the test set. If we go through many candidates and keep only those that pass, the test set gets contaminated in the long run (Volume III): we renew it from time to time, and we set aside a set that is **never used to decide**.

### Containers with Docker

"It works on my machine." A **container** is the systematic answer to this sentence: a box that carries the program **and its environment** (Python version, libraries, files) and that runs in the same way on any machine with a container engine. We describe it in a file, the **Dockerfile**, which produces an **image** (the template of the box); each launch of the image is a **container**. Here is the Dockerfile of the service of 4.2 (**not executed**: Docker is not installed here):

```dockerfile noexec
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

```python hide
try:
    load_config({"MODEL_ALIAS": "challenger"})
    msg_missing = "no error"
except KeyError as e:
    msg_missing = f"incomplete configuration: variable {e} is missing"
cfg = load_config({"REGISTRY_URL": "sqlite:///example", "ALERT_THRESHOLD": "0.25"})
NUM("msg_missing", msg_missing); NUM("cfg_alias", cfg["alias"]); NUM("cfg_threshold", cfg["threshold"])
assert msg_missing.startswith("incomplete configuration") and cfg["alias"] == "champion"
```
<!--output-->
```text
NUM msg_missing incomplete configuration: variable 'REGISTRY_URL' is missing
NUM cfg_alias champion
NUM cfg_threshold 0.25
```

Without the address of the registry, the function **fails immediately and loudly** ("incomplete configuration: variable 'REGISTRY_URL' is missing") rather than start with an invented value; with a complete configuration, the values left out take their default (alias "champion") and those supplied are read as they are (threshold 0.25).

### Kubernetes: running many containers

One container is no longer enough when the service has to carry the load (several copies, Little's law of 4.2), survive failures (restart a container that goes down) and be updated without interruption. **Kubernetes** is the system that manages a fleet of containers: you **declare the desired state** ("three copies of this image, ready before they receive traffic"), and it acts constantly to bring the real state closer to it. Three objects are enough to understand it:

- a **pod**: one or more containers that run together (usually just one);
- a **Deployment**: the desired number of copies of a pod, and the way to replace them during an update (**rolling update**: a few pods at a time, without interruption);
- a **Service**: a stable address in front of these copies, which spreads the requests among those that are ready.

The manifest below (**not executed**) declares the scoring service: three copies, bounded resources, and two **probes** that query the `/health` route of 4.2. The **liveness** probe restarts a pod that is stuck; the **readiness** probe sends traffic only to pods whose model is loaded.

```yaml noexec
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

```python hide
L = 200 * 0.05
pods_min = math.ceil(L / 4); pods_margin = math.ceil(1.3 * L / 4)
NUM("L_concurrent", int(L)); NUM("pods_min", pods_min); NUM("pods_margin", pods_margin)
assert (pods_min, pods_margin) == (3, 4)
```
<!--output-->
```text
NUM L_concurrent 10
NUM pods_min 3
NUM pods_margin 4
```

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

```python hide
assert all(l[-1] == "yes" for l in report)
paths = sorted(api.get("/openapi.json").json()["paths"])
NUM("api_paths", ", ".join(paths))
```
<!--output-->
```text
NUM api_paths /health, /predict, /predict_batch
```

The six behaviors are as agreed, and the generated OpenAPI description contains exactly the expected routes: /health, /predict, /predict_batch. Writing this kind of test **before** deploying a new version guarantees that an internal change has not altered the contract that other programs rely on.

**Flask, the other common library.** Many existing ML services are written with Flask, which is older and more minimal: it does not validate the inputs (you have to do it by hand) and does not produce an OpenAPI description, but it is very widespread. The same service would be written like this (**not executed**, since Flask is not a dependency of this book):

```python noexec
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

```python hide
cp = TestClient(protected)
codes = [cp.get("/score").status_code, cp.get("/score", headers={"x-api-key": "wrong"}).status_code]
codes += [cp.get("/score", headers={"x-api-key": "test-key"}).status_code for _ in range(4)]
NUM("security_codes", " ".join(map(str, codes)))
assert codes == [401, 401, 200, 200, 200, 429]
tab_sec = pd.DataFrame({"call": ["no key", "wrong key", "right key (1)", "right key (2)", "right key (3)", "right key (4)"], "code": codes})
```
<!--output-->
```text
NUM security_codes 401 401 200 200 200 429
```

```python hide-code
print(tab_sec.to_string(index=False))
```
<!--output-->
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

```python hide
fig, ax = plt.subplots(figsize=(11, 5.0)); ax.set_xlim(0, 11); ax.set_ylim(-0.5, 4.6); ax.axis("off")
stages = [("Commit\n(code, config)", MUTED), ("CI:\ncode and\ndata tests", RED), ("Build:\nDocker image", BLUE), ("Gate:\nmodel good\nenough?", RED), ("Canary\ndeployment\n10%", ORANGE), ("Production\n100%", AQUA)]
xs = np.linspace(1.0, 10.0, len(stages))
for (t, c), x in zip(stages, xs):
    box(ax, x, 3.5, 1.45, 1.05, t, c, size=8.5)
for x1, x2 in zip(xs[:-1], xs[1:]):
    arrow(ax, (x1 + 0.74, 3.5), (x2 - 0.74, 3.5))
arrow(ax, (xs[-2], 2.93), (xs[2], 2.93), RED, rad=-0.35, ls=":")
ax.text(5.5, 1.85, "degraded indicators: rollback (alias)", ha="center", fontsize=8.5, color=RED)
ax.text(5.5, 4.4, "Each gate can stop the chain", ha="center", fontsize=10.5, color=INK)
box(ax, 2.4, 0.65, 2.6, 0.7, "Service  (stable address)", AQUA, size=8.5, filled=True)
for k, y in enumerate((1.4, 0.65, -0.1)):
    box(ax, 6.2, y, 1.6, 0.52, f"pod {k + 1}  (ready)", BLUE, size=8.5)
    arrow(ax, (3.7, 0.65), (5.4, y), AQUA)
ax.text(8.2, 0.65, "requests are spread\namong the pods that are ready", fontsize=8.5, color=INK2, va="center")
style.save(fig, "ch04-cicd.png")
```
<!--output-->
```text
figure: ch04-cicd.png
```

![Top: the delivery chain, with its gates (tests, model quality), each of which can stop the chain, and the rollback when the indicators degrade after deployment. Bottom: a Kubernetes Service that spreads the requests among several ready copies of the container.](figures/ch04-cicd.png)

> 🧭 **In practice.** We automate **in this order**: first the tests (4.1), then the reproducible build of the image, then the deployment, and only last the heavy orchestration. A chain that is simple but complete is better than a sophisticated platform that nobody knows how to repair.

> 📒 **Practice.** The workbook has you write a quality gate, test it on candidates and protect a service with a key (application 4.7), test the edge cases of an API (exercise 4.8) and limit the rate of requests per time window (exercise 4.9).
