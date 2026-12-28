# Chapter 6: ➕ Foundations of Reinsurance and Its Pricing

> "To reinsure is to buy peace of mind. Its price can be calculated, and above all it can be argued over."

> 🧭 **Additional chapter.** It can be read without the rest of the volume, but it assumes you know heavy-tailed severity (Volume II, section 6.5), VaR and expected shortfall (section 3.1) and regulatory capital (section 4.2). Chapter 7 does not depend on it.

A mutual insurer has a job that is simple to state: pool risks so that everyone bears a predictable share of a hazard they could not carry alone. But the mutual insurer is itself exposed to a hazard that it cannot dilute forever: **a few very large claims** (a fire that destroys a warehouse, a storm that hits a whole region on the same day) can by themselves tip a year into the red, or even threaten its solvency. **Reinsurance** is insurance for insurers: the mutual insurer (the **cedent**) transfers part of its risks to a **reinsurer**, in exchange for a premium.

This chapter answers three questions, in the order in which a cedent asks them.

## The path through this chapter

| Section | Question | What you will be able to do |
|---|---|---|
| **6.1 Principles and forms** | How does a treaty share claims between cedent and reinsurer? | Tell **proportional** from **non-proportional**, calculate by hand what each form cedes, read a clause (retention, limit, reinstatement). |
| **6.2 Pricing a treaty** | How much is a layer of large claims worth? | Estimate a pure premium by burning cost, by a tail distribution (GPD) and by exposure; **quantify the uncertainty**; go from the pure premium to the technical premium. |
| **6.3 Choosing a cover** | What do we gain by reinsuring, and at what price? | Simulate the annual loss, compare programs by the **cost of one dollar of capital saved**, look at counterparty risk and at covers that run out. |

The common thread is that of the whole volume: **put a number on a risk, then prove that the number holds**. Here the proof is hard, because the reinsured risk is precisely the one for which we have **the fewest observations**: we are talking about claims that happen once in five years, once in twenty years. You will see that a correct estimate can be off by 10%, by 30%, or by much more on a high layer, **without any calculation being wrong**.

## The data of the chapter

> 📦 **Data.** Two **simulated** files, with no link to any real company.
> - `large_claims.csv`: 2,898 fire claims of the mutual insurer over 15 years (2010 to 2024), with the accident year and the amount in \$. The number of claims grows by about 3% a year, because the portfolio is growing.
> - `annual_cat.csv`: the annual loss due to **catastrophic events** over 40 years (1985 to 2024), in \$, with many years at zero.
>
> As always, the data are made by a program: we **know the truth** (the distribution of claims, the distribution of catastrophes, the growth rate), and we will reveal it as the studies go along, to judge the estimates. In practice, it is never known.

```python hide
import os, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, "build")
import tools_ch06 as T

def NUM(key, value):
    print(f"NUM {key} {value}")

claims, cat = T.load()
x = claims["amount"].values
c = cat["cat_loss"].values
NUM("n_claims", len(claims)); NUM("n_years", claims["accident_year"].nunique())
NUM("med", np.median(x)); NUM("mean", x.mean()); NUM("std", x.std())
NUM("q90", np.quantile(x, 0.90)); NUM("q99", np.quantile(x, 0.99)); NUM("vmax", x.max())
NUM("n500", (x > 5e5).sum()); NUM("n1m", (x > 1e6).sum()); NUM("n2m", (x > 2e6).sum())
NUM("share500", (x > 5e5).mean()); NUM("cat_ev", (c > 0).sum()); NUM("cat_max", c.max()); NUM("cat_mean", c.mean())
NUM("share_large", x[x > 5e5].sum() / x.sum())
NUM("lam25", T.LAMBDA_2025)
```
<!--output-->
```text
NUM n_claims 2898
NUM n_years 15
NUM med 30118.0
NUM mean 115983.72049689441
NUM std 290875.1074239129
NUM q90 263953.6
NUM q99 1462194.300000009
NUM vmax 4310320.0
NUM n500 177
NUM n1m 49
NUM n2m 15
NUM share500 0.061076604554865424
NUM cat_ev 17
NUM cat_max 35614167.0
NUM cat_mean 2622647.825
NUM share_large 0.5282941620320089
NUM lam25 249.27478665612242
```

The claims can be summarized in a few lines:

```python
claims, cat = T.load()
print(claims["amount"].describe().round(0))
```
<!--output-->
```text
count       2898.0
mean      115984.0
std       290925.0
min          189.0
25%        10088.0
50%        30118.0
75%        86846.0
max      4310320.0
Name: amount, dtype: float64
```

The median claim is \$30,118, the mean claim \$115,984: **the mean is almost four times the median**, the sign of a very skewed distribution. The 177 claims above \$500,000 (6.1% of the claims) make up 53% of the total amount; the largest reaches \$4,310,320. Catastrophes are rarer still: 17 years out of 40 saw an event, and the worst one cost \$35,614,167. These are the tails that reinsurance comes to cover, and they are what makes its price uncertain.

> ⚠️ **Two reading conventions.** Layers are written "**limit xs retention**" ("xs" stands for "in excess of"): "\$1M xs \$1M" is the layer that pays the part of a claim lying **between \$1 million and \$2 million**. And every amount "at the 2025 level" refers to the **expected exposure of the year 2025** (about 249 claims a year, against 160 in 2010).
