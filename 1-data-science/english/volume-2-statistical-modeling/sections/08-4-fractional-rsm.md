## 8.4 Fractional designs and response surfaces

> 💡 **Intuition.** The full factorial design is generous: $2^k$ runs for $k$ factors. But the number of runs doubles with every factor added, whereas most high-order interactions are negligible. A **fractional design** carries out only a well-chosen **fraction** ($\tfrac12$, $\tfrac14$…) of the combinations, **accepting that some effects will be confounded** with each other: we save runs by giving up on telling apart effects that we consider small anyway. The second half of the section has another goal: no longer to *spot the factors that matter*, but to **find the best setting** of two continuous factors, with **response surfaces**.

### 8.4.1 The problem: $2^k$ explodes

How many effects does a full design contain, and of what order?

```python hide-code
import numpy as np
import pandas as pd
from math import comb
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

rows = []
for k in (3, 4, 5, 7):
    orders_k = [comb(k, j) for j in range(1, k + 1)]
    rows.append({"factors k": k, "runs 2^k": 2 ** k, "main": orders_k[0], "2-factor interactions": orders_k[1],
                 "order 3": orders_k[2], "order 4 and up": sum(orders_k[3:]), "total effects": sum(orders_k)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 factors k  runs 2^k  main  2-factor interactions  order 3  order 4 and up  total effects
         3         8     3                      3        1               0              7
         4        16     4                      6        4               1             15
         5        32     5                     10       10               6             31
         7       128     7                     21       35              64            127
```

With 7 factors, a full design requires **128 runs** to estimate 127 effects, of which **only 7** are main effects and **21** are two-factor interactions: the other $99$ are interactions of order 3 or more, almost always negligible in practice. This is a huge waste. The **hierarchy principle** says that main effects are more important than two-factor interactions, which are themselves more important than three-factor ones, and so on. Together with the sparsity principle (8.3.6), it justifies **sacrificing the high-order interactions**. The cost is also very concrete: at one run per week, 128 runs mean more than two years of experiment, during which the context (material prices, competition, seasons) will have had time to change. One more reason not to pay for runs that serve only to measure interactions of order 5, 6 or 7 that we know to be practically zero.

### 8.4.2 A half-fraction: the $2^{4-1}$ design

Let us go back to the four factors of the $2^4$ experiment of 8.3.6 (A packaging, B price, C reminder, D personalized message), but suppose the owner could only make **8 runs** instead of 16. How should we choose 8 combinations out of 16?

Build a full $2^3$ design on A, B, C, and **define D as the product** $D=ABC$: the column of D is no longer free, it is **imposed** by the other three. This is the **generator** of the fraction. Multiplying both sides by $D$ gives the **defining relation**:
$$D=ABC\ \Longrightarrow\ D\cdot D=ABC\cdot D\ \Longrightarrow\ I=ABCD,$$
since $D\cdot D=I$ (the product of a $\pm1$ column with itself is $+1$). The whole confounding structure follows from this single relation.

> 📐 **Confounding (aliases).** If $I=ABCD$, then multiplying an effect by $ABCD$ gives the effect confounded with it: $A=A\cdot ABCD=BCD$, $B=ACD$, $C=ABD$, $D=ABC$, and for the two-factor interactions, $AB=CD$, $AC=BD$, $AD=BC$. The columns of these effects in the table of signs are **identical** over the 8 runs: it is mathematically impossible to tell them apart. The contrast computed on the column of A therefore estimates **the sum** $A+BCD$; if the three-factor interaction $BCD$ is negligible (this is the hierarchy assumption), it is indeed the effect of A.

Let us check this numerically, then use the **real** experiment: among the 16 runs of 8.3.6, we keep only the 8 for which $ABCD=+1$ (exactly the fraction defined by $I=ABCD$) and compare the estimated effects with those of the full design.

```python hide
def design_2k(k):
    return np.array([[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)])

X = design_2k(3)
A, B, C = X.T
D = A * B * C
print("column A = column BCD:", np.array_equal(A, B * C * D), "| AB = CD:", np.array_equal(A * B, C * D),
      "| AC = BD:", np.array_equal(A * C, B * D), "| AD = BC:", np.array_equal(A * D, B * C))

g = pd.read_csv("data/ch08-factorial-2p4.csv")
full = (2 * smf.ols("orders ~ A * B * C * D", data=g).fit().params).drop("Intercept")
half = g[g.A * g.B * g.C * g.D == 1]                       # the half-fraction I = ABCD: 8 runs out of 16
mod_half = smf.ols("orders ~ A * B * C", data=half).fit()           # 8 runs, 8 parameters: saturated model
eff_half = (2 * mod_half.params).drop("Intercept")
alias_sum = {"A": ["A", "B:C:D"], "B": ["B", "A:C:D"], "C": ["C", "A:B:D"], "A:B": ["A:B", "C:D"],
             "A:C": ["A:C", "B:D"], "B:C": ["B:C", "A:D"], "A:B:C": ["A:B:C", "D"]}
alias_names = {"A": "A + BCD", "B": "B + ACD", "C": "C + ABD", "A:B": "AB + CD", "A:C": "AC + BD", "B:C": "BC + AD", "A:B:C": "ABC + D"}
tab = pd.DataFrame({"contrast estimates": [alias_names[i] for i in eff_half.index],
                    "half-fraction (8 runs)": eff_half.round(2).to_numpy(),
                    "sum of the 2 full-design effects": [round(sum(full[e] for e in alias_sum[i]), 2) for i in eff_half.index]},
                   index=eff_half.index)
print()
print(len(half), "runs kept out of", len(g))
```
<!--output-->
```text
column A = column BCD: True | AB = CD: True | AC = BD: True | AD = BC: True

8 runs kept out of 16
```

```python hide-code
print(tab.to_string())
```
<!--output-->
```text
      contrast estimates  half-fraction (8 runs)  sum of the 2 full-design effects
A                A + BCD                    9.00                              9.00
B                B + ACD                   11.10                             11.10
A:B              AB + CD                   -6.35                             -6.35
C                C + ABD                   -1.20                             -1.20
A:C              AC + BD                   -0.45                             -0.45
B:C              BC + AD                    0.15                              0.15
A:B:C            ABC + D                    6.50                              6.50
```

```python hide
print("\nEffects of the full design (16 runs) as a reminder:", full[["A", "B", "A:B", "D"]].round(2).to_dict())
```
<!--output-->
```text

Effects of the full design (16 runs) as a reminder: {'A': 9.53, 'B': 12.2, 'A:B': -5.68, 'D': 5.2}
```

Each row of the half-fraction estimates **the sum** of two effects, and the comparison confirms it **exactly**: to the nearest hundredth, the estimate obtained with 8 runs equals the sum of the two corresponding effects of the full design. (It can be proved: on the fraction, $A=BCD$, so
$$\sum_{\text{half}}A\,y=\tfrac12\left(\sum_{\text{all}}A\,y+\sum_{\text{all}}BCD\,y\right),$$
which gives $\hat\ell_A=\hat A+\widehat{BCD}$.) Since the three-factor interactions are almost zero, the estimates of A, B and D (the "ABC + D" row) are close to those of the full design: with 8 runs instead of 16, we would have drawn the same conclusions. (The "AB + CD" contrast alone cannot tell us that it is AB rather than CD: **knowledge of the field**, or an additional experiment, settles the matter.)

### 8.4.3 Resolution: measuring the quality of a fraction

In $I=ABCD$, the only "word" has **4 letters**. The **resolution** of a fractional design is the **length of the shortest word** in its defining relation, written in Roman numerals. It sums up what is confounded with what:

| Resolution | Shortest word | Main effects are confounded with… | Two-factor interactions are confounded with… |
|---|---|---|---|
| **III** | 3 letters | two-factor interactions | main effects |
| **IV** | 4 letters | three-factor interactions | **each other** |
| **V** | 5 letters | four-factor interactions | three-factor interactions |

> 📐 **Why the length of the shortest word?** An effect with $j$ letters is confounded with the product of this effect and each word $w$ of the relation. This product has at least $|j - \ell|$ letters, where $\ell$ is the length of $w$, and at most $j+\ell$. With a word of $\ell$ letters, a main effect ($j=1$) is therefore confounded with an effect of order at least $\ell-1$, and a two-factor interaction with an effect of order at least $\ell-2$. The larger $\ell$ is, the more the confounding involves effects of high order, hence negligible ones. This gives the rule of choice: **for a given number of runs, look for the highest resolution**.

A half-fraction of resolution IV ($2^{4-1}$ with $I=ABCD$) is an excellent compromise: the main effects are free of any two-factor interaction.

### 8.4.4 More fractional still: the $2^{5-2}$ design and the confounding trap

For five factors, a full design requires 32 runs. A design with only **8 runs** is possible: start from the full $2^3$ design in A, B, C and **define two more factors** by $D=AB$ and $E=AC$. This is a $2^{5-2}$ design (a quarter fraction). The defining relations are $I=ABD$ and $I=ACE$, and **their product** $ABD\cdot ACE=A^2BCDE=BCDE$ is also a relation:
$$I=ABD=ACE=BCDE.$$
The shortest word has 3 letters: **resolution III**. Let us compute the whole confounding structure with a program: an effect is confounded with its product with each word, and the product of two sets of letters is their **symmetric difference** (the shared letters cancel because $L^2=I$).

```python hide
def product(u, v):
    return "".join(sorted(set(u) ^ set(v)))          # shared letters cancelled

words = ["ABD", "ACE", "BCDE"]
all_effects = ["A", "B", "C", "D", "E", "AB", "AC", "AD", "AE", "BC", "BD", "BE", "CD", "CE", "DE", "ABC", "ABD", "ABE",
               "ACD", "ACE", "ADE", "BCD", "BCE", "BDE", "CDE", "ABCD", "ABCE", "ABDE", "ACDE", "BCDE", "ABCDE"]
classes = {}
for e in all_effects:
    alias_class = tuple(sorted({e} | {product(e, w) for w in words}, key=lambda s: (len(s), s)))
    classes[alias_class] = classes.get(alias_class, 0) + 1
```

```python hide-code
print(len(all_effects), "possible effects, spread over", len(classes), "alias classes (8 runs = 7 contrasts + the mean):\n")
for c in sorted(classes, key=lambda c: (len(c[0]), c[0])):
    print("  " + " = ".join(x or "I" for x in c))
```
<!--output-->
```text
31 possible effects, spread over 8 alias classes (8 runs = 7 contrasts + the mean):

  I = ABD = ACE = BCDE
  A = BD = CE = ABCDE
  B = AD = CDE = ABCE
  C = AE = BDE = ABCD
  D = AB = BCE = ACDE
  E = AC = BCD = ABDE
  BC = DE = ABE = ACD
  BE = CD = ABC = ADE
```

Each row is an **alias class**: the effects on the same row cannot be told apart. The first row groups the three words of the defining relation with the **grand mean** $I$: these three interactions are indistinguishable from the constant. Note that the main effects are confounded with two-factor interactions (for example $D=AB$: factor D is perfectly confounded with the interaction of A and B). This is the weakness of resolution III, and here is what it means in practice.

> ⚠️ **An instructive simulation.** Suppose the truth is as follows: A has an effect of $+6$, B of $+4$, **A and B have an interaction of $+8$**, and **D has no effect**. (We know this because we are simulating; in real life, we do not.) We carry out the 8 runs of the $2^{5-2}$ design.

```python hide-code
rng = np.random.default_rng(87)
A, B, C = design_2k(3).T
D, E = A * B, A * C                                           # generators of the fraction
truth = lambda A, B, C, D, E: 50 + 3 * A + 2 * B + 4 * A * B          # effects: A = 6, B = 4, AB = 8, everything else 0
y = truth(A, B, C, D, E) + rng.normal(0, 0.8, 8)

contrasts = {"A": A, "B": B, "C": C, "D (= AB)": D, "E (= AC)": E, "BC (= DE)": B * C, "ABC (= CD = BE)": A * B * C}
estimates = {name: (col * y).sum() / 4 for name, col in contrasts.items()}
print(pd.Series(estimates).round(2).to_string())
```
<!--output-->
```text
A                  5.95
B                  4.76
C                 -0.56
D (= AB)           8.17
E (= AC)          -0.23
BC (= DE)          0.09
ABC (= CD = BE)   -0.51
```

The table announces an "effect of D" of about **8** (the D column, which is also the AB column, picks up the real interaction), although **D has no effect**! An analyst who assumes that interactions are negligible would conclude "the personalized message brings in 8 more orders", and would be wrong. This is the danger of resolution III: we can trust it only if we are certain that there are no two-factor interactions.

**The remedy: the *fold-over*.** We carry out a **second series of 8 runs**, **reversing all the signs** of the design ($A\to-A$, etc.). The words of odd length in the defining relation change sign from one block to the other and disappear from the combined design; only $I=BCDE$ remains: we get a **resolution IV design with 16 runs**, in which the main effects are separated from all the two-factor interactions.

```python hide
X1 = design_2k(3)
block1 = pd.DataFrame({"A": X1[:, 0], "B": X1[:, 1], "C": X1[:, 2]})
block2 = -block1                                              # fold-over: all signs reversed
plan = pd.concat([block1.assign(block=1), block2.assign(block=2)], ignore_index=True)
plan["D"] = np.where(plan.block == 1, plan.A * plan.B, -plan.A * plan.B)
plan["E"] = np.where(plan.block == 1, plan.A * plan.C, -plan.A * plan.C)
# check: over the 16 runs, only the relation BCDE = + 1 remains
print("BCDE = +1 on all runs:", bool((plan.B * plan.C * plan.D * plan.E == 1).all()),
      "| ABD = +1:", bool((plan.A * plan.B * plan.D == 1).all()), "| ACE = +1:", bool((plan.A * plan.C * plan.E == 1).all()))

plan["y"] = truth(plan.A, plan.B, plan.C, plan.D, plan.E) + rng.normal(0, 0.8, 16)
formula = "y ~ A + B + C + D + E + A:B + A:C + A:D + A:E + B:C + B:D + B:E"        # BC=DE, BD=CE, BE=CD remain confounded in pairs
fo = smf.ols(formula, data=plan).fit()
t = pd.DataFrame({"effect": 2 * fo.params, "p": fo.pvalues}).drop("Intercept")
print()
print(t.round(3).to_string())
print(f"\n(error df: {int(fo.df_resid)}; s = {np.sqrt(fo.mse_resid):.2f})")
```
<!--output-->
```text
BCDE = +1 on all runs: True | ABD = +1: False | ACE = +1: False

     effect      p
A     6.157  0.001
B     3.624  0.004
C     0.337  0.490
D    -0.098  0.834
E    -0.107  0.820
A:B   8.082  0.000
A:C   0.686  0.209
A:D  -0.381  0.441
A:E  -0.223  0.640
B:C  -0.329  0.500
B:D  -0.281  0.560
B:E  -0.780  0.167

(error df: 3; s = 0.86)
```

After the fold-over, the effect of **D** is close to zero and that of the **AB** interaction reappears (about 8): the two, which were confounded in the 8-run design, are now distinct. We paid 8 extra runs to remove the ambiguity. In practice, we carry out the fold-over **only if** the first series leaves a doubt about an important effect.

### 8.4.5 Optimizing a setting: response surfaces

So far, we were looking for *which* factors matter. Here is another question: **which setting gives the best response?** The owner fires ceramics in a kiln and wants to maximize the **percentage of defect-free pieces**. There are two continuous settings: the **temperature** (around 1,000 °C) and the **duration** (around 6 hours). **Response surface methodology** proceeds in steps:

1. a two-level factorial design **with center points**, to detect whether the response is a **flat** surface (first-order model) or a **curved** one;
2. if the surface is flat, follow the **path of steepest ascent** (the direction of the gradient) until the response stops rising;
3. near the optimum, the surface is **curved**: fit a **second-order** (quadratic) model with a suitable design, the **central composite design**, then look for its peak.

We work in **coded units**: $x_1=(\text{temperature}-1000)/40$ and $x_2=\text{duration}-6$, so that the center is $(0,0)$ and the corners of the square are at $\pm1$. Here is the central composite design that was carried out: 4 **factorial** points $(\pm1,\pm1)$, 4 **axial** points $(\pm\sqrt2,0)$ and $(0,\pm\sqrt2)$, and **5 replicates of the center point**, or 13 runs.

```python hide
cc = pd.read_csv("data/ch08-ccd-firing.csv")
print(cc.sort_values("run_order").to_string(index=False))
```
<!--output-->
```text
 run_order      x1      x2  temperature_C  duration_h  success
         1  0.0000  0.0000         1000.0        6.00     85.5
         2 -1.0000 -1.0000          960.0        5.00     73.8
         3  1.0000 -1.0000         1040.0        5.00     73.0
         4 -1.0000  1.0000          960.0        7.00     69.9
         5  0.0000  0.0000         1000.0        6.00     84.0
         6 -1.4142  0.0000          943.4        6.00     71.4
         7  1.0000  1.0000         1040.0        7.00     79.8
         8  1.4142  0.0000         1056.6        6.00     81.2
         9  0.0000  0.0000         1000.0        6.00     83.0
        10  0.0000  0.0000         1000.0        6.00     84.0
        11  0.0000  1.4142         1000.0        7.41     72.1
        12  0.0000 -1.4142         1000.0        4.59     70.9
        13  0.0000  0.0000         1000.0        6.00     82.5
```

> 💡 **Why these points?** A two-level design cannot estimate the **quadratic** terms $x_1^2$ and $x_2^2$: $(\pm1)^2=1$ at every point, so the column is constant. The **axial** ($\pm\sqrt2$) and **center** (0) points provide more levels of each factor, which makes it possible to estimate them. The **center replicates** are used to estimate the **pure error**, and therefore to test the quality of the fit. The choice $\alpha=\sqrt2=\sqrt[4]{n_{\text{fact}}}$ makes the design **rotatable**: the precision of the prediction depends only on the distance from the center, not on the direction.

**Step 1: is there any curvature?** With only the factorial and center points, we compare the mean of the factorial points with that of the center: if the surface were flat, they would be equal on average. The standard deviation is estimated from the 5 center replicates.

```python hide
center = cc[(cc.x1 == 0) & (cc.x2 == 0)]
fact = cc[(cc.x1.abs() == 1) & (cc.x2.abs() == 1)]
ss_pe = ((center.success - center.success.mean()) ** 2).sum()
df_pe = len(center) - 1
s_pe = np.sqrt(ss_pe / df_pe)
curvature = fact.success.mean() - center.success.mean()
se_c = s_pe * np.sqrt(1 / len(fact) + 1 / len(center))
t_c = curvature / se_c
print(f"factorial mean = {fact.success.mean():.2f}; center mean = {center.success.mean():.2f}; difference = {curvature:.2f}")
print(f"pure error: s = {s_pe:.2f} ({df_pe} df); t = {t_c:.2f}; p = {2 * stats.t.sf(abs(t_c), df_pe):.4f}")
b1 = (fact.x1 * fact.success).sum() / len(fact)
b2 = (fact.x2 * fact.success).sum() / len(fact)
print(f"first-order slopes (factorial points): b1 = {b1:.2f}, b2 = {b2:.2f}")
```
<!--output-->
```text
factorial mean = 74.12; center mean = 83.80; difference = -9.67
pure error: s = 1.15 (4 df); t = -12.53; p = 0.0002
first-order slopes (factorial points): b1 = 2.27, b2 = 0.72
```

The center is **clearly above** the mean of the corners (83.8% of defect-free pieces at the center against 74.1% at the corners; with the pure error estimated from the 5 replicates, $s=1.15$, the statistic is $t=-12.5$ and $p=0.0002$): the response is **curved**, and a flat model would be wrong. This test proves curvature only; the analysis in 8.4.7 will confirm that there really is a **peak** inside the region. There is no need to follow a path of steepest ascent: we are probably already near the optimum, and we need a curved model.

### 8.4.6 Fitting the quadratic model

The second-order model for two factors is
$$y=\beta_0+\beta_1x_1+\beta_2x_2+\beta_{11}x_1^2+\beta_{22}x_2^2+\beta_{12}x_1x_2+\varepsilon.$$
It is a **linear regression** (linear in the $\beta$s) on six columns: the least squares of chapter 1 applies as is.

```python
import statsmodels.formula.api as smf

q = smf.ols("success ~ x1 + x2 + I(x1**2) + I(x2**2) + x1:x2", data=cc).fit()
print(q.params.round(2))
```
<!--output-->
```text
Intercept     83.80
x1             2.87
x2             0.57
I(x1 ** 2)    -3.69
I(x2 ** 2)    -6.09
x1:x2          2.68
dtype: float64
```

```python hide
q = smf.ols("success ~ x1 + x2 + I(x1**2) + I(x2**2) + x1:x2", data=cc).fit()
names = {"Intercept": "β0", "x1": "β1 (x1)", "x2": "β2 (x2)", "I(x1 ** 2)": "β11 (x1²)", "I(x2 ** 2)": "β22 (x2²)", "x1:x2": "β12 (x1 x2)"}
coef = pd.DataFrame({"estimate": q.params, "SE": q.bse, "t": q.tvalues, "p": q.pvalues}).rename(index=names)
print(coef.round(3).to_string())
print(f"\nR² = {q.rsquared:.3f}; adjusted R² = {q.rsquared_adj:.3f}; s = {np.sqrt(q.mse_resid):.2f} ({int(q.df_resid)} df)")
```
<!--output-->
```text
             estimate     SE        t      p
β0             83.800  0.490  170.916  0.000
β1 (x1)         2.870  0.388    7.404  0.000
β2 (x2)         0.575  0.388    1.482  0.182
β11 (x1²)      -3.694  0.416   -8.886  0.000
β22 (x2²)      -6.094  0.416  -14.660  0.000
β12 (x1 x2)     2.675  0.548    4.880  0.002

R² = 0.980; adjusted R² = 0.966; s = 1.10 (7 df)
```

The quadratic terms and the product $x_1x_2$ are significant ($p<0.01$); the linear effect of $x_2$ is not ($p=0.18$). The model explains $R^2=98.0\%$ of the variability, with a residual standard deviation $s=1.10$ on 7 degrees of freedom. We **keep** this term anyway: by the hierarchy principle, we do not remove a first-order term if higher-order terms that contain it ($x_2^2$, $x_1x_2$) are in the model (removing $\beta_2$ would amount to imposing that, at $x_1=0$, the best duration is exactly $x_2=0$, a constraint that depends on the origin chosen for the coding).

**Is the model adequate?** With the center replicates, we can split the residual into **pure error** (variability between replicates) and **lack of fit** (systematic gap between the model and the means of the points):
$$SS_{\text{residual}}=SS_{\text{pure}}+SS_{\text{lack}},\qquad F=\frac{SS_{\text{lack}}/(\text{df}_{\text{res}}-\text{df}_{\text{pure}})}{SS_{\text{pure}}/\text{df}_{\text{pure}}}.$$
If $F$ is large, the quadratic model is not enough (we would need a higher order or another scale).

```python hide
ss_lack, df_lack = q.ssr - ss_pe, q.df_resid - df_pe
F_lack = (ss_lack / df_lack) / (ss_pe / df_pe)
print(f"SS residual = {q.ssr:.2f} = SS pure error {ss_pe:.2f} ({df_pe} df) + SS lack of fit {ss_lack:.2f} ({int(df_lack)} df)")
print(f"lack-of-fit F = {F_lack:.2f}; p = {stats.f.sf(F_lack, df_lack, df_pe):.3f}")
```
<!--output-->
```text
SS residual = 8.41 = SS pure error 5.30 (4 df) + SS lack of fit 3.11 (3 df)
lack-of-fit F = 0.78; p = 0.562
```

No detectable lack of fit ($F=0.78$, $p=0.56$): the quadratic model describes the surface properly over the region studied. (Beware: with only 4 degrees of freedom of pure error, this test has little power; it is a safeguard, not a proof.)

### 8.4.7 Finding the optimum: stationary point and canonical analysis

Let us write the fitted model in matrix form, with $x=(x_1,x_2)^\top$, $b=(\beta_1,\beta_2)^\top$ and the symmetric matrix of the quadratic terms:
$$\hat y=\beta_0+b^\top x+x^\top Bx,\qquad B=\begin{pmatrix}\beta_{11}&\beta_{12}/2\\ \beta_{12}/2&\beta_{22}\end{pmatrix}.$$

> 📐 **Stationary point.** The gradient of $\hat y$ is $b+2Bx$ (volume I, section 1.2 for the gradient, and section 1.3 for optimization). It vanishes at the point
> $$x_s=-\tfrac12B^{-1}b,\qquad \hat y_s=\beta_0+\tfrac12\,b^\top x_s.$$
> (Indeed, $Bx_s=-b/2$, so $x_s^\top Bx_s=-b^\top x_s/2$, and $\hat y_s=\beta_0+b^\top x_s-b^\top x_s/2$.) The nature of this point can be read from the **eigenvalues** of $B$ (volume I, section 1.1.3): the Hessian of $\hat y$ is $2B$. If **all** the eigenvalues are **negative**, $x_s$ is a **maximum**; if all are **positive**, a minimum; if the signs are **mixed**, a **saddle point**, which is not an optimum. The **eigenvectors** give the axes of the surface: along the axis whose eigenvalue is smallest in absolute value, the response changes little (a "**ridge**": several settings give almost the same result).

```python hide
p = q.params
b = np.array([p["x1"], p["x2"]])
B = np.array([[p["I(x1 ** 2)"], p["x1:x2"] / 2], [p["x1:x2"] / 2, p["I(x2 ** 2)"]]])
xs = -0.5 * np.linalg.solve(B, b)
ys = p["Intercept"] + 0.5 * b @ xs
lam, vecs = np.linalg.eigh(B)

print(f"stationary point (coded): x1 = {xs[0]:.3f}, x2 = {xs[1]:.3f}; distance from the center = {np.linalg.norm(xs):.2f} (region: up to {np.sqrt(2):.2f})")
print(f"in natural units: temperature = {1000 + 40 * xs[0]:.0f} °C, duration = {6 + xs[1]:.2f} h")
print(f"predicted response at the peak: {ys:.2f}%")
print(f"eigenvalues of B: {lam.round(2)} -> {'maximum' if (lam < 0).all() else 'minimum' if (lam > 0).all() else 'saddle point'}")
for l, v in zip(lam, vecs.T):
    print(f"  eigenvalue {l:6.2f}: axis ({v[0]:+.2f}, {v[1]:+.2f}); "
          f"loss of {abs(l):.2f} points per unit² of distance from the peak along this axis")

new_point = pd.DataFrame({"x1": [xs[0]], "x2": [xs[1]]})
pred = q.get_prediction(new_point).summary_frame(alpha=0.05)
print(f"\n95% CI of the mean response at the peak: [{pred['mean_ci_lower'][0]:.1f}, {pred['mean_ci_upper'][0]:.1f}]")
print(f"95% prediction interval for a new run: [{pred['obs_ci_lower'][0]:.1f}, {pred['obs_ci_upper'][0]:.1f}]")
```
<!--output-->
```text
stationary point (coded): x1 = 0.441, x2 = 0.144; distance from the center = 0.46 (region: up to 1.41)
in natural units: temperature = 1018 °C, duration = 6.14 h
predicted response at the peak: 84.47%
eigenvalues of B: [-6.69 -3.1 ] -> maximum
  eigenvalue  -6.69: axis (-0.41, +0.91); loss of 6.69 points per unit² of distance from the peak along this axis
  eigenvalue  -3.10: axis (-0.91, -0.41); loss of 3.10 points per unit² of distance from the peak along this axis

95% CI of the mean response at the peak: [83.3, 85.6]
95% prediction interval for a new run: [81.6, 87.3]
```

Both eigenvalues are negative ($-6.7$ and $-3.1$): the stationary point is indeed a **maximum**, at about **1,018 °C and 6.14 h**, with a predicted rate of **84.5%** (confidence interval of the mean: 83.3 to 85.6%). The surface falls off twice as fast along the first axis (direction $(-0.41,\,+0.91)$, mostly duration) as along the second (direction $(-0.91,\,-0.41)$, mostly temperature): in coded units, a badly set duration costs more than a slightly shifted temperature. The peak lies inside the experimental region (distance from the center of 0.46, well below the radius $\sqrt2$ of the axial points): this is an **interpolation**, which is crucial; extrapolating a quadratic model beyond the runs is dangerous, because a second-degree polynomial has no reason to describe the surface well far from the data.

![Fitted surface of the rate of defect-free pieces as a function of temperature and duration (coded units), with the 13 points of the central composite design and the estimated optimum. The contour lines are elongated, tilted ellipses around the peak.](figures/ch08-rsm-contours.png)

The figure (code in `build/fig_ch08.py`) shows the contour lines: **ellipses** centered on the peak, tilted because of the cross term $\beta_{12}$ (temperature and duration **interact**: the best duration depends on the temperature). The difference between the two eigenvalues shows in the shape of the ellipses: they are narrower in the direction of strong curvature.

**Confirm.** An optimum predicted by a model is a **hypothesis**: we test it with a few **confirmation runs** at the proposed setting. Here we simulate three batches at the estimated peak (with the true process, which we know, and its noise of 0.9):

```python hide
def true_rate(x1, x2):
    return 84 + 3 * x1 + 1 * x2 - 4 * x1 ** 2 - 6 * x2 ** 2 + 2.5 * x1 * x2

rng = np.random.default_rng(88)
confirm = true_rate(xs[0], xs[1]) + rng.normal(0, 0.9, 3)
print("three confirmation batches:", confirm.round(1))
print(f"mean = {confirm.mean():.1f}%, inside the prediction interval: {bool(((confirm >= pred['obs_ci_lower'][0]) & (confirm <= pred['obs_ci_upper'][0])).all())}")
```
<!--output-->
```text
three confirmation batches: [84.1 84.2 83.8]
mean = 84.0%, inside the prediction interval: True
```

> ⚠️ **The pitfalls of optimization.**
> - A **saddle point** or a **ridge** (an eigenvalue close to zero) does not point to a single optimum: we must ask which setting on the ridge is the most **economical** or the most **robust** (for example, less sensitive to variations in the kiln temperature).
> - The optimum is valid only **within the region studied** and for **the response measured**: with **several responses** (success rate, energy cost, duration), we look for a compromise (desirability functions, overlaid contour lines).
> - The quadratic model is a **local approximation**: if the predicted optimum falls outside the region, we move the design in that direction and start again rather than extrapolate.

### 8.4.8 ➕ Going further: optimal designs

> 🧭 **Optional section.** Classic designs (factorial, composite) assume a regular region (a cube) and a "round" number of runs. When the region is irregular (**impossible** combinations), or when the budget imposes a particular number of runs, we can **compute** a design by computer.

The idea of **$D$-optimality**: the variance of the estimated coefficients is proportional to $(X^\top X)^{-1}$ (chapter 1, section 1.2); we look for the runs that make this matrix "as small as possible", that is, that **maximize $\det(X^\top X)$**. The **volume** of the confidence ellipsoid of $\hat\beta$ is indeed proportional to $\det(X^\top X)^{-1/2}$. We do this with an **exchange algorithm**: start from $n$ points drawn from a set of **candidates**, and replace a point with a candidate as long as this increases the determinant.

```python hide
def info(points):
    x1, x2 = points[:, 0], points[:, 1]
    Xm = np.column_stack([np.ones(len(points)), x1, x2, x1 ** 2, x2 ** 2, x1 * x2])      # quadratic model
    return np.linalg.det(Xm.T @ Xm)

def exchange(candidates, n, rng, starts=20):
    best = (-1, None)
    for _ in range(starts):
        idx = list(rng.choice(len(candidates), n, replace=True))
        change = True
        while change:
            change = False
            for pos in range(n):
                best_j, best_d = idx[pos], info(candidates[idx])
                for j in range(len(candidates)):
                    trial = idx.copy()
                    trial[pos] = j
                    d = info(candidates[trial])
                    if d > best_d * (1 + 1e-9):
                        best_j, best_d, change = j, d, True
                idx[pos] = best_j
        d = info(candidates[idx])
        if d > best[0]:
            best = (d, idx.copy())
    return best

rng = np.random.default_rng(89)
grid = np.array([(a, b) for a in np.linspace(-1, 1, 5) for b in np.linspace(-1, 1, 5)])
d_opt, idx = exchange(grid, 9, rng)
factorial_3x3 = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
at_random = np.median([info(grid[rng.choice(25, 9, replace=False)]) for _ in range(2000)])
print("9 runs chosen from the 5 x 5 grid:")
print(pd.Series([tuple(grid[i]) for i in idx]).value_counts().sort_index().to_string())
print(f"\ndet(X'X): D-optimal = {d_opt:.0f}; 3x3 factorial = {info(factorial_3x3):.0f}; "
      f"9 random points (median over 2,000 draws) = {at_random:.0f}")

# with a constraint: the "all high" combination (x1 + x2 > 1) is impossible (the kiln does not allow it)
possible = grid[grid.sum(axis=1) <= 1.0]
d_c, idx_c = exchange(possible, 9, rng)
print(f"\nUnder the constraint x1 + x2 <= 1 ({len(possible)} candidates), D-optimal design with 9 runs (det = {d_c:.0f}):")
print(pd.Series([tuple(possible[i]) for i in idx_c]).value_counts().sort_index().to_string())
```
<!--output-->
```text
9 runs chosen from the 5 x 5 grid:
(-1.0, -1.0)    1
(-1.0, 0.0)     1
(-1.0, 1.0)     1
(0.0, -1.0)     1
(0.0, 0.0)      1
(0.0, 1.0)      1
(1.0, -1.0)     1
(1.0, 0.0)      1
(1.0, 1.0)      1

det(X'X): D-optimal = 5184; 3x3 factorial = 5184; 9 random points (median over 2,000 draws) = 94

Under the constraint x1 + x2 <= 1 (22 candidates), D-optimal design with 9 runs (det = 1920):
(-1.0, -1.0)    2
(-1.0, 0.0)     1
(-1.0, 1.0)     1
(0.0, -1.0)     1
(0.0, 0.0)      1
(0.0, 1.0)      1
(1.0, -1.0)     1
(1.0, 0.0)      1
```

On the square region, the algorithm recovers **exactly** the classic $3\times3$ grid (the three-level factorial design, with the same determinant, 5,184): classic designs are not arbitrary, they are often optimal. For comparison, 9 points drawn at random do 55 times worse in the median (determinant of 94). Numerical optimization becomes valuable as soon as the region is **constrained**: the central composite design would be unusable as it stands (the corner $(1,1)$ is impossible), whereas the algorithm immediately proposes a suitable design: the $3\times3$ grid without the impossible corner, with the opposite corner $(-1,-1)$ **repeated**. Some caution is still needed: a $D$-optimal design depends **on the assumed model** (here a quadratic one); if the model is wrong, optimality no longer means much.

### 8.4.9 What the data were hiding

- **$2^{4-1}$ design**: the effects from the half-fraction (A, B, AB, D) are close to those of the full design of 8.3.6, which was to be expected because the truth (effects of $8$, $12$, $-6$, $5$; the rest zero) respects sparsity. The confounding of A with BCD, and so on, did no harm, but only because the three-factor interactions really are zero.
- **$2^{5-2}$ design**: we had programmed $A=6$, $B=4$, $AB=8$ and $D=0$. The 8-run fraction **wrongly** attributed an effect of about 8 to D; the fold-over corrected it. Confounding is not a calculation error, it is a **logical consequence** of the choice of generators.
- **Response surface**: the true model was $y=84+3x_1+x_2-4x_1^2-6x_2^2+2.5x_1x_2$, whose exact peak is at $(x_1,x_2)=(0.429,\,0.173)$, or about **1,017 °C** and **6.17 h**, with a maximum rate of 84.7%. The 13-run design estimated the peak at $(0.441,\,0.144)$, or 1,018 °C and 6.14 h, with a rate of 84.5%: within about 1 °C and 0.03 h of the truth (1,017 °C, 6.17 h, 84.7%). The three confirmation batches (84.1, 84.2, 83.8) fall inside the prediction interval. This level of precision is that of a **well-designed experiment with little noise** ($\sigma=0.9$); with stronger noise or fewer center replicates, the estimated peak would have been less precise.

> ✅ **Key takeaways.**
> - A **fractional** $2^{k-p}$ design carries out only a fraction $2^{-p}$ of the combinations, defined by **generators**; the effects are then **confounded** (aliased) in classes, determined by the **defining relation**.
> - The **resolution** (length of the shortest word) says what is confounded with what: **III** (main effects with two-factor interactions), **IV** (main effects clear, two-factor interactions with each other), **V** (everything clean up to order 2). For a given number of runs, look for the highest resolution.
> - Confounding can **mislead** (resolution III): a **fold-over** (reversing all the signs) removes the ambiguity at the price of extra runs.
> - **Response surfaces** look for the best setting: detect the **curvature** (center points), then fit a **quadratic model** with a **central composite design** (factorial, axial and center points).
> - The **stationary point** $x_s=-\tfrac12B^{-1}b$ is a maximum if the eigenvalues of $B$ are negative; check that it is **inside the region**, test the **lack of fit**, **confirm** with extra runs.
> - **Optimal designs** ($D$-optimality) compute a design when the region or the budget falls outside the classic settings; they depend on the assumed model.

> 📒 **Practice.** Workbook, chapter 8: applications 8.9 to 8.11, exercises 8.9 to 8.11.
