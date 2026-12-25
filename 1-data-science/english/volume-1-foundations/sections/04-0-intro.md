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
