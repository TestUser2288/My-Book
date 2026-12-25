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

```python hide
def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

print("cos(Alice, Ben)   =", round(cosine(alice, ben), 4))
print("cos(Alice, Carla) =", round(cosine(alice, carla), 4))
```
<!--output-->
```text
cos(Alice, Ben)   = 1.0
cos(Alice, Carla) = 0.0767
```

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

```python hide
print("distance(Alice, Ben)   =", round(np.linalg.norm(alice - ben), 3))
print("distance(Alice, Carla) =", round(np.linalg.norm(alice - carla), 3))
```
<!--output-->
```text
distance(Alice, Ben)   = 3.162
distance(Alice, Carla) = 5.0
```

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
