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
