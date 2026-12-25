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
