# Chapter 1: Mathematics for Data Science

> "A data table is a **matrix**.
> A model is a **function**.
> Learning is **minimizing an error**."

These three sentences sum up the chapter. If they look mysterious, that is normal: by the end of the chapter, they will seem obvious.

## Why mathematics?

You sometimes hear that "data science is just Python libraries: you call `fit()` and you're done". That is true… until the day the model returns something absurd and you have to understand why. Mathematics is what lets you **reason instead of guess**.

Rest assured: you do not need to go through a whole mathematics degree again. **Four families of ideas** are enough, and we will build them from scratch:

| Idea | What it is | What it is for in data science |
|---|---|---|
| **Vectors and matrices** | lists and tables of numbers, with rules for computing | representing data, comparing individuals, reducing dimension |
| **Derivatives and gradients** | a measure of "how fast it changes" | knowing which way to improve a model |
| **Integrals** | a measure of an "accumulated quantity" | computing probabilities (chapter 2) |
| **Optimization** | finding the best choice for a given criterion | training (almost) every model |

## The path through this chapter

We will follow a small shop and its very concrete questions:

- **1.1 Linear algebra**: the owner wants to know which customers are alike, compute her monthly revenue without an endless loop, and sum up a sales table in a few trends.
- **1.2 Calculus**: how does her profit change when she adjusts a price by a tiny amount? And what is the probability that an order arrives within the next three minutes?
- **1.3 Optimization**: which price maximizes her revenue? How should she split her advertising budget?
- **1.4 Notation sheet**: all the notation used in the book, in one place.
- ➕ **Going further**: why computers sometimes get it wrong (numerical analysis), and how to count and connect objects (discrete mathematics and graphs).

> 💡 **How to read this chapter.** Every concept follows the same rhythm: an intuition, an example worked out by hand, then, when it helps, a proof. If a proof puts you off, skip it: the example is enough to move on. Come back to it later.

> 📒 **The workbook.** The guided applications and solved exercises for this chapter are in the volume's **Exercises and Applications Workbook** (chapter 1). This book focuses on ideas, proofs and examples done by hand: code appears only when it really helps you understand.


## 1.1 Linear algebra

Linear algebra is the language of tables of numbers. Everything a data science model does, from the simplest regression to the deepest neural network, is written in it. We will build its four building blocks: **vectors**, **matrices**, **eigenvalues** and the **singular value decomposition**.

### 1.1.1 Vectors: describing a customer with a list of numbers

> 💡 **Intuition.** A **vector** is an ordered list of numbers. You can see it in two ways, which are two sides of the same coin:
>
> - as an **arrow** that starts at the origin and points to a point;
> - as an individual's **ID card**: a row of a table in which each cell describes one characteristic.
>
> In data science the second view is the more useful one: *one individual = one vector*.

#### A concrete example

For each customer, the shop counts the number of purchases in three categories: **pottery**, **textiles**, **jewelry**. Each customer becomes a vector with three components:

| Customer | Pottery | Textiles | Jewelry | Vector |
|---|---|---|---|---|
| Alice | 3 | 1 | 0 | $\mathbf{a} = (3, 1, 0)$ |
| Ben | 6 | 2 | 0 | $\mathbf{b} = (6, 2, 0)$ |
| Carla | 0 | 1 | 4 | $\mathbf{c} = (0, 1, 4)$ |

We write $\mathbf{a} = (a_1, a_2, \dots, a_p)$ for a vector with $p$ components, and $\mathbb{R}^p$ for the set of all vectors with $p$ real components. Here $p = 3$: our customers live in $\mathbb{R}^3$.

> ✅ **Convention used in this book.** A single number (a *scalar*) is written in italics: $a$, $\lambda$. A vector is written in bold lowercase: $\mathbf{a}$. A matrix is written in bold uppercase: $\mathbf{A}$.

#### The basic operations

**Addition.** We add component by component. If Alice and Carla pool their purchases:

$$\mathbf{a} + \mathbf{c} = (3+0,\; 1+1,\; 0+4) = (3, 2, 4).$$

**Multiplication by a scalar.** We multiply every component:

$$2\,\mathbf{a} = (2 \times 3,\; 2 \times 1,\; 2 \times 0) = (6, 2, 0) = \mathbf{b}.$$

Look closely: **Ben is exactly "twice Alice"**. He buys the same things in the same proportions, just in larger quantities. We are about to see how mathematics captures that idea.

**Linear combination.** Combining the two operations gives a *linear combination*: $\lambda_1 \mathbf{u}_1 + \lambda_2 \mathbf{u}_2$. For example, "half of Alice plus a third of Carla" is $\tfrac12 \mathbf{a} + \tfrac13 \mathbf{c}$. Almost everything we will do in modeling is a linear combination of something.

To handle these vectors on a computer, the Python library **NumPy** treats them as objects in their own right (this is just a tiny preview; chapter 4 covers it in detail):

```python
import numpy as np

alice = np.array([3, 1, 0])
ben   = np.array([6, 2, 0])
carla = np.array([0, 1, 4])

print("Alice + Carla:", alice + carla)
print("2 x Alice    :", 2 * alice)
print("Ben == 2 x Alice?", np.array_equal(ben, 2 * alice))
```
<!--output-->
```text
Alice + Carla: [3 2 4]
2 x Alice    : [6 2 0]
Ben == 2 x Alice? True
```

#### The dot product: measuring how well two vectors agree

The **dot product** of two vectors of the same size is the sum of the products of their components:

$$\mathbf{a} \cdot \mathbf{b} = \sum_{i=1}^{p} a_i b_i = a_1 b_1 + a_2 b_2 + \dots + a_p b_p.$$

> 🧪 **Worked by hand.**
>
> $\mathbf{a} \cdot \mathbf{b} = 3 \times 6 + 1 \times 2 + 0 \times 0 = 18 + 2 + 0 = 20.$
>
> $\mathbf{a} \cdot \mathbf{c} = 3 \times 0 + 1 \times 1 + 0 \times 4 = 0 + 1 + 0 = 1.$

> 💡 **Intuition.** The dot product is large when the two vectors "point the same way" (their strong components are in the same places), close to 0 when they have nothing in common, and negative when they oppose each other. Alice and Ben agree well (20); Alice and Carla hardly at all (1): the only thing they share is one textile.

The **norm** of a vector is its length, given by the generalized Pythagorean theorem:

$$\|\mathbf{a}\| = \sqrt{\mathbf{a} \cdot \mathbf{a}} = \sqrt{a_1^2 + a_2^2 + \dots + a_p^2}.$$

For our customers: $\|\mathbf{a}\| = \sqrt{9 + 1 + 0} = \sqrt{10} \approx 3.162$, $\|\mathbf{b}\| = \sqrt{36 + 4} = \sqrt{40} \approx 6.325$ and $\|\mathbf{c}\| = \sqrt{0 + 1 + 16} = \sqrt{17} \approx 4.123$. Notice that $\|\mathbf{b}\| = 2\|\mathbf{a}\|$: doubling a vector doubles its length.

The dot product also has a fundamental **geometric interpretation**:

$$\mathbf{a} \cdot \mathbf{b} = \|\mathbf{a}\|\,\|\mathbf{b}\|\cos\theta,$$

where $\theta$ is the angle between the two arrows. Isolating the cosine gives the **cosine similarity**:

$$\cos\theta = \frac{\mathbf{a} \cdot \mathbf{b}}{\|\mathbf{a}\|\,\|\mathbf{b}\|}.$$

> 🧪 **Worked by hand.**
>
> - Alice and Ben: $\cos\theta = \dfrac{20}{\sqrt{10}\,\sqrt{40}} = \dfrac{20}{\sqrt{400}} = \dfrac{20}{20} = 1$. Same direction: **same tastes**.
> - Alice and Carla: $\cos\theta = \dfrac{1}{\sqrt{10}\,\sqrt{17}} = \dfrac{1}{\sqrt{170}} \approx 0.077$. Almost perpendicular: **very different tastes**.

Cosine similarity ignores the *size* of the vectors and looks only at their *direction*. That is exactly what we want when comparing purchase profiles: a big buyer and a small buyer with the same tastes should come out as similar.


> 📐 **Proof: why the cosine always stays between −1 and 1.**
>
> We must show that $|\mathbf{a}\cdot\mathbf{b}| \le \|\mathbf{a}\|\,\|\mathbf{b}\|$. This is the **Cauchy-Schwarz inequality**. Suppose $\mathbf{b} \neq \mathbf{0}$ and consider, for any real number $t$, the quantity
>
> $$q(t) = \|\mathbf{a} - t\,\mathbf{b}\|^2 = \|\mathbf{a}\|^2 - 2t\,(\mathbf{a}\cdot\mathbf{b}) + t^2 \|\mathbf{b}\|^2.$$
>
> A squared norm is never negative, so $q(t) \ge 0$ **for every** $t$. But $q$ is a quadratic in $t$; for it never to take a negative value, its discriminant must be negative or zero:
>
> $$\Delta = 4(\mathbf{a}\cdot\mathbf{b})^2 - 4\|\mathbf{a}\|^2\|\mathbf{b}\|^2 \le 0 \;\Longleftrightarrow\; (\mathbf{a}\cdot\mathbf{b})^2 \le \|\mathbf{a}\|^2\|\mathbf{b}\|^2.$$
>
> Taking square roots, $|\mathbf{a}\cdot\mathbf{b}| \le \|\mathbf{a}\|\,\|\mathbf{b}\|$, so $-1 \le \cos\theta \le 1$. $\blacksquare$
>
> Equality (a cosine of ±1) holds exactly when the discriminant is zero, that is, when there is a $t$ such that $\mathbf{a} = t\,\mathbf{b}$: the two vectors are aligned. That is the case for Alice and Ben.

#### The distance between two vectors

The **Euclidean distance** between two individuals is the norm of their difference:

$$d(\mathbf{a}, \mathbf{b}) = \|\mathbf{a} - \mathbf{b}\| = \sqrt{\sum_{i=1}^{p}(a_i - b_i)^2}.$$

> 🧪 **Example.**
>
> - $d(\mathbf{a}, \mathbf{b}) = \|(3-6,\, 1-2,\, 0-0)\| = \|(-3, -1, 0)\| = \sqrt{10} \approx 3.162.$
> - $d(\mathbf{a}, \mathbf{c}) = \|(3-0,\, 1-1,\, 0-4)\| = \|(3, 0, -4)\| = \sqrt{9 + 0 + 16} = 5.$


Notice the nuance. According to the **cosine**, Alice and Ben are *identical* (1); according to the **distance**, they are *3.16 units apart*, because Ben buys more. Neither measure is "the right one": they answer different questions.

| Measure | It answers… | Use it when… |
|---|---|---|
| **Cosine** | "Do they have the same tastes?" | only the *proportions* matter (profiles, texts, recommendations) |
| **Distance** | "Are they close in absolute terms?" | the *amount* matters (grouping by level of spending, for example) |

> ⚠️ **Pitfall: units.** Distance adds up squared differences, so a variable expressed in large numbers crushes the others. Take three customers described by (age, average basket in dollars): $P = (30,\; 100)$, $Q = (60,\; 102)$ and $R = (31,\; 160)$.
>
> - $d(P, Q) = \sqrt{30^2 + 2^2} = \sqrt{904} \approx 30.1$
> - $d(P, R) = \sqrt{1^2 + 60^2} = \sqrt{3601} \approx 60.0$
>
> According to the distance, $P$ (age 30) is more like $Q$ (age 60) than $R$ (age 31), simply because 60 dollars "weigh" more than 30 years in the calculation! The cause: the two variables are not on the same scale. The cure is to **standardize** the variables before comparing them, which we will do in chapter 3.

> ✅ **Key takeaways (vectors).**
>
> - An individual is a vector; its components are its characteristics.
> - The dot product $\sum a_i b_i$ measures how well two vectors agree; the norm measures their length.
> - The cosine compares **directions**, the distance compares **positions**. Always ask which of the two matches the question at hand.
> - Before comparing variables on different scales, standardize them.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.1.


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


Each row is a month, each column a scenario. The second column is 1.1 times the first, as expected.

> ⚠️ **Pitfall: the matrix product is not commutative.** In general, $\mathbf{A}\mathbf{B} \neq \mathbf{B}\mathbf{A}$. One small example is enough to be convinced:
>
> $$\mathbf{A} = \begin{pmatrix}1&2\\3&4\end{pmatrix}, \quad \mathbf{B} = \begin{pmatrix}0&1\\1&0\end{pmatrix}.$$
>
> Computing $\mathbf{A}\mathbf{B}$: first row $(1\cdot 0 + 2\cdot 1,\; 1\cdot 1 + 2\cdot 0) = (2, 1)$; second row $(3\cdot 0 + 4 \cdot 1,\; 3\cdot 1 + 4\cdot 0) = (4, 3)$. So $\mathbf{A}\mathbf{B} = \begin{pmatrix}2&1\\4&3\end{pmatrix}$: multiplying by $\mathbf{B}$ on the right **swaps the columns** of $\mathbf{A}$.
>
> Computing $\mathbf{B}\mathbf{A}$ gives $\begin{pmatrix}3&4\\1&2\end{pmatrix}$: multiplying by $\mathbf{B}$ on the left **swaps the rows** of $\mathbf{A}$. The two results are different.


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


#### Redundant columns in real data

This happens often. If a file contains both the price before tax *and* the price with tax (with tax $= 1.19 \times$ before tax), the second column is a multiple of the first: it says nothing more, and the rank of the table is 1 instead of 2. A regression model using both columns could not tell their roles apart: this is the problem of **multicollinearity**, which we will meet again in volume II.

#### All the similarities at once

Back to cosine similarity. The trick: if we **normalize** each row of a profile matrix $\mathbf{X}$ so that its norm is 1, we get a matrix $\mathbf{U}$ whose rows are all vectors of length 1. The dot product of two rows of $\mathbf{U}$ is then directly their cosine, and **all** the dot products between rows are gathered in a single matrix product:

$$(\mathbf{U}\mathbf{U}^\top)_{ij} = \mathbf{u}_i \cdot \mathbf{u}_j = \cos\theta_{ij}.$$

For our three customers, this gives

$$\mathbf{U}\mathbf{U}^\top \approx \begin{pmatrix} 1 & 1 & 0.08 \\ 1 & 1 & 0.08 \\ 0.08 & 0.08 & 1 \end{pmatrix}.$$

We can read that the matrix is **symmetric** (Alice resembles Ben as much as Ben resembles Alice), that its **diagonal is 1** (everyone resembles themselves perfectly), and that Alice and Ben are identical while Carla is very different from them. With five thousand customers, it would be the same operation: a single matrix multiplication.


> ✅ **Key takeaways (matrices).**
>
> - A matrix is an $n \times p$ table: rows = individuals, columns = variables.
> - $(\mathbf{A}\mathbf{B})_{ij}$ = row $i$ of $\mathbf{A}$ $\cdot$ column $j$ of $\mathbf{B}$; the dimensions must fit together: $(n\times p)(p \times q)$.
> - The matrix product is **not commutative**.
> - To solve $\mathbf{M}\mathbf{x} = \mathbf{b}$, use `np.linalg.solve`. If $\det\mathbf{M} = 0$ (rank too low), there is no unique solution.
> - Redundant columns lower the rank: they are the source of multicollinearity.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercise 1.2.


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


## 1.2 Calculus: measuring change

Linear algebra taught us to describe data. **Calculus** teaches us to describe how things **change**. It is what lets us answer questions such as: "if I raise my price by one dollar, does my revenue go up or down, and by how much?" It rests on two notions: the **derivative** (instantaneous change) and the **integral** (accumulated change).

### 1.2.1 The derivative: how fast a function changes

> 💡 **Intuition.** If a function describes **where you are**, its derivative describes **how fast you are moving**. In a car, the distance traveled is the function; the speedometer shows its derivative. Graphically, the derivative at a point is the **slope of the tangent** to the curve at that point.

#### A function to start with

A **function** assigns to each input value $x$ an output value $f(x)$. Here is the one we will use in this section: the owner's weekly profit on a piece of pottery, as a function of the number $q$ of pieces sold. The more she sells, the more she has to lower the price, and there are \$300 of fixed costs:

$$P(q) = -2q^2 + 80q - 300.$$

For example, $P(20) = -2\cdot 400 + 1600 - 300 = 500$ dollars.

#### First, the idea of a limit

To define the derivative, we need the notion of a **limit**: the value that a quantity *tends toward* as we approach a point, even if we can never reach that point.

> 🧪 **Example.** Consider $f(x) = \dfrac{x^2 - 1}{x - 1}$. It is not defined at $x = 1$ (division by zero). But what happens as $x$ gets close to it? Let us compute a few values (since $x^2-1=(x-1)(x+1)$, we have $f(x)=x+1$ whenever $x\neq1$):

| $x$ | 0.9 | 0.99 | 0.999 | 1.001 | 1.01 | 1.1 |
|---|---|---|---|---|---|---|
| $f(x)$ | 1.9 | 1.99 | 1.999 | 2.001 | 2.01 | 2.1 |


We see that $f(x)$ gets closer and closer to **2**. We write $\lim_{x \to 1} f(x) = 2$. A limit describes behavior **near** a point, not at the point itself.

#### Definition of the derivative

How do we measure the slope of a curve at a single point? A slope is measured between two points. So the idea is to take two very close points, $x$ and $x + h$, and look at the slope of the line joining them, the **difference quotient**

$$\frac{f(x + h) - f(x)}{h}.$$

Then let $h$ tend to zero. The **derivative** is the limit, when it exists:

$$f'(x) = \lim_{h \to 0} \frac{f(x + h) - f(x)}{h}.$$

> 🧪 **With numbers.** Take $f(x) = x^2$ at the point $x = 3$ and bring $h$ closer to zero. The difference quotient $\dfrac{(3+h)^2 - 3^2}{h}$ is $7$ for $h=1$, then $6.1$, $6.01$, $6.001$, $6.0001$ for $h = 0.1$, $0.01$, $0.001$, $0.0001$.


The values approach **6**. And $2 \times 3 = 6$: the derivative of $x^2$ seems to be $2x$. Let us prove it.

> 📐 **Proof: the derivative of $x^2$ is $2x$.**
>
> $$\frac{(x+h)^2 - x^2}{h} = \frac{x^2 + 2xh + h^2 - x^2}{h} = \frac{2xh + h^2}{h} = 2x + h.$$
>
> As $h \to 0$, this quantity tends to $2x$. So $(x^2)' = 2x$. $\blacksquare$
>
> Note that the numerical values above follow this result exactly: the quotient is $2\cdot 3 + h = 6 + h$, that is, 7, 6.1, 6.01, 6.001, 6.0001.

#### The rules

We do not recompute a limit every time. We use rules, which are worth knowing by heart:

| Function | Derivative | Example |
|---|---|---|
| constant $c$ | $0$ | $(7)' = 0$ |
| $x^n$ | $n\,x^{n-1}$ | $(x^3)' = 3x^2$; $(\sqrt{x})' = \frac{1}{2\sqrt{x}}$ |
| $e^{x}$ | $e^{x}$ | |
| $\ln x$ | $\dfrac1x$ | |
| sum $f + g$ | $f' + g'$ | $(x^2 + 5x)' = 2x + 5$ |
| multiple $c\,f$ | $c\,f'$ | $(4x^3)' = 12x^2$ |
| product $f\,g$ | $f'g + fg'$ | $(x\,e^x)' = e^x + x\,e^x$ |
| composition $f(g(x))$ | $f'(g(x))\cdot g'(x)$ | see below |

The last rule, the **chain rule**, is the most important one for what follows: it is what makes the training of every neural network work. It says: *differentiate the outside without touching the inside, then multiply by the derivative of the inside.*

> 🧪 **Example.** $h(x) = (3x + 1)^2$. The outside is "square", the inside is $3x + 1$.
>
> $$h'(x) = \underbrace{2\,(3x+1)}_{\text{derivative of the outside}} \times \underbrace{3}_{\text{derivative of the inside}} = 6(3x+1) = 18x + 6.$$
>
> **Check**: expanding, $h(x) = 9x^2 + 6x + 1$, whose derivative is $18x + 6$. ✔
>
> Another example, which will soon be useful: $\dfrac{d}{dx}\,e^{-0.5x} = -0.5\,e^{-0.5x}$ (the inside is $-0.5x$, whose derivative is $-0.5$).

To **check** a derivative computed by hand (or hunt down a mistake), compare it with a numerical derivative, the slope between $x - h$ and $x + h$ for a very small $h$ (the "central difference"):

$$f'(x) \approx \frac{f(x+h) - f(x-h)}{2h}, \qquad h \approx 10^{-6}.$$

For $x^3$ at $x=2$, $(3x+1)^2$ at $x=1$, $e^{-0.5x}$ at $x=2$ and $\ln(2x)$ at $x=4$, this formula gives back the exact derivatives ($12$, $24$, $-0.1839$, $0.25$) to within six decimal places.


> ✅ **A good habit.** Every time you differentiate a complicated expression, compare it with a numerical derivative. Sign errors and a forgotten "times the derivative of the inside" are the most common mistakes.

#### A decision example: at what sales level is profit highest?

Back to $P(q) = -2q^2 + 80q - 300$. Let us first look at it for a few values of $q$:

| $q$ | 10 | 15 | 20 | 25 | 30 |
|---|---|---|---|---|---|
| $P(q)$ (dollars) | 300 | 450 | 500 | 450 | 300 |


Profit rises, reaches a peak, then falls again: it is a parabola that opens downward. **At the peak the tangent is horizontal, so the derivative is zero.** That is the key to optimization. Differentiate:

$$P'(q) = -4q + 80.$$

Solve $P'(q) = 0$: $-4q + 80 = 0$, so $q = 20$ pieces, for a profit of $P(20) = 500$ dollars.

The derivative also has a direct economic reading: it is the **marginal profit**, the approximate gain from one additional piece. At $q = 10$, $P'(10) = -40 + 80 = 40$ dollars. Compare with the true difference: $P(11) - P(10) = 338 - 300 = 38$ dollars.


The slope (40) is a good approximation of the actual gain (38): it is exact for an infinitely small change, and approximate for a change of one piece. A numerical search for the maximum, without using the derivative, does find $q = 20$ and a profit of \$500.


![Weekly profit as a function of the number of pieces sold. At q = 10 the tangent rises with a slope of 40; at q = 20 it is horizontal: this is the peak.](figures/ch01-profit-tangents.png)

#### How do we know whether it is a maximum or a minimum?

A zero derivative flags a **candidate** point, not necessarily a maximum. We then look at the **second derivative** $f''$ (the derivative of the derivative, which measures how the slope itself changes):

- $f''(x) < 0$: the slope is decreasing, the curve is a "hill", it is a **local maximum**;
- $f''(x) > 0$: the slope is increasing, the curve is a "valley", it is a **local minimum**;
- $f''(x) = 0$: we cannot conclude.

Here $P''(q) = -4 < 0$: it is indeed a maximum.

> ⚠️ **Pitfall.** "Zero derivative" does not mean "extremum". For $f(x) = x^3$, we have $f'(0) = 3\cdot 0^2 = 0$, and yet the function only ever increases: at 0 the tangent is horizontal but the curve keeps rising (this is an *inflection point*). Always check with the second derivative, or by comparing values on either side.

> ✅ **Key takeaways (derivative).**
>
> - $f'(x)$ is the slope of the tangent at $x$: the instantaneous rate of change.
> - The five rules to master: powers, sum, multiple, product, chain rule.
> - To optimize: look for $f'(x) = 0$, then check with $f''$.
> - Comparing a derivative done by hand with a numerical one catches mistakes.

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercise 1.4.


### 1.2.2 Partial derivatives and the gradient: several variables at once

A data science model rarely has a single parameter: it has two, ten, or a billion. So we need to differentiate functions of **several variables**.

> 💡 **Intuition.** Imagine standing on a foggy hillside, wanting to climb as fast as possible. Under your feet, the ground tilts more in one direction than in the others. The **gradient** is the arrow that shows **the direction of steepest ascent**, and its length tells you how steep it is. To go down, walk in the opposite direction.

#### Partial derivatives

For a function $f(x, y)$, the **partial derivative with respect to $x$**, written $\dfrac{\partial f}{\partial x}$, is found by differentiating with respect to $x$ **while treating $y$ as a constant**. The same goes for $y$.

> 🧪 **Example.** Let $f(x, y) = x^2 + 3y^2$ (a "bowl" that is steeper in the $y$ direction).
>
> $$\frac{\partial f}{\partial x} = 2x, \qquad \frac{\partial f}{\partial y} = 6y.$$
>
> (For $\partial f/\partial x$, the term $3y^2$ is a constant: its derivative is 0.)

The **gradient** is the vector that gathers all the partial derivatives:

$$\nabla f(x, y) = \begin{pmatrix} \partial f/\partial x \\ \partial f/\partial y \end{pmatrix} = \begin{pmatrix} 2x \\ 6y \end{pmatrix}.$$

At $(1, 1)$ we get $\nabla f(1,1) = (2, 6)$: the slope is 3 times steeper in the $y$ direction than in the $x$ direction.

#### Why does the gradient point toward the steepest ascent?

In a direction given by a vector $\mathbf{u}$ of length 1, the slope of $f$ (the **directional derivative**) is

$$D_{\mathbf{u}} f = \nabla f \cdot \mathbf{u}.$$

And we know how to bound that dot product.

> 📐 **Proof.** By the dot product formula from 1.1.1,
>
> $$D_{\mathbf{u}} f = \nabla f \cdot \mathbf{u} = \|\nabla f\|\,\|\mathbf{u}\|\cos\theta = \|\nabla f\|\cos\theta,$$
>
> where $\theta$ is the angle between $\mathbf{u}$ and the gradient. This quantity is largest when $\cos\theta = 1$, that is, when $\mathbf{u}$ points **in the same direction as the gradient**, and the slope is then $\|\nabla f\|$. It is smallest (the steepest descent, with slope $-\|\nabla f\|$) when $\theta = 180^\circ$, that is, in the direction $-\nabla f$. $\blacksquare$
>
> (Notice that this is the same Cauchy-Schwarz inequality as in section 1.1.1.)

Let us check at $(1, 1)$, where $\nabla f = (2, 6)$ and $\|\nabla f\| = \sqrt{40} \approx 6.325$, by computing the slope of $f$ in four directions $\mathbf{u}$ (of length 1), using $\nabla f\cdot\mathbf{u}$:

| Direction | $(1, 0)$ | $(0, 1)$ | along the gradient | opposite to the gradient |
|---|---|---|---|---|
| Slope | $2$ | $6$ | $+6.325$ | $-6.325$ |

(A numerical calculation of the slope using small steps, carried out in parallel, gives the same values.)


The slope is largest ($\|\nabla f\| = \sqrt{40}$) in the direction of the gradient, and smallest ($-\sqrt{40}$) in the opposite direction. No other direction does better.

![Contour lines of f(x,y) = x² + 3y² (each ellipse is a constant "altitude") and, at each point, the direction of steepest descent (−gradient). The arrows are perpendicular to the contour lines and point down into the bowl.](figures/ch01-gradient-contours.png)

Two facts to remember from this figure: the gradient is **perpendicular to the contour lines**, and **−gradient points downhill**. That is exactly what we will use in 1.3 to walk down to the minimum.

#### An example: the gradient of a line's error

The owner wants to fit a line $y = ax + b$ to three measurements $(x_i, y_i)$: $(1, 2)$, $(2, 3)$ and $(3, 5)$. To measure how good a candidate line is, we use the **sum of squared errors**:

$$L(a, b) = \sum_{i=1}^{3}\bigl(y_i - (a x_i + b)\bigr)^2.$$

This is a function of **two** variables, $a$ and $b$. Let $r_i = y_i - (ax_i + b)$ be the error at point $i$. By the chain rule:

$$\frac{\partial L}{\partial a} = -2\sum_i x_i\, r_i, \qquad \frac{\partial L}{\partial b} = -2\sum_i r_i.$$

> 🧪 **By hand at $(a, b) = (0, 0)$** (the line $y = 0$). The errors are $r = (2, 3, 5)$.
>
> - $L(0,0) = 4 + 9 + 25 = 38$.
> - $\partial L/\partial a = -2\,(1\cdot 2 + 2\cdot 3 + 3\cdot 5) = -2 \times 23 = -46$.
> - $\partial L/\partial b = -2\,(2 + 3 + 5) = -20$.
>
> The gradient $(-46, -20)$ is strongly negative: increasing $a$ and $b$ sharply reduces the error.


At the point $(a, b) = (1.5,\;1/3)$ the gradient is **zero**: we are at the bottom of the bowl. By hand: the errors are then $r = (2 - \tfrac{11}{6},\; 3 - \tfrac{10}{3},\; 5 - \tfrac{29}{6}) = (\tfrac16,\,-\tfrac13,\,\tfrac16)$, so $\sum r_i = 0$ and $\sum x_i r_i = \tfrac16 - \tfrac23 + \tfrac12 = 0$, and the loss is $L = \tfrac1{36} + \tfrac19 + \tfrac1{36} = \tfrac16 \approx 0.167$. In 1.3 we will show how to get there automatically.

> ✅ **Key takeaways (gradient).**
>
> - The gradient $\nabla f$ gathers the partial derivatives; it points toward the **steepest ascent** and its norm measures the slope.
> - $-\nabla f$ points toward the steepest **descent**.
> - At a minimum (or a maximum, or a saddle point), the gradient is zero.
> - The chain rule makes computing the gradient of a "sum of squared errors" mechanical: this is the heart of model training.

> 📒 **Practice.** Workbook, chapter 1: application 1.6, exercise 1.5.

### 1.2.3 Integrals: accumulating small changes

> 💡 **Intuition.** The integral is the inverse operation of the derivative. If the derivative gives "the speed at each instant", the **integral** gives "the distance covered over an interval": it **adds up infinitely many small pieces**. Graphically, it is the **area under the curve**.
>
> In data science, the integral is mostly used for one thing: computing **probabilities**. When a quantity is described by a density curve, the probability of an event is the area under the curve over the region concerned.

#### Computing an area with rectangles

The area under a curve $f$ between $a$ and $b$ is written $\displaystyle\int_a^b f(x)\,dx$. **Riemann's** idea: cut the interval into $n$ narrow strips, approximate each strip by a rectangle of height $f(x)$, and add them up. The larger $n$ is, the better the approximation.

> 🧪 **Worked by hand.** Area under $f(x) = x^2$ between 0 and 3, with $n = 3$ rectangles of width 1 (height measured at the right edge): $1\cdot 1^2 + 1 \cdot 2^2 + 1\cdot 3^2 = 1 + 4 + 9 = 14$. This is a rough approximation (the rectangles stick out above the curve). With $n = 6$ rectangles of width $0.5$: $0.5\,(0.5^2 + 1^2 + 1.5^2 + 2^2 + 2.5^2 + 3^2) = 0.5 \times 22.75 = 11.375$. Better! Continuing with more and more rectangles gives:

| $n$ | 3 | 6 | 30 | 300 | 3000 |
|---|---|---|---|---|---|
| approximate area | 14.000 | 11.375 | 9.455 | 9.045 | 9.005 |


The approximations converge to **9** (the exact value). The integral *is* that limit.

#### The fundamental theorem: the derivative in reverse

Do we always have to cut things into rectangles? Fortunately not. The **fundamental theorem of calculus** links the integral and the derivative:

> If $F$ is an **antiderivative** of $f$ (that is, $F' = f$), then
> $$\int_a^b f(x)\,dx = F(b) - F(a).$$

> 🧪 **Example.** For $f(x) = x^2$, an antiderivative is $F(x) = x^3/3$ (since $(x^3/3)' = x^2$). So $\int_0^3 x^2\,dx = F(3) - F(0) = 9 - 0 = 9$. ✔ This is the value our rectangles were converging to.

A few antiderivatives worth knowing:

| $f(x)$ | an antiderivative $F(x)$ |
|---|---|
| $x^n$ ($n \ne -1$) | $\dfrac{x^{n+1}}{n+1}$ |
| $e^{kx}$ | $\dfrac{e^{kx}}{k}$ |
| $\dfrac{1}{x}$ | $\ln\lvert x\rvert$ |

> 📐 **Why it works: the idea of the proof.** Let $A(x) = \int_a^x f(t)\,dt$ be the area accumulated up to $x$. When $x$ moves forward by $h$, the area gains a thin strip of width $h$ and height roughly $f(x)$: $A(x+h) - A(x) \approx f(x)\,h$. Dividing by $h$ and letting $h$ tend to 0, we get $A'(x) = f(x)$. So the accumulated area is **an** antiderivative of $f$; two antiderivatives differ only by a constant, which disappears in the difference $F(b) - F(a)$. $\blacksquare$ (A simplified proof, enough for the intuition.)

#### An example: an order within the next three minutes?

On the shop's site, at peak time, an order arrives every 2 minutes on average. We will show in chapter 2 that the waiting time $T$ (in minutes) until the next order follows an **exponential distribution** with rate $\lambda = 0.5$ per minute, whose density is

$$f(t) = \lambda\,e^{-\lambda t} = 0.5\,e^{-0.5\,t}, \qquad t \ge 0.$$

The probability that an order arrives within the next 3 minutes is the area under this curve between 0 and 3.

> 🧪 **By hand.** An antiderivative of $0.5\,e^{-0.5t}$ is $-e^{-0.5t}$ (differentiate: $-(-0.5)e^{-0.5t} = 0.5\,e^{-0.5t}$ ✔). So
>
> $$P(T \le 3) = \bigl[-e^{-0.5\,t}\bigr]_0^3 = -e^{-1.5} - (-e^{0}) = 1 - e^{-1.5} \approx 0.777.$$


![Density of the waiting time until the next order. The shaded area between 0 and 3 minutes is 0.777: there is about a 78% chance that an order arrives within the next three minutes.](figures/ch01-waiting-density.png)

**Reading the result.** The exact calculation and a numerical integration agree: about a **77.7%** chance. And the **total** area under the curve is 1: this is required of every probability density (the probability that *something* happens is 100%). We will return to these ideas in detail in chapter 2.

> ⚠️ **Pitfall: areas below the axis count as negative.** If $f$ is negative over part of the interval, the integral counts that part with a minus sign. The integral measures an accumulated **signed** quantity, not always a geometric area.

> ✅ **Key takeaways (integral).**
>
> - $\int_a^b f(x)\,dx$ is the (signed) area under the curve between $a$ and $b$: a limit of sums of rectangles.
> - Fundamental theorem: $\int_a^b f = F(b) - F(a)$ where $F' = f$.
> - For a probability density, the area under the curve over a region **is** the probability of that region; the total area is 1.

> 📒 **Practice.** Workbook, chapter 1: application 1.7.


## 1.3 Optimization: finding the best choice

Almost every data science problem comes down to the same question: **among all the possible values of my model's parameters, which one is best?** And "best" means the one that **minimizes an error** (or maximizes a gain). This is the third sentence of our epigraph: *learning is minimizing an error*. Everything we have seen in this chapter (vectors, matrices, derivatives, gradients) comes together here.

### 1.3.1 The optimization problem

An **optimization problem** consists of finding the parameters $\boldsymbol{\theta}$ that minimize an **objective function** $f(\boldsymbol{\theta})$ (also called a *cost function* or *loss function*):

$$\boldsymbol{\theta}^\star = \underset{\boldsymbol{\theta}}{\arg\min}\; f(\boldsymbol{\theta}).$$

The notation $\arg\min$ reads "the argument that minimizes": we want to know **where** the minimum is reached, not just its value. Maximizing $f$ is the same as minimizing $-f$, so we can always turn the problem into a minimization.

We have already met two problems of this kind:

- the profit $P(q)$ from section 1.2 (one variable, maximization);
- the loss $L(a, b)$ of a line fitted to points (two variables, minimization).

> 💡 **A useful reminder.** At points where the gradient vanishes ($\nabla f = \mathbf{0}$), the function is "flat". These points are **candidates**: a local minimum, a local maximum, or a saddle point. The question is which one, and above all whether it is the **best of all** (a *global* minimum) or only the best in its neighborhood (a *local* minimum).

### 1.3.2 Convexity: when there is only one valley

> 💡 **Intuition.** Picture a bowl: wherever you place a marble, it rolls to the single lowest point. Now picture a mountain landscape with several valleys: the marble can get stuck in a small valley while a deeper one exists elsewhere. A **convex** function is a bowl: **no way to get trapped**.

Formally, $f$ is **convex** if, for any two points $\mathbf{x}$ and $\mathbf{y}$ and every $t \in [0, 1]$,

$$f\bigl(t\,\mathbf{x} + (1-t)\,\mathbf{y}\bigr) \;\le\; t\,f(\mathbf{x}) + (1-t)\,f(\mathbf{y}).$$

Graphically: **the chord joining two points of the curve never goes below the curve**. For a twice-differentiable function of one variable, this is equivalent to $f''(x) \ge 0$ everywhere.

| Function | $f''$ | Convex? |
|---|---|---|
| $x^2$ | $2$ | yes |
| $\lvert x\rvert$ | (not differentiable at 0, but the chord stays above) | yes |
| $e^x$ | $e^x > 0$ | yes |
| $x^3$ | $6x$ (changes sign) | **no** |
| $\sin x$ | $-\sin x$ (changes sign) | **no** |

The property that makes convexity so valuable:

> **Theorem.** If $f$ is convex, **every local minimum is a global minimum**.

> 📐 **Proof.** We argue by contradiction. Let $\mathbf{x}^\star$ be a local minimum of $f$, and suppose there is a point $\mathbf{y}$ with $f(\mathbf{y}) < f(\mathbf{x}^\star)$. For $t \in (0, 1)$, consider the point $\mathbf{z}_t = (1-t)\,\mathbf{x}^\star + t\,\mathbf{y}$, on the segment joining $\mathbf{x}^\star$ to $\mathbf{y}$. By convexity,
>
> $$f(\mathbf{z}_t) \le (1-t)\,f(\mathbf{x}^\star) + t\,f(\mathbf{y}) < (1-t)\,f(\mathbf{x}^\star) + t\,f(\mathbf{x}^\star) = f(\mathbf{x}^\star).$$
>
> But as $t \to 0$, the point $\mathbf{z}_t$ gets closer to $\mathbf{x}^\star$ while keeping $f(\mathbf{z}_t) < f(\mathbf{x}^\star)$: so there are points arbitrarily close to $\mathbf{x}^\star$ where $f$ is smaller. This contradicts the fact that $\mathbf{x}^\star$ is a local minimum. $\blacksquare$

#### The least-squares loss is convex

Here is the result that explains why linear regression is "easy" to optimize. For a linear model, the loss is written with a data matrix $\mathbf{X}$ (one row per individual), a parameter vector $\boldsymbol{\theta}$ and a target vector $\mathbf{y}$:

$$L(\boldsymbol{\theta}) = \|\mathbf{y} - \mathbf{X}\boldsymbol{\theta}\|^2.$$

Its gradient is $\nabla L(\boldsymbol{\theta}) = -2\,\mathbf{X}^\top(\mathbf{y} - \mathbf{X}\boldsymbol{\theta})$ (the matrix form of what we computed by hand in 1.2.2), and its second derivative, the **Hessian matrix**, is $\mathbf{H} = 2\,\mathbf{X}^\top\mathbf{X}$.

> 📐 **Proof: the Hessian is positive semidefinite, so $L$ is convex.** For any vector $\mathbf{v}$,
>
> $$\mathbf{v}^\top\mathbf{H}\,\mathbf{v} = 2\,\mathbf{v}^\top\mathbf{X}^\top\mathbf{X}\,\mathbf{v} = 2\,\|\mathbf{X}\mathbf{v}\|^2 \;\ge\; 0.$$
>
> A Hessian whose eigenvalues are all nonnegative corresponds to a convex function (the counterpart in several variables of $f'' \ge 0$). $\blacksquare$
>
> Moreover, if the columns of $\mathbf{X}$ are **independent** (full rank), then $\mathbf{X}\mathbf{v} = \mathbf{0}$ is possible only for $\mathbf{v} = \mathbf{0}$: the Hessian is positive definite, and the bowl has a **unique** bottom.

Here we meet the rank from section 1.1 again. Take our redundant columns (price before tax and price with tax): if $\mathbf{X}$ contains both, then $\boldsymbol{\theta} = (1, 0)$ ("use the price before tax") and $\boldsymbol{\theta} = (0, 1/1.19)$ ("use the price with tax divided by 1.19") produce **exactly the same predictions** and therefore the same loss: the bottom of the bowl is a *trough*, not a point. The minimum exists but is not unique.


For our little three-point example, the Hessian is $2\mathbf{X}^\top\mathbf{X}$, where $\mathbf{X}$ is made of the column $x = (1,2,3)$ and a column of 1s. We compute $\mathbf{X}^\top\mathbf{X} = \begin{pmatrix}14 & 6\\ 6 & 3\end{pmatrix}$, so

$$\mathbf{H} = \begin{pmatrix}28 & 12\\ 12 & 6\end{pmatrix}, \qquad \operatorname{tr}\mathbf{H} = 34,\quad \det\mathbf{H} = 168 - 144 = 24,$$

which means its eigenvalues are $\lambda = 17 \pm \sqrt{265}$, about $33.28$ and $0.72$.


Both eigenvalues ($0.72$ and $33.28$) are positive: $L$ is convex, with a unique minimum. Notice, however, that they are **very unequal** (a ratio of 46). This means the bowl is very elongated: steep in one direction, almost flat in the other. We are about to see that this has concrete consequences.

### 1.3.3 Gradient descent

> 💡 **Intuition.** You are a hiker in the fog; you cannot see the valley, but you can feel the slope under your feet. The strategy: **take a step in the direction where the ground drops the most, then repeat**. We already know that this direction is $-\nabla f$.

#### The algorithm

Start from an initial point $\boldsymbol{\theta}_0$ and repeat:

$$\boxed{\;\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\nabla f(\boldsymbol{\theta}_k)\;}$$

The number $\eta > 0$ is the **learning rate**: the length of our strides. We stop when the gradient is almost zero, or after a fixed number of iterations.

#### A one-variable example, worked by hand

Let us minimize $f(x) = (x - 3)^2$. Its derivative is $f'(x) = 2(x - 3)$ and its minimum is obviously at $x = 3$. Start from $x_0 = 0$ with $\eta = 0.1$.

> 🧪 **Step by step.**
>
> - $x_1 = 0 - 0.1 \times 2(0 - 3) = 0 + 0.6 = 0.6$
> - $x_2 = 0.6 - 0.1 \times 2(0.6 - 3) = 0.6 + 0.48 = 1.08$
> - $x_3 = 1.08 - 0.1 \times 2(1.08 - 3) = 1.08 + 0.384 = 1.464$
>
> We move toward 3 in shorter and shorter steps (the slope gets gentler as we near the bottom).

Can we predict this behavior? Yes, and it is instructive:

> 📐 **Proof: when does the descent converge?** Write the iteration: $x_{k+1} = x_k - 2\eta(x_k - 3)$. Subtract 3 from both sides:
>
> $$x_{k+1} - 3 = (x_k - 3) - 2\eta(x_k - 3) = (1 - 2\eta)\,(x_k - 3).$$
>
> So the gap to the minimum is **multiplied at each step by the same factor** $(1 - 2\eta)$. By induction, $x_k - 3 = (1 - 2\eta)^k\,(x_0 - 3)$. This gap tends to zero if and only if $|1 - 2\eta| < 1$, that is,
>
> $$0 < \eta < 1.$$
>
> With $\eta = 0.1$ the factor is $0.8$: the error shrinks by 20% at each step ($x_1 - 3 = 0.8 \times (-3) = -2.4$, so $x_1 = 0.6$ ✔). The case $\eta = 0.5$ gives a factor of 0: convergence **in a single step** (this is the ideal learning rate, equal to the inverse of the curvature $f'' = 2$). For $\eta > 1$ the factor exceeds 1 in absolute value: the error **grows** at each step. $\blacksquare$

Here are the first six steps for five values of $\eta$ (starting at $x_0 = 0$):

| $\eta$ | $x_0$ | $x_1$ | $x_2$ | $x_3$ | $x_4$ | $x_5$ | $x_6$ |
|---|---|---|---|---|---|---|---|
| 0.1 | 0 | 0.6 | 1.08 | 1.464 | 1.771 | 2.017 | 2.214 |
| 0.5 | 0 | 3 | 3 | 3 | 3 | 3 | 3 |
| 0.9 | 0 | 5.4 | 1.08 | 4.536 | 1.771 | 3.983 | 2.214 |
| 1.0 | 0 | 6 | 0 | 6 | 0 | 6 | 0 |
| 1.1 | 0 | 6.6 | −1.32 | 8.184 | −3.221 | 10.465 | −5.958 |


We see that $\eta = 0.1$ converges gently; $\eta = 0.5$ lands on 3 at the very first step; $\eta = 0.9$ converges **while oscillating** from one side of the minimum to the other; $\eta = 1$ oscillates forever between 0 and 6 without ever converging; $\eta = 1.1$ **diverges** (the values move further and further away).

![Gradient descent on f(x) = (x−3)² for three learning rates: cautious (slow), well chosen (fast), too large (divergence).](figures/ch01-descent-1d.png)

> ⚠️ **Pitfall: choosing the learning rate.** Too small, and the computation is slow; too large, and the algorithm diverges. In practice, the learning rate is tuned by trial and error, or with adaptive methods (which we will see in volume III).

#### Gradient descent in two dimensions: fitting a line

Now for the line fitted to the points $(1,2)$, $(2,3)$, $(3,5)$. For the loss $L(\boldsymbol{\theta}) = \|\mathbf{y} - \mathbf{X}\boldsymbol{\theta}\|^2$, the gradient is $-2\mathbf{X}^\top(\mathbf{y} - \mathbf{X}\boldsymbol{\theta})$. The whole algorithm fits in five lines:

1. choose a starting point $\boldsymbol{\theta}_0$ and a learning rate $\eta$;
2. compute the gradient $\mathbf{g} = \nabla L(\boldsymbol{\theta})$;
3. if $\|\mathbf{g}\|$ is almost zero, stop;
4. otherwise, replace $\boldsymbol{\theta}$ with $\boldsymbol{\theta} - \eta\,\mathbf{g}$;
5. go back to 2 (at most a fixed number of times).

The full code is in application 1.8 of the workbook.


We saw that the eigenvalues of the Hessian are 0.72 and 33.28. For the descent to converge, the learning rate must be less than $2/\lambda_{\max} = 2/33.28 \approx 0.060$ (the same reasoning as $0 < \eta < 1$ in one dimension, where the curvature was 2). Let us try a learning rate of $0.05$ (acceptable), then $0.07$ (too large). Here is what we observe.


With $\eta = 0.05$, the algorithm converges to $(1.5,\;0.3333)$, the line $y = 1.5x + 1/3$, but it needs **335 iterations** for a three-point problem. With $\eta = 0.07$ (just above the 0.060 limit), the loss **explodes**.

Why so many iterations? Because of the elongated bowl: the learning rate is limited by the steep direction (eigenvalue 33), but progress in the almost flat direction (eigenvalue 0.72) is tiny. There is a classic and very simple cure: **center** the variable. Instead of $x = (1, 2, 3)$, use $x - \bar{x} = (-1, 0, 1)$.

> 🧪 **Why does this help?** With the centered column, the product $\mathbf{X}^\top\mathbf{X}$ becomes **diagonal**: $\begin{pmatrix}2&0\\0&3\end{pmatrix}$. The two directions become independent, with comparable curvatures (4 and 6 for the Hessian). The bowl is almost round.


**18 iterations instead of 335**, for exactly the same result. (The original line is recovered with $b = b' - a\,\bar{x}$.) This is why variables are almost always **centered and standardized** before training a model by gradient descent.

Finally, for this particular problem there is an **exact** solution, with no iterating. The gradient vanishes when $-2\mathbf{X}^\top(\mathbf{y} - \mathbf{X}\boldsymbol{\theta}) = \mathbf{0}$, that is, when

$$\mathbf{X}^\top\mathbf{X}\,\boldsymbol{\theta} = \mathbf{X}^\top\mathbf{y},$$

a linear system (the "normal equations") that we know how to solve from 1.1.2. Here $\mathbf{X}^\top\mathbf{X} = \begin{pmatrix}14&6\\6&3\end{pmatrix}$ (with determinant $6$) and $\mathbf{X}^\top\mathbf{y} = (23,\,10)^\top$, so

$$\boldsymbol{\theta} = \frac16\begin{pmatrix}3&-6\\-6&14\end{pmatrix}\begin{pmatrix}23\\10\end{pmatrix} = \frac16\begin{pmatrix}9\\2\end{pmatrix} = \begin{pmatrix}1.5\\ 1/3\end{pmatrix},$$

the same line $y = 1.5\,x + 1/3$ as gradient descent, found without iterating.


So why use gradient descent at all? Because **most models have no exact solution**: neural networks, logistic regression, and so on. Gradient descent works wherever we can compute a gradient. Linear regression is our training ground, because we know the right answer.

![Path of gradient descent over the contour lines of the loss, with the raw variable (left) and the centered variable (right). The elongated bowl forces a zigzag; the almost round bowl lets us go straight to the goal.](figures/ch01-descent-2d.png)

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.6 and 1.8.

### 1.3.4 A decision example: the price that maximizes revenue

Here is a small, realistic decision problem that brings the whole chapter together. Application 1.9 of the workbook goes through it again step by step with code. The owner has tested eight prices for the same ceramic bowl, each for one week:

| Price $p$ (dollars) | 25 | 28 | 31 | 34 | 37 | 40 | 43 | 46 |
|-------------------|---|---|---|---|---|---|---|---|
| Sales $q$ (pieces) | 93 | 82 | 82 | 69 | 67 | 56 | 56 | 47 |

**Step 1: model the demand.** We assume a linear relationship $q = \alpha + \beta\,p$ and look for $\alpha$ and $\beta$ by gradient descent. Here prices are around 35 and sales around 70: the variables are not on the same scale. So we apply what we have just learned: **standardize the price** before descending.


Only thirteen iterations. The fitted model is $q \approx 143.9 - 2.11\,p$: **each dollar added to the price loses about 2.1 sales per week**. (A direct fit with the normal equations gives exactly the same values.)

**Step 2: write the revenue.** Revenue is price times quantity sold:

$$R(p) = p \cdot q(p) = p\,(\alpha + \beta\,p) = \alpha\,p + \beta\,p^2.$$

**Step 3: maximize.** Differentiate and set to zero: $R'(p) = \alpha + 2\beta\,p = 0$, hence

$$p^\star = -\frac{\alpha}{2\beta}.$$

Since $\beta < 0$, we have $R'' = 2\beta < 0$: it is indeed a maximum.


![Left: the eight measurements and the fitted demand line. Right: expected revenue by price, with its maximum near 34 dollars.](figures/ch01-demand-revenue.png)

**Result.** The price that maximizes revenue is about **\$34**, with an expected weekly revenue of \$2,454. At the current price of \$40, it would be \$2,380: lowering the price by 6 dollars would bring in a little over **\$70 more per week**, about 3% better.

> ⚠️ **Caution.** This result comes from **eight** points and a very simple model. It says nothing about uncertainty (how far off could $p^\star$ be?), about profit (here we maximized *revenue*, ignoring costs), or about extrapolation outside the range of prices tested. Those questions are the subject of chapter 3 (statistics) and volume II (regression). Remember the approach: **model, write the objective function, differentiate it, set it to zero.**

> 📒 **Practice.** Workbook, chapter 1: application 1.9.

### 1.3.5 Constrained optimization: Lagrange multipliers

In real life we almost never optimize freely: we have a **budget**, a capacity, a maximum weight. We then look for the best choice **among those that satisfy a constraint**.

> 💡 **Intuition.** You want to reach the highest point of a hill, but you must stay on a trail. At the best point of the trail, following it can no longer take you higher: the trail is **tangent to a contour line** of the hill. At that spot, the hill's direction of steepest ascent (the gradient of $f$) is **perpendicular to the trail**, and therefore **parallel to the gradient of the constraint** (which is also perpendicular to the trail).

#### A concrete example

The owner has an advertising budget of \$1,000 to split between two advertising channels, channel A ($x$ dollars) and channel B ($y$ dollars). She estimates the revenue generated as:

$$R(x, y) = 80\sqrt{x} + 120\sqrt{y}.$$

(The square root reflects **diminishing returns**: the first dollars invested bring in more than the last ones.) She wants to maximize $R$ subject to the constraint $x + y = 1000$.

**Lagrange's method.** Introduce a number $\lambda$ (the *multiplier*) and form the **Lagrangian**:

$$\mathcal{L}(x, y, \lambda) = 80\sqrt{x} + 120\sqrt{y} - \lambda\,(x + y - 1000).$$

Set all its partial derivatives to zero:

- $\dfrac{\partial\mathcal{L}}{\partial x} = \dfrac{40}{\sqrt{x}} - \lambda = 0$
- $\dfrac{\partial\mathcal{L}}{\partial y} = \dfrac{60}{\sqrt{y}} - \lambda = 0$
- $\dfrac{\partial\mathcal{L}}{\partial \lambda} = -(x + y - 1000) = 0$ (which gives back the constraint).

> 🧪 **Solving by hand.** The first two equations give $\dfrac{40}{\sqrt{x}} = \dfrac{60}{\sqrt{y}}$, so $\sqrt{y} = 1.5\sqrt{x}$, that is, $y = 2.25\,x$. Substituting into the constraint: $x + 2.25\,x = 1000$, so
>
> $$x = \frac{1000}{3.25} \approx 307.7\ \text{dollars}, \qquad y = 2.25\,x \approx 692.3\ \text{dollars}.$$
>
> Revenue: $80\sqrt{307.7} + 120\sqrt{692.3} \approx 1{,}403.3 + 3{,}157.4 = 4{,}560.7$ dollars.

> 📐 **Why this method works.** Along the constraint we can write $y = 1000 - x$ and see $R$ as a function of a single variable. At the maximum its derivative vanishes, which can be written $\nabla R \cdot \mathbf{t} = 0$, where $\mathbf{t}$ is the direction of the trail: $\nabla R$ is perpendicular to the trail. But so is the gradient of $g(x,y) = x + y - 1000$. Two vectors perpendicular to the same direction (in two dimensions) are parallel: $\nabla R = \lambda\,\nabla g$. That is exactly what the equations $\partial\mathcal{L}/\partial x = \partial\mathcal{L}/\partial y = 0$ say. $\blacksquare$

A numerical solver, then an exhaustive search along the constraint, give the same result as the formula: $x = 307.7$, $y = 692.3$ and a revenue of \$4,560.70.


**The multiplier $\lambda$ has a concrete meaning.** At the optimum, $\lambda = 40/\sqrt{x} \approx 40/17.54 \approx 2.28$. This is the **shadow price** of the constraint: **one extra dollar of budget would bring in about \$2.28 of additional revenue**, if the split is re-optimized. Check: raising the budget to \$1,001 actually gains \$2.2798 of revenue, against $\lambda \approx 2.2804$.


This is valuable information for setting a budget: \$1 more of advertising brings in about \$2.28 of revenue. Increasing the budget therefore pays off only if the owner's gross margin is above $1/2.28 \approx 44\%$ (otherwise the extra spending costs more than it earns).

> ✅ **Key takeaways (optimization).**
>
> - Learning = minimizing a loss function. $\arg\min$ denotes the point where the minimum is reached.
> - If the function is **convex**, every local minimum is global. The least-squares loss is convex (Hessian $2\mathbf{X}^\top\mathbf{X}$ positive semidefinite); it has a unique bottom if the columns of $\mathbf{X}$ are independent.
> - Gradient descent: $\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\nabla f(\boldsymbol{\theta}_k)$. The learning rate $\eta$ must be neither too small (slow) nor too large (divergence: we need $\eta < 2/\lambda_{\max}$ for a quadratic function).
> - **Centering and standardizing** the variables makes the bowl rounder and speeds up the descent considerably.
> - Under a constraint, set the derivatives of the Lagrangian to zero; $\lambda$ measures the marginal value of the constraint.

> 📒 **Practice.** Workbook, chapter 1: application 1.10, exercise 1.7.


## 1.4 The notation sheet

> 💡 **What is this sheet for?** Data science books are full of symbols. The goal is not to learn them by heart, but to **know where to look** when one of them stops you. Keep this page open while reading all the volumes.

### 1.4.1 Typographic conventions

| What you see | What it means | Example |
|---|---|---|
| Italic lowercase letter: $x$, $a$, $\eta$ | a **number** (scalar) | $x = 3.5$ |
| Bold lowercase: $\mathbf{x}$, $\mathbf{y}$, $\boldsymbol{\theta}$ | a **vector** (a column by default) | $\mathbf{x} = (1, 2, 3)^\top$ |
| Bold uppercase: $\mathbf{A}$, $\mathbf{X}$ | a **matrix** | $\mathbf{X} \in \mathbb{R}^{n\times p}$ |
| Italic uppercase: $X$, $Y$ | (in chapter 2) a **random variable** | $X$ = amount of a basket |
| Hat: $\hat{y}$, $\hat{\theta}$ | an **estimated** or **predicted** value | $\hat{y}_i$ = prediction for $i$ |
| Bar: $\bar{x}$ | the **mean** | $\bar{x} = \frac1n\sum x_i$ |
| Star: $p^\star$, $\theta^\star$ | the **optimal** value | $p^\star = 34.09$ |
| Superscript $\top$: $\mathbf{A}^\top$ | the **transpose** (rows ↔ columns) | |
| Superscript $-1$: $\mathbf{A}^{-1}$ | the **inverse** of a matrix | $\mathbf{A}\mathbf{A}^{-1} = \mathbf{I}$ |

> ⚠️ **Watch the indices.** $x_i$ is the $i$-th **element** of a vector, or the $i$-th **observation**. $x_{ij}$ is the element in row $i$, column $j$ of a matrix. In mathematics we count from **1**; in Python, from **0**: $x_1$ is written `x[0]`. This is the number one source of errors when turning a formula into code.

### 1.4.2 Sets and logic

| Symbol | Read as | Example and meaning |
|---|---|---|
| $\mathbb{N}, \mathbb{Z}, \mathbb{Q}, \mathbb{R}$ | natural numbers, integers, rationals, reals | $\mathbb{R}$ = every number on the line |
| $\mathbb{R}^n$ | vectors of $n$ real numbers | $\mathbb{R}^3$: ordinary space |
| $\mathbb{R}^{n\times p}$ | matrices with $n$ rows and $p$ columns | a data table |
| $\in$ | "belongs to" | $3 \in \mathbb{N}$ |
| $\subset$ | "is included in" | $\mathbb{N} \subset \mathbb{R}$ |
| $\cup$, $\cap$ | union, intersection | $A \cup B$: in $A$ **or** $B$ |
| $\emptyset$ | empty set | |
| $\forall$ | "for all" | $\forall x \in \mathbb{R},\; x^2 \ge 0$ |
| $\exists$ | "there exists" | $\exists x,\; x^2 = 2$ |
| $\Rightarrow$ | "implies" | $x > 2 \Rightarrow x > 1$ |
| $\Leftrightarrow$ | "if and only if" | |
| $:=$ | "is defined as" | $f(x) := x^2$ |
| $\approx$, $\propto$ | approximately equal; proportional to | |

### 1.4.3 Sums, products, functions

| Symbol | Meaning | NumPy equivalent |
|---|---|---|
| $\sum_{i=1}^n x_i$ | $x_1 + x_2 + \dots + x_n$ | `x.sum()` |
| $\prod_{i=1}^n x_i$ | $x_1 \times x_2 \times \dots \times x_n$ | `x.prod()` |
| $\bar{x} = \frac1n\sum x_i$ | mean | `x.mean()` |
| $\max$, $\min$ | largest, smallest value | `x.max()`, `x.min()` |
| $\arg\min_\theta f(\theta)$ | **the argument** $\theta$ that makes $f$ smallest | `np.argmin(f_values)` |
| $\arg\max$ | the same for the maximum | `np.argmax` |
| $\lvert x\rvert$ | absolute value | `np.abs(x)` |
| $\lfloor x\rfloor$, $\lceil x\rceil$ | rounded down, rounded up | `np.floor`, `np.ceil` |
| $\exp(x) = e^x$, $\ln x$ | exponential, natural logarithm | `np.exp`, `np.log` |
| $\mathbb{1}[\text{cond}]$ | 1 if the condition is true, 0 otherwise | `(cond).astype(int)` |
| $f: A\to B$ | $f$ takes values in $A$ to values in $B$ | |
| $f\circ g$ | composition: $(f\circ g)(x) = f(g(x))$ | |
| $\lim_{x\to a} f(x)$ | limit | |
| $\binom{n}{k}$ | "$n$ choose $k$" | `math.comb(n, k)` |
| $n!$ | factorial | `math.factorial(n)` |

### 1.4.4 Linear algebra and calculus

| Symbol | Meaning | NumPy equivalent |
|---|---|---|
| $\mathbf{u}\cdot\mathbf{v} = \mathbf{u}^\top\mathbf{v}$ | dot product | `u @ v` |
| $\lVert\mathbf{v}\rVert$ or $\lVert\mathbf{v}\rVert_2$ | Euclidean norm $\sqrt{\sum v_i^2}$ | `np.linalg.norm(v)` |
| $\lVert\mathbf{v}\rVert_1$ | 1-norm: $\sum\lvert v_i\rvert$ | `np.linalg.norm(v, 1)` |
| $\mathbf{A}\mathbf{B}$ | matrix product | `A @ B` |
| $\mathbf{A}^\top$ | transpose | `A.T` |
| $\mathbf{A}^{-1}$ | inverse | `np.linalg.inv(A)` (or better: `solve`) |
| $\mathbf{I}$ | identity matrix | `np.eye(n)` |
| $\det\mathbf{A}$ | determinant | `np.linalg.det(A)` |
| $\operatorname{rank}\mathbf{A}$ | number of independent columns | `np.linalg.matrix_rank(A)` |
| $\operatorname{tr}\mathbf{A}$ | trace (sum of the diagonal) | `np.trace(A)` |
| $\lambda$, $\mathbf{v}$ | eigenvalue, eigenvector: $\mathbf{A}\mathbf{v} = \lambda\mathbf{v}$ | `np.linalg.eig(A)` |
| $\mathbf{A} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top$ | singular value decomposition | `np.linalg.svd(A)` |
| $f'(x)$ or $\dfrac{df}{dx}$ | derivative | |
| $\dfrac{\partial f}{\partial x_j}$ | partial derivative | |
| $\nabla f$ | gradient (vector of partial derivatives) | |
| $\nabla^2 f$ or $\mathbf{H}$ | Hessian (matrix of second derivatives) | |
| $\int_a^b f(x)\,dx$ | integral (area under the curve) | `scipy.integrate.quad` |

### 1.4.5 The Greek alphabet in data science

Greek letters turn up everywhere. Here are the ones you will meet, with their **usual** meaning (not an absolute rule).

| Letter | Name | Common use |
|---|---|---|
| $\alpha$ | alpha | significance level of a test; intercept; regularization parameter |
| $\beta$ | beta | regression coefficients |
| $\gamma$ | gamma | learning rate (sometimes); Gamma function |
| $\delta$, $\Delta$ | delta | a small change; $\Delta x$ = difference |
| $\varepsilon$ | epsilon | a very small quantity; a model's **error** (noise) |
| $\eta$ | eta | **learning rate** |
| $\theta$ | theta | a model's **parameters** (what we learn) |
| $\lambda$ | lambda | eigenvalue; Lagrange multiplier; rate of an exponential distribution; regularization strength |
| $\mu$ | mu | **mean** of a distribution (theoretical) |
| $\nu$ | nu | degrees of freedom |
| $\pi$ | pi | 3.14159…; or a probability |
| $\rho$ | rho | **correlation** coefficient |
| $\sigma$, $\Sigma$ | sigma | **standard deviation** ($\sigma$); covariance matrix ($\boldsymbol\Sigma$); ⚠️ $\sum$ is the summation sign, not the same symbol |
| $\tau$ | tau | a threshold |
| $\phi$, $\varphi$ | phi | density of the normal distribution ($\varphi$); a transformation function |
| $\Phi$ | capital phi | cumulative distribution function of the normal distribution |
| $\chi^2$ | chi-squared | chi-squared distribution and test |
| $\omega$, $\Omega$ | omega | the set of possible outcomes ($\Omega$) |

> 🧪 **A trick for reading an unfamiliar formula.** (1) First spot what is a number, a vector, a matrix (the typography tells you). (2) Look for what is being *summed* or *minimized*. (3) Replace the symbols with a tiny numerical example ($n = 3$). A formula almost always becomes clear on a three-element example.

### 1.4.6 Example: reading a formula from start to finish

Here is the least-squares loss function, which you now know:

$$\hat{\boldsymbol\theta} = \arg\min_{\boldsymbol\theta}\; \sum_{i=1}^{n}\bigl(y_i - \mathbf{x}_i^\top\boldsymbol\theta\bigr)^2 .$$

Word for word: "the estimated parameter vector $\hat{\boldsymbol\theta}$ is **the argument $\boldsymbol\theta$ that minimizes** the sum, over the $n$ observations, of the **squared difference** between the observed value $y_i$ and the prediction $\mathbf{x}_i^\top\boldsymbol\theta$." On our three points $(1,2)$, $(2,3)$, $(3,5)$ (section 1.3), this formula gives $\hat{\boldsymbol\theta} = (1.5,\;1/3)$ and a sum of squares of $1/6 \approx 0.1667$.


A formula, a sentence, a numerical example: this triple reading is what will make you self-sufficient.


## 1.5 ➕ Going further: numerical analysis

> 🧭 **Optional section.** You can skip it without losing the thread of the book. But if one day your code gives an "almost right" result and you cannot see why, this is where the answer is.

The mathematics of the previous sections works with **exact** numbers. A computer has none: it stores numbers with a **finite** number of digits. **Numerical analysis** studies what difference that makes. The good news: a few experiments are enough to understand it all.

### 1.5.1 Why 0.1 + 0.2 is not equal to 0.3

> 💡 **Intuition.** In base 10, the number $1/3 = 0.3333\ldots$ cannot be written with a finite number of digits. The same is true of $0.1$ in base 2: the computer keeps an **approximation** of it, a very good one but not an exact one.

```python
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(f"{0.1:.25f}")
print(f"{0.3:.25f}")
```
<!--output-->
```text
0.30000000000000004
False
0.1000000000000000055511151
0.2999999999999999888977698
```

Python's decimal numbers (type `float`) follow the IEEE 754 standard in **double precision**: 64 bits, or about **16 significant digits**. The gap between 1 and the next representable number, which sets the scale of rounding errors, is called **machine epsilon**; it is about $2.2\times10^{-16}$.


> ✅ **Golden rule.** **Never** compare two floats with `==`. Test whether they are *close*:

```python
import math
print(math.isclose(0.1 + 0.2, 0.3))
print(np.isclose(0.1 + 0.2, 0.3))
```
<!--output-->
```text
True
True
```

Another trap of the same kind, which we ran into while preparing this book: asking for the base-10 logarithm of 1000.

```python
print(math.log(1000, 10))      # computes log(1000)/log(10): two roundings
print(math.log10(1000))        # dedicated function: exact here
```
<!--output-->
```text
2.9999999999999996
3.0
```

The moral: when a **dedicated** function exists (`log10`, `expm1`, `hypot`…), it is more accurate than the naive formula.

### 1.5.2 Large numbers swallow small ones

Adding a very small number to a very large one may change **nothing**:

```python
print(1e16 + 1 == 1e16)
print(1e15 + 1 == 1e15)
```
<!--output-->
```text
True
False
```

Practical consequence: the **order** of additions matters. Adding $0.1$ a million times does not give exactly 100,000: a loop of successive additions returns $100{,}000.000\,001\,33\ldots$, whereas a "compensated" sum (the `math.fsum` function) returns $100{,}000.0$, exact up to the final rounding.


### 1.5.3 Catastrophic cancellation

This is the most important trap for a data scientist. When you **subtract two nearly equal numbers**, the leading digits cancel out and all that is left is… rounding noise.

> 💡 **Intuition.** You measure two buildings, 300.00 m and 300.01 m tall, with a ruler accurate to the nearest meter. Their difference (0.01 m) is drowned in the imprecision.

A real example: computing the **variance**. There are two mathematically equivalent formulas:

- the stable formula: $\displaystyle \operatorname{Var} = \frac1n\sum (x_i - \bar{x})^2$;
- the "by hand" formula: $\displaystyle \operatorname{Var} = \overline{x^2} - \bar{x}^2$ (mean of the squares minus the square of the mean).

Let us apply both to revenues of around a billion, with a small spread:

```python
rng = np.random.default_rng(0)
x = 1e9 + rng.normal(0, 1, size=1000)          # mean ~ 1 billion, standard deviation ~ 1

var_stable = np.mean((x - x.mean()) ** 2)
var_naive  = np.mean(x ** 2) - x.mean() ** 2

print("stable formula:", round(var_stable, 6))
print("naive formula :", var_naive)
```
<!--output-->
```text
stable formula: 0.954046
naive formula : -128.0
```

The true variance is about 1. The stable formula finds it (0.95); the naive one gives **−128**, a *negative* variance, which is impossible! It is wrong because $\overline{x^2}\approx 10^{18}$ and $\bar{x}^2\approx 10^{18}$ are two nearly equal numbers whose difference is around 1: we are subtracting 18-digit numbers with only 16 digits of precision.

> ⚠️ **Consequence.** NumPy and pandas use stable algorithms, not the naive formula. The moral: **trust library functions** rather than recoding formulas from a course.

> 📐 **Why, mathematically?** If $a$ and $b$ are known with a relative error $\varepsilon$, their difference $a-b$ has an **absolute** error of about $\varepsilon(|a|+|b|)$, and therefore a **relative** error of $\varepsilon\,\dfrac{|a|+|b|}{|a-b|}$. When $a \approx b$, the quotient is gigantic: the relative error explodes.

### 1.5.4 Conditioning: when a problem is "fragile"

Some problems are inherently sensitive: a minuscule change in the data changes the answer a lot. This sensitivity is measured by the **condition number** of a matrix,

$$\kappa(\mathbf{A}) = \frac{\sigma_{\max}}{\sigma_{\min}},$$

the ratio of its largest to its smallest singular value (section 1.1.4). If $\kappa$ is large, the matrix is "almost singular": this is exactly the case of the **multicollinearity** seen in 1.1.

Here is a system $\mathbf{A}\mathbf{x}=\mathbf{b}$ whose two equations are almost identical:

```python
A = np.array([[1.0, 1.0],
              [1.0, 1.0001]])
b = np.array([2.0, 2.0001])
print("solution:", np.linalg.solve(A, b))
print("condition number:", round(np.linalg.cond(A)))
```
<!--output-->
```text
solution: [1. 1.]
condition number: 40002
```

Now nudge the right-hand side slightly (a change of $10^{-4}$):

```python
b2 = np.array([2.0, 2.0002])
print("perturbed solution:", np.linalg.solve(A, b2))
```
<!--output-->
```text
perturbed solution: [0. 2.]
```

A change of $0.0001$ in the data **completely changed the solution**: from $(1, 1)$ to $(0, 2)$. The condition number is around 40,000: we can lose 4 to 5 digits of precision.

> ✅ **Rule of thumb.** With $\kappa \approx 10^k$, you lose about $k$ significant digits out of the 16 available.

Two practical consequences:

1. To solve $\mathbf{A}\mathbf{x}=\mathbf{b}$, use `np.linalg.solve(A, b)`, **not** `np.linalg.inv(A) @ b`: it is faster **and** more accurate.
2. Centering and standardizing the variables (1.3.3) lowers the condition number, which partly explains the gain from 335 to 18 iterations: in our example, $\kappa(\mathbf{X}^\top\mathbf{X})$ drops from $46.1$ to $1.5$.


### 1.5.5 Two classic algorithms

**Newton's method for solving $f(x)=0$.** The idea: replace the curve with its **tangent** (1.2.1) and take the point where the tangent crosses the horizontal axis:

$$x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}.$$

To compute $\sqrt{2}$, we look for the zero of $f(x) = x^2 - 2$, with $f'(x) = 2x$, so $x_{k+1} = x_k - \dfrac{x_k^2 - 2}{2x_k}$. Starting from $x_0 = 1$:

| step | $x$ | error |
|---|---|---|
| 0 | 1.000000000000000 | $4.1\times10^{-1}$ |
| 1 | 1.500000000000000 | $8.6\times10^{-2}$ |
| 2 | 1.416666666666667 | $2.5\times10^{-3}$ |
| 3 | 1.414215686274510 | $2.1\times10^{-6}$ |
| 4 | 1.414213562374690 | $1.6\times10^{-12}$ |
| 5 | 1.414213562373095 | 0 |


The number of correct digits roughly **doubles** at each step (this is called quadratic convergence). Fast square root routines are built on this idea.

**Bisection.** Slower but much more robust: if $f$ is continuous and changes sign between $a$ and $b$, there is a zero between the two. Cut the interval in half, keep the half where the sign changes, and repeat. The error is halved each time.


For $\sqrt{2}$ on the interval $[0, 2]$ with a tolerance of $10^{-10}$, bisection takes 35 steps where Newton takes 5. Newton is fast but can diverge from a bad starting point; bisection is slow but never fails. Libraries offer methods that combine the safety of bisection with faster steps (`scipy.optimize.brentq`).

> ✅ **Key takeaways (numerical analysis).**
>
> - A float has ~16 significant digits; compare with `isclose`, never with `==`.
> - Subtracting two close numbers destroys precision (cancellation): prefer library functions.
> - The condition number $\kappa$ measures how fragile a problem is; you lose about $\log_{10}\kappa$ digits.
> - `solve` rather than `inv`. Centering and standardizing improves conditioning.
> - Newton: fast but temperamental; bisection: slow but safe.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.9.


## 1.6 ➕ Going further: discrete mathematics and graphs

> 🧭 **Optional section.** Everything so far dealt with quantities that vary *continuously* (prices, times, slopes). Here we count and connect: distinct objects, choices, links. These tools are used in probability (chapter 2), algorithms (chapter 4), databases (chapter 5) and recommender systems.

### 1.6.1 Sets: the basic language

A **set** is a collection of distinct objects, in no particular order. The owner offers four products: $P = \{\text{bowl}, \text{rug}, \text{lamp}, \text{tray}\}$. This week's customers bought subsets of $P$.

The operations from the notation sheet (1.4.2) can be done by hand. Take two baskets: $A = \{\text{bowl}, \text{rug}, \text{lamp}\}$ and $B = \{\text{bowl}, \text{tray}\}$. Then

- the **union** $A\cup B = \{\text{bowl}, \text{rug}, \text{lamp}, \text{tray}\}$;
- the **intersection** $A\cap B = \{\text{bowl}\}$;
- the **difference** $A\setminus B = \{\text{rug}, \text{lamp}\}$;
- the **size** $|A| = 3$.


> 💡 **Jaccard similarity.** How do we measure how alike two baskets are? Divide the size of what they have **in common** by the size of what they have **in total**:
>
> $$J(A, B) = \frac{|A\cap B|}{|A\cup B|}.$$
>
> It is 1 if the baskets are identical, 0 if they have nothing in common. It is the set version of the cosine similarity from 1.1.1.


One product in common (the bowl), out of four products in total: $1/4 = 0.25$.

### 1.6.2 Counting: the multiplication principle

> 💡 **Intuition.** If you have 3 sweaters and 4 pairs of pants, you have $3\times 4 = 12$ outfits. When independent choices follow one another, you **multiply** the number of options.

The owner wants to offer a **gift box**: a main product (4 choices), a wrapping (3 choices), a message card (2 choices). The number of different boxes is $4\times3\times2 = 24$.

**Permutations.** In how many ways can we **arrange** $n$ distinct objects in order? $n$ choices for the first place, $n-1$ for the next, and so on:

$$n! = n\times(n-1)\times\dots\times 2\times 1.$$

The 4 products can be lined up in the shop window in $4! = 24$ ways.

**Ordered and unordered selections.** Choosing $k$ objects out of $n$:

- *when order matters* (a podium: 1st, 2nd, 3rd): $\dfrac{n!}{(n-k)!}$;
- *when order does not matter* (a basket of 3 products):

$$\binom{n}{k} = \frac{n!}{k!\,(n-k)!}.$$

> 📐 **Why this formula?** There are $\frac{n!}{(n-k)!}$ ways to choose $k$ objects *in order*. But each group of $k$ objects has been counted $k!$ times (once for each possible order). So we divide by $k!$.


A few values: $\binom{4}{2} = 6$; a podium of 3 out of 10 has $10\cdot9\cdot8 = 720$ possibilities; and $\binom{40}{3} = \dfrac{40\cdot39\cdot38}{3\cdot2\cdot1} = 9{,}880$.

> 🧪 **Beware of the explosion.** If the catalog has 40 products, there are already 9,880 baskets of three products. For baskets of ten products out of 40, we pass 847 million:


This is why recommendation algorithms cannot **enumerate** every case: we will come back to it with complexity (the ➕ section of chapter 4).

**Pascal's triangle and the binomial theorem.** The numbers $\binom{n}{k}$ can be computed with the rule $\binom{n}{k}=\binom{n-1}{k-1}+\binom{n-1}{k}$, and they satisfy $(a+b)^n=\sum_k\binom{n}{k}a^k b^{n-k}$. We will meet them again in chapter 2 in the **binomial distribution**.

### 1.6.3 Graphs: modeling relationships

A **graph** is a set of **vertices** (objects) and **edges** (links between them). Anything that is a "network" is a graph: friends on a social network, roads between cities, products often bought together, web pages connected by links.

Here is the graph of products **bought together** in the shop: two products are linked if at least one customer put them in the same basket. The five products are the bowl, the rug, the lamp, the tray and the cushion; the links are bowl—tray, bowl—rug, rug—lamp, rug—cushion and lamp—cushion. A graph can be stored as an **adjacency list**: for each vertex, the list of its neighbors.

| Vertex | Neighbors | Degree |
|---|---|---|
| bowl | tray, rug | 2 |
| rug | bowl, lamp, cushion | 3 |
| lamp | rug, cushion | 2 |
| tray | bowl | 1 |
| cushion | rug, lamp | 2 |


The **degree** of a vertex is its number of neighbors: the rug (degree 3) is the most "connected" product, and so a good candidate for a cross-promotion.

**The adjacency matrix.** We can store the graph in a matrix $\mathbf{A}$: $A_{ij}=1$ if $i$ and $j$ are linked, 0 otherwise. With the order bowl, rug, lamp, tray, cushion:

$$\mathbf{A} = \begin{pmatrix} 0&1&0&1&0\\ 1&0&1&0&1\\ 0&1&0&0&1\\ 1&0&0&0&0\\ 0&1&1&0&0 \end{pmatrix}.$$

It is **symmetric**: if the bowl is linked to the rug, the rug is linked to the bowl.


> 📐 **A remarkable property: the powers of $\mathbf{A}$ count paths.** The element $(\mathbf{A}^k)_{ij}$ is the **number of paths of length $k$** between $i$ and $j$ (a path may pass through the same vertex more than once).
>
> *Proof for $k=2$.* By definition of the matrix product, $(\mathbf{A}^2)_{ij}=\sum_{m} A_{im}A_{mj}$. The term $A_{im}A_{mj}$ is 1 exactly when $i$—$m$ and $m$—$j$ are both edges, that is, when $m$ is a possible stop on the way. So the sum counts the possible stops, which are the two-step paths. The general case is proved by induction on $k$ with the same argument. $\blacksquare$


Between the bowl and the lamp there is only one two-step path (bowl → rug → lamp). The rug has three paths of length 2 back to itself: that is its degree (go to a neighbor and come back). And the trace of $\mathbf{A}^3$ counts triangles (each triangle is counted 6 times: 3 starting vertices × 2 directions); here we find 1 triangle: rug–lamp–cushion. A triangle in a co-purchase graph points to a trio of products that sell well together.

### 1.6.4 Exploring a graph: breadth-first search

> 💡 **Intuition.** Throw a stone into water: the ripples first reach the direct neighbors, then the neighbors of the neighbors, and so on. **Breadth-first search** (*BFS*) explores a graph in the same way, "circle by circle". It finds the **shortest path** (in number of edges) between two vertices.

The algorithm uses a **queue** (first in, first out):

1. Put the starting vertex in the queue, with distance 0.
2. While the queue is not empty: remove the first vertex; for each of its neighbors not yet seen, record its distance (the vertex's distance + 1) and add it to the end of the queue.


From the tray: the bowl is at distance 1, the rug at 2, the lamp and the cushion at 3. If a customer buys a tray, the shortest "recommendation chain" to a lamp goes through the bowl and then the rug.

> ✅ **Key takeaways (discrete mathematics and graphs).**
>
> - Sets: $\cup$, $\cap$, $\setminus$; Jaccard $=|A\cap B|/|A\cup B|$.
> - Multiplication principle; $n!$ orders; $\binom{n}{k}$ unordered selections; it explodes very quickly.
> - A graph = vertices + edges; store it as an **adjacency list** or an **adjacency matrix**.
> - $(\mathbf{A}^k)_{ij}$ = number of paths of length $k$ from $i$ to $j$.
> - BFS: circle-by-circle exploration, shortest paths on an unweighted graph.

> 📒 **Practice.** Workbook, chapter 1: application 1.11, exercise 1.10.


## Chapter 1 summary

You can now:

- **represent** data as vectors and matrices, measure resemblance (dot product, cosine), solve systems and understand rank;
- **decompose** a matrix (eigenvalues, SVD) to extract its structure, the idea behind PCA;
- **differentiate** and compute a gradient to know how a quantity responds to its parameters;
- **optimize**: write a loss function, minimize it by gradient descent, handle constraints with Lagrange;
- **read** a formula with the help of the notation sheet, and **be wary** of the computer's rounding.

> 📒 **Practice.** Chapter 1 of the *Exercises and Applications Workbook* gathers eleven guided applications and ten solved exercises covering the whole chapter.

Chapter 2 changes the point of view: so far, our numbers were certain. From now on they will be **random**, and we will have to learn to reason under uncertainty.
