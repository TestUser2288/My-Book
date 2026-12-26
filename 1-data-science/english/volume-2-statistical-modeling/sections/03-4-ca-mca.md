## 3.4 ➕ Going further: correspondence analysis (CA and MCA)

> 🧭 **Optional section.** It extends the idea of PCA to **categorical variables** (channel, city, age group), for which mean and variance make no sense. You can skip it without losing the thread of the chapter. It relies on the chi-squared test of Volume I (section 3.4.6) and on the singular value decomposition (Volume I, section 1.1.4).

> 💡 **Intuition.** PCA looks at a cloud of points in a space of numbers. But how do you "draw" a table that crosses the acquisition channel (three categories) with the size of the average order (four tiers)? **Correspondence analysis** (CA) turns a contingency table into **two clouds of points** (one for the rows, one for the columns), placed on the same map, so that **two categories pointing in the same direction on the map tend to be associated** in the data. As for **multiple correspondence analysis** (MCA), it is CA applied to several categorical variables at once.

### 3.4.1 The starting point: a contingency table

Let us take the customers who have already ordered (1,740 out of 2,000) and cross their **acquisition channel** with the **tier of their average order value**, defined by the quartiles: from "very small" for the lowest quarter to "very large" for the highest quarter.

```python hide-code
import numpy as np
import pandas as pd
from scipy import stats

c = pd.read_csv("data/customers.csv")
a = c[c["orders_per_year"] > 0].copy()
a["order_tier"] = pd.qcut(a["average_order"], 4, labels=["T1 very small", "T2 small", "T3 large", "T4 very large"])
a["age_group"] = pd.cut(a["age"], [0, 29, 39, 200], labels=["under 30", "30-39", "40 and over"])

N = pd.crosstab(a["acquisition_channel"], a["order_tier"])
print(N.to_string())
print()
print("row profiles (in %): distribution of the order tiers in each channel")
print((100 * N.div(N.sum(axis=1), axis=0)).round(1).to_string())
```
<!--output-->
```text
order_tier           T1 very small  T2 small  T3 large  T4 very large
acquisition_channel                                                  
Shop                            46        93       126            184
Social                         258       184       158             87
Website                        132       157       152            163

row profiles (in %): distribution of the order tiers in each channel
order_tier           T1 very small  T2 small  T3 large  T4 very large
acquisition_channel                                                  
Shop                          10.2      20.7      28.1           41.0
Social                        37.6      26.8      23.0           12.7
Website                       21.9      26.0      25.2           27.0
```

The **row profiles** (the distribution of the order tiers in each channel) differ a lot from one channel to another: the shop has 69% of "large" or "very large" orders (T3 and T4), versus 36% for Social, where 64% of the orders are "small" or "very small" (T1 and T2). If channel and order value were **independent**, the three rows would have the same profile, equal to the profile of the totals. Correspondence analysis describes **how, and in which direction**, the profiles depart from this independence.

Let us first measure the overall departure with the chi-squared test (Volume I, section 3.4.6): we find $\chi^2=180.7$ for $6$ degrees of freedom, hence a p-value of the order of $10^{-36}$: independence is massively rejected. Relative to the sample size ($n=1{,}740$), this gives $\chi^2/n=0.1038$.

```python hide
chi2, p, df, expected = stats.chi2_contingency(N, correction=False)
n = N.values.sum()
print(f"chi-squared = {chi2:.1f}, df = {df}, p = {p:.2g}")
print(f"chi-squared / n = {chi2 / n:.4f}")
```
<!--output-->
```text
chi-squared = 180.7, df = 6, p = 2.5e-36
chi-squared / n = 0.1038
```

The quantity $\chi^2/n$ is called the **total inertia** of the table. It does not grow with the sample size and measures the strength of the association: $0$ for perfect independence. This is the number that correspondence analysis will **break down over axes**, exactly as PCA breaks down the total variance.

### 3.4.2 The method: an SVD of the standardized residuals

Let $P=N/n$ be the matrix of frequencies, $\mathbf r$ the vector of row frequencies (the margins of $P$) and $\mathbf c$ that of the columns. Under independence, the expected frequency of cell $(i,j)$ is $r_ic_j$. The matrix of **standardized residuals** is

$$S_{ij}=\frac{p_{ij}-r_ic_j}{\sqrt{r_ic_j}}.$$

> 📐 **The total inertia is $\|S\|^2=\chi^2/n$.** Just expand: $\sum_{i,j}S_{ij}^2=\sum_{i,j}\frac{(p_{ij}-r_ic_j)^2}{r_ic_j}=\frac1n\sum_{i,j}\frac{(n_{ij}-E_{ij})^2}{E_{ij}}=\frac{\chi^2}{n}$, because $n\,p_{ij}=n_{ij}$ and $n\,r_ic_j=E_{ij}$ (the expected counts).

Correspondence analysis **is** the SVD of this matrix: $S=U\Sigma V^\top$, with $\Sigma=\operatorname{diag}(\sigma_1\geq\sigma_2\geq\dots)$. Since the squared Frobenius norm is the sum of the squared singular values, the total inertia is **split over the axes**:

$$\frac{\chi^2}{n}=\sum_k\sigma_k^2,\qquad\text{axis }k\text{ carries the share }\frac{\sigma_k^2}{\sum_l\sigma_l^2}.$$

The **principal coordinates** of the rows and columns on axis $k$ are, writing $D_{\mathbf r}=\operatorname{diag}(\mathbf r)$ and $D_{\mathbf c}=\operatorname{diag}(\mathbf c)$:

$$F=D_{\mathbf r}^{-1/2}\,U\,\Sigma\quad(\text{rows}),\qquad G=D_{\mathbf c}^{-1/2}\,V\,\Sigma\quad(\text{columns}).$$

We draw $F$ and $G$ on the same map. This choice has an elegant consequence, the **barycentric relation**: the coordinate of a row is, up to the factor $1/\sigma_k$, the **weighted mean** of the coordinates of the columns, the weights being its profile. A row category is therefore pulled toward the column categories with which it is strongly associated.

**Worked by hand: a $2\times2$ table.** Two channels, two order sizes, 80 customers:

| | Small order | Large order |
|---|---|---|
| **Social** | 30 | 10 |
| **Shop** | 10 | 30 |

The margins are $\mathbf r=(0.5,\,0.5)$ and $\mathbf c=(0.5,\,0.5)$; $P=\begin{pmatrix}0.375&0.125\\0.125&0.375\end{pmatrix}$; $r_ic_j=0.25$ everywhere. So

$$S=\frac{P-0.25}{\sqrt{0.25}}=\frac{1}{0.5}\begin{pmatrix}0.125&-0.125\\-0.125&0.125\end{pmatrix}=\begin{pmatrix}0.25&-0.25\\-0.25&0.25\end{pmatrix}.$$

This matrix has rank 1:

$$S=0.5\times\begin{pmatrix}1/\sqrt2\\-1/\sqrt2\end{pmatrix}\begin{pmatrix}1/\sqrt2&-1/\sqrt2\end{pmatrix},$$

so $\sigma_1=0.5$ and $\sigma_1^2=0.25$. Check with the chi-squared: the expected counts are $20$ everywhere, hence $\chi^2=4\times\frac{(\pm10)^2}{20}=20$ and $\chi^2/n=20/80=0.25$. ✓ The row coordinates are $\pm\frac{1}{\sqrt{0.5}}\cdot\frac{1}{\sqrt2}\cdot0.5=\pm0.5$: Social at $+0.5$ on one side, Shop at $-0.5$ on the other (the overall sign is arbitrary, as in PCA). A $2\times2$ table has only **one axis**, on which the two categories stand opposite each other. More generally, an $I\times J$ table has at most $\min(I,J)-1$ nontrivial axes.

An implementation of these formulas (about fifteen lines of NumPy, the subject of application 3.4 in the workbook) gives, on the $2\times2$ example, an inertia of $0.25$ on the only axis and coordinates of $\pm0.5$, as by hand. On our channel $\times$ order value table, the inertias of the three axes are $0.1031$, $0.0007$ and $0$ (this last axis is trivial); their sum, $0.1038$, is indeed equal to $\chi^2/n$, and the first axis carries $99.3\%$ of it.

```python hide
def correspondence_analysis(N):
    """CA by SVD of the standardized residuals. Returns the inertia per axis and the principal coordinates."""
    N = np.asarray(N, dtype=float)
    P = N / N.sum()
    r, c = P.sum(axis=1), P.sum(axis=0)
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    F = (U / np.sqrt(r)[:, None]) * sv          # principal coordinates of the rows
    G = (Vt.T / np.sqrt(c)[:, None]) * sv       # principal coordinates of the columns
    return {"inertia": sv**2, "F": F, "G": G}

small = correspondence_analysis([[30, 10], [10, 30]])
print("2x2 example: inertia =", small["inertia"].round(4), "| row coordinates on axis 1 =", np.abs(small["F"][:, 0]).round(3))

ca = correspondence_analysis(N.values)
print("channel x order value table: inertia per axis =", ca["inertia"].round(4))
print("sum of the inertias =", ca["inertia"].sum().round(4), "  and chi-squared/n =", round(chi2 / n, 4))
print("share of axis 1:", f"{100 * ca['inertia'][0] / ca['inertia'].sum():.1f}%")
```
<!--output-->
```text
2x2 example: inertia = [0.25 0.  ] | row coordinates on axis 1 = [0.5 0.5]
channel x order value table: inertia per axis = [0.1031 0.0007 0.    ]
sum of the inertias = 0.1038   and chi-squared/n = 0.1038
share of axis 1: 99.3%
```

### 3.4.3 Reading the map

The coordinates of the three channels (rows), then of the four order tiers (columns), on the first two axes are:

```python hide-code
row_points = pd.DataFrame(ca["F"][:, :2], index=N.index, columns=["axis 1", "axis 2"])
col_points = pd.DataFrame(ca["G"][:, :2], index=N.columns, columns=["axis 1", "axis 2"])
print(pd.concat([row_points, col_points]).round(3).to_string())
```
<!--output-->
```text
               axis 1  axis 2
Shop            0.448  -0.026
Social         -0.354  -0.015
Website         0.070   0.036
T1 very small  -0.440  -0.024
T2 small       -0.090   0.046
T3 large        0.079  -0.010
T4 very large   0.452  -0.012
```

![Correspondence analysis of the channel x order tier table (left) and, for comparison, of the channel x city table (right). Watch the scales: on the left the points spread over almost ±0.45, on the right over about ±0.1 only.](figures/ch03-ca-map.png)

On the left-hand map, **everything happens on the first axis** (it carries almost all the inertia). The three channels line up along it in the order Social, Website, Shop, and the four order tiers in the order T1, T2, T3, T4, **on the same side as** the channels they are associated with: the very large orders (T4) are on the shop's side, the very small ones (T1) on the side of the Social channel. Axis 1 is therefore a **"small orders / large orders"** axis shared by the two variables. The fact that the order tiers line up exactly in their numbered order is typical: for an ordinal variable, CA often finds the order without having been told.

> 🧪 **The reveal.** This is what had been programmed: the acquisition channel acts on the order value (on the logarithmic scale: $+0.22$ for the shop, $+0.05$ for the website, $-0.12$ for Social). CA recovered this association without being told which variable was "to be explained", and even restored the order of the channels.

> ⚠️ **Pitfall number one: a map always looks as if it is saying something.** Now try the opposite experiment, with two variables that have **no link** in the simulation: the acquisition channel and the city.

```python hide
N2 = pd.crosstab(a["acquisition_channel"], a["city"])
chi2_b, p_b, df_b, _ = stats.chi2_contingency(N2, correction=False)
ca2 = correspondence_analysis(N2.values)
print(f"channel x city: chi-squared = {chi2_b:.1f}, df = {df_b}, p = {p_b:.2f}")
print("total inertia:", round(chi2_b / N2.values.sum(), 4), "(value expected by pure chance: about df/n =", round(df_b / N2.values.sum(), 4), ")")
print("share of axis 1:", f"{100 * ca2['inertia'][0] / ca2['inertia'].sum():.0f}%", " share of axis 2:", f"{100 * ca2['inertia'][1] / ca2['inertia'].sum():.0f}%")
```
<!--output-->
```text
channel x city: chi-squared = 8.1, df = 10, p = 0.62
total inertia: 0.0047 (value expected by pure chance: about df/n = 0.0057 )
share of axis 1: 74%  share of axis 2: 26%
```

The chi-squared test does not reject independence ($p=0.62$), and the total inertia ($0.0047$) is of the same order of magnitude as what **chance alone** produces (on average $\text{df}/n$ under independence, here $0.0057$). Yet axis 1 "explains" $74\%$ of the inertia and axis 2 the remaining $26\%$: a $3\times6$ table has only two nontrivial axes, which therefore **always** share 100% of the inertia, whatever the table. The right-hand map in the figure shows nicely spread points, but on a tiny scale (of the order of $\pm0.1$, versus $\pm0.45$ on the left). **A percentage of inertia never proves anything**: look first at the chi-squared test and at the **total inertia**, which measures the strength of the association.

### 3.4.4 Multiple correspondence analysis (MCA)

To study **several** categorical variables at once (say $Q$ of them), we recode each individual as a vector of indicators: for the variable "channel", three columns (0 or 1), only one of which equals 1. We obtain the **complete indicator matrix** $Z$, with $n$ rows and $J=\sum_q J_q$ columns ($J_q$ categories for variable $q$). MCA is simply **the correspondence analysis of this table $Z$**, with the same formulas.

Let us apply it to six variables: channel, city, age group, order tier, welcome offer and repurchase within 12 months.

```python hide
cols = ["acquisition_channel", "city", "age_group", "order_tier", "welcome_offer", "repurchase_12m"]
D = pd.get_dummies(a[cols].astype(str), dtype=float)             # complete indicator matrix
Q_, J = len(cols), D.shape[1]
print("individuals:", D.shape[0], "| variables Q =", Q_, "| categories J =", J)

mca = correspondence_analysis(D.values)
lam = mca["inertia"]
print("total inertia =", lam.sum().round(4), "  theory (J - Q)/Q =", round((J - Q_) / Q_, 4))
print("first 8 eigenvalues:", lam[:8].round(4))
print("share of inertia of the first two axes (%):", (100 * lam[:2] / lam.sum()).round(1))
```
<!--output-->
```text
individuals: 1740 | variables Q = 6 | categories J = 20
total inertia = 2.3333   theory (J - Q)/Q = 2.3333
first 8 eigenvalues: [0.2347 0.1967 0.1826 0.1777 0.1738 0.1682 0.1663 0.1646]
share of inertia of the first two axes (%): [10.1  8.4]
```

Two remarks on these numbers. First, the total inertia of an MCA is **always** $(J-Q)/Q$, whatever the data: here $(20-6)/6\approx2.33$ (the number of categories minus the number of variables, divided by the number of variables). Second, the eigenvalues decrease **very slowly**, so the percentages of inertia are low ($10.1\%$ and $8.4\%$ for the first two axes): this is normal in MCA; it is an effect of the coding, not a sign that there is no structure. A classic correction, due to **Benzécri**, keeps only the eigenvalues greater than $1/Q$ and transforms them into

$$\lambda_k^{\text{corr}}=\Bigl(\frac{Q}{Q-1}\Bigr)^2\Bigl(\lambda_k-\frac1Q\Bigr)^2\qquad(\lambda_k>1/Q),$$

which gives more realistic percentages (six eigenvalues exceed $1/Q=0.1667$):

```python hide
threshold = 1 / Q_
kept = lam[lam > threshold]
corrected = (Q_ / (Q_ - 1)) ** 2 * (kept - threshold) ** 2
print("eigenvalues greater than 1/Q =", round(threshold, 4), ":", len(kept))
print("corrected shares (Benzécri) of the first two axes (%):", (100 * corrected[:2] / corrected.sum()).round(1))
```
<!--output-->
```text
eigenvalues greater than 1/Q = 0.1667 : 6
corrected shares (Benzécri) of the first two axes (%): [77.7 15.1]
```

To find out **which variable builds which axis**, we compute the **contributions**: that of category $j$ to axis $k$ is $c_j\,G_{jk}^2/\sigma_k^2$ (these sum to 1 over the categories of one axis). Adding them up by variable shows which variables "make" each axis.

```python hide-code
cat_weight = D.values.sum(axis=0) / D.values.sum()               # weight of the categories
ctr = (cat_weight[:, None] * mca["G"][:, :3] ** 2) / mca["inertia"][:3]
ctr = pd.DataFrame(ctr, index=D.columns, columns=["axis 1", "axis 2", "axis 3"])
by_variable = ctr.groupby([next(v for v in cols if m.startswith(v + "_")) for m in D.columns]).sum()
print((100 * by_variable).round(0).loc[cols].to_string())
```
<!--output-->
```text
                     axis 1  axis 2  axis 3
acquisition_channel    36.0     2.0    17.0
city                    1.0    11.0    27.0
age_group              11.0    17.0    37.0
order_tier             47.0     5.0    17.0
welcome_offer           0.0    28.0     2.0
repurchase_12m          5.0    37.0     0.0
```

![Multiple correspondence analysis: plane of the first two axes. The categories of the five variables of interest are labeled (one color per variable); the six city categories are the gray points.](figures/ch03-mca-map.png)

With Benzécri's correction, the first axis alone carries nearly $78\%$ of the "useful inertia" and the second $15\%$: most of the structure lies in the plane of the map. The table of contributions and the map are read together:

1. **Axis 1** is built by the **order tier** ($47\%$) and the **channel** ($36\%$): it contrasts Shop and very large orders (on the right) with Social and very small orders (on the left), the association already seen in 3.4.3. Age contributes a little ($11\%$): the under-30s are on the side of the small orders.
2. **Axis 2** is built by **repurchase** ($37\%$), the **welcome offer** ($28\%$) and, to a lesser extent, **age** ($17\%$): `offer=1` is close to `repurchase=1`, far from `offer=0` and `repurchase=0`, and the under-30s are on the same side as the repurchases.
3. **The cities** contribute little to the first two axes ($1\%$ and $11\%$): their gray points are scattered (these are small groups, whose coordinates are unstable) but are not associated with anything in particular.

> 🧪 **The reveal.** All this matches the simulation: the channel influences the order value; the welcome offer raises the probability of repurchase; age acts both on the order value (older customers spend a little more) and on repurchase (younger customers buy again more often); the city has no effect. MCA was not given any variable "to be explained": it simply drew the associations that exist in the table.

> 💡 **What is MCA for?** MCA is the classic way into **a questionnaire with categorical answers** (customer profiles, multiple-choice questions). It is also used to build **typologies**: we compute the coordinates of the individuals on the first axes, then cluster them with k-means or hierarchical clustering (section 3.3). But be careful: MCA describes **the associations observed**; it does not establish causality.

> ⚠️ **Other pitfalls.** (1) **Rare categories** (a few individuals) have extreme coordinates and can dominate an axis: group them together or treat them as supplementary points. (2) CA is **descriptive**: test the association first (chi-squared), then describe it. (3) In MCA, **a variable weighs more when it has more categories** (its inertia is $(J_q-1)/Q$): a variable with 15 categories will dominate a variable with 2.

> ✅ **Key takeaways (correspondence analysis).**
>
> - CA turns a **contingency table** into maps: categories that are often associated lie **on the same side**.
> - Mathematically, it is the **SVD of the standardized residuals** $S_{ij}=(p_{ij}-r_ic_j)/\sqrt{r_ic_j}$; the **total inertia** is $\chi^2/n$ and is split over the axes.
> - Before interpreting a map, **test the association**: a map of independent variables looks just as serious.
> - **MCA** is the CA of the complete indicator matrix; its total inertia is $(J-Q)/Q$; the percentages of inertia are low by construction (correct them with Benzécri); the **contributions** tell which variable builds which axis.

> 📒 **Practice.** Workbook, chapter 3: application 3.4, exercise 3.14.
