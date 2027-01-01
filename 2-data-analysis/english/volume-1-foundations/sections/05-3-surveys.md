## 5.3 The basics of survey design

When business data do not answer the question (what do customers think? why do they buy?), you have to **ask**. A survey is an active measurement, and therefore a delicate one: the answer depends on the question asked, on the person questioned, and on that person's own decision to respond. This section follows the steps of a survey, then opens the shop's survey to give the owner an answer.

### 5.3.1 From the objective to the questionnaire

A serious survey unfolds in this order, and the order matters: each step sets what you will be able to say at the next one.

1. **The objective**: which decision should the survey inform? A survey "to get to know our customers better" produces nothing usable; a survey "to decide whether to keep or stop the store pickup service" does.
2. **The research questions**: what you want to know, written as sentences ("are customers with home delivery less satisfied than those who pick up in the store?").
3. **The target population**: who are we talking about? Here, the customers who ordered in 2025.
4. **The sampling frame**: the list you have for reaching the target population. The gap between the target population and the sampling frame is a first source of bias: it is called **coverage error** (in an email survey, a customer without a valid address is never invited).
5. **The sample**: every customer in the frame, or a part of them drawn according to a design (section 5.4).
6. **The questionnaire**: the questions and their order (5.3.2).
7. **The pilot test**: have ten or twenty people fill in the questionnaire while you listen to them. You spot ambiguous words, questions that have no possible answer, and the real completion time. A pilot almost always prevents a disaster.
8. **The fieldwork** and the tracking of responses (reminders, response rate).
9. **The analysis**, which starts with **cleaning** (5.3.5) and **measuring nonresponse** (5.3.3).

For the shop, the objective was to measure the satisfaction of the 2025 customers and to find out whether it differs by channel. The target population has **3,875 customers**, and the survey was offered to all of them: by email when the address was usable, otherwise through a note slipped into the parcel or handed over at the register. Each person invited is therefore known through their orders and their customer record: this is what will allow us, in 5.3.3, to **compare those who responded with those who did not**, a luxury you do not have when the sampling frame is anonymous.

### 5.3.2 Types of questions

A questionnaire combines a few types of questions, which are not analyzed in the same way.

- **Closed** questions offer predefined answers: single choice ("through which channel did you order?"), multiple choice, or an ordered **scale**. They are easy to code and analyze, but they lock respondents into the answers you thought of.
- **Likert-scale** questions ask for a degree of agreement or satisfaction (from 1 to 5, for example). The shop's survey has four of them: `overall_satisfaction`, `delivery_satisfaction`, `price_satisfaction`, and `advice_satisfaction` (this last one is reserved for customers of the Shop channel, hence its "not applicable" empty cells, see 5.1.3).
- The **recommendation** question (`recommend_0_10`): "On a scale from 0 to 10, how likely are you to recommend us to a friend or relative?" It gives the **Net Promoter Score** (NPS): answers of 9 and 10 are the **promoters**, answers from 0 to 6 the **detractors**, answers of 7 and 8 the **passives**, and the NPS is the **share of promoters minus the share of detractors**, in points (from −100 to +100).
- **Open** questions let respondents write (`comment`). They give you reasons you had not thought of, but they have to be processed by hand or with text analysis, and few people fill them in: in our survey, **44%** of the responses have a comment.

```python
reco = survey_u["recommend_0_10"]
cat = pd.cut(reco, [-1, 6, 8, 10], labels=["detractor (0-6)", "passive (7-8)", "promoter (9-10)"])
print(cat.value_counts(normalize=True).round(3).to_string())
print("NPS:", round(100 * ((reco >= 9).mean() - (reco <= 6).mean()), 1), "points")
```
<!--output-->
```text
recommend_0_10
detractor (0-6)    0.469
passive (7-8)      0.275
promoter (9-10)    0.256
NPS: -21.4 points
```

Among the 931 distinct responses, there are 46.9% detractors, 27.5% passives, and 25.6% promoters: the NPS is **−21.4** points. A negative NPS does not mean that customers are unhappy (the mean satisfaction is 3.64 out of 5), but that the detractors, who answer from 0 to 6 on a scale where 6 is still a middling score, outnumber the promoters, who have to give a 9 or a 10. The NPS is a **harsh**, conventional indicator: you track it over time, you compare it with your competitors' if they publish theirs, but you do not read it as a satisfaction rate.

> ⚠️ **Pitfall.** The NPS is a difference between two proportions, so it is **uncertain**, like any other estimate. Announcing that "the NPS has gone from −21 to −19" without a confidence interval is announcing noise: we will compute the interval in 5.3.6.

### 5.3.3 The response rate and nonresponse

The **response rate** is the number of responses divided by the number of invitations: here, 931 distinct responses for 3,875 people invited, or **24.0%**. A response rate is neither good nor bad in itself; what matters is whether the **76% who did not respond resemble those who did**. If they do not, the mean observed among respondents is not that of the population: this is **nonresponse bias**.

By definition, we do not know the opinion of the nonrespondents. However, **we do know their characteristics** (channel, age, loyalty card, time since their last order), because they are customers of the shop. So we can compare the two groups on what we know about them. Only the identified responses (those whose `customer_id` is known) can be linked to the people invited; the 20% of anonymous responses can be compared only on the channel and the age band, which they state.

```python
resp = survey_u.dropna(subset=["customer_id"]).astype({"customer_id": int}).merge(inv[["customer_id", "loyalty_card", "days_since"]], on="customer_id")
comp = pd.DataFrame({"invited": [inv["loyalty_card"].mean(), (inv["days_since"] <= 60).mean(), (inv["channel"] == "Website").mean()],
                     "respondents": [resp["loyalty_card"].mean(), (resp["days_since"] <= 60).mean(), (survey_u["channel"] == "Website").mean()]},
                    index=["with a loyalty card", "last order ≤ 60 days ago", "last order on the Website"])
print((100 * comp).round(1).to_string())
```
<!--output-->
```text
                           invited  respondents
with a loyalty card           35.6         39.8
last order ≤ 60 days ago      54.0         59.0
last order on the Website     47.3         46.2
```

The identified respondents (741 out of 931) include more customers with a card (39.8%, against 35.6% of the people invited) and more recent customers (59.0% against 54.0%). Respondents are spread across channels in much the same way as the people invited (the Website accounts for 46.2% of respondents and 47.3% of those invited). The standard error of a share like these (chapter 1) is about 1.8 points: the gaps on the card (4.2 points) and on recency (5.0 points) exceed two standard errors, and chance alone explains them poorly; the gap on the Website (1.1 points) stays within the noise. The following figure shows the three comparisons.

```python hide
fig, ax = plt.subplots(figsize=(7.2, 3.2))
names = list(comp.index); x = np.arange(len(names)); w = 0.36
ax.barh(x + w / 2, 100 * comp["invited"], height=w, color=MUTED, label="invited")
ax.barh(x - w / 2, 100 * comp["respondents"], height=w, color=BLUE, label="respondents")
for i, n in enumerate(names):
    for dy, v in ((w / 2, comp["invited"].iloc[i]), (-w / 2, comp["respondents"].iloc[i])):
        ax.text(100 * v + 0.8, i + dy, f"{100 * v:.1f}%", va="center", fontsize=8.5, color=INK2)
ax.set_yticks(x); ax.set_yticklabels(names); ax.invert_yaxis(); ax.set_xlim(0, 75); ax.set_xlabel("share (%)"); ax.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False); ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig("figures/ch05-respondents-invited.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![What we know about the customers invited to the survey and about those who responded: respondents are slightly more often recent customers and customers with a card.](figures/ch05-respondents-invited.png)

A different **composition** does not necessarily lead to a **bias** in the number you measure. For there to be a bias, whatever makes respondents different must be **linked to what you are measuring**: if customers with a card respond more often and do not have the same satisfaction as the others, the respondents' mean is distorted; otherwise it is not. This is why practitioners speak of a **response mechanism**.

> 💡 **Intuition.** Imagine that only the customers whose parcel arrived on a rainy day respond. The composition of the respondents is very peculiar, but if rain has nothing to do with satisfaction, the mean is still right. Bias comes from the **link** between the decision to respond and the quantity being measured.

### 5.3.4 Can nonresponse be corrected?

You can try to correct the composition by **weighting**. The idea is simple: a cell (for example, "Website customers aged 25 to 34") that is overrepresented among respondents receives a weight below 1, and an underrepresented cell a weight above 1, so that the weighting restores the composition of the invited population. This procedure is called **post-stratification**. It requires you to know the composition of the population on the weighting variables, which is the case here for the channel and the age band.

Here is an example worked by hand with two cells. Among the people invited, 60% are from the Website and 40% from the Shop; among respondents, 50% are from the Website and 50% from the Shop. The weight for the Website is $0.60/0.50=1.2$ and the weight for the Shop is $0.40/0.50=0.8$. If the Website respondents give 3.4 on average and the Shop respondents 3.9, the raw mean is $0.5\times3.4+0.5\times3.9=3.65$ and the weighted mean $0.6\times3.4+0.4\times3.9=3.60$.

```python
cell_inv = inv.groupby(["channel", "age_band"]).size() / len(inv)
cell_resp = survey_u.groupby(["channel", "age_band"]).size() / len(survey_u)
weights = (cell_inv / cell_resp).rename("weight")
w_resp = survey_u.join(weights, on=["channel", "age_band"])["weight"]
print("raw mean:", round(survey_u["overall_satisfaction"].mean(), 3))
print("weighted mean (channel × age):", round(np.average(survey_u["overall_satisfaction"], weights=w_resp), 3))
```
<!--output-->
```text
raw mean: 3.636
weighted mean (channel × age): 3.633
```

Weighting moves the mean from 3.636 to 3.633: almost nothing. This result is not a failure; it is information: **channel and age are not what separates respondents from nonrespondents**, or else the difference has no link with satisfaction. Keep the limit of the procedure in mind: you correct only the part of the difference **that is explained by the variables you know**. And very unequal weights, or cells with only a few respondents, make the weighted mean unstable: in that case, cells are merged.

And the truth? Since the data are simulated, we programmed the satisfaction of **all** the people invited, respondents or not, and we can recompute it.

```python
v = O.satisfaction_truth(inv, repetitions=200)
print({k: round(x, 3) for k, x in v.items()})
```
<!--output-->
```text
{'sat_population': 3.607, 'sat_respondents': 3.615, 'nps_population': -19.701, 'nps_respondents': -17.859, 'response_rate': 0.243}
```

If **everyone** invited had responded, the expected mean satisfaction would be **3.607**. Respondents alone would give **3.615** on average: the built-in nonresponse bias is about **0.01** point, which is negligible. The mean observed in the file, 3.636, is 0.029 away from the truth, which is on the order of the sampling error (the standard error of the mean is about 0.037). In other words: **in this survey, the answer to the owner is "yes, you can believe this number, to within a tenth of a point"**. The NPS, which is more sensitive to extreme answers, is affected a little more: its built-in bias is 1.8 points (−17.9 against −19.7), well below the margin of error of about 5 points that we will compute in 5.3.6.

Why is the bias so small? Because, in the mechanism we programmed, the probability of responding increases with **recency** and with **loyalty** (which have no link with satisfaction) and with being **very** satisfied **or very** dissatisfied (two effects that almost cancel out). On the day when only the unhappy or only the happy respond, the bias is large: we will simulate this in 5.4.4.

#### What can be said with no assumption at all

One last approach brackets the truth **without assuming anything** about the nonrespondents. Let $r$ be the response rate and $\bar y_r$ the mean of the respondents. The mean of the population is $r\bar y_r+(1-r)\bar y_n$, where $\bar y_n$ is the unknown mean of the nonrespondents. That mean must lie between 1 and 5: by taking the extreme cases (all nonrespondents at 1, all at 5), we get **worst-case bounds** that depend on no assumption.

```python
r_, m_ = len(survey_u) / len(inv), survey_u["overall_satisfaction"].mean()
print("assumption-free bounds:", round(r_ * m_ + (1 - r_) * 1, 2), "to", round(r_ * m_ + (1 - r_) * 5, 2))
```
<!--output-->
```text
assumption-free bounds: 1.63 to 4.67
```

The bounds run from 1.63 to 4.67: **unusable**. This result is instructive: with 24% of responses, **no** conclusion about the satisfaction of the population is possible without an **assumption about the nonrespondents**. Nonresponse analysis consists in making this assumption explicit (nonrespondents resemble respondents with the same channel, age, and loyalty) and in **testing it on what we know**, as we have just done.

More generally, the gap between the respondents' mean and the population mean is $(1-r)\,(\bar y_r-\bar y_n)$: it grows with the **share of nonrespondents** and with the **difference of opinion** between the two groups. Reducing the first term (reminders, short questionnaires) is the only action within your control.

### 5.3.5 Cleaning the survey before computing

A raw survey contains responses that must be set aside. Write the cleaning rules **before** you look at their effect on the results: otherwise, you will be tempted to keep the ones that suit you.

- **Duplicates**: a form sent twice (double click, page reload) creates two rows that are identical except for the response number.
- **Straight-lining**: the respondent ticks the same answer everywhere, without reading, to finish quickly. Here: three ratings of 5 in less than 25 seconds (the median response time is 70 seconds).
- **Anonymous** responses are not removed: they are valid, but cannot be linked to a customer.

```python
clean = survey_u[~straight]
summary = pd.DataFrame({"responses": [len(survey), len(survey_u), len(clean)],
                        "mean satisfaction": [survey["overall_satisfaction"].mean(), survey_u["overall_satisfaction"].mean(), clean["overall_satisfaction"].mean()],
                        "NPS": [O.nps(d["recommend_0_10"])[0] for d in (survey, survey_u, clean)]},
                       index=["raw", "without duplicates", "without duplicates or straight-lining"]).round(2)
print(summary.to_string())
```
<!--output-->
```text
                                       responses  mean satisfaction    NPS
raw                                          958               3.64 -21.71
without duplicates                           931               3.64 -21.37
without duplicates or straight-lining        897               3.58 -21.07
```

We remove 27 duplicates (2.8% of the rows), then 34 straight-lined responses. The effect on the numbers is **small**: satisfaction goes from 3.64 to 3.58 and the NPS from −21.7 to −21.1. Cleaning did not change the conclusion; it changed how much **trust** we can place in the file (a duplicate or a straight-lined response measures nothing), and it would have mattered more if these responses had been more numerous or more extreme. The straight-lined responses are all 5s: they were pulling the mean up, and this is why the mean **drops** slightly after cleaning.

> 🧭 **In practice.** Write down in the report what was removed and why: "27 exact duplicates and 34 fast straight-lined responses set aside (6% of the file)". A reader must be able to redo your cleaning, and to challenge it.

### 5.3.6 The NPS and its confidence interval

We still have to give a **range** for the NPS. Let $p$ be the proportion of promoters, $d$ that of detractors, and $n$ the number of responses. The NPS is $p-d$; each respondent counts as $+1$ (promoter), $-1$ (detractor), or $0$ (passive); the variance of one response is $p+d-(p-d)^2$, hence the standard error of the estimate

$$\text{SE}(p-d)=\sqrt{\frac{p+d-(p-d)^2}{n}},\qquad \text{95\% CI}\approx (p-d)\pm1.96\,\text{SE}.$$

Let us check by hand on a small sample. Out of $n=50$ responses, with 10 promoters, 25 detractors, and 15 passives, $p=0.20$, $d=0.50$, the NPS is $-30$ points, the variance of one response is $0.20+0.50-0.09=0.61$, the standard error is $\sqrt{0.61/50}\approx0.110$, or 11 points, and the 95% interval is $-30\pm21.6$ points. With 50 responses, you cannot tell an NPS of −30 from an NPS of −10: this is why you need a few hundred responses.

```python
rows = []
for name, d in [("overall", clean)] + [(c, clean[clean["channel"] == c]) for c in ["Shop", "Website", "Social"]]:
    n_, (value, margin) = len(d), O.nps(d["recommend_0_10"])
    rows.append((name, n_, round(value, 1), round(value - margin, 1), round(value + margin, 1)))
print(pd.DataFrame(rows, columns=["group", "n", "NPS", "lower bound", "upper bound"]).to_string(index=False))
```
<!--output-->
```text
  group   n   NPS  lower bound  upper bound
overall 897 -21.1        -26.5        -15.7
   Shop 369  -0.5         -9.0          7.9
Website 416 -38.7        -46.2        -31.2
 Social 112 -23.2        -38.1         -8.4
```

Overall, the NPS is **−21.1**, with an interval from −26.5 to −15.7. The intervals of the Shop (−0.5) and the Website (−38.7) **do not overlap**: the gap of nearly forty points is real, and the Shop is in a much better position. The interval for Social (−23.2, on only 112 responses) overlaps the other two, but **overlapping does not prove that there is no difference**: you need the interval of the difference, whose half-width is the square root of the sum of the squares of the two half-widths. Against the Shop, the gap is 22.7 ± 17.1 points: it is real. Against the Website, it is 15.5 ± 16.6 points: zero is inside the interval, and we cannot conclude. A wide interval is not bad news: it is the number that says **how much we know**.

```python hide
order_ = ["Shop", "Website", "Social"]
fig, ax = plt.subplots(figsize=(6.4, 2.8))
for i, c in enumerate(["overall"] + order_):
    d = clean if c == "overall" else clean[clean["channel"] == c]
    val, mar = O.nps(d["recommend_0_10"])
    ax.errorbar(val, i, xerr=mar, fmt="o", color=BLUE if c == "overall" else (ORANGE if c == "Website" else AQUA if c == "Shop" else VIOLET), capsize=4, lw=1.8)
    ax.text(val, i - 0.28, f"{val:.1f}".replace("-", "−") + f" (n = {len(d)})", ha="center", fontsize=8.5, color=INK2, bbox=dict(fc="#fcfcfb", ec="none", pad=0.8))
ax.axvline(0, color=MUTED, lw=1); ax.set_yticks(range(4)); ax.set_yticklabels(["overall"] + order_); ax.invert_yaxis(); ax.set_xlabel("NPS (points) with 95% confidence interval"); ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig("figures/ch05-nps.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![The shop's NPS, overall and by channel, after cleaning, with 95% confidence intervals. The Social channel has few responses: its interval is wide.](figures/ch05-nps.png)

> ✅ **Key takeaways.**
> - A survey follows a sequence: **objective, research questions, target population, sampling frame, sample, questionnaire, pilot, fieldwork, analysis**. A flaw at one step is paid for at all the following ones.
> - **Nonresponse** can be **measured** (by comparing respondents with the people invited on what we know), **corrected** a little (by weighting), and **bounded** (without assumptions, the bounds are too wide to conclude).
> - A difference in **composition** produces a **bias** only if what sets respondents apart is linked to the **quantity measured**.
> - **Clean** according to rules written **before** you see the results, and **document** what you remove.
> - An **NPS** (or any mean) comes with its **confidence interval**; on a few dozen responses, it is unusable.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.7 to 5.9.

```python hide
print("NUM pc_comment", round(float((survey_u["comment"].notna() & (survey_u["comment"] != "")).mean()), 4))
print("NUM p_detr", round(float((reco <= 6).mean()), 4)); print("NUM p_pass", round(float(((reco >= 7) & (reco <= 8)).mean()), 4)); print("NUM p_prom", round(float((reco >= 9).mean()), 4))
print("NUM nps_unique", round(float(O.nps(reco)[0]), 3)); print("NUM mean_unique", round(float(survey_u["overall_satisfaction"].mean()), 4))
print("NUM pc_non", round(float(1 - len(survey_u) / len(inv)), 4)); print("NUM pc_anon_u", round(float(survey_u["customer_id"].isna().mean()), 4))
print("NUM n_resp_id", len(resp)); print("NUM resp_card", round(float(resp["loyalty_card"].mean()), 4)); print("NUM inv_card", round(float(inv["loyalty_card"].mean()), 4))
print("NUM resp_rec", round(float((resp["days_since"] <= 60).mean()), 4)); print("NUM inv_rec", round(float((inv["days_since"] <= 60).mean()), 4))
print("NUM resp_website", round(float((survey_u["channel"] == "Website").mean()), 4)); print("NUM inv_website", round(float((inv["channel"] == "Website").mean()), 5))
print("NUM mean_weighted", round(float(np.average(survey_u["overall_satisfaction"], weights=w_resp)), 4))
print("NUM v_pop", round(v["sat_population"], 4)); print("NUM v_resp", round(v["sat_respondents"], 4)); print("NUM v_bias", round(v["sat_respondents"] - v["sat_population"], 4))
print("NUM true_gap", round(float(abs(survey_u["overall_satisfaction"].mean() - v["sat_population"])), 4))
print("NUM se_mean", round(float(survey_u["overall_satisfaction"].std() / np.sqrt(len(survey_u))), 4))
print("NUM bound_low", round(float(r_ * m_ + (1 - r_) * 1), 4)); print("NUM bound_high", round(float(r_ * m_ + (1 - r_) * 5), 4)); print("NUM resp_rate", round(float(r_), 4))
print("NUM med_time", float(survey_u["response_time_s"].median()))
print("NUM n_dup", len(survey) - len(survey_u)); print("NUM pc_dup", round(float((len(survey) - len(survey_u)) / len(survey)), 4)); print("NUM n_sl", int(straight.sum()))
print("NUM mean_clean", round(float(clean["overall_satisfaction"].mean()), 4)); print("NUM nps_raw", round(float(O.nps(survey["recommend_0_10"])[0]), 3)); print("NUM nps_clean", round(float(O.nps(clean["recommend_0_10"])[0]), 3))
vv, mm = O.nps(clean["recommend_0_10"]); print("NUM nps_ci_low", round(float(vv - mm), 3)); print("NUM nps_ci_high", round(float(vv + mm), 3))
for c, k in (("Shop", "shop"), ("Website", "web"), ("Social", "soc")):
    d = clean[clean["channel"] == c]; print(f"NUM nps_{k}", round(float(O.nps(d['recommend_0_10'])[0]), 3))
print("NUM n_soc", int((clean["channel"] == "Social").sum()))
print("NUM se_share", round(float(np.sqrt(0.36 * 0.64 / len(resp))), 4)); print("NUM gap_card", round(float(resp["loyalty_card"].mean() - inv["loyalty_card"].mean()), 4))
print("NUM gap_rec", round(float((resp["days_since"] <= 60).mean() - (inv["days_since"] <= 60).mean()), 4)); print("NUM gap_website", round(float((inv["channel"] == "Website").mean() - (survey_u["channel"] == "Website").mean()), 4))
print("NUM v_nps_pop", round(v["nps_population"], 3)); print("NUM v_nps_resp", round(v["nps_respondents"], 3)); print("NUM v_bias_nps", round(v["nps_respondents"] - v["nps_population"], 3)); print("NUM nps_margin", round(float(mm), 3))
by_channel = {c: O.nps(clean[clean["channel"] == c]["recommend_0_10"]) for c in ("Shop", "Website", "Social")}
for c, k in (("Shop", "shop"), ("Website", "web")):
    print(f"NUM d_soc_{k}", round(float(abs(by_channel["Social"][0] - by_channel[c][0])), 3)); print(f"NUM m_soc_{k}", round(float(np.hypot(by_channel["Social"][1], by_channel[c][1])), 3))
```
<!--output-->
```text
NUM pc_comment 0.4361
NUM p_detr 0.4694
NUM p_pass 0.275
NUM p_prom 0.2556
NUM nps_unique -21.375
NUM mean_unique 3.6359
NUM pc_non 0.7597
NUM pc_anon_u 0.2041
NUM n_resp_id 741
NUM resp_card 0.3981
NUM inv_card 0.3561
NUM resp_rec 0.5897
NUM inv_rec 0.5401
NUM resp_website 0.4619
NUM inv_website 0.47252
NUM mean_weighted 3.6331
NUM v_pop 3.6072
NUM v_resp 3.6147
NUM v_bias 0.0075
NUM true_gap 0.0287
NUM se_mean 0.0368
NUM bound_low 1.6333
NUM bound_high 4.6723
NUM resp_rate 0.2403
NUM med_time 70.0
NUM n_dup 27
NUM pc_dup 0.0282
NUM n_sl 34
NUM mean_clean 3.5842
NUM nps_raw -21.712
NUM nps_clean -21.07
NUM nps_ci_low -26.463
NUM nps_ci_high -15.677
NUM nps_shop -0.542
NUM nps_web -38.702
NUM nps_soc -23.214
NUM n_soc 112
NUM se_share 0.0176
NUM gap_card 0.042
NUM gap_rec 0.0496
NUM gap_website 0.0106
NUM v_nps_pop -19.701
NUM v_nps_resp -17.859
NUM v_bias_nps 1.842
NUM nps_margin 5.393
NUM d_soc_shop 22.672
NUM m_soc_shop 17.089
NUM d_soc_web 15.488
NUM m_soc_web 16.641
```
