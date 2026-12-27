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

```python hide
mlflow.end_run() if mlflow.active_run() else None
shutil.rmtree(WORK, ignore_errors=True)
print("temporary folder deleted:", not os.path.exists(WORK))
```
<!--output-->
```text
temporary folder deleted: True
```
