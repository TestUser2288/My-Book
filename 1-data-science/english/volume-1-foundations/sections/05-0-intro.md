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
