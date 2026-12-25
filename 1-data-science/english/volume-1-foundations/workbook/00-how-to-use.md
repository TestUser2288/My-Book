# How to use this workbook

> "You learn to swim in the water, not in a book."

This **workbook** is the companion to volume I, *Foundations*. The book explains and proves; here, **you practice**. For each chapter of the book, it contains:

- **applications**: small guided studies, on realistic data, with code split into steps;
- **solved exercises**, graded by difficulty;
- and, at the end of the volume, the **project** that brings everything together, followed by a **self-assessment**.

The workbook is organized like the book: chapter 3 of the workbook goes with chapter 3 of the book. The sections of the book send you here with a line like this one:

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.4.

## How to work with this workbook

1. **Read the section of the book**, then open the matching chapter of the workbook.
2. **Try first.** Take a pencil and a sheet of paper. The exercises are done by hand, like the examples in the book. Do not look at the solution before you have made a serious attempt, even an unsuccessful one: the effort of searching is what makes you learn.
3. **Compare** with the solution. If your method is different but your result is right, that is perfectly fine; if it is wrong, find *where* the reasoning went off track.
4. **Redo** the exercise a few days later. An exercise solved once is luck; solved twice, it is a skill.

### Numbering and difficulty

| Mark | Meaning |
|---|---|
| **Exercise N.k** | the k-th exercise of chapter N (statement under "Exercises", solution under "Solutions") |
| **Application N.k** | the k-th guided application of chapter N |
| ⭐ | direct application: a definition, a calculation |
| ⭐⭐ | an exercise that asks you to combine two ideas |
| ⭐⭐⭐ | an exercise to think about: a proof, a modeling question, a trap |

Each exercise names the **section of the book** it puts into practice, so that you can go back to it.

## The data and the environment

From chapter 3 on, the applications use the datasets in the `data/` folder: a table of the shop's orders (`orders.csv`, 400 rows) and a small SQL database (`shop.db`). Everything is fictional and generated with a fixed seed: you will find exactly the same numbers as in the workbook.

To run the code, install the environment described in the book's foreword (not run here, because it installs packages on *your* machine):

```bash noexec
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy pandas scipy matplotlib seaborn
```

Each chapter of the workbook **stands alone**: it loads its own data and does its own imports, so you can start with any of them. The code is split into small steps, each followed by its output.

> 💡 **Checking an answer with Python.** For calculation exercises, the computer is an excellent grader *after* you have tried by hand. For example, to check a sum of fractions:

```python
from fractions import Fraction

print(Fraction(3, 4) + Fraction(5, 6))
```
<!--output-->
```text
19/12
```

The `fractions` module computes with exact values: we get $\frac{19}{12}$, the answer to the first question of the test below.

## Starting test

Take ten minutes and a pencil, and answer **without a calculator**. The answers come right after.

### Questions

1. Compute $\dfrac{3}{4} + \dfrac{5}{6}$.
2. Expand $(x + 2)^2$.
3. Solve $2x - 7 = 11$.
4. What is the mean of the numbers 4, 8, 15, 16, 23, 42?
5. You roll two fair dice. What is the probability that the sum is 7?
6. What is the derivative of $x^2$?
7. Compute $2^3 \times 2^4$.
8. What is $\log_{10}(1000)$?
9. An item costs \$120. A 25% discount is applied. What is the new price?
10. In one sentence: what is a "variable" for in programming?

### Answers

1. $\frac{3}{4} + \frac{5}{6} = \frac{9}{12} + \frac{10}{12} = \frac{19}{12}$.
2. $(x+2)^2 = x^2 + 4x + 4$.
3. $2x = 18$, so $x = 9$.
4. $(4+8+15+16+23+42)/6 = 108/6 = 18$.
5. There are $6 \times 6 = 36$ possible results, of which 6 give 7: (1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1). Probability: $6/36 = 1/6$.
6. $2x$.
7. $2^{3+4} = 2^7 = 128$.
8. $3$, because $10^3 = 1000$.
9. $120 \times 0.75 = 90$ dollars.
10. A variable is a name for a value kept in memory (for example `price = 45.0`), which you can read again and change.

### Interpreting your score

- **8 to 10 correct answers**: you are ready. Start with chapter 1 of the book.
- **5 to 7**: read the book's "Quick refresher" first, then start.
- **Fewer than 5**: read the "Quick refresher" carefully, redoing the calculations by hand. It is not a matter of talent, only of practice.

## Quick refresher exercises

Five questions to check that the basics from the "Quick refresher" are in place. If you can answer them, you have everything you need to begin.

### Exercise 0.1 ⭐ — A tax (section R.1)

What is the final price of an \$80 item with a 19% tax?

### Exercise 0.2 ⭐ — A sum (section R.4)

What is $\sum_{i=1}^{4} i^2$?

### Exercise 0.3 ⭐ — A slope (section R.3)

What is the slope of $y = -3x + 10$?

### Exercise 0.4 ⭐ — A logarithm (section R.5)

Simplify $\ln(e^2 \times e^3)$.

### Exercise 0.5 ⭐ — Power and root (section R.2)

What is $\sqrt{81} + 2^{-1}$?

### Solutions to the quick refresher exercises

- **Solution 0.1.** $80 \times 1.19 = 95.2$, or \$95.20.
- **Solution 0.2.** $1 + 4 + 9 + 16 = 30$.
- **Solution 0.3.** $-3$: the line goes down by 3 when $x$ increases by 1.
- **Solution 0.4.** $\ln(e^2 \times e^3) = \ln(e^5) = 5$.
- **Solution 0.5.** $\sqrt{81} = 9$ and $2^{-1} = \frac12$, so $9 + 0.5 = 9.5$.
