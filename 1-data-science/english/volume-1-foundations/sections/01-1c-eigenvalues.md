### 1.1.3 Eigenvalues and eigenvectors: the special directions

> 💡 **Intuition.** A square matrix acts on the plane like a warping machine: it stretches, rotates and shears. Give it a vector and it returns another one, usually pointing in a **different direction**.
>
> But sometimes there are "stubborn" vectors: the machine **stretches (or shrinks) them without turning them**. These are the **eigenvectors**. The stretching factor is the **eigenvalue**.

Formally, a vector $\mathbf{v} \neq \mathbf{0}$ is an **eigenvector** of the square matrix $\mathbf{A}$ if there is a number $\lambda$ (the **eigenvalue**) such that

$$\mathbf{A}\mathbf{v} = \lambda\,\mathbf{v}.$$

#### An example you can check by hand

Take $\mathbf{A} = \begin{pmatrix}2&1\\1&2\end{pmatrix}$ and try three vectors.

> 🧪 **Test 1.** $\mathbf{v} = (1, 1)$: $\mathbf{A}\mathbf{v} = (2\cdot 1 + 1\cdot 1,\; 1\cdot 1 + 2\cdot 1) = (3, 3) = 3\,\mathbf{v}$. ✔ The direction is kept and the vector is tripled: **an eigenvector, with eigenvalue 3**.
>
> **Test 2.** $\mathbf{w} = (1, -1)$: $\mathbf{A}\mathbf{w} = (2 - 1,\; 1 - 2) = (1, -1) = 1\cdot\mathbf{w}$. ✔ **An eigenvector, with eigenvalue 1.**
>
> **Test 3.** $\mathbf{u} = (1, 0)$: $\mathbf{A}\mathbf{u} = (2, 1)$. This is not a multiple of $(1, 0)$: the direction has changed. ✘ **Not an eigenvector.**

The figure below shows what $\mathbf{A}$ does to all vectors of length 1 (the unit circle): it turns the circle into an **ellipse**, stretched by a factor of 3 in the direction $(1,1)$ and left unchanged (factor 1) in the direction $(1,-1)$. The axes of the ellipse are exactly the eigenvectors.

![Action of the matrix A on the unit circle: the ellipse is stretched by a factor of 3 along (1,1) and unchanged along (1,−1).](figures/ch01-eigen-ellipse.png)

#### How do we find the eigenvalues?

We look for the values of $\lambda$ for which $\mathbf{A}\mathbf{v} = \lambda\mathbf{v}$ has a nonzero solution. Rewrite it as $(\mathbf{A} - \lambda\mathbf{I})\mathbf{v} = \mathbf{0}$. A homogeneous system has a nonzero solution exactly when its matrix is **singular**, that is, when its determinant is zero:

$$\det(\mathbf{A} - \lambda\mathbf{I}) = 0.$$

This is the **characteristic equation**. For our matrix:

$$\det\begin{pmatrix}2-\lambda & 1\\ 1 & 2-\lambda\end{pmatrix} = (2-\lambda)^2 - 1 = \lambda^2 - 4\lambda + 3 = (\lambda - 1)(\lambda - 3).$$

The eigenvalues are therefore $\lambda_1 = 3$ and $\lambda_2 = 1$. We then find the eigenvectors by solving $(\mathbf{A} - \lambda\mathbf{I})\mathbf{v} = \mathbf{0}$:

- for $\lambda = 3$: $\begin{pmatrix}-1&1\\1&-1\end{pmatrix}\mathbf{v} = \mathbf{0}$ gives $v_1 = v_2$, so $\mathbf{v} = (1, 1)$ (up to a multiple);
- for $\lambda = 1$: $\begin{pmatrix}1&1\\1&1\end{pmatrix}\mathbf{v} = \mathbf{0}$ gives $v_2 = -v_1$, so $\mathbf{w} = (1, -1)$.

> ✅ **Two quick checks.** The **sum** of the eigenvalues equals the **trace** of the matrix (the sum of its diagonal): $3 + 1 = 4 = 2 + 2$. The **product** of the eigenvalues equals the **determinant**: $3 \times 1 = 3 = 2\cdot 2 - 1\cdot 1$. Handy for catching a calculation error.

```python
import numpy as np

A = np.array([[2, 1], [1, 2]])
eigenvalues, eigenvectors = np.linalg.eigh(A)     # eigh: for symmetric matrices
print("eigenvalues:", eigenvalues)
print("eigenvectors (as columns):\n", eigenvectors.round(4))
```
<!--output-->
```text
eigenvalues: [1. 3.]
eigenvectors (as columns):
 [[-0.7071  0.7071]
 [ 0.7071  0.7071]]
```

```python hide
print("trace =", np.trace(A), " sum of the eigenvalues =", eigenvalues.sum())
print("det   =", round(np.linalg.det(A), 4), " product of the eigenvalues =", eigenvalues.prod())
```
<!--output-->
```text
trace = 4  sum of the eigenvalues = 4.0
det   = 3.0  product of the eigenvalues = 3.0
```

NumPy sorts the eigenvalues in increasing order and returns vectors **of length 1** (the sign is arbitrary: if $\mathbf{v}$ is an eigenvector, so is $-\mathbf{v}$).

#### The case of symmetric matrices

A matrix is **symmetric** if $\mathbf{A}^\top = \mathbf{A}$ (the similarity matrix from the previous section is one, and so is the covariance matrix we are about to meet). These matrices have an exceptional property:

> **Spectral theorem.** A real symmetric $p\times p$ matrix has $p$ **real** eigenvalues, and we can choose $p$ eigenvectors for it that are **orthogonal** to one another (and of length 1). If $\mathbf{V}$ is the matrix that holds them as columns and $\boldsymbol{\Lambda}$ the diagonal matrix of eigenvalues, then
>
> $$\mathbf{A} = \mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^\top.$$

We take existence for granted (the full proof is in any linear algebra course), but here is why eigenvectors with different eigenvalues are orthogonal:

> 📐 **Proof: orthogonality.** Let $\mathbf{A}\mathbf{v}_1 = \lambda_1\mathbf{v}_1$ and $\mathbf{A}\mathbf{v}_2 = \lambda_2\mathbf{v}_2$ with $\lambda_1 \neq \lambda_2$ and $\mathbf{A}$ symmetric. Let us compute the number $(\mathbf{A}\mathbf{v}_1)\cdot\mathbf{v}_2$ in two ways:
>
> - directly: $(\mathbf{A}\mathbf{v}_1)\cdot\mathbf{v}_2 = \lambda_1\,(\mathbf{v}_1\cdot\mathbf{v}_2)$;
> - by moving $\mathbf{A}$: since $\mathbf{A}$ is symmetric, $(\mathbf{A}\mathbf{v}_1)\cdot\mathbf{v}_2 = \mathbf{v}_1^\top\mathbf{A}^\top\mathbf{v}_2 = \mathbf{v}_1^\top\mathbf{A}\mathbf{v}_2 = \mathbf{v}_1\cdot(\mathbf{A}\mathbf{v}_2) = \lambda_2\,(\mathbf{v}_1\cdot\mathbf{v}_2)$.
>
> Subtracting: $(\lambda_1 - \lambda_2)\,(\mathbf{v}_1\cdot\mathbf{v}_2) = 0$. Since $\lambda_1 \neq \lambda_2$, we get $\mathbf{v}_1\cdot\mathbf{v}_2 = 0$: the vectors are orthogonal. $\blacksquare$
>
> In our example: $(1,1)\cdot(1,-1) = 1 - 1 = 0$. ✔

One practical consequence of $\mathbf{A} = \mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^\top$ is that **powers** become trivial: $\mathbf{A}^k = \mathbf{V}\boldsymbol{\Lambda}^k\mathbf{V}^\top$, and raising a diagonal matrix to the power $k$ simply means raising its elements. (We will use this for Markov chains in the ➕ section of chapter 2.)

```python hide
k = 5
via_diagonalization = eigenvectors @ np.diag(eigenvalues**k) @ eigenvectors.T
directly = np.linalg.matrix_power(A, k)
print("A^5 by diagonalization:\n", via_diagonalization.round(6))
print("A^5 directly:\n", directly)
```
<!--output-->
```text
A^5 by diagonalization:
 [[122. 121.]
 [121. 122.]]
A^5 directly:
 [[122 121]
 [121 122]]
```

#### A cloud of customers: the main direction

For 200 customers, the owner measures the number of monthly visits to her site and their monthly spending. She suspects the two are related. We **standardize** each variable (subtract the mean and divide by the standard deviation, so that both are on the same scale, as promised in the section on vectors), then compute the **covariance matrix** of the two standardized variables:

$$\mathbf{C} = \begin{pmatrix} 1 & r \\ r & 1 \end{pmatrix},$$

where $r$ is the correlation between the two variables. It is a symmetric matrix, so the spectral theorem applies, and the calculation can be done **by hand** for any $r > 0$.

> 🧪 **By hand.** The characteristic equation is $\det(\mathbf{C} - \lambda\mathbf{I}) = (1-\lambda)^2 - r^2 = 0$, so $\lambda = 1 \pm r$.
>
> - For $\lambda_1 = 1 + r$: $\begin{pmatrix}-r & r\\ r & -r\end{pmatrix}\mathbf{v} = \mathbf{0}$ gives $v_1 = v_2$, the direction $\frac{1}{\sqrt2}(1, 1)$: the **diagonal**.
> - For $\lambda_2 = 1 - r$: we find $\frac{1}{\sqrt2}(1, -1)$: the other diagonal, perpendicular to the first.
>
> Whatever the correlation, then, the main axes of two standardized variables are the two diagonals, and the share of variance carried by the first axis is $\dfrac{1+r}{2}$. For $r = 0.9$, that is $95\%$.

```python hide
rng = np.random.default_rng(42)
n = 200
visits = rng.normal(6, 2, n)                         # visits per month
spending = 15 * visits + rng.normal(0, 12, n)        # spending in $, linked to visits

def standardize(x):
    return (x - x.mean()) / x.std(ddof=1)

Z = np.column_stack([standardize(visits), standardize(spending)])
C = np.cov(Z.T)                                      # 2 x 2 covariance matrix
print("Covariance matrix:\n", C.round(3))

eigenvalues, eigenvectors = np.linalg.eigh(C)
print("Eigenvalues:", eigenvalues.round(3))
print("Share of variance explained:", (eigenvalues / eigenvalues.sum()).round(3))
print("Main direction:", np.abs(eigenvectors[:, -1]).round(3))
```
<!--output-->
```text
Covariance matrix:
 [[1.    0.903]
 [0.903 1.   ]]
Eigenvalues: [0.097 1.903]
Share of variance explained: [0.049 0.951]
Main direction: [0.707 0.707]
```

![Cloud of the 200 customers (standardized variables) and its main axis: the cloud is stretched along the diagonal and thin perpendicular to it.](figures/ch01-customer-cloud.png)

**On the simulated data.** The measured correlation is about 0.90. The largest eigenvalue (about 1.90) corresponds to the direction $(0.71,\; 0.71)$, the diagonal: the axis along which the customer cloud is most stretched, the "active, high-spending customer" axis. It captures about **95%** of all the variability. The second (0.10) corresponds to the perpendicular direction, which only represents deviations of the kind "unusual spending for this number of visits".

In other words, we can summarize these two variables with **a single one** (the position along the main axis) and lose only 5% of the information. This is the principle of **principal component analysis** (PCA), which we will study in detail in volume II: *the directions of greatest variance are the eigenvectors of the covariance matrix*.

> ✅ **Key takeaways (eigenvalues).**
>
> - $\mathbf{A}\mathbf{v} = \lambda\mathbf{v}$: an eigenvector keeps its direction; the eigenvalue says how much it is stretched.
> - Find them with $\det(\mathbf{A} - \lambda\mathbf{I}) = 0$. Sum of the eigenvalues = trace; product = determinant.
> - A symmetric matrix has real eigenvalues and orthogonal eigenvectors; $\mathbf{A} = \mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^\top$.
> - The eigenvectors of the covariance matrix are the main axes of a data cloud.

> 📒 **Practice.** Workbook, chapter 1: application 1.3, exercise 1.3.

### 1.1.4 The singular value decomposition (SVD)

Eigenvalues are defined only for **square** matrices. But a dataset is rarely square: $n$ individuals, $p$ variables, with $n \neq p$. The **singular value decomposition**, or **SVD**, extends the same idea to **any matrix**. It is one of the most powerful tools in all of data science.

> 💡 **Intuition.** Any matrix, even a rectangular one, acts in three steps: **a rotation, a stretch along the axes, then another rotation**. We write:
>
> $$\mathbf{A} = \mathbf{U}\,\boldsymbol{\Sigma}\,\mathbf{V}^\top.$$
>
> The matrices $\mathbf{U}$ and $\mathbf{V}$ are rotations (their columns are vectors of length 1, orthogonal to one another); $\boldsymbol{\Sigma}$ is "diagonal" and holds the stretching factors $\sigma_1 \ge \sigma_2 \ge \dots \ge 0$, called the **singular values**.

The SVD can also be read as a **sum of simple layers** ("of rank 1"), ordered from most to least important:

$$\mathbf{A} = \sigma_1\,\mathbf{u}_1\mathbf{v}_1^\top + \sigma_2\,\mathbf{u}_2\mathbf{v}_2^\top + \dots + \sigma_r\,\mathbf{u}_r\mathbf{v}_r^\top.$$

Each layer $\mathbf{u}_i\mathbf{v}_i^\top$ is a "product" table: (row profile) × (column profile). The first layer, the one with the largest singular value, captures the dominant structure of the data; the following ones refine it.

#### A tiny example

> 🧪 **Worked by hand.** Take $\mathbf{A} = \begin{pmatrix}1&1\\1&1\end{pmatrix}$ (rank 1: the two rows are identical). Compute $\mathbf{A}^\top\mathbf{A} = \begin{pmatrix}2&2\\2&2\end{pmatrix}$. Its eigenvalues are 4 and 0 (trace 4, determinant 0). So the largest singular value is $\sigma_1 = \sqrt{4} = 2$ and the second is $\sigma_2 = 0$. The eigenvector for 4 is $\mathbf{v}_1 = \frac{1}{\sqrt2}(1, 1)$, and $\mathbf{u}_1 = \mathbf{A}\mathbf{v}_1/\sigma_1 = \frac{1}{\sqrt2}(1,1)$. Check:
>
> $$\sigma_1\mathbf{u}_1\mathbf{v}_1^\top = 2\cdot\tfrac12\begin{pmatrix}1&1\\1&1\end{pmatrix} = \begin{pmatrix}1&1\\1&1\end{pmatrix} = \mathbf{A}. \;\checkmark$$
>
> Only one nonzero singular value: the matrix has just **one** layer. More generally, **the number of nonzero singular values is the rank** of the matrix.

> 📐 **Proof: where do singular values come from?** (the idea of the construction)
>
> Let $\mathbf{A} \in \mathbb{R}^{n\times p}$. The matrix $\mathbf{A}^\top\mathbf{A}$ is square ($p\times p$), **symmetric** and **positive semidefinite**: for any vector $\mathbf{x}$, $\mathbf{x}^\top\mathbf{A}^\top\mathbf{A}\mathbf{x} = \|\mathbf{A}\mathbf{x}\|^2 \ge 0$. The spectral theorem therefore gives us orthonormal eigenvectors $\mathbf{v}_1, \dots, \mathbf{v}_p$ with eigenvalues $\lambda_i \ge 0$ (they are nonnegative because $\lambda_i = \mathbf{v}_i^\top\mathbf{A}^\top\mathbf{A}\mathbf{v}_i = \|\mathbf{A}\mathbf{v}_i\|^2$).
>
> Set $\sigma_i = \sqrt{\lambda_i}$ and, for $\sigma_i > 0$, $\mathbf{u}_i = \mathbf{A}\mathbf{v}_i/\sigma_i$. These vectors $\mathbf{u}_i$ are **orthonormal**:
>
> $$\mathbf{u}_i\cdot\mathbf{u}_j = \frac{(\mathbf{A}\mathbf{v}_i)^\top(\mathbf{A}\mathbf{v}_j)}{\sigma_i\sigma_j} = \frac{\mathbf{v}_i^\top\mathbf{A}^\top\mathbf{A}\mathbf{v}_j}{\sigma_i\sigma_j} = \frac{\lambda_j\,\mathbf{v}_i\cdot\mathbf{v}_j}{\sigma_i\sigma_j} = \begin{cases}1 & i = j\\ 0 & i\neq j.\end{cases}$$
>
> Finally, by construction $\mathbf{A}\mathbf{v}_i = \sigma_i\mathbf{u}_i$: this is exactly the equality $\mathbf{A}\mathbf{V} = \mathbf{U}\boldsymbol{\Sigma}$, which gives $\mathbf{A} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top$. $\blacksquare$

In other words: **the singular values of $\mathbf{A}$ are the square roots of the eigenvalues of $\mathbf{A}^\top\mathbf{A}$**. The link with the previous section is direct.

#### Approximating a matrix with fewer layers

Here is the property that makes the SVD so useful in practice.

> **Theorem (Eckart-Young).** Among all matrices of rank $k$, the best approximation of $\mathbf{A}$ (in terms of the sum of squared errors) is obtained by **keeping only the first $k$ layers** of the SVD:
> $$\mathbf{A}_k = \sigma_1\mathbf{u}_1\mathbf{v}_1^\top + \dots + \sigma_k\mathbf{u}_k\mathbf{v}_k^\top.$$
> The error is then $\|\mathbf{A} - \mathbf{A}_k\|_F = \sqrt{\sigma_{k+1}^2 + \dots + \sigma_r^2}$, where $\|\cdot\|_F$ is the square root of the sum of squares of all the elements.

In other words: if the first singular values are large and the rest tiny, we can **throw away** the last layers and lose almost nothing. This is **compression**.

#### A sales table: how many layers do we need?

The owner has the weekly sales of 6 products over 8 weeks (a table of 48 numbers). The data are simulated with a simple rule: *sales = product popularity × week effect + a little noise*. Such a "product × season" structure should show up in the first layer of the SVD: it is the simplest possible matrix, an outer product $\mathbf{u}\mathbf{v}^\top$ (like the example worked by hand above, but noisy).

```python hide
rng = np.random.default_rng(7)
popularity = np.array([50, 30, 20, 12, 8, 5.0])                    # one level per product
season = np.array([1.0, 1.1, 0.9, 1.2, 1.5, 1.4, 1.0, 0.8])       # one effect per week
M = (np.outer(popularity, season) + rng.normal(0, 1.0, (6, 8))).round(0)

print("Sales table (6 products x 8 weeks):")
print(M.astype(int))
```
<!--output-->
```text
Sales table (6 products x 8 weeks):
[[50 55 45 59 75 69 50 41]
 [30 32 27 36 45 41 30 25]
 [19 22 16 23 28 28 19 16]
 [12 13  8 14 18 17 10  9]
 [ 7  8  8  9 12 12  7  6]
 [ 5  6  3  6  9  5  6  4]]
```

```python hide
U, s, Vt = np.linalg.svd(M)
print("singular values:", s.round(2))
share = 100 * s**2 / (s**2).sum()
print("share of energy per layer (%):", " ".join(f"{x:.2f}" for x in share))

M1 = s[0] * np.outer(U[:, 0], Vt[0])          # approximation with a SINGLE layer
relative_error = np.linalg.norm(M - M1) / np.linalg.norm(M)
print("relative error of the rank-1 approximation:", round(relative_error, 4))
print("numbers to store: 48 (table) versus", 6 + 8 + 1, "(layer 1)")
```
<!--output-->
```text
singular values: [202.05   3.53   3.51   1.81   1.18   0.75]
share of energy per layer (%): 99.93 0.03 0.03 0.01 0.00 0.00
relative error of the rank-1 approximation: 0.0271
numbers to store: 48 (table) versus 15 (layer 1)
```

![Observed sales (left), approximation with a single layer (center) and what is left (right). The color scale is the same for the first two panels.](figures/ch01-svd-sales.png)

**Result.** The SVD of the table gives a first singular value (about 202) nearly sixty times larger than the second (about 3.5): **99.9%** of the table's "energy" is in a single layer. A rank-1 approximation, which stores only 15 numbers instead of 48, reproduces the table with a relative error of about 2.7%. The rest (layers 2 to 6) is noise.

The SVD has therefore **found on its own** the "popularity × season" structure that we built into the data, without being told to look for it. You have just seen the principle of **dimension reduction**, and that of **recommender systems** based on matrix factorization, two topics we will develop in later volumes.

> ✅ **Key takeaways (SVD).**
>
> - Every matrix can be decomposed as $\mathbf{A} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top$: rotation, stretch, rotation.
> - The singular values measure the importance of each layer; the number of nonzero ones is the rank.
> - Keeping the first $k$ layers gives the best rank-$k$ approximation (Eckart-Young): the basis of compression, denoising and PCA.
> - PCA is nothing more than the SVD of the centered data.

> 📒 **Practice.** Workbook, chapter 1: application 1.4.
