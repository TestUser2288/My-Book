### 1.1.2 Matrices: the data table becomes a mathematical object

> 💡 **Intuition.** A **matrix** is a rectangular table of numbers arranged in rows and columns. If a vector is "one individual", a matrix is "**all the individuals at once**": each row is an individual, each column is a variable. A data file is a matrix.

We write $\mathbf{A} \in \mathbb{R}^{n \times p}$ for a matrix with $n$ rows and $p$ columns (we say "$n$ by $p$"), and $a_{ij}$ for the number in row $i$ and column $j$. A square matrix has as many rows as columns ($n = p$).

#### A concrete example

The owner has written down her sales for the first three months for three products (pottery, textiles, jewelry). Each **row** is a month, each **column** a product:

$$\mathbf{V} = \begin{pmatrix} 10 & 40 & 20 \\ 12 & 35 & 25 \\ 15 & 50 & 18 \end{pmatrix} \begin{array}{l} \leftarrow \text{January} \\ \leftarrow \text{February} \\ \leftarrow \text{March} \end{array}$$

The unit prices are $\mathbf{p} = (45,\; 12,\; 30)$ dollars. Question: what is the revenue for each month?

#### The matrix-vector product

For January, it is a dot product: $10 \times 45 + 40 \times 12 + 20 \times 30 = 450 + 480 + 600 = 1{,}530$ dollars. We do the same for February and March. Computing these three dot products in one go is what we call the **matrix-vector product** $\mathbf{V}\mathbf{p}$:

$$\mathbf{V}\mathbf{p} = \begin{pmatrix} 10\cdot 45 + 40\cdot 12 + 20\cdot 30 \\ 12\cdot 45 + 35\cdot 12 + 25\cdot 30 \\ 15\cdot 45 + 50\cdot 12 + 18\cdot 30 \end{pmatrix} = \begin{pmatrix} 1530 \\ 1710 \\ 1815 \end{pmatrix}.$$

Formally, $(\mathbf{V}\mathbf{p})_i = \sum_j v_{ij}\, p_j$: component $i$ of the result is the dot product of **row $i$** of $\mathbf{V}$ with $\mathbf{p}$.

> 💡 **A second reading, just as useful.** You can also see $\mathbf{V}\mathbf{p}$ as a **linear combination of the columns** of $\mathbf{V}$:
>
> $$\mathbf{V}\mathbf{p} = 45 \begin{pmatrix}10\\12\\15\end{pmatrix} + 12 \begin{pmatrix}40\\35\\50\end{pmatrix} + 30 \begin{pmatrix}20\\25\\18\end{pmatrix}.$$
>
> Revenue is "45 times the pottery sales, plus 12 times the textile sales, plus 30 times the jewelry sales". That is exactly what a linear regression does: a weighted mix of columns.

```python
import numpy as np

V = np.array([[10, 40, 20],    # January: pottery, textiles, jewelry
              [12, 35, 25],    # February
              [15, 50, 18]])   # March
prices = np.array([45, 12, 30])

print("Shape of V      :", V.shape)
print("Monthly revenue :", V @ prices)
```
<!--output-->
```text
Shape of V      : (3, 3)
Monthly revenue : [1530 1710 1815]
```

The `@` operator is Python's matrix product. It saves you from writing a loop.

#### The matrix-matrix product

What if the owner wants to compare two price lists: current prices, and prices raised by 10%? We put the two lists side by side in a matrix $\mathbf{P}$ (one column per scenario) and compute $\mathbf{V}\mathbf{P}$.

**The rule.** The product of $\mathbf{A} \in \mathbb{R}^{n\times p}$ and $\mathbf{B} \in \mathbb{R}^{p \times q}$ is the matrix $\mathbf{C} = \mathbf{A}\mathbf{B} \in \mathbb{R}^{n \times q}$ whose element $(i, j)$ is the dot product of **row $i$** of $\mathbf{A}$ with **column $j$** of $\mathbf{B}$:

$$c_{ij} = \sum_{k=1}^{p} a_{ik}\, b_{kj}.$$

> ⚠️ **The golden rule of dimensions.** To multiply, the **number of columns of $\mathbf{A}$ must equal the number of rows of $\mathbf{B}$**: $(n \times \mathbf{p})(\mathbf{p} \times q) \to (n \times q)$. The two $p$'s "in the middle" must be identical and disappear; what remains is $n \times q$. When code crashes with a *shape* error, it is almost always this rule that has been broken.

```python hide
P = np.array([[45, 49.5],      # pottery: current price, price +10%
              [12, 13.2],      # textiles
              [30, 33.0]])     # jewelry
print(V @ P)
```
<!--output-->
```text
[[1530.  1683. ]
 [1710.  1881. ]
 [1815.  1996.5]]
```

Each row is a month, each column a scenario. The second column is 1.1 times the first, as expected.

> ⚠️ **Pitfall: the matrix product is not commutative.** In general, $\mathbf{A}\mathbf{B} \neq \mathbf{B}\mathbf{A}$. One small example is enough to be convinced:
>
> $$\mathbf{A} = \begin{pmatrix}1&2\\3&4\end{pmatrix}, \quad \mathbf{B} = \begin{pmatrix}0&1\\1&0\end{pmatrix}.$$
>
> Computing $\mathbf{A}\mathbf{B}$: first row $(1\cdot 0 + 2\cdot 1,\; 1\cdot 1 + 2\cdot 0) = (2, 1)$; second row $(3\cdot 0 + 4 \cdot 1,\; 3\cdot 1 + 4\cdot 0) = (4, 3)$. So $\mathbf{A}\mathbf{B} = \begin{pmatrix}2&1\\4&3\end{pmatrix}$: multiplying by $\mathbf{B}$ on the right **swaps the columns** of $\mathbf{A}$.
>
> Computing $\mathbf{B}\mathbf{A}$ gives $\begin{pmatrix}3&4\\1&2\end{pmatrix}$: multiplying by $\mathbf{B}$ on the left **swaps the rows** of $\mathbf{A}$. The two results are different.

```python hide
A = np.array([[1, 2], [3, 4]])
B = np.array([[0, 1], [1, 0]])
print("A @ B =\n", A @ B)
print("B @ A =\n", B @ A)
```
<!--output-->
```text
A @ B =
 [[2 1]
 [4 3]]
B @ A =
 [[3 4]
 [1 2]]
```

What does carry over: the product is **associative** ($(\mathbf{A}\mathbf{B})\mathbf{C} = \mathbf{A}(\mathbf{B}\mathbf{C})$) and **distributive** ($\mathbf{A}(\mathbf{B}+\mathbf{C}) = \mathbf{A}\mathbf{B} + \mathbf{A}\mathbf{C}$).

#### The transpose

The **transpose** $\mathbf{A}^\top$ of a matrix swaps its rows and columns: $(\mathbf{A}^\top)_{ij} = a_{ji}$. A $3 \times 2$ matrix becomes a $2 \times 3$ matrix. The rule is $(\mathbf{A}\mathbf{B})^\top = \mathbf{B}^\top \mathbf{A}^\top$ (the order is reversed).

For a column vector $\mathbf{x}$, the number $\mathbf{x}^\top \mathbf{x} = \sum x_i^2 = \|\mathbf{x}\|^2$ is its squared norm, so the dot product can be written $\mathbf{a}\cdot\mathbf{b} = \mathbf{a}^\top\mathbf{b}$. You will meet this notation everywhere.

#### The identity matrix and the inverse

The **identity matrix** $\mathbf{I}$ (1s on the diagonal, 0s elsewhere) is the "1" of matrices: $\mathbf{I}\mathbf{A} = \mathbf{A}\mathbf{I} = \mathbf{A}$.

The **inverse** of a square matrix $\mathbf{A}$, when it exists, is the matrix $\mathbf{A}^{-1}$ such that

$$\mathbf{A}\mathbf{A}^{-1} = \mathbf{A}^{-1}\mathbf{A} = \mathbf{I}.$$

It is the counterpart of $a \times \frac{1}{a} = 1$. For a $2 \times 2$ matrix there is a simple formula. If $\mathbf{A} = \begin{pmatrix}a&b\\c&d\end{pmatrix}$, its **determinant** is $\det\mathbf{A} = ad - bc$, and when $\det \mathbf{A} \neq 0$:

$$\mathbf{A}^{-1} = \frac{1}{ad - bc}\begin{pmatrix}d&-b\\-c&a\end{pmatrix}.$$

> 🧪 **Example.** Let $\mathbf{A} = \begin{pmatrix}2&1\\5&3\end{pmatrix}$. Its determinant is $2\times 3 - 1\times 5 = 1$, so
>
> $$\mathbf{A}^{-1} = \begin{pmatrix}3&-1\\-5&2\end{pmatrix}.$$
>
> **Check**: $\mathbf{A}\mathbf{A}^{-1} = \begin{pmatrix}2\cdot 3 + 1\cdot(-5) & 2\cdot(-1) + 1\cdot 2\\ 5\cdot 3 + 3\cdot(-5) & 5\cdot(-1) + 3\cdot 2\end{pmatrix} = \begin{pmatrix}1&0\\0&1\end{pmatrix}$. ✔

```python hide
A = np.array([[2, 1], [5, 3]])
A_inv = np.linalg.inv(A)
print(A_inv.round(6) + 0)          # the "+ 0" avoids printing -0.
print((A @ A_inv).round(6) + 0)
```
<!--output-->
```text
[[ 3. -1.]
 [-5.  2.]]
[[1. 0.]
 [0. 1.]]
```

#### Solving a system of linear equations

Here is the main use of the inverse. The owner has lost her price list, but she finds two invoices:

- order 1: 2 pieces of pottery + 1 scarf = \$102;
- order 2: 1 piece of pottery + 3 scarves = \$81.

Let $x_1$ be the price of a piece of pottery and $x_2$ the price of a scarf. The system is $\mathbf{M}\mathbf{x} = \mathbf{b}$ with

$$\mathbf{M} = \begin{pmatrix}2&1\\1&3\end{pmatrix}, \quad \mathbf{x} = \begin{pmatrix}x_1\\x_2\end{pmatrix}, \quad \mathbf{b} = \begin{pmatrix}102\\81\end{pmatrix}.$$

> 🧪 **Solving by hand.** $\det\mathbf{M} = 2\times 3 - 1 \times 1 = 5$ and $\mathbf{M}^{-1} = \frac15\begin{pmatrix}3&-1\\-1&2\end{pmatrix}$. So
>
> $$\mathbf{x} = \mathbf{M}^{-1}\mathbf{b} = \frac15\begin{pmatrix}3\cdot 102 - 81\\ -102 + 2\cdot 81\end{pmatrix} = \frac15\begin{pmatrix}225\\60\end{pmatrix} = \begin{pmatrix}45\\12\end{pmatrix}.$$
>
> A piece of pottery costs **\$45**, a scarf **\$12**. Check: $2 \times 45 + 12 = 102$ ✔ and $45 + 3\times 12 = 81$ ✔.

```python
M = np.array([[2, 1], [1, 3]])
b = np.array([102, 81])
print("Recovered prices:", np.linalg.solve(M, b))
```
<!--output-->
```text
Recovered prices: [45. 12.]
```

> ⚠️ **Pitfall: in practice, avoid inverting.** To solve $\mathbf{M}\mathbf{x} = \mathbf{b}$, use `np.linalg.solve`, never `np.linalg.inv(M) @ b`: it is faster and more accurate (see the ➕ section on numerical analysis). The inverse is a tool for **reasoning**; the machine solves the system directly.

#### When the system has no unique solution: determinant and rank

Suppose order 2 had actually been "4 pieces of pottery + 2 scarves = \$204": exactly **double** order 1. It brings **no new information**. Infinitely many pairs of prices would then fit. The determinant detects it: $\det\begin{pmatrix}2&1\\4&2\end{pmatrix} = 2\times 2 - 1\times 4 = 0$. The matrix is said to be **singular** (not invertible).

A more general notion is the **rank**: the number of *linearly independent* columns (or rows), meaning those that cannot be obtained as a combination of the others. Here the rank is 1 instead of 2.

```python hide
S = np.array([[2, 1], [4, 2]])
print("determinant:", np.linalg.det(S))
print("rank       :", np.linalg.matrix_rank(S))
```
<!--output-->
```text
determinant: 0.0
rank       : 1
```

#### Redundant columns in real data

This happens often. If a file contains both the price before tax *and* the price with tax (with tax $= 1.19 \times$ before tax), the second column is a multiple of the first: it says nothing more, and the rank of the table is 1 instead of 2. A regression model using both columns could not tell their roles apart: this is the problem of **multicollinearity**, which we will meet again in volume II.

#### All the similarities at once

Back to cosine similarity. The trick: if we **normalize** each row of a profile matrix $\mathbf{X}$ so that its norm is 1, we get a matrix $\mathbf{U}$ whose rows are all vectors of length 1. The dot product of two rows of $\mathbf{U}$ is then directly their cosine, and **all** the dot products between rows are gathered in a single matrix product:

$$(\mathbf{U}\mathbf{U}^\top)_{ij} = \mathbf{u}_i \cdot \mathbf{u}_j = \cos\theta_{ij}.$$

For our three customers, this gives

$$\mathbf{U}\mathbf{U}^\top \approx \begin{pmatrix} 1 & 1 & 0.08 \\ 1 & 1 & 0.08 \\ 0.08 & 0.08 & 1 \end{pmatrix}.$$

We can read that the matrix is **symmetric** (Alice resembles Ben as much as Ben resembles Alice), that its **diagonal is 1** (everyone resembles themselves perfectly), and that Alice and Ben are identical while Carla is very different from them. With five thousand customers, it would be the same operation: a single matrix multiplication.

```python hide
X3 = np.array([alice, ben, carla], dtype=float)
U3 = X3 / np.linalg.norm(X3, axis=1, keepdims=True)
print((U3 @ U3.T).round(2))
```
<!--output-->
```text
[[1.   1.   0.08]
 [1.   1.   0.08]
 [0.08 0.08 1.  ]]
```

> ✅ **Key takeaways (matrices).**
>
> - A matrix is an $n \times p$ table: rows = individuals, columns = variables.
> - $(\mathbf{A}\mathbf{B})_{ij}$ = row $i$ of $\mathbf{A}$ $\cdot$ column $j$ of $\mathbf{B}$; the dimensions must fit together: $(n\times p)(p \times q)$.
> - The matrix product is **not commutative**.
> - To solve $\mathbf{M}\mathbf{x} = \mathbf{b}$, use `np.linalg.solve`. If $\det\mathbf{M} = 0$ (rank too low), there is no unique solution.
> - Redundant columns lower the rank: they are the source of multicollinearity.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercise 1.2.
