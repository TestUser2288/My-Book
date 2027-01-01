## 5.4 ➕ Going further: questionnaires, sampling designs, and survey biases

> 🧭 **Optional section.** It takes section 5.3 further: how to word the questions, how to choose the people to interview and how many, and which biases lie in wait for a survey. It contains simulations; their truth is known because we programmed it.

### 5.4.1 Asking a question well

A badly asked question produces an answer that cannot be interpreted, even with ten thousand respondents. The flaws always belong to a few families.

| Flaw | Poor wording | Better wording |
|---|---|---|
| **Leading question** | "Like many of our customers, you find our delivery fast, don't you?" | "How would you rate the speed of delivery?" (from "very slow" to "very fast") |
| **Double-barreled question** | "Is the staff friendly and competent?" | two separate questions: friendliness, competence |
| **Vague word** | "Do you often buy from us?" | "How many orders have you placed in the last 12 months?" |
| **Unbalanced scale** | "excellent, very good, good, fairly good, poor" (four favorable options for one unfavorable) | "very dissatisfied, dissatisfied, neither, satisfied, very satisfied" |
| **Impossible answer** | a question about in-store advice put to a website customer | a filter question, or a "not applicable" option |
| **Period too long** | "How much have you spent with us over the last three years?" | "How much did you spend last month?" (or, better, read the purchase history) |
| **Sensitive topic** | "Have you ever returned an item claiming that it was defective?" | indirect wording, or business data instead |

The **order** of the questions matters too: a general question asked **after** a series of detailed questions is influenced by them ("Overall, are you satisfied?" right after three questions about delivery pulls the answer toward satisfaction with delivery). So you ask the most general question first, then the specific ones, and you put personal questions at the end.

The surest way to know whether a wording changes the answers is to **test it**, with a **split-ballot** experiment: draw half of the respondents at random to receive wording A, give wording B to the other half, and compare. Let us simulate an experiment in which the leading wording raises the mean rating by 0.25 point (which is what we program, and what the analyst does not know).

```python
rng = np.random.default_rng(3)
def rating(n, effect):                               # 1-5 scale, mean 3.5 + effect of the wording
    return np.clip(np.round(rng.normal(3.5 + effect, 1.0, n)), 1, 5)
a_, b_ = rating(400, 0.0), rating(400, 0.25)
diff = b_.mean() - a_.mean(); se = np.sqrt(a_.var(ddof=1) / 400 + b_.var(ddof=1) / 400)
print(f"difference B - A: {diff:.2f} point, 95% interval: [{diff - 1.96 * se:.2f}, {diff + 1.96 * se:.2f}]")
```
<!--output-->
```text
difference B - A: 0.27 point, 95% interval: [0.14, 0.41]
```

With 400 respondents per version, the observed difference is 0.27 point, and the confidence interval, from 0.14 to 0.41, excludes zero: the effect is detected. But power depends on the sample size. If we repeat the experiment a thousand times, we detect an effect of 0.25 point in **91%** of cases with 400 respondents per version, and in only **40%** with 100. A small pilot test will therefore miss a slightly leading wording more than half the time: observing no difference does not prove that there is no effect.

### 5.4.2 Sampling designs: whom to interview?

When you cannot (or do not want to) interview everyone, you **draw a sample**. The way you draw it, or **sampling design**, determines both the **precision** of the estimate and its possible bias. There are four main kinds.

- **Simple random sampling**: you draw at random from the list; all samples of the same size have the same chance of being drawn, and so does each person. This is the benchmark.
- **Stratified** sampling: you first divide the population into **strata** (for example, by the previous year's purchases) and draw from each stratum, in proportion to its size. It improves precision **if the strata differ from one another on the quantity measured**.
- **Cluster** sampling: you draw groups (a city, a store) and interview the whole group, which costs less in the field, at the price of precision that is often lower when the members of a group resemble one another.
- **Quota** and **convenience** samples: you interview the people who are easiest to reach until the quotas are filled (as many men as women, for example). There is no random draw: **you cannot compute an honest margin of error**.

Let us compare these designs on the shop. The quantity to estimate is the **mean 2025 spending** of the 3,875 active customers, which we know here (this is the truth: \$341.90). We draw samples of 300 customers under each design, 500 times, and look at the mean and the spread of the estimates. The convenience sample takes the most active customers of 2024, among those we can reach (valid address and consent).

```python
pop = O.spending_2025(orders, lines, cust)
sim = O.simulate_designs(pop, n=300, repetitions=500)
results = pd.DataFrame({"mean of the estimates": sim.mean(), "standard deviation": sim.std(), "bias": sim.mean() - pop["spend_2025"].mean()}).round(1)
print(results.to_string())
```
<!--output-->
```text
               mean of the estimates  standard deviation   bias
simple_random                  342.2                19.3    0.3
stratified                     341.0                16.9   -0.9
cluster                        344.5                20.6    2.6
convenience                    488.3                19.4  146.5
```

Simple random sampling is **unbiased** (its mean is within a dollar of the truth), with a spread of \$19.30. Sampling **stratified** by 2024 spending is also unbiased and a little more precise (\$16.90, or 13% less): past spending predicts the year's spending only moderately, so the strata do not separate the big customers from the small ones very much. **Cluster** sampling (four cities drawn with the same probability, then up to 300 of their customers) is a little more spread out (\$20.60) and **slightly biased** (\$2.60 above the truth, less than 1%): giving a small city the same chance as a large one favors the customers of the small cities, who spend a little more in this file. Drawing cities with probability proportional to their size would correct this flaw; in practice, real clusters are more alike inside, and the loss of precision is greater. Finally, the **convenience** sample is **massively biased**: it estimates \$488 instead of \$342, because it keeps only active, reachable customers, and its spread is the same as that of simple random sampling: nothing in its results signals the error. **It is wrong with great confidence**.

```python hide
fig, ax = plt.subplots(figsize=(7.2, 3.3))
names = {"simple_random": "simple random", "stratified": "stratified", "cluster": "cluster", "convenience": "convenience"}
colors = [BLUE, AQUA, VIOLET, RED]
bp = ax.boxplot([sim[c] for c in names], vert=False, tick_labels=list(names.values()), patch_artist=True, widths=0.55, showfliers=False)
for patch, col in zip(bp["boxes"], colors):
    patch.set_facecolor(col); patch.set_alpha(0.55); patch.set_edgecolor(col)
for med in bp["medians"]:
    med.set_color(INK2)
ax.axvline(pop["spend_2025"].mean(), color=ORANGE, lw=1.6, ls="--"); ax.text(pop["spend_2025"].mean() + 4, 0.55, "truth", color=ORANGE, fontsize=9)
ax.set_xlabel("estimated mean 2025 spending ($), 500 samples of 300 customers"); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig("figures/ch05-sampling-designs.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Four sampling designs compared by simulation: the three random designs bracket the truth; the convenience sample is far from it and does not know it.](figures/ch05-sampling-designs.png)

> 💡 **Intuition.** A convenience sample answers the question "what are the people I have at hand like?", not the question "what are my customers like?". A large biased sample only gives a wrong estimate **more precisely**.

### 5.4.3 How many people should you interview?

To estimate a **proportion** $p$ with a margin of error $e$ (the half-width of the 95% confidence interval), you need

$$n_0=\frac{z^2\,p(1-p)}{e^2},\qquad z=1.96.$$

The product $p(1-p)$ is largest at $p=0.5$, which gives the conservative formula $n_0\approx 0.96/e^2$. For a margin of ±5 points, you need 385 responses; for ±3 points, 1,068; for ±2 points, 2,401; for ±1 point, 9,604. (Always round up to the next whole number: 1,067.1 becomes 1,068, because anything less would not quite meet the margin.) The sample size grows as **the inverse of the square** of the margin: halving the margin takes four times as many responses.

When the population has a known size $N$ and the sample is a sizable part of it, you apply a **correction**: $n=n_0/(1+(n_0-1)/N)$, the **finite population** correction (put the unrounded $n_0$ into it, and round at the end, always up). For the shop's 3,875 customers, a margin of ±3 points takes 837 responses instead of 1,068, and a margin of ±5 points takes 350. With a response rate of 24%, you would have to **invite** 3,484 customers for the first margin (almost the entire population) and 1,457 for the second.

Let us check the formula: we draw 2,000 samples of 837 customers and look at how often the confidence interval contains the true share of customers with a loyalty card (35.6%).

```python
rng = np.random.default_rng(4)
N, n, true_share = len(inv), int(np.ceil(O.n_corr(0.03, len(inv)))), inv["loyalty_card"].mean()
covered = 0
for _ in range(2000):
    ph = inv["loyalty_card"].values[rng.choice(N, n, replace=False)].mean()
    covered += abs(ph - true_share) <= 1.96 * np.sqrt(ph * (1 - ph) / n * (1 - n / N))
print("coverage of the interval:", covered / 2000)
```
<!--output-->
```text
coverage of the interval: 0.947
```

The interval contains the truth in **94.7%** of cases, very close to the advertised 95%: the formula holds, **provided that the draw is random and that everyone invited responds**. If only 24% respond, the formula gives the **statistical** precision but says nothing about nonresponse **bias** (5.3.3).

```python hide
ee = np.linspace(0.01, 0.10, 200)
fig, ax = plt.subplots(figsize=(6.2, 3.2))
ax.plot(100 * ee, 1.96 ** 2 * 0.25 / ee ** 2, color=BLUE, lw=2)
for e_ in (0.05, 0.03, 0.02):
    n_ = np.ceil(1.96 ** 2 * 0.25 / e_ ** 2 - 1e-9); ax.plot([100 * e_], [n_], "o", color=ORANGE, ms=5); ax.annotate(f"±{100 * e_:.0f} points: {n_:,.0f}", (100 * e_, n_), xytext=(100 * e_ + 0.4, n_ * 1.12 + 150), fontsize=8.5, color=INK2)
ax.set_xlabel("desired margin of error (± percentage points)"); ax.set_ylabel("responses needed (p = 0.5)"); ax.set_ylim(0, 10500); ax.yaxis.set_major_formatter(lambda t, _: f"{t:,.0f}")
fig.tight_layout(); fig.savefig("figures/ch05-sample-size.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Number of responses needed for a proportion, by desired margin of error: halving the margin costs four times as many responses.](figures/ch05-sample-size.png)

### 5.4.4 Survey biases

A **bias** is an error that does not go away when you increase the sample size: it always pulls in the same direction. Here are the main ones, and what can be done about them.

| Bias | Mechanism | Symptom in the data | Remedy |
|---|---|---|---|
| **Selection** | the sample is not drawn at random from the population | the sample differs from the known population | random sampling design, comparison with a reference file |
| **Coverage** | some people are missing from the sampling frame | target population ≠ sampling frame | extend the frame, or say so |
| **Nonresponse** | responding depends on what is being measured | respondents differ from the people invited | reminders, weighting, bounds |
| **Social desirability** | people give the answer that makes them look good | underreporting of frowned-upon behavior | indirect questions, business data |
| **Recall** | people remember badly, especially over long periods | rounding, omissions, telescoping of dates | short period, memory aids, business data |
| **Wording** and **order** | the question steers the answer | difference between two versions tested | split-ballot, pilot |

Two simulations show how large the effect can be.

#### When the response mechanism depends on opinion

In 5.3.4, responding depended little on satisfaction and the bias was negligible. Let us change the mechanism: **unhappy** customers (rating 1 or 2) respond three times as often as the others (45% against 15%), because they have something to say. The population is simulated as in the rest of the chapter; the only change is the probability of responding.

```python
rng = np.random.default_rng(11)
nn = len(inv)
lat = rng.normal(3.6, 0.9, nn) + 0.3 * (inv["channel"] == "Shop").values - 0.25 * (inv["delivery_mode"] == "Pickup point").values
sat = np.clip(np.round(lat + rng.normal(0, 0.7, nn)), 1, 5)
responds = rng.random(nn) < np.where(sat <= 2, 0.45, 0.15)
r = responds.mean()
print(f"response rate {r:.2f} | population mean {sat.mean():.2f} | respondents {sat[responds].mean():.2f} | nonrespondents {sat[~responds].mean():.2f}")
print("observed bias:", round(sat[responds].mean() - sat.mean(), 2), "| (1 - r) × (respondents - nonrespondents gap):", round((1 - r) * (sat[responds].mean() - sat[~responds].mean()), 2))
```
<!--output-->
```text
response rate 0.20 | population mean 3.62 | respondents 3.24 | nonrespondents 3.72
observed bias: -0.39 | (1 - r) × (respondents - nonrespondents gap): -0.39
```

The response rate is only 20%, on the same order as in the real survey, but the respondents' mean (3.24) is **0.39 point below** that of the population (3.62; the gap is computed before rounding): the bias is about 52 times that of section 5.3. The second line checks the formula $(1-r)(\bar y_r-\bar y_n)$ given in 5.3.4, which recovers the bias exactly. The response rate, similar in the two situations, does not tell them apart: **it is the mechanism that matters, not the rate**.

#### Social desirability

Take the question "Have you returned an item that you bought in 2025?". The truth can be read in the returns file: 34.0% of active customers returned at least one. Suppose that **one person in three** who returned an item answers "no" out of embarrassment or forgetfulness (this is a parameter of the simulation, not a measurement).

```python
l25 = lines.merge(orders[["order_id", "customer_id", "order_date"]], on="order_id").query("order_date >= '2025-01-01'")
true_ret = l25.assign(ret=l25["line_id"].isin(ret["line_id"])).groupby("customer_id")["ret"].any()
samp = true_ret.sample(800, random_state=5)
says_yes = samp & (np.random.default_rng(5).random(800) > 1 / 3)
print("true share:", round(true_ret.mean(), 3), "| in the sample:", round(samp.mean(), 3), "| reported:", round(says_yes.mean(), 3))
```
<!--output-->
```text
true share: 0.34 | in the sample: 0.336 | reported: 0.226
```

The true share is 34.0%; the sample of 800 contains 33.6%, and **22.6%** report it. The survey **underestimates** by a third a behavior that is sitting in the shop's own files. The lesson is not to give up on surveys, but to **keep surveys for what business data do not give** (opinions, reasons) and to read behavior in the business files.

> ✅ **Key takeaways.**
> - Ask questions that are **neutral, simple, with a single idea and a balanced scale**; test two wordings with a **split-ballot** when the stakes justify it, with enough people for the test to have power.
> - **Random sampling** (simple, stratified) lets you compute a margin of error; **quotas and convenience do not**. Stratifying helps only if the strata separate the quantity measured.
> - Margin of error of a proportion: $e\approx1.96\sqrt{p(1-p)/n}$; **halving the margin costs four times as many responses**; correct for a finite population.
> - A **bias** does not shrink when the sample grows. The **response mechanism** matters more than the response rate.
> - When **business** data exist, they beat a statement for measuring behavior; surveys are for **opinions**.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.10 and 5.11.

```python hide
sb_power = {}
for nrep in (400, 100):
    hits = 0
    for _ in range(1000):
        x1, x2 = rating(nrep, 0.0), rating(nrep, 0.25); dd = x2.mean() - x1.mean(); ss = np.sqrt(x1.var(ddof=1) / nrep + x2.var(ddof=1) / nrep); hits += abs(dd) > 1.96 * ss
    sb_power[nrep] = hits / 1000
print("NUM sb_diff", float(diff)); print("NUM sb_low", float(diff - 1.96 * se)); print("NUM sb_high", float(diff + 1.96 * se))
print("NUM sb_power400", sb_power[400]); print("NUM sb_power100", sb_power[100])
print("NUM n_pop", len(pop)); print("NUM true_spending", round(float(pop["spend_2025"].mean()), 3))
print("NUM sd_srs", round(float(sim["simple_random"].std()), 3)); print("NUM sd_strat", round(float(sim["stratified"].std()), 3)); print("NUM sd_cluster", round(float(sim["cluster"].std()), 3))
print("NUM bias_cluster", round(float(sim["cluster"].mean() - pop["spend_2025"].mean()), 2)); print("NUM gain_strat", round(float(1 - sim["stratified"].std() / sim["simple_random"].std()), 4)); print("NUM mean_conv", round(float(sim["convenience"].mean()), 3))
Ninv = len(inv)
n_c = lambda e: int(np.ceil(O.n_corr(e, Ninv)))                       # rounded up to the next whole number
assert [int(np.ceil(O.n_corr(e) - 1e-9)) for e in (0.05, 0.03, 0.02, 0.01)] == [385, 1068, 2401, 9604]
print("NUM n_corr3", n_c(0.03)); print("NUM n_corr5", n_c(0.05))
print("NUM n_invite3", int(np.ceil(n_c(0.03) * Ninv / len(survey_u)))); print("NUM n_invite5", int(np.ceil(n_c(0.05) * Ninv / len(survey_u))))
print("NUM true_card", round(float(true_share), 4)); print("NUM coverage", round(covered / 2000, 4))
print("NUM sm_r", round(float(r), 4)); print("NUM sm_resp", round(float(sat[responds].mean()), 4)); print("NUM sm_pop", round(float(sat.mean()), 4)); print("NUM sm_ratio", round(float(abs(sat[responds].mean() - sat.mean()) / abs(v["sat_respondents"] - v["sat_population"])), 1)); print("NUM sm_bias", round(float(abs(sat[responds].mean() - sat.mean())), 4))
print("NUM pc_true_ret", round(float(true_ret.mean()), 4)); print("NUM pc_samp_ret", round(float(samp.mean()), 4)); print("NUM pc_reported_ret", round(float(says_yes.mean()), 4))
```
<!--output-->
```text
NUM sb_diff 0.2749999999999999
NUM sb_low 0.13936551051873963
NUM sb_high 0.4106344894812602
NUM sb_power400 0.91
NUM sb_power100 0.398
NUM n_pop 3875
NUM true_spending 341.875
NUM sd_srs 19.321
NUM sd_strat 16.892
NUM sd_cluster 20.6
NUM bias_cluster 2.58
NUM gain_strat 0.1257
NUM mean_conv 488.336
NUM n_corr3 837
NUM n_corr5 350
NUM n_invite3 3484
NUM n_invite5 1457
NUM true_card 0.3561
NUM coverage 0.947
NUM sm_r 0.2013
NUM sm_resp 3.2372
NUM sm_pop 3.6245
NUM sm_ratio 51.9
NUM sm_bias 0.3873
NUM pc_true_ret 0.3396
NUM pc_samp_ret 0.3362
NUM pc_reported_ret 0.2263
```
