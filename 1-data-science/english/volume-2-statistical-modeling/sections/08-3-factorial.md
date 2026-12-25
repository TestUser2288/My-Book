## 8.3 Factorial designs

> 💡 **Intuition.** In 8.1, we saw that changing one factor at a time wastes runs and misses interactions. A **full factorial** design with $k$ factors, each at **two levels**, does the opposite: we test **all** $2^k$ combinations. Each run then serves to estimate **all** the effects at once (main effects and interactions alike), and each effect is measured on **all** the runs, by comparing "the high half" with "the low half". It is the most efficient design imaginable for a moderate number of factors.

### 8.3.1 The owner's experiment: three factors, eight combinations

The owner wants to boost the weekly orders of the online shop. Three levers are of interest, each at two levels:

| Factor | "−" level (−1) | "+" level (+1) |
|---|---|---|
| **A**: packaging | standard | gift |
| **B**: price | regular | 10% promotion |
| **C**: reminder | email | social media post |

There are $2^3=8$ combinations. Each combination is tested over **two weeks** (two **replicates**), drawn at random from the calendar: $16$ weeks in total. The response is the number of orders in the week.

> 💡 **The $-1/+1$ coding.** We code the "low" and "high" levels as $-1$ and $+1$ (rather than 0 and 1). This is more than a convention: this symmetric coding makes the columns of the design **orthogonal**, which simplifies all the calculations, as we are about to see.

Here is the design, with the table of signs of all the possible effects. The interaction columns are the **products** of the columns of the factors involved: if A and B are $-1$ and $+1$, the interaction AB is $-1\times(+1)=-1$.

```python hide
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

def design_2k(k):
    """2^k factorial design in standard order: A varies fastest, then B, etc."""
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)])

X = design_2k(3)
S = pd.DataFrame(X, columns=["A", "B", "C"])
S["AB"], S["AC"], S["BC"] = S.A * S.B, S.A * S.C, S.B * S.C
S["ABC"] = S.A * S.B * S.C
S.insert(0, "I", 1)
S.index = ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]      # classic notation: we name the letters that are "high"
print(S.to_string())
print("\nS' S (dot product of each pair of columns):")
print((S.T @ S).to_string())
```
<!--output-->
```text
     I  A  B  C  AB  AC  BC  ABC
(1)  1 -1 -1 -1   1   1   1   -1
a    1  1 -1 -1  -1  -1   1    1
b    1 -1  1 -1  -1   1  -1    1
ab   1  1  1 -1   1  -1  -1   -1
c    1 -1 -1  1   1  -1  -1    1
ac   1  1 -1  1  -1   1  -1   -1
bc   1 -1  1  1  -1  -1   1   -1
abc  1  1  1  1   1   1   1    1

S' S (dot product of each pair of columns):
     I  A  B  C  AB  AC  BC  ABC
I    8  0  0  0   0   0   0    0
A    0  8  0  0   0   0   0    0
B    0  0  8  0   0   0   0    0
C    0  0  0  8   0   0   0    0
AB   0  0  0  0   8   0   0    0
AC   0  0  0  0   0   8   0    0
BC   0  0  0  0   0   0   8    0
ABC  0  0  0  0   0   0   0    8
```

| | I | A | B | C | AB | AC | BC | ABC |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| (1) | 1 | −1 | −1 | −1 | 1 | 1 | 1 | −1 |
| a | 1 | 1 | −1 | −1 | −1 | −1 | 1 | 1 |
| b | 1 | −1 | 1 | −1 | −1 | 1 | −1 | 1 |
| ab | 1 | 1 | 1 | −1 | 1 | −1 | −1 | −1 |
| c | 1 | −1 | −1 | 1 | 1 | −1 | −1 | 1 |
| ac | 1 | 1 | −1 | 1 | −1 | 1 | −1 | −1 |
| bc | 1 | −1 | 1 | 1 | −1 | −1 | 1 | −1 |
| abc | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

The eight rows are the eight combinations ("a" means A high, B and C low; "abc", all high; "(1)", all low). The product $S^\top S$ is $8\times$ the identity matrix: **the eight columns are orthogonal** (the dot product of two distinct columns is zero) and each has a norm of $\sqrt8$. This whole chapter rests on that property.

### 8.3.2 The effects, by hand

The data of the experiment (run order drawn at random, then sorted into standard order):

```python hide
f3 = pd.read_csv("data/ch08-factorial-2p3.csv")
print("The first 5 weeks in run order (drawn at random):")
print(f3.head(5)[["run_order", "A", "B", "C", "orders"]].to_string(index=False))

cells = f3.pivot_table(index=["C", "B", "A"], columns="replicate", values="orders")
cells["mean"] = cells.mean(axis=1)
cells.index = S.index                                        # same standard order as the table of signs
print("\nResults by combination:")
```
<!--output-->
```text
The first 5 weeks in run order (drawn at random):
 run_order  A  B  C  orders
         1  1 -1 -1    57.1
         2  1  1 -1    56.9
         3  1  1  1    78.1
         4 -1 -1  1    45.8
         5  1  1 -1    68.4

Results by combination:
```

```python hide-code
print(cells.round(2).to_string())
```
<!--output-->
```text
replicate     1     2   mean
(1)        49.9  45.9  47.90
a          57.1  65.3  61.20
b          69.4  64.6  67.00
ab         68.4  56.9  62.65
c          45.8  51.5  48.65
ac         62.1  59.8  60.95
bc         70.1  64.4  67.25
abc        73.2  78.1  75.65
```

We define the **main effect** of a factor as the **mean difference in response** when this factor goes from its low level to its high level, **averaging over the levels of the other factors**. For example, the effect of A is the mean of the four combinations where A is high, minus the mean of the four where A is low:

$$\text{effect}(A)=\bar y_{A+}-\bar y_{A-}.$$

The **interaction** AB is half the difference between the effect of A when B is high and the effect of A when B is low; equivalently, it is the difference between the mean of the cells where AB $=+1$ and the mean of those where AB $=-1$. **The same rule applies to every column of the table of signs**: the effect of a column is the mean of the responses where it equals $+1$ minus the mean where it equals $-1$. With $\bar y_i$ the eight cell means and $s_i$ the sign in the column:

$$\text{effect}=\frac{1}{4}\sum_{i=1}^{8}s_i\,\bar y_i\qquad\left(\text{more generally }\frac{1}{2^{k-1}}\sum_i s_i\bar y_i\right).$$

```python hide
ybar = cells["mean"].to_numpy()
effects = {c: (S[c].to_numpy() * ybar).sum() / 4 for c in ["A", "B", "C", "AB", "AC", "BC", "ABC"]}
print("Detail for A: mean of the cells with A high =", round(ybar[S.A.to_numpy() == 1].mean(), 2),
      "; A low =", round(ybar[S.A.to_numpy() == -1].mean(), 2))
```
<!--output-->
```text
Detail for A: mean of the cells with A high = 65.11 ; A low = 57.7
```

```python hide-code
print(pd.Series(effects).round(2).to_string())
print("\ngrand mean:", round(ybar.mean(), 2))
```
<!--output-->
```text
A       7.41
B      13.46
C       3.44
AB     -5.39
AC      2.94
BC      3.19
ABC     3.44

grand mean: 61.41
```

Read the result as a sentence: "going from standard to gift packaging changes the orders by $+7.4$ on average", and so on. The effect of the **price** (B) is the largest; the interaction AB is negative: the effect of the gift packaging is weaker under promotion, exactly as in the example of 8.1.5.

> 📐 **Yates's algorithm.** Before computers, all the effects were computed with a procedure of additions and subtractions that remains elegant. Write the means in standard order $(1),a,b,ab,c,ac,bc,abc$. At each step, the new column contains first the **sums** of neighboring pairs, then their **differences** (second minus first). After $k$ steps, we obtain the "contrasts" in the order $I,A,B,AB,C,AC,BC,ABC$; we only have to divide by $2^{k-1}$ to get the effects (and by $2^k$ for the mean).

```python hide
def yates(y):
    cols, col = [np.array(y, float)], np.array(y, float)
    for _ in range(int(np.log2(len(y)))):
        col = np.concatenate([col[0::2] + col[1::2], col[1::2] - col[0::2]])
        cols.append(col)
    return np.array(cols).T

Y = yates(ybar)
names = ["I", "A", "B", "AB", "C", "AC", "BC", "ABC"]
tab = pd.DataFrame(Y, index=names, columns=["means", "step 1", "step 2", "contrast (step 3)"])
tab["effect = contrast / 4"] = tab["contrast (step 3)"] / 4
tab.loc["I", "effect = contrast / 4"] = tab.loc["I", "contrast (step 3)"] / 8       # the mean is divided by 8
```

```python hide-code
print(tab.round(2).to_string())
```
<!--output-->
```text
     means  step 1  step 2  contrast (step 3)  effect = contrast / 4
I    47.90  109.10  238.75             491.25                  61.41
A    61.20  129.65  252.50              29.65                   7.41
B    67.00  109.60    8.95              53.85                  13.46
AB   62.65  142.90   20.70             -21.55                  -5.39
C    48.65   13.30   20.55              13.75                   3.44
AC   60.95   -4.35   33.30              11.75                   2.94
BC   67.25   12.30  -17.65              12.75                   3.19
ABC  75.65    8.40   -3.90              13.75                   3.44
```

```python hide
print("\nIdentical to the effects computed above:", all(np.isclose(tab.loc[c, "effect = contrast / 4"], effects[c]) for c in effects))
```
<!--output-->
```text

Identical to the effects computed above: True
```

### 8.3.3 The link with regression, and the precision of the effects

These effects are, up to a factor of 2, the **coefficients of the regression** of the response on the columns of the table of signs (chapter 1). This is the key to **testing** them and **measuring their uncertainty**. Let us write the full model:

$$y=\beta_0+\beta_A x_A+\beta_B x_B+\beta_C x_C+\beta_{AB}x_Ax_B+\dots+\beta_{ABC}x_Ax_Bx_C+\varepsilon,\qquad x\in\{-1,+1\}.$$

> 📐 **Theorem (effects and coefficients).** In a full $2^k$ factorial design with $N$ runs in total, (i) $\widehat\beta_j=\dfrac1N\sum_i s_{ij}\,y_i$; (ii) the estimated effect is $\widehat{\text{effect}}_j=2\widehat\beta_j$; (iii) the estimators are **uncorrelated** and $\operatorname{Var}(\widehat\beta_j)=\sigma^2/N$, so
> $$\operatorname{Var}(\widehat{\text{effect}}_j)=\frac{4\sigma^2}{N},\qquad \text{standard error of an effect}=\frac{2\sigma}{\sqrt N}.$$
> *Proof.* Let $X$ be the $N\times 2^k$ matrix of the columns of the table of signs (repeated if there are several replicates). Its columns are orthogonal and each has a squared norm equal to $N$: $X^\top X=N\,I$. Least squares (chapter 1, section 1.1) gives $\widehat\beta=(X^\top X)^{-1}X^\top y=\frac1N X^\top y$, hence (i). For (ii): when $x_j$ goes from $-1$ to $+1$, the predicted response changes by $2\beta_j$ (the other terms cancel out on average thanks to orthogonality). Finally $\operatorname{Var}(\widehat\beta)=\sigma^2(X^\top X)^{-1}=\frac{\sigma^2}{N}I$: equal variances, zero covariances; and $\operatorname{Var}(2\widehat\beta_j)=4\sigma^2/N$. $\square$

Two remarkable consequences. **The precision is the same for all the effects** and depends only on the total number of runs $N$: every run serves every effect. And since the estimators are **uncorrelated**, removing one effect from the model does not change the estimates of the others. It remains to estimate $\sigma^2$: with **replicates**, we have the **pure error**, the variability between replicates of the same combination.

```python
import statsmodels.formula.api as smf

mod = smf.ols("orders ~ A * B * C", data=f3).fit()
res = pd.DataFrame({"effect": 2 * mod.params, "std error": 2 * mod.bse, "p": mod.pvalues}).drop("Intercept")
print(res.round(3))
```
<!--output-->
```text
       effect  std error      p
A       7.413       2.28  0.012
B      13.463       2.28  0.000
A:B    -5.388       2.28  0.046
C       3.437       2.28  0.170
A:C     2.937       2.28  0.234
B:C     3.188       2.28  0.200
A:B:C   3.438       2.28  0.170
```

```python hide
mod = smf.ols("orders ~ A * B * C", data=f3).fit()          # A*B*C = all main effects and interactions
N = len(f3)
res = pd.DataFrame({"effect": 2 * mod.params, "SE": 2 * mod.bse, "t": mod.tvalues, "p": mod.pvalues}).drop("Intercept")
print(res.round(3).to_string())

# pure error "by hand": deviations of the two replicates from the mean of their combination
cell_mean = f3.groupby(["A", "B", "C"])["orders"].transform("mean")
s2 = ((f3["orders"] - cell_mean) ** 2).sum() / (N - 8)
print(f"\npure error: s² = {s2:.2f} (df = {N - 8}); statsmodels: {mod.mse_resid:.2f}")
print(f"standard error of an effect = 2 s / sqrt(N) = 2 x {np.sqrt(s2):.2f} / {np.sqrt(N):.0f} = {2 * np.sqrt(s2 / N):.3f}")
```
<!--output-->
```text
       effect    SE      t      p
A       7.413  2.28  3.251  0.012
B      13.463  2.28  5.904  0.000
A:B    -5.388  2.28 -2.363  0.046
C       3.437  2.28  1.507  0.170
A:C     2.937  2.28  1.288  0.234
B:C     3.188  2.28  1.398  0.200
A:B:C   3.438  2.28  1.507  0.170

pure error: s² = 20.80 (df = 8); statsmodels: 20.80
standard error of an effect = 2 s / sqrt(N) = 2 x 4.56 / 4 = 2.280
```

The "effect" column gives back the effects computed by hand. The standard errors of the effects are **all identical**, as the theorem predicts, and equal about 2.3 orders (the pure error is $s^2=20.80$ with 8 degrees of freedom, so $s=4.56$, and $2s/\sqrt{16}=2.28$). Each effect has **1 degree of freedom** and the same kind of statistic $t=\text{effect}/\text{SE}$, with $N-8=8$ degrees of freedom (pure error). In a factorial design, the decomposition of the variance seen in 8.2 becomes crystal clear: the sum of squares of effect $j$ is $N\widehat\beta_j^{\,2}=N\cdot(\text{effect}_j/2)^2$. For example, $SS_B=725.0$ and $SS_A=219.8$, against $166.4$ for the pure error and $1{,}396.9$ in total; the analysis of variance table and this formula give the same values.

```python hide
aov = anova_lm(mod)
ss = (N * (res["effect"] / 2) ** 2).round(1)
check = pd.DataFrame({"SS (ANOVA table)": aov["sum_sq"].drop("Residual").round(1).to_numpy(),
                      "SS = N x (effect/2)²": ss.to_numpy()}, index=res.index)
print(check.to_string())
print(f"SS pure error = {aov.loc['Residual', 'sum_sq']:.1f}; SS total = {((f3['orders'] - f3['orders'].mean()) ** 2).sum():.1f}; "
      f"sum of the SS of the effects + error = {aov['sum_sq'].sum():.1f}")
```
<!--output-->
```text
       SS (ANOVA table)  SS = N x (effect/2)²
A                 219.8                 219.8
B                 725.0                 725.0
A:B               116.1                 116.1
C                  47.3                  47.3
A:C                34.5                  34.5
B:C                40.6                  40.6
A:B:C              47.3                  47.3
SS pure error = 166.4; SS total = 1396.9; sum of the SS of the effects + error = 1396.9
```

### 8.3.4 Reading the experiment: which effects matter?

At the 5% level, three effects stand out: the **price** (B), the **packaging** (A) and their **interaction** (AB). The effects of the reminder (C) and of the other interactions are too small to be told apart from the noise ($p>0.15$ for each). Let us plot the results: the **cube of means**, then the AB interaction plot.

![The eight cell means on a cube whose edges are the three factors: the highest values are on the "promotion" side (top of the cube), and the highest of all is "all high".](figures/ch08-cube-2p3.png)

```python hide
import subprocess, sys
subprocess.run([sys.executable, "build/fig_ch08.py", "cube", "rsm"], check=True)   # "cube" (8.3) and "response surface" (8.4) figures
```

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, VIOLET = "#2a78d6", "#eb6834", "#4a3aa7"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb",
                     "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb", "legend.frameon": False})

fig, ax = plt.subplots(figsize=(5.6, 3.8))
for b, name, color in [(-1, "regular price", BLUE), (1, "promotion", ORANGE)]:
    m = f3[f3["B"] == b].groupby("A")["orders"].mean()
    ax.plot([-1, 1], m.values, "o-", color=color, lw=2)
    ax.text(1.06, m.values[1], name, color=color, va="center")
ax.set_xticks([-1, 1])
ax.set_xticklabels(["standard packaging", "gift packaging"])
ax.set_xlim(-1.2, 1.9)
ax.set_ylabel("orders per week (mean)")
ax.set_title("Packaging × price interaction (means over the two reminders)")
plt.savefig("figures/ch08-interaction-AB.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Packaging × price interaction plot: the two lines are not parallel; the gift packaging clearly raises orders at the regular price, much less under promotion.](figures/ch08-interaction-AB.png)

It is the same story as in 8.1.5: the gift packaging helps **mostly when the price is regular** (in a way, it replaces the promotion); under promotion, it brings much less. The two levers are **partly interchangeable**. A decision-maker who had looked only at the main effects would have concluded "do both", without seeing that they get in each other's way a little.

**Reduced model and prediction.** Since the non-significant effects cannot be told apart from the noise, we can remove them from the model. As the estimators are uncorrelated, the remaining effects **do not change**, but the error is estimated with more degrees of freedom. We can then predict the response at each setting and choose the best one.

```python hide
red = smf.ols("orders ~ A + B + A:B", data=f3).fit()
print(red.params.round(3).to_string())
print(f"\nfull R² = {mod.rsquared:.3f}; reduced R² = {red.rsquared:.3f}; s (error) = {np.sqrt(red.mse_resid):.2f} (df {int(red.df_resid)})\n")
```
<!--output-->
```text
Intercept    61.406
A             3.706
B             6.731
A:B          -2.694

full R² = 0.881; reduced R² = 0.759; s (error) = 5.29 (df 12)
```

```python hide-code
grid = pd.DataFrame([(a, b) for b in (-1, 1) for a in (-1, 1)], columns=["A", "B"])
pred = red.get_prediction(grid).summary_frame(alpha=0.05)
grid["prediction"] = pred["mean"].round(1)
grid["95% CI of the mean"] = [f"[{lo:.1f}, {hi:.1f}]" for lo, hi in zip(pred["mean_ci_lower"], pred["mean_ci_upper"])]
print(grid.to_string(index=False))
```
<!--output-->
```text
 A  B  prediction 95% CI of the mean
-1 -1        48.3       [42.5, 54.0]
 1 -1        61.1       [55.3, 66.8]
-1  1        67.1       [61.4, 72.9]
 1  1        69.2       [63.4, 74.9]
```

The best predicted setting is "gift packaging **and** promotion" (69.2 orders), but its gain over "promotion alone" (67.1) is only 2 orders, and the two confidence intervals overlap widely: given the cost of gift packaging, the decision is not obvious. This is precisely the kind of nuanced conclusion that only an analysis with the interaction allows. (An instructive detail: the residual standard deviation goes from 4.56 in the full model to 5.29 in the reduced model, because two of the effects removed, C and BC, are **real** even though they are not significant: they then join the error. Simplifying a model is not free.)

### 8.3.5 What the experiment does not detect: the lesson of power

The model programmed to simulate these data (which we now reveal) also contained an effect of the reminder C (an effect of +4 orders) and a BC interaction (+3). The table **did not detect** them: $p=0.17$ and $p=0.20$. Absence of evidence is not evidence of absence. Let us compute the power of this design for an effect of 4 orders, with the true noise $\sigma=3.5$: the standard error of an effect is $2\sigma/\sqrt N$; under the alternative, the $t$ statistic follows a **noncentral** Student distribution with parameter $\delta=\Delta/(2\sigma/\sqrt N)$.

```python hide-code
sigma, delta_effect = 3.5, 4.0
rows = []
for r in (1, 2, 3, 4, 6):
    N_r = 8 * r
    dof = N_r - 8 if r > 1 else None
    if dof is None:                                    # no replication: no pure error; see 8.3.6
        rows.append((r, N_r, None, 2 * sigma / np.sqrt(N_r), None))
        continue
    se = 2 * sigma / np.sqrt(N_r)
    threshold = stats.t.ppf(0.975, dof)
    power = stats.nct.sf(threshold, dof, delta_effect / se) + stats.nct.cdf(-threshold, dof, delta_effect / se)
    rows.append((r, N_r, dof, se, power))
tab = pd.DataFrame(rows, columns=["replicates r", "runs N = 8 r", "pure error df", "SE of an effect", "power (effect = 4)"])
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
 replicates r  runs N = 8 r  pure error df  SE of an effect  power (effect = 4)
            1             8            NaN            2.475                 NaN
            2            16            8.0            1.750               0.520
            3            24           16.0            1.429               0.748
            4            32           24.0            1.237               0.873
            6            48           40.0            1.010               0.971
```

Without replication ($r=1$), there is no pure error, so no test at all (the cell stays empty). With two replicates, the power to detect an effect of 4 orders is only **52%**, a little over half: the experiment therefore had roughly one chance in two of missing an effect that is real and far from negligible. It would have taken **four replicates** (32 weeks) to exceed 80% (87%), since three give only 75%. This is the experimenter's constant trade-off: *more factors and few replicates* (we spot the large effects) or *fewer factors and more replicates* (we spot the small ones). The next section shows how to get more from fewer runs.

### 8.3.6 Without replication: the $2^4$ design and the half-normal plot

Replicates are expensive. When we test more factors (say four: we add **D**, a personalized message), the $2^4$ design has only $16$ runs, **without replication**. It estimates $15$ effects (4 main effects, 6 two-factor interactions, 4 three-factor and 1 four-factor) with $16$ runs: no degrees of freedom are left for the pure error. How can we test? We rely on a principle drawn from experience, observed in the vast majority of studies:

> 💡 **The effect sparsity principle.** Among many possible effects, **few are really active**, and high-order interactions (three factors or more) are almost always negligible. The *inactive* effects are therefore **estimates of pure noise**: they scatter around 0 following a normal distribution with a common standard deviation. We only have to spot the ones that stray from it.

The first idea is the **half-normal plot**. We sort the absolute values of the $m$ effects in increasing order $|c|_{(1)}\le\dots\le|c|_{(m)}$ and compare them with the quantiles expected for the absolute value of a normal variable: $z_i=\Phi^{-1}\left(0.5+0.5\,\dfrac{i-0.5}{m}\right)$. If **all** the effects were noise, the points would line up on a straight line through the origin with slope $\sigma_c$ (the standard error of an effect). The **active** effects leave the line, upward.

The second idea, **Lenth's method**, puts numbers on this intuition without an error model. Let $c_j$ be the $m$ estimated effects:

- $s_0=1.5\times\operatorname{median}|c_j|$, a first estimate of the standard deviation of the noise (robust: the median ignores the few active effects);
- $\text{PSE}=1.5\times\operatorname{median}\{|c_j|:\ |c_j|<2.5\,s_0\}$, the "**pseudo standard error**" obtained after setting aside the obviously active effects;
- the **margin of error** $\text{ME}=t_{0.975;\,d}\times\text{PSE}$ with $d=m/3$, and the **simultaneous** margin $\text{SME}=t_{\gamma;\,d}\times\text{PSE}$ with $\gamma=\dfrac{1+0.95^{1/m}}{2}$, which accounts for the fact that we test $m$ effects at once.

An effect whose absolute value exceeds the SME is declared active (the ME is more permissive).

```python hide
g = pd.read_csv("data/ch08-factorial-2p4.csv")
mod4 = smf.ols("orders ~ A * B * C * D", data=g).fit()
eff = (2 * mod4.params).drop("Intercept")
eff.index = [c.replace(":", "") for c in eff.index]
print("Number of effects estimated:", len(eff), "; error df:", int(mod4.df_resid), "(none: saturated model)\n")

abs_eff = eff.abs().sort_values()
m = len(abs_eff)
s0 = 1.5 * np.median(abs_eff)
pse = 1.5 * np.median(abs_eff[abs_eff < 2.5 * s0])
d = m / 3
ME = stats.t.ppf(0.975, d) * pse
SME = stats.t.ppf((1 + 0.95 ** (1 / m)) / 2, d) * pse
print(f"s0 = {s0:.3f}   PSE = {pse:.3f}   ME = {ME:.2f}   SME = {SME:.2f}\n")
tab = pd.DataFrame({"effect": eff[abs_eff.index].round(2), "|effect|": abs_eff.round(2), "active (|effect| > SME)": abs_eff > SME})
print(tab.iloc[::-1].head(8).to_string())
```
<!--output-->
```text
Number of effects estimated: 15 ; error df: 0 (none: saturated model)

s0 = 1.012   PSE = 0.900   ME = 2.31   SME = 4.70

     effect  |effect|  active (|effect| > SME)
B     12.20     12.20                     True
A      9.53      9.53                     True
AB    -5.68      5.68                     True
D      5.20      5.20                     True
ABC    1.30      1.30                    False
ACD   -1.10      1.10                    False
ABD   -0.92      0.92                    False
CD    -0.67      0.67                    False
```

```python hide
z = stats.norm.ppf(0.5 + 0.5 * (np.arange(1, m + 1) - 0.5) / m)
fig, ax = plt.subplots(figsize=(6.4, 4.4))
active = abs_eff > SME
ax.scatter(z[~active], abs_eff[~active], color=BLUE, s=34, zorder=3, label="effects compatible with noise")
ax.scatter(z[active], abs_eff[active], color=ORANGE, s=44, zorder=4, label="active effects (> SME)")
ax.plot([0, z.max()], [0, pse * z.max()], color="#898781", lw=1.2, label="noise line (slope = PSE)")
ax.axhline(SME, color=VIOLET, ls="--", lw=1)
ax.text(0.05, SME + 0.25, f"SME = {SME:.1f}", color=VIOLET, fontsize=8)
for zi, a, name in zip(z[active], abs_eff[active], abs_eff.index[active]):
    ax.annotate(name, (zi, a), xytext=(6, -2), textcoords="offset points", fontsize=9, color="#0b0b0b")
ax.set_xlabel("theoretical half-normal quantile")
ax.set_ylabel("estimated |effect| (orders)")
ax.set_title("Half-normal plot of the 15 effects of the 2⁴ design")
ax.legend(loc="upper left", fontsize=8)
plt.savefig("figures/ch08-half-normal.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Half-normal plot of the 15 effects of an unreplicated 2⁴ design: eleven points follow the noise line near the origin, four active points (B, A, AB and D) clearly leave it and exceed the SME threshold.](figures/ch08-half-normal.png)

On these data, $s_0=1.01$, $\text{PSE}=0.90$, $\text{ME}=2.31$ and $\text{SME}=4.70$. The plot shows eleven points lined up on the noise line and four that leave it: **B, A, AB and D** (effects of 12.2, 9.5, −5.7 and 5.2 against an SME of 4.7). Note that D, at 5.2, exceeds the SME only just: with slightly stronger noise, it could have gone unnoticed. The other eleven, including all the interactions of order 3 and 4, cannot be told apart from the noise. This result is confirmed by a regression on the active effects alone, handing the degrees of freedom "freed" by the 11 removed effects over to the **error**: we get $s=1.45$ with 11 degrees of freedom, $R^2=0.981$, and four effects that are all significant ($p<0.001$).

```python hide
red4 = smf.ols("orders ~ A + B + A:B + D", data=g).fit()
t4 = pd.DataFrame({"effect": 2 * red4.params, "SE": 2 * red4.bse, "p": red4.pvalues}).drop("Intercept")
print(t4.round(3).to_string())
print(f"s = {np.sqrt(red4.mse_resid):.2f} with {int(red4.df_resid)} df; R² = {red4.rsquared:.3f}")
```
<!--output-->
```text
     effect     SE    p
A     9.525  0.727  0.0
B    12.200  0.727  0.0
A:B  -5.675  0.727  0.0
D     5.200  0.727  0.0
s = 1.45 with 11 df; R² = 0.981
```

> ⚠️ **Caution.** This approach **searches** for the active effects in the data: the tests that follow are therefore a little optimistic (we chose the effects *because they were large*). Lenth's method controls this bias with the SME; the final regression does not. An unreplicated design must be **confirmed** with a few extra runs at the chosen setting.

### 8.3.7 What the data were hiding

Let us reveal the truth (`build/data_ch08.py`).

- **$2^3$ design**: in coded units, $y=60+4A+6B+2C-2.5AB+1.5BC$, so the **effects** are $8$ (A), $12$ (B), $4$ (C), $-5$ (AB), $3$ (BC) and $0$ for AC and ABC, with a noise standard deviation of $\sigma=3.5$. The experiment did find the three largest effects (A, B, AB), with estimates close to the true values ($7.4$ for 8, $13.5$ for 12, $-5.4$ for $-5$), and **missed** C and BC, which are too small to be seen through the noise with 16 runs. It also produced two "effects" (AC and ABC, at about 3) that do not exist: at roughly 1.3 to 1.5 standard errors from zero (the standard error of an effect is 2.3), these are ordinary sampling fluctuations, and indeed they did not pass the significance threshold.
- **$2^4$ design**: $y=60+4A+6B-3AB+2.5D$, so the effects are $8$, $12$, $-6$ and $5$; the other 11 effects are 0. Lenth's method recovered **exactly** the four active effects, without inventing a single one, with estimates close to the truth ($9.5$, $12.2$, $-5.7$, $5.2$) and noise that was lower this time, $\sigma=1.5$.

> ✅ **Key takeaways.**
> - A full $2^k$ factorial design tests all the combinations and estimates **all** the effects (main effects and interactions) with **all** the runs.
> - Coded in $\pm1$, the design is **orthogonal**: $X^\top X=N\,I$; effect $=2\times$ regression coefficient, and **all the effects have the same standard error** $2\sigma/\sqrt N$ and are uncorrelated.
> - The effects are computed by hand (**contrasts**, **Yates's** algorithm) and tested by regression with the **pure error** of the replicates.
> - **Interactions** are read on the **interaction plot** and the **cube**; do not talk about a main effect when the interaction dominates.
> - Without replication, the **half-normal plot** and **Lenth's method** spot the active effects by relying on **effect sparsity**.
> - A non-significant test does not prove that there is no effect: compute the **power** of the design for the effect that matters.

> 📒 **Practice.** Workbook, chapter 8: applications 8.7 and 8.8, exercises 8.6 to 8.8 and 8.13.
