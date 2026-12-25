# DATA SCIENCE

## Volume I: Foundations

### Mathematics, probability, statistics, programming, databases and tools

*Series 1: Data Science — from scratch to applications in risk and insurance*

---

# Foreword

## Welcome

This book is the first in a series of five volumes that tell, step by step, how one becomes a data scientist: we start with the simplest things (adding numbers, putting data in a table) and end with the most recent ones (language models, putting models into production, risk modeling in banking and insurance).

This first volume is the **bedrock**. It contains no "trendy" models: no neural networks, no spectacular artificial intelligence. It contains what makes everything else possible:

- the **mathematics** you really need (and only that);
- **probability**, which gives uncertainty a precise language;
- **statistics**, which teaches you to draw honest conclusions from imperfect data;
- **programming**, so that the machine does the calculations for us;
- **databases and SQL**, to fetch information where it lives;
- **working tools** (Git, notebooks, the command line), to work cleanly and reproduce your results.

If you were to remember only one idea from this book, it would be this one:

> **Data science is not magic. It is a craft: simple mathematics, clean code and plenty of common sense, applied with method.**

A craft is learned by repeating the same gestures. That is why this book is full of examples with numbers that you can redo by hand, then redo with the computer.

## Who is this book for?

Anyone who wants to learn the trade from the beginning:

- the student starting a degree in statistics, computer science or engineering;
- the career changer who wants to understand what is under the hood of the tools;
- the analyst who knows pivot tables and wants to move on to modeling;
- the trained engineer who wants a clear reference to refresh the basics.

**Prerequisites**: high school mathematics, curiosity, and a computer. No programming experience is assumed. If some of the basics are rusty, the "Quick refresher" that follows this foreword gets them going again in a few pages.

## How this book is built

Mathematics books often have one of two opposite flaws. Some are **rigorous but cold**: definitions, theorems, proofs, and you wonder what it is all for. Others are **friendly but vague**: you feel you have understood, then find you cannot redo anything on your own.

This volume tries to avoid both by **systematically alternating**:

1. a simple **intuition**, with an image or a story;
2. an **example with numbers**, small enough to be redone by hand;
3. when it is useful, a **rigorous proof**, so that certainty replaces blind trust;
4. a **key takeaway** and the pitfalls to avoid.

Every important idea gets at least one "no way out" example: an example so concrete that you can no longer tell yourself "I didn't get it".

### A book, and its workbook

To keep the reading smooth, **the book contains no exercises, no solutions and no long applications**: it explains, it shows examples, it proves. Everything you need to **practice** lives in a second volume, the **Exercises and Applications Workbook** that goes with this one: solved exercises graded by difficulty, guided applications on realistic data, and the project that closes the volume.

The two work together. At the end of the relevant sections, a line like this one tells you what to do next:

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.4.

The workbook is organized like the book: chapter 3 of the workbook goes with chapter 3 of the book. An effective way to work: **read a section of the book, then do the suggested exercises right away**, with a pencil, before looking at the solutions.

### The callouts

To help you find your way, each type of content has its own symbol:

| Symbol | Role |
|---|---|
| 💡 **Intuition** | The idea in everyday language, without formulas. Read it first. |
| 🧪 **Example** | A concrete calculation, often done by hand. |
| 📐 **Proof** | The rigorous reasoning. You can skip it on a first reading, but it is what makes understanding last. |
| ⚠️ **Pitfall** | A classic mistake that almost everyone makes once. |
| ✅ **Key takeaways** | The summary to keep in mind. |
| 🧭 **Guide** | A reading guide, or the announcement of an optional section. |
| 📒 **Practice** | A pointer to the exercises and applications in the workbook. |
| ➕ **Going further** | An optional section: a deeper look, a tool or a related topic. |

### The "essential / going further" principle

In each chapter, everything that is **not** marked ➕ makes up the **essential path**. It is complete: a reader who follows only this path gets the big picture and the skills needed for the rest of the series.

The sections marked **➕ Going further** are gifts, not obligations: they dig deeper into a point, present one more tool or open a door. Some readers prefer to focus on the big idea; others like to dig. Both ways of reading this book are good ones.

### Three reading paths

| Path | Who it is for | What to read |
|---|---|---|
| **Essential** | You want the big picture, fast | The book without the proofs 📐 or the ➕ sections; the 💡, 🧪, ⚠️ and ✅ are enough |
| **Complete** | You want to understand in depth | The whole essential path, proofs included, and the workbook exercises after each section |
| **Hands-on** | You like to code before you theorize | Chapter 6 (tools), then 4 (programming), then 5 (SQL), with the workbook applications; chapters 1 to 3 afterwards |

> 💡 **Never programmed before?** Don't panic: in the programming chapters, every block of code is followed by **its actual output**, and every block is short. So you can read the book without running anything and still understand what is going on. When you are ready, chapter 4 (section 4.1) teaches you Python from scratch, and the workbook gives you plenty to practice on.

## The common thread: the shop

Learning on abstract data is boring. So throughout this volume, we will work on one and the same story:

> **The owner** runs **a shop** that sells handmade products (pottery, textiles, jewelry, cosmetics) in her store, on her website and on social media. She sells, she delivers, she gets returns. She has questions, and you are going to help her answer them with data.

Here are some of her questions, and the chapter where we will answer them:

| The owner's question | Tool | Chapter |
|---|---|---|
| "Which customers are alike?" | vectors, similarity | 1 |
| "How should I adjust my prices to maximize revenue?" | optimization | 1 |
| "Is this order a fraud?" | Bayes' theorem | 2 |
| "How many orders should I expect at 2 p.m.?" | Poisson distribution | 2 |
| "Is my new carrier really faster?" | hypothesis tests | 3 |
| "What is my average order value, to within ±2 dollars?" | confidence interval | 3 |
| "How do I automate my sales reports?" | Python, pandas | 4 |
| "Who are my ten best customers?" | SQL | 5 |
| "How do I get back last month's version of my analysis?" | Git | 6 |

**An important note:** this shop, its staff, its customers and all its data are **fictional**. The figures are generated by computer, with simple rules that we know, which lets us check that our methods really do recover the truth. Any resemblance to a real business is a coincidence.

## The code in this book

This book is not a programming manual, except in chapters 4, 5 and 6, which teach precisely Python, SQL, Git and the command line. So the rule is simple:

- **code appears only when it helps you understand**: when you are learning to program, when the example *is* a piece of code (an SQL query, a Git command), or when a numerical phenomenon is better shown than described;
- **blocks are short** (rarely more than fifteen lines) and each one is followed by its actual output;
- **the calculations, simulations and charts that illustrate a result** are indeed produced by code, but that code does not clutter the text: the figures quoted are reproducible, and the full versions are in the workbook and in the book's repository.

The examples are written in **Python** (the main language), with some examples in **R** and in **SQL**. Random data are generated with a fixed **seed**: if you run the code again, you will get the same numbers as in the book, apart from very slight variations between library versions. The datasets (a table of orders, then a small SQL database) are provided in the `data/` folder: `orders.csv` and `shop.db`. All amounts are in dollars (\$).

To install what you need, a single set of commands is enough (explained in chapter 6):

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy pandas scipy matplotlib seaborn
```

## The map of the volume

```text
 Chapter 1: Mathematics ──────┐
                              ├──► Chapter 3: Statistics ──► Volume II
 Chapter 2: Probability ──────┘                │
                                               │
 Chapter 4: Programming ──► Chapter 5: SQL ──► Chapter 6: Tools
                                               │
                                               ▼
                              Workbook: the volume project, a complete study of the shop
```

| Chapter | It answers the question… | By the end, you will be able to… |
|---|---|---|
| 1. Mathematics | Which mathematical tools do we need? | work with vectors and matrices, differentiate, minimize a function |
| 2. Probability | How do we talk about uncertainty precisely? | compute probabilities, recognize the common distributions, understand the law of large numbers |
| 3. Statistics | What can we conclude from a sample? | estimate, build a confidence interval, test a hypothesis |
| 4. Programming | How do we get the computer to calculate? | write Python, handle data with pandas, draw charts |
| 5. SQL | How do we query a database? | write queries with joins, aggregations and window functions |
| 6. Tools | How do we work cleanly? | use Git, notebooks, the command line |

## Check yourself: a short starting test

Before you begin, the **workbook** offers a short **starting test** of ten questions, to be done in ten minutes, with a pencil and **without a calculator**: a little arithmetic, probability and differentiation, and one question on programming. The answers, and how to interpret your score, are given there.

> 📒 **Practice.** Workbook, How to use this workbook: starting test.

The reading rule is simple. If you feel comfortable, start with chapter 1. If the test made you hesitate, first read the "Quick refresher" that follows: it is not a matter of talent, only of practice.

Now, to work. The owner is waiting for us, and her shop has just received an order.


# Quick refresher: the basics to have in mind

*A few pages to bring back what you saw in middle school and high school. Nothing here is new, and all of it is used later in the book. If everything looks obvious, go straight to chapter 1.*

## R.1 Fractions and percentages

A **fraction** is a division: $\frac{3}{4}$ means "3 divided by 4", or $0.75$. To add two fractions, put them over the same denominator:

$$\frac{3}{4} + \frac{5}{6} = \frac{3 \times 3}{4 \times 3} + \frac{5 \times 2}{6 \times 2} = \frac{9}{12} + \frac{10}{12} = \frac{19}{12}.$$

A **percentage** is a fraction with denominator 100. "Taking 25% of \$120" means computing $120 \times \frac{25}{100} = 30$ dollars.

> 🧪 **Example (the shop).** An item costs \$240. The owner offers a 15% discount.
>
> - Amount of the discount: $240 \times 0.15 = 36$ dollars.
> - New price: $240 - 36 = 204$ dollars, or directly $240 \times 0.85 = 204$ dollars.
>
> **Tip**: "reducing by 15%" means **multiplying by 0.85**. "Increasing by 19%" (the tax) means multiplying by 1.19.

> ⚠️ **Pitfall.** A 20% increase followed by a 20% decrease does **not** bring you back to the starting price: $100 \to 120 \to 96$. Percentages multiply, they do not add up.


## R.2 Powers and roots

$a^n$ means "multiply $n$ copies of $a$ together": $2^3 = 2 \times 2 \times 2 = 8$. The rules to know:

$$a^m \times a^n = a^{m+n}, \qquad \frac{a^m}{a^n} = a^{m-n}, \qquad (a^m)^n = a^{mn}, \qquad a^0 = 1, \qquad a^{-n} = \frac{1}{a^n}.$$

The **square root** $\sqrt{a}$ is the positive number whose square is $a$: $\sqrt{49} = 7$. We also have $\sqrt{a} = a^{1/2}$.

> 🧪 **Example.** $2^{10} = 1024$; $10^{-2} = 0.01$; $\sqrt{2} \approx 1.414$. And $2^3 \times 2^4 = 2^7 = 128$, which we can check: $8 \times 16 = 128$.

## R.3 Equations and linear functions

Solving a first-degree equation means isolating the unknown by doing the **same operation on both sides**:

$$2x - 7 = 11 \;\Longrightarrow\; 2x = 18 \;\Longrightarrow\; x = 9.$$

A **linear function** is written $y = ax + b$. The number $a$ is the **slope** (how much $y$ increases when $x$ increases by 1), and $b$ is the **intercept** (the value of $y$ when $x = 0$).

> 🧪 **Example.** The shop's shipping fee is a flat \$5 plus \$0.80 per kilogram. If $x$ is the weight in kilograms:
>
> $$\text{fee}(x) = 0.8\,x + 5.$$
>
> For a 6 kg parcel: $0.8 \times 6 + 5 = 9.8$, or \$9.80. The slope (0.8) is the cost of one more kilogram; the intercept (5) is the flat fee.

This idea, "a slope and an intercept", will come back often: it is the basis of linear regression.

## R.4 The $\sum$ symbol (sum)

In statistics, we add things up all the time. To avoid writing $x_1 + x_2 + \dots + x_n$ every time, we use the capital sigma:

$$\sum_{i=1}^{n} x_i = x_1 + x_2 + \dots + x_n.$$

It reads: "the sum, for $i$ going from 1 to $n$, of the $x_i$". It is exactly a `for` loop that adds.

> 🧪 **Example.** The shop's sales over five days (in dollars): $x_1 = 120,\; x_2 = 80,\; x_3 = 200,\; x_4 = 100,\; x_5 = 150$.
>
> $$\sum_{i=1}^{5} x_i = 120 + 80 + 200 + 100 + 150 = 650 \text{ dollars.}$$
>
> The **mean** is $\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i = \frac{650}{5} = 130$ dollars.


Two useful properties (you can check them by writing out the sums):

$$\sum (x_i + y_i) = \sum x_i + \sum y_i, \qquad \sum c\,x_i = c \sum x_i \quad (c \text{ constant}).$$

## R.5 Exponential and logarithm

The **logarithm** answers the question: "*to what power must I raise the base to get this number?*". So $\log_{10}(1000) = 3$, because $10^3 = 1000$.

In data science, we mostly use the **natural logarithm** $\ln$ (base $e \approx 2.718$) and its inverse, the **exponential function** $e^x$. What you need to know:

$$\ln(ab) = \ln a + \ln b, \qquad \ln(a^n) = n \ln a, \qquad \ln(e^x) = x, \qquad e^{a+b} = e^a e^b.$$

> 💡 **Intuition.** The logarithm turns **products into sums**. This is precious: a sum is much easier to handle (and to differentiate) than a product. It is the reason why, later on, we will take the log of products of probabilities to estimate parameters.

> 🧪 **Example.** An investment doubles every 10 years. After 30 years, it has been multiplied by $2^3 = 8$. How many "doublings" does it take to multiply by 1,000? $\log_2(1000) \approx 9.97$, so about 10 doublings.


## R.6 Functions, graphs and equations of lines

A **function** maps each input $x$ to an output $f(x)$. Its **graph** is the curve formed by the points $(x, f(x))$. Some functions we will meet:

| Function | Form | Shape |
|---|---|---|
| linear | $ax + b$ | straight line |
| square | $x^2$ | parabola (a "bowl", with a minimum at 0) |
| exponential | $e^x$ | grows faster and faster |
| logarithm | $\ln x$ | grows more and more slowly |
| square root | $\sqrt{x}$ | grows slowly |

## R.7 A little programming vocabulary

Before reading any code, remember three words:

- a **variable**: a name for a value (`price = 45.0`);
- a **function**: a reusable recipe (`sum([1, 2, 3])` returns 6);
- a **list**: an ordered sequence of values (`[120, 80, 200]`).

The rest will be explained when it appears, and chapter 4 starts again from the very beginning.

## Check yourself

Five short questions, with their answers, are waiting for you in the workbook: if you can answer them, you have everything you need to begin.

> 📒 **Practice.** Workbook, How to use this workbook: quick refresher exercises (0.1 to 0.5).


---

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


---

# Chapter 2: Probability

> "Chance is not disorder:
> it is an order that appears when you look **enough times**."

In chapter 1, all our numbers were known with certainty. Real data never are: tomorrow the owner may sell 12 items, or maybe 25. A customer will click on the ad, or not. A payment will be legitimate or fraudulent. **Probability** is the mathematical language of this uncertainty, and **statistics** (chapter 3) is its mirror image: starting from what we observe, work back to what is going on "behind the scenes".

## The path through this chapter

- **2.1 Probability and Bayes' theorem**: computing chances, and updating your beliefs when you learn something new. This is the heart of reasoning under uncertainty, and it is subtler than it looks.
- **2.2 Random variables and common distributions**: giving chance a "face" with the Bernoulli, binomial, Poisson, uniform, exponential and normal distributions, and knowing which one to choose.
- **2.3 Expected value, variance, covariance**: summing up a distribution in a few numbers, and measuring how two variables move together.
- **2.4 The law of large numbers and the central limit theorem**: the two results that make statistics possible. Why an average over many observations becomes reliable, and why the bell curve is everywhere.
- ➕ **Going further**: measure theory (what "probability" really means) and stochastic processes (chance that evolves over time).

> 💡 **Two ways to look at a probability.**
> - **Frequentist**: $P(\text{heads})=0.5$ means that, over a very large number of tosses, about half come up heads.
> - **Bayesian**: $P(\text{the delivery will arrive tomorrow})=0.8$ expresses a **degree of belief**, even for an event that will happen only once.
>
> The rules of calculation are the same in both cases. We will use both interpretations, depending on the situation.

> 💡 **Seeing is believing: simulation.** Many results in this chapter can be proved. But you can also **see them** by letting the computer "play" thousands of times: the proof helps you *understand why*, the simulation helps you *believe it*. The figures and orders of magnitude in this chapter come from such simulations, drawn with a fixed **seed**: with the same seed, you get exactly the same numbers. The book shows the results; the corresponding code is in the **Exercises and Applications Workbook**, which goes with every chapter.

> 📒 **Practice.** Chapter 2 of the workbook contains six guided applications (classifying reviews with Bayes, seeing the paradoxes by simulation, choosing a sample size, Markov chains, diversification, spending "with zeros") and ten solved exercises. Each section of this chapter ends by telling you which ones go with it.


## 2.1 Probability and Bayes' theorem

This section sets out the vocabulary and the rules of probability, then leads to Bayes' theorem, the tool that lets you **reverse** a condition: going from "if the payment is fraudulent, the alert goes off" to "since the alert went off, is the payment fraudulent?". Each idea is illustrated by a calculation done by hand.

### 2.1.1 The vocabulary: sample space, events, probability

> 💡 **Intuition.** A **random experiment** is a situation whose outcome is uncertain: rolling a die, watching whether a visitor buys, measuring the time until the next order. First we list **everything that can happen**, then we give each possibility a number between 0 and 1 that measures how likely it is.

- The **sample space** $\Omega$ (omega) is the set of all possible outcomes. For a die: $\Omega=\{1,2,3,4,5,6\}$.
- An **event** is a subset of $\Omega$: "rolling an even number" is $A=\{2,4,6\}$.
- The **probability** $P(A)$ is a number between 0 (impossible) and 1 (certain).

When all outcomes are **equally likely** (a fair die), we count:

$$P(A)=\frac{\text{number of favorable outcomes}}{\text{number of possible outcomes}}=\frac{|A|}{|\Omega|}.$$

Section 1.6 on counting is directly useful here: $P(\text{even})=3/6=0.5$.

**The three rules of the game.** All of probability theory follows from three rules (the *Kolmogorov axioms*):

1. $P(A)\ge 0$ for every event $A$.
2. $P(\Omega)=1$: *something* is bound to happen.
3. If $A$ and $B$ are **mutually exclusive** (they never happen together), then $P(A\cup B)=P(A)+P(B)$.

> 📐 **Three immediate consequences.**
>
> - **Complement**: $P(\bar{A})=1-P(A)$. *Proof*: $A$ and $\bar{A}$ are mutually exclusive and their union is $\Omega$, so $P(A)+P(\bar{A})=P(\Omega)=1$. $\blacksquare$
> - **Any union**: $P(A\cup B)=P(A)+P(B)-P(A\cap B)$. *Proof*: when we add $P(A)$ and $P(B)$, we count $A\cap B$ twice, so we remove the extra copy once. (Formally, write $A\cup B$ as the union of the three mutually exclusive pieces $A\setminus B$, $A\cap B$, $B\setminus A$.) $\blacksquare$
> - **Monotonicity**: if $A\subset B$ then $P(A)\le P(B)$.

**An example with numbers.** The owner sends out a promotion. The probability that a customer opens the email is $P(O)=0.4$, the probability that they visit the website is $P(V)=0.3$, and the probability that they do both is $P(O\cap V)=0.2$. What is the probability that they do **at least one** of the two?

$$P(O\cup V)=0.4+0.3-0.2=0.5.$$

Without subtracting 0.2, we would have found 0.7: the people who do both would have been counted twice.

### 2.1.2 Seeing a probability: simulation

A probability is the value that the **frequency** approaches when the experiment is repeated. Let us check this with a die, rolling it 10, 100, 1,000 and 100,000 times and recording the frequency of a "6" (which should be close to $1/6\approx0.1667$):

```python
import numpy as np
rng = np.random.default_rng(1)                    # the seed fixes the sequence of draws
for n in (10, 100, 1_000, 100_000):
    freq = (rng.integers(1, 7, size=n) == 6).mean()    # proportion of 6s among n rolls
    print(f"{n:>7} rolls: frequency of 6 = {freq:.4f}")
```
<!--output-->
```text
     10 rolls: frequency of 6 = 0.2000
    100 rolls: frequency of 6 = 0.1500
   1000 rolls: frequency of 6 = 0.1650
 100000 rolls: frequency of 6 = 0.1665
```

The gap to $1/6$ shrinks as $n$ grows. This phenomenon has a name, the **law of large numbers**; we will prove it in 2.4. Note the programming idiom: a comparison such as `(rolls == 6)` creates an array of true/false values whose **mean** is the proportion of "true", because true counts as 1 and false as 0. It is the standard way to estimate a probability by simulation.

### 2.1.3 Conditional probability: changing the information

> 💡 **Intuition.** Probabilities depend on what you know. The probability that a person picked at random buys is 20%. But if you **know** that they come from social media, the question is no longer the same: you restrict yourself to the population of that channel.

Here are the shop's last 1,000 visits, sorted by arrival channel and by result (purchase or not):

| | Purchase | No purchase | Total |
|---|---:|---:|---:|
| **Social media** | 60 | 340 | 400 |
| **Website (search)** | 70 | 280 | 350 |
| **Shop (walk-in)** | 75 | 175 | 250 |
| **Total** | 205 | 795 | 1,000 |

- $P(\text{purchase})=205/1000=0.205$.
- $P(\text{purchase and social})=60/1000=0.06$.
- Among the 400 visitors from social media, 60 buy: $P(\text{purchase}\mid\text{social})=60/400=0.15$.

This last quantity is written $P(A\mid B)$, "the probability of $A$ **given** $B$". Notice that we can recover it from the overall probabilities:

$$P(A\mid B)=\frac{P(A\cap B)}{P(B)}=\frac{0.06}{0.40}=0.15 .$$

This is the **definition** of conditional probability (valid if $P(B)>0$): we divide by $P(B)$ because we have **shrunk the sample space** to $B$. The two other channels give $70/350=0.20$ (website) and $75/250=0.30$ (shop). So the "Shop" channel converts twice as well as social media. But be careful not to mix up two things:

> ⚠️ **$P(A\mid B)\neq P(B\mid A)$.** Here, $P(\text{purchase}\mid\text{social})=0.15$, but $P(\text{social}\mid\text{purchase})=60/205\approx0.29$. Among buyers, 29% come from social media, whereas among that channel's visitors, only 15% buy. These are two different questions. Confusing them is the most widespread reasoning error, even among professionals (we will see a spectacular case below).

**The product rule.** Rearranging the definition:

$$P(A\cap B)=P(A\mid B)\,P(B).$$

For a visitor to be **both** from social media **and** a buyer, they must first come from that channel (0.40), then buy given that they do (0.15): $0.40\times0.15=0.06$ ✓.

### 2.1.4 Independence

Two events are **independent** if knowing one changes nothing about the probability of the other: $P(A\mid B)=P(A)$, which is equivalent to

$$P(A\cap B)=P(A)\,P(B).$$

In the table, are purchase and channel independent? If they were, we would have $P(\text{purchase}\mid\text{social})=P(\text{purchase})$. But $0.15\neq0.205$: **they are not independent**. The arrival channel *tells you something* about the probability of a purchase, and that is exactly what we look for in data analysis: variables that carry information about others.

> 🧪 **Independent ≠ mutually exclusive.** Two mutually exclusive events ($A\cap B=\emptyset$) with nonzero probabilities are, on the contrary, **strongly dependent**: if $A$ happens, you are *certain* that $B$ does not.

**An example of independent events.** Two coin tosses in a row: $P(\text{heads then heads})=0.5\times0.5=0.25$. More generally, for $n$ independent events, we multiply.

**Example: "at least one".** Each parcel has a 2% chance of being damaged, independently of the others. Out of 30 parcels, what is the probability that **at least one** is damaged? The complement is "none is damaged", with probability $0.98^{30}$. So

$$P(\text{at least one})=1-0.98^{30}\approx0.4545.$$

About 45%: with 30 parcels, having at least one problem is almost *as likely as not*, even though each parcel is 98% safe. Going through the complement is the reflex to have for any "at least one".

### 2.1.5 The law of total probability

> 💡 **Intuition.** To find the probability of an event, you can **split** the population into groups that do not overlap and together cover the whole sample space (a **partition**), compute the probability within each group, then take the average **weighted** by the size of the groups.

If $B_1,\dots,B_k$ form a partition of $\Omega$:

$$P(A)=\sum_{j=1}^{k}P(A\mid B_j)\,P(B_j).$$

> 📐 **Proof.** The events $A\cap B_j$ are pairwise mutually exclusive and their union is $A$. By axiom 3, $P(A)=\sum_j P(A\cap B_j)$. Then apply the product rule to each term: $P(A\cap B_j)=P(A\mid B_j)P(B_j)$. $\blacksquare$

**Example.** Back to the table: $P(\text{purchase})=0.15\times0.40+0.20\times0.35+0.30\times0.25=0.06+0.07+0.075=0.205$. We do recover 205/1000.

### 2.1.6 Bayes' theorem

Here is the most famous result in this chapter. We know $P(A\mid B)$ and we want to **reverse** the condition to get $P(B\mid A)$.

> 📐 **Bayes' theorem.** For $P(A)>0$ and $P(B)>0$,
>
> $$P(B\mid A)=\frac{P(A\mid B)\,P(B)}{P(A)}.$$
>
> *Proof.* The product rule can be written in two ways: $P(A\cap B)=P(A\mid B)P(B)=P(B\mid A)P(A)$. Dividing the second equality by $P(A)$ gives the formula. $\blacksquare$
>
> With the partition $B_1,\dots,B_k$ and the law of total probability in the denominator:
>
> $$P(B_i\mid A)=\frac{P(A\mid B_i)\,P(B_i)}{\sum_j P(A\mid B_j)\,P(B_j)}.$$

The three ingredients have names you will meet throughout data science:

| Term | Name | Meaning |
|---|---|---|
| $P(B)$ | **prior** | what you believed *before* observing |
| $P(A\mid B)$ | **likelihood** | how probable the observation is *if* $B$ is true |
| $P(B\mid A)$ | **posterior** | what you believe *after* observing |

**The founding example: the fraud alert.** The shop receives online payments. Among them, **1%** are fraudulent. The detection system goes off for **95%** of fraudulent payments (this is its *sensitivity*), but also for **5%** of legitimate payments (its *false alarms*). A payment triggers the alert. **What is the probability that it really is fraudulent?**

Think before you read on: many people answer "about 95%". Let us compute.

*The "natural frequencies" method* (the most intuitive one): imagine **10,000 payments**.

- 1% fraud: **100** fraudulent payments. The system catches 95% of them: **95** justified alerts.
- 99% legitimate: **9,900** payments. The system gets 5% of them wrong: **495** false alarms.
- In total: $95+495=590$ alerts, of which only 95 are justified.

$$P(\text{fraud}\mid\text{alert})=\frac{95}{590}\approx0.161.$$

**Just over 16%.** Only about one alert in six is a real fraud. Bayes' theorem gives exactly the same thing:

$$P(F\mid A)=\frac{P(A\mid F)\,P(F)}{P(A\mid F)\,P(F)+P(A\mid\bar{F})\,P(\bar{F})}=\frac{0.95\times0.01}{0.95\times0.01+0.05\times0.99}=\frac{0.0095}{0.0590}\approx0.161.$$

> 💡 **Why is this so counterintuitive?** Because fraud is **rare** (1%). Even a very good detector, faced with the huge mass of honest payments, produces far more false alarms than true ones. This is called the **base rate fallacy**. It explains why a medical test that is "95% reliable" for a rare disease gives mostly false positives, and why rare events (fraud, breakdowns, defects) are so hard to spot.

**Updating as you go.** Suppose the **same payment** is examined by a second, independent system, which also goes off. Yesterday's *posterior* becomes today's *prior*: we redo the same calculation with $0.161$ in place of $0.01$.

$$P(F\mid\text{2 alerts})=\frac{0.95\times0.161}{0.95\times0.161+0.05\times0.839}\approx0.785.$$

In the same way, a third alert brings the probability to about $0.986$. After one alert: 16%. After two: 78.5%. After three: 98.6%. Each new piece of information **shifts** the belief, and that is exactly what a Bayesian model does. This "prior → likelihood → posterior" pattern is the foundation of Bayesian inference.

### 2.1.7 A classifier by hand: the idea behind naive Bayes

The owner receives too many customer reviews to read them one by one. She wants to sort them automatically into "positive" and "negative". Here is a sample of 20 reviews that have already been labeled, noting whether the word **"broken"** appears in them:

| | Positive review | Negative review |
|---|---:|---:|
| Number of reviews | 14 | 6 |
| … of which contain "broken" | 1 | 5 |

A new review contains "broken". Is it positive or negative?

- Priors: $P(\text{pos})=14/20=0.7$ and $P(\text{neg})=0.3$.
- Likelihoods: $P(\text{broken}\mid\text{pos})=1/14$, $P(\text{broken}\mid\text{neg})=5/6$.

$$P(\text{neg}\mid\text{broken})=\frac{\tfrac56\times0.3}{\tfrac56\times0.3+\tfrac1{14}\times0.7}=\frac{0.25}{0.25+0.05}\approx0.833.$$

The review is negative with 83% confidence. The **naive Bayes classifier** extends this idea to dozens of words at once by assuming (naively) that the words are independent of one another *given the class*, which lets us **multiply** their likelihoods. Despite this false assumption, it works surprisingly well on text; we will meet it again in volume II.

### 2.1.8 Three paradoxes to teach you to distrust intuition

**The Monty Hall problem.** On a TV game show there are three doors: behind one, a car; behind the other two, a goat. You choose door 1. The host, who **knows** where the car is, opens a door with a goat behind it (say door 3) and offers you the chance to **switch** to door 2. Should you switch?

Many people think "it's 50/50, so it doesn't matter". Yet a simulation of 100,000 games gives about **1/3** wins when staying and **2/3** when switching. The explanation: your first choice has a 1/3 chance of being right, and the host does not change that. The remaining 2/3 is "concentrated" on the only other closed door. So switching wins exactly when the first choice was *wrong*, which happens 2 times out of 3. (The host brings information *because the door is not opened at random*: the host avoids the car.)

**The birthday paradox.** In a room of 23 people, what is the probability that at least two of them share a birthday? Say a number before reading on. Using the complement (and the multiplication principle from 1.6):

$$P(\text{coincidence})=1-\frac{365}{365}\cdot\frac{364}{365}\cdots\frac{365-n+1}{365}.$$

| People | 10 | 23 | 40 | 70 |
|---|---:|---:|---:|---:|
| $P(\text{at least one coincidence})$ | 0.117 | 0.507 | 0.891 | 0.999 |

With only **23** people, the probability passes **50%**; at 70, it is almost certain. It is counterintuitive because we think about *our own* birthday, when what counts is the $\binom{23}{2}=253$ **pairs**. For data science, this is the key to understanding **collisions** (two customers with the same hashed ID, two duplicate records): they happen much sooner than you would imagine.

**Simpson's paradox.** A trend seen in several groups can **reverse** when the groups are merged. Example: the owner tests two versions of a checkout page, A and B, with customers on mobile and on desktop.

| | Mobile | Desktop | Total |
|---|---:|---:|---:|
| **Page A** | 20 / 100 = 20% | 210 / 700 = 30% | 230 / 800 = 28.75% |
| **Page B** | 150 / 700 = 21.4% | 40 / 100 = 40% | 190 / 800 = 23.75% |

B is better on mobile (21.4% versus 20%) **and** on desktop (40% versus 30%), and yet A is better overall (28.75% versus 23.75%).

The explanation is that page A was shown mostly to desktop customers (who buy a lot, whatever the page), while B was shown mostly to mobile customers (who buy less). The total mixes the effect of the page with the effect of the device. The lesson is crucial: **an overall average can hide a variable that explains everything**. Before drawing a conclusion, always ask: "which hidden subgroups are being mixed here?". We will dig deeper into this idea of *confounding* in volume II (chapter 7, optional, on causal inference).

> ✅ **Key takeaways (probability and Bayes).**
>
> - A probability is a number between 0 and 1 that obeys 3 axioms; from them we get $P(\bar A)=1-P(A)$ and $P(A\cup B)=P(A)+P(B)-P(A\cap B)$.
> - For an "at least one", go through the **complement**.
> - $P(A\mid B)=P(A\cap B)/P(B)$; product rule $P(A\cap B)=P(A\mid B)P(B)$; independence $\iff P(A\cap B)=P(A)P(B)$.
> - **Total probability**: $P(A)=\sum_j P(A\mid B_j)P(B_j)$.
> - **Bayes**: $P(B\mid A)=\dfrac{P(A\mid B)P(B)}{P(A)}$; *posterior* ∝ *likelihood* × *prior*.
> - $P(A\mid B)\neq P(B\mid A)$, and beware of the **base rate fallacy** and **Simpson's paradox**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 and 2.2 (paradoxes by simulation), exercises 2.1 to 2.3.


## 2.2 Random variables and common distributions

Data are **numbers** (an amount, a number of orders, a waiting time), not events. This section introduces the idea of a random variable, then reviews the six distributions that cover most practical situations, each with a question to ask yourself so that you can recognize it.

### 2.2.1 What is a random variable?

> 💡 **Intuition.** So far we have talked about **events** ("the customer buys"). But data are **numbers**: the amount of a basket, the number of orders, the waiting time. A **random variable** (r.v.) is simply **a number whose value depends on chance**. We write it with a capital letter, $X$, and its possible values with lowercase letters, $x$.

Examples in the shop:

- $X$ = number of orders received between 2 p.m. and 3 p.m. (0, 1, 2, 3, …);
- $Y$ = amount in dollars of the next basket (any positive number);
- $B$ = 1 if the next visitor buys, 0 otherwise.

There are two families:

| | **Discrete** variable | **Continuous** variable |
|---|---|---|
| Values | a countable list: 0, 1, 2, … | a whole interval of real numbers |
| Example | number of orders | waiting time, exact amount |
| Description | **probability mass function** $P(X=k)$ | **density** $f(x)$ |
| Probability of an interval | sum of the $P(X=k)$ | **area** under the density (the integral from chapter 1) |

> ⚠️ **A pitfall to know right away.** For a continuous variable, the probability of an **exact** value is **zero**: $P(X=2.5\text{ min})=0$. Have you ever measured a waiting time of *exactly* 2.500000… minutes? Only **intervals** have a probability: $P(2\le X\le3)$. So the density $f(x)$ is *not* a probability: it is a probability *per unit of length* (just as population density is measured in people per km²).

**The cumulative distribution function.** For both families, we can define

$$F(x)=P(X\le x),$$

the probability of staying **at or below** the threshold $x$. It increases from 0 to 1. It is useful for everything: $P(a<X\le b)=F(b)-F(a)$, and the **probability of exceeding** a threshold is $P(X>x)=1-F(x)$. For a continuous variable, $F(x)=\int_{-\infty}^x f(t)\,dt$, and conversely $f=F'$: this is the fundamental theorem from 1.2.3.

To do these calculations without effort, we use the **SciPy** library (`scipy.stats`), which offers the same methods for every distribution:

| Method | Role |
|---|---|
| `.pmf(k)` / `.pdf(x)` | mass (discrete) or density (continuous) |
| `.cdf(x)` | cumulative distribution function $F(x)=P(X\le x)$ |
| `.sf(x)` | "survival" $P(X>x)=1-F(x)$ (more accurate than `1 - cdf`) |
| `.ppf(q)` | **quantile**: the value $x$ such that $F(x)=q$ (inverse of `cdf`) |
| `.rvs(size, random_state)` | **simulate** draws |
| `.mean()`, `.var()`, `.std()` | expected value, variance, standard deviation (section 2.3) |

### 2.2.2 The Bernoulli distribution: yes or no

This is the simplest one: an experiment with **two outcomes**, "success" (1) with probability $p$, "failure" (0) with probability $1-p$.

$$P(B=1)=p,\qquad P(B=0)=1-p.$$

A visitor from social media who buys with probability $p=0.15$ is a Bernoulli(0.15). We write $B\sim\text{Bern}(p)$ (the symbol $\sim$ reads "follows the distribution"). It is the building block of every "yes/no" prediction (click, purchase, fraud, churn).

**Example.** One visitor in five buys: $p=0.2$. Then $P(B=1)=0.2$ and $P(B=0)=0.8$. Notice two properties that will be useful in 2.3: since $B$ only takes the values 0 and 1, we have $B^2=B$, and the mean of $B$ over a large number of visitors is simply the **proportion of buyers**, that is, $p$. This is why a probability can also be read as an observed rate (a conversion rate, for example), and why the shop's decisions rest largely on estimating a single number, $p$.

### 2.2.3 The binomial distribution: counting successes

> 💡 **Intuition.** You repeat the same Bernoulli experiment **$n$ times**, **independently**; the binomial distribution describes the **number of successes**.

The owner receives 20 visitors from an ad; each one buys with probability $p=0.2$, independently of the others. Let $X$ be the number of buyers. What is the probability of getting **exactly 4 buyers**?

> 📐 **Building the formula.** Take one specific configuration, for example: the first 4 visitors buy, the next 16 do not. By independence, its probability is $p^4(1-p)^{16}$. But there are other configurations with 4 buyers: we choose **which** of the 20 visitors buy, which gives $\binom{20}{4}$ ways (section 1.6). Each has **the same** probability $p^4(1-p)^{16}$, and the configurations are mutually exclusive, so we add.
>
> $$P(X=k)=\binom{n}{k}\,p^k\,(1-p)^{n-k},\qquad k=0,1,\dots,n.$$

For $k=4$: $\binom{20}{4}=4845$, so $P(X=4)=4845\times0.2^4\times0.8^{16}\approx0.218$. With SciPy, the same distribution takes one line, and each method in the table answers a question:

```python
from scipy import stats
X = stats.binom(20, 0.2)          # number of buyers among 20 visitors
print("P(X = 4)  =", round(X.pmf(4), 4))
print("P(X >= 6) =", round(X.sf(5), 4))    # sf(5) = P(X > 5)
print("P(X <= 2) =", round(X.cdf(2), 4))
```
<!--output-->
```text
P(X = 4)  = 0.2182
P(X >= 6) = 0.1958
P(X <= 2) = 0.2061
```

Four buyers is the most frequent result (21.8%), which makes sense because $20\times0.2=4$. But **six buyers or more** happens with a probability of almost 20%: an "exceptional" day is not that exceptional. Here is the full shape:

![Binomial and Poisson distributions: the probability of each value.](figures/ch02-discrete-distributions.png)

If we simulate 100,000 days of 20 visitors, the observed frequencies land within a few thousandths of these theoretical values (21.95% of days with exactly 4 buyers, 19.56% with 6 or more).

### 2.2.4 The Poisson distribution: counting rare events

> 💡 **Intuition.** We count **events that occur at random in time or space**: calls to a switchboard, orders per hour, typos per page, breakdowns per month. All we know is the **average rate** $\lambda$ ("3 orders per hour on average").

$$P(X=k)=e^{-\lambda}\frac{\lambda^k}{k!},\qquad k=0,1,2,\dots$$

If the owner receives on average **3 orders per hour**, the probability of **receiving no** order during one hour is $e^{-3}\approx0.0498$, or 5%: about one hour in twenty is completely empty. The probability of receiving **exactly 3** is $e^{-3}\cdot3^3/3!\approx0.224$, and that of receiving **six or more** is about 8.4%: useful for deciding how many people should be packing.

> 📐 **Where the formula comes from: Poisson as a limit of the binomial.** Cut the hour into $n$ very small intervals (say $n=3600$ seconds). In each one, an order arrives with a tiny probability $p=\lambda/n$ (so that the mean $np$ stays equal to $\lambda$). The number of orders is then binomial$(n,\lambda/n)$ and
>
> $$P(X=k)=\binom nk\Bigl(\frac\lambda n\Bigr)^k\Bigl(1-\frac\lambda n\Bigr)^{n-k}
> =\frac{\lambda^k}{k!}\cdot\frac{n(n-1)\cdots(n-k+1)}{n^k}\cdot\Bigl(1-\frac\lambda n\Bigr)^{n}\Bigl(1-\frac\lambda n\Bigr)^{-k}.$$
>
> As $n\to\infty$: the fraction $\frac{n(n-1)\cdots(n-k+1)}{n^k}\to1$ (there are $k$ factors, each tending to 1); $(1-\lambda/n)^n\to e^{-\lambda}$ (the definition of the exponential); $(1-\lambda/n)^{-k}\to1$. What remains is $e^{-\lambda}\lambda^k/k!$. $\blacksquare$

A numerical check confirms that the convergence is fast: for $n=1000$ and $p=0.003$, the binomial and the Poisson distribution with parameter $\lambda=3$ are almost indistinguishable.

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Binomial$(1000,\,0.003)$ | 0.04956 | 0.14914 | 0.22415 | 0.22438 | 0.16828 | 0.10087 |
| Poisson$(3)$ | 0.04979 | 0.14936 | 0.22404 | 0.22404 | 0.16803 | 0.10082 |

**Rule of thumb**: when $n$ is large and $p$ small, you can replace Binomial$(n,p)$ with Poisson$(np)$.

### 2.2.5 Continuous variables: the density

For a continuous variable, the distribution is given by a **density** $f$: a nonnegative function whose total area is 1, with

$$P(a\le X\le b)=\int_a^b f(x)\,dx.$$

This is where the integral from chapter 1 comes into its own: a probability is an **area**. Three essential continuous distributions:

![Three continuous distributions: uniform, exponential, normal.](figures/ch02-continuous-distributions.png)

#### The uniform distribution: "no preference"

$X\sim\mathcal{U}(a,b)$: all values in $[a,b]$ are equally likely, with density $\frac1{b-a}$. A customer calls at a time uniformly spread between 0 and 10 minutes past the hour: $P(X\le3)=3/10$. The computer's random generator produces $\mathcal{U}(0,1)$ values; all the other distributions are made from them.

#### The exponential distribution: the waiting time

$X\sim\text{Exp}(\lambda)$ with density $f(x)=\lambda e^{-\lambda x}$ for $x\ge0$. It is the **waiting time** between two events of a Poisson process (we met it in 1.2.3). Its cumulative distribution function is $F(x)=1-e^{-\lambda x}$, so

$$P(X>x)=e^{-\lambda x}.$$

If customers arrive at a rate of $\lambda=0.5$ per minute (one every 2 minutes on average), the probability of waiting **more than 3 minutes** for the next customer is $e^{-0.5\times3}=e^{-1.5}\approx0.223$. The **median** waiting time is $\ln2/\lambda\approx1.39$ min: lower than the mean (2 min), because the exponential distribution is **skewed**, with a few very long waits that pull the mean upward. Nine waits out of ten last less than $\ln10/\lambda\approx4.61$ min.

> 📐 **The memoryless property.** If you have already waited 2 minutes without seeing a customer, the probability of waiting another 3 minutes is **the same** as if you had just arrived. Proof:
>
> $$P(X>s+t\mid X>s)=\frac{P(X>s+t)}{P(X>s)}=\frac{e^{-\lambda(s+t)}}{e^{-\lambda s}}=e^{-\lambda t}=P(X>t).\ \blacksquare$$
>
> The first equality is the definition of conditional probability (because $\{X>s+t\}\subset\{X>s\}$). The process "does not remember" what happened: there is no "delay" to make up. (Counterintuitive for a bus that is supposed to come every 10 minutes, but exact for truly random arrivals.)

#### The normal distribution: the bell curve

$X\sim\mathcal{N}(\mu,\sigma^2)$, with density

$$f(x)=\frac1{\sigma\sqrt{2\pi}}\exp\Bigl(-\frac{(x-\mu)^2}{2\sigma^2}\Bigr).$$

Two parameters: $\mu$ **centers** the bell, $\sigma$ (the standard deviation) measures its **spread**. You meet it everywhere: heights, measurement errors, sample means (we will see why in 2.4).

The shop's daily sales roughly follow $\mathcal{N}(\mu=120,\ \sigma=15)$. There is no closed formula for the cumulative distribution function: we use the computer (`stats.norm(120, 15).sf(150)`, for example). It gives $P(X>150)\approx0.0228$ (about two days in a hundred), $P(105<X<135)\approx0.683$, and 95% of days stay below 144.7 sales.

![Daily sales follow N(120, 15²). A day with more than 150 sales happens about 2 times in 100.](figures/ch02-normal-areas.png)

**Standardizing: the $z$-score.** How do we compare values from different distributions? We measure **how many standard deviations** away from the center we are:

$$z=\frac{x-\mu}{\sigma}.$$

If $X\sim\mathcal{N}(\mu,\sigma^2)$, then $Z=(X-\mu)/\sigma\sim\mathcal{N}(0,1)$, the **standard normal distribution**. A day with 150 sales corresponds to $z=(150-120)/15=2$: two standard deviations above the mean. All normal probabilities come down to those of $\mathcal{N}(0,1)$, for which three landmarks are worth remembering:

| Interval | Probability |
|---|---|
| $\mu\pm1\sigma$ | about **68%** (0.6827) |
| $\mu\pm2\sigma$ | about **95%** (0.9545) |
| $\mu\pm3\sigma$ | about **99.7%** (0.9973) |

The quantile that leaves 2.5% of probability on each side is **1.96**: this number will keep appearing in the confidence intervals of chapter 3.

> 🧪 **A quick "is this normal?" test.** A day with 190 sales ($z=4.67$) would be extraordinarily rare if the distribution really were normal (about 1 chance in 650,000 of being that high). If it happens, the distribution is probably the wrong one, or something special took place (a promotion, a holiday). Spotting values with a very large $|z|$ is the basic method of anomaly detection.

### 2.2.6 Which distribution should you choose?

| Situation | Distribution | Parameters |
|---|---|---|
| a yes/no | Bernoulli | $p$ |
| number of successes in $n$ independent trials | Binomial | $n,\ p$ |
| number of events in an interval, rate $\lambda$ | Poisson | $\lambda$ |
| waiting time between two events | Exponential | $\lambda$ |
| no preference over an interval | Uniform | $a,\ b$ |
| sum of many small effects, measurements | Normal | $\mu,\ \sigma$ |

> ✅ **Key takeaways (random variables and distributions).**
>
> - A random variable is a number that comes from chance. Discrete: we describe $P(X=k)$. Continuous: we describe a density, and probabilities are **areas**.
> - The cumulative distribution function is $F(x)=P(X\le x)$; with `scipy.stats`: `pmf/pdf`, `cdf`, `sf`, `ppf`, `rvs`.
> - Bernoulli (yes/no), binomial (counting successes, $\binom nk p^k(1-p)^{n-k}$), Poisson (rare events, $e^{-\lambda}\lambda^k/k!$).
> - Exponential: waiting time, memoryless. Normal: bell curve, $z$-score, 68-95-99.7 rule.
> - Simulate to check your formulas (see the workbook).

> 📒 **Practice.** Workbook, chapter 2: exercises 2.4 to 2.6.


## 2.3 Expected value, variance, covariance

A complete distribution (a curve, a table) is rich but cumbersome. In practice, we sum it up in **a few numbers**: where is its center? How far does it spread? How do two variables move together? This section defines these three summaries, proves their properties and applies them to decisions with real figures.

### 2.3.1 The expected value: the "long-run" average

> 💡 **Intuition.** The **expected value** $E[X]$ is the average value $X$ would take if the experiment were repeated a very large number of times. It is a **weighted average**: each value counts in proportion to its probability.

For a discrete variable and for a continuous variable (with density $f$):

$$E[X]=\sum_k k\,P(X=k)\qquad\text{and}\qquad E[X]=\int_{-\infty}^{+\infty}x\,f(x)\,dx.$$

**Example 1: the die.** $E[X]=1\cdot\tfrac16+2\cdot\tfrac16+\dots+6\cdot\tfrac16=\tfrac{21}6=3.5$. Notice that the expected value is **not** a possible value: you will never roll a 3.5. It is a center of gravity, not a result.

**Example 2: a decision.** The owner is wondering whether to launch a new lamp. She considers three scenarios for the profit of the first quarter:

| Scenario | Probability | Profit (\$) |
|---|---:|---:|
| Big success | 0.3 | +5,000 |
| Moderate success | 0.5 | +1,000 |
| Failure | 0.2 | −3,000 |

$$E[X]=0.3\times5000+0.5\times1000+0.2\times(-3000)=1500+500-600=1400.$$

The launch earns **on average** \$1,400. A safe alternative would earn \$1,200. Should she launch? The expected value alone says yes, but it says nothing about the **risk**: there is a 20% chance of losing money. That is exactly the role of the variance, below.

#### Properties of the expected value

> 📐 **Linearity.** For any variables $X$, $Y$ and constants $a$, $b$:
>
> $$E[aX+b]=aE[X]+b,\qquad E[X+Y]=E[X]+E[Y].$$
>
> *Proof of the first (discrete case).* $E[aX+b]=\sum_k(ak+b)P(X=k)=a\sum_k kP(X=k)+b\sum_kP(X=k)=aE[X]+b\cdot1$. $\blacksquare$
>
> The second is proved in the same way with a double sum. It is **always true, even if $X$ and $Y$ are dependent**: that is what makes it so powerful.

**Example of use.** If daily sales have an expected value of 120 items at \$25 each, the revenue $25X$ has expected value $25\times120=3{,}000$ dollars: we simply multiply.

**An elegant application: the expected value of a binomial.** A binomial $X\sim\text{Bin}(n,p)$ is the sum of $n$ Bernoulli variables: $X=B_1+\dots+B_n$, with $E[B_i]=1\cdot p+0\cdot(1-p)=p$. By linearity,

$$E[X]=E[B_1]+\dots+E[B_n]=np.$$

Without a single calculation involving $\binom nk$! For our 20 visitors at 20%: $E[X]=4$, as we had guessed.

| Distribution | Expected value |
|---|---|
| Bernoulli$(p)$ | $p$ |
| Binomial$(n,p)$ | $np$ |
| Poisson$(\lambda)$ | $\lambda$ |
| Exponential$(\lambda)$ | $1/\lambda$ |
| Uniform$(a,b)$ | $(a+b)/2$ |
| Normal$(\mu,\sigma^2)$ | $\mu$ |

> ⚠️ **Careful: $E[XY]\neq E[X]E[Y]$ in general**, and $E[f(X)]\neq f(E[X])$ in general. Example: for the die, $E[X^2]=\tfrac{91}6\approx15.17$, whereas $(E[X])^2=12.25$. The gap between these two numbers is precisely the **variance**.

### 2.3.2 The variance: measuring spread

Two shopkeepers each make an average profit of \$1,000 a month. For one, it is always between 950 and 1,050. For the other, it swings from −2,000 to +4,000. Same expected value, very different risks. The **variance** measures the typical distance from the center:

$$\operatorname{Var}(X)=E\bigl[(X-\mu)^2\bigr],\qquad \mu=E[X].$$

We take the **square** of the deviation so that positive and negative deviations do not cancel out. The **standard deviation** $\sigma=\sqrt{\operatorname{Var}(X)}$ brings the result back to the original unit (dollars, not dollars²).

> 📐 **Computing formula ("mean of the squares minus square of the mean").**
>
> $$\operatorname{Var}(X)=E[X^2]-\bigl(E[X]\bigr)^2.$$
>
> *Proof.* Expand the square: $(X-\mu)^2=X^2-2\mu X+\mu^2$. By linearity, $E[(X-\mu)^2]=E[X^2]-2\mu E[X]+\mu^2=E[X^2]-2\mu^2+\mu^2=E[X^2]-\mu^2$. $\blacksquare$

*(Reminder from the ➕ section on numerical analysis: this formula is perfect on paper, but dangerous on a computer if $\mu$ is large compared with $\sigma$.)*

**Back to the lamp.** Let us compute $E[X^2]$, then the variance:

$$E[X^2]=0.3\times5000^2+0.5\times1000^2+0.2\times3000^2=7.5\cdot10^6+0.5\cdot10^6+1.8\cdot10^6=9.8\cdot10^6,$$

$$\operatorname{Var}(X)=9.8\cdot10^6-1400^2=9.8\cdot10^6-1.96\cdot10^6=7.84\cdot10^6,\qquad\sigma=2800\ \text{dollars}.$$

The standard deviation (\$2,800) is **twice as large** as the expected value (\$1,400): this option is very risky. Compared with the safe option at \$1,200, the average gain is only \$200 higher while the risk is considerable. Many people (and many shop owners) would prefer the safe option. There is no mathematically "right" answer: the variance **quantifies** the risk so that the decision is an informed one.

#### Properties of the variance

> 📐 **Effect of a change of scale.** $\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.
>
> *Proof.* $E[aX+b]=a\mu+b$, so $(aX+b)-E[aX+b]=a(X-\mu)$ and $\operatorname{Var}(aX+b)=E[a^2(X-\mu)^2]=a^2\operatorname{Var}(X)$. $\blacksquare$
>
> Consequences: adding a constant ($+b$) does not change the spread; multiplying by $a$ multiplies the standard deviation by $|a|$. Converting dollars into another currency multiplies the standard deviation by the exchange rate, and that is all.

> 📐 **Sum of independent variables.** If $X$ and $Y$ are **independent**, $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)$. (We prove the general case in 2.3.3.)

**Variance of a binomial.** For a Bernoulli $B_i$: $E[B_i^2]=p$ (because $B_i^2=B_i$), so $\operatorname{Var}(B_i)=p-p^2=p(1-p)$. For $X=\sum B_i$ with independent $B_i$: $\operatorname{Var}(X)=np(1-p)$.

| Distribution | Variance |
|---|---|
| Bernoulli$(p)$ | $p(1-p)$ |
| Binomial$(n,p)$ | $np(1-p)$ |
| Poisson$(\lambda)$ | $\lambda$ (variance = expected value!) |
| Exponential$(\lambda)$ | $1/\lambda^2$ |
| Uniform$(a,b)$ | $(b-a)^2/12$ |
| Normal$(\mu,\sigma^2)$ | $\sigma^2$ |

A simulation of 200,000 draws from four of these distributions (binomial, Poisson, exponential and normal) recovers the values in these two tables to within 1% (for example, 4.004 for the expected value of a binomial$(20,\,0.2)$ against 4 in theory, and 3.209 for its variance against 3.2).

The **Poisson distribution** has the special property that its variance equals its expected value. If the owner's orders vary *much more* than their mean (this is called **overdispersion**), it is a sign that the Poisson model is too simple.

### 2.3.3 Covariance and correlation: moving together

> 💡 **Intuition.** On days when the owner spends more on advertising, does she sell more? We want to measure whether two variables **vary in the same direction**. Each day, we look at whether $X$ is above its mean and whether $Y$ is too: if the two deviations have **the same sign** most of the time, the covariance is positive.

$$\operatorname{Cov}(X,Y)=E\bigl[(X-\mu_X)(Y-\mu_Y)\bigr]=E[XY]-E[X]E[Y].$$

**Worked by hand.** Four weeks: advertising spend $x=(10,20,30,40)$ in dollars and sales $y=(12,18,26,32)$.

- Means: $\bar x=25$, $\bar y=22$.
- Deviations from the mean: $x-\bar x=(-15,-5,5,15)$ and $y-\bar y=(-10,-4,4,10)$.
- Products: $(150,\ 20,\ 20,\ 150)$, which add up to 340, so the covariance is $340/4=85$.

A programming pitfall lurks here: libraries do not all divide by the same number.

```python
import numpy as np
x = np.array([10, 20, 30, 40.0]); y = np.array([12, 18, 26, 32.0])
print("by hand (÷ n)   :", ((x - x.mean()) * (y - y.mean())).mean())
print("np.cov  (÷ n-1) :", np.cov(x, y)[0, 1].round(2))
```
<!--output-->
```text
by hand (÷ n)   : 85.0
np.cov  (÷ n-1) : 113.33
```

> ⚠️ **$n$ or $n-1$?** `np.cov` divides by $n-1$ (unbiased estimator, section 3.2) and gives 113.33; the formula for the **distribution** divides by $n$. For large samples the difference disappears; here, with $n=4$, it is visible. We will come back to this.

**The problem: covariance depends on the units.** If we measure the spending in cents, the covariance is multiplied by 100 even though the relationship has not changed! We **normalize** by dividing by the standard deviations, which gives Pearson's **correlation**:

$$\rho_{XY}=\frac{\operatorname{Cov}(X,Y)}{\sigma_X\,\sigma_Y}\in[-1,\ 1].$$

> 📐 **Why $\rho$ is always between −1 and 1.** This is exactly the Cauchy-Schwarz inequality from chapter 1! Put the deviations from the mean $(x_i-\bar x)$ in a vector $\mathbf{u}$ and $(y_i-\bar y)$ in $\mathbf{v}$. Then $\operatorname{Cov}\propto\mathbf{u}\cdot\mathbf{v}$, $\sigma_X\propto\lVert\mathbf{u}\rVert$, $\sigma_Y\propto\lVert\mathbf{v}\rVert$ (the factors of $1/n$ cancel out in the ratio), and
>
> $$\rho=\frac{\mathbf{u}\cdot\mathbf{v}}{\lVert\mathbf{u}\rVert\,\lVert\mathbf{v}\rVert}=\cos\theta\in[-1,1].$$
>
> **Correlation is the cosine of the angle between the two vectors of deviations.** $\rho=1$: same direction; $\rho=-1$: opposite directions; $\rho=0$: perpendicular (orthogonal) vectors. $\blacksquare$

Here, $\rho=\dfrac{85}{\sqrt{125\times58}}\approx0.998$, an almost perfectly linear relationship.

![Four scatter plots and their correlations. The last one shows that zero correlation does not imply independence.](figures/ch02-correlations.png)

> ⚠️ **Three essential warnings.**
>
> 1. **Correlation is not causation.** Ice cream sales and sunburns are correlated; neither causes the other: the heat explains both. (Volume II has an optional chapter on this, causal inference.)
> 2. **Independent ⇒ uncorrelated, but not the other way around.** The last scatter plot in the figure is a parabola: $Y$ is a **function** of $X$ (give or take a little noise), so it is strongly dependent, and yet $\rho\approx0$. This happens because $\rho$ only detects **linear** relationships.
> 3. **Always look at the scatter plot.** A single number can hide a very different structure (we will show it with the "quartet" in section 3.1).

> 📐 **Variance of a sum (general case).** $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)+2\operatorname{Cov}(X,Y)$.
>
> *Proof.* Let $\tilde X=X-\mu_X$ and $\tilde Y=Y-\mu_Y$. Then $\operatorname{Var}(X+Y)=E[(\tilde X+\tilde Y)^2]=E[\tilde X^2]+2E[\tilde X\tilde Y]+E[\tilde Y^2]$, which is indeed $\operatorname{Var}X+2\operatorname{Cov}(X,Y)+\operatorname{Var}Y$. $\blacksquare$
>
> If $X$ and $Y$ are independent, $\operatorname{Cov}=0$ and we recover the additivity of variances.

**Example: diversification.** The daily sales of two products, $X$ and $Y$, each have a mean of 50 and a standard deviation of 10. How variable are the **total** sales $X+Y$?

- If the two products are **positively correlated** ($\rho=+0.5$): $\operatorname{Var}=100+100+2\times0.5\times100=300$, so $\sigma\approx17.3$.
- If the two products are **negatively correlated** ($\rho=-0.5$: when one sells badly, the other sells well): $\operatorname{Var}=100+100-100=100$, so $\sigma=10$.

Same means, same individual standard deviations, but a total that is **much less variable** (a standard deviation of 10 instead of 17) when the products offset each other. This is the principle of **diversification**: we combine products (or investments) whose ups and downs do not coincide, to stabilize the whole. A simulation of 100,000 days confirms these two values (17.29 and 9.97).

#### The covariance matrix

With several variables, we put all the variances and covariances in a **covariance matrix** $\boldsymbol\Sigma$: variances on the diagonal, covariances elsewhere. It is **symmetric** and its eigenvalues are **never negative**; it is the matrix whose eigenvectors we computed in 1.1.3 (a preview of PCA).

The **correlation** matrix is its "normalized" version: 1s on the diagonal and everything between −1 and 1. Take three variables measured over 365 days: temperature, number of visits and sales. We get correlations of 0.76 between temperature and visits, 0.84 between visits and sales, and 0.67 between temperature and sales. The temperature-sales correlation, a little weaker, is an **indirect** effect: temperature acts on visits, which act on sales.

> ✅ **Key takeaways (expected value, variance, covariance).**
>
> - $E[X]$ = weighted long-run average; **linear**: $E[aX+b]=aE[X]+b$, and $E[X+Y]=E[X]+E[Y]$ always.
> - $\operatorname{Var}(X)=E[(X-\mu)^2]=E[X^2]-\mu^2$; $\sigma=\sqrt{\operatorname{Var}}$; $\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.
> - $\operatorname{Var}(X+Y)=\operatorname{Var}X+\operatorname{Var}Y+2\operatorname{Cov}(X,Y)$: the covariance measures how the variables combine.
> - $\rho=\operatorname{Cov}/(\sigma_X\sigma_Y)$ is a **cosine**: between −1 and 1, with no unit. It measures only the **linear** link, and never proves causation.
> - The covariance matrix holds all the covariances; it is the central object of PCA.

> 📒 **Practice.** Workbook, chapter 2: application 2.5 (diversification and covariance matrix), exercises 2.7 and 2.8.


## 2.4 The law of large numbers and the central limit theorem

These two results are the **reason statistics exists**. The first says: *with enough data, the observed mean gets close to the true value.* The second says: *and the error that remains almost always follows the same bell curve.* Together, they let us turn a sample into a numerical conclusion with a margin of error.

### 2.4.1 The sample mean is itself a random variable

Let us observe $n$ customers and write $X_1,\dots,X_n$ for the amounts of their baskets. These variables are **independent and identically distributed** (we write **i.i.d.**): independent of one another, and drawn from the same distribution, with expected value $\mu$ and variance $\sigma^2$. Their **sample mean** is

$$\bar X_n=\frac{X_1+\dots+X_n}{n}.$$

A crucial point that many beginners miss: **$\bar X_n$ is itself random**. If we take another sample of $n$ customers, we get another mean. What is its distribution? From the properties in section 2.3:

$$E[\bar X_n]=\frac1n\sum E[X_i]=\mu,\qquad \operatorname{Var}(\bar X_n)=\frac1{n^2}\sum\operatorname{Var}(X_i)=\frac{n\sigma^2}{n^2}=\frac{\sigma^2}{n}.$$

- The sample mean is **centered on the true mean** $\mu$ (we say it is **unbiased**).
- Its spread is $\sigma/\sqrt n$, called the **standard error**. It **decreases** as $n$ increases, but only like $1/\sqrt n$: to divide the error by 2, you need **4 times** more data; to divide it by 10, you need 100 times more.

> 💡 **Why is the variance divided by $n$?** When we average, one customer's positive deviations partly offset another's negative deviations. The randomness gets "diluted": it is the same phenomenon as the diversification seen in 2.3.3.

### 2.4.2 The law of large numbers

> 📐 **Statement (weak law of large numbers).** If $X_1,X_2,\dots$ are i.i.d. with expected value $\mu$ and finite variance, then for every $\varepsilon>0$,
>
> $$P\bigl(|\bar X_n-\mu|\ge\varepsilon\bigr)\xrightarrow[n\to\infty]{}0.$$
>
> In words: the probability that the observed mean strays from $\mu$ by $\varepsilon$ or more **tends to 0**.

Let us see it in action on the shop's conversion rate (true value $p=0.205$). Four independent "experiments" observe visitors one by one and record the proportion of buyers as they go:

![Left: the observed proportion settles on the true value, whatever the start. Right: with a Cauchy distribution, the mean never converges.](figures/ch02-lln.png)

At first, the curves are chaotic (with 3 visitors, the proportion is 0, 33% or 67%…); then they **flatten out** around 0.205. That is the law of large numbers.

> 📐 **Proof.** It rests on a very useful inequality.
>
> **Markov's inequality.** For a variable $Y\ge0$ and $a>0$: $P(Y\ge a)\le E[Y]/a$.
> *Proof.* $E[Y]\ge E[Y\cdot\mathbb 1_{Y\ge a}]\ge a\,P(Y\ge a)$. $\blacksquare$
>
> **Chebyshev's inequality.** Apply Markov to $Y=(X-\mu)^2$ with $a=\varepsilon^2$:
> $$P(|X-\mu|\ge\varepsilon)\le\frac{\operatorname{Var}(X)}{\varepsilon^2}.$$
>
> **Conclusion.** Applied to $\bar X_n$, whose variance is $\sigma^2/n$:
> $$P\bigl(|\bar X_n-\mu|\ge\varepsilon\bigr)\le\frac{\sigma^2}{n\,\varepsilon^2}\xrightarrow[n\to\infty]{}0.\ \blacksquare$$

The proof even gives **quantitative** information: the bound decreases like $1/n$. Let us use it. How many visitors must we observe for the measured proportion to be within **±2 points** of the truth with a probability of at least 95%? Here $\sigma^2=p(1-p)=0.163$ and $\varepsilon=0.02$; we want $\dfrac{0.163}{n\times0.0004}\le0.05$, that is

$$n\ \ge\ \frac{0.163}{0.05\times0.0004}=8{,}150.$$

So Chebyshev guarantees the result from about **8,150 visitors** on. This bound is **safe but very pessimistic** (it works for *any* distribution). The central limit theorem, below, will do much better.

> ⚠️ **The gambler's fallacy.** "The roulette wheel has landed on red 5 times, so black is *due*." Wrong: the law of large numbers does **not** say that chance "makes up for" the past. Each draw is independent. It says that the **proportion** settles down because the first draws are **diluted** in a mass of future draws, not because the future corrects the past.

> 🧪 **When it fails: the Cauchy distribution.** The graph on the right shows the running mean of draws from a Cauchy distribution, whose tails are so heavy that it **has no expected value**: gigantic values turn up regularly and wreck the mean. The mean *never* settles down. The moral: the assumptions of a theorem matter. In real data (incomes, file sizes, city populations), **extreme values** can make the mean unstable; we then use the **median**, which is more robust.

### 2.4.3 The central limit theorem

The law of large numbers says *where* the mean is going; the **central limit theorem** (CLT) says *how it fluctuates around that point*.

> 📐 **Statement.** Let $X_1,\dots,X_n$ be i.i.d. with expected value $\mu$ and finite variance $\sigma^2$. Then, when $n$ is large,
>
> $$\frac{\bar X_n-\mu}{\sigma/\sqrt n}\ \approx\ \mathcal N(0,1),\qquad\text{that is,}\qquad \bar X_n\approx\mathcal N\!\Bigl(\mu,\ \frac{\sigma^2}n\Bigr).$$

The reach of this result is astonishing: **whatever the original distribution** (skewed, discrete, strange), the mean of a large number of observations is **approximately normal**. This is why the bell curve is everywhere: *many phenomena are the sum of many small independent effects.*

**Let us see it.** Start from the exponential distribution (very skewed, see 2.2.5) and look at the distribution of the mean of $n=1,2,10,50$ observations, over 20,000 samples. The orange curve is the normal distribution predicted by the CLT.

![Distribution of the sample mean for exponential draws. At n = 1 we see the original distribution; by n = 10 the bell appears; at n = 50 it is almost perfect. The orange curve is the normal distribution predicted by the CLT.](figures/ch02-clt.png)

The same result can be measured with a single number, the **skewness** of the distribution, which is 0 for a perfect bell. On the same simulations (exponential with mean 1, so standard deviation 1):

| $n$ | 1 | 2 | 10 | 50 | 500 |
|---|---:|---:|---:|---:|---:|
| Mean of the means | 0.997 | 1.005 | 0.999 | 1.000 | 0.999 |
| Standard deviation of the means | 1.004 | 0.706 | 0.316 | 0.141 | 0.045 |
| Theory $1/\sqrt n$ | 1.000 | 0.707 | 0.316 | 0.141 | 0.045 |
| Skewness | +2.02 | +1.41 | +0.59 | +0.29 | +0.12 |

We observe three things: the mean stays at 1 (unbiased); the standard deviation follows the $1/\sqrt n$ law; the skewness fades away (from 2 at $n=1$ toward 0).

> 📐 **Idea of the proof (sketch).** We study the **moment generating function** $M(t)=E[e^{tZ}]$ of the standardized variable $Z_n=\sqrt n(\bar X_n-\mu)/\sigma$. By independence, $M_{Z_n}(t)=\bigl[M(t/\sqrt n)\bigr]^n$, where $M$ is that of a single standardized variable. A Taylor expansion gives $M(s)=1+\tfrac{s^2}2+o(s^2)$ (the term in $s$ disappears because the expected value is zero, and the coefficient of $s^2$ is $\operatorname{Var}/2=\tfrac12$). So $M_{Z_n}(t)=\bigl(1+\tfrac{t^2}{2n}+o(1/n)\bigr)^n\to e^{t^2/2}$, which is precisely the moment generating function of $\mathcal N(0,1)$. A complete proof, with characteristic functions, belongs to ➕ measure theory (section 2.5).

### 2.4.4 Three uses of the central limit theorem

**Use 1: a probability about a mean.** The shop's baskets are very skewed (many small purchases, a few big ones); suppose they are exponential with mean \$60, so with standard deviation \$60. The owner looks at the next 40 baskets. What is the probability that their **mean exceeds \$70**?

By the CLT, $\bar X_{40}\approx\mathcal N\bigl(60,\ 60^2/40\bigr)$, with standard error $60/\sqrt{40}\approx9.49$. The $z$-score is $(70-60)/9.49\approx1.05$, hence $P\approx0.146$. A simulation of 200,000 samples of 40 baskets gives 0.148: the normal approximation is very close (it very slightly underestimates the right tail, because of the skewness of the original distribution). Notice what the CLT has done: **without knowing the distribution of the baskets**, only their mean and standard deviation, we have answered a probability question.

**Use 2: how many visitors do we need?** Let us take up the question from 2.4.2 again, with the CLT. The observed proportion is $\hat p\approx\mathcal N\bigl(p,\ p(1-p)/n\bigr)$. With probability 95%, $\hat p$ is within $1.96$ standard errors of $p$ (the famous 1.96 from 2.2.5). So we want

$$1.96\sqrt{\frac{p(1-p)}n}\le\varepsilon\iff n\ge\Bigl(\frac{1.96}{\varepsilon}\Bigr)^2p(1-p)=\Bigl(\frac{1.96}{0.02}\Bigr)^2\times0.163\approx1{,}565.$$

The CLT asks for about **1,565 visitors** instead of 8,150: **5 times fewer**. This is the **sample size** formula used in surveys and A/B tests (chapter 3). A simulation checks that 1,570 visitors are indeed enough: the observed proportion falls within 2 points of the truth in 95.1% of samples.

**Use 3: the normal approximates the binomial.** A binomial is a sum of $n$ Bernoulli variables, so the CLT says that for large $n$, $\text{Bin}(n,p)\approx\mathcal N\bigl(np,\ np(1-p)\bigr)$. With 100 visitors and a 20% conversion rate, what is the probability of getting **at least 30 buyers**? The binomial gives exactly $0.0112$. The normal approximation $\mathcal N(20,\,4^2)$ gives $0.0062$ if we cut at 30, but $0.0088$ with the **continuity correction** (cutting at 29.5 rather than 30): we are replacing discrete bars with a continuous curve, and the "30" bar occupies the interval $[29.5,\,30.5]$, which noticeably improves the approximation.

### 2.4.5 A word of caution

The CLT is an **asymptotic** result: "$\approx$" becomes exact as $n\to\infty$. From what size on is it valid? It depends on the original distribution:

| Original distribution | Sufficient $n$ (rule of thumb) |
|---|---|
| symmetric (uniform, normal) | a few units to 10 |
| moderately skewed (exponential) | about thirty |
| very skewed, heavy tails | hundreds, or even never (if the variance is infinite) |

> ✅ **Key takeaways (LLN and CLT).**
>
> - $\bar X_n$ is a random variable: $E[\bar X_n]=\mu$, $\operatorname{Var}(\bar X_n)=\sigma^2/n$, **standard error** $=\sigma/\sqrt n$. The error decreases like $1/\sqrt n$: four times more data for half the error.
> - **LLN**: $\bar X_n\to\mu$ (proof by Chebyshev). It says nothing about chance "catching up".
> - **CLT**: $\dfrac{\bar X_n-\mu}{\sigma/\sqrt n}\approx\mathcal N(0,1)$ for *any* distribution with finite variance. It is the bridge between probability and statistics.
> - Uses: probabilities about means, sample size $n\ge(1.96/\varepsilon)^2p(1-p)$, normal approximation of the binomial.
> - The assumptions matter: with very heavy tails (Cauchy), none of this works.

> 📒 **Practice.** Workbook, chapter 2: application 2.3 (choosing a sample size), exercise 2.9.


## 2.5 ➕ Going further: measure theory (what "probability" really means)

> 🧭 **Optional section**, more abstract. You do not need it for the rest of the book. It answers a question that curious readers ask: *"so far, you have told us that a probability is a number between 0 and 1 that obeys certain rules, but for which events is it defined, and why these rules?"*

### 2.5.1 The problem: we cannot measure every set

For a die, everything is simple: $\Omega$ has six elements and we can assign a probability to **any** subset. But take a variable that is **uniform on $[0,1]$**: we would like the probability of an interval to be its **length** ($P([a,b])=b-a$). Can we extend this idea to **all** subsets of $[0,1]$ while keeping reasonable rules (translation invariance, countable additivity)?

**No.** In 1905, Giuseppe Vitali constructed "pathological" sets to which no consistent length can be assigned (the construction uses the axiom of choice). This is not a mere curiosity: it forces us to **limit** the events to which we assign a probability.

### 2.5.2 The framework: a probability space $(\Omega,\mathcal F,P)$

The modern theory (Kolmogorov, 1933) is built on three objects.

- $\Omega$: the **sample space** (all the outcomes).
- $\mathcal F$: a **σ-algebra**, that is, the family of events **we are able to talk about**. It must contain $\Omega$ and be closed under complement and under **countable union**. (For $[0,1]$, we take the **Borel** σ-algebra, generated by the intervals.)
- $P$: a **probability measure** on $\mathcal F$, with $P(\Omega)=1$ and **σ-additivity**: for pairwise mutually exclusive events $A_1,A_2,\dots$,

$$P\Bigl(\bigcup_{i=1}^{\infty}A_i\Bigr)=\sum_{i=1}^{\infty}P(A_i).$$

Note the difference from axiom 3 in 2.1.1: we require additivity for **countably infinite** unions, not only finite ones. This is what makes it possible to take limits (as in the law of large numbers).

> 💡 **Intuition.** The σ-algebra is the list of "allowed questions": "does the variable fall between 0.3 and 0.4?", "is it rational?", "is it in the union of a sequence of intervals?". The measure $P$ answers each one with a number.

### 2.5.3 A surprising consequence: events of probability 0 that do happen

Let $X$ be uniform on $[0,1]$. For every real number $x$, $P(X=x)=0$ (already seen in 2.2.1). And yet $X$ does take *some* value. So an event of probability zero is **not impossible**.

> 📐 **The rationals have probability zero.** The rational numbers in $[0,1]$ form a **countable** set: $q_1,q_2,q_3,\dots$. By σ-additivity,
>
> $$P(X\in\mathbb Q)=\sum_{i=1}^\infty P(X=q_i)=\sum_{i=1}^\infty 0=0.$$
>
> **Almost surely**, a number drawn at random from $[0,1]$ is irrational! (We say that an event is true **almost surely** (a.s.) when its probability is 1.)

### 2.5.4 The expected value as an integral

In measure theory, a **random variable** is a **measurable** function $X:\Omega\to\mathbb R$ (for every question "$X\le x$?", the answer is an event of the σ-algebra). Its expected value is the **Lebesgue integral**:

$$E[X]=\int_\Omega X\,dP .$$

This single definition covers the discrete ($\sum$) and continuous ($\int f$) cases from 2.3.1, but also the **mixed** cases that neither of them handles. Here is a practical example.

> 💡 **A real case: spending "with zeros".** A customer who visits the shop spends **\$0** with a probability of 70% (they look without buying); otherwise their spending follows an exponential distribution with mean \$80. This variable has **neither** a mass function (because it takes a continuum of values) **nor** a density (because it has an "atom" at 0: $P(X=0)=0.7>0$). It is a **mixed** distribution. But its expected value is easy to compute: we split it by case.

$$E[X]=0.7\times0+0.3\times80=24\ \text{dollars}.$$

A simulation of 500,000 customers confirms these figures: 70.0% of zero spending, average spending of \$24.03 (theory: 24), and a **median equal to 0** (70% of customers spend nothing).

Real sales data are very often of this type ("zero-inflated"), which is why you cannot always slap on a normal or exponential distribution without thinking.

> ⚠️ **A practical tip.** For a mixed distribution, the mean (24) and the median (0) tell completely different stories. Summing it up in a single number is misleading; report the share of zeros and the mean among those who buy.

### 2.5.5 Modes of convergence

When we say "$\bar X_n$ converges to $\mu$", we still have to say **in what sense**. For random variables there are several, from the strongest to the weakest:

| Mode | Notation | Meaning | Example |
|---|---|---|---|
| **Almost sure** | $X_n\xrightarrow{a.s.}X$ | for (almost) every "story" $\omega$, the sequence of numbers $X_n(\omega)$ converges in the usual sense | **strong law** of large numbers |
| **In probability** | $X_n\xrightarrow{P}X$ | $P(\lvert X_n-X\rvert>\varepsilon)\to0$ | **weak law** (proved in 2.4.2) |
| **In distribution** | $X_n\xrightarrow{d}X$ | the cumulative distribution functions converge | **CLT** |

We have: a.s. ⟹ in probability ⟹ in distribution (and never the reverse in general). The **strong law** of large numbers, harder to prove, states that for *almost* every sequence of observations, the running mean converges. This is what each of the curves in the figure of section 2.4.2 shows: each path settles down.

> 💡 **Why bother?** For a practitioner, the difference matters mostly in how guarantees are worded: "with 95% probability, my estimate is within ±2 points" is a statement **in probability/in distribution** about *one* sample; "my estimator will eventually give the right value" is an **almost sure** statement about an infinite sequence of data.

### 2.5.6 The density as the derivative of a measure

When do we say that a variable "has a density"? Answer: when its distribution $P_X$ is **absolutely continuous** with respect to Lebesgue measure ("length"), meaning that every set of zero length has zero probability. The **Radon-Nikodym theorem** then guarantees the existence of a density $f$ such that $P_X(A)=\int_Af(x)\,dx$. In the example of spending with zeros, $P_X(\{0\})=0.7$ although $\{0\}$ has zero length: no density, as we had noticed.

> ✅ **Key takeaways (measure theory).**
>
> - We cannot assign a probability to *every* subset: we restrict ourselves to a **σ-algebra** $\mathcal F$.
> - A probability space is $(\Omega,\mathcal F,P)$ with a **σ-additive** $P$.
> - An event of probability 0 is not impossible; "almost surely" = with probability 1.
> - Expected value = Lebesgue integral; it handles mixed distributions (atom + density).
> - Three kinds of convergence: almost sure ⟹ in probability ⟹ in distribution (strong LLN, weak LLN, CLT).

> 📒 **Practice.** Workbook, chapter 2: application 2.6 (spending "with zeros").


## 2.6 ➕ Going further: stochastic processes

> 🧭 **Optional section.** So far, a random variable was a number drawn **once**. A **stochastic process** is a random variable that **evolves over time**: $X_0,X_1,X_2,\dots$ Stock levels, active customers, the price of a share, the number of calls: all of these are sequences of random variables that depend on one another.

### 2.6.1 The random walk

> 💡 **Intuition.** Every day, the stock of a product changes by +1 or −1 at random. Where will it be after 100 days?

We start at $S_0=0$ and set $S_n=S_{n-1}+\xi_n$, where each step $\xi_n$ is $+1$ or $-1$ with probability $\tfrac12$. Since $E[\xi_n]=0$ and $\operatorname{Var}(\xi_n)=1$, the properties from 2.3 (sum of independent variables) give

$$E[S_n]=0,\qquad\operatorname{Var}(S_n)=n,\qquad\sigma(S_n)=\sqrt n.$$

So a random walk has **no trend**, but it strays from 0 by about $\sqrt n$. After 100 steps, we expect to be about 10 away from the origin, not 100! It is the same $\sqrt n$ law as for the standard error.

A simulation of 20,000 walks of 100 steps confirms the theory: the mean of the final positions is close to 0 (0.08) and their standard deviation is 10.08, against $\sqrt{100}=10$ in theory.

By the CLT, $S_n/\sqrt n\approx\mathcal N(0,1)$: about 68% of walks end within $\sqrt n$ of the origin (here, 72%: a little more than 68%, because the bound $\pm10$ is included and the walk only takes even values).

> 🧪 **The random walk is everywhere.** The price of a share is often modeled as a random walk (**Brownian motion** is the continuous limit of the walk when the steps become infinitely small). It also explains why long-term forecasts are so uncertain: uncertainty grows like $\sqrt{\text{time}}$.

### 2.6.2 Markov chains: the future depends only on the present

> 💡 **Intuition.** In a **Markov chain**, the probability of moving to the next state depends only on the **current state**, not on how we got there:
>
> $$P(X_{n+1}=j\mid X_n=i,\ X_{n-1},\dots,X_0)=P(X_{n+1}=j\mid X_n=i)=P_{ij}.$$

Each month, the owner sorts her customers into three states: **Active** (A: at least 2 purchases that month), **Occasional** (O: 1 purchase) and **Inactive** (I: no purchase). She has estimated the transitions from one month to the next:

| from ↓ / to → | Active | Occasional | Inactive |
|---|---:|---:|---:|
| **Active** | 0.80 | 0.15 | 0.05 |
| **Occasional** | 0.30 | 0.50 | 0.20 |
| **Inactive** | 0.10 | 0.20 | 0.70 |

We put these numbers in the **transition matrix** $\mathbf{P}$: each **row** is a probability distribution (it adds up to 1).

**Where will a customer be in 2 months?** A customer who is Active today can be Active in 2 months in several ways: A→A→A, A→O→A, A→I→A. The total probability is $0.8\times0.8+0.15\times0.3+0.05\times0.1=0.64+0.045+0.005=0.69$. But this is **exactly** the matrix product of row A and column A of $\mathbf{P}$! In general:

> 📐 **The $n$-step transition probabilities are the elements of $\mathbf{P}^n$.** (The same mechanism as for counting the paths of a graph in 1.6.3: the law of total probability makes the matrix product appear.)

With NumPy, a matrix power is one function call:

```python
import numpy as np
P = np.array([[0.80, 0.15, 0.05],       # rows: starting state (Active, Occasional, Inactive)
              [0.30, 0.50, 0.20],       # columns: arrival state
              [0.10, 0.20, 0.70]])
print(np.linalg.matrix_power(P, 2).round(3))
```
<!--output-->
```text
[[0.69  0.205 0.105]
 [0.41  0.335 0.255]
 [0.21  0.255 0.535]]
```

We find $0.69$ again in the top left corner: the probability of being Active in 2 months for a customer who is Active today.

**And in 12 months, or 2 years?** We compute higher powers. Here is the "Active" row of $\mathbf{P}^n$, that is, the distribution of the state of a customer who is **Active today**, after $n$ months, followed by that of a customer who is **Inactive** today:

| $n$ (months) | 1 | 3 | 6 | 12 | 24 |
|---|---|---|---|---|---|
| Starting **Active**: (A, O, I) | (0.800, 0.150, 0.050) | (0.624, 0.227, 0.149) | (0.537, 0.245, 0.218) | (0.503, 0.250, 0.247) | (0.500, 0.250, 0.250) |
| Starting **Inactive**: (A, O, I) | (0.100, 0.200, 0.700) | (0.298, 0.266, 0.436) | (0.437, 0.258, 0.305) | (0.494, 0.251, 0.255) | (0.500, 0.250, 0.250) |

Notice: as $n$ grows, **all the rows become identical**. The system "forgets" its starting point: whether a customer began Active or Inactive, the probability of being in each state in 2 years is the same. This limiting distribution $\boldsymbol\pi$ is called the **stationary distribution**.

**Computing it exactly: eigenvalues again!** The stationary distribution satisfies $\boldsymbol\pi\mathbf{P}=\boldsymbol\pi$: it no longer changes after a transition. Transposing, $\mathbf{P}^\top\boldsymbol\pi^\top=\boldsymbol\pi^\top$: it is an **eigenvector of $\mathbf{P}^\top$ for the eigenvalue 1** (section 1.1.3).

We can **check by hand** that $\boldsymbol\pi=(0.5,\ 0.25,\ 0.25)$ works. Active column: $0.5\times0.8+0.25\times0.3+0.25\times0.1=0.4+0.075+0.025=0.5$ ✓. Occasional column: $0.5\times0.15+0.25\times0.5+0.25\times0.2=0.075+0.125+0.05=0.25$ ✓. Inactive column: $0.5\times0.05+0.25\times0.2+0.25\times0.7=0.025+0.05+0.175=0.25$ ✓. To **find** it when we do not know it, we solve this linear system (with $\pi_A+\pi_O+\pi_I=1$), or we ask the computer for the eigenvector of $\mathbf{P}^\top$ for the eigenvalue 1.

In the long run, exactly **50%** of customers are Active, **25%** Occasional and **25%** Inactive. The two other eigenvalues of $\mathbf{P}$ (0.673 and 0.327, both smaller than 1 in absolute value) drive the **speed** of convergence: the smaller they are, the faster the system forgets its past.

**A business application: the long-run value of a customer.** Suppose an Active customer brings in on average \$30 a month, an Occasional one \$10, and an Inactive one \$0. In the long run, the average monthly revenue per customer is $\boldsymbol\pi\cdot\mathbf v=0.5\times30+0.25\times10+0.25\times0=15+2.5=17.5$, that is, **\$17.50 per customer per month**. This quantity lets us **put a figure** on the effect of a campaign: if a win-back campaign raises the Inactive→Active probability from 0.10 to 0.20, all we have to do is change $\mathbf{P}$ and recompute $\boldsymbol\pi$. It is a simple model, but the idea (states, transitions, steady state) is used in loyalty analysis and marketing, and it is the basis of the PageRank algorithm (the web is a Markov chain whose states are the pages).

> 📒 **Practice.** Application 2.4 in the workbook measures the effect of this win-back campaign on long-run revenue.

### 2.6.3 The Poisson process: arrivals at random

A **Poisson process** with rate $\lambda$ models events that arrive at random and independently: calls, orders, breakdowns. It has two **equivalent** faces, both of which we have already met:

- the **number** of events in a duration $t$ follows a **Poisson**$(\lambda t)$ distribution (2.2.4);
- the **waiting times** between successive events are **exponential**$(\lambda)$ and independent (2.2.5).

Let us check that these two faces match: we build the process **only** from its exponential waiting times (at a rate of 3 per hour), then count the arrivals in each hour. Over 50,000 simulated hours, the mean of the counts is 3.005 and their variance 2.98 (theory: 3 and 3, as it should be for a Poisson distribution). The observed frequencies match the Poisson(3) distribution closely:

| Number of orders $k$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Simulated frequency | 0.0492 | 0.1491 | 0.2228 | 0.2241 | 0.1687 | 0.1023 | 0.0511 |
| Poisson(3) | 0.0498 | 0.1494 | 0.2240 | 0.2240 | 0.1680 | 0.1008 | 0.0504 |

The two descriptions really are the same object. This is why queues (counters, servers, call centers) are almost always modeled with this process.

> ✅ **Key takeaways (stochastic processes).**
>
> - A stochastic process is a family $(X_t)$ of random variables indexed by time.
> - **Random walk**: $E[S_n]=0$, $\sigma(S_n)=\sqrt n$; uncertainty grows like $\sqrt{\text{time}}$.
> - **Markov chain**: the future depends only on the present; $n$-step probabilities $=\mathbf{P}^n$; **stationary distribution** = eigenvector of $\mathbf{P}^\top$ for the eigenvalue 1.
> - **Poisson process**: Poisson counts ⇔ exponential waiting times.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 (simulated Poisson process) and 2.4 (Markov chain), exercise 2.10.


## Chapter 2 summary

You can now:

- **compute** probabilities (complement, union, conditional) and **reverse** a condition with Bayes, while watching out for the base rate fallacy;
- **model** a phenomenon with the right distribution (Bernoulli, binomial, Poisson, exponential, normal) and compute probabilities with `scipy.stats`;
- **sum up** a distribution by its expected value and its variance, and measure the link between two variables with covariance and correlation;
- **understand** why a mean becomes reliable (LLN) and why its error is normal (CLT), with a standard error of $\sigma/\sqrt n$;
- (optionally) **place** all of this within the framework of measure theory and stochastic processes.

> 📒 **Practice.** Chapter 2 of the workbook gathers six guided applications and ten solved exercises, graded by difficulty (⭐, ⭐⭐, ⭐⭐⭐).

Chapter 3 turns the problem around: we no longer **know** the distribution, we only have **data**, and we must work out the distribution from them. That is statistics.


---

# Chapter 3: Statistics

> "Probability goes from the **cause** to the **data**.
> Statistics travels the other way: from the **data** back to the cause."

In chapter 2, we *knew* the distribution (for example, "the conversion rate is 20.5%") and we computed the probability of observing certain data. In real life, it is the reverse: we **observe** data (400 orders) and we want to work out the distribution ("What is the true average order value? Is the Social channel really less profitable than the shop?"). That is the job of **statistics**.

## The path through this chapter

- **3.1 Descriptive statistics**: summarize the data and look at them (mean, median, quantiles, charts) before anything else.
- **3.2 Estimation**: deduce an unknown parameter from a sample (method of moments, maximum likelihood), and judge the quality of an estimator.
- **3.3 Confidence intervals**: give not a single figure, but an honest **range**.
- **3.4 Hypothesis tests**: decide, with a controlled risk, whether an observed effect is real or due to chance (tests on means and proportions, chi-squared, A/B).
- **3.5 p-values, power and multiple testing**: interpret results properly, size an experiment, avoid false positives.
- ➕ **Going further**: surveys (how to sample), and nonparametric methods (when you do not want to assume a distribution).
- **Chapter summary**, then, in the **workbook**, guided applications and solved exercises.

> 💡 **The common thread: a dataset of 400 orders.** Throughout the chapter we work on one and the same table of 400 orders from the shop (channel, amount, delivery time, satisfaction), supplied in `data/orders.csv`. It is **simulated** (fixed seed) so that you can reproduce every calculation, and you will see some very realistic phenomena in it: skewed amounts, differences between channels, a link between delivery time and satisfaction.

> 🧭 **Little code in this chapter.** The formulas, the proofs and the examples worked out by hand carry the content; the numerical results come from calculations run on the dataset (reproducible, and supplied with the book). Code appears only when a short call is instructive: we use `pandas` for tables (studied in detail in section 4.4) and `scipy.stats` for tests. The full simulations and the guided applications are in the **workbook**.


## 3.1 Descriptive statistics

> 💡 **Intuition.** Before modeling, testing or predicting anything, you **look** at the data. Descriptive statistics is the art of summing up a table of several hundred rows in a few numbers and a few *faithful* charts. It is also the best way to spot data entry errors, outliers and surprises **before** they distort an analysis.

### 3.1.1 Population, sample, variables

Two words we will use all the time:

- The **population** is the complete set we are interested in (*all* the shop's orders, past and future).
- The **sample** is the part we have actually observed (our 400 orders).

We compute **statistics** on the sample to learn about the **parameters** of the population, which remain unknown. (We will write $\bar x$ for the sample mean and $\mu$ for the population mean.)

Each column of a table is a **variable**. Its type decides which calculations and which charts make sense:

| Type | Example | Suitable summaries |
|---|---|---|
| **Continuous quantitative** | amount (\$) | mean, median, standard deviation, histogram |
| **Discrete quantitative** | number of items, delivery time in days | same, or the frequency of each value |
| **Nominal categorical** | channel (Social / Website / Shop) | counts, proportions, bar chart |
| **Ordinal categorical** | satisfaction (1 to 5) | counts, median, quantiles (the mean is debatable) |

> ⚠️ **The mean of an ordinal variable** (satisfaction from 1 to 5) is very common but has no strict meaning: is the gap between 1 and 2 the same as between 4 and 5? We compute it anyway, by convention, but with this in mind.

### 3.1.2 The chapter's dataset

The whole chapter rests on **a single table of 400 orders**. It is **simulated** with a fixed seed (so every number in the chapter can be reproduced) and it is supplied in the file `data/orders.csv`. Each row is an order:

| Variable | Type | Content |
|---|---|---|
| `channel` | nominal categorical | sales channel: `Shop`, `Website` or `Social` (social media), drawn with probabilities 25%, 35%, 40% |
| `amount` | continuous quantitative | order amount in \$ (log-normal distribution, higher in the shop) |
| `delivery_days` | discrete quantitative | delivery time in days (0 for pickup in the shop) |
| `satisfaction` | ordinal categorical | rating from 1 to 5, which drops by about 0.18 points per day of delivery time |


The first three things to do with any table: look at its dimensions (400 rows, 4 columns), check the types and the missing values (there are none), then ask for a numerical summary.

```python
import pandas as pd

df = pd.read_csv("data/orders.csv")
print(df.describe().round(2))
```
<!--output-->
```text
       amount  delivery_days  satisfaction
count  400.00         400.00        400.00
mean    60.25           3.29          3.96
std     38.02           2.56          0.80
min      8.60           0.00          1.00
25%     34.18           0.00          3.00
50%     51.00           3.00          4.00
75%     75.82           5.00          5.00
max    255.70          13.00          5.00
```

The `describe()` method gives you everything at once: the number of values (`count`), mean (`mean`), standard deviation (`std`), minimum, quartiles (25%, 50%, 75%) and maximum. There are no missing values. The average amount is about \$60, but the **maximum is over \$250** while the **median** (50%) is about \$51: the distribution is probably **skewed**. Let us look more closely.

### 3.1.3 Measures of location: where is the center?

**The mean** $\bar x=\frac1n\sum x_i$ is the center of gravity. **The median** is the value that splits the sample into two equal halves: 50% of the orders are below it. **The mode** is the most frequent value.

Here is a small example by hand to feel the difference. Five orders: $20,\ 25,\ 30,\ 35,\ 400$ dollars (the last one is a large business purchase). The mean is $(20+25+30+35+400)/5=102$ dollars: no order is anywhere near that figure! The median (the middle value after sorting) is \$30, far more representative of a "typical" order.

> 💡 **Rule of thumb.** The mean is sensitive to extreme values; the median is **robust**. When the distribution is skewed, the mean is pulled toward the long tail: **mean > median** for right skew (the case of amounts, incomes, durations).


The mean (\$60) is clearly above the median (\$51): a few large orders pull the mean upward. The **trimmed mean**, which sets aside the most extreme 10% of values on each side, falls between the two.

**Quantiles** generalize the median: the $q$% quantile is the value below which $q$% of the observations lie. The **quartiles** (25%, 50%, 75%) cut the sample into four equal parts.


The 5, 25, 50, 75 and 95% quantiles are 19.0, 34.2, 51.0, 75.8 and 128.6 dollars respectively. You can read, for example: "95% of orders are below ~\$130", which is very useful information for setting a free-delivery threshold.

### 3.1.4 Measures of spread: how much does it vary?

Two shops with an average order value of \$60 can be very different, if one has orders all between 55 and 65 and the other between 5 and 300.

- **The range**: max − min. Simple, but dictated entirely by two extreme values.
- **The variance** $s^2=\dfrac1{n-1}\sum(x_i-\bar x)^2$ and the **standard deviation** $s=\sqrt{s^2}$.
- **The interquartile range** (IQR): $Q_3-Q_1$, the spread of the middle 50%. Robust.
- **The coefficient of variation** $s/\bar x$: the standard deviation as a proportion of the mean, with no unit, useful for comparing different scales.

> ⚠️ **Why $n-1$ and not $n$?** Pandas and NumPy do not always give the same thing: `pandas` divides by $n-1$ by default, `np.var` by $n$. We prove in 3.2 that $n-1$ is the right version for **estimating** the population variance from a sample. For $n=400$ the difference is tiny, but for $n=5$ it is 25%.


For our amounts: a standard deviation of \$38.02 (with $n-1$) versus \$37.97 (with $n$), a range of \$247.1, an interquartile range of \$41.6. A standard deviation of \$38 for a mean of \$60 gives a coefficient of variation of 0.63 (63%), which is **very spread out** (typical of amounts).

### 3.1.5 Shape: histograms, skewness, box plots

Numbers do not tell the whole story. **The histogram** cuts the axis into bins and counts the observations in each one. The **box plot** sums up the distribution in five numbers: the box runs from the first to the third quartile, the line inside it is the median, and the "whiskers" extend to the last values lying within $1.5\times\text{IQR}$ of the box; points beyond that are flagged as **outliers**.

![Left: histogram of the 400 amounts, with the mean (orange) pulled to the right of the median (violet). Right: box plots of the amount by channel.](figures/ch03-amount-distribution.png)

The histogram shows **right skew**: many small orders, a few very large ones. On the box plot, the shop has higher orders than the website, which in turn is higher than the Social channel. (Is this a real difference or sampling luck? That is the question of 3.4.)

**Skewness** is measured by a number: zero for a symmetric curve, positive for right skew. For our amounts it is **1.75**: clearly to the right. The upper outlier threshold ($Q_3+1.5\times\text{IQR}$) is \$138.3, and 17 orders exceed it.


> 💡 **What should you do with an outlier?** Above all, **do not delete it automatically**. Ask yourself: is it an *error* (a typo: 2,500 instead of 25.00)? Then correct it. Is it a *legitimate* but rare value (a large business customer)? Then keep it and use robust summaries. Outliers are often the most interesting information of all: a fraudster, a breakdown, an opportunity.

**Transforming to restore symmetry.** For very skewed positive variables, the **logarithm** brings the shape closer to a bell.


On our data, skewness goes from 1.75 to −0.07, and the mean and median of the logarithm are 3.92 and 3.93. After the transformation, then, skewness is almost zero and mean ≈ median: the amount approximately follows a **log-normal** distribution (its logarithm is normal). Many economic quantities behave this way, because they result from **multiplying** effects (whereas the normal distribution comes from adding them, by the CLT of 2.4).

### 3.1.6 Categorical variables and comparing groups

For a categorical variable, we count (**counts**) and compute **proportions** (frequencies). To compare groups, we use `groupby`.

```python
print(df.groupby("channel")["amount"].agg(["count", "mean", "median", "std"]).round(1))
```
<!--output-->
```text
         count  mean  median   std
channel                           
Shop       114  74.8    64.8  40.6
Social     138  49.0    41.5  31.1
Website    148  59.5    49.5  38.3
```

The three channels bring in 138, 148 and 114 orders respectively (Social, Website, Shop). Their average order values are about 49, 60 and 75 dollars: the shop leads in value per order. But be careful:

> ⚠️ **An observed difference is not necessarily a real difference.** With 114 to 148 orders per channel, chance alone can create gaps of a few dollars. To know whether the gap between 49 and 75 dollars is "large enough" to be credible, you need a **test** (3.4) or a **confidence interval** (3.3). Descriptive statistics describes; it does not *conclude*.

### 3.1.7 Linking two variables: correlation, and why you should always draw

**Pearson correlation** (2.3.3), computed on the sample, measures the *linear* link between two quantitative variables.

```python
print(df[["amount", "delivery_days", "satisfaction"]].corr().round(2))
```
<!--output-->
```text
               amount  delivery_days  satisfaction
amount           1.00          -0.20          0.07
delivery_days   -0.20           1.00         -0.53
satisfaction     0.07          -0.53          1.00
```

The correlation between delivery time and satisfaction is about −0.53 (Spearman correlation: −0.51, see below): the slower the delivery, the less satisfied the customers, which is common sense. The amount, on the other hand, is only weakly linked to satisfaction (+0.07).

**Spearman correlation** is the Pearson correlation computed on the **ranks** (1st, 2nd, 3rd…). It detects any **monotonic** relationship (not only a linear one) and resists extreme values.


> 🧪 **Anscombe's quartet: why we always draw.** In 1973, the statistician Francis Anscombe built **four datasets** with almost exactly the same means, variances, correlation and regression line… but totally different shapes.


The four sets have the same mean in $x$ (9.00), the same mean in $y$ (7.50), the same correlation to within a thousandth (0.816 or 0.817) and the same regression line ($y=3+0.5\,x$). And yet here they are:

![Anscombe's quartet: same statistics, radically different shapes. I: an ordinary linear relationship. II: a curved relationship. III: one outlier distorts the line. IV: a single point (on the right) creates all the correlation.](figures/ch03-anscombe.png)

> ✅ **Golden rule: draw first, calculate second.** A numerical summary compresses information, and something is lost. Only a chart reveals what was lost.

> ✅ **Key takeaways (descriptive statistics).**
>
> - Population (unknown) vs sample (observed); parameters vs statistics.
> - Location: mean (sensitive to extremes), median (robust), quantiles. Spread: standard deviation ($n-1$), IQR, coefficient of variation.
> - Amounts, incomes, durations: often right-skewed; the logarithm restores symmetry. Do not delete outliers without thinking.
> - Histogram and box plot for the shape; `groupby` to compare groups; Pearson (linear) and Spearman (monotonic) for two variables.
> - **Always plot** (Anscombe). An observed difference is not yet a proven difference.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercise 3.1.


## 3.2 Estimation

> 💡 **Intuition.** The population has parameters (an average order value $\mu$, a conversion rate $p$, an arrival rate $\lambda$) that nobody knows. From a **sample**, we build an **estimate**. The formula that turns the sample into an estimate is called an **estimator**. There are always several possible estimators; the question is: **which one should we choose, and how far can we trust it?**

### 3.2.1 An estimator is a random variable

Let $\theta$ be an unknown parameter (any one) and $\hat\theta$ ("theta hat") its estimator. Since the sample is random, **so is** $\hat\theta$: another sample would give another estimate. This is exactly the idea of the sample mean $\bar X_n$ in 2.4.1.

We can **see** it by playing God: let us treat our 400 orders as the *entire* population (whose mean we know) and draw samples of 30 orders from it, recomputing the mean each time.


Each sample of 30 orders gives a different mean (for example: 54.2, 59.5, 60.3), but **on average** these means land on the true value (60.25), with a spread of around \$7. This spread is the **standard error**: it measures the precision of the estimator. The observed standard error (\$6.59) is close to the theoretical value $\sigma/\sqrt n=6.93$ dollars. (The small gap comes from drawing **without replacement** from a finite population.) Over 10,000 samples, the mean of the means is \$60.30: the estimator is well centered.

### 3.2.2 What makes a good estimator?

We judge an estimator on three criteria, which are easy to grasp if you picture shots at a target:

- **Bias**: $\operatorname{Bias}(\hat\theta)=E[\hat\theta]-\theta$. Are the shots centered on the target, or systematically off to one side? An estimator is **unbiased** if this bias is 0.
- **Variance**: $\operatorname{Var}(\hat\theta)$. Are the shots tightly grouped or scattered?
- **Consistency**: does the estimator converge to $\theta$ as $n\to\infty$? (The law of large numbers guarantees it for the mean.)

A good estimator has both **low bias** and **low variance**. The two are combined in the **mean squared error**:

> 📐 **Bias–variance decomposition.**
> $$\operatorname{MSE}(\hat\theta)=E\bigl[(\hat\theta-\theta)^2\bigr]=\operatorname{Var}(\hat\theta)+\operatorname{Bias}(\hat\theta)^2.$$
>
> *Proof.* Let $m=E[\hat\theta]$. Write $\hat\theta-\theta=(\hat\theta-m)+(m-\theta)$ and expand the square:
> $$E[(\hat\theta-\theta)^2]=E[(\hat\theta-m)^2]+2(m-\theta)\,E[\hat\theta-m]+(m-\theta)^2.$$
> The middle term is zero because $E[\hat\theta-m]=0$. What remains is $\operatorname{Var}(\hat\theta)+(m-\theta)^2$. $\blacksquare$

This formula has a deep consequence, which will come back throughout volume II: **accepting a little bias can reduce the total error if it reduces the variance a lot**. This is the principle of regularization in machine learning.

### 3.2.3 Why divide by $n-1$ for the variance?

We promised this proof (3.1.4 and 2.3.3). Let $X_1,\dots,X_n$ be i.i.d. with mean $\mu$ and variance $\sigma^2$. The "natural" estimator of $\sigma^2$ is $\hat\sigma^2_n=\frac1n\sum(X_i-\bar X)^2$. Is it unbiased?

> 📐 **Calculation.** Bring in $\mu$: $X_i-\bar X=(X_i-\mu)-(\bar X-\mu)$. Then
>
> $$\sum_i(X_i-\bar X)^2=\sum_i(X_i-\mu)^2-n(\bar X-\mu)^2.$$
>
> (Expanding gives $\sum(X_i-\mu)^2-2(\bar X-\mu)\sum(X_i-\mu)+n(\bar X-\mu)^2$, and $\sum(X_i-\mu)=n(\bar X-\mu)$, hence the result.) Take the expected value: $E[(X_i-\mu)^2]=\sigma^2$ and $E[(\bar X-\mu)^2]=\operatorname{Var}(\bar X)=\sigma^2/n$. So
>
> $$E\Bigl[\sum_i(X_i-\bar X)^2\Bigr]=n\sigma^2-n\cdot\frac{\sigma^2}n=(n-1)\,\sigma^2.$$
>
> Therefore $E[\hat\sigma^2_n]=\dfrac{n-1}n\sigma^2<\sigma^2$: the "divide by $n$" estimator **underestimates** the variance. To correct it, we divide by $n-1$:
> $$S^2=\frac1{n-1}\sum_i(X_i-\bar X)^2,\qquad E[S^2]=\sigma^2.\ \blacksquare$$

> 💡 **Why, intuitively?** The data are always closer to **their own** mean $\bar X$ than to the true mean $\mu$ (because $\bar X$ is built precisely to sit at the center of the data). Measuring deviations from $\bar X$ therefore slightly underestimates the deviations from $\mu$. The sample has also "lost a degree of freedom": once $\bar X$ is computed, only $n-1$ values are free, and the last one is forced.

Let us check it by simulation on **very small** samples ($n=5$, true variance equal to 1), where the effect is strongest: over 100,000 samples, dividing by $n$ gives **0.801** on average (theory predicts $(n-1)/n=0.8$), and dividing by $n-1$ gives **1.001**.


![Distribution of the variance estimates over 100,000 samples of size 5: dividing by n, we underestimate on average (0.80); dividing by n−1, we are centered on the true value (1).](figures/ch03-bias-variance.png)

> ⚠️ **A subtle point.** $S^2$ is unbiased for the **variance**, but $S=\sqrt{S^2}$ remains (very slightly) biased for the standard deviation, because the square root is not linear. This bias is negligible in practice.

### 3.2.4 The method of moments

> 💡 **Idea.** The parameters of a distribution can be expressed through its moments (expected value, variance…). The **method of moments** consists in **setting the theoretical moments equal to the observed moments** and solving. It is simple and intuitive.

**Example 1: the arrival rate.** The times (in minutes) between 25 successive orders follow an exponential distribution with unknown parameter $\lambda$. We know that $E[T]=1/\lambda$. Set this equal to the observed mean $\bar t$: $1/\hat\lambda=\bar t$, so $\hat\lambda=1/\bar t$. On 25 waiting times simulated with a true value of $\lambda=0.5$ (a mean of 2 minutes), the observed mean is 1.988 minutes, hence $\hat\lambda=1/1.988\approx0.503$: the estimate is close to the truth.


**Example 2: a distribution with two parameters.** The amounts are modeled by a **Gamma** distribution with shape $k$ and scale $\theta$, with $E[X]=k\theta$ and $\operatorname{Var}(X)=k\theta^2$. Setting these equal to the observed mean $\bar x$ and variance $s^2$ gives two equations: $\hat\theta=s^2/\bar x$ and $\hat k=\bar x^2/s^2$. With $\bar x=60.25$ and the observed variance, we find $\hat k\approx2.51$ and $\hat\theta\approx23.99$.


The method of moments is quick, but it is not always the most precise. The next one is the reference.

### 3.2.5 Maximum likelihood

> 💡 **Intuition.** The owner launches a new promotion and observes 7 purchases from 20 visitors. Which value of the conversion rate $p$ makes these data **the most plausible**? If $p$ were 0.05, seeing 7 buyers out of 20 would be very unlikely; if $p$ were 0.9, just as unlikely. Somewhere in between there is a value for which this result is **as unsurprising as possible**: that is the maximum likelihood estimate.

**The likelihood** $L(\theta)$ is the probability (or density) of observing **the data we actually observed**, seen as a function of the parameter $\theta$. For independent observations $x_1,\dots,x_n$:

$$L(\theta)=\prod_{i=1}^n f(x_i;\theta).$$

The maximum likelihood estimator (MLE) is the value $\hat\theta$ that **maximizes** $L(\theta)$. Products are tedious to differentiate and numerically unstable (the product of many tiny probabilities collapses to 0), so we maximize the **logarithm** of the likelihood instead. It turns the product into a sum and has its maximum in the same place (the logarithm is increasing):

$$\ell(\theta)=\ln L(\theta)=\sum_{i=1}^n\ln f(x_i;\theta).$$

This is optimization (section 1.3): differentiate and set to zero.

> 📐 **A complete example: the conversion rate.** We observe $k$ purchases from $n$ visitors. The model is binomial: $L(p)=\binom nk p^k(1-p)^{n-k}$, so
>
> $$\ell(p)=\ln\tbinom nk+k\ln p+(n-k)\ln(1-p).$$
>
> Differentiate: $\ell'(p)=\dfrac kp-\dfrac{n-k}{1-p}$. Setting this to zero: $k(1-p)=(n-k)p\iff k=np$, hence
>
> $$\hat p=\frac kn.$$
>
> The second derivative is $\ell''(p)=-\frac k{p^2}-\frac{n-k}{(1-p)^2}<0$: this is indeed a **maximum**. $\blacksquare$
>
> So the maximum likelihood estimator is simply the **observed proportion**, which is reassuring: the method agrees with common sense.

For $k=7$, $n=20$: $\hat p=0.35$. The figure shows the likelihood and the log-likelihood as functions of $p$; the maximum is reached at $0.35$, and the log-likelihood is a concave, dome-shaped curve, much easier to optimize.

![Likelihood (left) and log-likelihood (right) for 7 purchases from 20 visitors. The maximum is at p = 0.35.](figures/ch03-likelihood.png)

Let us check numerically: a sweep of $p$ over a grid, then an optimizer (the general method when there is no formula), both find $0.35$.


**Other classic examples** (same calculations, to redo as an exercise):

| Model | Maximum likelihood estimator |
|---|---|
| Bernoulli / binomial | $\hat p=\bar x$ (observed proportion) |
| Poisson$(\lambda)$ | $\hat\lambda=\bar x$ |
| Exponential$(\lambda)$ | $\hat\lambda=1/\bar x$ |
| Normal$(\mu,\sigma^2)$ | $\hat\mu=\bar x$; $\hat\sigma^2=\frac1n\sum(x_i-\bar x)^2$ (⚠️ divided by $n$: biased!) |

For the exponential, we get the same formula as with moments. Notice the last row: the MLE of the variance divides by $n$, so it is **slightly biased**. Maximum likelihood is not always unbiased; it has other qualities.

**When there is no formula: numerical optimization.** For the Gamma distribution of the amounts, we cannot solve by hand. We hand the log-likelihood to a numerical optimizer, exactly as in chapter 1 (gradient descent is its ancestor): we give it $-\ell(k,\theta)$ to minimize, starting from the moment estimate. Result: $\hat k=3.001$ and $\hat\theta=20.07$, versus 2.511 and 23.99 by moments. The log-likelihood reached is $-1{,}938.9$, versus $-1{,}942.2$ for the moment parameters.


Maximum likelihood finds parameters with a **higher** log-likelihood than those of the moments (by definition: it is the best *for the observed data*). Here the two approaches give values of the same order (the shape goes from 2.5 to 3.0). Do not forget that a Gamma distribution is only one **model** of the amounts among others (we saw in 3.1.5 that a log-normal distribution also fits well): estimating the parameters does not tell you whether the model is right. Note too that the library can do all of this in one go:

```python
k, loc, theta = stats.gamma.fit(df["amount"], floc=0)    # floc=0: lower bound fixed at 0
print(round(k, 3), round(theta, 2))
```
<!--output-->
```text
3.001 20.07
```

### 3.2.6 Why maximum likelihood is the reference

Under reasonable regularity conditions, the MLE has four remarkable properties, which we will accept without proof:

1. **Consistent**: $\hat\theta\to\theta$ as $n\to\infty$.
2. **Asymptotically normal**: $\hat\theta\approx\mathcal N\bigl(\theta,\ 1/(nI(\theta))\bigr)$ for large $n$, where $I(\theta)$ is the **Fisher information** (the average curvature of the log-likelihood around the maximum: the sharper the peak, the more precise we are).
3. **Asymptotically efficient**: among consistent estimators, it has (almost) the smallest possible variance.
4. **Invariant under reparametrization**: if $\hat\theta$ is the MLE of $\theta$, then $g(\hat\theta)$ is the MLE of $g(\theta)$.

Point 2 gives the **standard error** directly: for the proportion, $I(p)=\frac1{p(1-p)}$, so

$$\operatorname{SE}(\hat p)=\sqrt{\frac{\hat p(1-\hat p)}n}.$$


With 20 visitors ($\hat p=0.35$), the standard error is $\sqrt{0.35\times0.65/20}\approx0.107$ (nearly 11 points!): the estimate is very imprecise. With 200 visitors (70 purchases), it falls to 0.034. Estimating is good; **putting a number on the uncertainty of the estimate** is better: that is the subject of the next section.

> ✅ **Key takeaways (estimation).**
>
> - An **estimator** is a formula applied to the sample; it is a random variable whose **bias**, **variance** and **consistency** we study. $\operatorname{MSE}=\operatorname{Var}+\operatorname{Bias}^2$.
> - $\bar X$ is unbiased for $\mu$, and **$S^2$ (divided by $n-1$)** is unbiased for $\sigma^2$ (proof in 3.2.3).
> - **Moments**: set theoretical and observed moments equal. **Maximum likelihood**: maximize $\ell(\theta)=\sum\ln f(x_i;\theta)$; a closed formula if possible, an optimizer otherwise.
> - For a proportion, the MLE is the observed frequency, with standard error $\sqrt{\hat p(1-\hat p)/n}$.
> - The MLE is consistent, asymptotically normal and efficient: it is the standard tool.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercises 3.2 and 3.3.


## 3.3 Confidence intervals

> 💡 **Intuition.** Saying "the average order value is \$60.25" is misleading: it suggests a precision we do not have. A better statement is: "the average order value lies, with 95% confidence, between 56.5 and 64.0 dollars". The **confidence interval** (CI) turns a point estimate into an **honest range**, whose width reflects the uncertainty.

### 3.3.1 Building an interval for a mean

Recall what we know (2.4): by the central limit theorem, $\bar X_n\approx\mathcal N(\mu,\ \sigma^2/n)$. So the standardized score $\dfrac{\bar X_n-\mu}{\sigma/\sqrt n}$ approximately follows $\mathcal N(0,1)$, and since $P(-1.96\le Z\le1.96)=0.95$:

> 📐 **Construction.**
>
> $$P\Bigl(-1.96\le\frac{\bar X_n-\mu}{\sigma/\sqrt n}\le1.96\Bigr)=0.95.$$
>
> Isolate $\mu$ in the middle: multiply by $\sigma/\sqrt n$, then subtract $\bar X_n$ and multiply by $-1$ (which reverses the inequalities):
>
> $$P\Bigl(\bar X_n-1.96\frac{\sigma}{\sqrt n}\ \le\ \mu\ \le\ \bar X_n+1.96\frac{\sigma}{\sqrt n}\Bigr)=0.95.$$
>
> The **95% confidence interval** is therefore $\bar x\pm1.96\,\dfrac{\sigma}{\sqrt n}$. $\blacksquare$

It has a structure you absolutely must remember, because you will meet it everywhere:

$$\text{estimate}\ \pm\ \text{(critical value)}\times\text{(standard error)}.$$

**Worked by hand.** On 400 orders, $\bar x=60.25$ dollars and $s=38.02$. The standard error is $38.02/\sqrt{400}=1.90$. The 95% CI is $60.25\pm1.96\times1.90=60.25\pm3.73$, or **[56.5, 64.0]** dollars.

### 3.3.2 What does "95% confidence" mean?

This is the most misunderstood phrase in statistics. It does **not** mean "there is a 95% chance that the true mean is in this particular interval". The true mean $\mu$ is a **fixed** (unknown) number: it is either in there or it is not. What is random is the **interval** (it changes with every sample).

> 💡 **The right reading:** *if we repeated the experiment a very large number of times, with a new sample each time, 95% of the intervals built this way would contain the true value.* The confidence is in the **method**, not in one particular interval.

Let us see it. Sixty samples of 40 orders, a 95% interval for each, and the true mean (known here because we treat our 400 orders as the population) as a dashed line:

![60 confidence intervals at 95%, built from 60 different samples of 40 orders. The intervals in red miss the true mean: about 1 in 20 on average (5 out of 60 here, a normal fluctuation).](figures/ch03-coverage.png)

Now let us measure it precisely: over 20,000 samples of 40 orders, **94.5%** of the intervals contain the true mean, with an average width of \$23.9.


This coverage is close to 95% (slightly less: the distribution of the amounts is skewed and $n=40$ is modest; we will come back to these limits). So the idea holds up.

> ⚠️ **Two misreadings to avoid.**
> 1. "The true value has a 95% chance of being in [56.5, 64.0]": a common way of putting it, strictly wrong in the frequentist approach (in the Bayesian approach, it is correct for a *credible interval*).
> 2. "95% of the **orders** are in this interval": this confuses the precision of the **mean** with the spread of the **data**. The CI of the mean is narrow ([56.5, 64.0]), whereas 90% of the orders lie between 19 and 129 dollars (3.1.3).

### 3.3.3 When the standard deviation is unknown: Student's t distribution

In practice, we do **not** know $\sigma$; we replace it with its estimate $s$. But $s$ is itself random, which adds uncertainty: for small samples, we would miss too often with the value 1.96. William Gosset (who signed as "Student" in 1908, while working for a large brewery) showed that the right distribution for $\dfrac{\bar X-\mu}{S/\sqrt n}$ is **Student's t distribution with $n-1$ degrees of freedom** (if the data are roughly normal).

It is a bell like the normal, but with **heavier tails** (more caution), and it approaches $\mathcal N(0,1)$ as $n$ grows. The 95% critical value:

| Degrees of freedom | 2 | 5 | 10 | 30 | 100 | 1,000 | normal distribution |
|-----------------|-----|-----|-----|-----|-----|-----|-----------|
| Critical value | 4.303 | 2.571 | 2.228 | 2.042 | 1.984 | 1.962 | 1.960 |


With 2 degrees of freedom (3 observations), the critical value is 4.30: the interval is more than twice as wide as with 1.96. From 30 degrees of freedom on, we are close to 2.04; with 400 observations, the difference from 1.96 is imperceptible.

The interval becomes $\bar x\pm t_{n-1,\,0.975}\dfrac{s}{\sqrt n}$. For our 400 orders: $\bar x=60.25$, standard error $=1.90$, $t_{399,\,0.975}=1.966$, hence $60.25\pm1.966\times1.90$, or **[56.51, 63.98]** dollars. One line of `scipy` gives the same result:


```python
xbar, s, n = m.mean(), m.std(ddof=1), len(m)
print(np.round(stats.t.interval(0.95, n - 1, loc=xbar, scale=s / np.sqrt(n)), 2))
```
<!--output-->
```text
[56.51 63.98]
```

**What about each channel?** We repeat the calculation by group:

| Channel | $n$ | Mean | 95% CI |
|---|---|---|---|
| Social | 138 | \$49.0 | [43.8, 54.2] |
| Website | 148 | \$59.5 | [53.3, 65.7] |
| Shop | 114 | \$74.8 | [67.3, 82.4] |


The intervals for the Social channel ([43.8, 54.2]) and the shop ([67.3, 82.4]) are **very far apart**: a serious sign that these two channels really do differ. The website's interval ([53.3, 65.7]) slightly overlaps that of Social but not that of the shop. Be careful: "the intervals overlap" does **not** prove that the means are equal, and even intervals that touch can hide a significant difference. The right method is to build an interval (or a test) for the **difference** itself, which we will do in 3.4.

> 💡 **What makes the width vary.** The half-width is $t\times s/\sqrt n$. It **decreases** as $n$ grows (like $1/\sqrt n$), **increases** as the spread $s$ grows, and **increases** when you demand more confidence (99% gives a wider interval than 95%). Nothing comes for free: more certainty costs precision. For the 400 orders:

| Confidence | 80% | 90% | 95% | 99% |
|---|---|---|---|---|
| Interval (\$) | [57.81, 62.69] | [57.11, 63.38] | [56.51, 63.98] | [55.33, 65.17] |
| Width (\$) | 4.88 | 6.27 | 7.47 | 9.84 |


### 3.3.4 Interval for a proportion

For a conversion rate $\hat p=k/n$, the standard error seen in 3.2.6 is $\sqrt{\hat p(1-\hat p)/n}$, and the approximate interval (known as the **Wald** interval) is

$$\hat p\pm1.96\sqrt{\frac{\hat p(1-\hat p)}n}.$$

For 1,000 visitors of whom 205 buy: $0.205\pm1.96\times0.0128=0.205\pm0.025$, or **[18.0%, 23.0%]**.

But this interval becomes **poor** for small samples or proportions close to 0 or 1. For example, with 0 purchases from 20 visitors, $\hat p=0$ and the Wald interval is $[0,\,0]$: "we are certain that the conversion rate is exactly zero"! Absurd. The **Wilson interval** corrects this: it is centered not on $\hat p$ but on a value slightly "pulled toward 1/2", and it never leaves $[0,1]$. A comparison on four cases:

| Observed | $\hat p$ | Wald | Wilson |
|---|---|---|---|
| 205 out of 1,000 | 0.205 | [0.180, 0.230] | [0.181, 0.231] |
| 7 out of 20 | 0.350 | [0.141, 0.559] | [0.181, 0.567] |
| 0 out of 20 | 0.000 | [0.000, 0.000] | [0.000, 0.161] |
| 2 out of 15 | 0.133 | [0.000, 0.305] | [0.037, 0.379] |


For 1,000 visitors, the two methods agree. For 7/20, the interval is very wide: **[0.18, 0.57]** for Wilson, meaning that 20 visitors allow you to conclude almost nothing. For 0/20, Wilson says that the true rate may be as high as about 16% (the famous "rule of three": with 0 events out of $n$, the upper 95% bound is about $3/n=15\%$).

> ✅ **Practical advice.** For a proportion, use **Wilson** (or an exact method) rather than Wald, unless $n$ is very large and $p$ is far from 0 and 1.

### 3.3.5 When there is no formula: the bootstrap

What if you want an interval for the **median**, a quantile, a ratio, or any other statistic for which you know no standard error formula? The **bootstrap** (Efron, 1979) offers a surprisingly simple and general solution.

> 💡 **Idea.** We cannot draw new samples from the real population, but we can **resample from the sample itself**. We draw $n$ values **with replacement** from our $n$ observations (some appear several times, others not at all), recompute the statistic, and start again thousands of times. The spread of the values obtained mimics the spread we would have seen by sampling the real population.

**The algorithm ("percentile" interval).** It takes only a few lines of code, but the idea is enough:

1. Repeat $B$ times (for example 10,000): draw a sample of size $n$ with replacement; compute the statistic.
2. The 95% interval is formed by the 2.5% and 97.5% percentiles of the $B$ values obtained.


On our 400 orders (10,000 resamples), the bootstrap gives the interval [56.7, 64.0] for the mean, practically the one from Student's formula ([56.5, 64.0]): reassuring. For the **median**, which has no simple formula, it provides an interval (the observed median is \$51.0; 95% CI: [47.3, 55.1] dollars) that we could not have obtained by hand.

> 🧪 **Limits.** The bootstrap assumes that the sample is representative of the population; it works poorly for "extreme" statistics (the maximum), with very small samples, or when observations depend strongly on one another. It remains a basic tool of the data scientist, because it extends to **any** statistic with no mathematical derivation.

### 3.3.6 Choosing a sample size

We can turn the reasoning around: *what precision do we want?* If the owner wants to estimate the average order value to within ±\$2, with 95% confidence and assuming $s\approx38$ dollars, she needs $1.96\times38/\sqrt n\le2$, or

$$n\ge\Bigl(\frac{1.96\,s}{\varepsilon}\Bigr)^2=\Bigl(\frac{1.96\times38}2\Bigr)^2\approx1{,}387\ \text{orders}.$$

For a margin of ±\$1, the same calculation gives 5,548 orders.


Halving the margin takes **4 times more data** (the $1/\sqrt n$ law of 2.4). That is why extra precision quickly becomes very expensive.

> ✅ **Key takeaways (confidence intervals).**
>
> - Universal structure: **estimate ± critical value × standard error**.
> - CI of the mean: $\bar x\pm t_{n-1}\,s/\sqrt n$ (Student). CI of a proportion: prefer **Wilson** to Wald.
> - "95% confidence" means: **the method** captures the true value in 95% of possible samples. It is not a probability about the true value.
> - Width: $\downarrow$ with $n$ (like $1/\sqrt n$); $\uparrow$ with the spread and with the confidence level.
> - **Bootstrap**: resample with replacement to get a CI for any statistic.
> - $n\ge(z\,s/\varepsilon)^2$ to aim for a margin $\varepsilon$.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.3, exercises 3.4 and 3.5.


## 3.4 Hypothesis tests

> 💡 **Intuition: the courtroom.** A hypothesis test works like a trial. We start from the **presumption of innocence** (the hypothesis that "nothing is going on", called $H_0$). We examine the **evidence** (the data). If the evidence is **very unlikely** in a world where the accused is innocent, we **convict** (we reject $H_0$). Otherwise, we **acquit**: that does not prove innocence, it only means that the evidence is not sufficient.

### 3.4.1 Vocabulary and method

- **Null hypothesis $H_0$**: the reference state, "no effect, no difference". For example: "the average order value is \$55".
- **Alternative hypothesis $H_1$**: what we are trying to show. "The average order value is different from \$55" (a **two-sided** test), or "greater than \$55" (a **one-sided** test).
- **Test statistic** $T$: a number computed on the sample that measures the gap between the data and what $H_0$ predicts.
- **Significance level $\alpha$** (often 5%): the risk we accept of being wrong by rejecting $H_0$ when it is true.
- **p-value**: the probability, **if $H_0$ is true**, of getting a result **at least as extreme** as the one observed. Small p-value = the data are surprising under $H_0$.

**The two possible errors.**

| | $H_0$ is true | $H_0$ is false |
|---|---|---|
| **We reject $H_0$** | ❌ **Type I error** (false positive), probability $\alpha$ | ✅ right decision (probability $1-\beta$ = **power**) |
| **We do not reject $H_0$** | ✅ right decision | ❌ **Type II error** (false negative), probability $\beta$ |

We **fix** $\alpha$ in advance, and we try to keep $\beta$ small (this is the question of power, 3.5).

**The recipe in 5 steps**, valid for every test in this chapter:

1. State $H_0$ and $H_1$.
2. Choose $\alpha$ (before looking at the data!).
3. Compute the test statistic.
4. Compute the p-value (or compare with the critical value).
5. Conclude: if $p<\alpha$, **reject** $H_0$; otherwise, **do not reject** it (and never "accept" it).

### 3.4.2 Student's t-test on a mean

> 💡 **The owner's question.** Her target for the average order value was \$55. Do the 400 orders confirm that the average order value **differs** from \$55?

1. $H_0:\mu=55$; $H_1:\mu\neq55$.
2. $\alpha=0.05$.
3. Test statistic (the same construction as in 3.3.3, centered on the value under $H_0$):

$$t=\frac{\bar x-\mu_0}{s/\sqrt n}=\frac{60.25-55}{38.02/\sqrt{400}}=\frac{5.25}{1.90}\approx2.76.$$

Under $H_0$, $t$ follows a Student's t distribution with $n-1=399$ degrees of freedom.

4. The p-value is the probability that such a distribution gives a value **at least as far from 0** as 2.76, on either side: $p=2\,P(T_{399}>2.76)$.


The calculation (`scipy.stats.ttest_1samp` does it in one line) gives $t=2.76$ and $p=0.0061$, the two-sided critical value at 5% being 1.966.

5. **Conclusion.** $p=0.006<0.05$: we reject $H_0$. The average order value is significantly higher than \$55 (it is in fact 60.25; the 95% CI in 3.3.3 was [56.5, 64.0], which does not include 55: **a two-sided test at 5% and a 95% CI say the same thing**).

![Test statistic under H₀. Left: the observed value (2.76) falls in the rejection region (orange tails, 5% in total). Right: a value of 1.10 would fall in the non-rejection region.](figures/ch03-test-rejection.png)

> ⚠️ **"Not rejecting" is not "accepting".** If $p$ had been 0.30, we would have said "the data do not allow us to conclude that $\mu\neq55$", not "$\mu=55$". Absence of evidence is not evidence of absence. (A small sample can fail to detect a large effect: this is the problem of power.)

### 3.4.3 Comparing two groups: Welch's test

> 💡 **The owner's question.** Do customers in the **shop** spend more than those from the **Social** channel? The observed means are 74.8 and 49.0 dollars, a gap of \$25.8. Is this gap credible or due to chance?

We test $H_0:\mu_{\text{shop}}=\mu_{\text{social}}$ against $H_1:\mu_{\text{shop}}\neq\mu_{\text{social}}$. We compare the difference of the means with its standard error. Since the two samples are independent, the variances **add up** (2.3.3):

$$t=\frac{\bar x_{\text{shop}}-\bar x_{\text{social}}}{\sqrt{\dfrac{s_{\text{shop}}^2}{n_{\text{shop}}}+\dfrac{s_{\text{social}}^2}{n_{\text{social}}}}}.$$

This is **Welch's test**, which does not require the two groups to have the same variance (it is the version to use by default; the older Student's test with equal variances is less safe). Here, the difference of the means is \$25.8 and its standard error \$4.64, hence $t=25.8/4.64\approx5.565$. In practice, a single `scipy` instruction does the calculation:


```python
shop = df.loc[df["channel"] == "Shop", "amount"]
social = df.loc[df["channel"] == "Social", "amount"]
res = stats.ttest_ind(shop, social, equal_var=False)     # equal_var=False: Welch's test
print(round(res.statistic, 3), f"{res.pvalue:.1e}", round(res.df, 1))
```
<!--output-->
```text
5.565 8.0e-08 208.4
```

The statistic is $t\approx5.56$ and the p-value is of the order of $10^{-7}$: if the two channels had the same average spending, observing such a large gap would be **almost impossible**. We reject $H_0$.

**A test does not say "by how much".** A tiny p-value says that the effect is *real*, not that it is *large*. A test should always come with a **confidence interval of the difference** and an **effect size**. Here, the 95% CI of the difference is $[16.7,\,34.9]$ dollars and Cohen's $d$ (the gap divided by the pooled standard deviation) is 0.72.


A shop customer spends on average between 17 and 35 dollars more (95% CI). **Cohen's d** (the difference in number of standard deviations) is about 0.7: a "medium to large" effect by the usual conventions (0.2 small, 0.5 medium, 0.8 large).

> 🧪 **What about the skewed distribution?** Student's test assumes means that are roughly normal (which the CLT guarantees for groups of more than a hundred or so observations); it remains correct here. For small, very skewed groups, we test $\log(\text{amount})$ instead, or use a nonparametric test (➕ 3.7). On the logarithmic scale, Welch's test gives $t=6.46$ ($p\approx5\times10^{-10}$): the conclusion holds.


The conclusion is the same. For Website versus Social, $p\approx0.011$: the gap (\$10.5) is also significant at the 5% level, but far less strongly.

**The paired test.** When the two series concern **the same individuals** (before/after), we are not comparing two independent groups: we compute the **difference for each individual** and test whether its mean is zero. Example: 8 parcels whose delivery time was measured before (5, 4, 6, 7, 5, 6, 8, 5 days) and after (4, 4, 5, 6, 5, 5, 6, 4 days) a change of carrier. The differences are 1, 0, 1, 1, 0, 1, 2, 1 (mean 0.875) and the paired test gives $t=3.86$, $p=0.0062$.


The new carrier saves 0.875 days on average ($p\approx0.006$). Ignoring the pairing (as if the groups were independent) would give a much less sensitive test, because we would waste the information that each parcel is compared with itself: here the unpaired test would give $p=0.128$, not significant, instead of 0.006.


### 3.4.4 Test on a proportion

> 💡 **The owner's question.** Historically, the conversion rate was 18%. Out of the last 1,000 visits, 205 led to a purchase (20.5%). Is there a real improvement?

$H_0:p=0.18$ against $H_1:p\neq0.18$. Under $H_0$, the standard error is $\sqrt{p_0(1-p_0)/n}$ (we use the value from $H_0$, not the estimate) and the statistic is

$$z=\frac{\hat p-p_0}{\sqrt{p_0(1-p_0)/n}}=\frac{0.205-0.18}{\sqrt{0.18\times0.82/1000}}=\frac{0.025}{0.01215}\approx2.06.$$

We compare it with the normal distribution (CLT). There is also an **exact** test based on the binomial distribution, with no approximation. The calculation gives $z=2.058$ and $p=0.0396$ with the normal approximation, $p=0.0436$ with the exact test.


The two p-values (0.040 and 0.044) are **just below** 0.05. We reject $H_0$, but only just: this is **moderate** evidence, not overwhelming. A Wilson interval for $p$, [18.1%, 23.1%], narrowly excludes 18%. An honest reading: "there are signs of improvement, to be confirmed with more data".

### 3.4.5 The A/B test: comparing two proportions

This is the most widely used test in web and marketing practice. The owner tries two versions of her product page. Version A (1,000 visitors) brings 120 purchases (12%), version B (1,000 visitors) brings 150 purchases (15%). Is B better?

$H_0:p_A=p_B$. Under $H_0$, the two groups have the same rate, estimated by **pooling** the data: $\hat p=\frac{120+150}{2000}=0.135$. The standard error of the difference is $\sqrt{\hat p(1-\hat p)\bigl(\frac1{n_A}+\frac1{n_B}\bigr)}$ and

$$z=\frac{\hat p_B-\hat p_A}{\sqrt{\hat p(1-\hat p)\bigl(\frac1{n_A}+\frac1{n_B}\bigr)}}=\frac{0.03}{0.01528}\approx1.96,\qquad p=0.0496.$$

The confidence interval of the difference, computed with the unpooled standard error, is $[0.0001,\,0.0599]$.


$p\approx0.0496$: **only just** under the 5% threshold, and the interval of the difference ([0.0, 6 points]) brushes against zero. The conclusion "B is better" is **fragile**. This very common case shows why the 0.05 threshold is not a magic border: 0.0496 and 0.0504 are not two different worlds (we come back to this in 3.5).

### 3.4.6 The chi-squared test: are two categorical variables linked?

> 💡 **The owner's question.** Does the proportion of **satisfied** customers (rating ≥ 4) depend on the sales channel?

We arrange the data in a **contingency table** (counts by channel and by satisfaction):


```python
df["satisfied"] = df["satisfaction"] >= 4
table = pd.crosstab(df["channel"], df["satisfied"])
print(table)
```
<!--output-->
```text
satisfied  False  True 
channel                
Shop           5    109
Social        51     87
Website       45    103
```

$H_0$: channel and satisfaction are **independent**. If that were true, the proportion of satisfied customers would be the same in every channel (and equal to the overall proportion). For each cell, we then compute the **expected count under $H_0$**:

$$E_{ij}=\frac{(\text{total of row }i)\times(\text{total of column }j)}{\text{grand total}}.$$

The chi-squared statistic measures the gap between observed ($O_{ij}$) and expected counts:

$$\chi^2=\sum_{i,j}\frac{(O_{ij}-E_{ij})^2}{E_{ij}}.$$

Under $H_0$, it follows a chi-squared distribution with $(\text{rows}-1)(\text{columns}-1)$ degrees of freedom. The larger the gaps, the larger $\chi^2$.


```python
from scipy.stats import chi2_contingency

chi2, p, dof, expected = chi2_contingency(table)
print(round(chi2, 2), dof, f"{p:.1e}")
```
<!--output-->
```text
38.4 2 4.6e-09
```

The proportions of satisfied customers are 95.6% in the shop, 63.0% on Social and 69.6% on the website. In the shop, there are **109 satisfied customers out of 114** (96%), whereas we would expect about 85 if the channel had no effect (24 more than expected); on Social, only 63% (87 out of 138). The statistic is $\chi^2\approx38$ for 2 degrees of freedom: $p\approx5\times10^{-9}$. We reject independence. **Cramér's V** (0 = independence, 1 = perfect link) is 0.31: a link of medium strength. (Careful: the shop has no delivery time, which probably explains much of the gap; association is not causation.)

> ⚠️ **Condition of validity.** The chi-squared approximation is reliable if **all the expected counts are at least 5**. Otherwise, use Fisher's exact test (`scipy.stats.fisher_exact` for a 2×2 table).

### 3.4.7 How do you choose your test?

| Question | Data | Test |
|---|---|---|
| Is the mean equal to $\mu_0$? | 1 quantitative variable | one-sample Student |
| Do two independent groups have the same mean? | quantitative × 2 groups | **Welch** |
| Before/after on the same individuals? | paired quantitative | paired Student |
| More than 2 groups? | quantitative × $k$ groups | ANOVA (`f_oneway`) or Kruskal-Wallis (➕ 3.7) |
| Is the proportion equal to $p_0$? | 1 binary variable | z (or exact binomial) |
| Are two proportions equal? (A/B) | binary × 2 groups | two-proportion z, or chi-squared |
| Are two categorical variables linked? | categorical × categorical | **chi-squared** (or Fisher) |
| Are two quantitative variables linked? | quantitative × quantitative | correlation test (`pearsonr`, `spearmanr`) |

> ✅ **Key takeaways (hypothesis tests).**
>
> - Set $H_0$ ("nothing is going on"), $H_1$, $\alpha$; compute a test statistic and its **p-value**; reject if $p<\alpha$.
> - Two errors: **type I** (false positive, probability $\alpha$) and **type II** (false negative, probability $\beta$). Power $=1-\beta$.
> - "Not rejecting" ≠ "accepting". A small p-value says that the effect is *real*, not that it is *large*: always give the **CI** of the effect and an **effect size**.
> - Student (one mean), **Welch** (two means), paired, z (proportions), **chi-squared** (two categorical variables).
> - A two-sided test at 5% amounts to checking whether 0 (or the value under $H_0$) is in the 95% CI.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.4, exercises 3.6 to 3.8.


## 3.5 p-values, power and multiple testing

In 3.4, we *used* the p-value. Now let us see how not to misuse it. This is the section that will save you the most real mistakes: a good share of the published "discoveries" that fail to replicate come from what we are about to see.

### 3.5.1 What the p-value really is

> 📐 **Definition.** The **p-value** is the probability, computed **assuming $H_0$ is true**, of getting a test statistic **at least as extreme** as the one observed.

$$p=P\bigl(\text{result as extreme or more so}\ \big|\ H_0\bigr).$$

Notice the direction of the conditioning: it is $P(\text{data}\mid H_0)$ and **not** $P(H_0\mid\text{data})$. We saw in 2.1 that **reversing a condition is the classic mistake**.

To get a feel for it, nothing beats building a world where $H_0$ is true and looking at the p-values you get. Let us simulate 10,000 Student's tests on two groups of 30 individuals **drawn from the same distribution** (so there is no real difference). Result: 4.86% of the p-values are below 0.05, 1.03% below 0.01, and 50.1% below 0.5; their mean is 0.499.


When $H_0$ is true, **the p-value follows a uniform distribution on $[0,1]$**: 5% of tests give $p<0.05$, 1% give $p<0.01$, and so on. That is exactly what "level $\alpha=5\%$" means: **one test in twenty cries wolf** when there is nothing there. This is not a flaw of the test, it is its definition.

And when $H_0$ is **false**? With a real effect ($d=0.8$), 86.5% of tests give $p<0.05$, and the p-values crowd toward 0: in 10 bins of width 0.1, the histogram under $H_0$ is flat (980, 1,008, 1,028, 1,006, 991, 985, 1,036, 964, 1,024, 978), whereas under $H_1$ it is piled up on the left (9,248, 419, 160, 62, 47, 25, 16, 9, 7, 7).


Under $H_0$, the histogram is **flat**; under $H_1$, it is piled up on the left. This is a valuable diagnostic tool: if you test thousands of variables and the histogram of your p-values is flat, there is probably **nothing** to find.

### 3.5.2 What the p-value is not

> ⚠️ **Five common misreadings.** A p-value of 0.03 does **not** mean:
>
> 1. that $H_0$ has a 3% chance of being true;
> 2. that $H_1$ has a 97% chance of being true;
> 3. that the effect is **large** or **important**;
> 4. that you would get $p<0.05$ again if you redid the study (**reproducibility** depends on power);
> 5. that you have a 3% chance of being wrong when you reject $H_0$.

**Point 5 deserves a demonstration**, because its consequences are serious. The real risk of being wrong when you reject depends on the **proportion of hypotheses that are true** to begin with: here again are Bayes' formula from section 2.1 and the base rate fallacy!

> 💡 **Example.** The owner tests 1,000 ideas for improvement (the color of a button, the wording of a promotion, the order of the products…). Realistically, only **10%** have a real effect (100 good ideas, 900 useless ones). Her test has a level of $\alpha=5\%$ and a power of 80%.
>
> - Good ideas detected: $100\times0.80=80$.
> - Useless ideas wrongly "detected": $900\times0.05=45$.
> - In total, 125 "significant" results, of which **45 are false positives**.

$$P(\text{false discovery}\mid\text{significant})=\frac{45}{125}=36\%.$$

More than one "significant" result in three is false, even though $\alpha$ is only 5%! It is the same mechanism as the fraud alert in 2.1.6. This is why we demand stronger evidence for hypotheses that are implausible to begin with ("extraordinary claims require extraordinary evidence").

### 3.5.3 Statistical significance ≠ practical importance

With enough data, **any** difference, however ridiculous, becomes "significant". An extreme example: two versions of a page have conversion rates of 20.00% and 20.10%, measured on 10 million visitors each. The two-proportion test gives $z=5.58$ and $p=2.3\times10^{-8}$: the gap is highly "significant", although the gain is only **0.1 percentage points**.


The p-value is tiny, but the gain is **0.1 points** of conversion. Is it useful? That depends on the cost of the change, not on the p-value. **Always report the effect size and its confidence interval**, never just "$p<0.05$".

### 3.5.4 Power: knowing whether you can see what you are looking for

> 💡 **Intuition.** A test is like a metal detector. A weak detector gives no signal for a small object buried deep: **no signal does not prove there is no object**. **Power** $1-\beta$ is the probability that the test detects an effect (of a given size) **if it really exists**.

Power depends on four things that are linked together:

| Factor | If it... | ...then power |
|---|---|---|
| **Effect size** | grows | increases |
| **Sample size** $n$ | grows | increases |
| **Spread** of the data | shrinks | increases |
| **Level** $\alpha$ | is relaxed (0.10 instead of 0.05) | increases (at the price of more false positives) |

**Back to our A/B test in 3.4.5** (12% versus 15%, 1,000 visitors per version). What was the power of that experiment? Under $H_1$ with $p_A=0.12$ and $p_B=0.15$, the standard error of the difference is $\sqrt{\frac{0.12\times0.88}{1000}+\frac{0.15\times0.85}{1000}}=0.01527$, and the test statistic is centered on $0.03/0.01527\approx1.965$. Power is therefore the probability that this statistic exceeds 1.96:

$$\text{power}=P\bigl(Z>1.96-1.965\bigr)\approx0.50.$$

The exact calculation gives 0.502, and a simulation of 10,000 identical experiments finds 0.495: the formula is right.


Power was only **50%**: even if B really is 3 points better, the experiment had only **one chance in two** of detecting it. The "only just significant" result was therefore as much luck as information. An undersized test is a gamble.

**Sizing the experiment before launching it.** Fix the smallest effect of interest (here +3 points), $\alpha=5\%$ and the desired power (80% is customary), then compute $n$:

$$n\ \text{per group}=\frac{(z_{1-\alpha/2}+z_{1-\beta})^2\,\bigl[p_1(1-p_1)+p_2(1-p_2)\bigr]}{(p_2-p_1)^2}.$$


| Effect to detect | 12% → 17% | 12% → 15% | 12% → 14% | 12% → 13% |
|---|---|---|---|---|
| Visitors per version | 775 | 2,033 | 4,435 | 17,166 |

To detect 3 points with 80% power, you need **about 2,000 visitors per version**, twice what the owner had. To detect 1 point, you need **more than 17,000**. The $1/\text{effect}^2$ law is merciless: dividing the effect by 3 multiplies the requirement by about 9.

![Left: power of an A/B test as a function of the number of visitors, for three effect sizes. Right: if you "peek" at the results more and more often and stop as soon as p < 0.05, the false positive rate explodes (under H₀).](figures/ch03-power.png)

> ⚠️ **Stopping early (*peeking*).** In an online experiment, it is very tempting to look at the results every day and stop as soon as $p<0.05$. The right-hand figure shows what happens: by looking 20 times, **the false positive rate goes from 5% to about 25%**, even though there is *no* real effect. Rule: **fix the sample size in advance and conclude only at the end** (or use sequential methods designed for this).

### 3.5.5 Multiple testing: the trap of endless comparisons

> 💡 **Intuition.** If you roll a die 20 times, you will almost surely get a 6 somewhere. If you run 20 tests at 5%, there are nearly two chances in three that at least one of them will be "significant" by pure luck.

Let us reason as in 2.1.4 ("at least one"): if the 20 tests are independent and all the null hypotheses are true, the probability of getting **at least one false positive** is

$$1-(1-\alpha)^m=1-0.95^{20}\approx0.64.$$

| Number of tests $m$ | 1 | 5 | 10 | 20 | 50 | 100 |
|------------------------------------|-----|-----|-----|-----|-----|-----|
| $P(\text{at least one false positive})$ | 0.050 | 0.226 | 0.401 | 0.642 | 0.923 | 0.994 |


With 100 tests, it is almost certain (99.4%). As soon as you test several variables, segments or metrics, you have to take this into account. It is exactly what happens when people "dig" through a dataset: they look at 40 subgroups and report the one that stands out ("women aged 25 to 34 buy more on Thursdays").

**The classic corrections.** We test $m$ null hypotheses, with p-values $p_1,\dots,p_m$.

- **Bonferroni**: reject $H_i$ if $p_i<\alpha/m$. Simple and very cautious (the **FWER**, the probability of at least one false positive, stays ≤ $\alpha$), but it loses a lot of power when $m$ is large.
- **Holm**: sorts the p-values and applies the thresholds $\alpha/m,\ \alpha/(m-1),\dots$; **always** at least as powerful as Bonferroni, with the same guarantee. The one to prefer.
- **Benjamini–Hochberg (BH)**: no longer controls the risk of *a single* false positive, but the **proportion of false discoveries** among the rejections (the **FDR**, *false discovery rate*). Less strict, much more powerful. Ideal for exploration (screening hundreds of variables).

> 📐 **The Benjamini–Hochberg procedure.** Sort the p-values: $p_{(1)}\le\dots\le p_{(m)}$. Find the largest $k$ such that $p_{(k)}\le\dfrac km\,\alpha$. Reject the hypotheses corresponding to $p_{(1)},\dots,p_{(k)}$.

Let us put them to the test in a realistic simulation: the owner compares 100 product categories between two periods. Among them, **10** have really changed (effect $d=1$) and **90** have not moved. Each comparison uses 40 observations per period. The results are:

| Method | Discoveries | True | False |
|---|---|---|---|
| No correction ($p<0.05$) | 12 | 9 | 3 |
| Bonferroni | 7 | 7 | 0 |
| Holm | 7 | 7 | 0 |
| Benjamini-Hochberg | 9 | 9 | 0 |


How to read this (for this seed): without correction, we "discover" 12 effects, of which **3 are false alarms** (out of 90 null hypotheses, we expect about 4.5 false positives at 5%). Bonferroni and Holm keep only 7, **all true**, but at the cost of having **missed** 3 real effects. Benjamini-Hochberg finds 9 real ones with no false ones here; by construction, it only guarantees that on average the share of false discoveries stays below 5%. The trade-off is clear: the stricter the correction, the fewer mistakes you make, but the more real effects you miss.

> ✅ **Which one in practice?**
> - An important decision, few hypotheses, a costly false positive (launching a product, a treatment): **Holm** (or Bonferroni).
> - Exploring many hypotheses, where the candidates will be checked afterward: **Benjamini-Hochberg**.
> - Best of all: **decide in advance** which question or questions you will test. An exploratory analysis is a source of hypotheses, not a proof.

### 3.5.6 Good practice, in ten lines

1. Write down $H_0$, $H_1$, $\alpha$ and the analysis plan **before** looking at the data.
2. Size the sample for a power of at least 80%.
3. Do not stop as soon as $p<0.05$ (*peeking*).
4. Count **all** the tests you ran, not only the ones that "work", and correct if necessary.
5. Report the **effect size** and a **confidence interval**, not only the p-value.
6. Distinguish statistical significance from practical importance.
7. Do not say "accept $H_0$": say "not enough evidence".
8. Be wary of a "just significant" result (0.04): it is fragile.
9. Clearly mark what is **exploratory** and what is **confirmatory**.
10. Redo the experiment if the decision is important: **replication** is the best evidence.

> ✅ **Key takeaways (p-values, power, multiple testing).**
>
> - $p=P(\text{data as extreme}\mid H_0)$. Under $H_0$, it is **uniform** on $[0,1]$; 5% of tests give $p<0.05$ by chance.
> - It is neither $P(H_0\mid\text{data})$ nor the size of the effect. The false discovery rate depends on the proportion of true hypotheses (Bayes).
> - **Power** $=1-\beta$: depends on the effect, on $n$, on the spread and on $\alpha$. Size the experiment beforehand: $n\propto1/\text{effect}^2$.
> - **Multiple testing**: $1-(1-\alpha)^m$; correct with **Holm** (FWER) or **Benjamini-Hochberg** (FDR). No *peeking*, no *p-hacking*.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercises 3.9 and 3.10.


## 3.6 ➕ Going further: surveys and sampling

> 🧭 **Optional section.** This whole chapter assumes that the sample is "drawn at random from the population". But **how** do you get such a sample, and what happens when it is not random? Survey theory answers these questions, which are essential for a satisfaction survey, a market study, or any dataset whose collection you do not control.

### 3.6.1 Selection bias: the worst enemy

> 💡 **A lesson from history.** In 1936, the magazine *Literary Digest* predicted Roosevelt's defeat in the American election, based on more than **2 million** replies to its questionnaire. Roosevelt was reelected by a wide margin. At the same time, a young polling institute, with a sample of only about 50,000 people but better chosen, had predicted the victory. The magazine had drawn on its subscribers, telephone directories and car owners: people **better off than the average** voter. No amount of data will fix a sample that **does not represent** the population.

This is the central lesson of this section: **sample size reduces variance, not bias.** A million badly chosen observations give a result that is precise… and wrong.

The most common forms of bias:

| Bias | Mechanism | Example for the shop |
|---|---|---|
| **Selection** | the recruitment method favors certain profiles | email survey: only customers already signed up to the newsletter answer |
| **Nonresponse** | those who answer differ from those who do not | only very happy (or very angry) customers answer |
| **Survivorship** | we observe only those "who remain" | analyzing only customers who are still active overestimates satisfaction |
| **Coverage** | part of the population is not in the database | an online survey ignores customers without Internet access |

### 3.6.2 Simple random sampling

In a **simple random sample** (SRS), every individual in the sampling frame has the **same probability** of being chosen, and all groups of $n$ individuals are equally likely. This is the model behind everything we have done. The estimator of the mean is $\bar x$; when we draw **without replacement** from a population of finite size $N$, the standard error is corrected by the **finite population factor**:

$$\operatorname{SE}(\bar x)=\frac{\sigma}{\sqrt n}\sqrt{1-\frac nN}.$$

If you survey a large share of the population ($n/N$ not negligible), uncertainty falls faster. If $n\ll N$ (the usual case), the factor is almost 1: **what counts is $n$, not the fraction surveyed**. That is why polling 1,000 people works just as well for a country of 10 million inhabitants as for a city of 100,000.

**The margin of error of a survey.** For a proportion estimated at $\hat p$ with $n$ people, the 95% margin of error is $1.96\sqrt{\hat p(1-\hat p)/n}$. It is largest for $\hat p=0.5$, which gives the **rule to remember**: $\text{margin}\approx\dfrac{1}{\sqrt n}$.

| Size $n$ | 100 | 400 | 1,000 | 2,500 | 10,000 |
|---|---|---|---|---|---|
| Maximum margin of error | ±9.8 points | ±4.9 points | ±3.1 points | ±2.0 points | ±1.0 point |
| Rule $1/\sqrt n$ | ±10.0 | ±5.0 | ±3.2 | ±2.0 | ±1.0 |


With 1,000 people: ±3.1 points. To get ±1 point, you need nearly 10,000. That is why national polls usually stop at around 1,000 to 2,000 people. And this margin covers only the **sampling error**: it says nothing about selection bias or nonresponse, which are often larger.

### 3.6.3 Stratified sampling

> 💡 **Intuition.** If the population is made up of groups that are **homogeneous within themselves but different from one another** (the sales channels!), it is a pity to let chance decide how many of each group end up in the sample. So we **divide** the population into **strata** and draw a random sample **within each stratum**, in proportion to its size. This guarantees a faithful representation, and we gain precision.

**The stratified estimator** weights the stratum means by their share of the population: $\bar x_{\text{strat}}=\sum_h W_h\bar x_h$ with $W_h=N_h/N$.

Let us show the gain by simulation. The shop's customer database holds 10,000 people spread over three channels (4,000, 3,500 and 2,500 customers), whose average spending differs clearly. The true average spending of this population is \$56.4. We draw a sample of 200 customers 5,000 times, first at random from the whole database (SRS), then stratifying by channel (80 customers from Social, 70 from the website, 50 from the shop). In both cases, the mean of the estimates is \$56.39; the standard error is \$2.46 for the SRS and \$2.36 for the stratified estimator (8.1% less variance).


Both estimators are **unbiased** (their mean lands on the true value), but the stratified estimator is **more precise**: its standard error (\$2.36) is about 4% lower than that of the SRS (\$2.46), or 8% less variance. The gain is modest here because the differences between channels, though real, remain small compared with the spread *within* each channel. It would be much larger if the strata were very different from one another.

> 📐 **Why it works: decomposing the variance.** The total variance splits into variance **between** strata and variance **within** strata: $\sigma^2=\sigma^2_{\text{between}}+\sigma^2_{\text{within}}$. In an SRS, the random makeup of the sample brings in the uncertainty linked to the variance *between* strata. Stratification **fixes** this makeup, and only the *within* variance remains: the variance of the estimator falls by exactly the "between" share.

**Neyman allocation.** We can go further: instead of allocating in proportion to size, we survey **more** people in the **more heterogeneous** strata (those with a large standard deviation): $n_h\propto N_h\sigma_h$. Here, the shop is the most spread out (the standard deviation of its spending is higher in absolute terms): it would pay to oversample it a little.

### 3.6.4 Other sampling designs

| Design | Principle | Advantage | Drawback |
|---|---|---|---|
| **Systematic** | one individual every $k$ in the list | simple | bias if the list has a periodic pattern |
| **Cluster** | draw whole groups (stores, classes), then survey the entire group | cheap (less travel) | less precise (individuals in a cluster resemble one another) |
| **Multistage** | draw clusters, then individuals within the clusters | practical for very large populations | more complex error calculation |
| **Quota** | fill quotas (age, sex…) without random selection | fast, cheap | no rigorous theory of error |
| **Convenience** | take whoever is available | very easy | **uncontrollable bias** |

Random designs (SRS, stratified, cluster) let you **quantify** the uncertainty; quota and convenience designs do not. One more reason to be wary of social media "polls".

### 3.6.5 Correcting a biased sample: weighting

You do not always choose your sample. The owner sends a satisfaction questionnaire to all her customers; the **replies are unevenly distributed**: shop customers answer very little (they do not leave an email address), those from social media a lot. Among the 300 replies: 150 from the Social channel, 120 from the website and 30 from the shop, whereas the real customer base is split 40% / 35% / 25%.

If we naively average the 300 replies, the shop is **underrepresented** (10% instead of 25%). But shop customers are also the most satisfied: so we **underestimate** overall satisfaction. The solution is to **weight** each reply by $w=\dfrac{\text{share of the population}}{\text{share of the sample}}$ (*post-stratification*). The satisfaction rates by channel are those of 3.4.6 (63%, 70% and 96%). The weights are $0.40/0.50=0.8$ for Social, $0.35/0.40=0.875$ for the website and $0.25/0.10=2.5$ for the shop.

- **Naive mean**: $\dfrac{150\times0.63+120\times0.70+30\times0.96}{300}=\dfrac{207.3}{300}\approx0.691$.
- **Weighted mean** (each channel counts for its true share): $0.40\times0.63+0.35\times0.70+0.25\times0.96=0.737$.


The naive mean (about 69%) underestimates the true value (73.7%); weighting corrects the error. Each reply from the shop "counts as" 2.5 replies (weight 2.5) and each reply from the Social channel as 0.8. (This correction is valid only if, **within each channel**, those who answered and those who did not are comparable: weighting corrects **observable** imbalances, not the ones you do not measure.)

> ✅ **Key takeaways (surveys).**
>
> - **Size does not correct bias** (*Literary Digest*); what counts is the quality of the selection.
> - SRS: margin of error $\approx1/\sqrt n$ (±3 points for 1,000 people), independent of the population size if the population is large.
> - **Stratification**: draw within each group, in proportion; estimator $\sum W_h\bar x_h$, more precise than the SRS when the strata differ.
> - Cluster, quota and convenience designs: less precise, or without a theory of error.
> - An unbalanced sample is corrected by **weighting** ($w=$ population share / sample share), provided people are comparable within the groups.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.11.


## 3.7 ➕ Going further: nonparametric methods

> 🧭 **Optional section.** The tests of 3.4 (Student, Welch) assume, at least approximately, that means follow a normal distribution. **Nonparametric** (or *distribution-free*) methods avoid assuming a particular shape. They are valuable for small samples, ordinal variables (ratings from 1 to 5) or very skewed data full of extreme values.

### 3.7.1 Replacing values with their ranks

> 💡 **Intuition.** Instead of working on the values, we **sort** them from smallest to largest and work on their **ranks** (1st, 2nd, 3rd…). An extreme value of 1,000,000 simply has the rank "last": it can no longer distort the result. Ranks lose a little information (the size of the gaps), but gain considerable **robustness**.


For six orders of 12, 15, 14, 10, 13 and 40 dollars, the ranks are 2, 5, 4, 1, 3 and 6: the extreme value (40) simply gets rank 6, the same as it would have had if it were 16.

### 3.7.2 The Mann-Whitney test (two independent groups)

This is the nonparametric counterpart of Welch's test. We pool the two groups, rank all the values, then check whether the ranks of one group are systematically higher than those of the other.

> 💡 **A very telling interpretation.** The statistic $U/(n_1n_2)$ is the probability that an observation drawn at random from group A **exceeds** an observation drawn at random from group B. A value of 0.5: no difference; close to 1: A dominates B. (It is also the **AUC** of volume II.)

**A case where Student's test gets it wrong.** Two small groups of 6 orders: 12, 15, 14, 10, 13 and 40 dollars on one side, 9, 8, 11, 10, 7 and 12 dollars on the other (means of 17.3 and 9.5 dollars). In the first, one customer spends an exceptional amount. Welch's test gives $p=0.15$, Mann-Whitney $p=0.02$.


Almost **all** the customers in the first group spend more than those in the second; the 40 alone inflates the variance and drowns the effect in Student's test ($p\approx0.15$, not significant). The Mann-Whitney test does see the systematic dominance of group A ($p\approx0.02$, significant). This is the power that robustness gains you when data are "dirty".

**On our 400 orders** (shop versus Social), a single `scipy` instruction is enough:


```python
u = stats.mannwhitneyu(shop, social)        # amounts for the two channels (3.4.3)
print(u.statistic, f"{u.pvalue:.1e}")
```
<!--output-->
```text
11246.0 4.4e-09
```

A shop order exceeds a Social order in 71.5% of the pairs compared ($U/(n_1n_2)=11{,}246/(114\times138)=0.715$; $p\approx4\times10^{-9}$). The conclusion is the same as with Welch's test, with a more intuitive interpretation.

### 3.7.3 Other rank tests

| Situation | Parametric test | Nonparametric counterpart |
|---|---|---|
| 2 independent groups | Welch | **Mann-Whitney** (`mannwhitneyu`) |
| 2 paired series | paired Student | **Wilcoxon** signed-rank (`wilcoxon`) |
| $k>2$ groups | ANOVA (`f_oneway`) | **Kruskal-Wallis** (`kruskal`) |
| Correlation | Pearson | **Spearman** / **Kendall** (`spearmanr`, `kendalltau`) |


On our 400 orders, these tests give: Wilcoxon on the 8 parcels of 3.4.3, $p=0.031$; ANOVA on the three channels, $p=3.4\times10^{-7}$, and Kruskal-Wallis, $p=9.4\times10^{-9}$; correlation between delivery time and satisfaction: Pearson $-0.532$, Spearman $-0.511$, Kendall $-0.437$ (p-values that round to 0). For satisfaction (a rating from 1 to 5, hence **ordinal**), Spearman and Kendall are more appropriate than Pearson. In all three cases, the link between delivery time and satisfaction is highly significant.

> ✅ **When should you go nonparametric?** Ordinal data; small samples ($n<20$) that do not look normal; extreme values you do not want to delete. If the data really are normal, Student's test is slightly more powerful (by around 5%): nonparametric methods are a **cheap insurance policy**.

### 3.7.4 Permutation tests: the simplest idea in statistics

> 💡 **Intuition.** $H_0$ says: "the channel has no effect on the amount". If that is true, the "shop" or "Social" label stuck on an order is **arbitrary**: we could have swapped it with any other. So let us **shuffle** the labels at random, recompute the difference of the means, and start again thousands of times. This gives us the **distribution of the difference when $H_0$ is true**, with no assumption about the distribution of the data. The p-value is the frequency of shuffles that give a difference at least as large as the one observed.


On our data, with 20,000 shuffles, not one reaches the observed difference of \$25.8: the largest difference obtained by chance is much smaller. We therefore bound the p-value above by $1/20{,}001\approx5\times10^{-5}$ (the "+1" avoids declaring p = 0). Now let us do the same on the small experiment with 6 + 6 orders, where we can even list all the possible permutations: there are 924 of them, and the exact p-value is 0.0173.


There are $\binom{12}{6}=924$ ways of splitting the 12 values into two groups (a nod to 1.6!); the p-value is the proportion of these 924 splits whose gap between means is at least as large as the one observed. The test is **exact** and needs no assumption. It is very flexible: you can apply it to **any statistic** (median, ratio, correlation), like the bootstrap.

### 3.7.5 Testing for normality

How do you know whether the normality assumption of Student's test is reasonable? Two tools.

**The quantile-quantile plot (QQ plot)**: compare the quantiles of the data with those of a normal distribution; if the points follow the line, the data are normal. **The Shapiro-Wilk test**: $H_0$ = "the data are normal". On our amounts, it clearly rejects normality ($p=3\times10^{-18}$); on their logarithm, it does not reject ($p=0.846$, and the Kolmogorov-Smirnov test gives $p=0.879$, a slightly optimistic value because the mean and standard deviation were estimated from the same data).


The raw amount is **clearly not normal** ($p\approx10^{-18}$), whereas its logarithm is perfectly compatible with normality (no rejection: $p\approx0.85$), which confirms the **log-normal** structure seen in 3.1.5. The **Kolmogorov-Smirnov test** compares the observed cumulative distribution function with that of a given distribution (or two samples with each other).

> ⚠️ **Pitfall: testing for normality is not always useful.** With a lot of data, these tests reject normality for tiny deviations of no consequence; with little data, they detect nothing. Rely above all on **charts** and on the **CLT**: the normality of the **mean** (which is what matters for Student) is guaranteed as soon as $n$ is large, even if the data are not normal.

> ✅ **Key takeaways (nonparametric).**
>
> - Working on **ranks** makes a method robust to extreme values and applicable to ordinal data.
> - **Mann-Whitney** (2 groups), **Wilcoxon** (paired), **Kruskal-Wallis** ($k$ groups), **Spearman/Kendall** (correlation).
> - **Permutation test**: shuffle the labels to build the distribution of the statistic under $H_0$; valid for any statistic.
> - **Shapiro-Wilk** and **Kolmogorov-Smirnov** test a distribution, but prefer charts and the CLT.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.12.


## Chapter 3 summary

You can now:

- **describe** a dataset (location, spread, shape, relationships) and **always draw before calculating**;
- **estimate** a parameter (moments, maximum likelihood), judge an estimator by its bias and variance, and explain why we divide by $n-1$;
- **quantify uncertainty** with confidence intervals (Student, Wilson, bootstrap), without misreading them;
- **test** a hypothesis (Student, Welch, proportions, A/B, chi-squared) while distinguishing significance from practical importance;
- **size** an experiment (power), and **avoid false positives** (multiple testing, *peeking*);
- (optionally) **sample** properly and use **distribution-free** methods.

Chapter 4 changes register: after the theory, **hands-on code**. Python, R, algorithms, NumPy, pandas, visualization: these are the tools that will let you apply everything you have just learned to real data.

> 📒 **Practice.** The volume I workbook (chapter 3) gathers seven guided applications on the dataset of 400 orders and twelve solved exercises, from hand calculation to synthesis.


---

# Chapter 4: Programming

> "Mathematics tells you **what** to compute.
> Programming lets you compute it on **a million rows**."

So far, we have used code as a checking tool. This chapter takes code **seriously**: it is what turns your ideas into reproducible results. You do not need to have programmed before: we start from zero. If you already program, skim the first sections and take your time over NumPy, pandas and visualization.

## The path through this chapter

- **4.1 Python**: the language of this book, from variables to functions, with a small complete program (a cash register receipt).
- **4.2 R**: the other great language of statistics; we redo the same analyses to compare.
- **4.3 Algorithms and data structures**: stacks, queues, dictionaries, recursion, sorting, searching. Thinking like a computer scientist.
- **4.4 NumPy and pandas**: the two libraries that turn Python into a data analysis tool.
- **4.5 Visualization**: choosing the right chart and drawing it cleanly, with matplotlib, pandas, seaborn and ggplot2.
- ➕ **Going further**: object-oriented programming, clean code and tests (4.6); other languages (4.7); algorithmic complexity (4.8).
- The chapter **summary**; the **applications and solved exercises** are in the volume's **workbook**.

> 💡 **How to work with this chapter.** *Type* the code yourself instead of copying it: it is the only way to learn to program. Change it, break it, look at the error messages. They are your friends: an error message read carefully almost always tells you where the problem is. To run Python code, you can use a Jupyter notebook (section 6.2) or simply a terminal with the `python` command. In this chapter, code is the subject, so it stays visible, but **in small pieces**, always introduced and commented. The complete programs and the longer studies are in the workbook (chapter 4).

> 📦 **The data file.** In chapter 3, we built a table of 400 orders. It has been saved in the file `data/orders.csv`, supplied with the book (it is the output of `df.to_csv("data/orders.csv", index=False)` applied to the table from 3.1.2). We will use it throughout this chapter, and again in chapter 5 (SQL).


## 4.1 Python fundamentals

> 💡 **Intuition.** A program is a **cooking recipe** written for a very obedient cook with no common sense at all: it does *exactly* what you write, at breakneck speed, without ever getting tired, and without ever guessing what you meant. Learning to program means learning to write unambiguous recipes. Python is an excellent choice for this: its recipes read almost like sentences.

In this section, we start from zero and finish with a **complete program**: a shop's cash register receipt. Each idea follows the same rhythm as in the rest of the book: an image, an example worked by hand, then a short piece of code and its real output.

> 🧭 **Read this section in order.** If you already program, read only the headings and the ⚠️ boxes, then go to the small final program (4.1.10) to check that everything looks familiar.

### 4.1.1 Why Python, and how to run it

Python is free and readable, and it has thousands of libraries for data (NumPy, pandas, SciPy, matplotlib…, which we will meet in 4.4 and 4.5). It is the most widely used language in data science, and the one used for the examples in this book.

There are three ways to run Python code:

1. **Interactively**, by typing `python` in a terminal: you write a line, you see the result immediately. Ideal for trying things out.
2. **In a file** `my_program.py`, run with `python my_program.py`. Ideal for keeping and replaying your work.
3. **In a Jupyter notebook** (section 6.2): code cells mixed with text. Ideal for exploring and telling a story.

The very first program everyone writes:

```python
print("Hello, shop!")
print(2 + 3 * 4)
```
<!--output-->
```text
Hello, shop!
14
```

The `print` function displays whatever you give it. The second line shows that Python follows the usual order of operations: $3\times 4$ first, then $+2$, which makes 14.

> 💡 **Comments.** Everything after a `#` on a line is ignored by Python: it is a note for the human reader (you, six months from now). A good comment explains **why**, not **what**.

### 4.1.2 Variables and types

A **variable** is a label stuck on a value. The instruction `price = 12.5` reads: "stick the label `price` on the value 12.5". It is **not** a mathematical equality: on the right we compute, on the left we name.

The four basic types:

| Type | Python name | Example | What it is for |
|---|---|---|---|
| Integer | `int` | `3` | counting (items, days) |
| Decimal | `float` | `12.5` | measuring (prices, weights); **separator: the point** |
| Text | `str` | `"bowl"` | names, labels |
| Boolean | `bool` | `True`, `False` | true or false |

**Worked by hand.** The owner sells 3 bowls at \$12.50 before tax. The total before tax is $3\times12.5=37.5$ dollars. With 19% tax: $37.5\times1.19=44.625$ dollars, which is \$44.63 if you round "as at school" (halves go up). Let us have Python do it:

```python
quantity, price_before_tax = 3, 12.5
total_with_tax = quantity * price_before_tax * 1.19
print("total with tax:", total_with_tax)
print("rounded       :", round(total_with_tax, 2))
print(type(quantity), type(price_before_tax), type("bowl"), type(True))
```
<!--output-->
```text
total with tax: 44.625
rounded       : 44.62
<class 'int'> <class 'float'> <class 'str'> <class 'bool'>
```

The total matches the calculation by hand, **except for the rounding**: Python prints `44.62` and not 44.63. The reason: 44.625 falls exactly halfway between 44.62 and 44.63, and `round` sends such cases to the **even** digit ("banker's rounding"), hence 44.62. In other cases, it is the binary approximation of decimals (1.5.1) that tips the rounding one way or the other. For exact cents, use the `decimal` module; for a receipt, you can also compute in whole **cents** (integers). Keep this gap in mind: it shows that a program's result should always be **checked** against an independent calculation. Note, finally, that `type(...)` reveals the type of a value: a command you will often use to understand an error.

The arithmetic operators are `+ - * /` and three others that are less well known:

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `**` | power | `2 ** 10` | 1024 |
| `//` | integer division | `17 // 5` | 3 |
| `%` | remainder (modulo) | `17 % 5` | 2 |

For example, $17=3\times5+2$, so `17 // 5` $=3$ and `17 % 5` $=2$; a number is even if its remainder modulo 2 is 0. As for the division `/`, it always gives a `float`: `17 / 5` is $3.4$.


> ⚠️ **Decimals are approximate.** Python (like all languages) stores `float` values in binary, which explains the little surprises like $0.1+0.2\neq0.3$ explained in 1.5.1. Practical consequence: **never write** `a == b` to compare two computed decimals; use `math.isclose(a, b)`. And for amounts of money, round explicitly with `round(x, 2)` when displaying.

### 4.1.3 Text and f-strings

Text (`str`) is written between quotes. You can cut it up, put it in upper case, search it:

```python
name = "  Blue ceramic soup bowl "
print(name.strip().upper())
print(name.strip().replace("Blue", "Green"))
print(len(name.strip()), "ceramic" in name)       # length, presence of a piece of text
print(name.strip().split(" "))                     # cut into a list of words
```
<!--output-->
```text
BLUE CERAMIC SOUP BOWL
Green ceramic soup bowl
22 True
['Blue', 'ceramic', 'soup', 'bowl']
```

To **insert values into a sentence**, the modern method is the **f-string**: put an `f` before the opening quote and the values between curly braces. After the colon, you can set the format.

```python
product, quantity, price = "bowl", 3, 12.5
print(f"{quantity} x {product} at ${price}")
print(f"total: ${quantity * price:.2f}  (tax {0.19:.0%})")      # .2f: 2 decimals; .0%: percentage
```
<!--output-->
```text
3 x bowl at $12.5
total: $37.50  (tax 19%)
```

F-strings are the basis of all the reports and receipts you will write.

### 4.1.4 Collections: lists, tuples, dictionaries, sets

A variable does not have to hold a single value. Python offers four "boxes" for grouping several of them. We study them in more detail in section 4.3 (algorithms and data structures); here are the essentials.

| Collection | Notation | Ordered? | Modifiable? | Duplicates? | Typical case |
|---|---|---|---|---|---|
| **list** | `[1, 2, 3]` | yes | yes | yes | a series of amounts |
| **tuple** | `(1, 2, 3)` | yes | no | yes | a (code, quantity) pair |
| **dictionary** | `{"bowl": 12.5}` | by insertion | yes | unique keys | a catalog: name → price |
| **set** | `{1, 2, 3}` | no | yes | no | the distinct customers |

**Lists.** Positions (**indices**) start at **0**. A negative index counts from the end. **Slicing** `items[a:b]` takes from index `a` included to `b` **excluded**.

```python
amounts = [44.8, 34.5, 88.2, 30.1, 110.1]
print(amounts[0], amounts[-1], amounts[1:4])     # first, last, indices 1 to 3
amounts.append(39.8)                              # adds at the end
print(len(amounts), sum(amounts), max(amounts), min(amounts))
print(sorted(amounts))                            # a sorted copy; the original does not change
```
<!--output-->
```text
44.8 110.1 [34.5, 88.2, 30.1]
6 347.5 110.1 30.1
[30.1, 34.5, 39.8, 44.8, 88.2, 110.1]
```

> ⚠️ **Classic beginner's pitfall: off by one.** In a list of 6 elements, the indices go from 0 to **5**; `amounts[6]` raises an error. And `amounts[1:4]` contains **3** elements (1, 2, 3), not 4. Rule: the length of a slice is `b - a`.

**Tuples** are frozen lists: once created, they can no longer be modified. Perfect for pairs that must not change, such as (product code, quantity).

**Dictionaries** link a **key** to a **value**, like a phone book: you look up by name, not by position.

```python
catalog = {"bowl": 12.5, "cup": 8.0, "tray": 45.0}
catalog["candle"] = 15.9                           # adding an entry
print(catalog["cup"], catalog.get("lamp", "unknown"))   # .get avoids the error
for name, price in catalog.items():
    print(f"  {name:<8} ${price:.2f}")
```
<!--output-->
```text
8.0 unknown
  bowl     $12.50
  cup      $8.00
  tray     $45.00
  candle   $15.90
```

**Sets** forget the order and remove duplicates: exactly what you need to count **distinct** customers.

```python
buyers = ["Leah", "Hugo", "Leah", "Ines", "Hugo", "Leah"]
distinct = set(buyers)
print(len(buyers), "purchases by", len(distinct), "distinct customers")
print(sorted(distinct))              # sorted for a stable display
```
<!--output-->
```text
6 purchases by 3 distinct customers
['Hugo', 'Ines', 'Leah']
```

The display order of a set can change from one run to the next: never rely on it (that is why we passed it through `sorted` to print it).

### 4.1.5 Deciding: conditions

A program must be able to **choose**. The `if` statement runs a block only if the condition is true. In Python, **indentation** (4 spaces) marks the block: it is part of the language's grammar, not a detail of presentation.

Comparisons: `==` (equal), `!=` (different), `<`, `<=`, `>`, `>=`. Combinations: `and`, `or`, `not`.

**Worked by hand.** The shop's delivery rule: *free from \$100, otherwise \$7; and for in-store pickup, always 0.* For an \$80 cart, delivered: \$7. For \$120, delivered: 0. For \$80, picked up: 0.

```python
def shipping_fee(total, store_pickup):
    if store_pickup:
        return 0
    elif total >= 100:
        return 0
    else:
        return 7

print(shipping_fee(80, False), shipping_fee(120, False), shipping_fee(80, True))
```
<!--output-->
```text
7 0 0
```

All three cases match the values found by hand. (We have not talked about **functions** yet: the word `def` will be fully explained in 4.1.7.)

> ⚠️ **`=` and `==`.** A single equals sign **sticks** a label; two equals signs **test** equality. Python actually refuses `if x = 3`, which spares you a great classic mistake of other languages.

### 4.1.6 Repeating: loops

A **loop** repeats a block. Two forms:

- `for element in collection:` runs once for each element (we know how many times).
- `while condition:` runs as long as the condition is true (we do not know how many times).

**Worked by hand.** The owner invests \$1,000 at 5% a year, with compound interest. After one year: $1000\times1.05=1050$. Two years: $1050\times1.05=1102.5$. How many years to **double** it? This is an "until" question: a `while` loop.

```python
capital, years = 1000.0, 0
while capital < 2000:
    capital = capital * 1.05
    years += 1                       # shorthand for years = years + 1
print("doubled in", years, "years:", f"${capital:.2f}")
```
<!--output-->
```text
doubled in 15 years: $2078.93
```

Mathematical check: we want the smallest $n$ such that $1.05^n\ge2$, that is $n\ge\ln 2/\ln1.05\approx14.21$.


The real-valued result (14.21) lies between 14 and 15, so 15 whole years are needed, which is what the loop found.

> ⚠️ **The infinite loop.** If the condition of a `while` never becomes false (here, if we forgot the line `capital = ...`), the program runs forever. In a terminal, `Ctrl+C` stops it. Before running a `while`, ask yourself: *what will make it stop?* (The same question will be asked rigorously for algorithms in 4.3.)

The `for` loop goes through any collection; `range(n)` produces the integers from 0 to $n-1$, and `enumerate` also gives the position:

```python
for i in range(3):
    print("i =", i)
for rank, name in enumerate(["Leah", "Hugo", "Ines"], start=1):
    print(rank, name)
```
<!--output-->
```text
i = 0
i = 1
i = 2
1 Leah
2 Hugo
3 Ines
```

**List comprehensions** are a compact way of writing a loop that builds a list: `[expression for x in collection if condition]`. They read like the mathematical sentence "the set of $f(x)$ for $x$ in… such that…".

```python
amounts = [44.8, 34.5, 88.2, 30.1, 110.1, 39.8, 74.7]
with_tax = [round(a * 1.19, 2) for a in amounts]
large = [a for a in amounts if a > 60]
print(with_tax)
print(large)
print({n: n ** 2 for n in range(1, 6)})      # the same idea for a dictionary
```
<!--output-->
```text
[53.31, 41.05, 104.96, 35.82, 131.02, 47.36, 88.89]
[88.2, 110.1, 74.7]
{1: 1, 2: 4, 3: 9, 4: 16, 5: 25}
```

### 4.1.7 Functions: writing your own tools

A **function** is a named recipe that you can reuse. It receives **parameters**, does a calculation, and **returns** a result with `return`. Without functions, a program soon becomes a long unreadable ribbon; with them, you cut it into bricks that you test separately.

Mathematically, it is the same idea as $f(x)=1.19\,x$: define it once, use it everywhere.

```python
def with_tax(price_before_tax, tax_rate=0.19):
    """Return the price with tax, rounded to the cent."""
    return round(price_before_tax * (1 + tax_rate), 2)

print(with_tax(100))                     # uses the default tax rate: 19%
print(with_tax(100, 0.07))               # 7% tax: we replace the default value
print(with_tax(price_before_tax=50))     # call by name: more readable
```
<!--output-->
```text
119.0
107.0
59.5
```

Three things to remember: (1) the line between triple quotes, the **docstring**, documents the function; (2) `tax_rate=0.19` is a **default** parameter; (3) a function can return **several** values, as a tuple.

```python
def summary(values):
    """Return (minimum, mean, maximum)."""
    return min(values), sum(values) / len(values), max(values)

low, avg, high = summary([44.8, 34.5, 88.2, 30.1, 110.1])
print(f"min = {low}, mean = {avg:.2f}, max = {high}")
```
<!--output-->
```text
min = 30.1, mean = 61.54, max = 110.1
```

> 💡 **Scope.** Variables created *inside* a function exist only in that function (they are said to be **local**). This avoids mix-ups: two functions can each use a variable called `total` without getting in each other's way.

> ⚠️ **Pitfall: the mutable default parameter.** Never write `def f(x, items=[])`: that list is created **only once** and shared by all the calls. Write `items=None`, then `if items is None: items = []`.

Functions can also be **passed** to other functions, which makes for very concise code. Example: sorting orders by a criterion chosen with the `key` argument.

```python
orders = [("Leah", 44.8), ("Hugo", 110.1), ("Ines", 30.1)]
print(sorted(orders, key=lambda o: o[1]))                   # from the smallest to the largest amount
print(sorted(orders, key=lambda o: o[1], reverse=True)[0])  # the largest one
```
<!--output-->
```text
[('Ines', 30.1), ('Leah', 44.8), ('Hugo', 110.1)]
('Hugo', 110.1)
```

`lambda o: o[1]` is a mini-function without a name that returns the second element of the pair.

### 4.1.8 Errors: your best friends

When something goes wrong, Python stops and prints an **error message** (a *traceback*). Read it **from bottom to top**: the last line says *what type of error* and *why*; the lines above say *where*. Here are the errors you will meet most often, triggered on purpose and caught with `try / except` so that we can print them:

```python
def attempt(description, function):
    try:
        function()
    except Exception as e:
        print(f"{description:<20} -> {type(e).__name__}: {e}")

attempt("index out of range", lambda: [44.8, 34.5, 88.2][5])
attempt("missing key", lambda: {"bowl": 12.5}["lamp"])
attempt("division by zero", lambda: 10 / 0)
attempt("text + number", lambda: "total: " + 12.5)
attempt("text to integer", lambda: int("twelve"))
attempt("unknown name", lambda: nonexistent_variable)
```
<!--output-->
```text
index out of range   -> IndexError: list index out of range
missing key          -> KeyError: 'lamp'
division by zero     -> ZeroDivisionError: division by zero
text + number        -> TypeError: can only concatenate str (not "float") to str
text to integer      -> ValueError: invalid literal for int() with base 10: 'twelve'
unknown name         -> NameError: name 'nonexistent_variable' is not defined
```

How to read them:

- `IndexError`: you are asking for an index that does not exist (remember "off by one").
- `KeyError`: the key is not in the dictionary (think of `.get`).
- `ZeroDivisionError`: you cannot divide by zero, in Python or anywhere else.
- `TypeError`: incompatible types have been mixed (text and number).
- `ValueError`: the right type, but a value that cannot be converted.
- `NameError`: the name does not exist (a typo? a variable not created yet?).

**Catching an error wisely.** When you read data typed in by humans, some values are unusable. It is then better to **anticipate** the error than to crash:

```python
entries = ["12.5", "8", "abc", "", "15,9", "45.0"]
valid = []
for s in entries:
    try:
        valid.append(float(s))
    except ValueError:
        print("rejected:", repr(s))
print("valid:", valid)
```
<!--output-->
```text
rejected: 'abc'
rejected: ''
rejected: '15,9'
valid: [12.5, 8.0, 45.0]
```

Notice that `"15,9"` (a decimal comma, as written in much of Europe) is rejected: Python expects a decimal **point**. This is a frequent cause of "broken" data when it comes from a spreadsheet set up for a country that uses the comma.

> 💡 **A debugging method** (to pin above your screen). (1) Read the **last line** of the message. (2) Find the line of code it quotes. (3) Use `print` to show the values and types used at that spot. (4) Reduce the problem to the smallest example that fails. (5) Only then, search for the message on the Internet. Nine times out of ten, steps 1 to 3 are enough.

### 4.1.9 Modules, files and real data

Python does not contain everything, but it can **import** code that has already been written. A **module** is a file of functions; the standard library supplies dozens of them (`math`, `random`, `statistics`, `csv`, `datetime`…), and you install others with `pip` (section 6.3).

```python
import math, statistics
from collections import Counter

print(math.sqrt(144), statistics.mean([2, 4, 4, 4, 5, 5, 7, 9]))
print(Counter("abracadabra"))     # counts the occurrences
```
<!--output-->
```text
12.0 5
Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
```

Let us now read the book's data file, `data/orders.csv`, **without any external library**, using the `csv` module. A CSV file is plain text: one line per order, values separated by commas, with the column names on the first line.

```python
import csv

with open("data/orders.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))     # each line becomes a dictionary
print(len(rows), "orders; first one:", rows[0])
print("type of the amount:", type(rows[0]["amount"]))
```
<!--output-->
```text
400 orders; first one: {'channel': 'Shop', 'amount': '44.8', 'delivery_days': '0', 'satisfaction': '4'}
type of the amount: <class 'str'>
```

The `with` keyword opens the file **and closes it properly** at the end of the block, even if there is an error. Notice that the values are read as **text**: `"44.8"` is not a number! We have to convert it.

```python
amounts = [float(r["amount"]) for r in rows]
print("mean amount:", round(sum(amounts) / len(amounts), 2))

by_channel = {}                           # a dictionary of lists
for r in rows:
    by_channel.setdefault(r["channel"], []).append(float(r["amount"]))
for channel, values in by_channel.items():
    print(f"  {channel:<10} n = {len(values):3d}   mean = ${sum(values) / len(values):.2f}")
```
<!--output-->
```text
mean amount: 60.25
  Shop       n = 114   mean = $74.81
  Website    n = 148   mean = $59.50
  Social     n = 138   mean = $49.01
```

We find the mean amount of \$60.25 computed in chapter 3. We did everything by hand, with loops and dictionaries: this is precisely the work that pandas will do in **one line** in section 4.4. Knowing how to do it "by hand" helps you understand what pandas does for you.

### 4.1.10 A small complete program: the receipt

Let us put everything together. The owner wants a small program that **prints a receipt** for a cart, with the following rules:

- catalog prices are **before tax**;
- a **10% loyalty discount** applies if the subtotal before tax exceeds \$100;
- the **19% tax** applies to the amount after the discount;
- the receipt shows each line, the subtotal, the discount, the tax and the total with tax.

**Worked by hand** for the cart "2 bowls, 1 tray, 3 candles" (prices before tax: bowl 12.5; tray 45; candle 15.9):

- bowls: $2\times12.5=25.00$; tray: $45.00$; candles: $3\times15.9=47.70$;
- subtotal before tax: $25+45+47.7=117.70$ dollars;
- the subtotal exceeds \$100, so there is a $10\%$ discount: $11.77$ dollars, leaving $105.93$ dollars after the discount;
- tax: $105.93\times0.19=20.1267\approx20.13$ dollars;
- total with tax: $105.93+20.13=126.06$ dollars.

The program breaks down into **small functions** that are easy to test. The first two are enough to compute the amounts:

```python
CATALOG = {"bowl": 12.5, "cup": 8.0, "tray": 45.0, "candle": 15.9}
TAX, DISCOUNT_THRESHOLD, DISCOUNT_RATE = 0.19, 100, 0.10

def subtotal(cart):
    """cart: list of (product, quantity) pairs."""
    return sum(CATALOG[name] * qty for name, qty in cart)

def discount(amount_before_tax):
    return amount_before_tax * DISCOUNT_RATE if amount_before_tax > DISCOUNT_THRESHOLD else 0.0
```

A third function, `receipt`, calls the first two and then formats the result with f-strings (application 4.1 in the workbook builds it step by step). For our cart, it produces:

```text
=== THE SHOP ===
2 x bowl      12.50     25.00
1 x tray      45.00     45.00
3 x candle    15.90     47.70
Subtotal before tax   117.70
Loyalty discount      -11.77
Tax 19%                20.13
TOTAL WITH TAX        126.06
```

The receipt shows a subtotal of \$117.70, a discount of 11.77, tax of 20.13 and a total of \$126.06: **exactly** our values by hand. Let us also test the edge cases with `assert`, a statement that says nothing when the condition is true and **stops** the program with an error when it is false:

```python
assert discount(100) == 0.0                          # right at the threshold: no discount (the condition is ">")
assert receipt([("cup", 2)])[1] == 19.04             # 2 cups: 16.00 before tax; tax 3.04
assert receipt([])[1] == 0.0                         # empty cart
assert receipt([("bowl", 2), ("tray", 1), ("candle", 3)])[1] == 126.06
print("all tests pass")
```
<!--output-->
```text
all tests pass
```

> 💡 **What we have just done is called rigor.** Computing by hand *before* coding gives you an "oracle": if the program and the hand calculation disagree, one of them is wrong, and you look for which one. The `assert` statements turn this check into an automatic safety net. We will go further with real unit tests in 4.6.

> 📒 **Practice.** Workbook, chapter 4: application 4.1 (the complete cash register program); exercises 4.1 to 4.3 (dictionaries and loops, a product missing from the catalog, a promo code).

> ✅ **Key takeaways**
> - A **variable** is a label on a value; the basic types are `int`, `float`, `str`, `bool`.
> - Decimals are approximate: round them when displaying, and do not compare them with `==`.
> - **Lists** (ordered, modifiable), **tuples** (frozen), **dictionaries** (key → value), **sets** (no duplicates). Indices start at **0**.
> - `if/elif/else` to decide, `for` and `while` to repeat; **indentation** marks the blocks.
> - A **function** (`def`, `return`) is a reusable brick; document it (docstring) and test it.
> - Read an error message **starting from the last line**; `try/except` lets you anticipate expected errors.
> - CSV files are text: convert the numbers before computing.
> - The golden method: **compute a small case by hand, then check that the program gives the same thing**.


## 4.2 R fundamentals

> 💡 **Intuition.** If Python is a Swiss Army knife that can do everything, **R is the statistician's scalpel**: it was designed from the start (in the 1990s, by statisticians) to handle data tables, compute statistics and draw charts. Tests, models and recent research methods often arrive there *first*. In industry as in universities, you will come across R: being able to read it is a real asset.

This section does not ask you to pick a side. We will **redo in R the analyses from sections 3.1, 3.3 and 3.4 and from 4.1**, on the same file `data/orders.csv`. Finding the same numbers in another language is the best of checks: if two independent tools give the same answer, you can be confident.

> 🧭 **Read this section after 4.1.** We assume you know the notions of variable, function, loop and condition seen in 4.1; here we dwell only on what **changes** in R.

### 4.2.1 Starting R, and first differences

You start R with the command `R` (an interactive session) or `Rscript my_script.R` (to run a file). For the comfort of an editor, use **RStudio** or VS Code. All the R blocks in this book were **actually run** with R, and their output is shown just below, as for Python.

Here is a first contact, to compare with Python:

```r
x <- 12.5            # assignment is written "<-" ("=" also works, but "<-" is the custom)
x * 3
print("Hello, shop!")
```
<!--output-->
```text
[1] 37.5
[1] "Hello, shop!"
```

The three differences to know right away:

| | Python | R |
|---|---|---|
| Assignment | `x = 12.5` | `x <- 12.5` |
| First index of a list | **0** | **1** |
| Marking blocks | indentation | curly braces `{ }` |

> ⚠️ **In R, we count from 1.** `x[1]` is the **first** element (in Python: `x[0]`). And the slice `x[2:4]` gives elements 2, 3 **and 4**: both bounds are **included** (in Python, the right bound is excluded). This is the number one source of errors when moving from one language to the other.

### 4.2.2 Vectors: the basic brick

In R, there is no such thing as a "single number": `12.5` is a **vector of length 1**. The function `c()` (*combine*) assembles a vector, and **all operations apply element by element**, without a loop. This idea of **vectorization** is the heart of R (and, as we will see, of NumPy in 4.4).

**Worked by hand.** Four orders of \$44.80, \$34.50, \$88.20 and \$30.10. Their sum is $197.6$ and their mean $49.4$ dollars. With 19% tax, each amount is multiplied by 1.19: $44.8\to53.31$ (rounded), and so on.

```r
amounts <- c(44.8, 34.5, 88.2, 30.1)
c(sum(amounts), mean(amounts))
round(amounts * 1.19, 2)       # the multiplication applies to each element
amounts[2:3]                   # elements 2 and 3 (bounds included)
amounts[-1]                    # negative index: everything EXCEPT the first
amounts[amounts > 40]          # selection by condition
```
<!--output-->
```text
[1] 197.6  49.4
[1]  53.31  41.06 104.96  35.82
[1] 34.5 88.2
[1] 34.5 88.2 30.1
[1] 44.8 88.2
```

The values 197.6 and 49.4 match the calculation by hand. Notice the two uses of `[ ]`:

- `amounts[-1]` means "**everything except** the first" (in Python, `-1` meant the **last** one!);
- `amounts[amounts > 40]`: we give the brackets a vector of true/false values and R keeps only the `TRUE` ones. This "**logical filtering**" is the exact equivalent of the list comprehension in 4.1.6; we will meet it again with pandas.

The other basic types resemble Python's: `numeric` (decimals), `integer`, `character` (text), `logical` (`TRUE`/`FALSE`). One precious feature: R has a **built-in missing value**, `NA` (*not available*), which contaminates calculations until you explicitly ask for it to be ignored:

```r
sales <- c(12, 15, NA, 9)
mean(sales)                    # one missing value makes the mean unknown
mean(sales, na.rm = TRUE)      # we ask R to ignore the NAs
```
<!--output-->
```text
[1] NA
[1] 12
```

> 💡 **Why does `NA` contaminate?** If one value is unknown, so is the mean: R refuses to act as if nothing had happened. This is *honest* behavior, which keeps you from overlooking missing data without realizing it. We will see how to treat it with care in the next volume.

### 4.2.3 Functions, conditions and loops

The syntax changes, not the ideas:

```r
with_tax <- function(price_before_tax, tax_rate = 0.19) {
  round(price_before_tax * (1 + tax_rate), 2)      # the last value computed is returned
}
with_tax(100)
with_tax(100, 0.07)
with_tax(c(12.5, 45, 15.9))                        # the function works on a whole vector, for free
```
<!--output-->
```text
[1] 119
[1] 107
[1] 14.88 53.55 18.92
```

The last line is remarkable: because `*` and `round` are vectorized, our function `with_tax`, written for **one** price, works as it is on **a list** of prices. In pure Python, a loop or a comprehension would have been needed.

Conditions are written with `if` / `else`, and the vectorized version with `ifelse`:

```r
shipping_fee <- function(total, store_pickup) {
  if (store_pickup) 0 else if (total >= 100) 0 else 7
}
c(shipping_fee(80, FALSE), shipping_fee(120, FALSE), shipping_fee(80, TRUE))

ifelse(c(80, 120, 100, 35) >= 100, 0, 7)     # vectorized version of "if… then… else"
```
<!--output-->
```text
[1] 7 0 0
[1] 7 0 0 7
```


We find 7, 0, 0 again for the fees; the loop `while (capital < 2000) { … }` is written almost as in Python and also finds 15 years to double a capital invested at 5%: exactly what Python gave in 4.1. The function `ifelse` applies the test to **each element** of a vector, which `if` cannot do.

> ⚠️ **Vectorization pitfall.** `if (totals >= 100)` applied to a vector with several elements makes no sense: `if` expects **a single** true/false. Use `ifelse` for vectors.

**R's dictionary.** A vector whose elements carry a **name** plays the role of Python's dictionary: you find a price by its name, or several at once. The receipt from 4.1.10 can be redone in a few lines thanks to vectorization (this is application 4.2 in the workbook).

```r
catalog <- c(bowl = 12.5, cup = 8.0, tray = 45.0, candle = 15.9)   # a named vector plays the role of the dictionary
catalog[c("bowl", "candle")]
```
<!--output-->
```text
  bowl candle 
  12.5   15.9 
```

### 4.2.4 The `data.frame`: the data table

The table is **the central object of R**. A `data.frame` is a table in which each column is a vector (possibly of different types). Let us load the orders, with the three moves from 3.1.2: shape, types, summary.

```r
df <- read.csv("data/orders.csv")      # reads the CSV directly into a table
str(df)                                # structure: type of each column
```
<!--output-->
```text
'data.frame':	400 obs. of  4 variables:
 $ channel      : chr  "Shop" "Website" "Social" "Social" ...
 $ amount       : num  44.8 34.5 88.2 30.1 110.1 ...
 $ delivery_days: int  0 2 5 4 0 5 0 0 5 6 ...
 $ satisfaction : int  4 4 4 4 5 3 5 4 4 3 ...
```

`read.csv` guessed the types: `channel` is text (`chr`), the other three columns are numeric. Unlike Python's `csv` module (4.1.9), which read everything as text, the conversion is done for us. The numerical summary:

```r
summary(df)
```
<!--output-->
```text
   channel              amount       delivery_days     satisfaction  
 Length:400         Min.   :  8.60   Min.   : 0.000   Min.   :1.000  
 Class :character   1st Qu.: 34.17   1st Qu.: 0.000   1st Qu.:3.000  
 Mode  :character   Median : 51.00   Median : 3.000   Median :4.000  
                    Mean   : 60.25   Mean   : 3.288   Mean   :3.965  
                    3rd Qu.: 75.83   3rd Qu.: 5.000   3rd Qu.:5.000  
                    Max.   :255.70   Max.   :13.000   Max.   :5.000  
```

The `amount` column shows a minimum of 8.6, a median of 51, a mean of 60.25 and a maximum of 255.7: **the same figures** as pandas' `describe()` in 3.1.2. You access a column with `$`:

```r
a <- df$amount
c(mean = mean(a), median = median(a), std_dev = sd(a), iqr = IQR(a))
quantile(a, c(0.05, 0.25, 0.50, 0.75, 0.95))
```
<!--output-->
```text
    mean   median  std_dev      iqr 
60.24575 51.00000 38.01791 41.65000 
     5%     25%     50%     75%     95% 
 18.985  34.175  51.000  75.825 128.555 
```

These are the numbers from 3.1: mean 60.25; median 51; standard deviation 38.02 (R divides by $n-1$, like pandas); quartiles 34.2 and 75.8. Both programs use the same default definition of the quantile (linear interpolation), which explains the exact agreement. To summarize **by group**:

```r
tapply(df$amount, df$channel, mean)                   # mean by channel
aggregate(amount ~ channel, data = df, FUN = mean)    # the same thing, with the "formula" notation
```
<!--output-->
```text
    Shop   Social  Website 
74.80965 49.01087 59.50338 
  channel   amount
1    Shop 74.80965
2  Social 49.01087
3 Website 59.50338
```

The formula `amount ~ channel` reads "the amount **as a function of** the channel": this tilde notation is everywhere in R (we will meet it again for regression models in the next volume). The means by channel (74.81; 59.50; 49.01) are the ones we obtained with Python in 4.1.9, by hand.

### 4.2.5 Statistics straight "out of the box"

This is where R shines: the procedures of classical statistics are **part of the base system**, with nothing to install.

**Confidence interval and Welch's test.** A reminder from 3.3 and 3.4: 95% CI for the mean, [56.51, 63.98]; test of Shop against Social, $t=5.565$, 208.4 degrees of freedom, $p\approx8\times10^{-8}$.


```r
shop <- df$amount[df$channel == "Shop"]
social <- df$amount[df$channel == "Social"]
w <- t.test(shop, social)                    # R runs Welch's test by default
c(t = unname(w$statistic), dof = unname(w$parameter), p = w$p.value)
round(w$conf.int, 1)                         # 95% CI for the difference between the means
```
<!--output-->
```text
           t          dof            p 
5.564672e+00 2.084304e+02 8.016366e-08 
[1] 16.7 34.9
attr(,"conf.level")
[1] 0.95
```

We read exactly $t=5.565$, 208.4 degrees of freedom and a p-value $p\approx8\times10^{-8}$: the values obtained with `scipy` in 3.4.3. A single function call does what we had coded by hand in several lines.

> 💡 **R runs Welch's test by default**, which is indeed the good practice recommended in 3.4.3 (in Python, you must remember to write `equal_var=False`). Each language has its own default settings: **read the documentation** (`?t.test` in R, `help()` in Python) to know what a function really does.

**Correlation and regression, a foretaste.** The same tools give the correlation between delivery time and satisfaction, and a regression line, which volume II will study in detail:

```r
delivered <- subset(df, channel != "Shop")            # we leave out in-store pickups (delivery time = 0)
cor(delivered$delivery_days, delivered$satisfaction)
model <- lm(satisfaction ~ delivery_days, data = delivered)
round(coef(model), 3)
```
<!--output-->
```text
[1] -0.4069396
  (Intercept) delivery_days 
        4.581        -0.180 
```

The correlation is about $-0.41$: it is **negative**, so the longer the delivery time, the less satisfied the customers. The estimated slope, $-0.18$, is the loss of satisfaction **per extra day of delivery time**. It matches the coefficient $-0.18$ that was used to build the data in 3.1.2 (and the intercept, 4.58, is close to the 4.6 used): a nice way to check that the machine finds what we put in.

### 4.2.6 The tidyverse: handling tables with "sentences"

R's base functions are powerful, but their syntax is sometimes irregular. A coherent set of packages, the **tidyverse** (dplyr, tidyr, readr, ggplot2…), has standardized a way of working: simple **verbs** chained by a **pipe** (`|>`, which reads "then"). Each verb takes a table and returns a table.

| Verb | Role | SQL equivalent (chapter 5) |
|---|---|---|
| `filter()` | keep rows | `WHERE` |
| `select()` | keep columns | `SELECT` |
| `mutate()` | create or modify a column | computed column |
| `arrange()` | sort | `ORDER BY` |
| `group_by()` + `summarise()` | summarize by group | `GROUP BY` |

```r
library(dplyr)

df |>
  group_by(channel) |>
  summarise(n = n(), average_order = round(mean(amount), 2),
            satisfaction = round(mean(satisfaction), 2)) |>
  arrange(desc(average_order))
```
<!--output-->
```text

Attaching package: ‘dplyr’

The following objects are masked from ‘package:stats’:

    filter, lag

The following objects are masked from ‘package:base’:

    intersect, setdiff, setequal, union

# A tibble: 3 × 4
  channel     n average_order satisfaction
  <chr>   <int>         <dbl>        <dbl>
1 Shop      114          74.8         4.49
2 Website   148          59.5         3.79
3 Social    138          49.0         3.72
```

Read this "sentence" aloud: *take the table of orders, then group by channel, then summarize (count, average order value, satisfaction), then sort by decreasing average order value.* It is almost plain English, and that is what makes the tidyverse so pleasant to read. A second sentence, with a filter and a computed column:

```r
df |>
  filter(channel != "Shop", delivery_days > 8) |>      # slow deliveries
  mutate(amount_with_tax = round(amount * 1.19, 2)) |>
  select(channel, amount, amount_with_tax, delivery_days, satisfaction) |>
  head(3)
```
<!--output-->
```text
  channel amount amount_with_tax delivery_days satisfaction
1 Website   40.1           47.72            13            2
2  Social   61.1           72.71             9            4
3 Website   65.4           77.83            10            3
```

We will find exactly this logic again, in Python, with **pandas** (section 4.4), then in SQL in chapter 5. The three languages express the same ideas: *filter, select, create, sort, group*. Learning one saves you time on the other two.

> 🧭 **What about charts?** R also has a famous charting library, **ggplot2**. We present it in section 4.5, side by side with matplotlib and seaborn.

### 4.2.7 Python or R? A correspondence table

| Task | Python (pandas) | R |
|---|---|---|
| Read a CSV | `pd.read_csv("f.csv")` | `read.csv("f.csv")` |
| Mean of a column | `df["amount"].mean()` | `mean(df$amount)` |
| Filter rows | `df[df["channel"] == "Website"]` | `df[df$channel == "Website", ]` or `filter(df, channel == "Website")` |
| Mean by group | `df.groupby("channel")["amount"].mean()` | `tapply(df$amount, df$channel, mean)` |
| Welch's test | `stats.ttest_ind(a, b, equal_var=False)` | `t.test(a, b)` |
| First element | `x[0]` | `x[1]` |
| Missing value | `NaN` / `None` | `NA` |

> 💡 **How to choose?** Python is a general-purpose language: it excels as soon as you need to **put something into production**, automate, do machine learning (volume III) or process text. R excels at **exploratory statistical analysis and reports**. Many professionals use both. The strategy of this book: **Python as the main language**, with R alongside when it sheds light on a concept or is the natural tool.

> 📒 **Practice.** Workbook, chapter 4: application 4.2 (the receipt in R); exercise 4.4 (share of satisfied orders, in base R, with `dplyr` and with pandas).

> ✅ **Key takeaways**
> - R is a language designed for statistics; its operations are **vectorized** (element by element, without a loop).
> - Watch out for the differences from Python: you **count from 1**, the bounds of a slice are **included**, `x[-1]` means "everything except the first", and `<-` is the assignment.
> - The `data.frame` is the central object; `read.csv`, `summary`, `tapply` and `aggregate` cover most of data exploration.
> - `NA` stands for a missing value and **contaminates** calculations unless you write `na.rm = TRUE`.
> - The classical tools (`t.test`, `cor`, `lm`) are built in; `t.test` runs **Welch's** test by default.
> - The tidyverse (`filter`, `mutate`, `group_by`, `summarise`) chains "verbs" with `|>`, like pandas and SQL.
> - Finding the same numbers in two independent languages (mean 60.25; $t=5.565$) is the best of checks.


## 4.3 Algorithms and data structures

> 💡 **Intuition.** An **algorithm** is a precise method for solving a problem, like a recipe. A **data structure** is the way you store the ingredients. Two cooks can make the same dish, one in ten minutes because the ingredients are well organized, the other in two hours of rummaging through every drawer. In data science, this is the difference between a calculation that takes one second and one that never finishes.

This section is more "computer science" than the others: here you learn to **think through** a calculation, to **prove** it correct and to **count** its cost. Rest assured, everything starts from examples worked by hand.

### 4.3.1 What is an algorithm?

An algorithm is a sequence of **unambiguous** instructions which, for every valid input, **terminates** and produces the **right** output. So there are three requirements: be precise, **terminate**, be **correct**.

**Running example: find the largest order** in a list, without using `max`. Method: remember "the largest seen so far" and go through the list, updating it each time we find something better.

**By hand**, on $[44.8,\ 34.5,\ 88.2,\ 30.1,\ 110.1]$:

| Element read | Largest seen so far |
|---|---|
| 44.8 (we start with the first) | 44.8 |
| 34.5 | 44.8 (34.5 is smaller) |
| 88.2 | **88.2** (new record) |
| 30.1 | 88.2 |
| 110.1 | **110.1** (new record) |

Result: 110.1. In code:

```python
def largest(values):
    record = values[0]
    for v in values[1:]:
        if v > record:
            record = v
    return record

print(largest([44.8, 34.5, 88.2, 30.1, 110.1]))
```
<!--output-->
```text
110.1
```


> 📐 **Proof of correctness (by loop invariant).** An **invariant** is a property that is true *before* each turn of the loop, and that we prove as in a proof by induction.
>
> **Invariant:** after reading the first $k$ elements, `record` is the maximum of those $k$ elements.
>
> *Initialization* ($k=1$): `record` is the first element, which is indeed the maximum of a one-element list.
> *Maintenance*: suppose the invariant is true for $k$. We read element $v$, number $k+1$. If $v>$ `record`, the new record is $v$, which is greater than all the previous ones; otherwise `record` remains the maximum. In both cases the invariant is true for $k+1$.
> *End*: the `for` loop goes through a finite list: it **terminates** after $n-1$ turns. For $k=n$, the invariant says that `record` is the maximum of the **whole** list. $\blacksquare$
>
> *Cost:* exactly $n-1$ comparisons, whatever the list. We say that the algorithm is **linear** (section 4.8).

This habit (**invariant, termination, cost**) is the basic toolbox for any algorithm, including the most sophisticated ones.

### 4.3.2 Choosing your data structure

The four collections from 4.1.4 are not interchangeable: each one is **good** at some operations and **bad** at others.

| Need | Best structure | Why |
|---|---|---|
| Keep an order, access by position | **list** | `x[i]` is immediate |
| Find a value from a name or an identifier | **dictionary** | direct access by key |
| Know "have we already seen X?", remove duplicates | **set** | immediate membership test |
| Process in order of arrival | **queue** (`deque`) | immediate removal at the front |
| Go back (undo) | **stack** (a list used from the end) | last in, first out |

**Why is a dictionary or a set so fast?** They rely on a **hash table**: a function (the *hash*) turns the key into a slot number, and we go **directly** to that slot, without scanning anything. Imagine a cloakroom where each hanger carries a number computed from the customer's name: no need to go through all the coats. A list, on the other hand, must be scanned from left to right to know whether a value is in it: this is **linear search**, a `for` loop that compares each element with the target. Let us measure this scan in **number of comparisons** (a measure that does not depend on the computer) on the list `amounts` of the 400 amounts read in 4.1.9: finding 44.8, which comes first, costs **1** comparison; finding the largest order (255.7) costs **157**; and establishing that a value is **absent** (1.0) costs **400**.


When the value is **absent**, all 400 elements must be read to be sure: the worst case is proportional to the size of the list. A set or a dictionary, by contrast, answers in essentially one operation, whatever the number of elements. We will measure the gap in seconds in section 4.8; for now, remember the order of magnitude: for a million elements, a list must scan *up to a million* slots, while a set looks at *a few*.

A direct application: **counting the different amounts** and **the most frequent ones** (`amounts` is the list of the 400 amounts):

```python
from collections import Counter

print("distinct amounts:", len(set(amounts)), "out of", len(amounts), "orders")
print(Counter(amounts).most_common(3))      # a Counter is a counting dictionary
```
<!--output-->
```text
distinct amounts: 344 out of 400 orders
[(37.5, 4), (53.5, 4), (65.8, 3)]
```

A `Counter` is a dictionary specialized in counting: the key is the value, and its value is the number of occurrences. It is the ideal tool for a frequency table (3.1) built by hand.

### 4.3.3 Stacks and queues

Two very simple structures, defined by **the order** in which things go in and come out.

- The **stack** (**LIFO**: *last in, first out*): the last to arrive is the first to be served. A stack of plates: you always put down and pick up from the top. It is the mechanism behind your text editor's "undo" button, and behind your browser's **history**.
- The **queue** (**FIFO**: *first in, first out*): the first to arrive is the first to be served. The line at the checkout.

In Python, a stack is a simple list handled **from the end** (`append` to push, `pop` to pop). For a queue, we use `deque` (pronounced "deck"), because removing an element from the **front** of a list is slow, whereas a `deque` does it at constant cost.

```python
from collections import deque

stack = ["add bowl", "add cup", "add tray"]       # a list used from the end
print("undo:", stack.pop(), "| remaining:", stack)
queue = deque(["Leah", "Hugo", "Ines"])
print("served:", queue.popleft(), "| remaining:", list(queue))
```
<!--output-->
```text
undo: add tray | remaining: ['add bowl', 'add cup']
served: Leah | remaining: ['Hugo', 'Ines']
```

**Example: checking the parentheses of a formula (with a stack).** A spreadsheet must reject `=(B2+B3)*(1-(C2/100)` because a closing parenthesis is missing. How does a program detect it?

*Idea:* at each **opening** parenthesis, push; at each **closing** parenthesis, pop and check that it matches. The formula is correct if, **at the end**, the stack is empty and we never had to pop from an empty stack.

**By hand** on `(1+(2*3))`: `(` → stack `[(]`; `1`, `+` ignored; `(` → `[(, (]`; `2*3` ignored; `)` → pop: `[(]`; `)` → pop: `[]`. Empty stack at the end: balanced. On `(1+2))`: after the first `)` the stack is empty; the second `)` finds nothing to pop: **error**.

```python
def balanced(formula):
    openers, stack = {")": "(", "]": "[", "}": "{"}, []
    for c in formula:
        if c in "([{":
            stack.append(c)
        elif c in ")]}" and (not stack or stack.pop() != openers[c]):
            return False
    return not stack            # true only if everything has been closed

print([balanced(t) for t in ["(1+(2*3))", "(1+2))", "(1-(C2/100)", "[(1+2]*3)", ""]])
```
<!--output-->
```text
[True, False, False, False, True]
```

The case `[(1+2]*3)` is instructive: there are as many openers as closers, but they are **badly nested**: simple counting would not be enough, but the stack is. That is why all compilers and formula parsers use this structure.

With a queue, you can also **simulate** a checkout or a packing workshop: orders arrive, wait their turn, are processed one by one. This is the first step toward the **queueing theory** related to chapter 2 (Poisson process and exponential distribution). The workbook offers a complete simulation (application 4.3).

### 4.3.4 Recursion: a function that calls itself

A function is **recursive** when it solves a problem by calling itself on a **smaller** problem. For it to work, two ingredients are always needed:

1. a **base case** (the smallest problem, solved directly);
2. a **general case** that reduces the problem to a **strictly smaller** one.

Without them, the function calls itself forever (Python eventually stops with a `RecursionError`).

**First example: the factorial.** $n!=n\times(n-1)!$ with $0!=1$. It counts the ways of ordering $n$ objects (1.6). **By hand**: $4!=4\times3!=4\times3\times2!=4\times3\times2\times1!=24$.

```python
def factorial(n):
    if n == 0:                           # base case
        return 1
    return n * factorial(n - 1)          # general case: a smaller problem

print([factorial(n) for n in range(7)])
```
<!--output-->
```text
[1, 1, 2, 6, 24, 120, 720]
```

> 📐 **Proof (by induction).** *Termination*: at each call, $n$ decreases by 1 and remains an integer $\ge0$, so we must reach the base case. *Correctness*: `factorial(0)` returns $1=0!$ (base). If `factorial(n-1)` returns $(n-1)!$ (hypothesis), then `factorial(n)` returns $n\times(n-1)!=n!$. $\blacksquare$ It is the same induction as in mathematics: writing a recursive function *is* writing a proof by induction.

**A natural application: walking through a tree.** The shop's catalog is a dictionary of dictionaries: categories containing subcategories containing products `(price, stock)`. We want the **total value of the stock**. The difficulty: we do not know how many levels there are. Recursion handles it naturally: *the value of a category is the sum of the values of its elements, the value of a product is price × stock.*

**By hand**: blue bowl $12.5\times10=125$; green bowl $12.5\times4=50$; cup $8\times20=160$; candle $15.9\times6=95.4$; tray $45\times2=90$. Total: $520.4$ dollars. The function below finds it on this catalog.


```python
def stock_value(node):
    if isinstance(node, tuple):                     # base case: a product (price, stock)
        price, stock = node
        return price * stock
    return sum(stock_value(child) for child in node.values())   # a category

print(f"${stock_value(catalog):.1f}")
```
<!--output-->
```text
$520.4
```

**The danger: naive recursion can be catastrophic.** The Fibonacci numbers ($F_0=0$, $F_1=1$, $F_n=F_{n-1}+F_{n-2}$) can be coded in two recursive lines, but the program **keeps redoing the same calculations**: to compute `fib(5)`, it computes `fib(3)` twice, `fib(2)` three times, and so on. Counting the calls made by the naive version, we find 177 calls for $n=10$, 21,891 for $n=20$ and **242,785** for $n=25$. Adding a single line, the `lru_cache` decorator, which remembers every result already computed, changes everything:


```python
from functools import lru_cache

@lru_cache(maxsize=None)       # "memoization": remember the results already computed
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(25))
```
<!--output-->
```text
75025
```

The number of calls of the naive version **explodes** (it is itself of the order of $F_n$, so it grows by about 62% at each step), whereas the version that **remembers** computes each value only once (26 real executions for $n=25$). Same problem, same result, orders of magnitude apart: this is what complexity is all about (section ➕ 4.8). Memoization is the first idea of **dynamic programming**, widely used in optimization.

> ⚠️ **Recursion or loop?** Any recursive algorithm can be written with a loop (and vice versa). Recursion is often more *readable* for **tree-like** structures (catalog, folders, expressions); a loop uses less memory. Python limits the recursion depth to about 1,000 calls: beyond that, prefer a loop.

### 4.3.5 Searching: from the list to binary search

Back to the **linear search** of 4.3.2: on an arbitrary list, it is unavoidable. But if the list is **sorted**, we can do much better, as when you look up a word in a paper dictionary: you open it in the middle, you see whether the word comes before or after, and you eliminate **half** the pages in one go. This is **binary search**.

**By hand.** A sorted list of 9 amounts: $[8,\ 15,\ 22,\ 31,\ 40,\ 47,\ 58,\ 66,\ 79]$ (indices 0 to 8). We are looking for 47.

| Step | Index zone $[l,r]$ | Middle $m=\lfloor(l+r)/2\rfloor$ | Value | Decision |
|---|---|---|---|---|
| 1 | $[0,8]$ | 4 | 40 | $40<47$: search on the right, $l=5$ |
| 2 | $[5,8]$ | 6 | 58 | $58>47$: search on the left, $r=5$ |
| 3 | $[5,5]$ | 5 | 47 | found! |

Three steps instead of six for linear search. The program (it returns the position, or $-1$):

```python
def binary_search(ordered, target):
    """Return the position of the target, or -1. The list must be sorted."""
    l, r = 0, len(ordered) - 1
    while l <= r:
        m = (l + r) // 2
        if ordered[m] == target:
            return m
        elif ordered[m] < target:
            l = m + 1
        else:
            r = m - 1
    return -1

print(binary_search([8, 15, 22, 31, 40, 47, 58, 66, 79], 47))
```
<!--output-->
```text
5
```


> 📐 **Proof of correctness and termination.**
>
> **Invariant:** *if the target is in the list, it is at an index between $l$ and $r$ inclusive.*
> *Initialization*: $l=0$, $r=n-1$: the whole list. *Maintenance*: if `ordered[m] < target`, since the list is sorted, all the elements with index $\le m$ are $<$ target: we can eliminate them, hence $l=m+1$. Symmetrically if `ordered[m] > target`. The invariant remains true. *Conclusion*: if the loop stops because $l>r$, the zone is empty, so the target is absent (we return $-1$); if it stops on `ordered[m] == target`, we have won.
>
> **Termination and cost:** let $s=r-l+1$ be the size of the zone. At each turn, the new zone has at most $\lfloor s/2\rfloor$ elements (we have eliminated the middle and one half). After $k$ turns, the size is at most $\lfloor n/2^k\rfloor$, which becomes $0$ as soon as $2^k>n$. The algorithm therefore stops in **at most $\lfloor\log_2 n\rfloor+1$ turns**. $\blacksquare$

Let us check the theoretical bound on our 400 sorted amounts, by searching for **each** of the 400 amounts and noting the worst case: we observe at most **9** comparisons (the bound is $\lfloor\log_2 400\rfloor+1=9$), **7.42** on average, and 8 for an absent value such as 1.0.


The worst case observed does respect the bound (at most 9 comparisons for 400 elements, and 8 for an absent value such as 1.0, against 400 for the linear search of that same value). For **a million** elements: only $\lfloor\log_2 10^6\rfloor+1=20$ comparisons. This is the power of the logarithm: each doubling of the size costs only **one** more comparison.

**An application: the free delivery threshold.** A sorted list and binary search answer the question "what share of orders exceeds $s$ dollars?": the `bisect` module contains a ready-made binary search. With our amounts, a threshold of **\$70** concerns 29.2% of the orders, roughly the 30% that an owner might aim for; the 70% quantile (\$68.90) points to the same place. With a search algorithm, we have found what the quantiles of 3.1.3 gave directly: a good way to understand what "quantile" means, *the position in the sorted list*. The workbook details this calculation (application 4.4).

### 4.3.6 Sorting

**Sorting** is one of the most studied problems. It is used everywhere: ranking customers, computing a median, preparing a binary search. Let us look at two algorithms: a simple one and an efficient one.

**Insertion sort.** We proceed as with playing cards: we take the elements one by one and **insert** each one in its place in the part already sorted.

**By hand** on $[30,\ 12,\ 25,\ 8,\ 19]$ (the sorted part is to the left of the double bar ‖):

| Step | List | Action |
|---|---|---|
| start | [30 ‖ 12, 25, 8, 19] | |
| 1 | [12, 30 ‖ 25, 8, 19] | 12 moves ahead of 30 |
| 2 | [12, 25, 30 ‖ 8, 19] | 25 moves ahead of 30 |
| 3 | [8, 12, 25, 30 ‖ 19] | 8 moves ahead of all |
| 4 | $[8, 12, 19, 25, 30]$ | 19 slots in between 12 and 25 |


The program takes about ten lines (two nested loops: one goes through the elements, the other shifts the larger ones to the right); the proof below says more than the code.

> 📐 **Correctness.** *Invariant:* before turn $i$, the first $i$ elements of `a` are sorted (and they are the first $i$ original elements). At turn $i$, we shift to the right all the elements greater than $x$, then place $x$ just before them: the first $i+1$ elements are sorted. At the end ($i=n$), everything is sorted. *Termination:* two bounded loops. *Cost:* at worst (a list sorted in reverse), turn $i$ makes $i$ comparisons, that is $1+2+\dots+(n-1)=n(n-1)/2$ comparisons in total, of the order of $n^2$. $\blacksquare$

**Merge sort** applies the "**divide and conquer**" strategy: we cut the list in two, sort each half (recursively), then **merge** the two sorted halves. Merging is easy: compare the first elements of the two halves, take the smaller one, and start again, like two lines of people being interleaved.

**By hand** on $[44,\ 12,\ 30,\ 8,\ 25,\ 19]$: we cut into $[44,12,30]$ and $[8,25,19]$; each is sorted into $[12,30,44]$ and $[8,19,25]$; the merge gives $8<12$ → 8; $12<19$ → 12; $19<30$ → 19; $25<30$ → 25; what remains is $30,\,44$: $[8,12,19,25,30,44]$.

```python
def merge_sort(items):
    if len(items) <= 1:                              # base case
        return items
    l, r = merge_sort(items[:len(items) // 2]), merge_sort(items[len(items) // 2:])
    merged = []
    while l and r:                                   # interleave the two sorted halves
        merged.append(l.pop(0) if l[0] <= r[0] else r.pop(0))
    return merged + l + r

print(merge_sort([44, 12, 30, 8, 25, 19]))
```
<!--output-->
```text
[8, 12, 19, 25, 30, 44]
```

To **measure** the costs, we add a comparison counter to both algorithms (measuring versions, not shown here):


Let us compare the two on our 400 amounts. Insertion sort makes **41,010** comparisons, merge sort **2,972**; both give the same result as `sorted()`, and the formulas $n^2/4=40{,}000$ and $n\log_2 n\approx3{,}458$ give the right order of magnitude.


On average, insertion sort makes of the order of $n^2/4$ comparisons (nearly fourteen times more than merge sort here), and merge sort of the order of $n\log_2 n$. For 400 elements, that is the difference between "good" and "very good"; for 10 million, between a few seconds and several days. Python's built-in sort, `sorted`, uses a highly optimized hybrid algorithm (*Timsort*) with cost $n\log n$: **in practice, always use `sorted()` or `.sort()`**, but understanding what it does lets you reason about its cost.

> 💡 **A sort is called stable** if it leaves elements that are "equal" for the sorting criterion in their original order. Python's `sorted` guarantees this, and it lets you chain successive sorts: sorting first by amount, then by channel, gives the orders **arranged by channel and, within each channel, by increasing amount**.

```python
sample = [("Website", 40.1), ("Shop", 65.8), ("Website", 19.6), ("Shop", 17.4), ("Social", 30.1)]
print(sorted(sorted(sample, key=lambda o: o[1]), key=lambda o: o[0]))   # stable: the order by amount is kept
```
<!--output-->
```text
[('Shop', 17.4), ('Shop', 65.8), ('Social', 30.1), ('Website', 19.6), ('Website', 40.1)]
```

### 4.3.7 One last application: the "top k"

The owner asks: "What are my **five largest orders**?" We could sort the 400 amounts and then take the last five (cost of the order of $n\log n$). But that is wasteful: we do not need *everything* to be sorted. A structure called a **heap** efficiently maintains the $k$ largest seen so far, at a cost of the order of $n\log k$. The `heapq` module provides it:

```python
import heapq

print(heapq.nlargest(5, amounts))
print(sorted(amounts, reverse=True)[:5])        # same answer, but sorting everything
```
<!--output-->
```text
[255.7, 243.8, 217.1, 212.4, 208.8]
[255.7, 243.8, 217.1, 212.4, 208.8]
```

The two lists are identical, with the `heapq` version costing less when $k\ll n$ (think of the *ten* best customers out of *ten million*). This reflex, **not doing more work than necessary**, is one of the most rewarding habits in scientific programming.

> 📒 **Practice.** Workbook, chapter 4: applications 4.3 (the queue at the workshop) and 4.4 (free delivery threshold); exercises 4.5 to 4.8 (stack and reverse Polish notation, a queue with two packers, a variant of binary search, stable sort).

> 🧪 **Going further.** The same ideas (hashing, sorting, binary search, trees) are at the heart of **databases**: the **index** of an SQL table (chapter 5) is precisely a sorted tree that makes binary search possible; `GROUP BY` relies on hash tables or sorts. Understanding this section means understanding why a query is fast or slow.

> ✅ **Key takeaways**
> - An algorithm must be **precise, terminate, and be correct**; we prove it with an **invariant** (true at every turn) and a **termination** argument; we measure its cost in **number of operations**.
> - **List**: order and position; **dictionary / set**: immediate access and membership test (hash table); **stack**: last in, first out; **queue**: first in, first out.
> - **Recursion** requires a base case and a strictly smaller problem; it is proved by induction. Without care (memoization), it can redo an exponential number of calculations.
> - **Binary search** (sorted list) costs at most $\lfloor\log_2 n\rfloor+1$ comparisons: 9 for 400 elements, 20 for a million.
> - **Insertion sort** costs of the order of $n^2$, **merge sort** of the order of $n\log n$; in practice we use `sorted()`, which is stable.
> - Sort only what is needed: for the "top $k$", `heapq.nlargest` is enough.


## 4.4 NumPy and pandas: working with data

> 💡 **Intuition.** "Plain" Python (section 4.1) can do calculations, but it becomes slow and wordy as soon as there are thousands of numbers to process. Two libraries changed that, and today they are **the** foundation of data science in Python:
>
> - **NumPy** adds a new type of object, the **array** (`ndarray`), which lets you compute on *a whole column of numbers in one go*, at close to native speed;
> - **pandas** builds a **labeled table** on top of it (the `DataFrame`): columns with a name and a type, rows with a label, dates, missing values… in short, a programmable spreadsheet, with no mouse and no size limit.
>
> The owner is used to Excel. Everything we are about to do here, she could do by hand in a spreadsheet, but for 400 rows it would be tedious, and for 400,000 rows it would be impossible. Above all, **code can be replayed**: you fix a mistake, run it again, and every analysis is up to date.

> 🧭 **How to read this section.** It is long because pandas is *the* tool you will use every day. The first four parts (4.4.1 to 4.4.4) cover NumPy; the rest covers pandas. Each idea is introduced with a **small example worked by hand**, then applied to the shop's 400 orders. If you are in a hurry, read at least 4.4.5 to 4.4.9, then the conclusion in 4.4.13.

### 4.4.1 NumPy: why an array is not a list

The owner wants to display the price with tax of five items, starting from their prices before tax (the tax rate is 19%). With an ordinary Python **list**, you write a loop:

```python
import numpy as np

print([round(p * 1.19, 2) for p in [10, 20, 5, 40, 15]])      # with a list: a loop
```
<!--output-->
```text
[11.9, 23.8, 5.95, 47.6, 17.85]
```

By hand: $10\times1.19=11.90$, $20\times1.19=23.80$, $5\times 1.19 = 5.95$, $40\times1.19=47.60$ and $15\times1.19=17.85$. The result is what we expected. With a **NumPy array**, the loop disappears:

```python
before_tax = np.array([10, 20, 5, 40, 15])
print(before_tax * 1.19)
print(type(before_tax), before_tax.dtype, before_tax.shape)
```
<!--output-->
```text
[11.9  23.8   5.95 47.6  17.85]
<class 'numpy.ndarray'> int64 (5,)
```

A single operation, `before_tax * 1.19`, applies **to every element**: we say it is **vectorized**. This is more than a convenient notation: Python lists are collections of arbitrary objects (an integer, then some text, then another list…), whereas a NumPy array is a **homogeneous block of memory** (here 64-bit integers, `dtype=int64`) processed by compiled C code. Hence two differences that everyone runs into one day:

```python
print([10, 20] * 2)               # list: * 2 repeats the list
print(np.array([10, 20]) * 2)     # array: * 2 multiplies every element
```
<!--output-->
```text
[10, 20, 10, 20]
[20 40]
```

> ⚠️ **Classic pitfall.** On a list, `*` and `+` **repeat** and **concatenate**. On an array, they **calculate**. If you see a list of 10,000 numbers "double in length" instead of doubling in value, someone forgot to use an array.


Let us measure the speed gap on one million prices: a loop `[v * 1.19 for v in as_list]` against the vectorized operation `x * 1.19`. Both give exactly the same results, and the NumPy version is **at least 5 times faster**; the exact times depend on your machine, so we keep only this robust conclusion. On calculations heavier than this simple multiplication, the gap is counted in **tens, even hundreds of times**. This is why we always try to **vectorize**: write `x * 1.19` rather than a `for` loop.

> ✅ **Key takeaway.** A NumPy array = a block of numbers **of the same type**, on which operations apply **element by element**, and fast. Golden rule: *no `for` loop over data, unless you really have no choice.*

### 4.4.2 Creating, indexing, slicing

A few common ways to build arrays:

```python
print(np.arange(0, 10, 2))            # from 0 to 10 (excluded), in steps of 2
print(np.linspace(0, 1, 5))           # 5 evenly spaced points between 0 and 1
print(np.zeros(3), np.ones(3))        # all 0s, all 1s
```
<!--output-->
```text
[0 2 4 6 8]
[0.   0.25 0.5  0.75 1.  ]
[0. 0. 0.] [1. 1. 1.]
```

An array has three characteristics you should always keep in mind: its **shape** (`shape`), its number of dimensions (`ndim`) and its type (`dtype`). Take the weekly sales (in \$) of the shop's three channels over four weeks: a **matrix** with 3 rows (channels) and 4 columns (weeks), exactly like those in chapter 1.

| | Week 1 | Week 2 | Week 3 | Week 4 |
|---|---|---|---|---|
| Social | 120 | 150 | 90 | 140 |
| Website | 90 | 100 | 120 | 70 |
| Shop | 60 | 50 | 90 | 105 |

```python
A = np.array([[120, 150,  90, 140],
              [ 90, 100, 120,  70],
              [ 60,  50,  90, 105]])
print(A.shape, A.ndim, A.dtype, A.size)
```
<!--output-->
```text
(3, 4) 2 int64 12
```

**Indexing.** You refer to an element with `A[row, column]`, counting **from 0** (as everywhere in Python). Here are a few examples to check *against the table above* before you look at the output:

- `A[1, 2]`: row 1 (Website), column 2 (week 3) → **120**;
- `A[0]`: the whole of row 0 (Social);
- `A[:, 3]`: the whole of column 3 (week 4); the ":" means "everything";
- `A[0:2, 1:3]`: rows 0 and 1, columns 1 and 2 (the end bound is **excluded**).

```python
print(A[1, 2])
print(A[0])
print(A[:, 3])
print(A[0:2, 1:3])
```
<!--output-->
```text
120
[120 150  90 140]
[140  70 105]
[[150  90]
 [100 120]]
```

**Filtering with a boolean mask.** Comparing an array with a number produces an array of `True`/`False` of the same shape: the **mask**. Used as an index, it keeps only the `True` cells.

```python
mask = A > 100
print(A[mask])                   # sales strictly above $100
print("how many?", mask.sum())   # True counts as 1, so this counts the true cells
```
<!--output-->
```text
[120 150 140 120 105]
how many? 5
```

In the mask we count 5 true cells: 120, 150 and 140 (Social), 120 (Website, week 3) and 105 (Shop, week 4). Note that the Website's 100 (week 2) is **not** counted: the condition is "strictly greater than 100". Summing a mask is a very useful trick: it **counts** the `True` values.

To combine two conditions, use `&` (and), `|` (or) and `~` (not), **with parentheses**:

```python
print(A[(A > 80) & (A < 130)])      # between 80 and 130, both excluded
```
<!--output-->
```text
[120  90  90 100 120  90 105]
```

> ⚠️ **A slice is a view, not a copy.** Cutting a piece out of an array with `:` does not copy the data: the slice is a **window** onto the original array. Changing the window changes the original! To get an independent copy, write `.copy()` explicitly.

```python
C = A.copy()
window = C[0, :]       # a view of the Social row
window[0] = 999
print(C[0, 0], "<- changed through the view;  A[0, 0] =", A[0, 0], "(intact, because C is a copy)")
```
<!--output-->
```text
999 <- changed through the view;  A[0, 0] = 120 (intact, because C is a copy)
```

Finally, an array has **a single type**: if you mix integers and decimals, everything becomes decimal (`np.array([1, 2, 3.5])` gives `[1. 2. 3.5]`). And an array of integers cannot represent a missing value, which will be one more reason to like pandas (4.4.11).


### 4.4.3 Broadcasting: computing with arrays of different shapes

What happens if you write `A - m`, where $A$ is a $3\times 4$ matrix and $m$ a vector of 4 numbers? Mathematically, the subtraction is not defined (the shapes differ); NumPy, however, **stretches** the smaller array so that it fits: this is **broadcasting**.

Back to the owner's example. She wants to know, for each week, **how far each channel is from that week's mean**. Mean of week 1: $(120+90+60)/3=90$. Week 2: $(150+100+50)/3=100$. Week 3: $(90+120+90)/3=100$. Week 4: $(140+70+105)/3=105$. So $m=(90,\,100,\,100,\,105)$ and, for example, Social in week 1 is $120-90=+30$ away.

![Broadcasting: the vector m (4 numbers) is "stretched" over the three rows of A, then the subtraction is done cell by cell.](figures/ch04-broadcasting.png)

```python
m = A.mean(axis=0)       # mean of each column (axis=0: the rows are "collapsed")
print("weekly means:", m)
print(A - m)
```
<!--output-->
```text
weekly means: [ 90. 100. 100. 105.]
[[ 30.  50. -10.  35.]
 [  0.   0.  20. -35.]
 [-30. -50. -10.   0.]]
```

The result matches the values in the drawing: `30` for Social in week 1, `-35` for the Website in week 4, and so on.

> 📐 **The broadcasting rule.** NumPy compares shapes **starting from the right**. Two dimensions are compatible if they are **equal** or if one of them is **1** (it is then stretched). A dimension missing on the left counts as 1.
>
> - $(3,4)$ and $(4,)$: $4=4$ ✓, then the 3 has nothing opposite it → compatible, result $(3,4)$;
> - $(3,4)$ and $(3,1)$: $4$ vs $1$ ✓, $3=3$ ✓ → compatible, result $(3,4)$;
> - $(3,4)$ and $(3,)$: $4$ vs $3$ ✗ → **error**.

To subtract the **mean of each row** this time (each channel's average sales), you need a *column* vector of shape $(3,1)$. The argument `keepdims=True` keeps the collapsed dimension with size 1, which makes broadcasting possible:

```python
channel_means = A.mean(axis=1, keepdims=True)
print(channel_means.shape, "->", channel_means.ravel())
print(A - channel_means)
```
<!--output-->
```text
(3, 1) -> [125.    95.    76.25]
[[ -5.    25.   -35.    15.  ]
 [ -5.     5.    25.   -25.  ]
 [-16.25 -26.25  13.75  28.75]]
```

By hand: the mean for Social is $(120+150+90+140)/4=125$, so the first row becomes $(-5,\ 25,\ -35,\ 15)$. And if you forget `keepdims`? NumPy refuses and says so clearly (`operands could not be broadcast together with shapes (3,4) (3,)`), which is a reminder of the rule.


> 💡 **Standardizing columns.** In chapter 1 we saw that modeling algorithms like variables to be on the same scale. Standardizing each column (subtract its mean, divide by its standard deviation) takes no loop, thanks to broadcasting: `(X - X.mean(axis=0)) / X.std(axis=0, ddof=1)`. You will do it with pandas in section 4.4.7.

### 4.4.4 Aggregating, sorting, drawing at random

The summary functions (`sum`, `mean`, `std`, `min`, `max`…) take an **`axis`** argument that chooses the direction of the calculation. A way to remember it: *`axis` is the dimension that disappears*.

| Call | What disappears | Result for our $A$ ($3\times4$) |
|---|---|---|
| `A.sum()` | everything | a single number (total revenue) |
| `A.sum(axis=0)` | the rows | one total **per week** (4 numbers) |
| `A.sum(axis=1)` | the columns | one total **per channel** (3 numbers) |

```python
print("grand total :", A.sum())
print("per week    :", A.sum(axis=0))
print("per channel :", A.sum(axis=1))
```
<!--output-->
```text
grand total : 1185
per week    : [270 300 300 315]
per channel : [500 380 305]
```

Checking by hand: Social $120+150+90+140=500$, Website $90+100+120+70=380$, Shop $60+50+90+105=305$, which makes \$1,185 in total, and that is also the sum of the weekly totals ($270+300+300+315$).

Other frequent operations: `np.cumsum` (cumulative sum), `np.diff` (successive differences), `np.sort` and `np.argsort` (the sort, and the order that would sort).


> ⚠️ **`ddof` again.** As with `np.std` in section 3.1.4, NumPy divides by $n$ by default. To estimate a population's variance from a sample, you need **`ddof=1`** (division by $n-1$). pandas, on the other hand, uses $n-1$ by default: a gap between `np.std(x)` and `series.std()` is therefore not a bug.

**Random numbers.** We have been using the random number generator since chapter 2: you create it once with a **seed**, then you draw.


With 100,000 simulated days (`rng.normal(120, 15, size=100_000)`), the simulated mean is 119.9 and the share of days with more than 150 sales is 0.0233. The mean of a boolean mask is the **proportion** of `True`: it is the most economical way to estimate a probability by simulation. We recover (very nearly) the 2.3% worked out by hand in 2.2 for a day more than two standard deviations above the mean.

Finally, NumPy can do the linear algebra of chapter 1: matrix product `@`, transpose `.T`, inverse, eigenvalues, solving systems, and more.

```python
M = np.array([[2.0, 1.0], [1.0, 3.0]])
b = np.array([5.0, 10.0])
print("solution of M x = b:", np.linalg.solve(M, b))
```
<!--output-->
```text
solution of M x = b: [1. 3.]
```

By hand: $2x+y=5$ and $x+3y=10$ give $x=1$, $y=3$. (`np.linalg` can also invert, compute eigenvalues, and so on: see chapter 1.)

> ✅ **Key takeaways (NumPy).** (1) array = a single type + a shape; (2) index with `[row, column]`, slices `a:b` (end excluded) and boolean masks; (3) **broadcasting** stretches dimensions of size 1; (4) `axis` = the dimension that disappears; (5) a slice is a **view**: use `.copy()` to work without risk.

### 4.4.5 pandas: Series and DataFrame

NumPy only knows numbers stored in numbered cells. But a real data table is made of **named** columns ("amount", "channel") of **different types** (numbers, text, dates), with rows you want to be able to **identify**. That is what pandas does.

Two objects are enough to get started:

- the **Series**: one column, that is, a NumPy array with an **index** (one label per value) and a name;
- the **DataFrame**: a table of several Series sharing the same index.


```python
import pandas as pd

sales = pd.Series([500, 380, 305], index=["Social", "Website", "Shop"], name="sales")
print(sales)
print("by label:", sales["Website"], "| by position:", sales.iloc[2])
```
<!--output-->
```text
Social     500
Website    380
Shop       305
Name: sales, dtype: int64
by label: 380 | by position: 305
```

You can build a `DataFrame` from a dictionary "column name → values", for example:

```python
mini = pd.DataFrame({"channel": ["Social", "Website", "Shop"], "sales": [500, 380, 305],
                     "open_on_sunday": [True, True, False]})
print(mini.dtypes)
```
<!--output-->
```text
channel             str
sales             int64
open_on_sunday     bool
dtype: object
```

Each column has **its own** type: `str` (text), `int64` (integers), `bool` (true/false).

> 🧪 **pandas 3.0: text now has its own type.** In versions of pandas before 3.0, text columns had the type `object` ("anything at all"). Since **version 3.0**, they have a dedicated type, displayed as `str`, which is faster, uses less memory, and represents missing values in a uniform way. If you read an old tutorial that shows `dtype: object` for a text column, do not worry: only the display has changed. This book was run with pandas 3.0.

**Loading the data file.** Here is the file `data/orders.csv` from chapter 3:

```python
df = pd.read_csv("data/orders.csv")
print(df.shape)
print(df.head(3))
```
<!--output-->
```text
(400, 4)
   channel  amount  delivery_days  satisfaction
0     Shop    44.8              0             4
1  Website    34.5              2             4
2   Social    88.2              5             4
```


`info()` is the best first reflex: number of rows, name and type of each column, number of **non-null** values (here, 400 everywhere: no missing values) and memory used.

The file contains no **date**, yet most real sales data have one. To illustrate working with dates (4.4.12) and with several tables (4.4.10), we will **add two simulated columns**: the date of each order (spread over 20 weeks starting on Monday, January 5, 2026) and a customer number (120 possible customers). The simulation is reproducible thanks to the seed (the code is given in the setup of the workbook, chapter 4); the `date` column has the type `datetime64`, and `order_id` numbers the orders chronologically:


```python
print(df.head(4))
```
<!--output-->
```text
   order_id  channel  amount  delivery_days  satisfaction       date  customer_id
0         1  Website    49.9              8             2 2026-01-05          100
1         2   Social    21.5              3             4 2026-01-05           46
2         3     Shop    34.2              0             4 2026-01-05           26
3         4  Website   103.0              3             5 2026-01-05           97
```

Note that pandas knows that `date` is not text but real dates, which you can calculate with. One last reflex, the statistical summary (here, for the amount):

```python
print(df["amount"].describe().round(2))
```
<!--output-->
```text
count    400.00
mean      60.25
std       38.02
min        8.60
25%       34.18
50%       51.00
75%       75.82
max      255.70
Name: amount, dtype: float64
```

### 4.4.6 Selecting: columns, rows, conditions

There are several tools for selecting, summarized in the table below. Let us take a very small table to see clearly what happens:

```python
small = df[["order_id", "channel", "amount"]].head(5)
print(small)
```
<!--output-->
```text
   order_id  channel  amount
0         1  Website    49.9
1         2   Social    21.5
2         3     Shop    34.2
3         4  Website   103.0
4         5   Social    26.7
```

| I want… | I write | Note |
|---|---|---|
| one column | `small["amount"]` | gives a Series |
| several columns | `small[["channel", "amount"]]` | **double brackets**: a list of names |
| rows **by position** | `small.iloc[1:3]` | `iloc` = *integer location*; end **excluded** |
| rows **by label** | `small.loc[1:3]` | `loc` = *label*; end **included**! |
| rows by condition | `small[small["amount"] > 50]` | boolean mask, as in NumPy |

```python
print(small[["channel", "amount"]].iloc[1:3])      # by position: end excluded
print(small.loc[1:3, ["channel", "amount"]])       # by label: end INCLUDED
```
<!--output-->
```text
  channel  amount
1  Social    21.5
2    Shop    34.2
   channel  amount
1   Social    21.5
2     Shop    34.2
3  Website   103.0
```

> ⚠️ **`iloc` excludes the end, `loc` includes it.** `iloc[1:3]` returns rows 1 and 2; `loc[1:3]` returns rows 1, 2 **and 3** (because you are naming labels, and you want "from 1 through 3"). It is one of the most common slips.

**Filtering with conditions.** The operators `&`, `|`, `~` require **parentheses** around each condition (because `&` is evaluated before `>`):

```python
big_social = df[(df["channel"] == "Social") & (df["amount"] > 100)]
print("Social orders above $100:", len(big_social))
print(df.query("channel == 'Website' and delivery_days >= 7").shape[0])     # the same idea, written like a sentence
```
<!--output-->
```text
Social orders above $100: 11
21
```

The `query` method accepts a condition written like a sentence: it reads better when conditions are long. Two other handy forms: `isin([...])` (belongs to a list) and `between(a, b)` (bounds included). To **sort** and look for extremes, there is `sort_values`; `nsmallest(3, "amount")` directly gives the three smallest:

```python
print(df.sort_values("amount", ascending=False).head(3)[["order_id", "channel", "amount"]])
```
<!--output-->
```text
     order_id  channel  amount
380       381  Website   255.7
102       103  Website   243.8
198       199  Website   217.1
```

### 4.4.7 Creating and transforming columns

You get a new column by assigning it, with **vectorized** operations (as in NumPy, no loop):

```python
df["fast_delivery"] = df["delivery_days"] <= 3
df["big_order"] = np.where(df["amount"] >= 100, "yes", "no")
print(df[["channel", "amount", "big_order", "fast_delivery"]].head(3))
```
<!--output-->
```text
   channel  amount big_order  fast_delivery
0  Website    49.9        no          False
1   Social    21.5        no           True
2     Shop    34.2        no           True
```

For text, the `.str` prefix gives access to all of Python's methods (`upper`, `lower`, `contains`, `replace`, `split`…), applied to **each element** of the column: for example `df["channel"].str.upper()`.

**Cutting a continuous variable into classes.** `pd.cut` makes classes with bounds you choose, `pd.qcut` makes classes of equal size (by quantiles). For example, four order sizes: "small" (under \$30), "medium" (30 to 60), "large" (60 to 100) and "very large" (over 100):

```python
labels = ["small", "medium", "large", "very large"]
df["order_size"] = pd.cut(df["amount"], bins=[0, 30, 60, 100, np.inf], labels=labels)
print(df["order_size"].value_counts().reindex(labels))
```
<!--output-->
```text
order_size
small          76
medium        160
large         112
very large     52
Name: count, dtype: int64
```


Notice the difference: with `cut`, the classes are **defined by you** and their counts are unequal; with `qcut`, the counts are **equal** (400 / 4 = 100) and the bounds adapt to the data.

**Replacing values from a dictionary** is done with `map`: `df["satisfaction"].map({1: "very unhappy", 2: "unhappy", 3: "neutral", 4: "happy", 5: "very happy"})` replaces each rating with its label (195 orders are "happy" and 104 "very happy").

**Standardizing**, as announced at the end of 4.4.3, is done on a whole column:


By construction, $z$ has a mean of zero and a standard deviation of 1. Seven orders are beyond 3 standard deviations. If the amounts followed a normal distribution, we would expect only about **one** out of 400 (the probability of being more than 3 standard deviations away is 0.27%, according to the reference values in 2.2). Finding seven confirms what we saw in 3.1.5: the distribution of amounts has a **heavy right tail**.

> 💡 **`apply`: keep it as a last resort.** If a transformation has no vectorized version, `df["col"].apply(my_function)` calls your function **row by row**: convenient, but slow (a Python loop in disguise). The reflex: look for a vectorized operation first (`.str`, `np.where`, `cut`, `map`, arithmetic operators…). On our 400 rows the difference is invisible; when we repeat the amounts 500 times (200,000 rows), `apply` gives the same result as the vectorized version `np.where(big > 50, big * 1.19, big)` but turns out to be **slower**.


### 4.4.8 Copies, views and the pitfalls of pandas 3.0

One question keeps coming back: *if I change a piece of my table, do I also change the original?* In older versions of pandas, the answer depended on obscure details (this was the famous `SettingWithCopyWarning`). **Since pandas 3.0, the rule is simple: *copy-on-write*.** Any object derived from another behaves like **an independent copy**; changing one never changes the other.

```python
amounts = df["amount"]                 # a Series derived from df
amounts.iloc[0] = -1                   # we change it…
print("df['amount'] in the first row:", df["amount"].iloc[0], "(unchanged)")
```
<!--output-->
```text
df['amount'] in the first row: 49.9 (unchanged)
```

The most important consequence: **chained assignment** (`df[condition]["column"] = value`) **no longer works**, because `df[condition]` builds a temporary copy that you change and then throw away. pandas 3.0 even issues a warning (`ChainedAssignmentError`). Let us check:

```python
copy = df.copy()
copy[copy["channel"] == "Website"]["amount"] = 0           # ✗ chained assignment: no effect
copy.loc[copy["channel"] == "Website", "amount"] = 0       # ✓ the right way to write it
print(int((copy["amount"] == 0).sum()), "amounts set to zero")
```
<!--output-->
```text
148 amounts set to zero
```


With the wrong way, **no** amount is changed (0); with the right one, 148 are: the Website's 148 orders.

> ✅ **The right way, always: `df.loc[condition, "column"] = value`.** A single operation that names both the rows and the column. And to *really* keep an intact copy before changing anything: `df2 = df.copy()`.

### 4.4.9 Grouping: "split-apply-combine" (`groupby`)

This is the most important pandas tool for answering questions such as *"what is the average amount **per channel**?"* or *"how many orders **per week**?"* The method is called **split-apply-combine**:

1. **split** the table into groups (one channel value = one group);
2. **apply** a calculation to each group (mean, sum, count…);
3. **combine** the results into a new table.

Let us do it **by hand** on six orders:

| Order | Channel | Amount |
|---|---|---|
| 1 | Social | 20 |
| 2 | Website | 30 |
| 3 | Social | 40 |
| 4 | Website | 50 |
| 5 | Shop | 100 |
| 6 | Website | 70 |

Groups: Social $\{20,40\}$, Website $\{30,50,70\}$, Shop $\{100\}$. Means: $30$, $50$ and $100$. Counts: $2$, $3$, $1$. Here is the same calculation in code (pandas puts the groups in alphabetical order):

```python
six = pd.DataFrame({"channel": ["Social", "Website", "Social", "Website", "Shop", "Website"],
                    "amount": [20, 30, 40, 50, 100, 70]})
print(six.groupby("channel")["amount"].agg(["mean", "count"]))
```
<!--output-->
```text
          mean  count
channel              
Shop     100.0      1
Social    30.0      2
Website   50.0      3
```

Now for the 400 orders. **Named aggregation** gives readable columns: `name=("column", "function")`.

```python
summary = df.groupby("channel").agg(
    orders=("amount", "count"),
    revenue=("amount", "sum"),
    average_order=("amount", "mean"),
).round(2)
print(summary)
```
<!--output-->
```text
         orders  revenue  average_order
channel                                
Shop        114   8528.3          74.81
Social      138   6763.5          49.01
Website     148   8806.5          59.50
```

You can group by **several** criteria (`df.groupby(["channel", "big_order"]).size().unstack()` gives a channel × `big_order` table) or ask for a breakdown in proportions:

```python
print(pd.crosstab(df["channel"], df["order_size"], normalize="index").round(2))   # proportions by row
```
<!--output-->
```text
order_size  small  medium  large  very large
channel                                     
Shop         0.07    0.37   0.32        0.24
Social       0.32    0.38   0.22        0.08
Website      0.16    0.44   0.30        0.09
```

`crosstab` is a shortcut for counting the combinations of two categorical variables; with `normalize="index"` each row is scaled to 1, which answers "*among* the Social orders, what share is small?". For two-way summary tables of a numerical variable, there is `pivot_table`:

```python
print(df.pivot_table(index="channel", columns="big_order", values="satisfaction", aggfunc="mean").round(2))
```
<!--output-->
```text
big_order    no   yes
channel              
Shop       4.49  4.48
Social     3.72  3.64
Website    3.80  3.71
```

Finally, `transform` computes a result **per group** but returns it **aligned with the original rows**, which lets you compare each order with its group:

```python
df["gap_to_channel_mean"] = df["amount"] - df.groupby("channel")["amount"].transform("mean")
print(df[["channel", "amount", "gap_to_channel_mean"]].head(3).round(1))
```
<!--output-->
```text
   channel  amount  gap_to_channel_mean
0  Website    49.9                 -9.6
1   Social    21.5                -27.5
2     Shop    34.2                -40.6
```


> ✅ **Key takeaways (`groupby`).** `df.groupby(key)[column].function()`: *split, apply, combine*. `agg` for several summaries, `size` to count rows, `transform` to realign a group result with each row, `pivot_table` and `crosstab` for two-way tables.

### 4.4.10 Combining several tables: `merge` and `concat`

In real life, information is **spread over several tables**: the list of orders on one side, the list of customers on the other (in chapter 5 we will see why, and how SQL does the same thing with `JOIN`). This operation is called a **join**: you match up the rows that share the same **key**.

Let us create the customer table: 125 customers, each with a city. (Customers 121 to 125 have, by construction, never ordered; since the orders were assigned at random to customers 1 to 120, a few other customers will not have ordered anything either. This will be useful.)


```python
print(customers.head(3))
print("customers:", len(customers), "| orders:", len(df))
```
<!--output-->
```text
   customer_id    city
0            1  City H
1            2  City F
2            3  City G
customers: 125 | orders: 400
```

First, a tiny example to understand the types of join. Two orders (customers 1 and 9) and two customer records (1 and 2):

```python
two_orders = pd.DataFrame({"customer_id": [1, 9], "amount": [50, 80]})
records = pd.DataFrame({"customer_id": [1, 2], "city": ["City H", "City F"]})
print(two_orders.merge(records, on="customer_id", how="left"))
```
<!--output-->
```text
   customer_id  amount    city
0            1      50  City H
1            9      80     NaN
```


(With `how="inner"`, we would get only the row for customer 1; with `how="outer"`, three rows: customers 1, 2 and 9.)

- **`inner`**: only the keys present **on both sides** (customer 1);
- **`left`**: all the rows of the left table; `NaN` (missing value) is filled in when there is no match (customer 9 has no record);
- **`outer`**: everything that exists on one side **or** the other.

> 💡 **Which `how` should you choose?** In 90% of cases: `left`, with your "main" table (the orders) on the left. You then keep *all* the orders and add information to them, without losing any along the way. And you always **check** the number of rows before and after.

On our data:

```python
orders_city = df.merge(customers, on="customer_id", how="left")
print("rows before/after the join:", len(df), len(orders_city))      # no row lost or duplicated
print(orders_city.groupby("city")["amount"].agg(["count", "mean"]).round(1))
```
<!--output-->
```text
rows before/after the join: 400 400
        count  mean
city               
City B     19  65.5
City E     42  56.0
City F     71  63.6
City G     92  59.7
City H    176  59.6
```

Which customers have **never** ordered? `indicator=True` adds a `_merge` column that says where each row comes from (`both`: present on both sides; `left_only`: only in the left table):

```python
test = customers.merge(df[["customer_id"]].drop_duplicates(), on="customer_id", how="left", indicator=True)
print(test["_merge"].value_counts())
```
<!--output-->
```text
_merge
both          114
left_only      11
right_only      0
Name: count, dtype: int64
```


Eleven customers have never ordered: the five we planned (121 to 125) and six customers in the range 1 to 120 that chance did not pick (1, 6, 43, 50, 67 and 84). The counts `both` (114) + `left_only` (11) do add up to our 125 customers.

> ⚠️ **The number one pitfall of joins: an explosion in the number of rows.** If the key is **duplicated** in the right table, each left row is copied that many times. Imagine that customer 1's record had been entered twice: their order would appear twice, and the revenue would be wrong without any error being reported. The **`validate`** parameter raises an error in this case: `"m:1"` means "many rows on the left for a single one on the right".

```python
duplicate_records = pd.DataFrame({"customer_id": [1, 1], "city": ["City H", "City H"]})
print("without validate:", len(two_orders.merge(duplicate_records, on="customer_id", how="left")), "rows instead of 2")
try:
    two_orders.merge(duplicate_records, on="customer_id", how="left", validate="m:1")
except Exception as e:
    print(f"{type(e).__name__}:", str(e).split("\n")[0])
```
<!--output-->
```text
without validate: 3 rows instead of 2
MergeError: Merge keys are not unique in right dataset; not a many-to-one merge
```

To **stack** tables with the same structure (January's orders and February's, for example), use `pd.concat([january, february])`: 75 + 69 rows do give 144.


### 4.4.11 Missing values

In real data, something is always missing: a customer left no rating, a sensor broke down, a cell was not filled in. pandas represents these holes with **`NaN`** (*not a number*) for numbers, and with `NaT` for dates. Let us create (code not shown) a copy of our data in which 30 satisfaction ratings, drawn at random, are lost: 7 for Shop, 10 for Social, 13 for Website.


First, **how do calculations behave?** On an example worked by hand: the ratings `4, 5, NaN, 3` have mean $(4+5+3)/3=4$ (pandas **ignores** the `NaN`, it does not count it as 0; otherwise we would find $12/4=3$).

```python
ratings = pd.Series([4, 5, np.nan, 3])
print("mean:", ratings.mean(), "| sum with skipna=False:", ratings.sum(skipna=False))
```
<!--output-->
```text
mean: 4.0 | sum with skipna=False: nan
```

> ⚠️ **Pitfall.** Comparing with `==` does not detect a `NaN` (`NaN == NaN` is false, by convention). Use **`isna()`** / `notna()`.

What should you do with the holes? Three strategies, to choose according to the context: drop the incomplete rows (`dropna`), replace with a "reasonable" value such as the median (`fillna`), or replace with the median **of the group** (`fillna` with `groupby(...).transform("median")`). Here are the first two:

```python
dropped = dfm.dropna(subset=["satisfaction"])                         # 1. drop the incomplete rows
filled = dfm["satisfaction"].fillna(dfm["satisfaction"].median())     # 2. replace with the median
print(len(dropped), "rows kept; mean after filling:", round(filled.mean(), 3))
```
<!--output-->
```text
370 rows kept; mean after filling: 3.985
```


Let us read the results. The true mean (computed before losing the 30 ratings) is **3.965**. Simply ignoring the holes gives 3.984; filling with the overall median, 3.985; with each channel's median, 4.003. The gaps are **small** because we erased the ratings **at random** (30 drawn by lot). If the missing ratings had been those of unhappy customers, all the methods would have overestimated satisfaction, and all the more so as the holes became more numerous.

> 💡 **What you need to understand.** There is no universal right answer. Dropping rows is simple but loses information, and it **biases** the results if the data are not missing at random (for example, if unhappy customers answer less often). Filling with the mean or the median keeps the counts but **crushes the variability** (all the holes get the same value). Above all, remember one reflex: **always count the missing values (`isna().sum()`) before you analyze**, and ask yourself *why* they are missing. Finer imputation methods will come later in the series.

Finally, pandas offers types with **native missing values** (`Int64` with a capital "I") that let you keep integers despite the holes:

```python
print(pd.Series([1, 2, None]).dtype, "|", pd.Series([1, 2, None], dtype="Int64").dtype)
```
<!--output-->
```text
float64 | Int64
```

### 4.4.12 Working with dates

With a column of real **dates** (type `datetime64`), pandas offers a `.dt` accessor to the components (year, month, day of the week…), date arithmetic, and grouping by period.

```python
df["weekday"] = df["date"].dt.dayofweek          # 0 = Monday … 6 = Sunday
df["month"] = df["date"].dt.month
print(df[["date", "weekday", "month"]].head(3))
```
<!--output-->
```text
        date  weekday  month
0 2026-01-05        0      1
1 2026-01-05        0      1
2 2026-01-05        0      1
```


If your dates are read as **text** (common when importing a file), convert them with `pd.to_datetime`, specifying the format to avoid any day/month ambiguity (here, the day comes first):

```python
dates = pd.to_datetime(pd.Series(["05/01/2026", "12/01/2026", "03/02/2026"]), format="%d/%m/%Y")
print(dates.dt.month.tolist(), "<- February 3 = month 2, as expected")
```
<!--output-->
```text
[1, 1, 2] <- February 3 = month 2, as expected
```

To **group by week**, convert each date into a weekly period (Monday to Sunday) and take its first day:

```python
df["week"] = df["date"].dt.to_period("W").dt.start_time      # the Monday of each order's week
print(df[["date", "week"]].head(3))
```
<!--output-->
```text
        date       week
0 2026-01-05 2026-01-05
1 2026-01-05 2026-01-05
2 2026-01-05 2026-01-05
```


> 🧪 **Let us check with an example.** January 5, 2026 is a Monday: the week of January 5 to 11 is therefore identified by **January 5**. An order placed on Thursday, January 8 must have January 5 as its week; an order placed on Monday, January 12, the 12th. The program confirms it: Monday the 5th, Thursday the 8th and Sunday the 11th all fall in the week of the 5th; Monday the 12th opens the week of the 12th.


One last tool, the **moving average** (*rolling*), which smooths a series by averaging the last $k$ values. By hand: for sales of `10, 20, 30, 40`, the moving average over 2 periods is `NaN, 15, 25, 35` (the first value does not have enough history).

```python
print(pd.Series([10, 20, 30, 40]).rolling(2).mean().tolist())
```
<!--output-->
```text
[nan, 15.0, 25.0, 35.0]
```

### 4.4.13 From table to report

Everything above combines naturally. By grouping the orders by week (`groupby("week")`), you get a **weekly dashboard**: one row per week, with the number of orders, the revenue, the average order value, the share of the Social channel and a **moving average** over four weeks that smooths out the bumps. A small function that writes, for a given week, the report the owner reads every Monday (revenue, change from the previous week, breakdown by channel, best customers, satisfaction) is then just an assembly of filters, `groupby` and formatting. This function is **reusable**: the following week, you change the date and get the new report without redoing anything. That is what separates a "point-and-click" analysis from a reproducible one. You will build it step by step in application 4.5 of the workbook.

> ✅ **Key takeaways (pandas).**
>
> 1. `read_csv` → `head()`, `info()`, `describe()`: always **look** before you calculate;
> 2. selection: `df["col"]`, `df[["a","b"]]`, `loc` (labels, end included), `iloc` (positions, end excluded), masks with `&`, `|`, `~` **and parentheses**;
> 3. write **`df.loc[condition, "col"] = value`**, never a chained assignment (pandas 3.0's copy-on-write);
> 4. `groupby(...).agg(...)`: split, apply, combine;
> 5. `merge(..., how="left", validate="m:1")`: always check the number of rows before and after;
> 6. count the missing values with `isna().sum()` *before* choosing what to do with them;
> 7. dates in the `datetime64` type (`to_datetime`), then `.dt`, `to_period`, `rolling`.
>
> 📒 **Practice.** Workbook, chapter 4: application 4.5 (the weekly report); exercises 4.9 to 4.11 (NumPy and broadcasting, `groupby` and dates, joins and dormant customers).


## 4.5 First visualizations

> 💡 **Intuition.** Nobody really "reads" a table of 400 rows; a well-chosen chart is understood in three seconds. In 3.1, with Anscombe's quartet, we saw that very different data can have **the same statistics**: only the drawing reveals the difference. So visualizing is not decoration, it is a **thinking tool** (you draw to *understand*) and a **communication tool** (you draw to *convince* without misleading).
>
> This section has three goals: to know **which chart to choose** for a given question (4.5.1), to know **how to draw it** with the most widely used libraries (matplotlib and pandas, seaborn, then ggplot2 in R: 4.5.2 to 4.5.5), and to know how to **avoid misleading charts** (4.5.6).

> 🧭 **For the rest of the book.** Here we will only make the fundamental charts. Interactive charts, maps and complete dashboards are covered in the Data Analyst series.

The figures in this section use the data from 4.4 (same seeds, same results) and the book's palette: thin lines, a quiet grid, no needless frame. Only the useful excerpts are reproduced; the full code of each figure is in the section's source file, which is run every time the book is built.


### 4.5.1 Which chart for which question?

The beginner's first mistake is to start by asking "which pretty chart?". The right approach goes the other way: you start from the **question**, then the **type of the variables** (look again at the table in 3.1.1), and the chart almost chooses itself.

| The question | The variables | The chart | Why |
|---|---|---|---|
| How are the amounts distributed? | 1 numerical | **histogram** (or box plot) | shows the shape: symmetry, tail, outliers |
| What share does each channel have? | 1 categorical | **bar chart** (sorted) | you compare aligned lengths, which the eye does very well |
| Which channel sells the most? | 1 categorical + 1 numerical | **bars** (one value per group) or **box plots** (the whole distribution) | comparing groups |
| How does revenue change? | 1 numerical + time | **line chart** | the line connects the points: you see the trend |
| Do late deliveries lower satisfaction? | 2 numerical | **scatter plot** | shows the shape of the relationship, not just a number |
| How do two categorical variables combine? | 2 categorical | **heatmap** of a cross-tabulation | color = frequency |

> 💡 **Three questions before you draw.** (1) *What message* do I want to get across, in one sentence? (2) *Which variables* are involved, and of what type? (3) *Who will read* this chart, and in how much time? A chart for your own exploration can be rough; a chart for a busy boss must contain **one message and only one**.

> ⚠️ **What about pie charts?** They are everywhere, but they are a poor choice as soon as there are more than three slices: the eye is bad at comparing angles and areas, and much better at comparing **lengths**. To show 3 channels, a pie chart is acceptable; for 8 products, sorted bars are always easier to read. ("3D" pie charts should be avoided at all costs, see 4.5.6.)

### 4.5.2 Anatomy of a matplotlib chart

**matplotlib** is the basic visualization library in Python: almost all the others (pandas, seaborn…) are built on it. It is very complete, and therefore a little intimidating; understanding its structure is enough to find your way around.

![The parts of a matplotlib chart: the Figure (the whole page), the Axes (the coordinate system, dashed frame), then the elements drawn inside it.](figures/ch04-anatomy.png)

- The **Figure** is the whole page (its size is set with `figsize=(width, height)` in inches).
- The **Axes** (it looks plural, but it is *one* coordinate system) is the area where you draw. A figure can contain just one or several (a 2×2 grid, for example).
- Inside an Axes live **objects**: lines, bars, points, text, legend, ticks, grid.

There are two ways to use it. The "state" interface (`plt.plot(...)`) acts on "the current chart": very short, but confusing as soon as there are several panels. The **object-oriented** interface explicitly creates the figure and the axes, then sends commands to *the axes*: it is the one we will always use, because it leaves no ambiguity about "where" you are drawing.

```python
fig, ax = plt.subplots(figsize=(8.5, 3.6))            # a figure containing a single Axes
ax.plot(weekly.index, weekly["revenue"], marker="o", ms=4, color=BLUE)
ax.set(title="The shop's weekly revenue",
       xlabel="week (Monday)", ylabel="revenue ($)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))   # dates as month and day
fig.savefig("figures/ch04-first-chart.png", dpi=150, bbox_inches="tight")
plt.close(fig)                                         # frees the memory
```

![Our first chart: a line showing revenue per week.](figures/ch04-first-chart.png)

Everything is there: a **title**, **axes named with their unit**, a line with **markers** (one point per week, so as not to suggest that we know the values between weeks). The line is uneven from one week to the next, which is normal: each week has only between 14 and 27 orders, so a few large orders are enough to make the total jump. To see the **trend**, we smooth with a moving average, which we will add in 4.5.3.

> 💡 **The pattern behind every matplotlib chart.** (1) `fig, ax = plt.subplots(...)`; (2) `ax.plot / ax.bar / ax.hist / ax.scatter(...)`; (3) `ax.set_title / set_xlabel / set_ylabel`; (4) `fig.savefig(...)`. For *several* panels: `fig, axes = plt.subplots(2, 2)` returns an array of Axes that you index with `axes[0, 0]`, `axes[0, 1]`, and so on (it is a NumPy array, see 4.4.2).

### 4.5.3 The four essential charts, with pandas

pandas offers a `.plot` method on its Series and DataFrames, which calls matplotlib behind the scenes and **returns the Axes**: so you can combine it with everything above, by passing it the `ax=` argument. Here are the four charts you will draw most often, in a single figure with four panels. In one line each, they are written like this:

1. a **histogram** of the amounts;
2. **horizontal bars** of revenue by channel (sorted);
3. a **line chart** of weekly revenue with its moving average;
4. a **scatter plot** of delivery time and satisfaction.

The full code of the figure adds the titles, labels and annotations. For the fourth chart, one detail matters. Delivery time is a whole number of days and satisfaction a whole rating from 1 to 5: many orders fall *on exactly the same point*, and a normal scatter plot would hide most of them. We **shift them randomly by a tiny amount** (this is called *jitter*) and make the points translucent: dense areas appear darker.

```python
df["amount"].plot.hist(bins=30, color=BLUE)                         # histogram
channel_revenue = df.groupby("channel")["amount"].sum().sort_values()
channel_revenue.plot.barh(color=BLUE)                               # horizontal bars, sorted
weekly["revenue"].rolling(4).mean().plot()                          # smoothed line
df.plot.scatter(x="delivery_days", y="satisfaction", alpha=0.3)     # scatter plot
```


![The four essential charts: histogram, sorted bars, line with a moving average, jittered scatter plot.](figures/ch04-essentials.png)

**How to read each panel** (this is also how you should *caption* a chart in a report):

- **Histogram**: the shape is skewed to the right, with a long tail of large orders; the median (orange line, \$51) is well below the mean (\$60), which is pulled up by the large orders (see 3.1.5 again).
- **Bars**: you read the order of the channels at first glance, and the values are written at the end of the bars: no more guessing from the axis. The bars are **sorted**: a ranking must be easy to read.
- **Line**: the pale line is each week's revenue, very uneven; the smoother orange line shows the **trend**.
- **Scatter plot**: the longer the delivery time, the more low ratings appear; the correlation displayed (−0.53) is negative and moderate: a delay *tends* to lower the rating, without this being an absolute rule (many late orders still get a 4).

> 🧪 **Why does `.plot` return the Axes?** Because this way everything can be changed afterward: title, limits, annotations. If you write `ax = df["amount"].plot.hist()`, you can then call `ax.set_title(...)`. pandas also offers `.plot.bar()`, `.plot.line()`, `.plot.box()`, `.plot.scatter(x=, y=)`, `.plot.pie()`, `.plot.area()`… For quick exploration, it is unbeatable (one line per chart).

### 4.5.4 seaborn: statistical charts in one line

**seaborn** is a layer on top of matplotlib that specializes in **statistical** charts. Its strength: you give it the **whole table** (`data=df`) and say which column goes where (`x=`, `y=`, `hue=` for color), and seaborn takes care of the grouping, the legends and the colors.

Two examples. First, the distribution of amounts **by channel**, as a histogram and as a box plot (we just add `hue=` for the color):


```python
import seaborn as sns

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
sns.histplot(data=df, x="amount", hue="channel", hue_order=order, palette=COLORS, element="step", alpha=0.3, ax=axes[0])
sns.boxplot(data=df, x="channel", y="amount", order=order, hue="channel", palette=COLORS, ax=axes[1])
axes[0].set(title="Overlaid histograms by channel", xlabel="amount ($)", ylabel="number of orders")
axes[1].set(title="Box plots by channel", xlabel="", ylabel="amount ($)")
fig.savefig("figures/ch04-seaborn-distributions.png", dpi=150, bbox_inches="tight")
print(df.groupby("channel")["amount"].median().reindex(order).round(1).to_string())
```
<!--output-->
```text
channel
Social     41.5
Website    49.5
Shop       64.8
```

![With seaborn, one line is enough to split the data by channel: overlaid histograms and box plots.](figures/ch04-seaborn-distributions.png)

The printed medians confirm what we see: \$64.8 for the shop, \$49.5 for the website, \$41.5 for Social. (Is this difference real or due to chance? That is a question for a statistical test, 3.4.)

Second example: a **heatmap** for the combination of two categorical variables, the channel and the satisfaction rating. We first compute the cross-tabulation (in proportions by channel), then we color it:

```python
tab = pd.crosstab(df["channel"], df["satisfaction"], normalize="index").loc[order]
print(tab.round(2))

fig, ax = plt.subplots(figsize=(6.5, 3))
sns.heatmap(tab, annot=True, fmt=".0%", cmap="Blues", cbar=False, linewidths=2, linecolor="white", ax=ax)
fig.savefig("figures/ch04-seaborn-heatmap.png", dpi=150, bbox_inches="tight")
```
<!--output-->
```text
satisfaction     1     2     3     4     5
channel                                   
Social        0.00  0.06  0.31  0.49  0.14
Website       0.01  0.05  0.25  0.54  0.16
Shop          0.00  0.00  0.04  0.42  0.54
```

![Heatmap: each row (channel) adds up to 100%. The darker the cell, the more frequent the rating in that channel.](figures/ch04-seaborn-heatmap.png)

Each row of the table adds up to 1 (that is, 100%): we read "*among* the shop's orders, 54% gave a rating of 5" (against 14% for Social and 16% for the Website). The darkest cell in the Shop row is on the right (rating 5), while those of Social and the Website are on rating 4, with a large share of 3s: the shop, where delivery is immediate, has the most satisfied customers.

> 💡 **matplotlib, pandas or seaborn?** You do not have to pick just one: seaborn and pandas **draw in matplotlib Axes**, which you can touch up with the methods in 4.5.2. Rule of thumb: pandas `.plot` for a quick look, seaborn for statistical charts with groups, matplotlib for anything that needs pixel-level customization.

### 4.5.5 ggplot2: the grammar of graphics in R

In R, the reference library is **ggplot2**. Its idea, the "**grammar of graphics**", is to **describe** a chart in layers rather than draw it step by step:

- the **data** (`ggplot(data, ...)`);
- an **aesthetic mapping** `aes(x=, y=, fill=)`: which column goes on which axis or into which color;
- one or more **geometries** `geom_...()`: histogram, bars, points, lines;
- optionally **facets** (`facet_wrap`) to make one panel per group, **scales** and a **theme**.

You add these layers together with the `+` sign. Let us reproduce the histogram by channel; R reads the same CSV file (the basics of the R language are presented in 4.2):

```r
library(ggplot2)
orders <- read.csv("data/orders.csv")
orders$channel <- factor(orders$channel, levels = c("Social", "Website", "Shop"))

p <- ggplot(orders, aes(x = amount, fill = channel)) +
  geom_histogram(bins = 30, colour = "white") +             # one geometry: the histogram
  facet_wrap(~ channel, ncol = 1) +                         # one panel per channel
  scale_fill_manual(values = c(Social = "#2a78d6", Website = "#eb6834", Shop = "#1baf7a")) +
  labs(title = "Distribution of amounts by channel", x = "amount ($)", y = "number of orders") +
  theme_minimal(base_size = 11) + theme(legend.position = "none")
ggsave("figures/ch04-ggplot-amounts.png", plot = p, width = 7, height = 5, dpi = 150)
```


![The same kind of chart with ggplot2: one panel per channel (facets), same horizontal scale.](figures/ch04-ggplot-amounts.png)

We find the same medians as in Python (\$41.5 for Social, \$49.5 for the Website, \$64.8 for the Shop), which confirms that both tools are reading the same data. The following table sums up the difference in philosophy:

| | matplotlib / seaborn (Python) | ggplot2 (R) |
|---|---|---|
| Style | **imperative**: you build step by step (figure → axes → elements) | **declarative**: you describe the result in layers |
| Splitting by group | `hue=` (seaborn) or a loop over the groups | `fill=`, `colour=`, or `facet_wrap()` |
| Fine customization | very extensive, but wordy | extensive, through `theme()` and `scale_*()` |
| Combining several layers | successive calls on the same `ax` | `+ geom_...()` |

> 🧪 **Honest execution.** The charts in this section were all produced by code run every time the book is built (except three explanatory drawings, produced by `build/fig_ch04.py`: the anatomy of a figure, broadcasting and the truncated axis); the R block really was run (R with ggplot2). Library versions may slightly change the look (fonts, margins) without changing the information.

### 4.5.6 Good charts, bad charts: the pitfalls of misleading graphics

A chart can lie without a single data point being false. Here are the seven most common pitfalls. The first deserves a demonstration.

**Pitfall no. 1: the truncated axis.** Let us compare the average satisfaction of the Social channel and the Website. The two charts below show **exactly the same two numbers**: 3.72 for Social and 3.79 for the Website, a real gap of 2%.


![Same data, two opposite impressions: on the left the axis starts at 3.70, on the right at 0.](figures/ch04-truncated-axis.png)

On the left, with an axis that starts at 3.70, the Website's bar looks **more than 5 times taller** than Social's (5.2 times, using the means to four decimals: $(3.7905-3.70)/(3.7174-3.70)$); on the right, on a full axis, the two bars are almost identical, which matches the real gap of 2%. **Rule: in a bar chart, the axis must start at 0**, because it is the *length* of the bar that carries the information. (For a line chart or a scatter plot, it is the position that counts: you may zoom in, as long as you say so.)

**The other pitfalls, and their remedies:**

| Pitfall | Why it is a problem | Remedy |
|---|---|---|
| **3D pie chart, or one with many slices** | perspective distorts areas; the eye is bad at comparing angles | sorted bars, in 2D |
| **Double vertical axis** | you can make any correlation "visible" by choosing the scales | two charts, one above the other, or a single axis |
| **Too many colors** | 10 colors in no order: nobody remembers the legend | 3 to 5 colors, with a meaning (one color = one channel, throughout the document) |
| **Overlapping points** | 400 observations hiding one another (see jitter, 4.5.3) | transparency, jitter, or a 2D histogram |
| **Vague title** ("Chart 3") | the reader has to guess the conclusion | a title that **states** the message: "The shop has the most satisfied customers" |
| **Axes with no name or unit** | "60", but 60 what? | always name them and give the unit (\$, days, %) |

> ✅ **The checklist of a good chart.** (1) One message, and a title that states it. (2) The right type of chart for the question (table in 4.5.1). (3) Axes named with their units; **zero for bars**. (4) **Sorted** bars when they represent a ranking. (5) Few colors, with a constant meaning. (6) Readable in black and white and by color-blind readers: do not rely on a red/green contrast alone. (7) The source of the data and the date, if you are sharing it with others.

### 4.5.7 Saving and reusing: from figure to report

A chart is only useful if it leaves your computer. `fig.savefig(path)` chooses the format from the extension, with a few settings worth knowing:

| Format | When to use it |
|---|---|
| **PNG** (`.png`) | web pages, slides, e-mails: a "pixel" image, lightweight |
| **SVG / PDF** (`.svg`, `.pdf`) | printing, articles, LaTeX: a **vector** image, sharp at any size |
| `dpi=` | resolution in pixels per inch: **150** for the screen, **300** for print |
| `bbox_inches="tight"` | trims the unnecessary white margins |

In practice, `fig.savefig("example.pdf", dpi=150, bbox_inches="tight")` is enough: the extension chooses the format (we have checked that PNG, SVG and PDF all save correctly).


Let us put everything together in a **function** that produces, in a single figure, the dashboard the owner attaches to her Monday report: the smoothed revenue line, each channel's share, the breakdown of ratings. Each panel has a **title that states its conclusion, computed from the data** (not written by hand): if the figures change, the title stays true. As the owner reads it, it says that revenue is trending up (from \$1,080 to \$1,434 per week as a moving average), that the Website and the Shop each account for more than a third of sales, and that three customers out of four are satisfied (4 or 5). That is the complete path: from **raw data** (a CSV file) to **tables** (pandas, 4.4), then to **figures** ready to drop into a report, all in a script you can run again every week. This is the spirit of **reproducible research**, which we will meet again in chapter 6. The full function is built step by step in application 4.6 of the workbook.

![The dashboard produced by the function: three panels, each with a title that states its conclusion.](figures/ch04-dashboard.png)

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (the dashboard); exercise 4.12 (an honest chart).


## 4.6 ➕ Going further: object-oriented programming, clean code and tests

> 🧭 **Optional section.** You can have a whole career as an analyst with functions, lists and pandas tables. But as soon as your code exceeds a few dozen lines, or a colleague (or you, six months from now) has to reread it, three tools are life-changing: **grouping** the data and operations that belong together (*objects*), **writing clearly** (*clean code*), and **checking automatically** that the code does what you think it does (*tests*). This section presents them on a concrete example: the cart of one of the shop's customers.

For the tests, we write real Python **files** and run them from a terminal, exactly as you would on your own machine: the command `cat > file <<'EOF' … EOF` creates a file with the text that follows, and `python -m pytest` runs the tests. (Section 6.3 covers the terminal in detail.) The shop's complete module and its test suite are given in the workbook; here, we show only the useful passages.

### 4.6.1 Why objects? The trouble with dictionaries

> 💡 **Intuition.** Until now, a cart could be a simple list of prices. But a cart is more than a list: it also means *"knowing how to compute its total, add an item, refuse a negative quantity"*. An **object** is a small package that contains both **data** (its *attributes*) and the **operations** that go with them (its *methods*). Its **class** is the mold that produces these objects, just as a sewing pattern produces dresses.

Let us see why this is useful. Here is a cart represented "by hand" with a dictionary, and a function that computes the total:

```python
cart = {"soap": (20.0, 2), "tray": (30.0, 1)}      # name -> (price before tax, quantity)
total_before_tax = lambda c: sum(price * qty for price, qty in c.values())

print("total before tax:", total_before_tax(cart))
cart["tray"] = (30.0, -3)                           # a typing error…
print("total before tax:", total_before_tax(cart), "  <- nobody warned us!")
```
<!--output-->
```text
total before tax: 70.0
total before tax: -50.0   <- nobody warned us!
```

Nothing protects the dictionary: a negative quantity slips through silently, and the total becomes wrong **without any error**. This is the worst possible case for an analyst (a wrong result that looks normal). With a class, we decide **in one single place** what is allowed.

### 4.6.2 Your first class

Let us start with the "long" version, an ordinary class, to understand the mechanics:

```python
class Item:
    def __init__(self, name, price_before_tax):      # called when the object is created
        self.name = name                             # self = the object being created
        self.price_before_tax = price_before_tax

    def price_with_tax(self):                        # a method: a function of the object
        return round(self.price_before_tax * 1.19, 2)

soap = Item("soap", 20.0)
print(soap.name, soap.price_before_tax, soap.price_with_tax())
```
<!--output-->
```text
soap 20.0 23.8
```

Read it line by line:

- `class Item:` defines the mold.
- `__init__` is the **constructor**: Python calls it when you write `Item("soap", 20.0)`. The first parameter, `self`, refers to the object being built; we attach the attributes to it (`self.name`, `self.price_before_tax`).
- `price_with_tax` is a **method**: you call it with a dot, `soap.price_with_tax()`, and `self` is passed automatically.
- One flaw of this version: if you write `print(soap)`, the display `<__main__.Item object at 0x…>` says nothing useful (and the memory address changes at each run).

Writing `__init__` and a readable display for every class soon becomes repetitive. That is the role of **dataclasses** (`@dataclass`): Python writes the constructor, a readable display and the `==` comparison for you.

```python
from dataclasses import dataclass

@dataclass
class Item:
    name: str
    price_before_tax: float

a, b = Item("soap", 20.0), Item("soap", 20.0)
print(a)                 # a readable display, made automatically
print("a == b?", a == b)
```
<!--output-->
```text
Item(name='soap', price_before_tax=20.0)
a == b? True
```

Two items with the same attributes are equal: this is what we expect from a "value". Two lines of declarations have replaced some fifteen lines of code.

### 4.6.3 The module's specification

We will build the shop's module in 4.6.5, in two stages: first a discount function, deliberately written **too quickly** (a chance to discover tests), then the classes. But before writing any code, let us set down the rules.

Here are the business rules, which we will check **by hand** before coding:

- the tax rate is 19%;
- a cart of 2 soaps at \$20 and 1 tray at \$30 is worth $2\times 20+30=70$ dollars before tax, that is $70\times1.19=83.30$ dollars with tax;
- with a 10% discount on the price before tax: $70\times0.90=63$ dollars before tax, that is $63\times1.19=74.97$ dollars with tax;
- on the website, delivery costs \$7, and is **free** if the cart reaches \$100 with tax; in the shop, pickup is free.

### 4.6.4 Clean code: readable above all

> 💡 **Intuition.** Code is read far more often than it is written. The goal is not to "get a program to work", but to make it **understandable** to someone who was not there when you wrote it (including you, six months from now). Five habits are enough for 90% of the result:

1. **Names that speak.** `total_with_tax` rather than `t`, `discount` rather than `d`. A long, clear name is better than a comment.
2. **Short functions that do one thing.** If you need the word "and" to describe what a function does, cut it in two.
3. **No magic numbers.** Write `TAX = 0.19` once at the top of the file, not `1.19` in fifteen places (the day the rate changes, you will not miss any of them).
4. **A docstring**: a sentence between triple quotes under the `def` or `class` line, which says *what* the function does. It is displayed by `help(...)`.
5. **Type annotations** (`name: str`, `-> float`): they document what the function expects and returns.

> ⚠️ **Type annotations are not checked at run time.** Python reads them but does not enforce them. They are hints for humans and for checking tools (such as `mypy`). Look:

```python
def double(x: int) -> int:
    return x * 2

print(double(21), double("ab"))      # a string is not an integer… and yet, no error
```
<!--output-->
```text
42 abab
```

> ⚠️ **Classic pitfall: the mutable default argument.** A default value such as `[]` is created **only once**, when the function is defined, and then shared by all the calls. This is one of the most frequent mistakes in Python:

```python
def bad_add(item, cart=[]):          # BAD: the list is shared between calls
    cart.append(item)
    return cart

print(bad_add("soap"), bad_add("tray"))
```
<!--output-->
```text
['soap', 'tray'] ['soap', 'tray']
```

With the faulty version, the second cart *also contains the soap* from the first: two customers end up with the same cart. The correct version writes `cart=None` in the signature, then `if cart is None: cart = []` in the body of the function (we then get `['soap']` and `['tray']`). You will meet this pattern again in dataclasses in the form `field(default_factory=list)`.

### 4.6.5 Testing your code: the safety net

> 💡 **Intuition.** A **unit test** is a small program that calls a function with inputs for which **you know the right answer**, and checks that the function returns that answer. You write tests once; they replay in one second after every change. If a test turns red, you know *what* you have just broken, *right away*, and not a month later when reading a wrong report.

The universal pattern of a test is called **Arrange – Act – Assert**: **prepare** the data (*arrange*), **run** the function (*act*), **check** the result (*assert*). We use **pytest**, the standard tool: all you need is to write functions whose names start with `test_` and put `assert` statements in them.

**Step 1: a discount function, written too quickly.** A test expects \$60 for \$80 with a 25% discount:

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    return price - rate
EOF
cat > test_discounts.py <<'EOF'
from discounts import discounted_price

def test_discount_of_25_percent():
    assert discounted_price(80.0, 0.25) == 60.0      # 80 * (1 - 0.25) = 60
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_discounts.py 2>&1 | grep -E "^E |passed|failed" | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
E   assert 79.75 == 60.0
E    +  where 79.75 = discounted_price(80.0, 0.25)
1 failed
```

The test has done its job: the function subtracts the *rate* (\$0.25!) instead of applying the percentage. The message shows the line at fault, the value obtained (79.75) and the value expected (60). Note that a second test, `discounted_price(80.0, 0.0) == 80.0`, would pass: wrong code can succeed on a special case, which shows why **a single test is not enough**.

**Step 2: fix it, run again.**

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    if not 0 <= rate <= 1:
        raise ValueError(f"the rate must be between 0 and 1, got {rate}")
    return price * (1 - rate)
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_discounts.py 2>&1 | grep -E "passed|failed" | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
1 passed
```

The test is green. Notice that we also added a **validation**: a rate of 25 (instead of 0.25) would raise a clear error rather than produce a negative price.

> 💡 **An expert's reflex: write the test *before* the fix.** When you discover a bug, first write a test that catches it (it is red), then fix the code (it turns green). That bug will never come back without someone noticing. This discipline is called **test-driven development** (*TDD*).

**Step 3: the shop's module.** It contains four classes (an item, a cart, an order in the shop, an order on the website), with docstrings, type annotations, validation and a constant for the tax rate (about sixty lines, given in the workbook). Here are the passages that illustrate this section:


```python
@dataclass(frozen=True)             # frozen: an item can no longer be modified once created
class Item:
    name: str
    price_before_tax: float

    def __post_init__(self):
        if self.price_before_tax < 0:
            raise ValueError(f"negative price for {self.name!r}")

class Order:                        # an order in the shop: free pickup
    def __init__(self, cart):
        self.cart = cart
    def shipping_fee(self):
        return 0.0
    def amount_due(self):
        return round(self.cart.total_with_tax() + self.shipping_fee(), 2)

class WebsiteOrder(Order):          # inheritance: we redefine only what changes
    def shipping_fee(self):
        return 0.0 if self.cart.total_with_tax() >= 100.0 else 7.0
```

A few points to help you read it:

- `frozen=True` makes the item **immutable**: you cannot write `item.price_before_tax = -5` afterwards. Fewer possible bugs.
- `__post_init__` is called right after the constructor generated by the dataclass: it is the ideal place to **validate** the data.
- `__len__` is a **special method** (you recognize them by their double underscores): it makes `len(cart)` work.
- `WebsiteOrder(Order)` is an example of **inheritance**: the child class takes everything from the parent class and **redefines** only what changes, here `shipping_fee`. The method `amount_due`, written only once in `Order`, calls `self.shipping_fee()` and automatically gets the right behavior for the type of object: this is **polymorphism**.

> 💡 **When should you use inheritance?** Sparingly. Two classes where one "*is a kind of*" the other (a website order *is an* order): yes. Simply to reuse code, prefer **composition** (an object that *contains* another, as `Order` contains a `Cart`). Many data science projects need nothing more than functions and dataclasses.

**Step 4: the module's tests.** Each business rule checked by hand above becomes a test (there are ten in the complete module). The decorator `@pytest.fixture` prepares the example cart (the *arrange* step); `pytest.approx` compares decimal numbers with a small tolerance (remember section 1.5: `0.1 + 0.2 != 0.3` in binary!); `@pytest.mark.parametrize` replays the same test with several values. Here are two tests, then the complete suite:


```python
@pytest.fixture
def cart():                                     # Arrange: the example cart
    c = Cart()
    c.add(Item("soap", 20.0), 2)
    c.add(Item("tray", 30.0))
    return c

def test_total_with_tax(cart):                  # Act + Assert
    assert cart.total_with_tax() == pytest.approx(83.30)

@pytest.mark.parametrize("quantity", [0, -2])   # the same test, replayed with several values
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Cart().add(Item("soap", 20.0), quantity)
```

```bash
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | tail -1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
11 passed
```

The eleven tests (ten for the module, one for the discount) pass: each green test is a promise kept. They check the calculations done by hand: $83.30$, $74.97$, $83.30+7=90.30$, and the cart of $90$ dollars before tax, which is worth $90\times1.19=107.10$ dollars with tax, hence free delivery.

> 🧪 **What happens if we break the code?** Let us change the free delivery threshold to \$1,000 in the module (a plausible typo: one zero too many) and run the tests again: only one turns red ("1 failed, 10 passed"), the one that protects precisely this rule; when we put the right value back, we get "11 passed" again.


This is the value of a test suite: an "innocent" change is detected **immediately**, with the name of the test and the rule that was broken.

### 4.6.6 Testing an analysis function

Tests are not only for classes: a data analysis function deserves the same care, especially if it will be reused in a report. Take the average order value by channel (the same calculation as in chapter 3, `orders.groupby("channel")["amount"].mean()`). We test it on a **small table whose answer we know by hand**: two Website orders of \$10 and \$30 (mean $(10+30)/2=20$) and one Shop order of \$50 (mean 50). If the function returns anything else, a test turns red. The function is then **named, documented and protected**. In a real project, you put the code in a `src/` folder and the tests in a `tests/` folder; the `pytest` command then finds the `test_*.py` files on its own (section 6.1 shows how to keep them under Git). Application 4.7 in the workbook does this exercise in full.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (the shop's module and its tests); exercise 4.13 (a unit test aimed at the boundary).

> ✅ **Key takeaways (objects, clean code, tests).**
>
> - A **class** groups **data** (attributes) and **operations** (methods); `self` refers to the current object. A **dataclass** generates the constructor, the display and the equality for you.
> - **Validate** the data on the way in (`__post_init__`, `raise ValueError`): a clear error is better than a silent wrong result.
> - **Inheritance**: the child class redefines only what changes; **composition**: one object contains another. When in doubt, prefer composition.
> - **Clean code**: names that speak, short functions, named constants (`TAX`), docstrings, type annotations (not checked at run time), no `[]` as a default value.
> - **Unit test** = Arrange, Act, Assert. With **pytest**: `test_…` functions, `assert`, `pytest.approx` for decimals, `pytest.raises` for expected errors, `@pytest.mark.parametrize` for several cases.
> - Found a bug? First write the test that catches it, then fix it.


## 4.7 ➕ Going further: other languages (SAS, MATLAB, Julia)

> 🧭 **Optional section.** Python and R will cover you in the vast majority of cases. But in a job offer, an internship or a colleague's code, you may come across **SAS**, **MATLAB** or **Julia**. This section does not teach you these languages: it gives you the **vocabulary** to read them without panic, by redoing *the same small analysis* in each one.

> ⚠️ **Honesty about what was run.** Python and R are installed on the machine that produced this book: their outputs below are **real**. SAS, MATLAB and Julia are not: their code blocks are marked "**not run**" and come with no output. They are written from their documentation, with each language's usual conventions; **check them on your own machine** before using them in important work. The expected result is the one from Python and R (section 3.1: it is the same everywhere, because the calculation is the same).

### 4.7.1 The task: a summary by channel

The owner asks: *"For each sales channel, how many orders, what average amount, and what standard deviation?"* This is the calculation from 3.1, applied to the file `data/orders.csv`: read, group, summarize. A few lines in each language.

**In Python** (pandas, section 4.4):

```python
import pandas as pd

orders = pd.read_csv("data/orders.csv")
summary = (orders.groupby("channel")["amount"]
           .agg(n="count", mean="mean", std_dev="std")
           .round(1))
print(summary)
```
<!--output-->
```text
           n  mean  std_dev
channel                    
Shop     114  74.8     40.6
Social   138  49.0     31.1
Website  148  59.5     38.3
```

**In R** (the same calculation with the `dplyr` package, section 4.2):

```r
suppressPackageStartupMessages(library(dplyr))

orders <- read.csv("data/orders.csv")
orders |>
  group_by(channel) |>
  summarise(n = n(), mean = round(mean(amount), 1), std_dev = round(sd(amount), 1))
```
<!--output-->
```text
# A tibble: 3 × 4
  channel     n  mean std_dev
  <chr>   <int> <dbl>   <dbl>
1 Shop      114  74.8    40.6
2 Social    138  49      31.1
3 Website   148  59.5    38.3
```

The two languages give exactly the same numbers: 114 orders in the shop for an average amount of about \$75, as in 3.1. (The alphabetical order of the channels is the same; only the layout of the table differs.)

### 4.7.2 SAS: the language of large organizations

> 💡 **Intuition.** **SAS** (*Statistical Analysis System*) is commercial software born in the 1970s. It is still very present in **banks, insurance, the pharmaceutical industry and government agencies**, which value stability, traceability and the fact that the results of a program written twenty years ago are still identical. This is often the case in actuarial and risk work (the theme of volume V of this series). To learn for free, SAS offers an online version intended for teaching (*SAS OnDemand for Academics*).

A SAS program is a sequence of **steps**: `DATA` steps build or transform tables, `PROC` steps (procedures) apply a ready-to-use statistical treatment. Each statement ends with a semicolon, and a block with `run;`.

```sas
/* SAS — not run in this book */
proc import datafile="data/orders.csv"
            out=orders dbms=csv replace;
    guessingrows=max;
run;

proc means data=orders n mean std maxdec=1;
    class channel;        /* one summary per channel */
    var amount;           /* the variable to summarize */
run;
```

It reads: "import the CSV into a table `orders`", then "*MEANS procedure*: for each `channel` (`class`), give the count (`n`), the mean and the standard deviation of `amount`". There is no explicit loop: SAS goes through the rows by itself.

### 4.7.3 MATLAB: numerical computing for engineers

> 💡 **Intuition.** **MATLAB** (*Matrix Laboratory*) is a commercial environment centered on **matrices**, widely used in engineering, signal processing and control, and often taught in engineering schools. Everything in it is a matrix, even a single number (a $1\times1$ matrix). If you liked chapter 1 (linear algebra), you will feel at home. A free alternative, **GNU Octave**, runs much of the same code.

Two features to know: indices **start at 1**, and data files are read into a `table`.

```matlab
% MATLAB — not run in this book
T = readtable("data/orders.csv");

G = groupsummary(T, "channel", ["mean" "std"], "amount");
disp(G)
```

`groupsummary` groups the rows by `channel` and computes the mean and standard deviation of `amount`. The result is a new table with the columns `mean_amount` and `std_amount`.

### 4.7.4 Julia: the promise of "fast as C, simple as Python"

> 💡 **Intuition.** **Julia** (free, created in 2012) aims for a compromise: a readable syntax close to Python's and MATLAB's, but code **compiled on the fly** that is almost as fast as a C program. It is appreciated for scientific computing, heavy simulations and optimization. Its data science ecosystem is younger than Python's; one peculiarity is the wait the first time you run something (the compilation).

```julia
# Julia — not run in this book
using CSV, DataFrames, Statistics

orders = CSV.read("data/orders.csv", DataFrame)

summary_table = combine(groupby(orders, :channel),
                        nrow => :n,
                        :amount => mean => :mean,
                        :amount => std => :std_dev)
println(summary_table)
```

We recognize the logic of pandas: `groupby` then `combine` (it reads `column => function => result_name`). Columns are referred to by *symbols* (`:channel`).

### 4.7.5 The same calculation up close: a translation dictionary

Here is what you need to move from one language to another. (The SAS, MATLAB and Julia cells were **not run**, like the blocks above.)

| Idea | Python | R | MATLAB | Julia | SAS |
|---|---|---|---|---|---|
| Assign | `x = 5` | `x <- 5` | `x = 5;` | `x = 5` | `x = 5;` (DATA step) |
| First element of a list | `x[0]` | `x[1]` | `x(1)` | `x[1]` | — |
| Mean | `np.mean(x)` | `mean(x)` | `mean(x)` | `mean(x)` | `proc means` |
| Standard deviation | `np.std(x, ddof=1)` | `sd(x)` | `std(x)` | `std(x)` | `proc means std` |
| Read a CSV | `pd.read_csv(f)` | `read.csv(f)` | `readtable(f)` | `CSV.read(f, DataFrame)` | `proc import` |
| Summary by group | `groupby().agg()` | `group_by()` then `summarise()` | `groupsummary` | `groupby` then `combine` | `proc means; class` |
| Blocks | indentation | `{ }` | `end` | `end` | `run;` |

> ⚠️ **The index pitfall: 0 or 1?** Python (like C and Java) counts from **0**; R, MATLAB and Julia from **1**. Moreover, *slices* do not behave the same way, and a negative index means opposite things. See the difference between Python and R, both of them run:

```python
x = [10, 20, 30, 40, 50]
print("x[0]    =", x[0])
print("x[0:2]  =", x[0:2], "  (the right bound is excluded)")
print("x[-1]   =", x[-1], "  (the last element)")
```
<!--output-->
```text
x[0]    = 10
x[0:2]  = [10, 20]   (the right bound is excluded)
x[-1]   = 50   (the last element)
```

```r
x <- c(10, 20, 30, 40, 50)
cat("x[1]    =", x[1], "\n")
cat("x[1:2]  =", x[1:2], "  (the right bound is included)\n")
cat("x[-1]   =", x[-1], "  (everything except the first element!)\n")
```
<!--output-->
```text
x[1]    = 10 
x[1:2]  = 10 20   (the right bound is included)
x[-1]   = 20 30 40 50   (everything except the first element!)
```

The same symbols `x[-1]`, **two opposite meanings**: the last element in Python, "everything except the first" in R. If you translate code from one language to the other, this is the first thing to check.

> 📐 **A reassuring common point: $n-1$.** The default standard deviations of pandas, R (`sd`), MATLAB (`std`) and Julia (`std`) divide by $n-1$ (the unbiased variance estimator proved in 3.2); only NumPy's `np.std` divides by $n$ if you do not specify `ddof=1`. Same formula, same numbers: the fact that your results agree from one language to another is, in fact, an excellent way to **check** a calculation.

### 4.7.6 So, which one should you choose?

| Language | Strengths | Limits | Prefer it if… |
|---|---|---|---|
| **Python** | general-purpose, huge ecosystem, machine learning, production | statistical charts less "ready-made" than in R | you want **a single language** for everything (this book) |
| **R** | the reference for statistics, `ggplot2`, reproducible reports | less at ease with software development | your work is mostly statistical or academic |
| **SAS** | stability, regulatory validation, very robust on large files | paid license, more closed community | your employer (bank, insurance, pharma) requires it |
| **MATLAB** | matrix computing, engineering toolboxes | paid license, less used in data science | you come from engineering or signal processing |
| **Julia** | very fast, clear syntax, scientific computing | younger ecosystem, compilation at the first call | you do **heavy simulations** or optimization |

> 💡 **Practical advice.** You do not learn languages to collect them; you learn them through **projects**. Master Python (and a little R, to read statisticians' code). The day a job requires SAS, MATLAB or Julia, the good news is that *the ideas are the same*: table, grouping, summary, chart. All that remains is to learn the syntax, with this dictionary at hand. Look at the job offers in your field and your country to see which languages are in demand before investing your time.

> ✅ **Key takeaways (other languages).**
>
> - **SAS**: `DATA` and `PROC` steps, semicolons everywhere, very widespread in banking, insurance and pharma; a free learning version online.
> - **MATLAB**: everything is a matrix, indices start at 1; **Octave** is a free alternative.
> - **Julia**: fast and readable, compiled on the fly; a younger ecosystem.
> - Python and R were run here; **SAS, MATLAB and Julia were not** (blocks marked "not run").
> - Translation pitfalls: indices starting at 0 or 1, the meaning of `x[-1]`, slice bounds; the default standard deviation divides by $n-1$ almost everywhere.
> - Whatever the language, the reasoning is the same: **read → group → summarize → check**.


## 4.8 ➕ Going further: algorithmic complexity and code optimization

> 🧭 **Optional section.** Correct code is not always **usable** code: the same result can take one second or three days depending on how you go about it. **Algorithmic complexity** gives you a language for comparing methods *before* writing them, and measuring time (*profiling*) tells you where to act *afterwards*. This section keeps the promise made in section 1.6, where we saw that the shop cannot "list all the possible carts".

### 4.8.1 The idea: count operations, not seconds

> 💡 **Intuition.** The owner is looking for a customer in her address book. If the book is **not sorted**, she has to read the names one by one: for 1,000 customers, that takes 500 readings on average, and 1,000 in the worst case. If the book is **in alphabetical order**, she opens it in the middle, sees whether the name comes before or after, and eliminates half the book at each step: 1,000 customers are settled in **10 steps** (because $2^{10}=1{,}024$). With a million customers, the first method needs a million readings, the second **20**.

What matters is not the speed of the computer or of the language, but the **way the number of operations grows when the size $n$ of the data grows**. This is the **complexity** of the algorithm. Let us check it by actually counting the comparisons (with a small measuring program, not shown here): for $n=1{,}000$ customers, linear reading takes **1,000** comparisons in the worst case, binary search **10**; for $n=1{,}000{,}000$, **1,000,000** against **20**.


These numbers do not depend on the machine: that is what makes complexity so useful. The first method is **linear**, the second **logarithmic**: multiplying $n$ by 1,000 multiplies the work of the first by 1,000, but adds only about ten steps to the second.

### 4.8.2 The $O(\cdot)$ notation: a rigorous definition

We do not care about the details ("3 operations per turn of the loop" or "5"). We keep only the **shape of the growth**, hence a notation that "forgets" the constants.

> 📐 **Definition (big O).** We write $f(n)=O(g(n))$ if there are a constant $c>0$ and a rank $n_0$ such that
> $$f(n)\le c\,g(n)\qquad\text{for all }n\ge n_0 .$$
> In words: from a certain rank on, $f$ does not exceed a fixed multiple of $g$.

**Worked by hand.** An algorithm performs $f(n)=3n^2+5n+2$ operations. Let us show that $f(n)=O(n^2)$ with $c=4$. We need $3n^2+5n+2\le 4n^2$, that is $n^2-5n-2\ge0$. For $n=5$: $25-25-2=-2<0$ (the inequality is false). For $n=6$: $36-30-2=4\ge0$ (true), and the quadratic is increasing from there on: $n_0=6$ works. The numerical calculation confirms it: the inequality $f(n)\le4n^2$ is false for $n=1,\dots,5$ and true from $n=6$ on.


The dominant term ($n^2$) decides everything; the lower-order terms ($5n$, $2$) and the factor 3 disappear. Here are the classes you will meet most often, from the fastest to the slowest:

| Class | Name | Typical example |
|---|---|---|
| $O(1)$ | constant | reading the element at index 5 of a list; looking up a key in a dictionary |
| $O(\log n)$ | logarithmic | binary search in a sorted list |
| $O(n)$ | linear | going through a list; computing a mean |
| $O(n\log n)$ | quasilinear | sorting a list (efficient sort) |
| $O(n^2)$ | quadratic | comparing **all pairs** of elements |
| $O(2^n)$ | exponential | listing **all subsets** (all the possible carts) |

To get a feel for what these letters mean in practice, suppose a computer can do **one billion operations per second** (good hardware) and let us compute the time each class requires:

```text
         n |            n |     n log2 n |             n² | 2^n
        10 |        10 ns |      33.2 ns |         100 ns | 1.02 µs
        40 |        40 ns |       213 ns |         1.6 µs | 18.3 minutes
     1,000 |         1 µs |      9.97 µs |           1 ms | (astronomical)
 1,000,000 |         1 ms |      19.9 ms |   16.7 minutes | (astronomical)

For n = 100: 2^100 operations take 4.02e+13 years
(the age of the Universe is about 13.8 billion years)
```

Read the last column: for only $n=40$ elements, listing all the subsets would already take more than **18 minutes**... and for $n=100$, thousands of times the age of the Universe (see the two lines below the table). Conversely, for a million customers, the linear or quasilinear method remains within reach of a laptop (from about one millisecond to about twenty), whereas the quadratic method takes about **17 minutes**. Same hardware, same data: only the **complexity** changes.

> ⚠️ **Big O describes growth, not speed.** An $O(n)$ algorithm with a huge constant can be slower than an $O(n^2)$ one for small $n$. But as the data grow, the shape of the curve always wins in the end: this is what the figure below shows.

![Left: number of operations by complexity class (logarithmic vertical scale). Right: time measured to search for an absent element in a list (linear) and in a set (constant).](figures/ch04-complexity.png)

### 4.8.3 Measuring: time, with method

Theory says what *should* happen; **measurement** checks what *really* happens. Python provides the `timeit` module. Two precautions: repeat the measurement and keep the **minimum** (the machine's other programs can only slow the measurement down, never speed it up), and compare **ratios** rather than raw durations, because the latter depend on the machine.

> ⚠️ **The times in this section vary from one machine to another, and from one run to the next.** So we show only **rounded ratios**. On your machine the exact values will differ, but the **order of magnitude** should be the same. If it is not, that is interesting: find out why!

**Test 1: list versus set.** Find out whether an identifier is present among $n$ customers. In a list (`x in items`), Python reads the elements one by one: $O(n)$. In a **set** (`set`), which stores its elements the way a dictionary does, the search is $O(1)$ on average. We search for an **absent** element (the worst case for the list) and multiply $n$ by 100 (measuring code not shown):


The test confirms that the list takes a time proportional to $n$ (multiplying $n$ by 100 multiplies the time by something of the order of 100), whereas the set is **insensitive** to size (ratio close to 1). The gain is not 20%: at $n=100{,}000$, panel (b) of the figure above shows a gap of **several orders of magnitude** between the two curves.

> 💡 **A reflex to remember.** You have a list of 100,000 customers to check against a list of 50,000 "active" customers. Writing `[c for c in customers if c in active]` with `active` as a **list** makes up to $100{,}000\times50{,}000=5\cdot10^9$ comparisons. A single line, `active = set(active)`, brings this down to $\approx100{,}000$ operations. It is probably the most rewarding optimization in all of practical data science.

**Test 2: the "doubling" test.** A simple technique for guessing the complexity of some code: double $n$ and see by how much the time is multiplied. About ×2: linear. About ×4: quadratic. About ×8: cubic. Let us compare two ways of detecting duplicate orders, the first by pairs, the second in a single pass:

```python
def duplicates_naive(ids):
    """Compare every pair: O(n²)."""
    n = len(ids)
    return [ids[i] for i in range(n) for j in range(i + 1, n) if ids[i] == ids[j]]

def duplicates_set(ids):
    """A single pass with a set of the values already seen: O(n)."""
    seen, duplicates = set(), []
    for x in ids:
        if x in seen:
            duplicates.append(x)
        seen.add(x)
    return duplicates

print(duplicates_naive([4, 8, 4, 1, 8]), duplicates_set([4, 8, 4, 1, 8]))
```
<!--output-->
```text
[4, 8] [4, 8]
```


The version by pairs is **quadratic**: doubling $n$ multiplies the time by a number close to 4. The single-pass version is **linear**: doubling $n$ multiplies the time by a number close to 2 (sometimes a little more, because of the computer's cache memory). The measurements are noisy: run the block several times and you will see these ratios fluctuate slightly, but not change order of magnitude.

### 4.8.4 Python loops versus vectorized computation

In 4.4, we said that NumPy and pandas are "fast". Here is the evidence: computing the sum of the squares of 1 million amounts. Both versions are $O(n)$, but the **constant** is not at all the same: a Python loop interprets the turns one by one, whereas NumPy runs a loop in compiled code.

```python
import numpy as np

rng = np.random.default_rng(7)
amounts = np.exp(rng.normal(3.9, 0.55, size=1_000_000))       # 1 million simulated amounts
as_list = amounts.tolist()

total = 0.0
for v in as_list:                      # a Python loop
    total += v * v
print(np.isclose(total, np.sum(amounts ** 2)))     # the same sum, vectorized: np.sum(amounts ** 2)
```
<!--output-->
```text
True
```


The same theoretical complexity, but a factor of **tens** (even hundreds, depending on the machine) in favor of NumPy: complexity does not tell the whole story, then; constants matter too. The data scientist's practical rule: **whenever you write a `for` loop over the rows of a table, ask yourself whether a vectorized operation exists**. The same goes for pandas: an operation on a whole column is almost always better than `apply` row by row.


The same verdict with pandas (`df["amount_before_tax"].apply(lambda x: x * 1.19)` against `df["amount_before_tax"] * 1.19`, on 200,000 rows): `apply` calls a Python function **for each row**, whereas multiplying the whole column is done in one go, in compiled code. The factor depends on the machine (of the order of several tens to several hundreds), but the message is always the same.

### 4.8.5 Memoization: never compute the same thing twice

> 💡 **Intuition.** When someone asks you "what is 17 × 23?", you work it out. If they ask you ten more times, you will not redo the calculation: you remember the answer. **Memoization** does the same: it **remembers** the result of a function for each argument already met.

The classic example is the Fibonacci sequence: $F(0)=0$, $F(1)=1$, $F(n)=F(n-1)+F(n-2)$. The recursive definition is very elegant, but it recomputes the same values an enormous number of times: to compute $F(5)$, it computes $F(3)$ twice, $F(2)$ three times, and so on. Let us count the calls of the naive version (measuring program not shown; it is the one from 4.3.4): 15 calls for $F(5)$, 1,973 for $F(15)$, **242,785** for $F(25)$. With memory, 6, 16 and 26 calculations are enough: a single added line, `@lru_cache(maxsize=None)` above the function's definition (see 4.3.4).


For $F(25)$: 242,785 calls against 26 (one per value from 0 to 25). The naive version is **exponential** (the number of calls grows like $1.6^n$), the memoized version is **linear**. We have turned an impossible calculation into an instant one, in exchange for a little **memory**: this is the classic trade-off between time and space.

This trade-off is everywhere: a million amounts take up about **32 MB** in a Python list, but only **8 MB** in a NumPy array, which stores its numbers side by side, without any "packaging": about four times less memory, which is one of the reasons for its speed.


### 4.8.6 Profiling: measure before you optimize

> 💡 **Golden rule.** *"Premature optimization is the root of all evil."* (Donald Knuth). Do not guess where the program is slow: **measure**. In a 50-line program, 95% of the time is typically spent in 1 or 2 lines. Optimizing those gives you everything; optimizing the rest changes nothing.

The tool is called a **profiler**: `cProfile` records, for each function, the number of calls and the time spent. Here is a small report that cleans order identifiers, looks for duplicates and computes a mean. It is written in all innocence, but one of its steps is a hidden trap. Which one?

```python
def clean(ids):
    return [int(x) for x in ids]

def mean(ids):
    return sum(ids) / len(ids)

def report(ids):
    cleaned = clean(ids)
    return len(duplicates_naive(cleaned)), mean(cleaned)
```

We profile it with `cProfile` (the output is long and not reproduced; we summarize the essentials):

```python
import cProfile

cProfile.run("report(data)", sort="cumtime")       # shows, for each function, the number of calls and the time spent
```


The profiler's report points straight at the culprit: `duplicates_naive` (our quadratic detector by pairs) takes nearly 100% of the time, far ahead of `clean`, `mean` and `report` (0%). There is no point in speeding up `clean`: instead, we replace `duplicates_naive` with `duplicates_set`, which is linear (4.8.3). This is the approach of all optimization work: **measure**, **find the bottleneck**, **change the algorithm or the data structure**, then **measure again** to confirm the gain.

> ⚠️ **Order of priorities.** (1) First, code that is **correct** and readable (4.6, with its tests). (2) Then, if it is too slow, **measure**. (3) Optimize the **algorithm** first (complexity), then the **vectorization**, and only as a last resort the micro-details. A test that stays green after the optimization shows that you have not broken what it checks.

### 4.8.7 An example: pairs of products bought together

Back to the shop. The owner would like to know which products are **often bought together** so she can offer bundles. Her catalog contains 40 products. First idea: examine **all the possible carts** of 10 products... Remember 1.6: there are $\binom{40}{10}=847{,}660{,}528$ of them. Even at a million carts examined per second, that takes more than 14 minutes *for a single cart size*, and the total number of subsets is $2^{40}\approx 10^{12}$. But the owner does not need all the **possible** carts: only the carts **actually bought**. It is enough to count, cart by cart, the pairs it contains: the complexity then depends on the size of the data, not on the size of the universe of possibilities. Here, `carts` is a list of 20,000 simulated carts (2 to 5 products drawn at random for each one), and in 15% of them we added the pair of products 7 and 12.


```python
counter = Counter()
for cart in carts:
    for pair in combinations(cart, 2):                       # all the pairs IN the cart
        counter[pair] += 1
print(counter.most_common(3))
```
<!--output-->
```text
[((7, 12), 3017), ((7, 8), 395), ((5, 12), 392)]
```


In barely more than 120,000 operations (instead of several hundred million), the pair $(7,12)$ stands out clearly: it is the association we planted in the simulation, and the other pairs, due simply to chance, have far smaller counts. The method is **linear** in the number of carts (each cart of $k$ products supplies $\binom k2$ pairs, and $k\le 7$ here). This is exactly the idea behind recommendation algorithms ("association rules"): count what really happened, do not explore what could have happened.

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (association rules: support, confidence, lift); exercise 4.14 (cost of an algorithm).

> ✅ **Key takeaways (complexity and optimization).**
>
> - **Complexity** measures how the number of operations grows with $n$, independently of the machine. $f(n)=O(g(n))$: from a rank $n_0$ on, $f\le c\,g$.
> - From the slowest to the fastest: $O(2^n)$ (impractical from $n\approx 50$), $O(n^2)$, $O(n\log n)$, $O(n)$, $O(\log n)$, $O(1)$.
> - **Data structure = complexity.** Searching a list is $O(n)$, searching a `set` or a dictionary $O(1)$; a sorted list allows binary search in $O(\log n)$.
> - **Doubling test**: $n$ doubles, time ×2 → linear; ×4 → quadratic.
> - **Vectorize**: NumPy and pandas are tens to hundreds of times faster than Python loops, at equal complexity.
> - **Memoization** (`@lru_cache`): trade memory for time, by never computing the same thing twice.
> - **Measure, do not guess**: profile (`cProfile`), find the bottleneck, change the algorithm, measure again. Durations vary from one machine to another; orders of magnitude and ratios do not.


## Chapter 4 summary

You can now:

- **program in Python** (4.1): variables and types, collections (list, tuple, dictionary, set), conditions, loops, functions, errors and `try / except`, reading a CSV file, and a small complete program (the receipt) tested with `assert`;
- **redo the same analyses in R** (4.2): vectors, `data.frame`, statistical tests "out of the box", `dplyr`; and know that Python and R give the same numbers when you ask them the same question;
- **think like a computer scientist** (4.3): choose a structure (list, dictionary, set, stack, queue), write a recursion with its base case, prove a binary search or a sort with an invariant, and sort no more than necessary;
- **handle data** (4.4): NumPy arrays and broadcasting; pandas DataFrames, selection, `groupby`, joins, missing values, dates;
- **draw honestly** (4.5): choose the right chart for the question, the anatomy of a matplotlib chart, seaborn, ggplot2, and the traps of the misleading chart (the truncated axis above all);
- (optional, 4.6) **structure and test**: classes and dataclasses, readable code, `pytest` tests aimed at the boundaries;
- (optional, 4.7) **place** SAS, MATLAB and Julia in relation to Python and R;
- (optional, 4.8) **count the cost** of an algorithm (the $O(\cdot)$ notation), prefer vectorization, memoize, and measure before optimizing.

> ✅ **Three reflexes to take with you.** (1) *Compute a small case by hand before coding*: it is your oracle. (2) *Read an error message starting from the last line.* (3) *Check a result by a second route* (Python against R, two methods, a control total).

Chapter 5 teaches you to **go and get** the data where they really live: in relational databases, with the SQL language. There you will find `orders.csv` again, joins (as in 4.4.10), aggregations (like `groupby`) and the idea of the **index**, the sorted tree that makes binary search possible.

> 📒 **Practice.** The volume I **workbook** (chapter 4) contains eight guided applications (the complete receipt, the weekly report, the dashboard, the shop's tested module, association rules…) and fourteen solved exercises.


---

# Chapter 5: Databases and SQL

> "Data almost never live in a CSV file.
> They live in a **database**, and to talk to it you need to know **SQL**."

So far, we have worked on a table that was ready to use, loaded into memory in a notebook. In a real company, that is almost never the case: orders, customers and stock are recorded in a **database**, often several million rows spread over dozens of linked tables. Before computing even a simple mean, you therefore have to **fetch** the information, **combine** it and **summarize** it. The language for this step is called **SQL** (*Structured Query Language*). It is more than fifty years old, it is everywhere, and it is one of the skills most in demand in job ads for data scientists and data analysts.

The good news: SQL reads almost like plain English, and a small number of ideas is enough to answer 90% of real questions.

## The path through this chapter

- **5.1 The relational model and database design**: why a database rather than a file? Tables, keys, relationships. We discover the shop's database (customers, products, orders, order lines).
- **5.2 SQL queries**: select, filter, sort, aggregate, **join** several tables, nest queries, and avoid the traps of `NULL` and dates.
- **5.3 Window functions and CTEs**: the tools of experienced analysts: rankings, running totals, moving averages, comparison with the previous row, queries that read step by step, recursive queries.
- **5.4 Normalization and schema design**: why data are split into several tables, how to do it properly (normal forms), then indexes and transactions.
- ➕ **5.5 Going further: NoSQL databases** (MongoDB, Redis): when and why to leave the relational model.

> 💡 **The common thread: the shop's database.** In chapter 3, we had a single table of 400 orders. Here, the owner steps up a gear: her **400 orders** (the file `data/orders.csv`, unchanged) are stored in a real database, next to the list of her **80 customers**, her **16 products** and the **details of each order**. Everything is simulated with a fixed seed: you will get exactly the same results as in the book.

> 🛠️ **Nothing to install.** We use **SQLite**, a complete database that fits in a simple file and already comes with Python (the `sqlite3` module). No server to configure, no password. The SQL you will learn here works, with small differences (which we point out), on PostgreSQL, MySQL, SQL Server, Oracle or BigQuery. The file `data/shop.db`, supplied with the book, contains the finished database: you can also open it with any graphical tool (DB Browser for SQLite, DBeaver...) or with the command `sqlite3 data/shop.db`.

> 🧭 **How to read the `sql` blocks.** Each query is followed by **its real output** (shortened to a few rows, with `LIMIT`). To run a query from Python and get the result as a pandas table (section 4.4), you write `pd.read_sql_query("SELECT ...", con)`, where `con` is the connection to the database: that is what the tool that builds this book does behind the scenes.

> 📒 **The workbook.** The guided applications and solved exercises for this chapter are in the volume's **Exercises and Applications Workbook**, chapter 5; the book points to them at the end of the sections.


## 5.1 The relational model and database design

> 💡 **Intuition.** A relational database is **a binder of tidy tables that talk to each other** through identification numbers (the *keys*). Instead of copying everything into one big table, you store each thing in **one single place**: customers in one table, products in another, orders in a third, and you link them with numbers.

### 5.1.1 Why not simply a CSV file?

The owner started with an Excel file. One day, she found herself with `orders_v3_FINAL.xlsx`, `orders_v3_FINAL_fixed.xlsx` and `orders_v3_REALLY_FINAL.xlsx`. In one of them, the customer "Leah Martin" lives in City F, in another in City G: which one is right? Nobody knows. The problems of a flat file are always the same:

| Problem | Example at the shop | What a database does |
|---|---|---|
| **Redundancy** | a customer's address is copied onto each of their 28 orders | it is stored **only once** |
| **Inconsistency** | two rows for the same customer give two different cities | impossible: a single customer row, referenced by a number |
| **Invalid data** | a satisfaction score of 7, a "Market" channel that does not exist | **constraints** reject the entry |
| **Volume** | 10 million rows: the file no longer opens | the database reads only what it needs (thanks to *indexes*, 5.4) |
| **Simultaneous access** | two employees edit the file at the same time: one overwrites the other | **transactions** handle concurrent access (5.4) |
| **Complex questions** | "the City F customers who bought jewelry two months in a row" | a language made for it: **SQL** |

A **DBMS** (*database management system*) is the software that guarantees all this. The most common ones: **PostgreSQL** and **MySQL** (open source, very widespread on the web), **SQL Server** and **Oracle** (large companies), **SQLite** (a database in a simple file, present in your phone, your browser and Python), **BigQuery**, **Snowflake**, **Redshift** (*cloud* data warehouses). They all speak SQL, with slight regional accents (*dialects*).

### 5.1.2 The relational model

The relational model dates from 1970 (Edgar F. Codd, at IBM). It fits in a few words.

- A **table** (or *relation*) represents one type of thing: customers, products...
- A **column** (or *attribute*) is a property of that thing: `first_name`, `city`...
- A **row** (or *record*, or *tuple*) is one specific thing: customer no. 1.
- Each column has a **type** (integer, text, date...).

Here are three of the shop's customers in table form:

| customer_id | first_name | last_name | city |
|---|---|---|---|
| 1 | Wes | Harris | City C |
| 2 | Sam | Foster | City A |
| 3 | Adam | Miller | City F |

> 📐 **Rigorous definition.** Let $D_1,\dots,D_p$ be sets called **domains** (for example $D_1=\mathbb N$ for the numbers, $D_2=$ character strings). A **relation** $R$ with **schema** $R(A_1:D_1,\dots,A_p:D_p)$ is a **finite subset** of the Cartesian product
> $$R\ \subseteq\ D_1\times D_2\times\cdots\times D_p .$$
> Two important consequences, often forgotten: (1) since $R$ is a **set**, its rows have **no duplicates and no order**: asking for "the first row" makes no sense unless you specify a sorting criterion; (2) each cell contains **a single value** from its domain (we will come back to this with the first normal form, 5.4).

**Keys.** This is where the magic happens.

- A **candidate key** is a minimal set of columns that identifies a row **without ambiguity**. In `customers`, `customer_id` is one. The pair (`first_name`, `last_name`) is not: we will see in 5.2.4 that our own database contains three "Leah Foster" in three different cities, and even two "Anna Evans" who both live in City B. A name is **never** a good identifier.
- The **primary key** (PK) is the candidate key chosen as the official identifier. It can be neither empty (`NULL`) nor repeated. By convention, we use a **number** with no meaning (a *surrogate key*): it never changes, even if the person moves or changes their name.
- A **foreign key** (FK) is a column that **references the primary key of another table**. In `orders`, the `customer_id` column designates the customer who placed the order. This is how tables "talk to each other".
- **Referential integrity** is the rule that follows: a foreign key can only contain values that **exist** in the referenced table. You cannot record an order from customer no. 9999 if there is no such customer.

> 💡 **The address book analogy.** In your phone, you do not copy all of a contact's details into every text message; you keep one card for "Carla" and you write to "Carla". The card is the row in `customers`, its number is the primary key, and each message carries a foreign key to it.

**Relationships between tables** come in three types, depending on the number of rows on each side:

- **One-to-many (1–N)**: a customer places **several** orders, but each order is placed by **only one** customer. The foreign key goes on the "many" side (`orders.customer_id`).
- **Many-to-many (N–N)**: an order contains **several** products, and a product appears in **several** orders. One foreign key is no longer enough: we create an **association table** (or *junction table*) that contains one row per pair (order, product). This is the `order_lines` table, which also carries the attributes of the link: `quantity` and `unit_price`.
- **One-to-one (1–1)**: rare; in practice, the two tables are often merged.

An amusing special case: the **self-referencing** relationship. The shop has a referral program: a customer may have been **referred by another customer**. The `customers` table therefore references itself (`referrer_id` points to `customer_id`). We will use it for recursive queries (5.3).

Here is the complete **schema** of our database. Each box is a table; the label **PK** marks a primary key, **FK** a foreign key. A line links each foreign key (the "N" side, many) to the primary key it references (the "1" side).

![Schema of the shop's database: five tables. A line links each foreign key (N) to the primary key it references (1). The order_lines table is the association table between orders and products.](figures/ch05-er-schema.png)

> 📐 **Relational algebra: the math behind SQL.** SQL queries are the translation of five operations on sets, which Codd described as early as 1970. Knowing them gives you a lasting understanding that goes beyond the differences in syntax between DBMSs:
>
> | Operation | Notation | Meaning | SQL equivalent |
> |---|---|---|---|
> | **Selection** | $\sigma_{\text{condition}}(R)$ | keep certain **rows** | `WHERE` |
> | **Projection** | $\pi_{A_1,\dots,A_k}(R)$ | keep certain **columns** | `SELECT col1, col2` |
> | **Cartesian product** | $R\times S$ | **all pairs** (one row of $R$, one row of $S$) | `CROSS JOIN` |
> | **Join** | $R\bowtie_{\text{cond}}S=\sigma_{\text{cond}}(R\times S)$ | the pairs that satisfy a condition | `JOIN ... ON` |
> | **Union / difference** | $R\cup S$, $R\setminus S$ | sets of rows | `UNION`, `EXCEPT` |
>
> The most important row is the **join**: it is a **filtered** Cartesian product. We will see it "for real" in 5.2.5: 80 customers × 400 orders = 32,000 pairs, of which only 400 are the "right" ones.


### 5.1.3 Creating tables: a small example, then the supplied database

A table is created with the `CREATE TABLE` statement, which lists the columns, their types and their rules; it is filled with `INSERT`. Here, on an empty temporary database, we create two tables from the schema above, with two products.

```python
import sqlite3

trial = sqlite3.connect(":memory:")                 # an empty database, in memory
trial.executescript("""
CREATE TABLE categories (category_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(category_id),
    list_price REAL NOT NULL CHECK (list_price > 0));
INSERT INTO categories VALUES (1, 'Pottery');
INSERT INTO products VALUES (1, 'Decorative plate', 1, 45.0), (2, 'Ceramic bowl', 1, 18.0);
""")
print(trial.execute("SELECT name, list_price FROM products").fetchall())
```
<!--output-->
```text
[('Decorative plate', 45.0), ('Ceramic bowl', 18.0)]
```

Each line of `CREATE TABLE` is a direct translation of the schema: `PRIMARY KEY` for the primary key, `REFERENCES` for the foreign key, `NOT NULL` and `CHECK` for the rules (we go through them in 5.1.4). The file `data/shop.db`, **supplied with the book**, contains the complete database built in the same way, with its five tables. It was generated by the script `build/shop_db.py` from the file `data/orders.csv` of chapter 3, with a fixed seed: you will get exactly the same results as in the book. Rebuilding the whole database, step by step, is the subject of application 5.1 in the workbook.

| Table | Rows | Contents |
|---|---|---|
| `categories` | 4 | the product families (pottery, textiles, jewelry, cosmetics) |
| `products` | 16 | the catalog, with the list price |
| `customers` | 80 | the registered customers (14 of whom have never ordered), with their referrer if they have one |
| `orders` | 400 | the 400 orders from chapter 3, with a date and a customer added |
| `order_lines` | 693 | the details of each order, product by product |

The order lines are built so that the **sum** (quantity × price) for each order comes to **exactly** its amount. The price paid may differ from the list price, usually by a few percent (promotions, price changes during the year). This is why it is essential to **copy** the price into the order line instead of reading it again from the catalog: otherwise, a new list price would rewrite past sales.

A first look at the contents: how many rows per table, and a glimpse of the customers. (`SELECT *` means "all the columns" and `LIMIT 5` "only 5 rows"; the keyword `UNION ALL` stacks the results of several queries, we will come back to it.)

```sql
SELECT 'customers' AS "table", COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_lines', COUNT(*) FROM order_lines;
```
<!--output-->
```text
      table  row_count
  customers         80
     orders        400
order_lines        693
```

```sql
SELECT * FROM customers LIMIT 5;
```
<!--output-->
```text
 customer_id first_name last_name   city signup_date   phone referrer_id
           1        Wes    Harris City C  2024-12-14 7725588        None
           2        Sam    Foster City A  2024-12-16     NaN        None
           3       Adam    Miller City F  2024-12-16     NaN        None
           4       Anna     Brown City A  2024-12-18     NaN        None
           5       Anna    Miller City A  2024-12-30 7402250        None
```

Notice the `referrer_id` column: empty for most customers (it is a `NULL`), but when it is filled in, it contains the number of another customer. The empty `phone` of some customers is also a `NULL`: it has a few surprises in store for us in 5.2.7.

Now let us read together the lines of the first four orders, because this table is the heart of the database:

```sql
SELECT * FROM order_lines WHERE order_id <= 4;
```
<!--output-->
```text
 order_id  product_id  quantity  unit_price
        1           1         1       44.80
        2          10         1       34.50
        3           2         1       17.84
        3           3         1       64.42
        3          13         1        5.94
        4          11         1       15.57
        4          14         1       14.53
```

Order no. 1 has an amount of \$44.80 in the `orders` table: a single line here, product no. 1, one unit at \$44.80. Order no. 3 has an amount of \$88.20: three lines, three different products, one unit of each (17.84 + 64.42 + 5.94 = 88.20). The `orders` table does **not** say what is in the basket; `order_lines` does. This division is the mark of a good database.

> 🧪 **Why a two-column primary key?** In `order_lines`, the primary key is the **pair** (`order_id`, `product_id`): the same order cannot contain the same product twice on two separate lines; if the customer takes three, we write `quantity = 3`. This is a **composite key**.

### 5.1.4 Types and constraints: the database defends itself

Look at the `CREATE TABLE` statements again. Besides names and types, they contain **constraints**: rules that the database enforces **by itself**.

| Constraint | Example in our schema | Effect |
|---|---|---|
| `PRIMARY KEY` | `customer_id INTEGER PRIMARY KEY` | unique, non-empty identifier |
| `NOT NULL` | `first_name TEXT NOT NULL` | the value is required |
| `UNIQUE` | `name TEXT NOT NULL UNIQUE` (categories) | no duplicates |
| `CHECK` | `satisfaction BETWEEN 1 AND 5` | the value must satisfy a condition |
| `REFERENCES` | `customer_id ... REFERENCES customers(customer_id)` | foreign key (referential integrity) |

Let us see them at work by trying to record **absurd** data:

```python
attempts = {
    "unknown customer":   "INSERT INTO orders VALUES (9001, 9999, '2025-06-01', 'Website', 50, 2, 4)",
    "unknown channel":    "INSERT INTO orders VALUES (9002, 1, '2025-06-01', 'Market', 50, 2, 4)",
    "score of 7 out of 5": "INSERT INTO orders VALUES (9003, 1, '2025-06-01', 'Website', 50, 2, 7)",
    "missing first name": "INSERT INTO customers VALUES (500, NULL, 'Test', 'City H', '2025-06-01', NULL, NULL)",
}
for label, query in attempts.items():
    try:
        con.execute(query)
    except sqlite3.IntegrityError as error:
        print(f"{label:19s} -> rejected: {error}")
```
<!--output-->
```text
unknown customer    -> rejected: FOREIGN KEY constraint failed
unknown channel     -> rejected: CHECK constraint failed: channel IN ('Social', 'Website', 'Shop')
score of 7 out of 5 -> rejected: CHECK constraint failed: satisfaction BETWEEN 1 AND 5
missing first name  -> rejected: NOT NULL constraint failed: customers.first_name
```

Each piece of absurd data is **rejected with a clear message**, and the tables stay intact (the database keeps its 400 orders). This is the big difference from an Excel sheet, where nothing stops you from typing "seven" in the scores column. A well-designed database makes entry errors **impossible** instead of letting them slip in and silently distort an analysis.

> ⚠️ **SQLite peculiarities (good to know).** (1) SQLite enforces foreign keys only if you ask it to with `PRAGMA foreign_keys = ON` (the build script turns it on; with the supplied file, you must run it on every connection, because this setting is not stored in the file). Other DBMSs always enforce them. (2) SQLite is "flexible" about types: it would accept text in an integer column. PostgreSQL is strict. (3) SQLite has **no date type**: dates are stored as text in **ISO 8601** format (`'2025-06-01'`, year-month-day). This format has the advantage that **alphabetical order is chronological order**, so dates can be compared and sorted correctly as text. Never use `'06/01/2025'`: alphabetical sorting would give nonsense.

> ⚠️ **What about money?** We store amounts as `REAL` (floating-point numbers) for simplicity. In production, this is a **bad idea**: in chapter 1 (numerical analysis, 1.5), we saw that $0.1+0.2\neq0.3$ in binary. The right choices are an exact decimal type (`NUMERIC` / `DECIMAL`), or **integers** expressed in the smallest unit: in **cents**, \$44.80 is recorded as `4480`. The accountants will thank you.

### 5.1.5 SQL on a CSV file: import in five lines

One last practical remark. You will not always have a ready-made database: often, you will be sent a CSV. The pandas library can load it into SQLite in one go, and you can then use SQL on it: very handy for complicated aggregations or for practice.

```python
import pandas as pd

con_csv = sqlite3.connect(":memory:")                           # a temporary, empty database
pd.read_csv("data/orders.csv").to_sql("orders_csv", con_csv, index=False)
query = """SELECT channel, COUNT(*) AS orders, ROUND(AVG(amount), 2) AS average_order
           FROM orders_csv GROUP BY channel ORDER BY average_order DESC"""
print(pd.read_sql_query(query, con_csv))
```
<!--output-->
```text
   channel  orders  average_order
0     Shop     114          74.81
1  Website     148          59.50
2   Social     138          49.01
```

We find the counts per channel from chapter 3 (114 orders in the shop, 148 on the website, 138 on social media) and, as a bonus, the average order values: the shop has the most generous baskets. Notice the difference from the real database: here the table was **guessed** by pandas (no key, no constraint: application 5.2 in the workbook examines it), whereas our shop database was **designed**. A quick import is fine for exploring; a designed database is essential for working with others and over time.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 (rebuild the database) and 5.2 (import a CSV and give it a real schema), exercise 5.1.

> ✅ **Key takeaways**
>
> - A relational database stores each piece of information **in one single place**, in **tables** linked by **keys** (primary, foreign).
> - **Constraints** (`NOT NULL`, `CHECK`, `REFERENCES`...) enforce the business rules **automatically**.
> - A **many-to-many** relationship goes through an **association table** (`order_lines`).
> - SQL queries translate **relational algebra**: selection, projection, Cartesian product, join (= filtered product), union.
> - Dates: ISO 8601 format, as text. Money: exact decimals or integers (cents), never floats in production.


## 5.2 SQL queries: selection, joins, aggregation

> 💡 **Intuition.** SQL is a **declarative** language: you do not say *how* to find the result ("go through the table, compare, copy..."), you describe *what you want* ("the orders above \$100 placed through the Social channel"), and the database chooses the best method on its own. It is like ordering at a restaurant: you say "today's special, no onions", not the recipe.

### 5.2.1 Anatomy of a query: `SELECT ... FROM ...`

The basic query has two mandatory parts: **what** (`SELECT`, the columns) and **where** (`FROM`, the table).

```sql
SELECT order_id, channel, amount
FROM orders
LIMIT 4;
```
<!--output-->
```text
 order_id channel  amount
        1    Shop    44.8
        2 Website    34.5
        3  Social    88.2
        4  Social    30.1
```

You can **compute** new columns and **rename** them with `AS` (an *alias*). The shop's amounts include a 19% sales tax; let us compute the price before tax and the tax:

```sql
SELECT order_id,
       amount                           AS with_tax,
       ROUND(amount / 1.19, 2)          AS before_tax,
       ROUND(amount - amount / 1.19, 2) AS tax
FROM orders
LIMIT 4;
```
<!--output-->
```text
 order_id  with_tax  before_tax   tax
        1      44.8       37.65  7.15
        2      34.5       28.99  5.51
        3      88.2       74.12 14.08
        4      30.1       25.29  4.81
```

Here is the complete "all-in-one" query, with every possible clause, **in the order in which you write them**:

```text
SELECT   columns or calculations    -- what to display
FROM     table                      -- where it comes from
JOIN     other_table ON ...         -- link other tables
WHERE    condition on rows          -- which rows to keep
GROUP BY columns                    -- group
HAVING   condition on groups        -- which groups to keep
ORDER BY columns                    -- sort
LIMIT    n                          -- at most n rows
```

> ⚠️ **The writing order is not the execution order.** Logically, the database proceeds like this: (1) `FROM` / `JOIN` (assemble the rows), (2) `WHERE` (filter the rows), (3) `GROUP BY` (group), (4) `HAVING` (filter the groups), (5) `SELECT` (compute the requested columns), (6) `ORDER BY` (sort), (7) `LIMIT` (cut). A classic consequence: an alias defined in the `SELECT` does **not exist yet** when the `WHERE` runs (some DBMSs tolerate the alias in `ORDER BY` or `GROUP BY`, but not in `WHERE`; SQLite is an exception and accepts it even there, but do not count on it elsewhere). If a query rejects your alias in a `WHERE`, this is why.

> 📐 **Link with relational algebra (5.1.2).** A query `SELECT a, b FROM T WHERE c` reads $\pi_{a,b}\bigl(\sigma_c(T)\bigr)$: first the **selection** (the rows), then the **projection** (the columns). The vocabulary is misleading: SQL's `SELECT` corresponds to the *projection* of the algebra, not to its *selection*! The `WHERE` is the real selection.

### 5.2.2 Filtering with `WHERE`

`WHERE` keeps the rows for which the condition is **true**. The comparisons are `=` (a single equals sign, unlike Python), `<>` (different), `<`, `<=`, `>`, `>=`. Combine them with `AND`, `OR`, `NOT`.

```sql
SELECT COUNT(*) AS n
FROM orders
WHERE channel = 'Social' AND amount > 100;
```
<!--output-->
```text
 n
11
```

(Text goes between **single quotes**: `'Social'`. Double quotes are for column names.) So there are few large orders through the Social channel. To test a list of values, use `IN`; for an interval (**bounds included**), `BETWEEN`; to search for a pattern in text, `LIKE` (`%` stands for any sequence of characters, `_` for a single character):

```sql
SELECT COUNT(*) AS december_orders
FROM orders
WHERE order_date BETWEEN '2025-12-01' AND '2025-12-31';
```
<!--output-->
```text
 december_orders
              57
```

```sql
SELECT product_id, name, list_price
FROM products
WHERE name LIKE '%Scented%';
```
<!--output-->
```text
 product_id           name  list_price
         14  Scented water        14.0
         16 Scented candle        20.0
```

**Watch the precedence.** `AND` comes **before** `OR`, just as multiplication comes before addition. The expression `A OR B AND C` therefore reads `A OR (B AND C)`, which is not at all `(A OR B) AND C`. Let us measure the gap on an example. We want to count "the orders above \$100 placed through the Social channel or the website":

```sql
SELECT 'without parentheses' AS version, COUNT(*) AS n
FROM orders
WHERE channel = 'Social' OR channel = 'Website' AND amount > 100
UNION ALL
SELECT 'with parentheses', COUNT(*)
FROM orders
WHERE (channel = 'Social' OR channel = 'Website') AND amount > 100;
```
<!--output-->
```text
            version   n
without parentheses 152
   with parentheses  25
```

Without parentheses, the query counts **all** the orders from the Social channel (whatever the amount) *plus* the website orders above \$100: 152 rows. With parentheses, it counts the large orders (above \$100) from social media *or* the website: 25 rows. A factor of 6 in the result, because of two characters.

> ⚠️ **Golden rule.** As soon as you mix `AND` and `OR`, **use parentheses**, even when they are technically unnecessary. Your reader (and you, six months from now) will be grateful.

### 5.2.3 Sorting, limiting, removing duplicates

`ORDER BY` sorts (`ASC`, ascending, by default; `DESC`, descending). Remember (5.1.2) that without `ORDER BY`, **the order of the rows is not guaranteed**. `LIMIT n` keeps only the first `n`: essential for a "top 5".

```sql
SELECT order_id, order_date, channel, amount
FROM orders
ORDER BY amount DESC
LIMIT 5;
```
<!--output-->
```text
 order_id order_date channel  amount
      157 2025-06-23 Website   255.7
       61 2025-03-28 Website   243.8
      208 2025-07-31 Website   217.1
      243 2025-08-26    Shop   212.4
      362 2025-12-16    Shop   208.8
```

You can sort on several columns (`ORDER BY channel, amount DESC`: first by channel, then, within the same channel, from the largest to the smallest amount). `DISTINCT` removes duplicates:

```sql
SELECT DISTINCT city
FROM customers
ORDER BY city;
```
<!--output-->
```text
  city
City A
City B
City C
City D
City E
City F
City G
City H
```

Three useful details about these clauses. **(1)** You can sort on an **alias** defined in the `SELECT` (`ORDER BY revenue`) or on the **position** of the column (`ORDER BY 2`), but the first form is much more readable. **(2)** SQLite puts `NULL`s (5.2.7) **first** in an ascending sort and last in a descending sort; other DBMSs do the opposite, and most accept `NULLS FIRST` / `NULLS LAST` to make it explicit. **(3)** `LIMIT n OFFSET m` skips the first `m` rows before keeping `n`: this is the classic way to **paginate** a result (page 3 with 10 rows per page: `LIMIT 10 OFFSET 20`). Finally, remember that `LIMIT` without `ORDER BY` gives an **arbitrary** result: for a "top 5", sorting is mandatory.

### 5.2.4 Aggregating: `COUNT`, `SUM`, `AVG`, `GROUP BY`

So far, each row of the result matched one row of the table. The heart of data analysis is the opposite: **summarizing** many rows in a few numbers. The **aggregate functions** are `COUNT` (number of rows), `SUM` (sum), `AVG` (mean), `MIN`, `MAX`.

```sql
SELECT COUNT(*)                      AS order_count,
       COUNT(DISTINCT customer_id)   AS distinct_customers,
       ROUND(SUM(amount), 2)         AS revenue,
       ROUND(AVG(amount), 2)         AS average_order,
       MIN(amount)                   AS smallest,
       MAX(amount)                   AS largest
FROM orders;
```
<!--output-->
```text
 order_count  distinct_customers  revenue  average_order  smallest  largest
         400                  66  24098.3          60.25       8.6    255.7
```

The 400 orders add up to about \$24,098, an average order value of **\$60.25**: exactly the mean from chapter 3. SQL and pandas compute the same thing; only the syntax changes. Another interesting fact: of the 80 registered customers, **only 66** have placed at least one order.

> 💡 **A pandas ↔ SQL correspondence table** (which you will find again in 4.4): `df[df.channel == "Website"]` ↔ `WHERE channel = 'Website'`; `df.groupby("channel")["amount"].mean()` ↔ `SELECT channel, AVG(amount) ... GROUP BY channel`; `df.sort_values("amount")` ↔ `ORDER BY amount`.

**`GROUP BY`** splits the table into **groups** (one per value of the column) and applies the aggregations **within each group**. Here, per channel, are the number of orders, the average order value, the revenue, the mean satisfaction and the mean delivery time:

```sql
SELECT channel,
       COUNT(*)                        AS orders,
       ROUND(AVG(amount), 2)           AS average_order,
       ROUND(SUM(amount))              AS revenue,
       ROUND(AVG(satisfaction), 2)     AS satisfaction,
       ROUND(AVG(delivery_days), 2)    AS mean_delivery
FROM orders
GROUP BY channel
ORDER BY revenue DESC;
```
<!--output-->
```text
channel  orders  average_order  revenue  satisfaction  mean_delivery
Website     148          59.50   8807.0          3.79           4.70
   Shop     114          74.81   8528.0          4.49           0.00
 Social     138          49.01   6764.0          3.72           4.49
```

In a single nine-line query, we have a snapshot of the business. The **website** brings in the most revenue because it has the most orders; the **shop**, with fewer orders, has the highest average order value and the highest satisfaction (its delivery time is zero: customers leave with their purchase). The **Social** channel has the most modest baskets.

> ⚠️ **The `GROUP BY` rule.** In a `SELECT` with `GROUP BY`, each displayed column must be **either in the `GROUP BY` or inside an aggregate function**. Asking for `SELECT channel, amount ... GROUP BY channel` makes no sense: which value of `amount` should be chosen among the 148 rows of the "Website" group? (SQLite picks one, arbitrarily, without complaining; PostgreSQL refuses with an error, which is safer.)

**`WHERE` versus `HAVING`.** `WHERE` filters the **rows before** grouping; `HAVING` filters the **groups after** aggregation. You cannot write `WHERE COUNT(*) > 10`, because the count does not exist yet at that point.

```sql
SELECT city, COUNT(*) AS customers
FROM customers
GROUP BY city
HAVING COUNT(*) >= 11
ORDER BY customers DESC, city;
```
<!--output-->
```text
  city  customers
City A         13
City B         11
City G         11
City H         11
```

A very practical use of `GROUP BY ... HAVING`: **detecting duplicates**. Back to our remark in 5.1.2: can a customer be identified by first and last name? Let us look for the pairs that appear more than once (`GROUP_CONCAT` glues the cities together into a single text):

```sql
SELECT first_name, last_name, COUNT(*) AS namesakes, GROUP_CONCAT(city, ' / ') AS cities
FROM customers
GROUP BY first_name, last_name
HAVING COUNT(*) > 1
ORDER BY namesakes DESC, last_name;
```
<!--output-->
```text
first_name last_name  namesakes                   cities
      Leah    Foster          3 City A / City H / City E
      Theo     Smith          3 City A / City C / City F
      Anna     Evans          2          City B / City B
       Zoe    Garcia          2          City G / City F
      Elsa     Green          2          City D / City H
       Wes    Harris          2          City C / City A
       Lou    Miller          2          City H / City G
       Zoe     Moore          2          City E / City B
```

Eight first name and last name pairs appear several times, including three "Leah Foster"! And two "Anna Evans" live in the same city: without the `customer_id` number, it would be **impossible** to tell them apart. The primary key is not a luxury.

> 💡 **`COUNT(*)` or `COUNT(column)`?** `COUNT(*)` counts the **rows**. `COUNT(column)` counts the rows where the column is **not empty** (`NULL`): we will come back to this in 5.2.7, it is one of the great classics of counting errors.

### 5.2.5 Joins: linking tables

The problem: the `orders` table says *which customer number* placed each order, but not their name or their city. To display them together, you have to **join** the two tables.

**A join is a filtered Cartesian product.** Back to the relational algebra of 5.1.2: $R\bowtie_{\text{cond}}S=\sigma_{\text{cond}}(R\times S)$. Let us see it concretely. The Cartesian product "customers × orders" forms **all possible pairs** (one customer, one order), even absurd ones:

```sql
SELECT COUNT(*) AS possible_pairs
FROM customers CROSS JOIN orders;
```
<!--output-->
```text
 possible_pairs
          32000
```

There are indeed 80 × 400 = 32,000 pairs. But only **400** are "the right ones": those where the order's customer number is the customer's own. Filtering gives us the join:

```sql
SELECT COUNT(*) AS valid_pairs
FROM customers CROSS JOIN orders
WHERE customers.customer_id = orders.customer_id;
```
<!--output-->
```text
 valid_pairs
         400
```

This is exactly what `JOIN ... ON` does (we write it that way for readability, and because the engine runs it far more cleverly than by building the 32,000 pairs). The equivalent:

```sql
SELECT c.first_name, c.last_name, c.city, o.order_date, o.amount
FROM orders    AS o
JOIN customers AS c ON c.customer_id = o.customer_id
ORDER BY o.amount DESC
LIMIT 5;
```
<!--output-->
```text
first_name last_name   city order_date  amount
     Jules    Garcia City G 2025-06-23   255.7
       Lou     Smith City F 2025-03-28   243.8
      Nina     Evans City H 2025-07-31   217.1
       Sam    Foster City A 2025-08-26   212.4
       Sam    Foster City A 2025-12-16   208.8
```

Two details for readability: we give the **tables short aliases** (`o`, `c`), and we **prefix** each column with the table it comes from (`c.last_name`), which avoids ambiguity when two tables have a column with the same name (such as `customer_id`).

> 💡 **Reading a join.** `JOIN customers AS c ON c.customer_id = o.customer_id` reads: "for each order `o`, fetch the row of `customers` whose number is `o.customer_id` and attach its columns". Always: **foreign key = primary key**.

**Joining more than two tables** is done by chaining `JOIN`s. What is the revenue per **product category**? We have to go from `order_lines` to `products`, then to `categories`:

```sql
SELECT cat.name                                  AS category,
       SUM(l.quantity)                           AS units_sold,
       ROUND(SUM(l.quantity * l.unit_price))     AS revenue
FROM order_lines AS l
JOIN products    AS p   ON p.product_id    = l.product_id
JOIN categories  AS cat ON cat.category_id = p.category_id
GROUP BY cat.name
ORDER BY revenue DESC;
```
<!--output-->
```text
 category  units_sold  revenue
  Jewelry         200   7006.0
 Textiles         184   6994.0
  Pottery         180   6950.0
Cosmetics         196   3148.0
```

The first three categories are almost level (**jewelry** just edges out **textiles** and **pottery**, at around \$7,000 each); **cosmetics** sell in large numbers (196 units, almost as many as jewelry with 200) but at low prices, so their total is much lower. This kind of gap between "what sells the most" and "what earns the most" is exactly the kind of information we are looking for.

Remember also the promise made in 5.1.3: the order lines were supposed to be built so that each order "comes to" its amount. Let us check it, with a query that counts the **inconsistent** orders (those whose amount differs from the sum of their lines):

```sql
SELECT COUNT(*) AS inconsistent_orders
FROM (
    SELECT o.order_id
    FROM orders AS o
    JOIN order_lines AS l ON l.order_id = o.order_id
    GROUP BY o.order_id
    HAVING ABS(o.amount - SUM(l.quantity * l.unit_price)) > 0.005
);
```
<!--output-->
```text
 inconsistent_orders
                   0
```

Zero: everything is consistent. This kind of **consistency check** (known as a data quality test) is a reflex to have every time you receive a database. You have also just seen a **subquery** (the query in parentheses in the `FROM`); we come back to it in 5.2.6.

**`INNER JOIN` versus `LEFT JOIN`.** The plain `JOIN` (really `INNER JOIN`) keeps only the rows that **have a match on both sides**. A customer who has never ordered **disappears** from the result! If you want to keep *all* the customers, even those with no orders, use `LEFT JOIN`: every row of the **left** table is kept, and the columns of the right table are filled with `NULL` when there is no match.

```sql
SELECT c.customer_id, c.first_name, c.last_name, c.city
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id
LIMIT 6;
```
<!--output-->
```text
 customer_id first_name last_name   city
          10        Lou    Miller City H
          23       Hugo     Green City G
          31        Wes     Smith City E
          38       Theo     Evans City D
          42       Hugo    Garcia City B
          56       Lina    Foster City B
```


The six rows above are the first of the fourteen customers who registered but never bought anything: a valuable list for a win-back campaign ("10% off your first purchase"). The pattern **`LEFT JOIN ... WHERE right IS NULL`** ("the rows on the left with no match on the right") is one of the most useful in all of SQL. With an `INNER JOIN`, these fourteen customers would never have been found, since they have no order to join.

> 📐 **The four joins, in one sentence each.** `INNER`: the intersection (valid pairs only). `LEFT`: all the valid pairs, plus the rows on the left with no partner (filled in with `NULL`). `RIGHT`: the reverse (rarely used: you simply swap the two tables). `FULL`: both. SQLite supports `INNER`, `LEFT`, `CROSS` and, since version 3.39, `RIGHT` and `FULL`.

**The self-join.** Nothing prevents you from joining a table **with itself** (by giving it two different aliases). That is what you need to display, for each referred customer, the name of their referrer:

```sql
SELECT f.first_name || ' ' || f.last_name AS referral,
       r.first_name || ' ' || r.last_name AS referrer
FROM customers AS f
JOIN customers AS r ON r.customer_id = f.referrer_id
ORDER BY f.customer_id
LIMIT 5;
```
<!--output-->
```text
    referral    referrer
 Luke Garcia Paul Martin
  Zoe Hughes  Hugo Kelly
 Theo Garcia Paul Martin
Jules Garcia  Lou Miller
  Alex Kelly Anna Miller
```

(The `||` operator glues two texts together.) Imagine the same table read twice: once in the role of the referred friends (`f`), once in the role of the referrers (`r`).

**Set operations** `UNION` (union without duplicates), `UNION ALL` (union keeping duplicates), `INTERSECT` (intersection) and `EXCEPT` (difference) combine **two queries of the same shape**. How many customers have bought both in the shop and on the website?

```sql
SELECT COUNT(*) AS shop_and_website_customers
FROM (
    SELECT customer_id FROM orders WHERE channel = 'Shop'
    INTERSECT
    SELECT customer_id FROM orders WHERE channel = 'Website'
);
```
<!--output-->
```text
 shop_and_website_customers
                         21
```

### 5.2.6 Subqueries: a query inside a query

A **subquery** is a query placed in parentheses inside another one. There are three common uses.

**(a) A single value**, usable like a number: "the orders whose amount is above the mean".

```sql
SELECT COUNT(*) AS orders_above_the_mean,
       ROUND(AVG(amount), 2) AS their_mean_amount
FROM orders
WHERE amount > (SELECT AVG(amount) FROM orders);
```
<!--output-->
```text
 orders_above_the_mean  their_mean_amount
                   160              95.12
```

The subquery `(SELECT AVG(amount) FROM orders)` equals 60.25; the outer query therefore keeps the orders above that threshold. There are **160 out of 400**: 40%, well below half, the sign of a right-skewed distribution (the mean is above the median, 3.1.3).

**(b) A list of values**, with `IN`: "the customers who have placed at least one order above \$200".

```sql
SELECT c.customer_id, c.first_name, c.last_name
FROM customers AS c
WHERE c.customer_id IN (SELECT customer_id FROM orders WHERE amount > 200);
```
<!--output-->
```text
 customer_id first_name last_name
           2        Sam    Foster
          14      Jules    Garcia
          39        Lou     Smith
          71       Nina     Evans
```

**(c) An existence condition**, with `EXISTS`: "the customers who have already bought in the shop". Here the subquery is **correlated**: it refers to the current row of the outer query (`customers.customer_id`).

```sql
SELECT COUNT(*) AS customers_seen_in_the_shop
FROM customers
WHERE EXISTS (SELECT 1 FROM orders AS o
              WHERE o.customer_id = customers.customer_id AND o.channel = 'Shop');
```
<!--output-->
```text
 customers_seen_in_the_shop
                         26
```

> 💡 **When should you prefer a join to a subquery?** Both often work. A simple rule: if you need columns from the other table in the result, **join**. If the other table only serves as a **filter** (existence, membership), **`EXISTS` / `IN`**. CTEs (5.3) will make nested queries much more readable.

### 5.2.7 The traps: `NULL` and dates

Two sources of error keep coming back in beginners' queries (and everyone else's): **missing** values (`NULL`), which follow a three-valued logic that intuition does not guess, and **dates**, which are text in disguise. This subsection deals with them one after the other.

#### `NULL`: neither zero nor empty text, but "**unknown**"

`NULL` means "**missing or unknown value**". It is not zero, and it is not empty text. And it follows a **three-valued** logic: true, false and *unknown*. Any comparison with `NULL` gives *unknown*: `NULL = NULL` is not true (are two unknowns equal? We do not know!), and `NULL <> 5` is not true either. And `WHERE` keeps only the rows that are **true**.

In our database, the `phone` column contains `NULL`s (the customer did not give a number). Let us count:

```sql
SELECT COUNT(*)                     AS customers,
       COUNT(phone)                 AS with_phone,
       SUM(phone IS NULL)           AS without_phone
FROM customers;
```
<!--output-->
```text
 customers  with_phone  without_phone
        80          65             15
```

`COUNT(*)` counts the 80 rows; `COUNT(phone)` ignores the `NULL`s and counts only 65. (In SQLite, `phone IS NULL` is 1 or 0, hence the sum.) The **right** way to test for a missing value is `IS NULL` (or `IS NOT NULL`). Here is what happens if you naively write `= NULL`:

```sql
SELECT COUNT(*) AS with_equals_null
FROM customers
WHERE phone = NULL;
```
<!--output-->
```text
 with_equals_null
                0
```

Result: **zero**, even though there are customers without a phone, and no error message. A second, sneakier trap: the **"different from" filter** that forgets the unknowns.

```sql
SELECT (SELECT COUNT(*) FROM customers WHERE phone <> '7725588')                   AS different,
       (SELECT COUNT(*) FROM customers WHERE phone <> '7725588' OR phone IS NULL)  AS different_or_unknown;
```
<!--output-->
```text
 different  different_or_unknown
        64                    79
```

Of the 80 customers, only one has the number `7725588`; so we would expect 79 "other" customers. The `<>` filter finds only **64**: the fifteen customers without a phone have vanished, because for them the condition is not "true" but "unknown". You have to add `OR phone IS NULL` explicitly.

Aggregate functions, for their part, **ignore** `NULL`s: `AVG(referrer_id)` averages only the referred customers (which makes no sense anyway, a number that identifies someone is not a quantity). To replace a `NULL` with a default value, use **`COALESCE`**, which returns its first non-empty argument:

```sql
SELECT customer_id, first_name, COALESCE(phone, '(not provided)') AS phone
FROM customers
LIMIT 4;
```
<!--output-->
```text
 customer_id first_name          phone
           1        Wes        7725588
           2        Sam (not provided)
           3       Adam (not provided)
           4       Anna (not provided)
```

Finally, the **most dangerous** trap in the chapter: `NOT IN` with a subquery that contains a `NULL`. Let us look for the customers who **have not referred anyone**, that is, whose number never appears in the `referrer_id` column:

```sql
SELECT (SELECT COUNT(*) FROM customers
        WHERE customer_id NOT IN (SELECT referrer_id FROM customers))                       AS naive,
       (SELECT COUNT(*) FROM customers
        WHERE customer_id NOT IN (SELECT referrer_id FROM customers WHERE referrer_id IS NOT NULL)) AS corrected,
       (SELECT COUNT(*) FROM customers AS c
        WHERE NOT EXISTS (SELECT 1 FROM customers AS f WHERE f.referrer_id = c.customer_id)) AS with_not_exists;
```
<!--output-->
```text
 naive  corrected  with_not_exists
     0         55               55
```

The naive version gives **zero** (so every customer has referred someone? That is absurd); the other two give 55. Why? The list `(SELECT referrer_id FROM customers)` contains `NULL`s (all the customers who were not referred). Now, `x NOT IN (a, b, NULL)` reads `x <> a AND x <> b AND x <> NULL`; the last term is *unknown*, so the whole thing is never true, whatever the value of `x`. The filter removes every row without the slightest warning.

> ⚠️ **Practical rule.** To express "is not in the other table", use **`NOT EXISTS`** (immune to `NULL`s) or `LEFT JOIN ... IS NULL`, or failing that add `WHERE col IS NOT NULL` in the subquery. Avoid `NOT IN (subquery)` on a column that may contain `NULL`s.

#### Dates

As we said in 5.1.4, SQLite stores dates as ISO 8601 text; you handle them with the functions `strftime`, `date` and `julianday`. The analyst's first reflex: **group by month**.

```sql
SELECT strftime('%Y-%m', order_date)  AS month,
       COUNT(*)                       AS orders,
       ROUND(SUM(amount))             AS revenue
FROM orders
GROUP BY month
ORDER BY month;
```
<!--output-->
```text
  month  orders  revenue
2025-01      16    996.0
2025-02      20   1168.0
2025-03      25   1687.0
2025-04      36   1843.0
2025-05      36   2314.0
2025-06      33   2491.0
2025-07      42   2571.0
2025-08      44   2435.0
2025-09      31   1713.0
2025-10      20   1272.0
2025-11      40   2284.0
2025-12      57   3325.0
```

`strftime('%Y-%m', ...)` extracts "year-month" (`%Y` year, `%m` month, `%d` day, `%w` day of the week, 0 = Sunday). We can see the seasonality: a low in January and February, a strong summer, a small dip in October, and the holiday peak in **December** (57 orders, \$3,325).

Other useful operations: `date('2025-12-31', '-90 days')` (subtract a duration), `julianday(d2) - julianday(d1)` (number of days between two dates).

```sql
SELECT date('2025-12-31', '-90 days')          AS ninety_days_ago,
       date('2025-03-15', 'start of month')    AS start_of_month,
       CAST(julianday('2025-12-31') - julianday('2025-01-01') AS INTEGER) AS days_elapsed;
```
<!--output-->
```text
ninety_days_ago start_of_month  days_elapsed
     2025-10-02     2025-03-01           364
```

> ⚠️ **Never use `date('now')` in an analysis that is meant to be reproducible.** `'now'` changes every day: your query will give a different result tomorrow, and nobody will be able to rerun it. In this book, "today's date" is **fixed** at **December 31, 2025** (the database's cutoff date). In a company, the cutoff date is passed as a parameter.

### 5.2.8 `CASE WHEN`: classify and cross-tabulate

`CASE WHEN` is SQL's "if... then... else". It is used to create **classes** from a numerical variable and, combined with `SUM`, to build **cross tabulations**. Here is the first use: splitting the orders by delivery time, to see whether customers who wait longer are less satisfied.

```sql
SELECT CASE WHEN delivery_days = 0 THEN '0 d (pickup)'
            WHEN delivery_days <= 3 THEN '1 to 3 d'
            WHEN delivery_days <= 6 THEN '4 to 6 d'
            ELSE '7 d or more' END      AS delivery_time,
       COUNT(*)                         AS orders,
       ROUND(AVG(satisfaction), 2)      AS mean_satisfaction
FROM orders
GROUP BY delivery_time
ORDER BY MIN(delivery_days);
```
<!--output-->
```text
delivery_time  orders  mean_satisfaction
 0 d (pickup)     114               4.49
     1 to 3 d      88               4.03
     4 to 6 d     156               3.76
  7 d or more      42               3.17
```

Satisfaction **falls steadily** with delivery time: from 4.49 for a pickup in the shop to 3.17 for a week or more. This is exactly the relationship we brought out with correlation in chapter 3, found again here with simple SQL aggregations. (As always, be careful not to jump to causality: shop pickup differs from online orders in many other ways.)

The second use, `SUM(CASE WHEN channel = 'Website' THEN amount ELSE 0 END)`, puts each channel in its own column: this is a **cross tabulation** (*pivot*). SQL has no universal command for it, and this trick is almost always enough.

> 📒 **Practice.** Workbook, chapter 5: applications 5.3 (the ten best customers), 5.4 (revenue by month and by channel) and 5.5 (dormant customers), exercises 5.2 to 5.7.

> ✅ **Key takeaways**
>
> - Writing order: `SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT`. Execution order: `FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`.
> - `WHERE` filters the **rows** (before grouping); `HAVING` filters the **groups** (after).
> - A **join** is a Cartesian product filtered by `foreign key = primary key`. `LEFT JOIN` keeps the rows with no match: it is the tool for finding "those who have never...".
> - `NULL` = "unknown": test it with `IS NULL`, never with `=`. `COUNT(col)` ignores `NULL`s. Beware of `NOT IN` when the list may contain a `NULL`.
> - Dates in ISO 8601, `strftime` to group, never `date('now')` in a reproducible analysis.
> - Use **parentheses** whenever `AND` and `OR` are mixed.


## 5.3 Window functions and CTEs

> 💡 **Intuition.** With `GROUP BY` (5.2.4), you **collapse** the rows: a hundred orders become a single "total" row. But often you want to keep each order **and**, next to it, compare it with the rest: "is this order above the average for its channel?", "what is its rank?", "how many days since the same customer's previous order?". A **window function** computes a result over a *group of neighboring rows*, **without reducing the number of rows**. It is the tool that separates the beginner analyst from the experienced one.

### 5.3.1 The principle: `function(...) OVER (...)`

Back to the orders. We would like to see, for each order, **the average order value of its channel** and the gap between the two. With `GROUP BY`, we would get 3 rows (one per channel) and lose the orders. With a window:

```sql
SELECT order_id, channel, amount,
       ROUND(AVG(amount) OVER (PARTITION BY channel), 2)          AS channel_mean,
       ROUND(amount - AVG(amount) OVER (PARTITION BY channel), 2) AS gap
FROM orders
ORDER BY order_id
LIMIT 6;
```
<!--output-->
```text
 order_id channel  amount  channel_mean    gap
        1    Shop    44.8         74.81 -30.01
        2 Website    34.5         59.50 -25.00
        3  Social    88.2         49.01  39.19
        4  Social    30.1         49.01 -18.91
        5    Shop   110.1         74.81  35.29
        6 Website    39.8         59.50 -19.70
```

Every order is still there, and two columns have been added. For example, order no. 1 (shop, \$44.80) is \$30.01 **below** the shop's average order value (\$74.81), while order no. 3 (Social, \$88.20) is \$39.19 **above** that of the Social channel (\$49.01). An \$88 order is "large" on the Social channel but "average" in the shop: the gap from its own channel says more than the raw amount.

The syntax is always: **`function(...) OVER ( PARTITION BY ... ORDER BY ... frame )`**.

| Part | Role | Analogy |
|---|---|---|
| `function(...)` | the calculation (`AVG`, `SUM`, `RANK`, `LAG`...) | what we measure |
| `PARTITION BY` | splits into **independent groups** (optional; without it, a single partition = the whole table) | "within each channel" |
| `ORDER BY` | **orders** the rows in each partition | "from oldest to most recent" |
| frame (`ROWS BETWEEN ...`) | which neighboring rows are taken into account for the current row | "the last 3 rows" |

> 📐 **Precise definition.** For **each row** $r$, the database determines its **partition** $P(r)$ (the rows with the same value of `PARTITION BY`), sorts them by `ORDER BY`, then takes a **frame** $F(r)\subseteq P(r)$ (for example "from the first row of the partition up to $r$"). The result for row $r$ is $f\bigl(F(r)\bigr)$: the function applied to that subset. `GROUP BY` is the degenerate case where all the rows of a partition receive **the same** result, which is then reduced to a single row. The number of rows in a window's result, on the other hand, is **the same** as in the input.

### 5.3.2 Rankings: `ROW_NUMBER`, `RANK`, `DENSE_RANK`

Three functions number the rows of a partition in the requested order. They differ **only** in how they treat **ties**. A minimal example, ranking five customers by their satisfaction score (two scores of 5, two of 3), built directly with `VALUES`:

```sql
WITH scores(customer, score) AS (
    VALUES ('Leah', 5), ('Noah', 5), ('Mia', 4), ('Hugo', 3), ('Zoe', 3)
)
SELECT customer, score,
       ROW_NUMBER() OVER (ORDER BY score DESC) AS row_number,
       RANK()       OVER (ORDER BY score DESC) AS rank,
       DENSE_RANK() OVER (ORDER BY score DESC) AS dense_rank
FROM scores;
```
<!--output-->
```text
customer  score  row_number  rank  dense_rank
    Leah      5           1     1           1
    Noah      5           2     1           1
     Mia      4           3     3           2
    Hugo      3           4     4           3
     Zoe      3           5     4           3
```

Read it column by column:

- `ROW_NUMBER`: 1, 2, 3, 4, 5. No tie is recognized: the choice between Leah and Noah is **arbitrary** (if you want a reproducible result, add a second sorting criterion).
- `RANK`: 1, 1, 3, 4, 4. Ties share the same rank, and **the next rank is skipped** (as at the Olympic Games: two gold medals, no silver, then the bronze).
- `DENSE_RANK`: 1, 1, 2, 3, 3. The ranks are **consecutive**, with no gaps.

(By the way: `WITH scores(...) AS (...)` is a **CTE**, which we study in 5.3.5.) Here is a real case: ranking the **three largest orders of each channel**. The most natural thing would be to write `WHERE ROW_NUMBER() OVER (...) <= 3`, but that is **forbidden**: the `WHERE` runs *before* the windows are computed (see the execution order in 5.2.1). So we compute the rank in an inner query, and filter in the outer query:

```sql
SELECT channel, position, order_id, order_date, amount
FROM (
    SELECT channel, order_id, order_date, amount,
           ROW_NUMBER() OVER (PARTITION BY channel ORDER BY amount DESC) AS position
    FROM orders
)
WHERE position <= 3
ORDER BY channel, position;
```
<!--output-->
```text
channel  position  order_id order_date  amount
   Shop         1       243 2025-08-26   212.4
   Shop         2       362 2025-12-16   208.8
   Shop         3       115 2025-05-15   189.2
 Social         1       140 2025-06-10   166.1
 Social         2        59 2025-03-27   159.9
 Social         3       125 2025-05-23   127.3
Website         1       157 2025-06-23   255.7
Website         2        61 2025-03-28   243.8
Website         3       208 2025-07-31   217.1
```

This pattern (**"top N per group"**) is one of the most frequent, in job interviews as well as at work: "the 3 best salespeople per region", "each customer's latest purchase" (`ROW_NUMBER() ... ORDER BY date DESC`, then `position = 1`).

### 5.3.3 Running totals and moving averages: the window frame

Let us add `ORDER BY` to the window of a sum: we get a **running total**. Here is how monthly revenue evolves: the total month by month, the **running total since January**, and a **three-month moving average** (the current month and the two before it), which smooths out the fluctuations to show the trend more clearly.

```sql
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           ROUND(SUM(amount))            AS revenue
    FROM orders
    GROUP BY month
)
SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month)                                  AS running_total,
       ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS moving_average_3_months
FROM monthly
ORDER BY month;
```
<!--output-->
```text
  month  revenue  running_total  moving_average_3_months
2025-01    996.0          996.0                    996.0
2025-02   1168.0         2164.0                   1082.0
2025-03   1687.0         3851.0                   1284.0
2025-04   1843.0         5694.0                   1566.0
2025-05   2314.0         8008.0                   1948.0
2025-06   2491.0        10499.0                   2216.0
2025-07   2571.0        13070.0                   2459.0
2025-08   2435.0        15505.0                   2499.0
2025-09   1713.0        17218.0                   2240.0
2025-10   1272.0        18490.0                   1807.0
2025-11   2284.0        20774.0                   1756.0
2025-12   3325.0        24099.0                   2294.0
```

The clause **`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`** defines the frame: "the two previous rows plus the current row". In January there is no previous row: the "three-month average" uses only one value (996), then two in February. In a serious report, you would hide these first two values.

![Left: the shop's monthly revenue in 2025 (bars) and its three-month moving average (orange curve). Right: cumulative revenue since January. The data are those of the previous query.](figures/ch05-monthly-revenue.png)

The chart brings out what the numbers hide: the moving average (orange curve) smooths away the October dip and the December rebound, but clearly shows the **trend**: a climb until summer, a decline in the fall, then a rebound at the end of the year. The running total reaches \$24,099 in December (up to rounding: each month was rounded to the dollar before being added up; the true total is \$24,098.30, as the chart on the right shows).

> ⚠️ **The tie trap with `ORDER BY`.** When you write `SUM(...) OVER (ORDER BY ...)` **without** specifying a frame, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, and `RANGE` groups together all the rows that are **tied** on the sorting column: they receive the **same** running total. An illustration on the first six orders, two of which (no. 2 and no. 3) are from the same day:

```sql
SELECT order_id, order_date, amount,
       SUM(amount) OVER (ORDER BY order_date)                                      AS total_range,
       SUM(amount) OVER (ORDER BY order_date, order_id ROWS UNBOUNDED PRECEDING)   AS total_row_by_row
FROM orders
WHERE order_id <= 6
ORDER BY order_date, order_id;
```
<!--output-->
```text
 order_id order_date  amount  total_range  total_row_by_row
        1 2025-01-03    44.8         44.8              44.8
        2 2025-01-04    34.5        167.5              79.3
        3 2025-01-04    88.2        167.5             167.5
        4 2025-01-05    30.1        197.6             197.6
        5 2025-01-08   110.1        307.7             307.7
        6 2025-01-09    39.8        347.5             347.5
```

Orders 2 and 3 (same day) show the **same** `total_range`: the sum of both at once, which is not a "row-by-row running total". For a row-by-row running total, always specify **`ROWS`** and a complete order (one that breaks ties, here with `order_id`). This is one of the rare occasions when a window without an explicit frame gives an unexpected result.

### 5.3.4 Comparing with the previous row: `LAG` and `LEAD`

`LAG(column)` returns the value from the **previous** row (in the window's order); `LEAD(column)`, from the **next** row. It is the tool for changes over time: "compared with last month", "since the last order". Let us start with **monthly revenue growth**, in percent:

```sql
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month,
           ROUND(SUM(amount))            AS revenue
    FROM orders
    GROUP BY month
)
SELECT month, revenue,
       LAG(revenue) OVER (ORDER BY month)                                        AS previous_month,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS change_pct
FROM monthly
ORDER BY month;
```
<!--output-->
```text
  month  revenue  previous_month  change_pct
2025-01    996.0             NaN         NaN
2025-02   1168.0           996.0        17.3
2025-03   1687.0          1168.0        44.4
2025-04   1843.0          1687.0         9.2
2025-05   2314.0          1843.0        25.6
2025-06   2491.0          2314.0         7.6
2025-07   2571.0          2491.0         3.2
2025-08   2435.0          2571.0        -5.3
2025-09   1713.0          2435.0       -29.7
2025-10   1272.0          1713.0       -25.7
2025-11   2284.0          1272.0        79.6
2025-12   3325.0          2284.0        45.6
```

The first row has no predecessor: `LAG` returns `NULL` (which pandas displays as `NaN`). The strongest increases are in November (+79.6%), December (+45.6%) and March (+44.4%), the sharpest drop in September (−29.7%).

A second, richer use: **the time between two successive orders by the same customer**. `LAG(order_date)` computed *within the customer's partition* gives the date of their previous order (dates are ISO text; `julianday` converts them into numbers of days). On average, how many days separate two successive purchases by the same customer? We first compute the intervals, then summarize them:

```sql
WITH purchases AS (
    SELECT customer_id, order_date,
           LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_date
    FROM orders
)
SELECT COUNT(*)                                                      AS intervals,
       ROUND(AVG(julianday(order_date) - julianday(previous_date)), 1) AS mean_gap_days,
       MIN(julianday(order_date) - julianday(previous_date))         AS minimum,
       MAX(julianday(order_date) - julianday(previous_date))         AS maximum
FROM purchases
WHERE previous_date IS NOT NULL;
```
<!--output-->
```text
 intervals  mean_gap_days  minimum  maximum
       334           40.2      0.0    320.0
```

334 intervals: 400 orders minus 66 "first orders" (one per active customer, with no previous order). On average, **40 days** separate two purchases by the same customer, with extremes ranging from 0 (two orders on the same day) to 320 days. This is exactly the ingredient of a classic retail indicator: the **repurchase cycle**. It helps you choose, for example, the ideal date for a reminder email: after 40 days without a purchase, a customer is already "late" compared with the norm.

### 5.3.5 CTEs: giving a step a name

You have already met them in this chapter. A **CTE** (*Common Table Expression*) is a **named** query, declared at the top with `WITH name AS ( ... )`, which you then use as if it were a table. It changes **nothing** in the result compared with a nested subquery (5.2.6): it changes the **readability**. Compare, for the same question, nesting:

```text
SELECT ... FROM (SELECT ... FROM (SELECT ... FROM orders GROUP BY ...) GROUP BY ...) WHERE ...
```

and splitting into named steps:

```text
WITH step1 AS (SELECT ... FROM orders GROUP BY ...),
     step2 AS (SELECT ... FROM step1 ...)
SELECT ... FROM step2 WHERE ...
```

The second form reads **from top to bottom**, like a script: you can check each step on its own, which is invaluable for debugging. You can chain several CTEs (separated by commas); each can use the ones before it.

Two practical remarks. **(1)** A CTE is visible only **within the query** that declares it: it is not saved in the database (for that, there are views, 5.4.4). **(2)** Nothing forces you to split: a simple query does not need a CTE. The rule is readability: as soon as you nest two levels of subqueries, or need the same intermediate result in two places, give the step a name.

### 5.3.6 Recursive CTEs: queries that call themselves

A CTE can **refer to itself**: it is then a **recursive** CTE (`WITH RECURSIVE`). It always has two parts linked by `UNION ALL`: a **base case** (the starting point) and a **recursive step** (how to go from the previous row to the next), with a stopping condition. As in Python, you need a base case *and* a stopping condition, otherwise the query runs forever.

The simplest example: generating the squares of the integers from 1 to 5.

```sql
WITH RECURSIVE n(i) AS (
    SELECT 1                                  -- base case: start from 1
    UNION ALL
    SELECT i + 1 FROM n WHERE i < 5           -- step: add 1, as long as i < 5
)
SELECT i, i * i AS square FROM n;
```
<!--output-->
```text
 i  square
 1       1
 2       4
 3       9
 4      16
 5      25
```

The database proceeds like this: it writes the row `1`; for each newly produced row, it applies the step (`1` gives `2`, `2` gives `3`...) until `WHERE i < 5` stops the production.

**First use, building a calendar:** you generate *all* the days of the year, then join them to the orders with a `LEFT JOIN` so as not to forget the days without sales (without it, daily averages would be overestimated); this is application 5.7 in the workbook.

**Second use: walking through a hierarchy.** The `customers` table contains the referrals: a customer may have been referred by another, who was also referred... It is a **tree**. How deep? How many referrals (direct or not) does each ambassador have? A join can only go through a fixed number of levels; a recursive CTE goes through them all. Base case: the customers **with no referrer** (the "roots"). Step: add the people they referred, then the people those people referred...

```sql
WITH RECURSIVE network(customer_id, root, depth) AS (
    SELECT customer_id, customer_id, 0 FROM customers WHERE referrer_id IS NULL
    UNION ALL
    SELECT c.customer_id, n.root, n.depth + 1
    FROM customers AS c JOIN network AS n ON c.referrer_id = n.customer_id
)
SELECT n.root, c.first_name || ' ' || c.last_name AS ambassador,
       COUNT(*) - 1 AS referrals, MAX(n.depth) AS generations
FROM network AS n JOIN customers AS c ON c.customer_id = n.root
GROUP BY n.root ORDER BY referrals DESC LIMIT 4;
```
<!--output-->
```text
 root  ambassador  referrals  generations
   10  Lou Miller          5            4
    7 Paul Martin          4            3
    1  Wes Harris          4            3
    5 Anna Miller          3            3
```

The first network is that of customer no. 10: **5 referrals over 4 generations**. (`COUNT(*) - 1`: we do not count the root itself.) Application 5.8 in the workbook displays each member's full referral chain (a "path" glued together along the tree) and turns to the revenue generated by a network, the basis for a referral bonus.

> ⚠️ **Recursion and safety.** If the referrals contained a **cycle** (A refers B who refers A), the recursion would run forever. Here that is impossible, since a referrer always has a smaller number, hence an earlier signup, than the person they referred (we guaranteed this when building the database, 5.1.3); but on real data, always add a **stopping condition** (a maximum depth, for example `WHERE depth < 10`). It is the equivalent of the `while` loop that never ends.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 (RFM segmentation with `NTILE`), 5.7 (a complete calendar) and 5.8 (referral network), exercises 5.8 to 5.10.

> ✅ **Key takeaways**
>
> - A **window** function (`... OVER (PARTITION BY ... ORDER BY ...)`) computes over a group of rows **without reducing** their number; `GROUP BY` reduces them.
> - **Rankings**: `ROW_NUMBER` (never any ties), `RANK` (ties and gaps), `DENSE_RANK` (ties without gaps). The **top N per group** goes through an inner query or a CTE.
> - **Running totals, moving averages**: `SUM/AVG(...) OVER (ORDER BY ... ROWS BETWEEN ...)`. Specify `ROWS` to avoid the tie trap.
> - **`LAG` / `LEAD`** give the value of the previous / next row: changes and time between events.
> - A **CTE** (`WITH name AS (...)`) names a step and makes the query readable from top to bottom. A **recursive** CTE (`WITH RECURSIVE`) generates sequences (calendars) and walks through hierarchies (referrals, organization charts).


## 5.4 Normalization and schema design

> 💡 **Intuition.** Why did we split the shop's data into five tables, instead of a single big one, as in Excel? Because a single table **repeats** the same information (a customer's city appears on each of their orders), and **everything that is repeated ends up contradicting itself**. **Normalization** is the method of storing each fact **only once**, in its proper place. This section explains *why* the schema of 5.1 is good, and gives you the method to design one yourself. We will end with two topics of **performance and reliability**: indexes and transactions.

### 5.4.1 The problem: the big single sheet

Suppose the owner had kept her spreadsheet habit: **a single sheet** with one row per item sold, containing everything we know about the order, the customer and the product. Let us build this sheet for the **first eight orders**, by gluing the five tables of 5.1 together with joins (to do so, we create in the database some working tables prefixed with `ex_`, which are deleted at the end of the section).


Here is an extract from the sheet: the rows of customers no. 3 and no. 5 (only a few columns, to fit the width).

```sql
SELECT order_id, product_id, customer_id, first_name, city, product_name, category_name, quantity
FROM ex_sheet
WHERE customer_id IN (3, 5)
ORDER BY order_id, product_id;
```
<!--output-->
```text
 order_id  product_id  customer_id first_name   city          product_name category_name  quantity
        3           2            3       Adam City F          Ceramic bowl       Pottery         1
        3           3            3       Adam City F     Hand-painted vase       Pottery         1
        3          13            3       Adam City F        Olive oil soap     Cosmetics         1
        5           8            5       Anna City A     Embroidered pouch      Textiles         2
        5           9            5       Anna City A           Silver ring       Jewelry         1
        5          15            5       Anna City A              Body oil     Cosmetics         1
        8           4            5       Anna City A Large serving platter       Pottery         2
        8           5            5       Anna City A          Cotton throw      Textiles         1
```

Look at customer no. 5, Anna Miller: she appears on **five rows**, and her city "City A" is written five times. The same goes for product no. 9 (Silver ring) and its category "Jewelry". This redundancy causes three kinds of problems, called **anomalies**.

**1. Update anomaly.** Anna moves to City G. The owner's employee corrects only **one** row out of five (and forgets the others):

```sql
UPDATE ex_sheet SET city = 'City G'
WHERE customer_id = 5 AND order_id = 8 AND product_id = 5;
```

```sql
SELECT customer_id, first_name, last_name, city, COUNT(*) AS row_count
FROM ex_sheet
WHERE customer_id = 5
GROUP BY customer_id, first_name, last_name, city;
```
<!--output-->
```text
 customer_id first_name last_name   city  row_count
           5       Anna    Miller City A          4
           5       Anna    Miller City G          1
```

Two cities for the same person: we no longer know which one is true. This is exactly the story of "Leah Martin" in 5.1.1. In our real database, this mistake is **impossible**: a customer's city is written in only one place.

> ⚠️ **An inconsistency does not go away by itself.** Even a `SELECT DISTINCT customer_id, city` cannot "choose" the right city: it returns both. Contradictory duplicates are **genuinely** wrong information, which only a human can settle. Let us restore the original city for what follows, with a reverse `UPDATE`.


**2. Insertion anomaly.** The owner wants to add a new product to the catalog, not yet sold. Impossible: the sheet has room only for *order lines*, and the primary key requires an order number. The database answers: `NOT NULL constraint failed: ex_sheet.order_id`.


(And if we removed the constraint, we would have a row full of holes.)

**3. Deletion anomaly.** Which products appear on only **one** row of the sheet? For those, deleting that row (for example because the order is canceled) would erase **every trace of the product**: its name, its category, its list price.

```sql
SELECT product_id, product_name, list_price, MIN(order_id) AS only_order
FROM ex_sheet
GROUP BY product_id
HAVING COUNT(*) = 1
ORDER BY product_id;
```
<!--output-->
```text
 product_id          product_name  list_price  only_order
          1      Decorative plate        45.0           1
          3     Hand-painted vase        65.0           3
          4 Large serving platter        38.0           8
         10               Pendant        35.0           2
         11       Beaded bracelet        15.0           4
         13        Olive oil soap         6.0           3
         14         Scented water        14.0           4
         15              Body oil        24.0           5
```

Canceling order no. 5 would make the body oil disappear from the catalog: we meant to delete *a sale* and we lost *a product*.

In short: in a table, **every fact must be about a single subject**. A customer, a product, an order and a sale are four different subjects; mixing them in the same table causes these three anomalies.

### 5.4.2 Functional dependencies: the theory behind normalization

> 📐 **Definition.** In a table $R$ with attributes $A$, we say that $X$ **functionally determines** $Y$, written $X\to Y$ (with $X,Y\subseteq A$), if two rows with the **same value of $X$** **necessarily have the same value of $Y$**:
> $$\forall\,t_1,t_2\in R,\quad t_1[X]=t_2[X]\ \Longrightarrow\ t_1[Y]=t_2[Y].$$
> Examples in our sheet: `customer_id` $\to$ `city` (a customer has only one city); `product_id` $\to$ `list_price`; but **not** `city` $\to$ `customer_id` (several customers live in City A).

A primary key is a special case: $K$ is a **key** of $R$ if $K\to A$ (it determines *all* the columns) and if no proper subset of $K$ does so (minimality).

Functional dependencies obey three rules, **Armstrong's axioms** (1974), which let us deduce others from them:

1. **Reflexivity**: if $Y\subseteq X$, then $X\to Y$ (trivial).
2. **Augmentation**: if $X\to Y$, then $XZ\to YZ$ for every $Z$.
3. **Transitivity**: if $X\to Y$ and $Y\to Z$, then $X\to Z$.

The **closure** $X^+$ of a set of attributes is the set of everything it determines, directly or by transitivity. You compute it by starting from $X$ and adding the determined attributes for as long as you can. Let us apply this to our sheet. The dependencies we believe to be true (the shop's business rules) are the following five:

| Dependency | Meaning |
|---|---|
| `order_id` → `order_date`, `customer_id` | an order has one date and one customer |
| `customer_id` → `first_name`, `last_name`, `city` | a customer has one name and one city |
| `product_id` → `product_name`, `category_id`, `list_price` | a product has one name, one category, one price |
| `category_id` → `category_name` | a category has one name |
| (`order_id`, `product_id`) → `quantity`, `unit_price` | a line is identified by the pair |

For the closure, the algorithm is a fixed-point one: start from $X$, and as long as a dependency whose left-hand side is already included brings new attributes, add them. (A short program runs it behind the scenes on the sheet.)


Before using it, let us check that these dependencies are **respected by the data** in the sheet: for each dependency $X\to Y$, no group of rows with the same $X$ may contain two different values of $Y$.


The test confirms that the five dependencies are respected; the two "false" dependencies (`city` $\to$ `customer_id`, `order_id` $\to$ `unit_price`) are **contradicted** by the data, as expected. Note the logical subtlety: a dataset can only **refute** a dependency (one pair of rows is enough), never **prove** it; only knowledge of the business ("a customer has only one default delivery city") can assert it.

Now let us compute some closures and look for the key of the sheet. The closure of {`customer_id`} is {`customer_id`, `first_name`, `last_name`, `city`}; that of {`order_id`} adds the date and the customer (`order_date`, `customer_id`) and, by transitivity, the customer's `first_name`, `last_name` and `city`. The only candidate key is the pair (`order_id`, `product_id`):


The only key is the pair (`order_id`, `product_id`): the primary key we had declared. The calculation also explains where the anomalies come from: many attributes depend on only **part** of the key (`first_name`, `city`... depend on `order_id` alone; `product_name`, `list_price`... on `product_id` alone), or on an attribute that is not the key (`city` depends on `customer_id`, which depends on `order_id`). We have found the source of the trouble. Now we have to cure it.

### 5.4.3 The first three normal forms

**Normal forms** are levels of "cleanliness" of a schema, each level removing one type of redundancy. Remember the phrase that sums up the first three, in the spirit of the oath a witness takes in court: *every attribute depends on **the key, the whole key, and nothing but the key*** ("so help me Codd").

| Form | Requirement | Anomaly avoided |
|---|---|---|
| **1NF** | each cell contains **a single value** (atomic); no lists and no repeated columns | cells like "Plate; Throw" |
| **2NF** | 1NF **and** no attribute depends on **part** of the key (relevant when the key is composite) | product information repeated on every sale |
| **3NF** | 2NF **and** no non-key attribute depends on **another non-key attribute** (no transitive dependency) | the customer's city copied because `customer_id` determines `city` |

**1NF.** If the owner had written the basket in a single cell (`items = "Cotton throw; Embroidered pouch"`), she could neither have counted the sales per product nor joined them to the catalog: you cannot join on a piece of text. The solution is **one row per item**: that is what our sheet does, so it is already in 1NF (and we would have had the same problem with columns `product1`, `product2`, `product3`).

**2NF.** The key of the sheet is composite (`order_id`, `product_id`). But the product information depends only on `product_id`, and the order information only on `order_id`: these are **partial dependencies**. So we split: each group of attributes goes into a table whose key is the attribute that determines it.

```sql
CREATE TABLE ex_lines AS
SELECT order_id, product_id, quantity, unit_price FROM ex_sheet;

CREATE TABLE ex_orders AS
SELECT DISTINCT order_id, order_date, customer_id, first_name, last_name, city FROM ex_sheet;

CREATE TABLE ex_products AS
SELECT DISTINCT product_id, product_name, category_id, category_name, list_price FROM ex_sheet;
```

(`DISTINCT` removes the duplicates: each order and each product is now written only once.) Redundancy has already dropped sharply, but it has not disappeared: in `ex_orders`, Anna's city is still written for **each** of her orders (no. 5 and no. 8). The cause: `order_id` $\to$ `customer_id` $\to$ `city`: this is a **transitive dependency**.

**3NF.** We extract whatever depends on a non-key attribute into its own table: the customers (key `customer_id`) on one side, the categories (key `category_id`) on the other.

```sql
CREATE TABLE ex_customers AS
SELECT DISTINCT customer_id, first_name, last_name, city FROM ex_orders;

CREATE TABLE ex_categories AS
SELECT DISTINCT category_id, category_name FROM ex_products;

CREATE TABLE ex_orders3 AS
SELECT DISTINCT order_id, order_date, customer_id FROM ex_orders;

CREATE TABLE ex_products3 AS
SELECT DISTINCT product_id, product_name, category_id, list_price FROM ex_products;
```

Let us count the rows of each table to see the difference (the count is done behind the scenes): the big 16-row sheet becomes five tables: 16 order lines, 8 orders, 7 customers, 12 products and 4 categories.


The big sheet has become five small tables: exactly the structure of 5.1! Normalization is what led to our schema, and drawing the entities first (5.1.2) would have given the same result faster. The anomalies have disappeared: changing Anna's city takes **a single** `UPDATE` on **a single** row; adding a product to the catalog is a simple `INSERT` into `products`; deleting a sale leaves the product and the customer intact.

> 💡 **The safety test: "decompose without losing anything".** Splitting a table into several must not **lose information**. Let us check that, if we glue the pieces back together with joins, we recover **exactly** the original sheet, no more and no less. We rejoin the five small tables (5.2.5) and compare in both directions with `EXCEPT`: the rebuilt rows missing from the sheet, then the reverse (the check is run behind the scenes).


The check returns zero and zero: the decomposition is **lossless**. (And thanks to the remark in 5.4.1 about Anna's city, we took care to repair the sheet before splitting it: normalizing data that are **already contradictory** would have faithfully copied the contradiction into the `ex_customers` table, with two rows for the same customer. A normalized schema makes *new* inconsistencies impossible, for example by declaring `customer_id` the primary key of `customers`, but it does not repair the old ones.)

> 📐 **Why lossless decomposition works (Heath's theorem).** Let $R(X,Y,Z)$ be a table with the dependency $X\to Y$. Then $R=\pi_{X,Y}(R)\bowtie\pi_{X,Z}(R)$. *Proof.* The inclusion $R\subseteq\pi_{XY}(R)\bowtie\pi_{XZ}(R)$ is obvious (every row is recovered by gluing its own pieces back together). Conversely, let $(x,y,z)$ be in the join: $(x,y)$ comes from a row $(x,y,z')\in R$ and $(x,z)$ from a row $(x,y',z)\in R$. These two rows have the **same value $x$**, so, since $X\to Y$, the **same value $y=y'$**. The row $(x,y',z)=(x,y,z)$ is therefore in $R$. $\square$ Without the dependency, the join could manufacture **false rows**: that is the trap of decomposing "by feel".

To finish cleanly, our working tables are deleted behind the scenes (so that the database goes back to being that of 5.1).


### 5.4.4 Go further, or stop earlier?

**Boyce-Codd normal form (BCNF)** strengthens 3NF: for *every* non-trivial dependency $X\to Y$, $X$ must contain a key (it is then called a *superkey*). In practice, 3NF is almost always enough, and a schema in 3NF is often already in BCNF. There are higher forms (4NF, 5NF) for rarer cases.

**But beware: "more normalized" is not always "better".** A normalized schema is ideal for **recording** data (*transactional* systems, known as **OLTP**: cash register, sales website, bookings): little redundancy, safe updates. For **analysis** (**OLAP** systems: data warehouses, dashboards), however, the analyst has to join five tables for the slightest question, which is slow and tedious. So data warehouses are deliberately **denormalized**, for example with a **star schema**: in the center, a large **fact** table (the sales: one row per item sold, with amounts and keys), and around it small **dimension** tables (customer, product, date) that describe the context. Our `order_lines` surrounded by `orders`, `products` and `customers` already looks like a star.

A practical rule: **normalize to write, denormalize to read**. Until you build a warehouse, a **view** gives the analyst a ready-made "big table" without duplicating the data: a view is a **query saved under a name**, which you query like a table.

```sql
CREATE VIEW v_sales AS
SELECT l.order_id, o.order_date, o.channel, o.satisfaction,
       c.customer_id, c.city,
       cat.name AS category, p.name AS product,
       l.quantity, l.unit_price, l.quantity * l.unit_price AS line_amount
FROM order_lines AS l
JOIN orders     AS o   ON o.order_id     = l.order_id
JOIN customers  AS c   ON c.customer_id  = o.customer_id
JOIN products   AS p   ON p.product_id   = l.product_id
JOIN categories AS cat ON cat.category_id = p.category_id;
```

```sql
SELECT category, channel, ROUND(SUM(line_amount)) AS revenue
FROM v_sales
GROUP BY category, channel
ORDER BY category, channel;
```
<!--output-->
```text
 category channel  revenue
Cosmetics    Shop    878.0
Cosmetics  Social   1099.0
Cosmetics Website   1170.0
  Jewelry    Shop   2256.0
  Jewelry  Social   1914.0
  Jewelry Website   2836.0
  Pottery    Shop   2397.0
  Pottery  Social   2143.0
  Pottery Website   2410.0
 Textiles    Shop   2997.0
 Textiles  Social   1607.0
 Textiles Website   2390.0
```

A query that used to need four joins now fits in four lines, and the view can evolve (change its definition) without the analysts having to change their queries.

### 5.4.5 Indexes: finding a row without reading everything

When you write `WHERE customer_id = 2`, how does the database find that customer's orders? Without help, it has to **read every row** of the table, one by one (a *full scan*). With 400 rows, it is instantaneous; with 100 million, it is unbearable. An **index** is a separate, sorted structure, comparable to the **alphabetical index at the back of a book**: instead of leafing through the whole volume to find "Chi-square", you look in the index, which points to the right page. Technically it is most often a **B-tree**: you find one value among $N$ in about $\log_2 N$ comparisons instead of $N$.

For $N=500{,}000$, that is $\log_2 N\approx19$ comparisons against 500,000: a factor of **more than 25,000**. You can ask the database **how it intends to run** a query, with `EXPLAIN QUERY PLAN` (the first tool of an analyst who cares about performance):

```sql
-- Ask the database how it intends to run the query, then create the index:
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 2;
CREATE INDEX idx_orders_customer ON orders(customer_id);
```

```text
Before the index:
   SCAN orders
After CREATE INDEX:
   SEARCH orders USING INDEX idx_orders_customer (customer_id=?)
Search by primary key (automatic index):
   SEARCH orders USING INTEGER PRIMARY KEY (rowid=?)
Filter on a column with no index:
   SCAN orders
```

`SCAN` means "read the whole table"; `SEARCH ... USING INDEX` means "search through the tree". The primary key is **always** indexed automatically; foreign keys usually are not, which is why unindexed foreign keys are a classic cause of slowness. The filter on `amount` is still a `SCAN`: no index helps it.

To measure the gain "for real", we build behind the scenes a table of **500,000 rows** (with a recursive CTE, 5.3.6) and time the same search before and after an index (application 5.9 in the workbook repeats the experiment step by step). The exact durations depend on your machine; so we display only the **speedup factor**, rounded down to a power of ten, so that the result stays the same from one run to the next.

```text
rows in the table: 500000
speedup of at least: 100 times
```

On our machine, the gain exceeds a factor of one hundred (and the displayed precision is deliberately coarse, to stay reproducible): this is why indexes are **the** first optimization. But they are not free: an index takes up space, and it must be **updated on every insertion or change**, which slows down writing. Rule of use: index the columns **often used in a `WHERE` or a `JOIN`** (especially foreign keys), and do not index everything in sight. Finally, note that indexes can change the **time** a query takes, **never its result**.

### 5.4.6 Transactions: all or nothing

Recording an order takes several writes: a row in `orders`, then one row per item in `order_lines` (and, in a real system, the stock update). What happens if the power goes out **between** two of these writes? We would have an order **without** items: an inconsistent database. A **transaction** groups several operations into an **indivisible** block: either they all succeed (`COMMIT`), or none has any effect (`ROLLBACK`). The guarantees of a transaction are summed up by the acronym **ACID**:

| Letter | Guarantee | Meaning |
|---|---|---|
| **A**tomicity | all or nothing | if one step fails, everything is undone |
| **C**onsistency | the rules always hold | the constraints (keys, `CHECK`) are respected before and after |
| **I**solation | no interference | two simultaneous transactions do not see each other's intermediate states |
| **D**urability | it is final | once committed, the change survives a crash |

Let us see atomicity in action. We try to record an order whose **second** step fails (a product no. 999 that does not exist):

```python
def order_count():
    return con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

print("before:", order_count(), "orders")
try:
    with con:                                   # opens a transaction; automatic ROLLBACK on an exception
        con.execute("INSERT INTO orders VALUES (9001, 1, '2025-12-31', 'Website', 80, 3, 5)")
        print("during the transaction:", order_count(), "orders (the new one is visible to us)")
        con.execute("INSERT INTO order_lines VALUES (9001, 999, 1, 80)")   # nonexistent product: failure
except sqlite3.IntegrityError as error:
    print("failure:", error)
print("after :", order_count(), "orders")
```
<!--output-->
```text
before: 400 orders
during the transaction: 401 orders (the new one is visible to us)
failure: FOREIGN KEY constraint failed
after : 400 orders
```

Order no. 9001, although properly inserted in step 1, has **disappeared**: the failure of step 2 undid the whole transaction. Without a transaction, we would have kept a ghost order with no items. In the `with con:` block, Python triggers a `COMMIT` if all goes well, and a `ROLLBACK` at the first exception.

> 🧪 **Why isolation matters.** Two cashiers record the sale of the last copy of a vase at the same time. Without isolation, each reads "stock = 1", each sells, and the stock falls to −1. With an isolated transaction, the second one waits (or fails) and reads "stock = 0". DBMSs offer several **isolation levels**, from the loosest to the strictest, with a trade-off between safety and speed; the details go beyond this chapter, but remember that relational databases handle for you a problem that CSV files ignore completely.

> 📒 **Practice.** Workbook, chapter 5: application 5.9 (measure the gain from an index), exercise 5.11 (functional dependencies and decomposition into 3NF).

> ✅ **Key takeaways**
>
> - A table that mixes several subjects causes update, insertion and deletion **anomalies**.
> - A **functional dependency** $X\to Y$ says that $X$ determines $Y$. The closure $X^+$ lets you find the **keys**. Data can **refute** a dependency, not prove it.
> - **1NF**: atomic cells. **2NF**: nothing depends on part of the key. **3NF**: nothing depends on a non-key attribute. The phrase: "the key, the whole key, and nothing but the key".
> - A decomposition must be **lossless** (Heath's theorem). Normalizing does not repair data that are already contradictory.
> - **Normalize to write, denormalize to read** (OLTP versus OLAP, star schema, views).
> - An **index** speeds up searches (from $N$ to $\log N$ comparisons) at the cost of space and slower writes; `EXPLAIN QUERY PLAN` shows whether the database reads everything (`SCAN`) or uses the index (`SEARCH`).
> - A **transaction** is an "all or nothing" block (ACID).


## 5.5 ➕ Going further: NoSQL databases (MongoDB, Redis)

> 🧭 **Optional section.** The rest of the book does not depend on this section. It gives you the map of the territory "beyond relational", useful if you read job ads (MongoDB, Redis, Cassandra and Neo4j are often mentioned) or if a project one day puts you in front of one of these databases.

> ⚠️ **Honesty about execution.** MongoDB and Redis are **servers** that are not installed in the environment used to build this book. The commands meant for them are therefore marked **not run**: they have no output, and we do not claim to have seen one. Instead, we reproduce their **logic** with Python and JSON, which we do run, so that you can see *what* the data and the queries *look like*.

> 💡 **Intuition.** "NoSQL" stands for "*Not only SQL*". It is not *one* model, but a family of databases born in the 2000s at web giants (Google, Amazon, Facebook), whose needs were poorly served by relational databases: **billions** of records spread over **hundreds of machines**, data of **varied shapes** that change all the time, response times of **a few milliseconds**.

### 5.5.1 Why leave the relational model?

The relational model is excellent, but it has its costs: the **schema is rigid** (adding a field to a table of 10 billion rows is a heavy operation), **joins are expensive** when the data are spread over several machines, and the **ACID guarantees** (5.4.6) slow things down. NoSQL databases make different trade-offs. There are four main families:

| Family | Idea | Examples | Typical use case |
|---|---|---|---|
| **Key–value** | a huge dictionary: you retrieve a value by its key, very fast | **Redis**, DynamoDB | cache, shopping carts, sessions, counters, leaderboards |
| **Documents** | nested JSON documents, of free form | **MongoDB**, CouchDB | catalogs, profiles, content, semi-structured data |
| **Wide columns** | giant distributed tables, very fast writes | Cassandra, HBase | logs, sensor readings, histories |
| **Graphs** | nodes and relationships as first-class citizens | Neo4j | social networks, recommendations, fraud detection |

> 📐 **The CAP theorem (Brewer, 2000; proved by Gilbert and Lynch, 2002).** In a data system **distributed** over several machines, you cannot guarantee the following three properties at the same time: **C**onsistency (all readers see the latest write), **A**vailability (every request receives a response), and **P**artition tolerance (the system keeps working when the network between machines is cut). Since network cuts **do happen** (you cannot rule them out), you have to choose when one occurs: **consistency** (refuse to answer rather than give out-of-date data) or **availability** (answer, even if the data are slightly old: this is called *eventual consistency*). Classic relational databases lean toward consistency; many NoSQL databases, toward availability. Neither is "better" or "worse": it is a **design choice** that depends on the application (a bank transfer requires consistency; the number of "likes" on a post can be approximate for a few seconds).

### 5.5.2 Document databases: the example of MongoDB

In a document database, an order is not spread over several tables: it is **a single JSON document** that contains everything (the customer, the lines), **nested**. Here, built from our relational database (by a short program run behind the scenes; application 5.10 in the workbook goes through it), is the document for order no. 3, the one with three lines in 5.1.3:


```text
400 documents; the third one:
{"_id": 3, "date": "2025-01-04", "channel": "Social", "amount": 88.2,
 "customer": {"id": 3, "name": "Adam Miller", "city": "City F"},
 "lines": [{"product": "Ceramic bowl", "category": "Pottery", "quantity": 1, "price": 17.84},
           {"product": "Hand-painted vase", "category": "Pottery", "quantity": 1, "price": 64.42},
           {"product": "Olive oil soap", "category": "Cosmetics", "quantity": 1, "price": 5.94}]}
```

This document **contains everything needed** to display the order: no join to make, a single read is enough. This is the central argument for document databases: what is read together is stored together. You query them with filters on the fields, including inside nested lists. Here is "the orders of at least \$100 that contain a piece of jewelry", first the MongoDB way (filters are described with documents):

```javascript
// Not run: requires a MongoDB server.
db.orders.countDocuments({
  amount: { $gte: 100 },
  "lines.category": "Jewelry"
})
```

A short Python program (run behind the scenes) applies the same logic, a filter on the nested fields, to our documents; let us compare its result with the **relational** answer (the SQL join of 5.2) to check that we do get the same thing:

```text
document version (Python)  : 27
relational version (SQL)   : 27
```

Same result, two philosophies: in one, you **rebuild** the links when reading (join); in the other, you **pre-assembled** them when writing (nesting).

Note that you do not even need to leave SQLite to play with documents: it can store JSON in a text column and query it with the functions `json_extract` and `json_each`. So can PostgreSQL (with the `jsonb` type), which allows a mix of both worlds. Let us put the 400 documents in a table `ex_docs` (one column of JSON text) and query it.


```sql
SELECT json_extract(doc, '$.channel')                      AS channel,
       COUNT(*)                                            AS orders,
       ROUND(AVG(json_extract(doc, '$.amount')), 2)        AS average_order
FROM ex_docs
GROUP BY channel
ORDER BY channel;
```
<!--output-->
```text
channel  orders  average_order
   Shop     114          74.81
 Social     138          49.01
Website     148          59.50
```

We find the average order values per channel from 5.2.4 again. (`'$.channel'` is a *path* inside the document; `$.customer.city` would reach a nested field.) The same jewelry question, with `json_each`, which "unfolds" the list of lines:

```sql
SELECT COUNT(*) AS jewelry_orders_over_100
FROM ex_docs
WHERE json_extract(doc, '$.amount') >= 100
  AND EXISTS (SELECT 1 FROM json_each(ex_docs.doc, '$.lines') AS l
              WHERE json_extract(l.value, '$.category') = 'Jewelry');
```
<!--output-->
```text
 jewelry_orders_over_100
                      27
```

For a full aggregate, MongoDB uses a **pipeline** of steps that follow one another (the same spirit as the CTEs of 5.3):

```javascript
// Not run: revenue and number of orders per channel, for orders of $100 and above.
db.orders.aggregate([
  { $match: { amount: { $gte: 100 } } },
  { $group: { _id: "$channel", revenue: { $sum: "$amount" }, orders: { $sum: 1 } } },
  { $sort: { revenue: -1 } }
])
```

**The other side of the coin: redundancy.** Each document contains the customer's city. How many documents would have to be changed if Sam Foster (customer no. 2) moved? A count run behind the scenes gives the answer:


**Twenty-three documents** (as many as this customer's orders)! This is exactly the update anomaly of 5.4.1: by choosing **nesting**, you accept **redundancy**, and it is up to the application to manage it. In the world of documents, you decide case by case what to nest (what is read together and rarely changes) and what to reference (what changes often). No model is free.

### 5.5.3 Key–value databases: the example of Redis

**Redis** is the simplest of models: a giant dictionary **in memory** (hence extremely fast: hundreds of thousands of operations per second). You store values under a key: `SET key value`, `GET key`. It also offers practical types: counters, lists, sets, **sorted sets** (leaderboards). Here are a few typical commands for an online shop:

```bash
# Not run: requires a Redis server.
redis-cli SET cart:2 '{"items": 3, "total": 88.2}' EX 3600         # customer 2's cart, expires in 1 hour
redis-cli GET cart:2
redis-cli INCR visits:home_page                                    # atomic counter
redis-cli ZADD customer_ranking 1874.3 "Sam Foster" 1701.7 "Wes Harris"   # set sorted by score
redis-cli ZREVRANGE customer_ranking 0 2 WITHSCORES                # the top 3
```

The number one use case is the **cache**: storing the result of a slow query (for example the revenue dashboard) so as not to recompute it on every visit. Imagine seven requests in a row (Website, Website, Shop, Website, Shop, Social, Website): the first time a channel is requested, the SQL query is run (*cache miss*) and its result is stored in a dictionary; the following times, the answer comes straight from the "cache" (*cache hit*). Result: seven requests, only **three** SQL queries (application 5.11 in the workbook programs this little cache). The classic problem remains: **when does the cache expire?** (If a new order arrives, the cached value becomes wrong.) Redis solves this with a **time to live** (`EX 3600`, as above): the key erases itself. A famous quip sums up the difficulty: "*there are only two hard things in computer science: cache invalidation and naming things.*"

### 5.5.4 So, which one to choose?

| Criterion | Relational (SQL) | NoSQL |
|---|---|---|
| Data structure | stable, well defined | variable, evolving |
| Relationships between data | many (joins) | few, or nested |
| Consistency | strong (ACID) | often "eventual" |
| Queries | very rich (SQL) | more limited, specialized |
| Volume | from small to very large | designed for the very large, distributed |
| Data analysis | **excellent** | often has to be exported first |

For a data scientist, the practical answer is this. **Start with relational** (PostgreSQL in particular: reliable, free, and able to store JSON): it meets the vast majority of needs, and analysis is most comfortable there. Move to NoSQL only when a specific need requires it (ultra-fast cache, distributed volume, free-form data, graphs). In large companies, in fact, you often find **several databases at once** (this is called *polyglot persistence*): a relational DBMS for orders, Redis for the cache, a document engine for the catalog, a data warehouse for analysis. As an analyst, you will often be the one who **brings them together**, hence the value of knowing each of these families.

> 📒 **Practice.** Workbook, chapter 5: applications 5.10 (JSON documents) and 5.11 (a cache in Python).

> ✅ **Key takeaways**
>
> - **NoSQL** = "not only SQL": four families (key–value, documents, columns, graphs), born for **very large volume**, a **flexible** schema and **distribution**.
> - The **CAP theorem** forces a choice, when the network is cut, between consistency and availability.
> - A **document** database nests what is read together: reading without joins, but **redundancy** to manage (the update anomaly of 5.4.1).
> - A **key–value** database (Redis) is an ultra-fast dictionary, ideal as a **cache**; the whole art is knowing when to expire it.
> - In practice: **start with relational**, choose NoSQL when a specific need demands it.
> - The MongoDB and Redis commands in this section have **not** been run; their logic was reproduced and checked in Python/SQLite.


## Chapter 5 summary

You can now:

- **explain why** a relational database is better than a file (redundancy, inconsistency, constraints, volume, simultaneous access), and read a schema: tables, **primary and foreign keys**, 1–N and N–N relationships;
- **write complete SQL queries**: `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`/`HAVING`, **joins** (`INNER`, `LEFT`, self-join), subqueries, set operations;
- **avoid the classic traps**: `AND`/`OR` precedence, `NULL` (three truth values, `NOT IN`), dates and `date('now')`, `WHERE` versus `HAVING`;
- **compute without collapsing the rows** thanks to **window functions** (rankings, running totals, moving averages, `LAG`/`LEAD`), structure a query with **CTEs**, and walk through hierarchies by **recursion**;
- **design a schema**: functional dependencies, 1NF/2NF/3NF, lossless decomposition, and know when to denormalize (OLTP versus OLAP, views, star schema);
- understand what **indexes** (`EXPLAIN QUERY PLAN`) and **transactions** (ACID) do;
- (optionally) place **NoSQL** databases (documents, key–value) and the **CAP** theorem on the map.

> 📒 **Practice.** Chapter 5 of the volume's workbook is devoted to this chapter: eleven guided applications (rebuild the database, import a CSV, the best customers, cross tabulations, dormant customers, RFM segmentation, calendar, referral networks, measuring an index, JSON documents and a cache) and eleven solved exercises.

Chapter 6 closes the "toolbox" part with the working habits of a professional: **Git** to keep the history of your analyses (including your SQL queries, which are code like any other), **Jupyter notebooks** to mix code, results and explanations, and the **command line** to automate everything. After that, the volume's closing project, found in the workbook, will bring together everything you have learned, from mathematics to SQL, in a single end-to-end study.


---

<!-- MAINTENANCE NOTE: the files sections/06-*.md are filled in ONE SINGLE call to fill.py (shared bash sessions, in order 06-0 → 06-6), with:
     DATA=<absolute path of the data/ folder>  PATH=<venv with pandas, nbformat, nbclient, nbconvert, ipykernel first>  NO_COLOR=1
     The workbook (workbook/06-exercises.md) is filled separately, with the same variables; it stands on its own.
     System tools required: git, pandoc, xelatex (+polyglossia), make, R (+rmarkdown, knitr), sha256sum. Network required for 6.3.6 and for the workbook (pip install tabulate).
     The `hide` blocks prepare the state of the bash session (folders, files) without appearing in the book. -->

# Chapter 6: Working Tools

> "You recognize good craftspeople not only by their hands, but by **the order of their workshop**."

You now know how to compute (chapters 1 to 3), to program (chapter 4) and to query a database (chapter 5). One question remains, which nobody dares to ask in class but which shapes a data scientist's daily life: **how do you avoid getting lost in your own work?**

Here is a scene everyone has lived through at least once. The owner opens the folder that holds her sales analysis:

```text
analysis.py
analysis_v2.py
analysis_v2_fixed.py
analysis_FINAL.py
analysis_FINAL_real.py
analysis_FINAL_real_do_not_touch.py
march_report.docx
march_report (copy).docx
```

Which version produced the chart sent to the bank last week? Impossible to say. What happened when she "just changed one little thing" on Tuesday evening and all the numbers started to move? A mystery. And if a colleague wants to help, how do they merge their two versions without overwriting each other's work?

This chapter gives you **four tools** that answer these questions, and that are used by data teams all over the world.

## The path through this chapter

- **6.1 Git and version control**: a time machine for your files. You learn to photograph your work (*commit*), to compare, to undo, to work with others (*branches*, *merges*, *conflicts*) and to share (*remote repositories*).
- **6.2 Jupyter notebooks**: the interactive lab notebook where code, results and explanations live side by side. You also learn to **be wary of it**: a badly used notebook produces results that nobody can reproduce.
- **6.3 Command line and environments**: talking directly to the computer with text, chaining small tools, and isolating each project's libraries in a **virtual environment**.
- ➕ **Going further**: shell scripts and the basics of Docker (6.4); reproducible research, from Pandoc to Quarto by way of LaTeX and Make (6.5).
- **Chapter summary.** The guided applications and solved exercises of this chapter are in the **workbook** (chapter 6); each section points to them.

> 🧭 **The common thread: reproducibility.** A result is only worth something if **someone else (or you, six months from now) can produce it again**. Each tool in this chapter attacks a different cause of non-reproducibility: Git ("which version of the code?"), well-kept notebooks ("in what order were the cells run?"), environments ("with which versions of the libraries?"), random seeds and `Makefile`s ("with which data and which steps?"). The technical term is *computational reproducibility*.

> 🧭 **How to read this chapter.** Unlike in the previous chapters, the examples are typed in a **terminal** (also called a *console* or *shell*), not in Python. On Linux and macOS, open the "Terminal" application. On Windows, install **Git for Windows** (it comes with *Git Bash*, a terminal compatible with all our examples) or, better, **WSL** (the Windows Subsystem for Linux). The lines to type are those in the code blocks; the gray blocks that follow show what the computer answers. The book keeps only the essentials: the full sessions, step by step, are in the workbook.

## The owner's workshop

To keep the examples concrete, we set up a small **workshop**: a working folder into which we copy the book's data file.

> 📦 **About `$DATA`.** The file `orders.csv` comes with the book, in the `data/` folder. In the examples that follow, the variable `$DATA` stands for the **path of that folder** on the machine that runs the code. On your computer, replace `"$DATA"` with the place where you put the file (for example `~/book/data`). The `~` character is shorthand for your home folder; we explain it in 6.3.

```bash
mkdir -p ~/workshop/shop
cd ~/workshop/shop
cp "$DATA/orders.csv" .
ls
```
<!--output-->
```text
orders.csv
```

Each line you type is a **command**: a name (`mkdir`, `cd`, `cp`, `ls`) followed by **arguments**. Here: create a folder (`mkdir`, for *make directory*; the `-p` option also creates the folders in between), move into it (`cd`, *change directory*), copy the file there (`cp`, *copy*; the dot `.` means "the folder I am in"), then list the contents (`ls`, *list*).

> ⚠️ **Honesty about what was run.** All the examples in this chapter that can run without a network or special software were **really run** in a throwaway workshop, and the output shown is the real one. The few exceptions (Docker, Quarto, online services such as GitHub) are clearly marked "**not run**": there we show only the command, never an invented output.


## 6.1 Git and version control

> 💡 **Intuition.** Imagine that you could, at any moment, take a **complete photograph** of your working folder, give it a title ("add the calculation by sales channel"), and file it in an album. Later, you can leaf through the album, compare two photos, go back to the one from a month ago, or even open **two parallel albums** to test a crazy idea without touching the version that works. **Git** is exactly that album, with three gifts on top: it is free, it works offline, and it lets several people work on the same folder without stepping on each other's toes.

This section presents the essential ideas and commands, with short examples. The full sessions, step by step, are in the workbook (applications 6.1 to 6.3).

### 6.1.1 Why not simply "analysis_FINAL_real.py"?

Copying your files with a suffix (`_v2`, `_FINAL`) feels natural, but the drawbacks soon appear:

| Problem | With copies of files | With Git |
|---|---|---|
| "What changed between yesterday and today?" | Open two files and compare by eye | `git diff` lists every modified line |
| "Why did I change that?" | Nobody remembers | Every version carries a dated and signed **message** |
| "I want to go back to the March version" | If it still exists and its name is clear | One command |
| "I want to test an idea without risk" | Duplicate the whole folder | A **branch**, in one second |
| "A colleague and I changed the same file" | One of you overwrites the other, or you copy by hand | Git **merges** and flags only the real conflicts |
| "Which code produced this chart?" | No idea | You find the exact version |

Git was created in 2005 by Linus Torvalds to develop the Linux kernel; today it is the de facto standard, well beyond programming: you will use it for code, notebooks, reports in text form, configuration files.

> 🧭 **Git and GitHub are not the same thing.** *Git* is the software that runs **on your machine** and keeps the history. *GitHub*, *GitLab* and *Bitbucket* are **websites** that host copies of Git repositories so they can be shared. You can use Git for years without ever touching GitHub.

### 6.1.2 First settings

Every recorded version is **signed**: you have to tell Git who you are, once and for all.

```bash
git config --global user.name "The owner"
git config --global user.email "owner@shop.example"
git config --global init.defaultBranch main
git config --global --list
```
<!--output-->
```text
user.name=The owner
user.email=owner@shop.example
init.defaultbranch=main
```

The settings are stored in the `.gitconfig` file of your home folder. The default branch will be called `main` (the old name was `master`).


> 💡 **A reproducibility trick (not to be copied at home).** Each Git version is identified by a hash that depends, among other things, **on the date**. So that the book always shows the same hashes, we artificially fixed the date of every version in this section. On your computer, Git will use the clock and your hashes will differ from ours: no reasoning depends on their value.

### 6.1.3 The first repository: init, add, commit

A **repository** (or *repo*) is a folder that Git watches over. You initialize it with `git init`. Let us write the owner's very first analysis script, which computes the average order amount, then ask Git what it thinks.

```bash
cd ~/workshop/shop
git init -q
cat > analysis.py <<'END'
import pandas as pd
df = pd.read_csv("orders.csv")
print("Average amount:", round(df["amount"].mean(), 2), "$")
END
git status --short
```
<!--output-->
```text
?? analysis.py
?? orders.csv
```

The double question mark `??` means **untracked**: Git has noticed the two files but is not watching them yet. To understand what comes next, you need to know Git's **three areas**:

```text
 working folder            staging area              repository (history)
  (your files)       ──►   (the "index")       ──►   (the filed photos)
                  git add                     git commit
```

- The **working folder** contains your files, as you edit them.
- The **staging area** (or *index*) is the table on which you **prepare the next photo**: you put there only what you want to see in it.
- The **repository** contains the photos taken, forever (the *commits*).

Why this area in between? Because you have often changed three files for three different reasons: this way you can make **three separate, clean commits** rather than one jumble.

```bash
git add analysis.py orders.csv
git commit -q -m "First script and data (400 orders)"
git log --oneline
```
<!--output-->
```text
53e66bd First script and data (400 orders)
```

`git log --oneline` shows one line per version: the short hash, then the message.

> ⚠️ **Write good messages.** A commit message answers the question "**what does** this change do, and why?", in words you will understand six months from now. "update" or "changes" are useless; "Add average amount by sales channel" is excellent. A common convention: a short first line (about fifty characters).

> 📒 **Practice.** Workbook, chapter 6: application 6.1, exercise 6.3.

### 6.1.4 What a commit really contains

> 📐 **Rigor: Git's object model.** A *commit* is not a list of differences: it is a **complete photograph** of the folder, together with metadata and a **pointer to the previous commit** (its *parent*). Each object is stored under a name that is the **hash of its content** (computed by SHA-1, a hash function that turns any content into a number of 40 hexadecimal digits). There are three main kinds of objects:
>
> - a **blob**: the content of a file, without its name;
> - a **tree**: the list of the files in a folder, with the name and the blob hash of each one;
> - a **commit**: the hash of a tree, the hash of the parent or parents, the author, the date, the message.
>
> A crucial consequence: if you change **a single character** in a file, the hash of the blob changes, so the hash of the tree changes, so the hash of the commit changes, and so do those of all its descendants. A Git history therefore cannot be altered on the quiet: that is what makes it trustworthy. Another consequence: two files with identical content share the same blob, and Git stores it only once.

You can check this by hand. The hash of a blob is simply the SHA-1 of the string `blob`, followed by the size of the content, a null character, then the content. Let us compute it with Git, then without Git, using the `sha1sum` tool:

```bash
echo "hello" > hello.txt
git hash-object hello.txt
printf 'blob 6\0hello\n' | sha1sum
```
<!--output-->
```text
ce013625030ba8dba906f756967f9e9ca394464a
ce013625030ba8dba906f756967f9e9ca394464a  -
```

The two hashes are **identical**: Git does nothing magical, it hashes the content (6 bytes: the 5 letters of "hello" plus the line break). Let us look at the last commit "from the inside":

```bash
git cat-file -p HEAD
```
<!--output-->
```text
tree 3d5bb21a1045dbb53989b86107c8dcae850f1164
author The owner <owner@shop.example> 1772442000 +0100
committer The owner <owner@shop.example> 1772442000 +0100

First script and data (400 orders)
```

We can read the hash of the tree (`tree`), the author, the date (in seconds) and the message. This first commit has no `parent` line; the following ones will have one. The word `HEAD` means "the commit I am on right now"; `HEAD~1` is its parent.


### 6.1.5 Modify, compare, record: the working cycle

Daily life with Git is a loop of four gestures: **modify** files, **look at** what changed (`git status`, `git diff`), **choose** what goes into the next photo (`git add`), **record** (`git commit`). The owner now wants the average amount **by sales channel**.

```bash
echo 'print(df.groupby("channel")["amount"].mean().round(2))' >> analysis.py
git diff
git commit -q -am "Add average amount by channel"
git log --oneline
```
<!--output-->
```text
diff --git a/analysis.py b/analysis.py
index e40d1b6..b68ce07 100644
--- a/analysis.py
+++ b/analysis.py
@@ -1,3 +1,4 @@
 import pandas as pd
 df = pd.read_csv("orders.csv")
 print("Average amount:", round(df["amount"].mean(), 2), "$")
+print(df.groupby("channel")["amount"].mean().round(2))
7ef4738 Add average amount by channel
53e66bd First script and data (400 orders)
```

`git diff` shows the differences between the working folder and the last photo: the lines starting with `+` are added, those starting with `-` would be deleted, and the `@@ … @@` block locates the change in the file. The `-a` option of `git commit` automatically adds the **already tracked** files that have changed.

> 💡 **Three useful variants of `git diff`.** `git diff` compares the working folder with the staging area ("what I have not prepared yet"); `git diff --staged` compares the staging area with the last commit ("what will go into the next commit"); `git diff HEAD~1 HEAD` compares two commits. To reread the history with the detail of the files touched: `git log --stat`.

### 6.1.6 Undoing a mistake

This is Git's greatest quality: **almost everything can be recovered**, provided you choose the right command.

| Situation | Command | Effect |
|---|---|---|
| "I broke a file, I want the version from the last commit." | `git restore file` | the file goes back to its state at the last commit |
| "I recorded a mistake in a commit." | `git revert <commit>` | a **new** commit does the opposite; the history stays intact |
| "I want to see the folder as it was at some past date." | `git switch --detach <commit>` | you look at the past without destroying anything; `git switch main` to come back |

Here are the first two in action: the owner empties her script by mistake and gets it back, then commits a debug line that she cancels cleanly.

```bash
> analysis.py                  # oops: the file is emptied
git restore analysis.py        # we get the last commit back
wc -l analysis.py
echo 'print("TODO")' >> analysis.py
git commit -q -am "Forgotten debug line"
git revert --no-edit HEAD
```
<!--output-->
```text
4 analysis.py
[main 71c48ed] Revert "Forgotten debug line"
 Date: Mon Mar 2 10:00:00 2026 +0100
 1 file changed, 1 deletion(-)
```

The file has its 4 lines back; the history now contains the mistake *and* its cancellation, and the script is clean again.

> ⚠️ **`git restore` is irreversible for changes that were not recorded.** What Git has never photographed, it cannot find again. Hence the golden rule: **make small, frequent commits**. And beware of `git reset --hard`, `git clean -fd` and `git push --force`, which destroy work without asking for confirmation; when in doubt, first create a rescue branch (`git branch backup`).

### 6.1.7 What not to track: `.gitignore`

Some files have no place in the history: Python's temporary files (`__pycache__/`), the virtual environment (`.venv/`, section 6.3), passwords, bulky or confidential data. You declare them in a text file named `.gitignore`.


```bash
cat > .gitignore <<'END'
.venv/
__pycache__/
*.env
END
git status --short
git check-ignore -v secrets.env
```
<!--output-->
```text
?? .gitignore
.gitignore:3:*.env	secrets.env
```

Git now sees only `.gitignore` itself (which we **do want** to track, so that the whole team ignores the same things). `git check-ignore -v` explains why a file is ignored: it quotes the rule and the line responsible.

> ⚠️ **A committed secret is a lost secret.** If you record a password or an access key by mistake, removing it in a later commit is not enough: it stays readable in the history. Consider it compromised and **change it**. Prevent the mistake by putting `.gitignore` in place **before** you create the secret file.


### 6.1.8 Branches: testing an idea without risk

A **branch** is a parallel line of work. Technically, it is trivial: a simple **pointer** (a label) to a commit, which moves forward with each new commit. Creating a branch copies nothing: it takes a millisecond, whatever the size of the repository.

#### An experiment on a branch, then the merge

The owner wonders from what amount she should offer free shipping. She opens a branch dedicated to this experiment, rather than changing the main script; once satisfied, she **merges** it into `main`. Since `main` has not moved in the meantime, Git has nothing to reconcile: it simply **moves the pointer forward** (*fast-forward*).

```bash
git switch -c free-shipping
printf 'THRESHOLD = 80\nprint("share >= THRESHOLD:", (df["amount"] >= THRESHOLD).mean())\n' >> analysis.py
git commit -q -am 'Free shipping threshold at $80'
git switch main
git merge free-shipping
```
<!--output-->
```text
Switched to a new branch 'free-shipping'
Switched to branch 'main'
Updating fd98673..1484242
Fast-forward
 analysis.py | 2 ++
 1 file changed, 2 insertions(+)
```

(The message is in **single** quotes because it contains a `$`: inside double quotes, the terminal would take `$8` for a variable and replace it.)

As long as you are on `main`, before the merge, the threshold lines **do not exist** in the file: they live only on the branch, and nothing is lost. After the merge, `main` contains them.

#### When both have moved: automatic merge, then conflict

The interesting case comes when **two people** change the repository in parallel. A colleague, Sam, tests a threshold of \$60 on a separate branch; the owner, on `main`, adds an average satisfaction. The two histories diverge, in a "Y", then join again in a **merge commit** with two parents:

```text
        Sam's branch: threshold at $60
       ●───────────────────────╮
      ╱                         ╲
 ●───●   (starting point)        ●   merge commit
      ╲                         ╱
       ●───────────────────────╯
        main: average satisfaction
```


```bash
git merge --no-edit threshold-sam
```
<!--output-->
```text
Auto-merging analysis.py
Merge made by the 'ort' strategy.
 analysis.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Git succeeded **automatically**: the two changes concerned different parts of the file. A **conflict** arises when both branches change **the same line** in different ways: Git does not know which one to choose and asks you to decide. It is not a disaster, it is the normal way of working with others. Let us provoke one: the owner wants a threshold of \$70, Sam wants \$65.


```bash
git merge --no-edit threshold-owner
grep -n -A4 '<<<<<<<' analysis.py
```
<!--output-->
```text
Auto-merging analysis.py
CONFLICT (content): Merge conflict in analysis.py
Automatic merge failed; fix conflicts and then commit the result.
5:<<<<<<< HEAD
6-THRESHOLD = 65
7-=======
8-THRESHOLD = 70
9->>>>>>> threshold-owner
```

Git stops (`CONFLICT (content)`) and writes three **markers** in the file, around the disputed line: `<<<<<<< HEAD` (start of the version on the branch you are on), `=======` (separator) and `>>>>>>> threshold-owner` (end of the version being merged). Resolving the conflict means **editing the file by hand** to keep only what you want (here, after discussion, \$70), deleting the markers, then declaring the conflict settled with `git add` and finishing with a commit. Before you validate, **always run the code again**: a merge can succeed without conflict and still produce a program that no longer works.


```bash
# (after editing analysis.py: we keep THRESHOLD = 70 and delete the markers)
git add analysis.py
git commit -q --no-edit
git log --oneline --graph | head -n 5
```
<!--output-->
```text
*   53e522c Merge branch 'threshold-owner'
|\  
| * dc7c6c0 Threshold at $70
* | 3e5719c Threshold at $65
|/  
```

> 💡 **Fewer conflicts.** They are all the rarer when branches live a short time, when you often bring `main` into your branch, when you avoid reformatting a whole file while others are working on it, and when you share out the files. A conflict is above all a sign that some **communication** needs catching up.

> 📒 **Practice.** Workbook, chapter 6: application 6.2, exercise 6.5.

### 6.1.9 Labeling a version: tags

When a version has a special meaning ("the report delivered to the bank"), you give it a **tag**, a label that no longer moves, unlike a branch.

```bash
git tag -a v1.0-bank-report -m "Version delivered to the bank"
git tag
```
<!--output-->
```text
v1.0-bank-report
```

This is the answer to the question that opened the chapter: "which code produced the chart sent to the bank?" You only have to note the *tag* in the report.

### 6.1.10 Remote repositories: sharing and backing up

So far everything has happened on a single machine. To collaborate, or simply to **back up your work**, you use a **remote repository** (*remote*): another Git repository, hosted on a server or on a site such as GitHub. Four commands are enough to grasp the essentials:

| Command | Effect |
|---|---|
| `git clone <address>` | full copy of a remote repository (history included) on your machine |
| `git push` | sends your new commits to the remote repository |
| `git fetch` | retrieves the new commits from the remote **without** touching your files |
| `git pull` | `fetch`, then merge into your current branch |

There is nothing mysterious about a remote repository: it is a Git repository like any other, often a *bare* one (without a working folder). So you can **simulate it without the Internet**, with a second folder on the machine: that is what application 6.3 of the workbook does. With a real service, the commands look like this (*not run here: it takes an account and a connection*):

```bash
git remote add origin git@github.com:name/repo.git   # declare the address of the remote repository
git push -u origin main                              # send your work
git pull                                             # retrieve the others' work
```

The standard team workflow is: (1) create a **branch** for each task; (2) push it to the site; (3) open a **pull request**: a page where colleagues review the changes, comment on them, then accept the merge into `main`; (4) delete the branch. A *fork* is a personal copy of a repository that does not belong to you, used to propose changes to it.

> 📒 **Practice.** Workbook, chapter 6: application 6.3.

### 6.1.11 Good practice for data science

1. **One commit = one idea.** Fixing a bug and adding an analysis are two commits.
2. **Do not version large data files or secrets.** For bulky datasets, store them elsewhere and version a small file describing where they come from, or use a dedicated tool (*Git LFS*, *DVC*).
3. **Version the code that produces the results, not the results.** A chart can be regenerated; a script cannot be reconstructed.
4. **Commit often, push regularly.** A hard drive can die; a remote repository is a backup.
5. **Add a `README` file**: what the project is for, how to run it (6.3 and 6.5).
6. **Put tags** on the versions you deliver.

A mini cheat sheet of the section's commands:

| I want to… | Command |
|---|---|
| start a repository | `git init` |
| see the state of the folder | `git status` |
| prepare / record | `git add file` then `git commit -m "message"` |
| see what changed | `git diff`, `git diff --staged` |
| read the history | `git log --oneline --graph` |
| throw away my changes to a file | `git restore file` |
| cancel a commit cleanly | `git revert <commit>` |
| create / switch branch | `git switch -c name`, `git switch name` |
| merge | `git merge name` |
| put a label | `git tag -a name -m "message"` |
| copy / send / retrieve | `git clone`, `git push`, `git pull` |

> ✅ **Key takeaways**
> - Git keeps an **album of complete photographs** of your folder; each photo (*commit*) carries a message, an author, a date and a pointer to its parent.
> - Three areas: working folder → `git add` → staging area → `git commit` → repository.
> - Almost everything can be recovered (`restore`, `revert`, `switch --detach`) **if you recorded it**. Make small, frequent commits.
> - A **branch** is a pointer: creating one costs nothing; you test an idea on it before **merging**.
> - A **conflict** only appears when two changes touch the same line; you edit, `add`, `commit`, and **run the code again**.
> - `.gitignore` for temporary files and secrets; committed secrets are lost secrets.
> - A **remote repository** (GitHub…) is an ordinary Git repository used for sharing and backing up.


## 6.2 Jupyter notebooks

> 💡 **Intuition.** A **notebook** is a document in which you mix, in the order in which you think: **text** ("here is the question"), **code** ("here is the calculation") and the **result** of that code (table, chart), right below it. It is the data scientist's lab notebook: you explore, you try things, you comment, and the whole reads like a story. The project is called **Jupyter** (from *Julia, Python, R*, the three original languages); its files have the extension `.ipynb`.

In a notebook, you type a calculation, press `Shift + Enter`, and the result appears instantly. No cycle of "write the file, save it, launch the program, look at the screen": it is ideal for **exploring** data, **teaching**, or **telling the story** of an analysis. But this tool has a sneaky flaw, and the whole second half of this section is devoted to it: **a badly kept notebook produces results that cannot be reproduced**.

### 6.2.1 The ingredients: cells and kernel

A notebook is a sequence of **cells** of two main kinds:

| Cell type | Content | Result when run |
|---|---|---|
| **Code** | Python (or another language) | the output of the code: text, table, chart, error |
| **Markdown** | formatted text, headings, lists, formulas `$…$` | formatted text (nothing is "computed") |

Behind the interface hides a second ingredient, essential for understanding everything else: the **kernel**. It is a **Python program running in the background**, with its own **memory**. When you run a cell, its code is sent to the kernel, which runs it and sends back the result. The variables created by a cell **stay in the kernel's memory** and are therefore visible to every cell run afterwards.

```text
  ┌───────────────────────────┐          ┌──────────────────────────┐
  │  Interface (browser)      │ ─ code ─►│  Python kernel           │
  │  cells, text, images      │ ◄─output─│  (variables in memory)   │
  └───────────────────────────┘          └──────────────────────────┘
        the .ipynb file                    disappears if you close
        (text + results)                   or restart the kernel
```

Keep this picture in mind: **the file** `.ipynb` and **the memory** of the kernel are two separate things. The file keeps the text, the code and the last results displayed; the memory contains the *current* state of the variables, which may very well no longer match what the code written in the file would produce.

To install and launch the interface (*not run here: the interface opens in a browser and cannot be reproduced in a book*):

```bash
pip install jupyterlab        # installs JupyterLab (the modern interface)
jupyter lab                   # starts the server and opens the browser
```

You can also open notebooks directly in **VS Code** (Jupyter extension), or online, without installing anything, in **Google Colab** (a free service from Google; not tested here). The file format is the same everywhere.

### 6.2.2 A notebook is a text file (JSON)

There is nothing magical in an `.ipynb` file: it is **JSON**, a text format that describes nested data (dictionaries and lists), readable by any language. To convince ourselves, let us make a notebook with two cells using the `nbformat` library, and look at the code cell **as plain text**:

```python
import json
import nbformat
from nbformat import v4 as nbf

nb = nbf.new_notebook(cells=[
    nbf.new_markdown_cell("# Shop sales", id="title"),
    nbf.new_code_cell("import pandas as pd\ndf = pd.read_csv('data/orders.csv')\ndf.shape", id="loading"),
])
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
print(json.dumps(nb.cells[1], indent=1))
```
<!--output-->
```text
{
 "id": "loading",
 "cell_type": "code",
 "metadata": {},
 "execution_count": null,
 "source": "import pandas as pd\ndf = pd.read_csv('data/orders.csv')\ndf.shape",
 "outputs": []
}
```

We recognize the `cell_type` (`code`), the `source` (the text typed), and two fields specific to code cells: `execution_count` (the execution number, empty as long as the cell has not run) and `outputs` (the list of results displayed, empty for now). Now let us run the notebook with `nbclient`, the library that drives a kernel from a program (this is what the "Run All" button does):

```python
from nbclient import NotebookClient

NotebookClient(nb, kernel_name="python3", resources={"metadata": {"path": "."}}).execute()
cell = nb.cells[1]
print(cell.execution_count, cell.outputs[0].data["text/plain"])
```
<!--output-->
```text
1 (400, 4)
```

The cell now carries its **execution number** (1) and its **output** (the table has 400 rows and 4 columns), recorded in the file itself. A chart would be stored as an image encoded as text: a notebook with many charts therefore becomes bulky.

> 🧭 **What this implies.** Since the results are *written in the file*, you can open a notebook and see results **without running anything**. That is handy for sharing… and dangerous, because **nothing guarantees that these results match the code displayed** (see 6.2.3).

> 📒 **Practice.** Workbook, chapter 6: application 6.4.

### 6.2.3 The pitfall: hidden state

In an ordinary Python script, the order of execution is that of the file, from top to bottom, always. In a notebook, **you choose the order**: you can run cell 5 three times, skip cell 3, go back and change cell 1 without rerunning the following ones, or even delete a cell whose variable goes on existing in memory. The kernel remembers everything.

To see this phenomenon without a notebook, let us **simulate** a kernel in pure Python: a dictionary `memory` plays the kernel's memory, and `run` plays the role of `Shift + Enter`. Three cells compute the price of an order of three items at \$50, including 19% tax. Then the owner corrects the price to \$80, reruns cell A and cell C… and **forgets to rerun B**.

```python
memory = {}
def run(code): exec(code, memory)                # plays "Shift + Enter"

A, B, C = "price = 50", "total = price * 3 * 1.19", "print('Total with tax:', round(total, 2), '$')"
for cell in (A, B, C): run(cell)                 # normal run: 50 × 3 × 1.19 = 178.5
A = "price = 80"
run(A); run(C)                                   # we correct A and rerun C, but not B
```
<!--output-->
```text
Total with tax: 178.5 $
Total with tax: 178.5 $
```

The total displayed is **still \$178.50** although the price is now \$80: the variable `total` in memory dates from the old run of B. On screen, cell A shows 80, cell C a wrong total, and nothing signals the inconsistency. Worse: a colleague who runs the notebook from top to bottom gets $80\times3\times1.19=285.6$ dollars, a result **different** from the owner's. Another variant of the same pitfall is the **deleted cell**: a variable defined in a cell erased "to tidy up" goes on living in the kernel, until someone else opens the notebook and gets a `NameError` (see application 6.5 of the workbook).

These scenarios have one thing in common: **the result depended on an invisible state**, the kernel's memory, which is written nowhere in the file. It is the number one cause of non-reproducible notebooks. The antidote is simple:

> ⚠️ **The "Restart & Run All" rule.** Before sharing a notebook, committing it or taking a number from it for a report, do **Kernel → Restart Kernel and Run All Cells**. This wipes the memory and replays all the cells **in the order of the file**. If everything passes and the results do not change, your notebook is healthy. If it breaks, you have just discovered a hidden state, and it is better to discover it now than in front of your client.

> 📐 **Why this comes down to a problem of order.** A program is reproducible if its result is a **function** of its inputs (code + data + random seed). In a notebook, the result also depends on the **sequence of cells run**: a *sequence*, not just a set. There are $n!$ ways of ordering $n$ cells, and the file keeps only a partial trace of the one you used (the numbers `[1]`, `[2]`…). Imposing the order of the file ("Run All") brings the dependence down to **a single** canonical sequence: the one you read.

### 6.2.4 Spotting a suspicious notebook

The execution numbers recorded in the file let you spot suspicious notebooks **without running them**. A notebook run in one go, on a fresh kernel, shows `[1]`, `[2]`, `[3]`… with no gap or jump. If the numbers are out of order (3, 1, 2), if a cell has never run, or if an error is recorded, the alarm goes off. Such a detector takes about fifteen lines of Python (it is a good small example of applying the functions and lists of chapter 4 to a notebook file); it does not *prove* that a notebook is reproducible (the only proof is to run it again), but it spots the blatant cases in a millisecond, for example in a script that checks everything before each commit. You will write it in application 6.5 of the workbook.

### 6.2.5 Good practice

1. **Restart & Run All before any sharing.** Rule number one.
2. **Imports and settings in the first cell**: libraries, file paths, and the random seed that makes your results repeatable (`default_rng(42)`). You see at once what the notebook depends on.
3. **One notebook, one question.** A notebook with 200 cells is unmanageable; split it: `01-cleaning.ipynb`, `02-exploration.ipynb`, `03-model.ipynb`.
4. **Move reusable code into `.py` files** (cleaning functions, calculation functions) and import them: `from tools import clean`. This code can be tested (4.6), versioned cleanly with Git, and used by other notebooks.
5. **Write text between the cells**: headings, assumptions, interpretation. The notebook is a story, not a draft.
6. **Relative paths** (`data/orders.csv`), never an absolute path specific to your computer: the notebook must work on another machine.
7. **Do not use the notebook for production.** Once the analysis has settled, a `.py` script launched from the command line (6.3) is more reliable than a notebook clicked through by hand.

### 6.2.6 Notebooks and Git: the problem of outputs

A notebook is a text file, so Git can track it. But since the **outputs** and the **execution numbers** are stored in the file, the slightest rerun changes dozens of lines (encoded charts, changing numbers): the `git diff` comparisons become unreadable and the merge conflicts nightmarish. The usual practice is to **keep only the sources in Git**, erasing the outputs before committing. Erasing the outputs means emptying the `outputs` list and resetting `execution_count` to empty in each code cell: application 6.5 does it in a few lines with `nbformat`. In practice, nobody writes this cleanup by hand: the `nbstripout` tool installs itself as a Git "hook" and erases the outputs automatically at each commit. The other side of the coin: the committed file no longer shows any results; so you publish an **exported** version alongside it (see below).

### 6.2.7 Exporting: from the notebook to the report, to the script

The `nbconvert` library turns a notebook into other formats: **HTML** (to send by email), **PDF**, **Markdown**, or a **Python script** (the code alone). On the command line, the `--execute` option first replays the whole notebook in a fresh kernel, which is exactly the "Restart & Run All" rule, automated:

```bash
jupyter nbconvert --to html --execute analysis.ipynb       # web page, after replaying everything
jupyter nbconvert --to script analysis.ipynb               # the code alone, as a .py file
jupyter nbconvert --to markdown analysis.ipynb             # Markdown document
```

(*These commands assume a file `analysis.ipynb`; they are run for real in application 6.4 of the workbook.*) For a PDF, `--to pdf` also requires a LaTeX installation (6.5).

### 6.2.8 To finish: choosing your tool

| I want… | I use… |
|---|---|
| to explore data, try out ideas | a **notebook** |
| a repeatable, automated process (every evening) | a `.py` **script** |
| a function that I will reuse | a `.py` **module**, imported into the notebook |
| a report that is reproducible from end to end | a document that mixes text and code, run in one go (6.5) |

> ✅ **Key takeaways**
> - A notebook = **cells** (code / Markdown) + a **kernel** (the memory). The `.ipynb` file is JSON that stores the code **and** the last results.
> - Main pitfall: **hidden state**. The kernel's memory can contain variables that no longer match the code as written (cell changed but not rerun, cell deleted…).
> - Before sharing: **Restart & Run All**. Execution numbers `[1], [2], [3]…` without gaps are a good sign.
> - Put reusable code in `.py` files, do not version the outputs, export with `nbconvert`.
> - A notebook is for **exploring and telling the story**, a script is for **producing**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.4 and 6.5, exercise 6.6.


## 6.3 Command line and environments

> 💡 **Intuition.** A graphical interface is a **restaurant menu**: you point at what you want among the things on offer. The **command line** (or *terminal*) is talking directly to the cook: you can ask for things the menu never planned for, and above all **write your order on a piece of paper** so you can replay it identically tomorrow, or give it to a colleague. For a data scientist, this second point is crucial: a sequence of commands is a **reproducible recipe**, whereas a series of clicks leaves no trace.

The terminal is intimidating at first: a black screen, a blinking cursor, no hints. Yet a dozen commands are enough to become efficient, and they last a whole career: on your computer, on a remote server, in a container, in an automation tool. In this book we use **Bash**, the terminal of Linux, of macOS and of Git Bash/WSL on Windows.

### 6.3.1 Finding your way around folders

Files are stored in a **tree**: a folder contains files and other folders. The terminal is always "placed" in a folder, the **current folder**. Five commands to find your way:

| Command | Meaning | Mnemonic |
|---|---|---|
| `pwd` | show the current folder | *print working directory* |
| `ls` | list the contents of the folder | *list* |
| `cd folder` | move into a folder | *change directory* |
| `mkdir folder` | create a folder | *make directory* |
| `touch file` | create an empty file (or update its date) | |

To **copy, move, rename, delete**, you likewise have `cp`, `mv` (which does both jobs: moving and renaming) and `rm`. A few **special paths** are worth knowing: `.` is the current folder, `..` the **parent** folder, `~` your home folder, `/` the root of the whole tree. A path is **absolute** if it starts from the root and **relative** if it starts from the current folder (`data/orders.csv`).

> ⚠️ **`rm` has no trash can.** What is deleted in the terminal is **gone for good**. Never type `rm -r` without rereading the whole line, and never write a delete command with a path you have not checked with `ls` just before. With Git (6.1), at least, you can always recover a recorded version.

> 💡 **Four tricks that change your life.** (1) The **Tab** key completes file names: type `cd sal` then Tab. (2) The **↑** arrow recalls the previous commands; `Ctrl + R` searches the history. (3) **Ctrl + C** interrupts a running command. (4) `command --help` (or `man command`) shows the documentation of any command.

Here is the tree of a well-organized analysis project, created in one go. The syntax `{a,b,c}` is a **brace expansion**: a single `mkdir` line creates the four folders.

```bash
cd ~/workshop
mkdir -p sales-study/{data,notebooks,src,reports}
cp shop/orders.csv sales-study/data/
cd sales-study
find . -not -name '.' | sort
```
<!--output-->
```text
./data
./data/orders.csv
./notebooks
./reports
./src
```

Each folder has a role: the raw data is never modified, the notebooks explore, `src` contains the reusable code, `reports` receives the results.

### 6.3.2 Looking at the contents of a file

A CSV file is a **text** file: you can read it in the terminal without opening it in a spreadsheet. This is very handy for quickly checking a file of several million lines that Excel could not open.

```bash
cd data
head -n 3 orders.csv
tail -n 2 orders.csv
wc -l orders.csv
```
<!--output-->
```text
channel,amount,delivery_days,satisfaction
Shop,44.8,0,4
Website,34.5,2,4
Social,37.5,3,4
Website,31.4,4,4
401 orders.csv
```

`head -n 3` shows the first 3 lines, `tail -n 2` the last 2, `wc -l` counts the lines: the CSV has one header line (the column names) then one order per line, so 401 lines for 400 orders. To browse a long file page by page, there is `less` (move forward with the space bar, quit with `q`); `cat file` displays the whole file at once.

### 6.3.3 Querying data with text tools

There are a few tools that are very old, very fast, and perfectly suited to data files in columns. Each tool does **one thing**:

| Tool | Role |
|---|---|
| `grep pattern` | keep the lines that contain the pattern |
| `cut -d, -f2` | extract column no. 2 (separator `,`) |
| `sort` | sort (`-n`: numeric, `-r`: descending, `-t,`: separator, `-k2`: column) |
| `uniq -c` | count identical **consecutive** lines (hence the `sort` before it) |
| `awk` | mini-language for computing on columns |

How many orders come from the "Social" channel? And how many from each channel? For the second question, we have to extract the channel column (without the header), sort it to group the identical values, then count:

```bash
grep -c Social orders.csv
tail -n +2 orders.csv | cut -d, -f1 | sort | uniq -c | sort -rn
```
<!--output-->
```text
138
    148 Website
    138 Social
    114 Shop
```

The second line is a **pipeline**: `tail -n +2` removes the header ("start at line 2"), `cut -d, -f1` keeps the first column, `sort` groups the channels, `uniq -c` counts each group, and `sort -rn` ranks from the most frequent to the rarest. The symbol `|` (the "pipe") sends the output of one command to the input of the next. The website is the top channel by number of orders, ahead of social media and the shop. To compute something, an average amount for example, we use `awk`: it reads the file line by line, `$2` stands for the 2nd column, `NR` for the line number.

```bash
awk -F, 'NR > 1 { sum += $2; n++ } END { printf "average amount: $%.2f over %d orders\n", sum/n, n }' orders.csv
```
<!--output-->
```text
average amount: $60.25 over 400 orders
```

The `-F,` option sets the separator. For each line except the header (`NR > 1`), we add the amount to a sum and we count; at the end (`END`) we display the mean: we do find the \$60.25 of chapter 3.

> 🧭 **When to use what?** These commands shine for a **quick glance**, for processing files too big for memory, or for assembling a processing chain in a script. As soon as the analysis gets subtle (joins, missing values, statistics), we switch to pandas (4.4). The two approaches complement each other.

### 6.3.4 Pipes and redirections: assembling small tools

All these commands obey the same philosophy, known as the "**Unix philosophy**": *each program does one thing, does it well, and reads/writes text*. So all the programs plug into one another, like LEGO bricks. There are three streams: **standard input** (keyboard or pipe), **standard output** (screen) and **standard error** (the screen too, but separate). The operators that redirect to or from files:

| Operator | Effect | Example |
|---|---|---|
| `>` | write the output to a file (**overwrites** what was there) | `ls > list.txt` |
| `>>` | **append** the output to the end of the file | `echo "end" >> list.txt` |
| `<` | read the input from a file | `sort < list.txt` |
| `2>` | redirect the **error messages** | `ls missing 2> errors.txt` |

Let us save a summary of the sales in a file, then provoke an error to see the **exit code**:

```bash
cd ..
tail -n +2 data/orders.csv | cut -d, -f1 | sort | uniq -c > reports/orders-by-channel.txt
cat reports/orders-by-channel.txt
ls data/nonexistent.csv 2> reports/errors.txt
echo "exit code: $?"
```
<!--output-->
```text
    114 Shop
    138 Social
    148 Website
exit code: 2
```

The special variable `$?` contains the **exit code** of the last command: **0 means "everything went well"**, any other value signals an error (here, `ls` failed: the message went into `errors.txt` instead of being displayed). Scripts rely on these codes to chain steps: `command1 && command2` runs the second **only if** the first succeeded; `command1 || command2` runs it only if the first failed.

> 📒 **Practice.** Workbook, chapter 6: application 6.6, exercises 6.1, 6.2 and 6.4.

### 6.3.5 Running Python programs from the terminal

The most useful thing is being able to **run your own Python scripts**, with parameters. The arguments typed after the script's name are available in Python in the list `sys.argv` (the first element, `sys.argv[0]`, is the name of the script itself). Here is a small tool that summarizes a CSV file given as an argument:

```bash
cat > src/summary.py <<'END'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1])
print(f"{len(df)} rows, {df.shape[1]} columns")
print(df.describe().loc[["mean", "max"]].round(2))
END
python src/summary.py data/orders.csv
```
<!--output-->
```text
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
max   255.70          13.00          5.00
```

A good tool respects the exit code convention: **0** when all is well, a nonzero code (with a clear message) for a missing file or incorrect usage. In Python, you do this with `sys.exit(code)`. Application 6.7 of the workbook adds this error handling to our tool. Two useful variants of `python`: `python -c "print(2+3)"` runs one line, `python -m module` runs a module from the library (for example `python -m venv`, coming right up).

### 6.3.6 The library problem: virtual environments

Here is a scenario that happens to everyone. In January, the owner installs `pandas` for her analysis. In June, she starts another project that needs an **older** version of the same library. If everything is installed in the same place, updating breaks the old project, and downgrading breaks the new one. Worse: when she sends her code to a colleague, how do they know which versions to use? Hence the **virtual environment**:

> 💡 **Definition.** A virtual environment is an **isolated folder** containing a copy of the Python interpreter and its own libraries. Each project has its own: the libraries of one never affect those of another. You **create** the environment, **activate** it, then install what the project needs in it with **pip**, Python's package manager.

Here is the full cycle. So as not to download hundreds of megabytes in this example, we install a tiny library, `tabulate` (which formats tables nicely as text), instead of `pandas`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install --quiet tabulate 2>&1 | grep -v -i -E "notice|warning"
pip freeze > requirements.txt
cat requirements.txt
deactivate
```
<!--output-->
```text
tabulate==0.10.0
```

`python -m venv .venv` creates the environment in a hidden folder named `.venv`. `source .venv/bin/activate` **activates** it: from that moment on, `python` and `pip` mean the ones in the `.venv` folder (on Windows, the activation command is `.venv\Scripts\activate`). `pip install` installs the library **in `.venv` only**, and `pip freeze` lists everything that is installed, with the **exact version numbers**. This last point is the key to reproducibility: you save this list in a file, traditionally named `requirements.txt`, which you version with Git (6.1). Anyone who receives the project rebuilds **the same environment** in three commands: create a fresh environment, activate it, then `pip install -r requirements.txt`. The `.venv` folder itself is not shared (it is specific to the machine, and bulky): it is listed in the `.gitignore` of 6.1, and only `requirements.txt` travels with the project.

> ⚠️ **`requirements.txt` pins the libraries, not Python itself.** Mention the Python version in the `README` too ("tested with Python 3.13"). For more advanced needs, there are tools that also manage the Python version: `conda` (very common in data science, especially on Windows), `uv` (recent and very fast), or Poetry. They all meet the same need: isolate, pin, reproduce.

For the whole book, the installation recommended in the foreword would therefore be (*not run here: it downloads about 200 MB of libraries*):

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy pandas scipy matplotlib seaborn
pip freeze > requirements.txt
```

> 📒 **Practice.** Workbook, chapter 6: application 6.9, exercise 6.7.

### 6.3.7 Environment variables and `PATH`

The terminal keeps **variables** (named text) in memory, which you read with `$`: that is how we used `$?` and `$DATA`. You create one with `NAME=value` (no spaces around the `=`); `export` makes it visible to the programs launched afterwards.

```bash
export TAX_RATE=0.19
python -c "import os; print('Tax rate read from Python:', float(os.environ['TAX_RATE']))"
```
<!--output-->
```text
Tax rate read from Python: 0.19
```

This mechanism is used to **pass settings** to a program without writing them in its code: a file path, a rate, or a **database password** (which you never put in the code or in Git!). One variable is particularly important: **`PATH`**, the list of folders where the terminal looks for programs. When you type `python`, the terminal goes through the folders of `PATH` in order and launches the first `python` it finds. **Activating a virtual environment simply means putting its `bin` folder at the front of the `PATH`**: that is why `python` then means the one in `.venv`.

### 6.3.8 And on Windows?

Three options: **WSL** (a real Linux built into Windows, recommended), **Git Bash** (supplied with Git for Windows), or **PowerShell**, which has its own command names:

| Bash | PowerShell | Role |
|---|---|---|
| `pwd` | `pwd` or `Get-Location` | current folder |
| `ls` | `ls` or `dir` | list |
| `cp`, `mv`, `rm` | `cp`, `mv`, `rm` | copy, move, delete |
| `cat` | `cat` or `type` | display a file |
| `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` | activate the environment |

> ✅ **Key takeaways**
> - A sequence of commands is a **reproducible recipe**; a click is not.
> - Finding your way: `pwd`, `ls`, `cd`, `mkdir`, `cp`, `mv`, `rm` (no trash can!). `.` = here, `..` = parent, `~` = home.
> - Reading and querying text: `head`, `tail`, `wc`, `grep`, `cut`, `sort`, `uniq`, `awk`. You assemble them with `|` and redirect with `>`, `>>`, `2>`.
> - A program returns an **exit code** (0 = success); `&&` and `||` rely on it.
> - **One virtual environment per project**: `python -m venv .venv`, `source .venv/bin/activate`, `pip install`, `pip freeze > requirements.txt`. You share `requirements.txt`, not `.venv`.


## 6.4 ➕ Going further: shell scripts, advanced environments and Docker

> 🧭 **Optional section.** It extends section 6.3 for those who want to **automate** their analyses (shell scripts), **isolate** their projects more finely, and discover **Docker**, the tool that packages a project with its whole system. You can go straight to 6.5 without losing the thread.

### 6.4.1 Writing a shell script

When you find yourself typing the same sequence of commands for the third time, you put it in a **shell script**: a text file containing commands, run in one go. Our first script shows, for a file of orders, the number of orders by channel. It introduces the basic ingredients: **arguments** (`$1` is the first argument, `$#` is how many there are), **variables**, a **test** (`if`), a **loop** (`for`) and **command substitution** (`$( … )` inserts the result of one command into another).

```bash
mkdir -p scripts
cat > scripts/report.sh <<'END'
#!/usr/bin/env bash
set -euo pipefail
[ "$#" -eq 1 ] || { echo "usage: $0 file.csv" >&2; exit 2; }
total=$(( $(wc -l < "$1") - 1 ))
echo "== $total orders in $1 =="
for channel in Shop Social Website; do
    echo "  $channel: $(grep -c "^$channel," "$1")"
done
END
bash scripts/report.sh data/orders.csv
```
<!--output-->
```text
== 400 orders in data/orders.csv ==
  Shop: 114
  Social: 138
  Website: 148
```

Let us go through this file:

- The first line, `#!/usr/bin/env bash`, is called the **shebang**: it says which program to run the file with. The lines that start with `#` are **comments**.
- `set -euo pipefail` is a **seat belt** that you put at the top of any serious script: `-e` stops the script at the first command that fails, `-u` refuses to use a variable that was never defined (often a typo), `-o pipefail` makes a pipeline fail if any of its commands fails (and not only the last one).
- The line `[ "$#" -eq 1 ] || { … }` checks that we received exactly one argument; otherwise it prints a usage message **on standard error** (`>&2`) and exits with code 2.
- `total=$(( $(wc -l < "$1") - 1 ))` computes the number of lines minus the header (the double parentheses `$(( … ))` do integer arithmetic).
- The `for` loop goes through each channel; `grep -c "^$channel,"` counts the lines **starting** with the channel's name followed by a comma.

A script can also be made directly executable. Run `chmod +x scripts/report.sh` once; from then on, `./scripts/report.sh` is enough to start it. It can also apply a process to **each file** in a group with a loop (the wildcard `*` stands for all the files matching a pattern, such as `data/*.csv`), or be chained with other scripts in a small **pipeline**.

### 6.4.2 Chaining steps: failing loudly

A real analysis project is a **chain of steps**: check the data, compute, produce the report. The crucial point is what happens when a step fails. With `set -e`, the script **stops dead** at the first failing step and returns an error code: you know immediately that something is wrong. Without this seat belt, it carries on as if nothing had happened, announces "done" and returns code 0 (success!) even though **nothing was computed**: the worst possible scenario, because nobody suspects that the report is empty or partial. Hence the rule: **a script that fails must fail loudly**. Application 6.8 of the workbook puts the two behaviors side by side.

> ⚠️ **The limits of the shell.** The shell is perfect for **chaining programs** and handling files and folders. But as soon as you need calculations, data structures or nontrivial logic, switch to Python: 300 lines of it will be more readable and more testable than 300 lines of shell. A practical rule: if the script goes beyond about fifty lines or needs arrays, it is a Python script.

### 6.4.3 Running a script unattended: `cron`

On Linux and macOS, the **cron** program runs commands at set times. You configure it by adding lines to the **cron table** (`crontab -e`). A line has five time fields (minute, hour, day of the month, month, day of the week) followed by the command. For example, to run our script every day at 7 a.m.:

```bash
# minute hour day month weekday   command
0 7 * * *  cd ~/workshop/sales-study && bash scripts/report.sh data/orders.csv
```

(*Not run: the cron table belongs to the machine's user, and the result would only be visible at 7 a.m.*) The `*` means "all values". On Windows, the equivalent is the *Task Scheduler*. In the cloud, people use richer orchestration services (such as Airflow), which you will meet in the later volumes of the series.

### 6.4.4 Isolating more finely: several versions of the same library

In 6.3.6, we said that separate projects may need **different versions** of the same library: two virtual environments coexist without getting in each other's way, each with **its own** version, requested with `==` in the installation command (application 6.9 of the workbook demonstrates it). In a `requirements.txt` file, the **version numbers** can be written more or less strictly:

| Written as | Meaning |
|---|---|
| `pandas==3.0.0` | exactly this version (maximum reproducibility) |
| `pandas>=3.0,<4` | any 3.x version, from 3.0 onwards |
| `pandas` | any version (not recommended: the result changes over time) |

The good practice to remember: **`==` to reproduce a result** (a report delivered to a client, an article), a **range** for a library under development that must stay compatible with others. Two alternative tools you will come across (*not run here: not installed*):

```bash
conda create --name sales-study python=3.13 pandas   # conda also installs Python itself
uv venv && uv pip install -r requirements.txt        # uv: a very fast installer, compatible with pip
```

### 6.4.5 Docker: packaging the project with its system

A virtual environment isolates the **Python libraries**. But your analysis may depend on something else: a precise version of Python, a system library, a tool such as R, a configuration. "It works on my machine!" is still possible. **Docker** solves this problem by packaging the project with **its whole base operating system**, in a kind of mini virtual computer called a **container**.

> 💡 **An analogy.** A virtual environment is a **personal shelf** in a shared kitchen: your ingredients are yours, but the kitchen (the system) belongs to everyone. Docker is a **meal delivered in a sealed box**: the box contains the food, the cutlery and even the table. Wherever you open the box, the meal is identical.

Three words to remember:

- An **image** is the frozen **template**: the base system, Python, your libraries, your code. You build it once from a **recipe** (the `Dockerfile`).
- A **container** is a **running instance** of an image. You can start ten of them from the same image.
- A **registry** (such as *Docker Hub*) is a warehouse of images, a bit like GitHub for code: you find ready-to-use images there (`python`, `postgres`, `jupyter`…).

Here is the `Dockerfile` of an analysis project like ours:

```dockerfile
# a ready-made Python image
FROM python:3.13-slim
# the working folder in the container
WORKDIR /app
# the list of libraries, installed during the build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# then the rest of the project
COPY . .
# the command launched when the container starts
CMD ["python", "src/summary.py", "data/orders.csv"]
```

`FROM` chooses the base, `WORKDIR` sets the folder, `COPY` copies files from your machine to the image, `RUN` runs a command **during the build**, `CMD` defines what the container will do **at startup**. The order of the lines matters: Docker caches each step, and copying `requirements.txt` **before** the code avoids reinstalling the libraries every time a script changes. You build, then you run:

```bash
docker build -t sales-study .          # builds the image from the Dockerfile
docker run --rm sales-study            # starts a container, removes it at the end
docker run --rm -v "$PWD/reports:/app/reports" sales-study   # shares the reports/ folder
```

The third command shows an essential point: a container is **ephemeral**, and what it writes disappears with it. To get results out, you **mount** a folder of your machine in the container (`-v` option).

> ⚠️ **Not run, honestly.** Docker is not available in the environment where this book was written. Let us check rather than assume:

```bash
command -v docker || echo "docker: missing from this environment"
```
<!--output-->
```text
docker: missing from this environment
```

The `Dockerfile` and the commands above are therefore given **without output**, and were not tested here. They follow the standard pattern of Docker's documentation; if you try them, a syntax or version error is possible, and the error message will guide you.

> 🧭 **Docker in data science: what is it for?** (1) **Reproducing** an analysis years later, identically. (2) **Deploying** a model on a server (volume III). (3) **Working as a team** without everyone having to install the same software stack. (4) Easily launching complex software (a database, Jupyter) without installing it: `docker run postgres`. The cost: a learning curve and bulky images (from a few hundred MB to several GB).

> ✅ **Key takeaways**
> - A **shell script** stores commands in a file: shebang, arguments (`$1`, `$#`), `if`, `for`, `$(…)`. Start it with `set -euo pipefail` so that it fails **loudly**.
> - For anything that is calculation or complex logic, switch to Python; keep the shell for **chaining**.
> - `cron` runs commands at set times (5 time fields + command).
> - Several virtual environments can contain **different versions** of the same library; `==` pins a version, `>=,<` bounds it.
> - **Docker** packages a project with its system (image → container). Here: concepts and recipe given, but **not run**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.8 and 6.9, exercises 6.7 and 6.8.


## 6.5 ➕ Going further: reproducible research

> 🧭 **Optional section.** It brings together the chapter's tools to meet a central requirement of data science: **anyone must be able to redo your analysis, and get the same results.** You will see how to produce a report **that regenerates itself** from the data, along with random seeds, a `Makefile`, R Markdown, Quarto and LaTeX.

### 6.5.1 Reproducible, replicable: what are we talking about?

Two similar words, two different ideas:

| Term | Question asked | What is held fixed | What changes |
|---|---|---|---|
| **Reproducibility** | "If I rerun **exactly** the same analysis, do I get the same numbers?" | data, code, environment | nothing (it is a **technical** requirement) |
| **Replicability** | "If someone redoes the study with **new data**, do they reach the same conclusion?" | the method | the data (it is a **scientific** requirement) |

You cannot hope for the second without the first: if I cannot even redo my own calculations, nobody will be able to judge whether my conclusion is sound. Part of the "replication crises" seen in several disciplines comes from simple **lapses in reproducibility**: data changed by hand in a spreadsheet, forgotten version numbers, code nobody can find, steps done "with the mouse". The tools of the previous sections are the remedy. Here is the **checklist** we are going to work through:

| Element | Question to ask yourself | Tool (section) |
|---|---|---|
| **Data** | Have I kept the raw data intact? Can it be identified? | read-only `data/` folder, `sha256` checksum (6.5.8) |
| **Code** | Is it versioned? Can we find the version that produced the result? | Git (6.1) |
| **Randomness** | Do my simulations give the same numbers every time? | random seeds (6.5.2) |
| **Environment** | Which versions of Python and of the libraries? | `requirements.txt` (6.3), record of versions (6.5.3) |
| **Execution** | Do the steps follow one another without manual intervention? | scripts, `Makefile` (6.4, 6.5.5) |
| **Report** | Do the numbers in the text come *directly* from the code? | dynamic documents (6.5.4) |

### 6.5.2 Randomness under control: seeds

Many analyses call on chance: sampling, simulation, cross-validation, the bootstrap (3.7), model initialization. But a computer does not really draw at random: it computes a sequence of numbers that **looks** random from a starting point, the **seed**. Same seed, same sequence. Without an explicit seed, Python chooses a different one at each run (from the clock, for example), and the results change. Here is the mean of a sample of 10 orders drawn at random, with and without a seed:

```python
import numpy as np
import pandas as pd

amounts = pd.read_csv("data/orders.csv")["amount"].to_numpy()
def mean(rng, size=10):
    return amounts[rng.choice(len(amounts), size=size, replace=False)].mean()

print("seed 42, twice:", round(mean(np.random.default_rng(42)), 2), round(mean(np.random.default_rng(42)), 2))
print("no seed, twice identical?", mean(np.random.default_rng()) == mean(np.random.default_rng()))
```
<!--output-->
```text
seed 42, twice: 46.55 46.55
no seed, twice identical? False
```

With the same seed 42, we get **exactly** the same number every time, on any computer (for the same version of NumPy); without a seed, the two draws differ. This is what makes the book's numbers reproducible.

It remains to know **which seed to choose**. The answer is counterintuitive: *any one*, but **without choosing it by looking at the result**. Changing the seed until you get the result that suits you is a form of cheating called *p-hacking* (see 3.5). The seed serves to **freeze** a run, not to improve it. To check that a result is not an accident of the seed, look at it for **several seeds**:


For seeds 1 to 8, the means of samples of 10 orders range from \$43.30 to \$73.30, whereas the true mean of the population is \$60.25: they vary a great deal from one seed to another (see the standard error, 3.2). So there is nothing special about seed 42, and a conclusion that held only for that seed would be suspect. Two practical rules: **(1)** create **a single** generator `rng = np.random.default_rng(seed)` at the start of the program, and pass it to the functions that need it, rather than multiplying hidden seeds; **(2)** remember that each library has its own source of randomness (Python's `random`, NumPy, and later PyTorch, or scikit-learn with its `random_state` parameter): you must fix **every one** of those you use.

> ⚠️ **A seed does not guarantee identity between versions.** The same seed and code can give different draws if the **version** of NumPy changes (algorithms evolve). Hence the need to note the versions too, which comes next.

### 6.5.3 Recording the environment

The `requirements.txt` file (6.3) pins the libraries to *install*. You can also, at the end of a report, **print what was actually used**. It takes two lines and saves many an investigation (in R, the `sessionInfo()` function plays this role):

```python
import sys, importlib.metadata as meta
print("Python", sys.version.split()[0], "| numpy", meta.version("numpy"), "| pandas", meta.version("pandas"))
```
<!--output-->
```text
Python 3.13.3 | numpy 2.5.3 | pandas 3.0.6
```

The output is the **record of versions** for this run: you add it at the bottom of every report.

### 6.5.4 A report that builds itself

The most common flaw in a report: you compute a number in a notebook, you **copy it by hand** into a document, and three weeks later you update the data without updating the text. The remedy is called the **dynamic document** (*literate programming*): the text and the numbers are produced **by the same program**, so they cannot drift apart. We build this chain with what we already have:

```text
 data/orders.csv ──► src/make_report.py ──► report.md ──► pandoc ──► HTML, PDF
     (data)           (code: computes and    (consistent text        (formatting)
                       writes the text)       and numbers)
```

First step: a Python program that **writes** a Markdown document, inserting the computed numbers into it. Markdown is the format used to write this book.

```bash
cat > src/make_report.py <<'END'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1])
a = df["amount"]
print('---\ntitle: "The shop\'s sales"\nlang: en\n---\n')
print(f"The file contains **{len(df)} orders**; the average amount is "
      f"**${a.mean():.2f}**, the median **${a.median():.2f}**.\n")
for channel, g in df.groupby("channel"):
    print(f"- {channel}: {len(g)} orders, average order value ${g['amount'].mean():.2f}")
END
python src/make_report.py data/orders.csv > reports/sales-report.md
cat reports/sales-report.md
```
<!--output-->
```text
---
title: "The shop's sales"
lang: en
---

The file contains **400 orders**; the average amount is **$60.25**, the median **$51.00**.

- Shop: 114 orders, average order value $74.81
- Social: 138 orders, average order value $49.01
- Website: 148 orders, average order value $59.50
```

The program contains **no hard-coded number**: the number of orders, the averages and the breakdown by channel are computed. If the data changes tomorrow, you only have to run it again. The result is a clean Markdown file; **Pandoc**, the "Swiss army knife" of document conversion, turns it into a web page, a PDF or a Word document:

```bash
pandoc --standalone reports/sales-report.md -o reports/sales-report.html
ls reports
```
<!--output-->
```text
errors.txt
orders-by-channel.txt
sales-report.html
sales-report.md
```

Application 6.10 of the workbook adds a confidence interval, a formula, a table and a PDF to this report. Remember the principle: **no current date and no unfixed random value in a reproducible report**, otherwise two runs no longer produce the same file.

### 6.5.5 `make`: redo only what has changed

As long as the chain takes two commands, you can retype them. But a real project has dozens of steps: cleaning, tables, charts, report. Rerunning **everything** at each change is slow; rerunning the right steps **by hand** is a source of oversights. The **`make`** tool (born in 1976, still in great shape) solves both problems. In a file named `Makefile`, you describe **rules** to it: a target, its dependencies, and the command that builds the target from them. `make` compares the **modification dates**: if a dependency is more recent than the target, it **rebuilds** the target; otherwise it does nothing. Here is our project's `Makefile` (careful: the indentation of the commands **must be a real tab**, not spaces):

```makefile
reports/sales-report.html: reports/sales-report.md
	pandoc --standalone reports/sales-report.md -o $@

reports/sales-report.md: data/orders.csv src/make_report.py
	python src/make_report.py data/orders.csv > $@
```

Let us read it from top to bottom. The HTML report depends on the Markdown file; the Markdown file depends on the **data** and on the **program** that builds it. In the commands, `$@` stands for the target. Let us delete the files produced, then run `make` twice, and finally "touch" the data file (which updates its date):


```bash
make
make
touch data/orders.csv
make
```
<!--output-->
```text
python src/make_report.py data/orders.csv > reports/sales-report.md
pandoc --standalone reports/sales-report.md -o reports/sales-report.html
make: 'reports/sales-report.html' is up to date.
python src/make_report.py data/orders.csv > reports/sales-report.md
pandoc --standalone reports/sales-report.md -o reports/sales-report.html
```

**`make` displays each command it runs**: the first call redoes **both** steps, the second answers that there is **nothing to do**, and, when we "touch" the data file, **both** steps are triggered again.

> 💡 **The great benefit.** Only what depends on a change is redone. If the Markdown report is already up to date, `make` runs only the missing conversion; if nothing has changed, it does nothing. In a large project, this saves a considerable amount of time, and, above all, **the documentation of the processing chain** is the `Makefile` itself: a reader sees at a glance what depends on what. The project's `README` can then boil down to: "To reproduce everything: `make`".

### 6.5.6 The all-in-one tools: R Markdown and Quarto

Our homemade chain (Python writing Markdown, then Pandoc) works, but the data science world has standardized the same idea in dedicated tools: a **single file** mixes Markdown text and **code blocks**; when it is compiled, the code is run and **its results are inserted** in the final document (HTML, PDF, Word, slides).

**R Markdown** (for R, but also Python) works like this: the `.Rmd` file contains a header, text, `{r}` code blocks and **inline** R code in the text (an expression between backticks, preceded by `r`). The mean written in a sentence is then **computed** at compile time, never copied. Application 6.11 of the workbook compiles a real R Markdown document.

**Quarto** is the successor to R Markdown: the same idea, but independent of the language (Python, R, Julia), with more formats (websites, books, presentations). A `.qmd` file looks like this:

~~~markdown
---
title: "The shop's sales"
format: html
---

```{python}
import pandas as pd
df = pd.read_csv("data/orders.csv")
average = df["amount"].mean()
```

The average amount is `{python} round(average, 2)` dollars.
~~~

```bash
quarto render report.qmd              # produces report.html
quarto render report.qmd --to pdf     # produces a PDF (via LaTeX)
```

> ⚠️ **Not run.** Quarto is not installed in the environment where the book is written: the `.qmd` example and the two commands above are given **as an illustration, and were not tested here**. (R Markdown, on the other hand, is run in the workbook.) The exact syntax, notably that of the inline code `{python}`, may depend on the version of Quarto: consult its documentation if you install it.

### 6.5.7 LaTeX: typesetting formulas and PDFs properly

**LaTeX** (pronounced "lah-tek" or "lay-tek") is the typesetting language of scientific documents: it is what formats the formulas of chapters 1 to 3 of this book. You have already written it without knowing: `$\bar{x}$`, `\sum`, `\frac{a}{b}` are LaTeX commands. A complete document consists of a **preamble** (the settings) and a **body**:

```latex
\documentclass{article}
\usepackage{amsmath}
\begin{document}
95\% confidence interval for the mean:
\[ \bar{x} \;\pm\; 1.96\,\frac{s}{\sqrt{n}} . \]
\end{document}
```

A compiler (`xelatex`, installed with this book) turns this file into a PDF; application 6.11 of the workbook does it for real. In practice, you will almost never write *complete* LaTeX: you will let Pandoc or Quarto generate it from Markdown, and you will write only the formulas by hand. For writing a LaTeX document with others without installing anything, the online service **Overleaf** is widely used (not tested here).

### 6.5.8 Keeping a checksum of the data

The last link in the chain: making sure that the **data** has not changed behind your back. A **cryptographic checksum** (or *hash*) is a short text computed from the contents of a file: the slightest change in the file (even a single digit) changes the checksum completely. It is the principle we saw in 6.1.4 for Git's objects. You compute the checksum of `orders.csv`, you **note it in the `README`**, and anyone can verify it. Here, a typo slips into the file (the first amount, 44.8, becomes 448.0):

```bash
sha256sum data/orders.csv > data/CHECKSUMS.sha256
sha256sum -c data/CHECKSUMS.sha256
sed -i '2s/44.8/448.0/' data/orders.csv
sha256sum -c data/CHECKSUMS.sha256 || echo "ALERT: the data has been modified"
```
<!--output-->
```text
data/orders.csv: OK
data/orders.csv: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
ALERT: the data has been modified
```


The first check answers `OK`; after a single number is changed, it fails: the alarm goes off before we even start the analysis.

> 🧭 **A project's "reproducibility kit", on one page.** A well-kept project folder contains: a `README` (purpose, how to reproduce, Python version), a `requirements.txt` file, the **unmodified** raw data with its checksum, the code versioned with Git, a `Makefile` (or a script) that chains the steps, and the generated report. To archive a final version for the long term, you deposit everything on a service that assigns a stable identifier (*DOI*), such as **Zenodo** (not tested here).

> ✅ **Key takeaways**
> - **Reproducible** = same data + same code + same environment ⟹ same results. **Replicable** = same conclusions on new data.
> - **Random seed**: fix *one* seed per run, choose it *before* seeing the results, and check on several seeds that the conclusion holds. Note the library versions too.
> - **Dynamic document**: the text and the numbers come out of the **same** program (Python + Pandoc, R Markdown, Quarto); you never copy a number by hand.
> - **`make`** redoes only what is out of date; the `Makefile` documents the processing chain.
> - **LaTeX** typesets formulas and PDFs; you usually let Pandoc or Quarto generate it.
> - A **checksum** (`sha256sum`) detects any change in the data.

> 📒 **Practice.** Workbook, chapter 6: applications 6.10 and 6.11, exercises 6.9 and 6.10.


## Chapter 6 summary

You can now:

- **version** your work with Git: photograph it (`add`, `commit`), compare (`diff`), undo (`restore`, `revert`), work in parallel (branches, merges, conflicts) and share (remote repositories);
- **use a notebook** to explore and tell the story, **without falling into the hidden state trap** (Restart & Run All, order detector, not versioning the outputs);
- **use the terminal**: find your way around, read, filter and summarize files with `grep`, `cut`, `sort`, `uniq` and `awk`, assemble commands with pipes and redirections, understand exit codes;
- **isolate each project** in a virtual environment and **pin** its dependencies in `requirements.txt`;
- (optionally) **automate** with shell scripts and `make`, understand Docker, build a **dynamic report** (Python + Pandoc, R Markdown, Quarto, LaTeX), control random seeds and watch over the integrity of the data with a checksum.

The common thread of the whole chapter fits in one sentence: **a result only exists if it can be redone**. You now have all the foundations of the volume: mathematics (chapter 1), probability (2), statistics (3), programming (4), databases (5) and working tools (6). It is time to put everything together in the **volume project** (in the workbook): a complete study of the shop's sales, from the raw data to the report.

> 📒 **Practice.** The workbook (chapter 6) gathers the eleven guided applications and the ten solved exercises of this chapter.


---

# Key points

> "You only really know something when you can explain it to somebody else without looking at your notes."

This short last chapter **sets down the essentials** of each chapter in a few lines, so that you can come back to them. The checking happens in the workbook: an end-to-end project and thirty self-assessment questions with their answers.

## The key points, chapter by chapter

| Chapter | What you should take away |
|--|----------|
| **1. Mathematics** | A vector is a list of numbers *and* an arrow; a matrix **transforms** space. Eigenvalues say how much a direction is stretched, and the SVD gives the best simplified approximation of a table. The derivative measures a rate of change, the **gradient** points toward the steepest ascent: to optimize, we **go down** the opposite way. Computers calculate with approximations (`0.1 + 0.2 ≠ 0.3`): we compare with a tolerance. |
| **2. Probability** | A probability measures uncertainty; **Bayes' formula** updates a belief when we observe a fact (and an alert about a rare event is often a false alarm). **Distributions** (Bernoulli, binomial, Poisson, normal…) are models; the expected value and the variance summarize them. The **law of large numbers** says that the mean converges; the **central limit theorem** says how it fluctuates (as $\sigma/\sqrt n$). |
| **3. Statistics** | **Draw before you compute.** An estimator is judged on its bias and its variance. A **confidence interval** quantifies uncertainty; a **p-value** is *not* the probability that the hypothesis is true; "significant" is not "important". Testing several times calls for a **correction** (Bonferroni, Holm, Benjamini-Hochberg). The bootstrap and permutation tests work without assuming a distribution. |
| **4. Programming** | Python for everything, R for comparison. A **good data structure** (dictionary, set) beats a faster calculation. **Vectorize** with NumPy and pandas instead of looping. A chart answers **one question** and does not lie (honest axes). An automatic test is a safety net. |
| **5. SQL** | A **relational** database splits information into tables linked by keys. `WHERE` filters rows, `HAVING` filters groups. `LEFT JOIN` keeps the rows without a match, `NULL` is tested with `IS NULL`. **Window functions** compute without collapsing the rows; **CTEs** give each step a name. Normalizing avoids redundancy and inconsistencies. |
| **6. Tools** | **Git** keeps the history and lets you experiment without risk (branches). A **notebook** mixes code and text, but hides a state: *Restart & Run All* before sharing. The **command line** assembles small tools; a **virtual environment** and a `requirements.txt` make the analysis reproducible. |
| **Project (workbook)** | The full cycle: **question → data checks → description → rigorous comparison or relationship → cautious conclusion → reproducibility**. |

## Three ideas that run through the whole volume

1. **Data vary**: a figure computed on a sample is an estimate, never the truth (chapters 2 and 3).
2. **A correct calculation is not a correct conclusion**: you must check the assumptions, draw, check the data, and tell association from causation (chapters 3 to 5 and the project).
3. **What is not reproducible does not exist**: fixed seeds, versioned code, a documented environment (chapters 4 to 6).

> 📒 **Practice.** Workbook, chapter 7: the volume project (a complete study of the shop, from the question to the report) and the thirty self-assessment questions with their solutions and grid.

## And now?

Volume I has given you the **foundation**. It deliberately contains no "fashionable" model: those require precisely the basics you have just acquired. In **Volume II: Statistical Modeling**, you will learn to **model**: linear regression (the least squares line from the workbook project, extended to several variables), generalized linear models, time series (the seasonality of sales, handled properly at last), survival analysis and Bayesian statistics.

> 💡 **A piece of advice for what comes next.** Do not start Volume II blaming yourself for not remembering everything in Volume I: nobody remembers everything. Remember **where to look**. Keep this book within reach, and come back to it each time an idea (a p-value, a join, a gradient) returns in a new context. That is how, by coming back, the foundations become solid.

> ✅ **Key takeaway, quite simply.** Data science is a craft: simple mathematics, clean code, plenty of common sense, and method. You now have the moves. All that remains is to repeat them.
