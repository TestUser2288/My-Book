## 2.2 Pricing and building the tariff

Pricing means answering a question that looks simple: **how much should we charge this contract so that, on average, the mutual insurer covers its claims, its expenses and its margin?** The difficulty is that "this contract" has never existed before: we only know similar contracts, observed in the past. This section builds a tariff in three steps: a **pure premium** (the expected mean cost), the **loadings** that turn it into a price, then a **validation** on a year that the models have not seen.

### 2.2.1 The pure premium

The **pure premium** of a contract with characteristics $x$ is the expected value of its annual cost: $\pi(x)=E[S\mid x]$. Taking the result of section 2.1.6 *for a given $x$*, and assuming that frequency and amounts are independent given $x$,
$$\pi(x)=\underbrace{E[N\mid x]}_{\text{frequency}}\times\underbrace{E[X\mid x]}_{\text{mean severity}}.$$

**Worked by hand.** Two segments with equal exposure.

| Segment | Annual frequency | Mean severity (\$) | Pure premium (\$) |
|---|---|---|---|
| Young drivers | 10% | 2,500 | $0.10\times2{,}500=250$ |
| Other drivers | 5% | 2,400 | $0.05\times2{,}400=120$ |

The young segment costs more than twice as much, **almost entirely because of the frequency**; its severity is barely higher. This decomposition is precious: it says *why* a segment is expensive, and therefore which explanatory variable does what. The price of a contract is thus a **multiplicative mechanism**: we start from a base cost and multiply it by **relativities** (young: ×1.9; expensive zone: ×1.4; and so on). This is exactly the structure of a generalized linear model with a log link.

> ⚠️ **Frequency–severity independence is an assumption.** It holds fairly well for auto property damage; it holds less well when the same factors act on both (high power increases both the number and the seriousness of accidents), which we handle by putting the variables in both models. For coverages where one claim leads to others (natural catastrophes), it is plainly false.

### 2.2.2 Two generalized linear models, one tariff

```python hide
CAP = 100_000                                       # capping threshold for claims ($)
tr = pol[pol["year"] <= 2023].copy(); te = pol[pol["year"] == 2024].copy()
clm["adj_cap"] = clm["adj"].clip(upper=CAP)
st = clm[clm["year"] <= 2023]
```

**Frequency.** We fit a Poisson model with a log link and the exposure as an offset (Volume II, section 2.3), on the years 2022 and 2023:

```python
formula = ("n_claims ~ C(age_class, Treatment('40-49')) + power + C(zone, Treatment('Zone C'))"
           " + bonus_malus + C(use) + C(fuel) + vehicle_age")
freq = smf.glm(formula, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
```

The coefficients, once exponentiated, are **relativities**: $e^{\beta}=1.35$ for zone F, for example, would mean that, all else being equal, a zone F contract produces 35% more claims than a zone C contract (the reference). Since the truth is known, let us compare them (the interval is at 95%):

```python hide
ci = freq.conf_int()
def rel(name, scale=1.0):
    return np.exp(scale * freq.params[name]), np.exp(scale * ci.loc[name, 0]), np.exp(scale * ci.loc[name, 1])
zn = lambda z: f"C(zone, Treatment('Zone C'))[T.{z}]"
ag = lambda a: f"C(age_class, Treatment('40-49'))[T.{a}]"
rows = [("zone A (ref.: zone C)", rel(zn("Zone A")), np.exp(-0.20)), ("zone D", rel(zn("Zone D")), np.exp(0.08)),
        ("zone E", rel(zn("Zone E")), np.exp(0.18)), ("zone F", rel(zn("Zone F")), np.exp(0.30)),
        ("age 18-24 (ref.: 40-49)", rel(ag("18-24")), np.exp(0.55)),
        ("power, per level", rel("power"), np.exp(0.04)),
        ("bonus-malus, per 10 points", rel("bonus_malus", 10), np.exp(0.06)),
        ("professional use", rel("C(use)[T.professional]"), np.exp(0.10))]
tab_rel = pd.DataFrame([(n, e[0], e[1], e[2], v) for n, e, v in rows], columns=["relativity", "estimate", "low", "high", "truth"]).set_index("relativity")
NUM("rel_F", tab_rel.loc["zone F", "estimate"]); NUM("rel_young", tab_rel.loc["age 18-24 (ref.: 40-49)", "estimate"])
NUM("rel_E", tab_rel.loc["zone E", "estimate"]); NUM("rel_E_t", tab_rel.loc["zone E", "truth"])
inside = ((tab_rel["truth"] >= tab_rel["low"]) & (tab_rel["truth"] <= tab_rel["high"])).sum()
NUM("rel_inside", int(inside)); NUM("rel_total", len(tab_rel))
```
<!--output-->
```text
NUM rel_F 1.37654355108876
NUM rel_young 1.922810722182222
NUM rel_E 1.337996000072531
NUM rel_E_t 1.1972173631218102
NUM rel_inside 7
NUM rel_total 8
```

```python hide-code
print(tab_rel.round(3).to_string())
```
<!--output-->
```text
                            estimate    low   high  truth
relativity                                               
zone A (ref.: zone C)          0.891  0.787  1.008  0.819
zone D                         1.096  0.993  1.210  1.083
zone E                         1.338  1.206  1.485  1.197
zone F                         1.377  1.223  1.549  1.350
age 18-24 (ref.: 40-49)        1.923  1.703  2.171  1.733
power, per level               1.058  1.039  1.078  1.041
bonus-malus, per 10 points     1.067  1.041  1.092  1.062
professional use               1.153  1.054  1.261  1.105
```

Out of 8 relativities compared, 7 have their programmed value inside the 95% confidence interval, which is about what we expect (one in twenty can fall outside by chance). The one furthest off is zone E (1.34 estimated, 1.20 programmed). But a tariff is not a collection of separate coefficients: the variables are **correlated** (young drivers have a higher bonus-malus), and the coefficients only make sense when read together.

**Severity.** Property damage and bodily injury claims do not have the same factors, so we separate them. For **property damage**, a Gamma GLM with a log link; for **bodily injury**, too few (362 over 2022–2023) and too scattered to be segmented, we use a single mean after capping at \$100,000. The **mean severity** of a contract is then the mixture
$$E[X\mid x]=(1-q)\,\mu_{\text{prop}}(x)+q\,m_{\text{bod}},$$
where $q=10.1$% is the share of bodily injury claims and $m_{\text{bod}}=29{,}686$ dollars their capped mean. To this we add the **large-claims charge** of section 2.1.5: \$234 per year of exposure, the same for everyone.

```python
prop_tr = st[st["type"] == "property"]                    # property damage claims of 2022-2023, in 2024 dollars
sev = smf.glm("adj ~ power + C(zone, Treatment('Zone C'))", prop_tr,
              family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
```

```python hide
bod_tr = st[st["type"] == "bodily"]
q_bod = (st["type"] == "bodily").mean(); m_bod = bod_tr["adj_cap"].mean()
charge = (st["adj"] - CAP).clip(lower=0).sum() / tr["exposure"].sum()
NUM("n_bod_tr", len(bod_tr)); NUM("q_bod", q_bod); NUM("m_bod", m_bod); NUM("charge", charge)
NUM("sev_power", sev.params["power"])
te["lam"] = freq.predict(te, offset=np.zeros(len(te)))               # predicted annual frequency
te["sev"] = (1 - q_bod) * sev.predict(te) + q_bod * m_bod            # predicted mean severity (capped)
te["pp"] = te["lam"] * te["sev"] + charge                            # annual pure premium
NUM("pp_mean", (te["pp"] * te["exposure"]).sum() / te["exposure"].sum())
NUM("pp_min", te["pp"].min()); NUM("pp_max", te["pp"].max())
NUM("pp_q05", te["pp"].quantile(0.05)); NUM("pp_q95", te["pp"].quantile(0.95))
```
<!--output-->
```text
NUM n_bod_tr 362
NUM q_bod 0.10094813162297825
NUM m_bod 29685.87522651934
NUM charge 233.96933353690173
NUM sev_power 0.04953170059316006
NUM pp_mean 591.3873198445247
NUM pp_min 358.5340151348661
NUM pp_max 1784.8122335591702
NUM pp_q05 446.18638907385537
NUM pp_q95 855.2472450993708
```

For power, the estimated severity coefficient is 0.050 per level (0.05 programmed), and the zone relativities of severity are, for the expensive zones, **weaker** than those of frequency: the zone acts mostly on the probability of having a claim, less on its cost.

On the 2024 contracts, the predicted annual pure premium is \$591 on average. It goes from \$446 (5th percentile) to \$855 (95th percentile), a ratio of 1.9 between the most expensive 5% of contracts and the cheapest 5%.

```python hide
NUM("ratio_q", te["pp"].quantile(0.95) / te["pp"].quantile(0.05))
```
<!--output-->
```text
NUM ratio_q 1.916793667495324
```

### 2.2.3 A single model: the Tweedie distribution

We can also model the cost per unit of exposure **directly**. The **Tweedie** distribution with parameter $p\in(1,2)$ is that of a **compound Poisson with Gamma amounts**: a mass at zero (no claim), then a continuous positive part. Its variance is $\mathrm{Var}(Y)=\phi\,\mu^{p}$, and for a Poisson frequency with Gamma amounts of shape $k$, it can be shown that $p=(k+2)/(k+1)$: the more dispersed the amounts (small shape), the closer $p$ is to 2. This is the subject of section 2.6 of Volume II. On our capped data, the coefficient of variation of the amounts corresponds to $p\approx1.87$.

```python
cost = cost_by_policy(tr, st[["policy_id"]].assign(amount=st["adj_cap"].values))      # capped cost per policy
cost["pp"] = cost["cost"] / cost["exposure"]
tw = smf.glm(formula.replace("n_claims", "pp"), cost, family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log()),
             freq_weights=cost["exposure"]).fit()
```

```python hide
cv2 = float(st["adj_cap"].var() / st["adj_cap"].mean() ** 2); k_eff = 1 / cv2
NUM("p_impl", (k_eff + 2) / (k_eff + 1))
s24 = clm[clm["year"] == 2024]
c24 = cost_by_policy(te, s24[["policy_id"]].assign(amount=s24["adj_cap"].values))
c24_tot = cost_by_policy(te, s24[["policy_id"]].assign(amount=s24["adj"].values))
te["pp_tw"] = tw.predict(te) + charge
NUM("corr_tw", np.corrcoef(te["pp"], te["pp_tw"])[0, 1])
```
<!--output-->
```text
NUM p_impl 1.8745263025751162
NUM corr_tw 0.870720662845436
```

The two approaches are **different models of the same object**: one decomposes (two GLMs, two readable sets of relativities), the other is direct (a single set of relativities, fewer parameters). On 2024, their pure premiums have a correlation of 0.871 and their ranking powers are equivalent (Gini indices of section 2.2.5). In practice we prefer the **decomposition**, because it lets us understand, explain to a regulator or a broker, and correct the frequency trend and the severity trend separately (section 2.2.7).

> 🧪 **Choosing $p$.** $p$ is chosen by profile likelihood or by validation. A sensitivity test on $p\in\{1.3,\,1.5,\,1.7\}$ shows that the ranking of the contracts varies very little: what counts is the **form** of the mean (the relativities), not the exact form of the variance.

### 2.2.4 From the pure tariff to the commercial tariff

The pure premium only pays for the claims. The price must also cover **fixed expenses per contract** $F$ (administration, underwriting), **expenses proportional to the price** (distribution commissions, taxes, a fraction $\tau$ of the premium) and a **margin** for risk and profit ($m$, also proportional). The commercial price $P$ satisfies
$$P=\pi+F+\tau P+mP\quad\Longrightarrow\quad P=\frac{\pi+F}{1-\tau-m}.$$
With a mean pure premium $\pi=591.4$ dollars, fixed expenses of \$45, 12% of commissions and taxes and a 4% margin, the mean price is $P=(591.4+45)/(1-0.16)\approx758$ dollars. The expected **loss ratio** is then $\pi/P\approx78$%; the rest pays for the expenses and the margin. A tariff whose loss ratio drifts upward, year after year, is a tariff in trouble, even if the result stays positive.

```python hide
pm = (te["pp"] * te["exposure"]).sum() / te["exposure"].sum()
NUM("p_comm", (pm + 45) / (1 - 0.16)); NUM("loss_ratio", pm / ((pm + 45) / (1 - 0.16)))
profiles = pd.DataFrame({"driver_age": [21, 45, 72], "age_class": ["18-24", "40-49", "70+"], "power": [7, 5, 3],
                         "zone": ["Zone F", "Zone C", "Zone A"], "bonus_malus": [100, 70, 60], "use": ["private"] * 3,
                         "fuel": ["gasoline", "diesel", "hybrid_electric"], "vehicle_age": [3.0, 6.0, 2.0]})
profiles["lam"] = freq.predict(profiles, offset=np.zeros(3))
profiles["sev"] = (1 - q_bod) * sev.predict(profiles) + q_bod * m_bod
profiles["pure"] = profiles["lam"] * profiles["sev"] + charge
profiles["commercial"] = (profiles["pure"] + 45) / (1 - 0.16)
tab_pf = pd.DataFrame({"profile": ["young, zone F, powerful", "age 45, zone C, standard", "age 72, zone A, hybrid"],
                       "frequency": profiles["lam"].round(3), "severity ($)": profiles["sev"].round(0),
                       "pure premium ($)": profiles["pure"].round(0), "price ($)": (5 * np.round(profiles["commercial"] / 5)).astype(int)})
NUM("price_young", profiles.loc[0, "commercial"]); NUM("price_senior", profiles.loc[2, "commercial"])
```
<!--output-->
```text
NUM p_comm 757.6039521958627
NUM loss_ratio 0.7806022106015015
NUM price_young 1623.7092471505484
NUM price_senior 600.8282982411854
```

Here are three profiles, from the riskiest to the least risky, priced with the two models:

```python hide-code
print(tab_pf.to_string(index=False))
```
<!--output-->
```text
                 profile  frequency  severity ($)  pure premium ($)  price ($)
 young, zone F, powerful      0.184        5894.0            1319.0       1625
age 45, zone C, standard      0.051        5393.0             508.0        660
  age 72, zone A, hybrid      0.046        4901.0             460.0        600
```

The young driver's price is \$1,624 and that of the 72-year-old driver in zone A \$601 (before rounding): a ratio of 2.7. This ratio comes from the **product of several relativities**: it is the subject of every commercial discussion.

```python hide
NUM("price_ratio", profiles.loc[0, "commercial"] / profiles.loc[2, "commercial"])
# cap the relativity of the 18-24 age class at 1.5 instead of the estimate, then rebalance the mean premium
rel_y = float(np.exp(freq.params["C(age_class, Treatment('40-49'))[T.18-24]"]))
factor = np.where(te["age_class"] == "18-24", 1.5 / rel_y, 1.0)
pp_cap = te["lam"] * factor * te["sev"] + charge
reb = (te["pp"] * te["exposure"]).sum() / (pp_cap * te["exposure"]).sum()
pp_cap_reb = pp_cap * reb
y24 = c24["cost"].values; e24 = te["exposure"].values
g_plain = lorenz_gini(te["pp"].values * e24, y24, e24)[2]; g_cap = lorenz_gini(pp_cap_reb.values * e24, y24, e24)[2]
share_young = float((te["exposure"][te["age_class"] == "18-24"]).sum() / te["exposure"].sum())
NUM("rel_y", rel_y); NUM("reb", reb - 1); NUM("g_plain", g_plain); NUM("g_cap", g_cap); NUM("share_young", share_young)
```
<!--output-->
```text
NUM price_ratio 2.702451352414091
NUM rel_y 1.922810722182222
NUM reb 0.01980246702719035
NUM g_plain 0.17813707647548493
NUM g_cap 0.17651722639270717
NUM share_young 0.07607980850188849
```

**The structure of the tariff.** A commercial tariff is not the raw output of the model: we **round** (to the nearest \$5), we **smooth** the relativities so that they are monotonic and readable, we **cap** some of them (a young driver will not officially pay 1.9 times as much as a reference driver if the market will not bear it) and we **rebalance** to keep the same mean premium. Each constraint has a cost, often somewhere other than where we look for it. For example, capping the relativity of the 18-24 age class at 1.5 (it is estimated at 1.92) leaves the ranking power almost intact (the pricing Gini goes from 0.178 to 0.177), but forces us to raise all prices by 2.0% to keep the same premium income. This class is only 8% of the exposure: the other drivers **subsidize** the young ones. It is a legitimate commercial choice, but it is a **choice**, whose price can be measured, and which exposes the insurer to adverse selection (section 2.2.6): a competitor that does not cap will attract the overcharged 45-year-old drivers.

### 2.2.5 Validating a tariff out of time

A tariff is judged on contracts and a year that it **has not seen**. We estimated on 2022–2023; we look at 2024. Two tools, linked to what Volume III presented for discrimination and calibration (Volume III, sections 5.1 and 5.2).

**The ordered Lorenz curve and the pricing Gini index.** We sort the contracts from the cheapest to the most expensive according to the tariff, then plot the cumulative share of the **cost actually observed** against the cumulative share of the exposure. A tariff with no ranking power gives the diagonal (the cheapest 50% cost 50% of the total); a good tariff gives a curve below the diagonal (the cheapest 50% cost only, say, 35% of the total). The Gini index is twice the area between the diagonal and the curve: 0 for a blind tariff, larger and larger as the tariff ranks better.

```python hide
clm_te = clm[clm["year"] == 2024]
tariffs = {}
base = (st["adj_cap"].sum() / tr["exposure"].sum()) + charge
tariffs["flat tariff"] = np.full(len(te), base) * e24
tariffs["full tariff"] = te["pp"].values * e24
tariffs["Tweedie tariff"] = te["pp_tw"].values * e24
fm2 = smf.glm("n_claims ~ power + bonus_malus + C(use)", tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
te["lam2"] = fm2.predict(te, offset=np.zeros(len(te)))
tariffs["under-segmented (no age, no zone)"] = (te["lam2"].values * te["sev"].mean() + charge) * e24
ginis = {k: lorenz_gini(v, y24, e24)[2] for k, v in tariffs.items()}
for k, key in (("flat tariff", "g_flat"), ("full tariff", "g_full"), ("Tweedie tariff", "g_tw"), ("under-segmented (no age, no zone)", "g_us")):
    NUM(key, ginis[k])
rng = np.random.default_rng(7)
rand = [lorenz_gini(rng.random(len(y24)) * e24, y24, e24)[2] for _ in range(100)]
NUM("g_rand_sd", np.std(rand))
dif = []
for _ in range(200):
    i = rng.integers(0, len(y24), len(y24))
    dif.append(lorenz_gini(tariffs["full tariff"][i], y24[i], e24[i])[2] - lorenz_gini(tariffs["flat tariff"][i], y24[i], e24[i])[2])
NUM("dg_low", np.percentile(dif, 2.5)); NUM("dg_high", np.percentile(dif, 97.5)); NUM("dg", np.mean(dif))
ld = decile_lift(te["lam"].values * te["sev"].values * e24, y24, e24)
NUM("lift_low_pred", ld["predicted"].iloc[0]); NUM("lift_low_obs", ld["observed"].iloc[0])
NUM("lift_high_pred", ld["predicted"].iloc[-1]); NUM("lift_high_obs", ld["observed"].iloc[-1])
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
cols = {"flat tariff": MUTED, "under-segmented (no age, no zone)": VIOLET, "full tariff": BLUE}
for k, c in cols.items():
    xx, yy, g = lorenz_gini(tariffs[k], y24, e24)
    ax[0].plot(xx, yy, color=c, lw=1.8, label=f"{k} (Gini {g:.2f})")
ax[0].plot([0, 1], [0, 1], color=style.AXIS, lw=1, ls=":")
ax[0].set_xlabel("cumulative share of exposure (cheapest first)"); ax[0].set_ylabel("cumulative share of observed cost")
ax[0].set_title("Ordered Lorenz curves, 2024"); ax[0].legend(frameon=False, fontsize=8, loc="upper left")
idx = np.arange(len(ld)); w = 0.38
ax[1].bar(idx - w / 2, ld["predicted"], w, color=BLUE, label="predicted cost (capped)")
ax[1].bar(idx + w / 2, ld["observed"], w, color=ORANGE, label="observed cost (capped)")
ax[1].set_xticks(idx); ax[1].set_xticklabels([str(i + 1) for i in idx]); ax[1].set_xlabel("tenth of the exposure (1 = the cheapest)")
ax[1].set_ylabel("$ per year of exposure"); ax[1].set_title("Predicted and observed by tenth"); ax[1].legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout(); fig.savefig("figures/ch02-lorenz.png", dpi=200, bbox_inches="tight"); plt.close(fig)
obs_cap = y24.sum() / e24.sum(); pred_cap = (te["lam"].values * te["sev"].values * e24).sum() / e24.sum()
obs_exc = (c24_tot["cost"].sum() - c24["cost"].sum()) / e24.sum()
NUM("obs_cap", obs_cap); NUM("pred_cap", pred_cap); NUM("obs_exc", obs_exc); NUM("ratio_cap", obs_cap / pred_cap); NUM("gap_cap", 1 - obs_cap / pred_cap)
```
<!--output-->
```text
NUM g_flat 0.017581220173307432
NUM g_full 0.17813707647548493
NUM g_tw 0.17350032462853882
NUM g_us 0.10416883564035762
NUM g_rand_sd 0.03592553589738648
NUM dg_low 0.08072742892790434
NUM dg_high 0.27752534660441697
NUM dg 0.1861182042467117
NUM lift_low_pred 208.27129976690674
NUM lift_low_obs 246.83104738154614
NUM lift_high_pred 675.2202729940186
NUM lift_high_obs 652.795555061064
NUM obs_cap 342.7226562510959
NUM pred_cap 357.4179863076229
NUM obs_exc 84.75629909008597
NUM ratio_cap 0.9588847494544411
NUM gap_cap 0.04111525054555887
```

![Left: ordered Lorenz curves of three tariffs on 2024 (the lower the curve, the better the tariff ranks the contracts). Right: predicted and observed capped cost by tenth of the exposure, for the full tariff.](figures/ch02-lorenz.png)

The 2024 Gini indices are 0.02 for the flat tariff, 0.10 for the under-segmented tariff (no age, no zone), 0.18 for the full tariff and 0.17 for the Tweedie. But **a Gini is a noisy statistic**, and this is the point people forget most often: a **random** tariff has a Gini of zero *on average*, with a standard deviation of 0.036 from one draw to the next on these 37,000 contracts. The difference between the full tariff and the flat tariff is 0.16 (0.19 on average over the resamples), with a 95% confidence interval from 0.08 to 0.28 (resampling the contracts): it is **real**. Between the full tariff and the Tweedie, on the other hand, the difference is smaller than the noise: a single year cannot separate them.

**Reading by tenths.** The chart on the right compares, for each tenth of the exposure, the predicted capped cost and the observed cost. The cheapest tenth is predicted at \$208 per year of exposure against \$247 observed; the most expensive at \$675 against \$653. The **ranking** is good (the observed cost grows roughly with the predicted cost). The overall **level** is well calibrated on the capped part: \$343 observed per year of exposure against \$357 predicted, a gap of 4%, within the noise of one year. The gap lies elsewhere: the part of the claims above \$100,000 cost only \$85 per year of exposure in 2024, against a planned charge of \$234. This is the same mild year as in section 2.1.6.

> ⚠️ **One year does not validate a tariff.** With a single test year, the frequency has a standard error of about 2%, and the severity of 10% to 20% because of the tail. Actuaries therefore validate over several rolling years, look at the **ranking** (Gini, tenths) more than at the **level** (which is reset every year with an overall adjustment factor), and keep a history of the gaps between expected and observed.

### 2.2.6 Adverse selection: what a tariff that is too coarse costs

Why look for a finer tariff, if the flat tariff "balances" on average? Because **the market competes with you**: if an insurer offers a finer tariff, it charges the good risks less, they move to it, and it leaves the first insurer with the bad risks and a mean premium that has become insufficient. This is **adverse selection** (the vocabulary is Akerlof's): the selection we suffer because we do not do it ourselves.

Let us simulate it on 2024. A competitor applies the **full tariff**; our mutual insurer applies either a flat tariff or the under-segmented one. **A policyholder stays with us if our price is lower than or equal to the competitor's**, and leaves otherwise (this is an extreme rule: there is no inertia and no loyalty). We set the large-claims charge at its planned level, to measure only the effect of the segmentation.

```python hide
comp = tariffs["full tariff"]
res_as = {}
for k in ("flat tariff", "under-segmented (no age, no zone)"):
    ours = tariffs[k]; stay = ours <= comp
    lr_init = (y24.sum() + charge * e24.sum()) / ours.sum()
    lr_stay = (y24[stay].sum() + charge * e24[stay].sum()) / ours[stay].sum()
    res_as[k] = (stay.mean(), lr_init, lr_stay)
NUM("as_flat_share", res_as["flat tariff"][0]); NUM("as_flat_lr0", res_as["flat tariff"][1]); NUM("as_flat_lr", res_as["flat tariff"][2])
NUM("as_us_share", res_as["under-segmented (no age, no zone)"][0]); NUM("as_us_lr0", res_as["under-segmented (no age, no zone)"][1]); NUM("as_us_lr", res_as["under-segmented (no age, no zone)"][2])
tab_as = pd.DataFrame({"tariff": list(res_as), "share kept": [round(v[0], 3) for v in res_as.values()],
                       "loss ratio before": [round(v[1], 3) for v in res_as.values()],
                       "loss ratio after": [round(v[2], 3) for v in res_as.values()]})
```
<!--output-->
```text
NUM as_flat_share 0.37536133999729837
NUM as_flat_lr0 0.9749476030867252
NUM as_flat_lr 1.144957260941647
NUM as_us_share 0.39759556936377144
NUM as_us_lr0 0.9795020602390012
NUM as_us_lr 1.163901104361395
```

```python hide-code
print(tab_as.to_string(index=False))
```
<!--output-->
```text
                           tariff  share kept  loss ratio before  loss ratio after
                      flat tariff       0.375              0.975             1.145
under-segmented (no age, no zone)       0.398              0.980             1.164
```

With the flat tariff, the mutual insurer keeps only 38% of its exposure (the riskiest contracts, for which the competitor is more expensive than we are) and its loss ratio goes from 97% to 114%: **it loses money on the contracts it keeps, taken together**. The under-segmented tariff does no better: 40% of the exposure kept and a ratio of 116%. The mechanism is a vicious circle: prices would have to go up, which drives away more good risks, until only the bad ones are left.

> ⚠️ **The limits of the simulation.** The competitor here applies a tariff estimated *on the same data* (so it knows the same relativities: this is the least favorable case); policyholders do not compare every price; in practice, inertia and switching costs protect a large part of the portfolio. The order of magnitude is nevertheless the one found in very competitive markets (online comparison sites). The lesson remains: **a tariff coarser than the market's is not neutral.**

### 2.2.7 Inflation, fairness and limits

**The trend.** We price for the *coming* year with data from the past, so we must **project** the frequency and the severity. The cost inflation, estimated above at 4.4% per year (programmed: 4%), means that a tariff built on 2022–2023 underestimates 2025 by about 2.5 years of trend (from the middle of the observation period to the middle of 2025), or about 11% if we do not correct it. Hence the systematic restatement of the amounts and the adjustment of the tariff by a **trend factor**; for the frequency, the trend can also be read over time (here, stable around 6.6%).

```python hide
NUM("shift25", np.exp(2.5 * mg.params["I(year - 2022)"]) - 1)
```
<!--output-->
```text
NUM shift25 0.1143249794673693
```

**Fairness.** A pricing variable is **justified** when it explains the risk, but it can also *stand in* for a characteristic that the law forbids using or that society finds unacceptable (in several countries, variables such as sex or certain origins cannot be used in a tariff). The **zone** can thus hide a socio-economic factor; **age** is sometimes limited by law. Two principles to know. First, **removing the variable does not remove the discrimination** if other correlated variables rebuild it. Second, the difference in price must be **based on a demonstrable and proportionate difference in risk**. Volume III (section 5.4) gives the measuring tools; the decision itself belongs to the insurer, its regulator and the law. The rules vary from one country to another: this chapter does not say what is allowed, it says what must be checked.

**The limits of what we have done.** Three years of simulated data; a single portfolio; no **lapses** (a tariff changes the portfolio that pays it); no **reinsurance** (chapter 6); no **safety margin** for parameter uncertainty; a segmentation by GLM, which section 2.4 compares with boosting. A real tariff is a project of several months; this one is its framework.

> ✅ **Key takeaways.**
> - The **pure premium** is $E[N\mid x]\times E[X\mid x]$; the commercial price is $(\pi+F)/(1-\tau-m)$.
> - We model **frequency** (Poisson, exposure as an offset) and **severity** (Gamma on the capped amounts, large-claims charge) separately, or the cost directly (**Tweedie**); we prefer the decomposition, which is more readable.
> - A tariff is **validated out of time** with the ordered Lorenz curve, the pricing Gini and the reading by tenths; **a Gini alone is meaningless without its interval**.
> - A tariff that is too coarse suffers **adverse selection**: the better-segmented competitor leaves it the bad risks.
> - Capping, rounding and rebalancing have a **measurable cost**; sensitive variables and their proxies call for thinking about fairness.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 and 2.5 and exercises 2.4 to 2.6 (frequency and severity GLMs, pure premium, loadings, validation by Gini and adverse selection).
