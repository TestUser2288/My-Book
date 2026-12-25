## 3.6 ➕ Going further: surveys and sampling

> 🧭 **Optional section.** This whole chapter assumes that the sample is "drawn at random from the population". But **how** do you get such a sample, and what happens when it is not random? Survey theory answers these questions, which are essential for a satisfaction survey, a market study, or any dataset whose collection you do not control.

### 3.6.1 Selection bias: the worst enemy

> 💡 **A lesson from history.** In 1936, the magazine *Literary Digest* predicted Roosevelt's defeat in the American election, based on more than **2 million** replies to its questionnaire. Roosevelt was reelected by a wide margin. At the same time, a young polling institute, with a sample of only about 50,000 people but better chosen, had predicted the victory. The magazine had drawn on its subscribers, telephone directories and car owners: people **better off than the average** voter. No amount of data will fix a sample that **does not represent** the population.

This is the central lesson of this section: **sample size reduces variance, not bias.** A million badly chosen observations give a result that is precise… and wrong.

The most common forms of bias:

| Bias | Mechanism | Example for the shop |
|---|---|---|
| **Selection** | the recruitment method favors certain profiles | email survey: only customers already signed up to the newsletter answer |
| **Nonresponse** | those who answer differ from those who do not | only very happy (or very angry) customers answer |
| **Survivorship** | we observe only those "who remain" | analyzing only customers who are still active overestimates satisfaction |
| **Coverage** | part of the population is not in the database | an online survey ignores customers without Internet access |

### 3.6.2 Simple random sampling

In a **simple random sample** (SRS), every individual in the sampling frame has the **same probability** of being chosen, and all groups of $n$ individuals are equally likely. This is the model behind everything we have done. The estimator of the mean is $\bar x$; when we draw **without replacement** from a population of finite size $N$, the standard error is corrected by the **finite population factor**:

$$\operatorname{SE}(\bar x)=\frac{\sigma}{\sqrt n}\sqrt{1-\frac nN}.$$

If you survey a large share of the population ($n/N$ not negligible), uncertainty falls faster. If $n\ll N$ (the usual case), the factor is almost 1: **what counts is $n$, not the fraction surveyed**. That is why polling 1,000 people works just as well for a country of 10 million inhabitants as for a city of 100,000.

**The margin of error of a survey.** For a proportion estimated at $\hat p$ with $n$ people, the 95% margin of error is $1.96\sqrt{\hat p(1-\hat p)/n}$. It is largest for $\hat p=0.5$, which gives the **rule to remember**: $\text{margin}\approx\dfrac{1}{\sqrt n}$.

| Size $n$ | 100 | 400 | 1,000 | 2,500 | 10,000 |
|---|---|---|---|---|---|
| Maximum margin of error | ±9.8 points | ±4.9 points | ±3.1 points | ±2.0 points | ±1.0 point |
| Rule $1/\sqrt n$ | ±10.0 | ±5.0 | ±3.2 | ±2.0 | ±1.0 |

```python hide
import numpy as np
from scipy import stats

for n_s in (100, 400, 1000, 2500, 10000):
    margin = 1.96 * np.sqrt(0.25 / n_s)
    print(f"n = {n_s:>6}: maximum margin of error = ±{margin * 100:.1f} points   (rule 1/sqrt(n) = ±{100 / np.sqrt(n_s):.1f})")
```
<!--output-->
```text
n =    100: maximum margin of error = ±9.8 points   (rule 1/sqrt(n) = ±10.0)
n =    400: maximum margin of error = ±4.9 points   (rule 1/sqrt(n) = ±5.0)
n =   1000: maximum margin of error = ±3.1 points   (rule 1/sqrt(n) = ±3.2)
n =   2500: maximum margin of error = ±2.0 points   (rule 1/sqrt(n) = ±2.0)
n =  10000: maximum margin of error = ±1.0 points   (rule 1/sqrt(n) = ±1.0)
```

With 1,000 people: ±3.1 points. To get ±1 point, you need nearly 10,000. That is why national polls usually stop at around 1,000 to 2,000 people. And this margin covers only the **sampling error**: it says nothing about selection bias or nonresponse, which are often larger.

### 3.6.3 Stratified sampling

> 💡 **Intuition.** If the population is made up of groups that are **homogeneous within themselves but different from one another** (the sales channels!), it is a pity to let chance decide how many of each group end up in the sample. So we **divide** the population into **strata** and draw a random sample **within each stratum**, in proportion to its size. This guarantees a faithful representation, and we gain precision.

**The stratified estimator** weights the stratum means by their share of the population: $\bar x_{\text{strat}}=\sum_h W_h\bar x_h$ with $W_h=N_h/N$.

Let us show the gain by simulation. The shop's customer database holds 10,000 people spread over three channels (4,000, 3,500 and 2,500 customers), whose average spending differs clearly. The true average spending of this population is \$56.4. We draw a sample of 200 customers 5,000 times, first at random from the whole database (SRS), then stratifying by channel (80 customers from Social, 70 from the website, 50 from the shop). In both cases, the mean of the estimates is \$56.39; the standard error is \$2.46 for the SRS and \$2.36 for the stratified estimator (8.1% less variance).

```python hide
rng = np.random.default_rng(50)
sizes = {"Social": 4000, "Website": 3500, "Shop": 2500}
base = {"Social": 3.7, "Website": 3.9, "Shop": 4.1}
channels_pop = np.concatenate([[c] * n for c, n in sizes.items()])
spending_pop = np.concatenate([np.exp(rng.normal(base[c], 0.55, size=n)) for c, n in sizes.items()])
N = len(spending_pop)
true_mean = spending_pop.mean()
print("population size:", N, "   true average spending: $" + str(round(true_mean, 2)))

n_sample, trials = 200, 5000
est_srs, est_strat = [], []
masks = {c: channels_pop == c for c in sizes}
weights = {c: sizes[c] / N for c in sizes}
for _ in range(trials):
    # SRS: 200 customers at random from the whole database
    est_srs.append(rng.choice(spending_pop, size=n_sample, replace=False).mean())
    # proportional stratified: 80 Social, 70 Website, 50 Shop
    avg = 0
    for c in sizes:
        n_h = int(round(n_sample * weights[c]))
        avg += weights[c] * rng.choice(spending_pop[masks[c]], size=n_h, replace=False).mean()
    est_strat.append(avg)

print("SRS        : mean =", round(np.mean(est_srs), 2), "  standard error =", round(np.std(est_srs), 2))
print("Stratified : mean =", round(np.mean(est_strat), 2), "  standard error =", round(np.std(est_strat), 2))
print("variance gain:", round(1 - np.var(est_strat) / np.var(est_srs), 3))
```
<!--output-->
```text
population size: 10000    true average spending: $56.4
SRS        : mean = 56.39   standard error = 2.46
Stratified : mean = 56.39   standard error = 2.36
variance gain: 0.081
```

Both estimators are **unbiased** (their mean lands on the true value), but the stratified estimator is **more precise**: its standard error (\$2.36) is about 4% lower than that of the SRS (\$2.46), or 8% less variance. The gain is modest here because the differences between channels, though real, remain small compared with the spread *within* each channel. It would be much larger if the strata were very different from one another.

> 📐 **Why it works: decomposing the variance.** The total variance splits into variance **between** strata and variance **within** strata: $\sigma^2=\sigma^2_{\text{between}}+\sigma^2_{\text{within}}$. In an SRS, the random makeup of the sample brings in the uncertainty linked to the variance *between* strata. Stratification **fixes** this makeup, and only the *within* variance remains: the variance of the estimator falls by exactly the "between" share.

**Neyman allocation.** We can go further: instead of allocating in proportion to size, we survey **more** people in the **more heterogeneous** strata (those with a large standard deviation): $n_h\propto N_h\sigma_h$. Here, the shop is the most spread out (the standard deviation of its spending is higher in absolute terms): it would pay to oversample it a little.

### 3.6.4 Other sampling designs

| Design | Principle | Advantage | Drawback |
|---|---|---|---|
| **Systematic** | one individual every $k$ in the list | simple | bias if the list has a periodic pattern |
| **Cluster** | draw whole groups (stores, classes), then survey the entire group | cheap (less travel) | less precise (individuals in a cluster resemble one another) |
| **Multistage** | draw clusters, then individuals within the clusters | practical for very large populations | more complex error calculation |
| **Quota** | fill quotas (age, sex…) without random selection | fast, cheap | no rigorous theory of error |
| **Convenience** | take whoever is available | very easy | **uncontrollable bias** |

Random designs (SRS, stratified, cluster) let you **quantify** the uncertainty; quota and convenience designs do not. One more reason to be wary of social media "polls".

### 3.6.5 Correcting a biased sample: weighting

You do not always choose your sample. The owner sends a satisfaction questionnaire to all her customers; the **replies are unevenly distributed**: shop customers answer very little (they do not leave an email address), those from social media a lot. Among the 300 replies: 150 from the Social channel, 120 from the website and 30 from the shop, whereas the real customer base is split 40% / 35% / 25%.

If we naively average the 300 replies, the shop is **underrepresented** (10% instead of 25%). But shop customers are also the most satisfied: so we **underestimate** overall satisfaction. The solution is to **weight** each reply by $w=\dfrac{\text{share of the population}}{\text{share of the sample}}$ (*post-stratification*). The satisfaction rates by channel are those of 3.4.6 (63%, 70% and 96%). The weights are $0.40/0.50=0.8$ for Social, $0.35/0.40=0.875$ for the website and $0.25/0.10=2.5$ for the shop.

- **Naive mean**: $\dfrac{150\times0.63+120\times0.70+30\times0.96}{300}=\dfrac{207.3}{300}\approx0.691$.
- **Weighted mean** (each channel counts for its true share): $0.40\times0.63+0.35\times0.70+0.25\times0.96=0.737$.

```python hide
true_satisf = {"Social": 0.63, "Website": 0.70, "Shop": 0.96}   # satisfaction rate by channel (3.4.6)
pop_share = {"Social": 0.40, "Website": 0.35, "Shop": 0.25}
replies = {"Social": 150, "Website": 120, "Shop": 30}
n_replies = sum(replies.values())

naive = sum(replies[c] * true_satisf[c] for c in replies) / n_replies
weights_c = {c: pop_share[c] / (replies[c] / n_replies) for c in replies}
weighted = sum(replies[c] * weights_c[c] * true_satisf[c] for c in replies) / sum(replies[c] * weights_c[c] for c in replies)
truth = sum(pop_share[c] * true_satisf[c] for c in pop_share)

print("weights:", {c: round(w, 2) for c, w in weights_c.items()})
print("true satisfaction (population):", round(truth, 3))
print("naive estimate                :", round(naive, 3))
print("weighted estimate             :", round(weighted, 3))
```
<!--output-->
```text
weights: {'Social': 0.8, 'Website': 0.87, 'Shop': 2.5}
true satisfaction (population): 0.737
naive estimate                : 0.691
weighted estimate             : 0.737
```

The naive mean (about 69%) underestimates the true value (73.7%); weighting corrects the error. Each reply from the shop "counts as" 2.5 replies (weight 2.5) and each reply from the Social channel as 0.8. (This correction is valid only if, **within each channel**, those who answered and those who did not are comparable: weighting corrects **observable** imbalances, not the ones you do not measure.)

> ✅ **Key takeaways (surveys).**
>
> - **Size does not correct bias** (*Literary Digest*); what counts is the quality of the selection.
> - SRS: margin of error $\approx1/\sqrt n$ (±3 points for 1,000 people), independent of the population size if the population is large.
> - **Stratification**: draw within each group, in proportion; estimator $\sum W_h\bar x_h$, more precise than the SRS when the strata differ.
> - Cluster, quota and convenience designs: less precise, or without a theory of error.
> - An unbalanced sample is corrected by **weighting** ($w=$ population share / sample share), provided people are comparable within the groups.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.11.
