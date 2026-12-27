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

```python hide
rng = np.random.default_rng(0)
lat = rng.lognormal(mean=np.log(40), sigma=0.6, size=20000)                # milliseconds, heavy tail
NUM("lat_mean", round(lat.mean())); NUM("lat_p50", round(np.median(lat))); NUM("lat_p95", round(np.percentile(lat, 95))); NUM("lat_p99", round(np.percentile(lat, 99)))
tab_lat = pd.DataFrame({"indicator": ["mean", "median (p50)", "p95", "p99"],
                        "latency (ms)": [lat.mean(), np.median(lat), np.percentile(lat, 95), np.percentile(lat, 99)]}).round(0).astype({"latency (ms)": int})
```
<!--output-->
```text
NUM lat_mean 48
NUM lat_p50 40
NUM lat_p95 107
NUM lat_p99 160
```

```python hide-code
print(tab_lat.to_string(index=False))
```
<!--output-->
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

```python hide
log_file = os.path.join(WORK, "log.jsonl")
sp = v2.predict_proba(Xpool)[:, 1]
for i in range(len(Xpool)):
    log_prediction(log_file, i, i // 40, row_json(Xpool.iloc[i]), float(sp[i]), "2.0.0")
log = pd.read_json(log_file, lines=True)
NUM("n_log", len(log)); NUM("n_days", log["day"].nunique())
```
<!--output-->
```text
NUM n_log 2400
NUM n_days 60
```

### Labels arrive late

The log contains 2,400 predictions over 60 days. To know whether they were **right**, we need the label: here, churn within the 90 days that follow the prediction. So a prediction made on day $t$ can only be judged from day $t + 90$ on. The performance of a model in production is thus **always one quarter late**, and during that time the model can degrade without anyone knowing.

Let us see what we know on three observation dates: on day 100 (the predictions of days 0 to 10 have matured), on day 120 (those of the first month), and on day 150 (all of them). We match the log with the labels available and compute the AUC with a confidence interval obtained by resampling (*bootstrap*, Volume I):

```python hide
labels = pd.Series(d["ypool"], name="churned")                              # the label is only known 90 days later
rng = np.random.default_rng(1)
rows = []
for obs in (100, 120, 150):
    mature = log[log["day"] + 90 <= obs]
    y_m, p_m = labels.loc[mature["id"]].to_numpy(), mature["proba"].to_numpy()
    auc = roc_auc_score(y_m, p_m)
    bs = []
    for _ in range(300):
        k = rng.integers(0, len(y_m), len(y_m))
        bs.append(roc_auc_score(y_m[k], p_m[k]))
    lo, hi = np.percentile(bs, [2.5, 97.5])
    rows.append((obs, len(mature), auc, lo, hi))
    NUM(f"lab_n_{obs}", len(mature)); NUM(f"lab_auc_{obs}", round(auc, 3)); NUM(f"lab_width_{obs}", round(hi - lo, 3))
tab_lab = pd.DataFrame(rows, columns=["observation day", "labeled predictions", "AUC", "lower bound", "upper bound"]).round(3)
```
<!--output-->
```text
NUM lab_n_100 440
NUM lab_auc_100 0.884
NUM lab_width_100 0.092
NUM lab_n_120 1240
NUM lab_auc_120 0.874
NUM lab_width_120 0.052
NUM lab_n_150 2400
NUM lab_auc_150 0.888
NUM lab_width_150 0.036
```

```python hide-code
print(tab_lab.to_string(index=False))
```
<!--output-->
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

```python hide
cases = {}
cases["test set\n(nothing changes)"] = (v2.predict_proba(Xte)[:, 1], yte)
Xw, yw = week(d, v2, 4, "covariate"); cases["input drift\n(week 4)"] = (v2.predict_proba(Xw)[:, 1], yw)
Xw, yw = week(d, v2, 4, "concept");   cases["concept drift\n(week 4)"] = (v2.predict_proba(Xw)[:, 1], yw)
cbpe = {}
for name, (p, y) in cases.items():
    cbpe[name] = (expected_precision(p), y[p >= 0.30].mean())
for k, (name, (expd, real)) in enumerate(cbpe.items()):
    NUM(f"cbpe_exp{k}", round(100 * expd)); NUM(f"cbpe_real{k}", round(100 * real))
n1 = int((cases[list(cases)[1]][0] >= 0.30).sum()); r1 = cbpe[list(cases)[1]][1]
NUM("n_flag1", n1); NUM("se_flag1", round(100 * np.sqrt(r1 * (1 - r1) / n1)))
tab_cbpe = pd.DataFrame({"situation": [n.replace("\n", " ") for n in cbpe], "expected precision (scores)": [a for a, _ in cbpe.values()],
                    "real precision (labels)": [r for _, r in cbpe.values()]}).round(3)
```
<!--output-->
```text
NUM cbpe_exp0 60
NUM cbpe_real0 61
NUM cbpe_exp1 64
NUM cbpe_real1 55
NUM cbpe_exp2 63
NUM cbpe_real2 10
NUM n_flag1 210
NUM se_flag1 3
```

```python hide-code
print(tab_cbpe.to_string(index=False))
```
<!--output-->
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

```python hide
p_alarm = 1 - 0.95 ** 60
NUM("p_alarm", round(p_alarm, 3))
s2all = v2.predict_proba(Xpool)[:, 1]
def zs(s):
    s = s.fillna(s.median()); return ((s - s.mean()) / s.std()).to_numpy()
zz = zs(Xpool["promo_share"]) - zs(Xpool["average_satisfaction"])
w_drift = np.exp(0.15 * zz); w_drift /= w_drift.sum()
def history(seed):
    rng = np.random.default_rng(seed)
    m = np.empty(90)
    for t in range(90):
        idx = rng.choice(len(Xpool), 200, p=None if t < 60 else w_drift)
        m[t] = s2all[idx].mean()
    ref = m[:30]
    return m, (m - ref.mean()) / ref.std(ddof=1)
RULES = ["2σ", "3σ", "2σ two days in a row"]
false = {r: [] for r in RULES}; delay = {r: [] for r in RULES}
for h in range(300):
    m, z = history(5000 + h)
    for r in RULES:
        a = alert(z, r)
        false[r].append(a[30:60].sum())
        pos = np.flatnonzero(a[60:])
        delay[r].append(pos[0] + 1 if len(pos) else np.nan)
rows = []
for k, r in enumerate(RULES):
    det = 100 * np.mean(~np.isnan(delay[r])); dl = np.nanmedian(delay[r])
    rows.append((r, np.mean(false[r]), det, dl))
    NUM(f"false_{k}", round(np.mean(false[r]), 1)); NUM(f"det_{k}", round(det)); NUM(f"delay_{k}", round(dl))
tab_rules = pd.DataFrame(rows, columns=["rule", "false alarms (30 quiet days)", "drift detected (%)", "median delay (days)"]).round(1)
```
<!--output-->
```text
NUM p_alarm 0.954
NUM false_0 1.8
NUM det_0 98
NUM delay_0 4
NUM false_1 0.2
NUM det_1 64
NUM delay_1 9
NUM false_2 0.1
NUM det_2 59
NUM delay_2 12
```

```python hide-code
print(tab_rules.to_string(index=False))
```
<!--output-->
```text
                rule  false alarms (30 quiet days)  drift detected (%)  median delay (days)
                  2σ                           1.8                98.3                  4.0
                  3σ                           0.2                63.7                  9.0
2σ two days in a row                           0.1                59.0                 12.0
```

Over the 30 quiet days that follow the reference, the rule at 2 standard deviations gives 1.8 false alarms on average, the one at 3 standard deviations 0.2, and the "two days in a row" rule 0.1. After the drift begins (a moderate one: the mean score moves by about one daily standard deviation), these three rules detect it within 30 days in 98%, 64% and 59% of the histories, with a median delay of 4, 9 and 12 days. (Part of the 98% is luck: a rule that goes off 1.8 times in 30 quiet days also goes off by chance during a drift.) **No rule wins everywhere**: a stricter threshold reduces false alarms but delays or misses the detection. The setting is chosen knowing the **cost of each error** (a false alarm costs half an hour of analysis; an unseen drift costs badly targeted offers for a whole quarter).

```python hide
m, z = history(5000 + 3)
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.0), gridspec_kw={"width_ratios": [1.5, 1]})
days = np.arange(1, 91); mu_r, sd_r = m[:30].mean(), m[:30].std(ddof=1)
a.axvspan(1, 30, color="#eeeeee"); a.axvline(60.5, color=RED, ls=":", lw=1.5); a.text(61.5, m.min(), "start of the drift", color=RED, fontsize=8.5, va="bottom")
a.fill_between(days, mu_r - 2 * sd_r, mu_r + 2 * sd_r, color=BLUE, alpha=0.12, label="reference ± 2σ")
a.plot(days, m, "-", color=INK2, lw=1.0)
al = alert(z, "2σ")
a.plot(days[al], m[al], "o", color=ORANGE, ms=5, label="\"2σ\" alert")
al2 = alert(z, "2σ two days in a row")
a.plot(days[al2], m[al2], "s", mfc="none", mec=VIOLET, ms=9, label="\"two days in a row\" alert")
a.set_xlabel("day"); a.set_ylabel("mean score of the day"); a.legend(fontsize=8, loc="upper left"); a.set_title("One simulated history: reference period in gray", fontsize=10)
names = ["test set", "input\ndrift", "concept\ndrift"]; x = np.arange(3)
b.bar(x - 0.18, [100 * v[0] for v in cbpe.values()], 0.36, color=BLUE, label="expected (scores)")
b.bar(x + 0.18, [100 * v[1] for v in cbpe.values()], 0.36, color=ORANGE, label="real (labels)")
b.set_xticks(x); b.set_xticklabels(names, fontsize=9); b.set_ylabel("precision among flagged customers (%)"); b.set_ylim(0, 80); b.legend(fontsize=8, loc="upper right", ncol=1); b.set_title("Estimating without labels", fontsize=10)
fig.tight_layout(); style.save(fig, "ch04-monitoring.png")
```
<!--output-->
```text
figure: ch04-monitoring.png
```

![Left: daily mean score of a simulated history of 90 days; the gray area is the reference period, the markers show the alerts of two rules, and the red line the start of the drift. Right: expected precision from the scores alone, compared with the real precision in three situations.](figures/ch04-monitoring.png)

### Service level objectives and error budget

For alerts to mean anything, we decide beforehand what an **acceptable** service is. A **service level objective** (SLO) is a promise in numbers about an indicator, measured over a period: for example "99.5% of the requests succeed, measured over 30 days" or "the p95 latency stays below 100 ms". The gap between the promise and 100% is the **error budget**: what we allow ourselves to miss. For 99.5% availability over 30 days, the budget is
$$
(1 - 0.995) \times 30 \times 24 \times 60 \;=\; 216 \text{ minutes of downtime}.
$$
As long as the budget is not used up, we can deploy new versions without qualms; once it is, we freeze changes and repair. It is a way to put numbers on the tension between "move fast" and "break nothing", which exists in every team anyway.

```python hide
budget_min = (1 - 0.995) * 30 * 24 * 60
assert abs(budget_min - 216) < 1e-9
NUM("budget_min", budget_min)
```
<!--output-->
```text
NUM budget_min 216.0000000000002
```

A **useful** alert follows a few simple rules: it is **actionable** (a text says what to look at first: a *runbook*), **urgent** (if it can wait until Monday, it is a report, not an alert), **rare** (an alert that rings every day is background noise), and **addressed** to someone in particular. For a model, we usually distinguish **immediate** alerts (service down, inputs out of range, error rate), **daily** alerts (distribution of the scores, missing values) and a **periodic report** (performance measured on the labels that have arrived).

> 📒 **Practice.** The workbook has you set up the prediction log and the tracking with delayed labels (application 4.4), compute latency, throughput and error budget (exercise 4.4) and choose an alert rule by weighing false alarms against detection delay (exercise 4.5). Section 4.7 extends this section to **drift**: how to quantify it (PSI, Kolmogorov-Smirnov test), and what to do once it is confirmed.
