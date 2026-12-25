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

```bash noexec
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
