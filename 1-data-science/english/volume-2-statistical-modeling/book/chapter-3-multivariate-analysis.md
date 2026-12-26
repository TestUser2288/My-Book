# Chapter 3: Multivariate Analysis

> "One variable, you look at it. Two variables, you link them.
> Twenty variables, you have to learn to **summarize** them."

Chapters 1 and 2 had one thing in common: a variable **to explain** (spending, repurchase, number of orders) and some **explanatory** variables. Here the scene changes. We no longer have a response variable: we have **a table of variables**, and the question is "what does this table contain?". Which variables say the same thing? Can we replace them with two or three indicators that keep the essentials? Do customers fall naturally into families? This is called **multivariate analysis** or, in the vocabulary of machine learning, **unsupervised** learning: we look for structure without any "right answer" to guide the search.

The owner has been asking these questions without knowing it. She sent her customers a short questionnaire with eight questions, and now has eight columns of ratings that look very much alike: "Customers who like the quality of the vases also like the quality of the scarves, don't they?" She would like **one or two numbers per customer** rather than eight. And she would also like to know whether her 2,000 customers form "types" (the occasional ones, the loyal ones, the big spenders) that she should talk to differently.

## The path through this chapter

- **3.1 Principal component analysis (PCA)**: the leading technique for **summarizing** correlated numerical variables. We will build it by hand on five customers, prove it properly (it is an optimization problem, with the eigenvalues of Volume I), then apply it to the questionnaire.
- **3.2 Factor analysis**: a neighboring but different model. PCA **summarizes**; factor analysis **explains** the correlations by hidden causes (the "factors"), such as the quality of service. We will learn to estimate them, to rotate them, and to check whether we recover what the simulation had programmed.
- **3.3 Clustering**: **k-means** and **hierarchical clustering**, with their pitfalls, and an honest segmentation of the shop's customers.
- ➕ **3.4 Correspondence analysis (CA and MCA)**: the equivalent of PCA for **categorical variables** (channel, city, age group).
- ➕ **3.5 Discriminant analysis**: when the groups are known in advance and we look for the best boundary between them; the link with the logistic regression of section 2.2.
- **The chapter summary**, then, in the **workbook**, the solved exercises and the guided applications.

> 📒 **How to work with this chapter.** The book explains each method with an example computed by hand, then shows its result on the data (numbers and figures). The algorithms of this chapter are short: the workbook (chapter 3) has you write them **yourself** in NumPy before using `scikit-learn`, then compares the two. If your version and the library's give the same numbers, you have understood the algorithm. One piece of advice: for each figure, **predict what you are going to see** before reading the caption.

> 🧭 **What you need to have in mind from Volume I.** The chapter relies on eigenvalues and the singular value decomposition (Volume I, sections 1.1.3 and 1.1.4), on covariance and correlation (Volume I, sections 2.3 and 3.1.7) and on Lagrange multipliers (Volume I, section 1.3.5). If these notions are hazy, reread them first: PCA is, at heart, just a direct application of them.

> 📦 **The data.** Two files from the `data/` folder, **entirely simulated**:
>
> - `satisfaction_survey.csv`: 1,212 respondents (60% of the customers, drawn at random) and their eight ratings from 1 to 5, `q1` to `q8`. The first four are about the **products** (quality, finish…), the last four about the **service** (delivery, packaging…).
> - `customers.csv`: the 2,000 customers, with age, acquisition channel, number of orders, average order value, annual spending and tenure (the length of the relationship).
>
> Since the data are simulated, we will know **the truth**, and we will reveal it at the end of each study to judge the quality of our methods. In real life this truth is never available: that is precisely what makes the methods of this chapter hard to validate, and what calls for the caution we will practice on every page.


## 3.1 Principal component analysis

> 💡 **Intuition.** You are photographing a sculpture. From some angles the photo is flat and you understand nothing; from others, you see the shape at once. **Principal component analysis** (PCA) looks for **the camera angle that keeps as much information as possible** when a cloud of points in many dimensions is flattened into fewer dimensions. Here, "information" means **variance**: we keep the directions in which the data spread out the most, and we throw away those in which they are almost constant.

### 3.1.1 The problem: eight columns that look alike

Let us go back to the owner's questionnaire. Here is the **correlation matrix** of its eight questions (Volume I, section 3.1.7), shown in colors (each cell gives the correlation between two questions):


![Correlation matrix of the eight questions of the questionnaire: two blocks of questions correlated with each other (q1 to q4, q5 to q8), with weak correlations between the blocks.](figures/ch03-survey-correlations.png)

Look at the block structure. Questions `q1` to `q4` are all correlated with one another (from about 0.3 to 0.5), and so are `q5` to `q8` (from about 0.4 to 0.55), while the correlations **between** the two groups are weak (around 0.1). In other words, this table of eight columns probably contains **two pieces of information**: how much customers appreciate the products, and how much they appreciate the service. If that is true, two numbers per respondent should be enough to summarize the eight ratings without losing too much.

PCA is the method that turns this visual intuition into a calculation: it finds the "right" directions automatically.

### 3.1.2 Worked by hand: five customers, two variables

Before going to eight dimensions, let us stay in the plane, where everything can be drawn. Five customers, two variables: the **number of orders** in the year and the **average order value**, expressed here in **tens of dollars** to keep the numbers simple (we will see in 3.1.5 why this choice of unit is not innocent).

| Customer | Orders ($x$) | Average order in tens of dollars ($y$) |
|---|---|---|
| A | 4 | 4 |
| B | 5 | 3 |
| C | 6 | 6 |
| D | 7 | 5 |
| E | 8 | 7 |

**Step 1: center.** The means are $\bar x=6$ and $\bar y=5$. The deviations from the mean are therefore $x_c=(-2,-1,0,1,2)$ and $y_c=(-1,-2,1,0,2)$. The cloud is now centered on the origin.

**Step 2: the covariance matrix.** With the divisor $n-1=4$ (Volume I, section 3.2.3):

$$s_{xx}=\frac{4+1+0+1+4}{4}=2.5,\qquad s_{yy}=\frac{1+4+1+0+4}{4}=2.5,\qquad s_{xy}=\frac{2+2+0+0+4}{4}=2.$$

$$S=\begin{pmatrix}2.5&2\\2&2.5\end{pmatrix}.$$

**Step 3: the eigenvalues.** Solve $\det(S-\lambda I)=0$:
$(2.5-\lambda)^2-4=0$, so $2.5-\lambda=\pm2$, that is, $\lambda_1=4.5$ and $\lambda_2=0.5$.

**Step 4: the eigenvectors.** For $\lambda_1=4.5$, $(S-4.5I)v=0$ gives $-2v_1+2v_2=0$, so $v_1=v_2$: the unit vector is $\mathbf v_1=\tfrac{1}{\sqrt2}(1,1)$. For $\lambda_2=0.5$, we find $\mathbf v_2=\tfrac1{\sqrt2}(1,-1)$. The two are indeed orthogonal.

**Step 5: interpret.** The total variance is $2.5+2.5=5$ (the trace of $S$), and $\lambda_1+\lambda_2=5$ as well: PCA **redistributes** the total variance among the new axes without losing any. The first axis carries $4.5/5=90\%$ of it. Its direction $(1,1)/\sqrt2$ says "the more a customer orders, the larger the orders": this is the **"customer value"** axis. The second axis, $(1,-1)/\sqrt2$, contrasts customers who place many small orders with customers who place a few large ones.

**Step 6: the scores.** The *score* of a customer on axis $j$ is their coordinate in the new basis: $t_{ij}=\mathbf v_j^\top\mathbf x_{c,i}$. For customer A, $\mathbf x_c=(-2,-1)$, so $t_{A1}=(-2-1)/\sqrt2\approx-2.12$ and $t_{A2}=(-2+1)/\sqrt2\approx-0.71$.


Software finds the same numbers: eigenvalues $4.5$ and $0.5$, score variances $4.5$ and $0.5$, scores of customer A equal to $-2.12$ and $\pm0.71$. The sign of an eigenvector is arbitrary (if $\mathbf v$ works, so does $-\mathbf v$): a program may return $(-0.707,\,-0.707)$ instead of $(0.707,\,0.707)$, or the opposite sign for the second axis, and it is still the same axis. Notice also that the **variance of each score** equals the corresponding eigenvalue, and that the two scores are **uncorrelated**. This is no accident: we prove it below.

![The five customers in the orders x average order plane (in tens of dollars), the two principal axes (solid line for the first, dashed for the second) and the projections onto the first axis.](figures/ch03-pca-2d.png)

> 🧪 **What the figure shows.** Projecting the five points onto the first axis (the line of greatest spread) keeps 90% of the variance: we summarize the cloud with **a single number per customer** and lose only 10%. The gray segments are what we throw away. Projecting onto the second axis, on the other hand, would crush almost everything.

### 3.1.3 The theory: PCA is an optimization problem

Let us look for the direction (a unit vector $\mathbf v$) along which the variance of the projections is largest. For a centered table $X_c$ with $n$ rows and $p$ columns, and covariance matrix $S=\frac1{n-1}X_c^\top X_c$, the projection of row $i$ is $\mathbf v^\top\mathbf x_{c,i}$ and the variance of the projections is

$$\operatorname{Var}(X_c\mathbf v)=\frac1{n-1}\,\mathbf v^\top X_c^\top X_c\,\mathbf v=\mathbf v^\top S\,\mathbf v.$$

> 📐 **Theorem (first component).** The maximum of $\mathbf v^\top S\mathbf v$ under the constraint $\|\mathbf v\|=1$ is the largest eigenvalue $\lambda_1$ of $S$, reached at an associated eigenvector.
>
> **Proof.** We use Lagrange multipliers (Volume I, section 1.3.5). The Lagrangian is $\mathcal L(\mathbf v,\lambda)=\mathbf v^\top S\mathbf v-\lambda(\mathbf v^\top\mathbf v-1)$. Since $S$ is symmetric, the gradient in $\mathbf v$ is $2S\mathbf v-2\lambda\mathbf v$. It vanishes if and only if $S\mathbf v=\lambda\mathbf v$: **every critical point is an eigenvector**. At such a point, the value to maximize is $\mathbf v^\top S\mathbf v=\lambda\,\mathbf v^\top\mathbf v=\lambda$. The maximum is therefore the largest of the eigenvalues. $\square$
>
> **The next components.** We then look for the unit vector of maximum variance **among those orthogonal to the first**. The same argument, with one more orthogonality constraint, leads to the second largest eigenvalue $\lambda_2$ and its eigenvector. And so on: the PCA directions are the eigenvectors of $S$ sorted by decreasing eigenvalue.

Three consequences worth knowing, all immediate:

1. **The scores are uncorrelated.** If $t_j=X_c\mathbf v_j$, then $\operatorname{Cov}(t_i,t_j)=\mathbf v_i^\top S\mathbf v_j=\lambda_j\,\mathbf v_i^\top\mathbf v_j=0$ for $i\neq j$, because the eigenvectors of a symmetric matrix are orthogonal (Volume I, section 1.1.3).
2. **The variance of score $j$ is $\lambda_j$**: $\operatorname{Var}(t_j)=\mathbf v_j^\top S\mathbf v_j=\lambda_j$.
3. **The total variance is preserved**: $\sum_j\lambda_j=\operatorname{tr}(S)=\sum_j s_{jj}$. The share of variance explained by component $j$ is therefore $\lambda_j/\operatorname{tr}(S)$.

> 💡 **Geometric reading.** PCA is a **rotation** of the cloud of points: we choose new orthogonal axes, the first in the direction of greatest spread, the second in the direction of greatest remaining spread, and so on. No information is lost as long as we keep **all** the axes; it is when we **throw some away** (the last ones) that we compress.

### 3.1.4 PCA through the singular value decomposition

In practice, we do not form the covariance matrix: we decompose the centered table directly with the **SVD** (Volume I, section 1.1.4), $X_c=U\Sigma V^\top$. Then $X_c^\top X_c=V\Sigma^2V^\top$, so the columns of $V$ are the eigenvectors of $S$, and

$$\lambda_j=\frac{\sigma_j^2}{n-1},\qquad \text{scores}=X_cV=U\Sigma.$$

This is numerically more stable (we saw in Volume I, section 1.5.4, that forming $X^\top X$ squares the condition number).


On the eight questions, a numerical check shows that the two routes (eigenvalues of the covariance, or SVD of the centered table) give the same eigenvalues, $2.4143$, $1.6167$, $0.5921$… to machine precision (a gap of the order of $10^{-15}$), and that $U\Sigma=X_cV$. Libraries do this calculation for us. Here is the `scikit-learn` version, which uses the SVD internally (`Q` is the table of the eight ratings):

```python
from sklearn.decomposition import PCA

pca = PCA().fit(Q)
print(pca.explained_variance_ratio_.round(3))
```
<!--output-->
```text
[0.352 0.236 0.086 0.074 0.07  0.068 0.059 0.056]
```

### 3.1.5 Should you standardize? The units pitfall

PCA maximizes variance. But variance depends on the **units**: expressing an order value in cents rather than dollars multiplies its variance by ten thousand, and PCA would then see nothing else. Let us see this on the customer table, with five variables on very different scales: age, number of orders, average order value, annual spending and tenure.


Annual spending (in dollars, up to more than 2,000) has a variance several thousand times larger than that of the number of orders (88,322 versus 13.3). Without precautions, PCA will simply rediscover… spending.


Here is the first PCA direction in both cases:

| Variable | Not standardized | Standardized |
|---|---:|---:|
| `age` | 0.00 | 0.10 |
| `orders_per_year` | 0.01 | 0.58 |
| `average_order` | 0.06 | 0.49 |
| `annual_spend` | **1.00** | 0.64 |
| `tenure_months` | 0.00 | 0.07 |
| *share of variance of the 1st component* | *98.8%* | *44.2%* |

Without standardization, the first component absorbs nearly 99% of the variance and points almost entirely at `annual_spend` (a coefficient of 1.0, versus 0.06 for the average order value): this is an artifact of the unit, not a discovery. After standardization (centering **and scaling** each variable to a standard deviation of 1), every variable starts with the same weight. The first component now absorbs only 44% of the variance and blends number of orders, average order value and spending (0.58, 0.49 and 0.64), while age and tenure weigh very little in it: this is **buying activity**, a piece of information that really means something.

> ⚠️ **The practical rule.** Standardize as soon as your variables have **different units or scales**. Running PCA on standardized data amounts to diagonalizing the **correlation matrix** (many programs offer this as "PCA on correlations"; `scikit-learn` leaves the scaling to you). Not standardizing makes sense only if all the variables are in the same unit and the differences in scale are **informative** (for example, ratings that are all out of 5).

> 🧪 **A detail to remember.** For a standardized PCA of $p$ variables, the total variance is $p$ (each standardized variable has a variance of 1). The **Kaiser rule** then says: a component is "interesting" if its eigenvalue exceeds 1, that is, if it explains more variance than **a single original variable**. We will see in 3.1.6 why this rule is handy but crude.

### 3.1.6 Reading a PCA: scree plot, loadings, scores

Back to the questionnaire (the ratings are all out of 5, but we will standardize anyway so as to work with the correlation matrix). There are three tools for reading a PCA.

**1. The scree plot of the eigenvalues: how many components should we keep?**

```text
     eigenvalue  share of variance  cumulative share
PC1       2.797              0.350             0.350
PC2       1.894              0.237             0.586
PC3       0.712              0.089             0.675
PC4       0.578              0.072             0.748
PC5       0.562              0.070             0.818
PC6       0.550              0.069             0.887
PC7       0.475              0.059             0.946
PC8       0.433              0.054             1.000
```

Three criteria for choosing the number of components to keep:

- **The scree plot (elbow)**: look for the point where the curve of eigenvalues stops falling steeply and becomes a plateau. Here there is a clear "elbow" after the second component.
- **The Kaiser rule**: keep the eigenvalues greater than 1. It selects two.
- **Parallel analysis**, which is more rigorous: compare the observed eigenvalues with those that **structureless** data would give (eight independent variables, same sample size). Keep only the components that do better than chance.

```text
     observed  chance threshold (95%)  keep?
PC1     2.797                   1.160   True
PC2     1.894                   1.107   True
PC3     0.712                   1.067  False
PC4     0.578                   1.033  False
PC5     0.562                   1.003  False
PC6     0.550                   0.976  False
PC7     0.475                   0.947  False
PC8     0.433                   0.915  False
```

> 📐 **Why eigenvalues of random data exceed 1.** Even with perfectly independent variables, the empirical correlations are not exactly zero ($n$ is finite). The eigenvalues of the correlation matrix are then spread around 1: the first is above 1, the last below. Parallel analysis measures **by how much**: it is a threshold calibrated on noise, more honest than Kaiser's "1".

**2. The loadings: what does each axis mean?**

The columns of $V$ are the **directions** of the components. For interpretation, we often prefer the **correlations between the original variables and the components**. For standardized variables, $\operatorname{cor}(x_i,t_j)=v_{ij}\sqrt{\lambda_j}$ (proof: $\operatorname{Cov}(x_i,t_j)=(S\mathbf v_j)_i=\lambda_jv_{ij}$, then divide by the standard deviations $1$ and $\sqrt{\lambda_j}$).

```text
     PC1   PC2  cos² (quality on PC1-PC2)
q1  0.56  0.58                       0.66
q2  0.52  0.54                       0.57
q3  0.57  0.51                       0.59
q4  0.48  0.47                       0.45
q5  0.68 -0.45                       0.66
q6  0.64 -0.39                       0.57
q7  0.64 -0.48                       0.64
q8  0.61 -0.44                       0.56
```

The first component has correlations **of the same sign for all eight questions**: it is a dimension of **overall satisfaction** (respondents who rate one thing highly tend to rate the rest highly too). The second **contrasts** the questions about the products (`q1` to `q4`) with those about the service (`q5` to `q8`): it is the "products rather than service, or the reverse" dimension. The overall sign of an axis is arbitrary (we adopted the convention "the largest loading is positive", which makes PC1 positive for every question), but the **contrasts** between variables do have a meaning. The `cos²` tells what fraction of the variance of the question is captured by the plane of the first two components.

> ⚠️ **Do not confuse direction and correlation.** The entries of $V$ are the coefficients of a linear combination (the component is $\sum_i v_{ij}\,x_i$); the correlations $v_{ij}\sqrt{\lambda_j}$ are the quantities we compare between variables. The two are proportional for a given component, but only the correlations are comparable from one component to another.

**3. The biplot: variables and individuals on the same map.**

![Left: scree plot of the questionnaire's eigenvalues, with the Kaiser threshold and the parallel analysis threshold. Right: biplot of the PC1-PC2 plane, with one point per respondent (sample of 300) and one arrow per question.](figures/ch03-pca-scree-biplot.png)

The biplot overlays the **scores** of the respondents (the points) and the **correlations** of the variables (the arrows). Two arrows close together signal correlated questions; a long arrow is well represented by the plane; a respondent located on the side of an arrow gave a high rating to that question. Notice that the arrows fall into **two bundles**: products on one side of the second axis, service on the other. PCA has recovered the two blocks that the eye saw in the correlation matrix.

### 3.1.7 Compression and reconstruction

Keeping $k$ components amounts to **approximating** the centered table by its projection: $\hat X_c=T_kV_k^\top=X_cV_kV_k^\top$ (a matrix of rank $k$). The **Eckart–Young** theorem says that this is the **best** rank-$k$ approximation in the least squares sense, and that the error is exactly the sum of the squares of the discarded singular values. In terms of the eigenvalues of the correlation matrix, for standardized data:

$$\sum_{i,l}\bigl(Z_{il}-\hat Z_{il}\bigr)^2=(n-1)\sum_{j>k}\lambda_j.$$

A numerical check on the questionnaire confirms this equality for every $k$ from 1 to 8: for $k=2$, the reconstruction error is $4{,}007.48$ on both sides; for $k=7$, $524.38$; for $k=8$, zero.


The reconstruction error decreases as we keep more components, until it reaches zero for $k=8$ (we keep everything). It is **exactly** equal to what the theorem predicts: the eigenvalue of a component therefore measures, very concretely, **what we lose** by dropping it.

The first two scores are precisely the "one or two numbers per customer" that the owner wanted. It remains to be seen whether they say anything about buying behavior: that is the subject of application 3.1 in the workbook.

### 3.1.8 The pitfalls of PCA

> ⚠️ **1. Sign and order are not the truth.** An axis can be flipped without changing the model, and two neighboring eigenvalues give **unstable** axes (a little noise mixes them). If $\lambda_2\approx\lambda_3$, do not interpret PC2 and PC3 separately.
>
> **2. Linear only.** PCA sees only **linear** relationships. A crescent-shaped cloud (zero correlation, obvious structure) escapes it.
>
> **3. Sensitive to outliers.** A few very distant points can steer an axis on their own, since variance is a quadratic criterion.
>
> **4. Interpretable does not mean true.** A component is a **mathematically optimal** combination, not necessarily a real **cause**. If you want to say "there is a hidden factor of service quality", you need another tool, one that explicitly assumes factors: factor analysis (section 3.2).
>
> **5. No inference.** PCA is a **descriptive** technique: it comes with neither p-value nor confidence interval (unless you use the bootstrap, Volume I, section 3.3.5). It describes **this table**, not the population.
>
> **6. Ordinal ratings.** Our questions are rated from 1 to 5, which is not a continuous variable in the strict sense (Volume I, section 3.1.1). PCA on such ratings works well in practice (we treat the rating as a number), but for very short or very unbalanced scales, suitable correlations (polychoric ones) are preferable.

> ✅ **Key takeaways (PCA).**
>
> - PCA looks for **orthogonal axes of maximum variance**: they are the eigenvectors of the covariance matrix, sorted by decreasing eigenvalue; the eigenvalue is the **variance** of the corresponding score.
> - It is computed with the **SVD** of the centered table; scores $=X_cV=U\Sigma$ and $\lambda_j=\sigma_j^2/(n-1)$.
> - **Standardize** when the units differ: otherwise PCA only finds the variable with the largest variance.
> - To choose the number of components: scree plot, Kaiser rule or, better, **parallel analysis**.
> - We interpret the **variable-component correlations**; the scores are the coordinates of the individuals; the **biplot** brings the two together.
> - Keeping $k$ components is the **best rank-$k$ approximation**; the error is $(n-1)$ times the sum of the discarded eigenvalues.
> - PCA **summarizes**, it does **not assume causes**: that is the role of factor analysis.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.5.


## 3.2 Factor analysis

> 💡 **Intuition.** When you take a patient's temperature with three thermometers, the three values differ a little, but they all "speak" of the **same thing**: the true temperature, which you never see directly. **Factor analysis** rests on the same idea: behind correlated observed variables, there is a small number of **hidden factors** (the quality of service, a taste for the products…). Each observed variable is an **imperfect thermometer** of a factor: it contains a share of the factor and a share that is its own (measurement noise, the effect of how the question is worded). PCA **summarizes** variables; factor analysis **models** the way they were generated.

### 3.2.1 Worked by hand: three thermometers, one factor

Three questions about the service, standardized (mean 0, variance 1). Their correlations are $r_{12}=0.72$, $r_{13}=0.63$ and $r_{23}=0.56$. Suppose that a single factor $f$ (with variance 1) explains everything:

$$x_i=\ell_i\,f+\varepsilon_i,\qquad \operatorname{Var}(\varepsilon_i)=\psi_i,\qquad \varepsilon_i\text{ independent of each other and of }f.$$

The $\ell_i$ are called the **loadings**, and $\psi_i$ is the **uniqueness** of variable $i$. Since $x_i$ is standardized, $1=\operatorname{Var}(x_i)=\ell_i^2+\psi_i$. And for two different variables, since the noises are independent:

$$r_{ij}=\operatorname{Cov}(x_i,x_j)=\ell_i\,\ell_j.$$

So we have three equations for three unknowns: $\ell_1\ell_2=0.72$, $\ell_1\ell_3=0.63$, $\ell_2\ell_3=0.56$. Multiply the first two and divide by the third:

$$\ell_1^2=\frac{r_{12}\,r_{13}}{r_{23}}=\frac{0.72\times0.63}{0.56}=0.81,\qquad\text{so }\ell_1=0.9,\ \ \ell_2=\frac{0.72}{0.9}=0.8,\ \ \ell_3=\frac{0.63}{0.9}=0.7.$$

The **communality** $h_i^2=\ell_i^2$ is the share of the variable's variance explained by the common factor: $0.81$, $0.64$, $0.49$. The **uniquenesses** are the complements to 1: $\psi=(0.19,\ 0.36,\ 0.51)$. The first question is therefore an excellent thermometer of the factor (81% of its variance comes from it), the third a mediocre one (49%).


> 💡 **Why at least three variables?** With two variables, we have one equation ($\ell_1\ell_2=r_{12}$) for two unknowns: infinitely many solutions. With three, the one-factor model is exactly identified. With four or more, it becomes **testable**: it places constraints on the correlations (such as $r_{12}r_{34}=r_{13}r_{24}$), which may be true or false. This is what sets factor analysis apart from PCA: it is a **model**, which the data can contradict.

### 3.2.2 The general model

With $p$ variables and $k$ factors, we write, for a centered vector of observations $\mathbf x\in\mathbb R^p$:

$$\mathbf x=\Lambda\,\mathbf f+\boldsymbol\varepsilon,\qquad \mathbb E[\mathbf f]=0,\ \operatorname{Var}(\mathbf f)=I_k,\qquad \mathbb E[\boldsymbol\varepsilon]=0,\ \operatorname{Var}(\boldsymbol\varepsilon)=\Psi\ (\text{diagonal}),\qquad \mathbf f\perp\boldsymbol\varepsilon.$$

$\Lambda$ is the $p\times k$ matrix of loadings. The covariance matrix of $\mathbf x$ follows immediately:

$$\boxed{\Sigma=\Lambda\Lambda^\top+\Psi.}$$

Everything is there: the model says that the **covariances** (the off-diagonal terms of $\Sigma$) come **only** from the common factors; the diagonal terms are the sum of a common part $\sum_j\ell_{ij}^2=h_i^2$ and a unique part $\psi_i$.

> 📐 **Rotational indeterminacy.** Let $T$ be a $k\times k$ orthogonal matrix ($TT^\top=I$). Replace $\Lambda$ with $\Lambda^*=\Lambda T$. Then $\Lambda^*\Lambda^{*\top}=\Lambda TT^\top\Lambda^\top=\Lambda\Lambda^\top$: **the same matrix $\Sigma$**, hence exactly the same fit to the data. The loadings are therefore defined only **up to a rotation**; the communalities $h_i^2=\sum_j\ell_{ij}^2$, on the other hand, do not change (a rotation preserves the norm of each row). This freedom is not a flaw but an opportunity: among all the equivalent solutions, we will choose the one that is **easiest to interpret** (section 3.2.5).

A numerical example. Take a two-factor model for four questions and rotate the axes by $0.7$ radian:

| Question | Loadings before $(F_1,\,F_2)$ | Loadings after $(F_1,\,F_2)$ | Communality (before **and** after) |
|---|---|---|---|
| $q_1$ | $(0.80,\,0.10)$ | $(0.68,\,-0.44)$ | $0.65$ |
| $q_2$ | $(0.70,\,0.20)$ | $(0.66,\,-0.30)$ | $0.53$ |
| $q_3$ | $(0.10,\,0.90)$ | $(0.66,\,0.62)$ | $0.82$ |
| $q_4$ | $(0.20,\,0.70)$ | $(0.60,\,0.41)$ | $0.53$ |

The loadings have changed dramatically, but the rebuilt matrix $\Sigma=\Lambda\Lambda^\top+\Psi$ is **exactly** the same (a numerical check confirms it to machine precision) and the communalities have not moved.


> ⚠️ **How many parameters, how many constraints?** The model has $pk$ loadings and $p$ uniquenesses, from which we must subtract $k(k-1)/2$ to remove the rotational indeterminacy. The matrix $\Sigma$ has $p(p+1)/2$ free parameters. Compared with an unconstrained $\Sigma$, the model therefore saves
>
> $$\mathrm{df}=\frac{(p-k)^2-(p+k)}{2}$$
>
> degrees of freedom. For $p=8$ questions: $20$ degrees of freedom with $k=1$ factor, $13$ with $k=2$, $7$ with $k=3$. This is the number that lets us **test** the fit (section 3.2.4).

### 3.2.3 Estimating the loadings

There are two main families of methods.

**1. Iterated principal axes** (the "reduced correlation matrix" method). If the model is exact, $R-\Psi=\Lambda\Lambda^\top$ is a matrix of rank $k$: we should be able to rebuild it from its first $k$ eigenvalues. The algorithm alternates:

1. start from an estimate of the communalities (for example $h_i^2=$ the $R^2$ of the regression of variable $i$ on all the others);
2. replace the diagonal of $R$ with these communalities, extract the first $k$ eigenvalues and eigenvectors: $\Lambda=V_k\sqrt{D_k}$;
3. recompute the communalities $h_i^2=\sum_j\ell_{ij}^2$; repeat until they stabilize.

It is **PCA applied to a matrix whose diagonal has been corrected** to keep only the common variance. The algorithm takes about fifteen lines of NumPy (not reproduced here); on the questionnaire, with $k=2$ factors, it converges in about forty iterations.


**2. Maximum likelihood.** We assume $\mathbf x\sim\mathcal N(0,\Sigma)$ with $\Sigma=\Lambda\Lambda^\top+\Psi$ and maximize the likelihood (Volume I, section 3.2.5) over $\Lambda$ and $\Psi$. There is no closed formula: we use an iterative algorithm. The decisive advantage is that we get a **goodness-of-fit test** (section 3.2.4). We use the `scikit-learn` implementation and compare the two methods, question by question:

```text
    principal axes  maximum likelihood
q1           0.570               0.564
q2           0.413               0.414
q3           0.447               0.448
q4           0.277               0.279
q5           0.571               0.572
q6           0.418               0.413
q7           0.522               0.526
q8           0.408               0.405
largest gap between the two reproduced correlation matrices: 0.005
```

The two methods give almost identical communalities (the gaps never exceed $0.006$), and the correlation matrices they reproduce differ by less than 0.01. The communalities are modest: between 0.28 and 0.57. Each question is a noisy thermometer of its factor, which is typical of a questionnaire with only four questions per dimension. Question `q4` is the "noisiest" (0.28): 72% of its variance is its own.

### 3.2.4 How many factors?

The same question as in PCA, but with more rigor available, since we have a model.

- **Scree plot, Kaiser, parallel analysis**: the three tools of section 3.1.6 apply to the eigenvalues of $R$. They led to **two** components.
- **The likelihood ratio test.** We test $H_0$: "$k$ factors are enough" against "$\Sigma$ is an arbitrary matrix". With Bartlett's correction, the statistic is

$$\chi^2=\Bigl(n-1-\tfrac{2p+5}{6}-\tfrac{2k}{3}\Bigr)\,\Bigl[\ln|\hat\Sigma|-\ln|R|+\operatorname{tr}(\hat\Sigma^{-1}R)-p\Bigr],\qquad \hat\Sigma=\hat\Lambda\hat\Lambda^\top+\hat\Psi,$$

and under $H_0$ it approximately follows a $\chi^2$ distribution with $\mathrm{df}=\frac{(p-k)^2-(p+k)}{2}$ degrees of freedom. A **small** p-value signals that $k$ factors are **not enough**.

- **Information criteria.** We compare $\chi^2-\mathrm{df}\times\ln n$ (a BIC-type criterion): the model that minimizes it offers the best compromise between fit and complexity.

Let us compute all this for $k=1,2,3$:

```text
      chi2  df  p-value  chi2 - df*ln(n)
k                                       
1  947.357  20    0.000          805.357
2   18.443  13    0.141          -73.857
3    8.749   7    0.271          -40.951
```

Reading the table:

- **With a single factor**, $\chi^2\approx947$ for 20 degrees of freedom: the p-value is zero to three decimals. A single factor is **massively rejected**: the eight questions do not form a single dimension.
- **With two factors**, $\chi^2\approx18.4$ for 13 degrees of freedom, so $p\approx0.14$: we **do not reject** the model. Remember that here, "not rejecting" is the good news: the two-factor model is compatible with the data (Volume I, section 3.4.1: not rejecting is not proving, but it is all we can hope for).
- **With three factors**, the model is of course still compatible ($p\approx0.27$), but the BIC-type criterion goes back up (from $-73.9$ to $-41.0$): the third factor does not improve the fit enough to justify its extra parameters.

The three tools (scree plot and parallel analysis, goodness-of-fit test, BIC) agree: **two factors**.

### 3.2.5 Rotation: making the factors readable

Let us look at the "raw" loadings of the two-factor model:

```text
      F1    F2
q1  0.48  0.58
q2  0.42  0.49
q3  0.47  0.47
q4  0.36  0.38
q5  0.67 -0.35
q6  0.58 -0.27
q7  0.63 -0.37
q8  0.56 -0.30
```

The raw loadings look very much like those of the PCA: a first "general" axis (all the questions on the same side) and a second axis that **contrasts** products and service. This is no accident: the algorithm picks the solution in which the first factor captures as much common variance as possible, which produces a general factor. But, as we showed in 3.2.2, **any rotation of these axes explains the data just as well**. So we can rotate the axes until each question is close to **a single** factor: this is called **simple structure** (Thurstone).

The **varimax rotation** (Kaiser, 1958) looks for the orthogonal rotation that **maximizes the variance of the squared loadings** within each column. The intuition: the variance of the squares is large when some loadings are close to 1 and the others close to 0, that is, when the loadings are "clear-cut". An iterative algorithm (Kaiser's, which can be written in ten lines thanks to the SVD) finds this rotation. After varimax, the loadings come close to a table of "large" and "almost zero" values:


```text
    F1 (products)  F2 (service)
q1           0.75          0.07
q2           0.64          0.07
q3           0.66          0.12
q4           0.52          0.08
q5           0.09          0.75
q6           0.11          0.63
q7           0.05          0.72
q8           0.07          0.63
```

Libraries do all this in one line:

```python
from sklearn.decomposition import FactorAnalysis

fa = FactorAnalysis(n_components=2, rotation="varimax").fit(Zq)      # Zq: the standardized ratings
print(fa.components_.T.round(2))
```
<!--output-->
```text
[[-0.07 -0.75]
 [-0.07 -0.64]
 [-0.12 -0.66]
 [-0.08 -0.52]
 [-0.75 -0.09]
 [-0.63 -0.11]
 [-0.72 -0.05]
 [-0.63 -0.07]]
```

The library gives the same solution as the table above, up to the order and sign of the columns: here, the "service" factor comes first and the loadings have the opposite sign. This order and this sign are arbitrary and vary from one library to another, as with the axes of a PCA. A numerical check confirms that our own implementation of varimax matches this one to within $0.01$ and that the communalities have not moved.

![The eight questions in the plane of the two factors: before rotation (left) and after varimax rotation (right). The rotation turns the axes without changing the relative position of the points; after rotation, each question is close to a single axis.](figures/ch03-fa-rotation.png)

The figure shows what the rotation does: **the points do not move** (their relative positions are identical); it is the **axes** that turn. On the left, the two groups of questions sit away from the axes, which makes them hard to read; on the right, each group lines up along one axis. After rotation, the loadings are easy to read: $F_1$ for one group of questions, $F_2$ for the other.

> 💡 **Orthogonal or oblique rotation?** Varimax forces the factors to be **uncorrelated** (the rotation is orthogonal). In reality, though, "taste for the products" and "appreciation of the service" are often somewhat correlated: a customer who is happy overall will tend to rate both highly. **Oblique** rotations (promax, oblimin) allow correlated factors and often produce a cleaner structure, at the price of a slightly more delicate interpretation (two tables of loadings: the "structure" matrix and the "pattern" matrix). We will come back to this point in section 3.2.7.

### 3.2.6 PCA versus factor analysis: which should you choose?

The two methods often give similar results, but they do not answer the same question.

| | **PCA** | **Factor analysis** |
|---|---|---|
| Goal | **Summarize** the variables | **Explain** the correlations by factors |
| Model | None: an exact transformation | $\Sigma=\Lambda\Lambda^\top+\Psi$ (testable) |
| Variance explained | Total (diagonal of $R$ equal to 1) | **Common** only ($\Psi$ absorbs the rest) |
| The components are… | **Combinations** of the variables | Assumed **causes** of the variables |
| Uniqueness of the solution | Unique (up to sign) | **Up to a rotation** |
| Goodness-of-fit test | No | Yes (maximum likelihood) |
| When? | Compress, visualize, preprocess | Build a **measurement scale** (questionnaires), test a theory |

Let us compare, on our data, how each of the two methods "sees" the quality of representation of each question:

```text
      share of variance (PCA, 2 comp.)  communality (FA, 2 factors)
q1                                0.66                         0.56
q2                                0.57                         0.41
q3                                0.59                         0.45
q4                                0.45                         0.28
q5                                0.66                         0.57
q6                                0.57                         0.41
q7                                0.64                         0.53
q8                                0.56                         0.41
mean                              0.59                         0.45
```

Over the eight questions, the share of variance captured averages $0.59$ for the two-component PCA and $0.45$ for the two-factor analysis. PCA attributes **more** variance to its components than factor analysis does to its factors: PCA treats all the variance of a question as "to be explained", whereas factor analysis accepts that part of it is noise specific to the question (the uniqueness). When the variables are highly correlated, the gap is small; when they are not, as here (the within-group correlations are around 0.4 to 0.5), it is noticeable.

### 3.2.7 The reveal: what had been programmed?

The data are simulated. Here is the truth: two latent factors (the quality of the products, the quality of the service) with a correlation of **0.30**, and true loadings of $(0.80,\ 0.70,\ 0.75,\ 0.60)$ for `q1` to `q4` on the first factor and $(0.80,\ 0.70,\ 0.75,\ 0.65)$ for `q5` to `q8` on the second. Each rating was then **rounded and clipped** between 1 and 5, as in a real questionnaire. Let us compare with what the method estimated:

```text
    true  estimated (varimax)  cross-loading
q1  0.80                 0.75           0.07
q2  0.70                 0.64           0.07
q3  0.75                 0.66           0.12
q4  0.60                 0.52           0.08
q5  0.80                 0.75           0.09
q6  0.70                 0.63           0.11
q7  0.75                 0.72           0.05
q8  0.65                 0.63           0.07
mean absolute error on the main loadings: 0.055
```

> ⚠️ **Why the estimate is not exact.** Three reasons. (1) The **sample** is finite (1,212 respondents): every estimate fluctuates. (2) The ratings were **rounded** to integers from 1 to 5, which weakens the correlations and therefore the loadings (rounding is a form of measurement noise). (3) The true factors are **correlated** (0.30), whereas varimax forces them to be orthogonal: it compensates by giving small **cross-loadings** to the questions of the other group, which explains the nonzero values in the last column.

### 3.2.8 Building two measurement scales

The practical goal of a factor analysis of a questionnaire is to **build scales**: a "products" score and a "service" score, each the mean of the questions in its group. We must then check that the questions of a group form a **consistent** set. The classic indicator is **Cronbach's alpha**:

$$\alpha=\frac{k}{k-1}\Bigl(1-\frac{\sum_{i=1}^k\operatorname{Var}(x_i)}{\operatorname{Var}\bigl(\sum_{i=1}^kx_i\bigr)}\Bigr).$$

It is 0 if the questions are uncorrelated and tends to 1 if they are all perfectly correlated; above 0.7, consistency is called acceptable (a common convention, not a universal law).


Both scales are **consistent** ($\alpha=0.74$ and $0.78$, above the 0.7 benchmark). Their correlation, $0.19$, is weaker than the **true** correlation of $0.30$ between the factors: this is the classic effect of **attenuation by measurement error** (each score contains noise specific to its questions, which dilutes the correlation between the underlying factors). Notice that the alpha of the eight questions together is still respectable ($0.73$), but it would be misleading to conclude that there is "a single dimension": a high alpha is compatible with **several** correlated dimensions. It is factor analysis, not alpha, that answers the question "how many dimensions?".

The underlying question remains: are these two scores related to customer behavior? We join them to the customer file (application 3.2 of the workbook details the steps) and look, among the customers who have placed an order, at their correlations with a few variables:

| | average order value | tenure | number of orders | age |
|---|---:|---:|---:|---:|
| "products" score | 0.24 | 0.04 | 0.20 | 0.03 |
| "service" score | 0.09 | 0.16 | 0.16 | −0.00 |


The two scales are **not redundant**: they are associated with different behaviors. The "products" score is the one more correlated with the **average order value** ($0.24$ versus $0.09$ for the "service" score), while the "service" score is the one more correlated with **tenure** ($0.16$ versus $0.04$). Both are related to the number of orders ($0.20$ and $0.16$), and customers who buy again are more satisfied on both counts. (Among the customers who bought again within twelve months, the average "products" score is $3.80$ versus $3.46$ for the others, and the "service" score is $3.68$ versus $3.41$.)

> 🧪 **The reveal.** This is exactly what had been programmed: the "products" factor mainly drives the order value (and the number of orders), the "service" factor drives tenure, and both increase the probability of repurchase. Note that factor analysis **knew nothing** about these links: it simply separated two dimensions, and their meaning appears when we then compare them with behavior.

> ⚠️ **What we can say, and what we cannot.** These correlations are **modest** (0.24 at most) and prove no causality: a satisfied customer may buy again for reasons that also influence the answers to the questionnaire. But the owner now has two reliable indicators, each summarizing four questions, to follow over time, and a clear working hypothesis: the **product** makes the order value, the **service** makes the loyalty. To check the share of each once the other factors are controlled for, we will need a regression model (chapters 1 and 2) or, for tenure, a survival model (chapter 5).

> ✅ **Key takeaways (factor analysis).**
>
> - The factor model writes $\Sigma=\Lambda\Lambda^\top+\Psi$: the covariances come from **common factors**, the rest is **uniqueness**. The **communality** of a variable is the share of its variance explained by the factors.
> - The loadings are defined only **up to an orthogonal rotation**: we choose the most readable rotation (**varimax** = simple structure; **oblique** if the factors are correlated).
> - We estimate by **principal axes** or **maximum likelihood**; the latter provides a **goodness-of-fit test** and lets us compare models with different $k$.
> - **PCA** = summarize; **factor analysis** = model hidden causes. They differ in the variance they explain (total versus common) and in the status of the axes.
> - For a questionnaire: build **scales**, measure their consistency (**Cronbach's alpha**), and do not confuse a high alpha with a single dimension.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercises 3.6 to 3.8.


## 3.3 Clustering

> 💡 **Intuition.** The owner has nearly two thousand customers in front of her and would like to know "who is like whom". Nobody has given her any labels ("loyal customer", "passing customer"): we want **the data themselves** to suggest groups. This is **clustering**: grouping individuals so that those in the same group are more like one another than like those in the other groups. There are two families of methods, simple and complementary: **k-means** (we fix the number of groups and optimize) and **hierarchical clustering** (we build a tree of successive merges).

> ⚠️ **A warning before we start.** A clustering algorithm **always returns clusters**, even when there are none. Give it a uniform cloud and it will cut it into pieces with the same confidence. Everything we will learn in this section (choosing the number of clusters, measuring their quality, testing their stability) serves to answer the real question: *do these clusters exist, or did I draw them myself?*

### 3.3.1 Being alike means being close: the notion of distance

A cluster is a set of points that are **close** to one another. So we need to define "close". The most common distance is the **Euclidean** distance: for two customers described by $p$ variables, $\mathbf x$ and $\mathbf y$,

$$d(\mathbf x,\mathbf y)=\sqrt{\sum_{j=1}^p(x_j-y_j)^2}.$$

As in PCA (section 3.1.5), **units matter**: if the average order value is in dollars and the number of orders in units, the distance will be dominated by the order value. We therefore almost always **standardize** the variables before clustering. Another limitation: the Euclidean distance makes sense only for **numerical** variables. For mixed variables (numerical and categorical), we use suitable distances (Gower's, for example); for purely categorical variables, we can go through multiple correspondence analysis (section 3.4).

### 3.3.2 K-means

**The objective.** We want to split $n$ points into $k$ clusters $C_1,\dots,C_k$ with centers (means) $\boldsymbol\mu_1,\dots,\boldsymbol\mu_k$ so as to minimize the **within-cluster variance** (also called within-cluster inertia):

$$W(C,\boldsymbol\mu)=\sum_{j=1}^k\sum_{i\in C_j}\|\mathbf x_i-\boldsymbol\mu_j\|^2.$$

Finding the partition that minimizes $W$ is a hard problem (the number of possible partitions is astronomical); we solve it **approximately** with **Lloyd's algorithm**, which alternates two simple steps:

1. **Assignment**: each point joins the cluster whose center is closest.
2. **Update**: each center is replaced by the **mean** of the points in its cluster.

We repeat until no point changes cluster.

**Worked by hand.** Six customers described by a single variable (their average order value, in tens of dollars): $1,\ 2,\ 4,\ 9,\ 11,\ 12$. We want $k=2$ clusters and choose, at random, the initial centers $\mu_1=1$ and $\mu_2=4$.

- *Assignment 1.* Points $1$ and $2$ are closer to $\mu_1=1$; point $4$ is its own center; $9$, $11$ and $12$ are closer to $4$ than to $1$. Clusters: $\{1,2\}$ and $\{4,9,11,12\}$.
- *Update 1.* The new means are $\mu_1=1.5$ and $\mu_2=(4+9+11+12)/4=9$.
- *Assignment 2.* Point $4$ is now $2.5$ away from $\mu_1$ and $5$ away from $\mu_2$: **it changes cluster**. Clusters: $\{1,2,4\}$ and $\{9,11,12\}$.
- *Update 2.* Means: $\mu_1=7/3\approx2.33$ and $\mu_2=32/3\approx10.67$.
- *Assignment 3.* Nobody moves anymore: the algorithm stops.

Let us follow the within-cluster variance $W$. With the starting centers $(1,\ 4)$ and the clusters $\{1,2\}$ and $\{4,9,11,12\}$, $W=(0+1)+(0+25+49+64)=139$. After the first update (centers $1.5$ and $9$), $W=0.5+38=38.5$; after the second assignment, $W=19.75$; after the second update, $W=28/3\approx9.33$. **$W$ has only gone down**: $139\to38.5\to19.75\to9.33$.

A small program that tracks $W$ at each step finds exactly these numbers and stops in the third round, when the centers no longer move.


> 📐 **Why the algorithm converges: $W$ can only go down.**
>
> - **The assignment step cannot increase $W$**: with the centers fixed, each point contributes its squared distance to its center; placing it in the cluster of the closest center minimizes its contribution.
> - **The update step cannot increase $W$**: with the clusters fixed, the mean is the point that minimizes the sum of squared distances to the points of the cluster. Indeed, for any point $\mathbf m$,
> $$\sum_{i\in C}\|\mathbf x_i-\mathbf m\|^2=\sum_{i\in C}\|\mathbf x_i-\bar{\mathbf x}_C\|^2+|C|\,\|\bar{\mathbf x}_C-\mathbf m\|^2,$$
> (expand after inserting $\bar{\mathbf x}_C$; the cross term vanishes because $\sum_i(\mathbf x_i-\bar{\mathbf x}_C)=0$), so the minimum is reached at $\mathbf m=\bar{\mathbf x}_C$.
>
> $W$ is therefore a **decreasing sequence bounded below by 0**. Since there is only a **finite** number of possible partitions and $W$ strictly decreases as long as the partition changes, the algorithm stops after a finite number of steps. $\square$
>
> **But be careful**: it stops at a **local minimum**, not necessarily the global one. The result depends on the starting centers.

**The starting centers: k-means++ and restarts.** Two precautions help avoid bad local minima. First, **several random starts** (we keep the solution with the smallest $W$). Second, the **k-means++** initialization: the first center is drawn at random among the points, then each following center is drawn with a probability proportional to the **squared distance** to the closest center already chosen. The starting centers are thus well spread out. The full algorithm (Lloyd, k-means++ and ten restarts) takes about twenty lines of NumPy; we write it step by step in application 3.3 of the workbook.


**A dataset with real clusters.** To see the algorithm succeed, we need data that **contain** clusters. Let us simulate (with a fixed seed) 600 customers from three distinct profiles, described by their yearly number of orders and their average order value:

- the **occasional** customers (300): few orders, small order value;
- the **loyal** customers (200): many orders, medium order value;
- the **gift** customers (100): few orders but a very large order value (they are buying a valuable present).


Here is the `scikit-learn` call on these data (`Zs` holds the standardized variables):

```python
from sklearn.cluster import KMeans

km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Zs)
print(round(km.inertia_, 1), np.bincount(km.labels_).tolist())
```
<!--output-->
```text
188.1 [191, 310, 99]
```

Our own implementation (the one in the workbook) finds **exactly** the same inertia (188.1). The cluster sizes ($191$, $310$ and $99$; the order of the labels is arbitrary) are close to the true ones ($200$, $300$ and $100$), and the agreement with the programmed profiles is excellent ($\mathrm{ARI}\approx0.94$). It is not perfect, and never will be: the clouds of the "occasional" and "loyal" customers overlap a little, and customers near the boundary can end up on the wrong side.

> 💡 **The adjusted Rand index (ARI).** To compare two partitions without having to number the clusters in the same way, we count **pairs of points**: a pair is "in agreement" if both partitions put its two points together, or both put them apart. The Rand index is the proportion of pairs in agreement; the **adjusted** version removes the agreement expected by chance, so that $\mathrm{ARI}=1$ means identical partitions and $\mathrm{ARI}\approx0$ means chance agreement. We will use it to measure both accuracy (against the truth, when we have it) and **stability** (between two runs).

![Lloyd's algorithm on the 600 simulated customers (standardized variables): k-means++ initialization, first updates, then the final solution. The diamonds are the centers; each point takes the color of the closest center.](figures/ch03-kmeans-iterations.png)

### 3.3.3 How many clusters?

We must choose $k$ **before** running the algorithm, and the within-cluster variance $W$ **cannot serve as a criterion**: the smallest achievable $W$ always decreases as $k$ increases (with $k=n$, each point is its own cluster and $W=0$). There are two tools.

**1. The elbow.** We plot $W(k)$ for $k=1,2,3,\dots$ and look for the point where the decrease slows down sharply: adding one more cluster no longer brings much.

**2. The silhouette.** For each point $i$, we compute:

- $a(i)$: the average distance from $i$ to the **other points of its own cluster** (is it really "at home"?);
- $b(i)$: the average distance from $i$ to the points of the **nearest neighboring cluster** (the best "plan B").

The silhouette of point $i$ is

$$s(i)=\frac{b(i)-a(i)}{\max\bigl(a(i),\,b(i)\bigr)}\in[-1,1].$$

Close to $1$: the point is well inside its cluster. Close to $0$: it is on the border. Negative: it is probably misclassified. The **average silhouette** over all points measures the overall quality of the partition; we choose the $k$ that maximizes it.

*By hand, on our six customers* ($\{1,2,4\}$ and $\{9,11,12\}$): for point $4$, $a=(|4-1|+|4-2|)/2=2.5$ and $b=(|4-9|+|4-11|+|4-12|)/3=20/3\approx6.67$, so $s(4)=(6.67-2.5)/6.67=0.625$. For the six points together, the silhouettes are $0.793$, $0.827$, $0.625$, $0.625$, $0.827$ and $0.793$, hence an average silhouette of $0.748$ (the library function gives the same number).


Let us apply the two tools to the **three simulated clusters**: the right number is known, it is 3. Can we find it again?

```text
          W  average silhouette
k                              
1  1200.000                 NaN
2   607.380               0.533
3   188.103               0.676
4   140.201               0.582
5   123.191               0.402
6   108.734               0.387
7    97.185               0.396
```

The two readings agree. The **within-cluster variance** collapses from $1{,}200$ to $607$ and then to $188$ as we go from $1$ to $2$ to $3$ clusters (for $k=1$, $W=n\times p=600\times2=1{,}200$ because the variables are standardized), then decreases only slowly: the **elbow** is clear at $k=3$. The **average silhouette** reaches its maximum at $k=3$ ($0.676$) and drops afterwards. Both tools find the right number of clusters. To interpret an average silhouette, conventional benchmarks are used (Kaufman and Rousseeuw): above $0.5$, the structure is real; between $0.25$ and $0.5$, it is weak; below $0.25$, we cannot say that there is any structure. These benchmarks are only **indicative**: strongly skewed variables produce high silhouettes even without any cluster, and a silhouette can be interpreted only by comparing it with that of a structureless control cloud (see exercise 3.12 in the workbook).

![Choosing the number of clusters: within-cluster variance (the elbow) and average silhouette, for the simulated customers with three true profiles and for the shop's real customers.](figures/ch03-choosing-k.png)

### 3.3.4 Hierarchical clustering

Here, we do not fix $k$ in advance: we build **a tree** of groupings. The **bottom-up** (agglomerative) algorithm is disarmingly simple:

1. at the start, each point is a cluster of its own;
2. **merge** the two closest clusters;
3. repeat until only one cluster is left.

We still have to define the **distance between two clusters**: this is the **linkage criterion**.

| Criterion | Distance between two clusters $A$ and $B$ | Typical effect |
|---|---|---|
| **Single** | $\min_{a\in A,b\in B}d(a,b)$: the two closest points | **elongated** clusters (chaining effect), sensitive to isolated points |
| **Complete** | $\max_{a\in A,b\in B}d(a,b)$: the two farthest points | **compact** clusters of comparable diameter |
| **Average** | mean of the $d(a,b)$ | a compromise |
| **Ward** | increase in $W$ caused by the merge: $\dfrac{|A||B|}{|A|+|B|}\|\bar a-\bar b\|^2$ | **spherical** clusters of similar size, comparable to k-means |

**Worked by hand, on five customers** described by one variable: $A=0,\ B=1,\ C=4,\ D=6,\ E=11$.

- *Merge 1*: the closest pair is $\{A,B\}$ (distance $1$).
- *Merge 2*: the next closest is $\{C,D\}$ (distance $2$).
- *Merge 3*: we merge $\{A,B\}$ and $\{C,D\}$. The distance between them depends on the criterion: **single** $\min=d(B,C)=3$; **complete** $\max=d(A,D)=6$.
- *Merge 4*: we attach $E$. **Single** distance $=d(D,E)=5$; **complete** distance $=d(A,E)=11$.


The merge heights confirm the calculation by hand: $1,\,2,\,3,\,5$ for single linkage and $1,\,2,\,6,\,11$ for complete linkage. The **dendrogram** draws this tree, the height of each merge being the distance at which it took place. **Cutting the tree** at a given height gives a partition: the lower the cut, the more clusters there are.

> 💡 **Reading a dendrogram.** A long vertical branch before a merge signals that two **well-separated** clusters have been forced together: that is where to cut. If all the merges happen at gradually increasing heights (no jump), the data contain no clear clusters.

Let us apply it to the 600 simulated customers (Ward's criterion, standardized variables), and compare the resulting three-cluster partition with that of k-means. (For the drawing, we show only 40 customers: a dendrogram with 600 leaves would be unreadable.)


The **last two merges** take place at heights $29.1$ and $34.3$, versus $6.1$ and $9.3$ for the two before them: the tree makes a **big jump** before going from three clusters to two, then to one. This is the sign that there are three clusters. The three-cluster cut gives back the three profiles (ARI of $0.96$ against the true profiles) and almost coincides with k-means ($0.97$): on clusters this well separated, the two methods agree. The cophenetic correlation of $0.82$ indicates that the tree represents the distances well.

> 📐 **The cophenetic correlation.** The *cophenetic distance* between two points is the height at which they are merged in the tree. The correlation between these distances and the true distances measures **how faithful the tree is** to the data: close to 1, the tree summarizes the distances well; if it is low, the tree distorts them.

![Dendrogram of 40 simulated customers (Ward's criterion). The dashed line cuts the tree into three clusters, shown in color; notice how high the two final merges are compared with the earlier ones.](figures/ch03-dendrogram.png)

**K-means or hierarchical?** K-means scales very well (millions of points), but it requires $k$ in advance and finds only "rounded" clusters. Hierarchical clustering gives a view **at every scale** and does not depend on an initialization, but it needs to store the roughly $n^2/2$ distances (it rarely goes beyond a few tens of thousands of points), and its merges are final: an early mistake is never corrected.

### 3.3.5 An honest segmentation of the shop's customers

Let us move on to the **real** customers (those in `customers.csv`, which are simulated but **without** programmed segments, as in most real situations). We describe each customer by four variables: number of orders per year, average order value, tenure and age. We leave out annual spending (it is almost the product of two other variables) and the customers without any order (average order value of zero).

```text
customers kept: 1740 of 2000
          W  average silhouette
k                              
1  6956.000                 NaN
2  5526.143               0.224
3  4607.880               0.228
4  3812.099               0.242
5  3243.262               0.246
6  3029.588               0.232
7  2826.824               0.223
8  2658.348               0.201
```

On the real customers, the within-cluster variance decreases **gradually** from $6{,}956$ to $2{,}658$, without a sharp elbow (the orange curve in the figure comes down with no clear break), and the average silhouette **never exceeds $0.25$** (maximum $0.246$ at $k=5$, similar values for all the other $k$). According to the benchmarks above, we cannot say that there is a cluster structure.

Compare with the table of the simulated customers (3.3.3): on data that contain real clusters, the silhouette reaches a **clear** maximum ($0.68$) at the right $k$; here, nothing of the kind. The data do not split naturally.

This finding does not forbid **segmenting**: for commercial use, we are entitled to cut a continuum into convenient slices, just as we cut ages into ten-year bands, provided we **do not claim** to have discovered natural types of customers. Let us take $k=4$ and describe the clusters:

```text
         size  orders  order_value  tenure   age  share
segment                                                
3         695     3.2         46.8    16.8  28.8   40.0
1         282     4.0         63.0    52.9  36.6   16.0
2         237    11.2         67.9    20.8  34.3   14.0
0         526     3.4         76.4    17.5  45.4   30.0
```

Four readable profiles emerge, as long as we name them with care:

- **Segment 3** (40% of the customers): the **youngest** (29 on average), with the **smallest order value** (\$47);
- **Segment 0** (30%): the **oldest** (45), with the **largest order value** (\$76);
- **Segment 2** (14%): the **regulars**, with 11 orders per year on average, versus 3 to 4 for the others;
- **Segment 1** (16%): the **long-standing** customers, with an average tenure of 53 months, versus 17 to 21 for the others.

These portraits are **useful** (we will not send the same message to a student and to a long-standing customer), but they describe *tendencies*, not types: each segment contains very varied customers.

It remains to test whether these segments are **stable**: if we drew other customers from the same population, would we find the same clusters? We re-estimate k-means on 30 bootstrap samples (Volume I, section 3.3.5), assign **all** the original customers to the cluster of the closest center, and compare with the reference partition using the ARI.


The simulated customers with real clusters give an **almost perfect** stability (mean ARI $0.994$, minimum $0.985$: we find practically the same partition whatever the sample). On the real customers, stability is **decent on average** ($0.86$), but the **worst case** is bad ($0.51$): on some samples, the split is very different from the reference.

> ⚠️ **Stability is not existence.** A partition can be reproducible without corresponding to real clusters: with 1,740 customers, k-means finds roughly the same four "slices" on most draws, like someone who always cuts a cake in the same places. Stability is a **necessary** condition (an unstable partition is surely arbitrary), never a **sufficient** one. That is why we combine it with the silhouette and the elbow.

![The shop's customers (standardized variables) projected onto the first two principal components, colored by k-means segment (k = 4). The segments touch one another: they slice up a continuous cloud.](figures/ch03-customer-segments.png)

> 🧪 **The reveal.** No segment had been programmed in these data: the variables were generated without any notion of "customer type". Yet k-means returned four clusters, just as serious-looking as the three simulated profiles. Only the **indicators** (silhouette below $0.25$, no elbow, poor stability in the worst case) could warn us that they were not real. That is why a segmentation should never be delivered without these diagnostics.

### 3.3.6 The pitfalls of clustering

> ⚠️ **1. K-means assumes "rounded" clusters.** Because it minimizes distances to centers, it cuts space into polyhedra and fails on shapes that are elongated, curved or of very unequal sizes. Hierarchical clustering with single linkage, by contrast, follows chains of neighboring points. A classic example, below: two crescent "moons". K-means cuts across them (adjusted Rand index of $0.23$ with the true partition), whereas hierarchical clustering with single linkage recovers them perfectly (index of $1.0$).


![Two crescent moons. Left: k-means cuts each crescent in two. Right: hierarchical clustering with single linkage follows the shape of the crescents.](figures/ch03-moons.png)

> **2. The scale of the variables** decides the result: without standardization, the variable with the largest variance rules (section 3.1.5).
>
> **3. Outliers** pull a center toward them (the mean is sensitive to extremes) or form single-point clusters.
>
> **4. Dimension.** When the number of variables is large, all distances tend to look alike (the "curse of dimensionality") and the notion of "close" loses its meaning. First reduce the dimension (PCA, section 3.1), then cluster the scores.
>
> **5. The choice of $k$ is never "objective"**: the elbow is an impression, the silhouette a compromise. Document the choice, test several values, and check the stability and the **usefulness** of the split for the decision at hand.
>
> **6. No truth to compare with.** Unlike in a regression, there is no variable to predict: the quality of a clustering can be measured only by internal indicators (silhouette, stability) or by its **practical value**.

> ✅ **Key takeaways (clustering).**
>
> - Clustering means grouping points that are **close**; **standardize** first.
> - **K-means**: minimize $W=\sum_j\sum_{i\in C_j}\|\mathbf x_i-\boldsymbol\mu_j\|^2$ with Lloyd's algorithm (assignment / update); $W$ decreases at each step, but we only reach a **local minimum**: use **k-means++** initialization and several starts.
> - **$k$**: never chosen with $W$ alone; look at the **elbow**, the **silhouette** $s(i)=\frac{b-a}{\max(a,b)}$, and above all the **stability** (bootstrap + ARI).
> - **Hierarchical**: merge step by step; the **linkage criterion** (single, complete, average, Ward) determines the shape of the clusters; the **dendrogram** shows every scale.
> - A clustering algorithm **always returns clusters**: without indicators of quality and stability, we cannot know whether they exist.

> 📒 **Practice.** Workbook, chapter 3: application 3.3, exercises 3.9 to 3.12.


## 3.4 ➕ Going further: correspondence analysis (CA and MCA)

> 🧭 **Optional section.** It extends the idea of PCA to **categorical variables** (channel, city, age group), for which mean and variance make no sense. You can skip it without losing the thread of the chapter. It relies on the chi-squared test of Volume I (section 3.4.6) and on the singular value decomposition (Volume I, section 1.1.4).

> 💡 **Intuition.** PCA looks at a cloud of points in a space of numbers. But how do you "draw" a table that crosses the acquisition channel (three categories) with the size of the average order (four tiers)? **Correspondence analysis** (CA) turns a contingency table into **two clouds of points** (one for the rows, one for the columns), placed on the same map, so that **two categories pointing in the same direction on the map tend to be associated** in the data. As for **multiple correspondence analysis** (MCA), it is CA applied to several categorical variables at once.

### 3.4.1 The starting point: a contingency table

Let us take the customers who have already ordered (1,740 out of 2,000) and cross their **acquisition channel** with the **tier of their average order value**, defined by the quartiles: from "very small" for the lowest quarter to "very large" for the highest quarter.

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


### 3.4.3 Reading the map

The coordinates of the three channels (rows), then of the four order tiers (columns), on the first two axes are:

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


The chi-squared test does not reject independence ($p=0.62$), and the total inertia ($0.0047$) is of the same order of magnitude as what **chance alone** produces (on average $\text{df}/n$ under independence, here $0.0057$). Yet axis 1 "explains" $74\%$ of the inertia and axis 2 the remaining $26\%$: a $3\times6$ table has only two nontrivial axes, which therefore **always** share 100% of the inertia, whatever the table. The right-hand map in the figure shows nicely spread points, but on a tiny scale (of the order of $\pm0.1$, versus $\pm0.45$ on the left). **A percentage of inertia never proves anything**: look first at the chi-squared test and at the **total inertia**, which measures the strength of the association.

### 3.4.4 Multiple correspondence analysis (MCA)

To study **several** categorical variables at once (say $Q$ of them), we recode each individual as a vector of indicators: for the variable "channel", three columns (0 or 1), only one of which equals 1. We obtain the **complete indicator matrix** $Z$, with $n$ rows and $J=\sum_q J_q$ columns ($J_q$ categories for variable $q$). MCA is simply **the correspondence analysis of this table $Z$**, with the same formulas.

Let us apply it to six variables: channel, city, age group, order tier, welcome offer and repurchase within 12 months.


Two remarks on these numbers. First, the total inertia of an MCA is **always** $(J-Q)/Q$, whatever the data: here $(20-6)/6\approx2.33$ (the number of categories minus the number of variables, divided by the number of variables). Second, the eigenvalues decrease **very slowly**, so the percentages of inertia are low ($10.1\%$ and $8.4\%$ for the first two axes): this is normal in MCA; it is an effect of the coding, not a sign that there is no structure. A classic correction, due to **Benzécri**, keeps only the eigenvalues greater than $1/Q$ and transforms them into

$$\lambda_k^{\text{corr}}=\Bigl(\frac{Q}{Q-1}\Bigr)^2\Bigl(\lambda_k-\frac1Q\Bigr)^2\qquad(\lambda_k>1/Q),$$

which gives more realistic percentages (six eigenvalues exceed $1/Q=0.1667$):


To find out **which variable builds which axis**, we compute the **contributions**: that of category $j$ to axis $k$ is $c_j\,G_{jk}^2/\sigma_k^2$ (these sum to 1 over the categories of one axis). Adding them up by variable shows which variables "make" each axis.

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


## 3.5 ➕ Going further: discriminant analysis

> 🧭 **Optional section.** It bridges this chapter (where we look for unknown groups) and chapter 2 (where we predict a category from variables). It assumes you know the logistic regression of section 2.2, and uses Bayes' theorem and the normal distribution from Volume I (sections 2.1 and 2.2); the **multivariate** normal distribution is recalled in 3.5.1.

> 💡 **Intuition.** So far, we have looked for groups **without knowing** what they look like. Here, we **know** the groups (the customers who bought again, those who did not) and we want two things: (1) **classify** a new customer into the right group, (2) **describe** what best separates the groups. The idea of **discriminant analysis** is elegant: we assume that, **within each group**, the variables follow a normal distribution, and we apply Bayes' theorem to compute the probability of belonging to each group given what we observe.

### 3.5.1 Bayes' rule with Gaussian groups

Take $K$ groups with prior probabilities $\pi_1,\dots,\pi_K$ (the share of each group in the population). Suppose that within group $k$, the vector of variables $\mathbf x\in\mathbb R^p$ follows a normal distribution $\mathcal N(\boldsymbol\mu_k,\Sigma_k)$, with density $f_k$. As a reminder, the density of a multivariate normal distribution is

$$f(\mathbf x)=(2\pi)^{-p/2}\,|\Sigma|^{-1/2}\exp\bigl(-\tfrac12(\mathbf x-\boldsymbol\mu)^\top\Sigma^{-1}(\mathbf x-\boldsymbol\mu)\bigr);$$

with $p=1$, we get back the usual normal distribution with mean $\mu$ and variance $\Sigma=\sigma^2$. Bayes' theorem gives

$$\mathbb P(G=k\mid\mathbf x)=\frac{\pi_k\,f_k(\mathbf x)}{\sum_l\pi_l\,f_l(\mathbf x)}.$$

The most natural classification rule is to **choose the group with the largest posterior probability**, that is, the largest $\pi_kf_k(\mathbf x)$. Taking the logarithm (which preserves the order):

$$\ln\bigl(\pi_kf_k(\mathbf x)\bigr)=\ln\pi_k-\tfrac12\ln|\Sigma_k|-\tfrac12(\mathbf x-\boldsymbol\mu_k)^\top\Sigma_k^{-1}(\mathbf x-\boldsymbol\mu_k)+\text{constant}.$$

> 📐 **The special case of a common covariance (LDA).** Suppose that **all the groups have the same covariance matrix**: $\Sigma_k=\Sigma$. The terms $-\tfrac12\ln|\Sigma|$ and $-\tfrac12\mathbf x^\top\Sigma^{-1}\mathbf x$ are then identical for all the groups: they do not change the classification. Expanding the square, what remains is the **linear discriminant function**
>
> $$\boxed{\delta_k(\mathbf x)=\mathbf x^\top\Sigma^{-1}\boldsymbol\mu_k-\tfrac12\boldsymbol\mu_k^\top\Sigma^{-1}\boldsymbol\mu_k+\ln\pi_k}$$
>
> and we classify $\mathbf x$ into the group with the largest $\delta_k$. The boundary between two groups $k$ and $l$ is the set of $\mathbf x$ where $\delta_k=\delta_l$: this is a **first-degree** equation in $\mathbf x$, hence a **hyperplane**. That is where the name **linear discriminant analysis** (LDA) comes from. If we drop the assumption $\Sigma_k=\Sigma$, the quadratic terms no longer cancel and the boundary is a quadric: this is **quadratic discriminant analysis** (QDA).

**Worked by hand, with a single variable.** The owner records the satisfaction (from 1 to 5) of each customer. Among those who did **not** buy again, the mean satisfaction is $\mu_0=3$; among those who did, $\mu_1=4$. In both groups, the standard deviation is $\sigma=0.8$. For two groups and one variable, the rule "$\delta_1(x)>\delta_0(x)$" is equivalent to

$$x>\frac{\mu_0+\mu_1}{2}+\frac{\sigma^2}{\mu_1-\mu_0}\ln\frac{\pi_0}{\pi_1}.$$

- **Groups of equal size** ($\pi_0=\pi_1=0.5$): the logarithm is zero, and the threshold is the **midpoint** of the two means, $3.5$. Above $3.5$, we predict "buys again".
- **Many customers who do not buy again** ($\pi_0=0.7$, $\pi_1=0.3$): the threshold becomes $3.5+\dfrac{0.64}{1}\ln\dfrac{0.7}{0.3}\approx3.5+0.64\times0.847\approx4.04$. Since most of the population does not buy again, the rule becomes **more demanding** before predicting "buys again": the threshold has moved toward the rare group.


### 3.5.2 Estimating the model

In practice, the parameters are unknown: we replace them with their estimates on a training sample:

- $\hat\pi_k=n_k/n$, the proportion of each group;
- $\hat{\boldsymbol\mu}_k$: the mean of the observations in group $k$;
- the **pooled within-group covariance** (for LDA), a weighted mean of the covariances of the groups, with the divisor $n-K$ (the same argument as in Volume I, section 3.2.3, for the unbiased variance):

$$\hat\Sigma=\frac{1}{n-K}\sum_k\sum_{i\in G_k}(\mathbf x_i-\hat{\boldsymbol\mu}_k)(\mathbf x_i-\hat{\boldsymbol\mu}_k)^\top.$$

> ⚠️ **The number of parameters.** LDA estimates $Kp$ means and $p(p+1)/2$ covariances (a single matrix); QDA estimates $Kp$ means and $K\,p(p+1)/2$ covariances (one matrix per group). For $p=3$ variables and $K=2$ groups: $6+6=12$ parameters (plus the proportions) for LDA, versus $6+12=18$ for QDA. With $p=30$ variables, the difference becomes huge (465 covariance parameters versus 930). QDA is more **flexible** but more **variable**: with little data, the simpler LDA is often better even when its assumptions are not quite true. This is the bias–variance trade-off of Volume I.

**An example on the data: predicting repurchase.** Let us go back to the satisfaction questionnaire (section 3.2.8). Each respondent has two scores (products, service) and an age, and we know whether they **bought again within 12 months** (`repurchase_12m`). We set aside 362 respondents to **test** the rule on data it has never seen (evaluation on test data is studied in depth in Volume III); the rest (850) are used to fit it.


Written by hand (three small functions: estimate, compute the scores $\delta_k$, deduce the probabilities; see application 3.5 in the workbook), LDA estimates, on the 850 training respondents, prior probabilities of $0.499$ and $0.501$ and the following means:

| | product score | service score | age |
|---|---:|---:|---:|
| no repurchase | 3.46 | 3.42 | 36.82 |
| repurchase | 3.78 | 3.68 | 35.60 |


Let us now evaluate the rule on the 362 test respondents, and compare it with the library (`scikit-learn`) and with QDA:

| | accuracy (test) | AUC (test) |
|---|---:|---:|
| LDA | 0.657 | 0.705 |
| QDA | 0.638 | 0.708 |


> 💡 **Reading accuracy and AUC.** **Accuracy** is the proportion of correct predictions. The **AUC** (area under the ROC curve) measures the model's ability to **rank** individuals: it is the probability that a customer who buys again receives a higher score than a customer who does not (0.5: chance; 1: perfect). These two measures and their pitfalls are covered in Volume III; for now, simply remember that we compute them **on test data**, never on the data used for fitting.

The rule written by hand reproduces the library's (same predictions, probabilities identical to within $0.0005$). The result is modest: the confusion matrix shows $121+117=238$ correct predictions out of 362, about two out of three ($65.7\%$). This is better than chance (tossing a coin would give an accuracy of $50\%$) but far from a reliable prediction: 55 customers who did not buy again are predicted to do so, and 69 who did buy again go unnoticed. This is normal: measured satisfaction is only **one** determinant of repurchase among others, and repurchase is inherently uncertain. Notice also that **QDA does no better** than LDA ($63.8\%$ versus $65.7\%$ accuracy, almost identical AUCs): its 6 extra covariance parameters bring nothing. The gap of 2 points is of the order of the noise in a test sample of 362 people, so we should conclude nothing more than "it does no better". This suggests that the common covariance assumption is reasonable here.

### 3.5.3 LDA and logistic regression: two routes to the same boundary

Let us compute the **logarithm of the ratio of the posterior probabilities** (the "log-odds") of two groups, with the common covariance:

$$\ln\frac{\mathbb P(G=1\mid\mathbf x)}{\mathbb P(G=0\mid\mathbf x)}=\delta_1(\mathbf x)-\delta_0(\mathbf x)=\underbrace{\ln\frac{\pi_1}{\pi_0}-\tfrac12(\boldsymbol\mu_1+\boldsymbol\mu_0)^\top\boldsymbol\beta}_{\beta_0}+\boldsymbol\beta^\top\mathbf x,\qquad \boldsymbol\beta=\Sigma^{-1}(\boldsymbol\mu_1-\boldsymbol\mu_0).$$

(We used the identity below, which you can check by expanding.)

$$\tfrac12(\boldsymbol\mu_0^\top\Sigma^{-1}\boldsymbol\mu_0-\boldsymbol\mu_1^\top\Sigma^{-1}\boldsymbol\mu_1)=-\tfrac12(\boldsymbol\mu_1+\boldsymbol\mu_0)^\top\Sigma^{-1}(\boldsymbol\mu_1-\boldsymbol\mu_0).$$

The log-odds are therefore **linear in $\mathbf x$**: this is precisely the form of the logistic regression model of section 2.2, $\ln\frac{p}{1-p}=\beta_0+\boldsymbol\beta^\top\mathbf x$.

The two methods thus have **the same form**, but they do **not compute** the coefficients in the same way:

- **LDA** estimates the means and the covariance, then deduces $\boldsymbol\beta=\hat\Sigma^{-1}(\hat{\boldsymbol\mu}_1-\hat{\boldsymbol\mu}_0)$: it models **how the $\mathbf x$ are distributed in each group** (a *generative* model);
- **logistic regression** directly maximizes the likelihood of $P(G\mid\mathbf x)$ (a *discriminative* model) and says nothing about the distribution of the $\mathbf x$.

Let us compare the coefficients of the three calculations on our data:

```text
               LDA (formula)  LDA (scikit-learn)  logistic regression
intercept             -3.345              -3.353               -3.341
product_score          0.663               0.664                0.663
service_score          0.401               0.402                0.399
age                   -0.013              -0.013               -0.013
AUC of the logistic regression (test): 0.705
```

The three columns are almost identical. When the data really are Gaussian with a common covariance, LDA is slightly **more efficient** (it exploits the assumption about the shape); when they are not, logistic regression is more **robust** (it makes no assumption about the distribution of the $\mathbf x$). In practice, with variables that are not Gaussian (a 0/1 variable such as the welcome offer, for example), **logistic regression** is preferable (section 2.2).

> 🧪 **The reveal.** In the simulation, the log-odds of repurchase change by $+0.45$ per unit of the latent "products" factor, by $+0.35$ per unit of the "service" factor, and by $-0.015$ per year of age (plus the effects of the welcome offer and of the shop channel, which we did not include here). The coefficients of the **scores** are not directly comparable with those of the **factors**: a latent factor has a standard deviation of 1, while a score is a mean of ratings from 1 to 5 whose standard deviation is smaller (about 0.7), so that one unit of score corresponds to more than one unit of factor. What we can compare is the **sign** and the **order**: the "products" score weighs more than the "service" score, just like the factors, and age has a negative effect of about $-0.013$ per year, very close to the programmed $-0.015$ (age, for its part, is measured without error).

### 3.5.4 Fisher: the projection that best separates the groups

There is another, geometric way to arrive at LDA, due to R. A. Fisher. Instead of a probability model, we look for **the direction $\mathbf a$ onto which to project the data** so that the groups are as far apart as possible, that is, so as to maximize the ratio

$$J(\mathbf a)=\frac{\mathbf a^\top B\,\mathbf a}{\mathbf a^\top W\,\mathbf a}=\frac{\text{variance between the groups}}{\text{variance within the groups}},$$

where $B$ is the **between**-group covariance (the spread of the group means around the overall mean) and $W$ the **within**-group covariance (the matrix $\hat\Sigma$ above). Setting the gradient to zero leads to a **generalized eigenvalue problem** (as in PCA, section 3.1.3): $W^{-1}B\,\mathbf a=\lambda\mathbf a$. With $K$ groups, the matrix $B$ has rank at most $K-1$: there are **at most $K-1$ useful discriminant axes**. LDA then becomes a technique for **supervised dimension reduction**: unlike PCA, which looks for the direction of largest **total** variance, it looks for the direction that **separates the known groups**.

Let us illustrate this with the **600 simulated customers** of section 3.3, whose three profiles are known (occasional, loyal, gifts). The variables are their two standardized characteristics.


With three groups and two variables, there are two discriminant axes (at most $K-1=2$). The first carries two thirds of the separating power ($65.5\%$), the second the remaining third ($34.5\%$): both axes are useful, which is natural since the three profiles spread out in both directions of the plane. Both methods classify very well (more than $98\%$ of the 600 customers). QDA does **slightly better** ($99.2\%$ versus $98.3\%$, that is, five more customers correctly classified): the three profiles do not have the same spread (the "gift" customers have a much more variable order value than the others), so the common covariance assumption is false, and curved boundaries fit a little better. A word of caution: this is the accuracy on the **training** data (see pitfall 5), and the gap is small.

![Decision boundaries of LDA (left, straight) and QDA (right, curved) on the 600 simulated customers of section 3.3. Each point is colored by its true profile; the background color is the predicted class.](figures/ch03-lda-boundaries.png)

### 3.5.5 The pitfalls of discriminant analysis

> ⚠️ **1. The Gaussian assumption.** Within a group, the variables must be roughly normal. This is violated by binary variables, counts and strongly skewed variables (amounts): transform them (for example with a logarithm, Volume I, section 3.1.5) or use logistic regression (section 2.2).
>
> **2. The common covariance.** Check it (compare the covariances of the groups): if it is false and you have plenty of data, prefer QDA; otherwise, LDA is more stable.
>
> **3. The prior probabilities.** They move the boundary (see the example worked by hand). By default, we take the proportions of the training sample: this assumes that future individuals will come in the same proportions. If you classify customers whose mix differs from that of the sample, you must change them.
>
> **4. Many variables, few individuals.** $\hat\Sigma$ becomes unstable, then impossible to invert when $p>n-K$. We regularize (methods of Volume III) or first reduce the dimension with PCA.
>
> **5. Evaluation on the training data is misleading.** A rule fitted to a sample almost always classifies that sample better than new data: evaluate on a test sample or by cross-validation (Volume III).

> ✅ **Key takeaways (discriminant analysis).**
>
> - With Gaussian groups, **Bayes' rule** classifies an individual into the group with the largest posterior probability.
> - **LDA** (common covariance): discriminant function $\delta_k(\mathbf x)=\mathbf x^\top\Sigma^{-1}\boldsymbol\mu_k-\frac12\boldsymbol\mu_k^\top\Sigma^{-1}\boldsymbol\mu_k+\ln\pi_k$, **linear boundaries**; **QDA** (one covariance per group): **quadratic** boundaries, more flexible but more variable.
> - The log-odds of LDA are **linear**: the same form as **logistic regression** (section 2.2), estimated differently (generative versus discriminative model).
> - **Fisher**: LDA maximizes the ratio of between-group to within-group variance; with $K$ groups, there are at most $K-1$ discriminant axes.
> - The prior probabilities move the threshold; always evaluate on test data.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.13.


## Chapter 3 summary

You can now:

- **summarize** a table of numerical variables with a **PCA**: write it as the diagonalization of the covariance matrix (or the SVD of the centered table), choose between covariance and correlation (**standardize** when the units differ), choose the number of components (scree plot, Kaiser, **parallel analysis**), read loadings, scores and biplot, and measure what is lost (the sum of the discarded eigenvalues);
- tell PCA, which **summarizes**, from **factor analysis**, which **models** the correlations with hidden factors ($\Sigma=\Lambda\Lambda^\top+\Psi$); estimate, **test the fit**, choose the number of factors, **rotate** the axes (varimax) without changing the fit, and build measurement scales (Cronbach's alpha);
- **group without labels**: **k-means** (Lloyd's algorithm, k-means++, local minimum), **hierarchical clustering** (linkage criteria, dendrogram); **choose $k$** (elbow, silhouette) and above all **check that there are clusters** (silhouette, stability by bootstrap and ARI);
- (optionally) extend the idea to **categorical variables** with **correspondence analysis** (SVD of the standardized residuals, inertia $=\chi^2/n$) and **MCA**;
- (optionally) move from unknown groups to known groups with **discriminant analysis**: Bayes' rule with Gaussian classes, LDA (linear boundaries) and QDA, the link with **logistic regression**, Fisher's projection.

One idea runs through the whole chapter: **a descriptive method always returns a result**, even on noise. An axis, a factor, a cluster or a map is worth something only when it comes with its **diagnostics** (shares of inertia and parallel analysis, goodness-of-fit test, silhouette and stability, a chi-squared test before reading a map).

Chapter 4 changes horizon: after "cross-sectional" data (a snapshot of customers) come **time series**, where the order of the observations matters and the memory of the past becomes the main source of information. The shop's monthly sales, from 2016 to 2025, are waiting for us there.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.5 and exercises 3.1 to 3.14, all with solutions.
