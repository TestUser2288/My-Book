## 4.4 Analysis notebooks

So far, we have written pieces of programs. Now we need to **put them somewhere**, with their explanation and their results, so that a colleague (or you in six months) can reread them, run them again, and get the same number. The most widespread tool for this is the **notebook**. This section explains how it works, its main pitfall, and the habits that make a notebook reliable.

### 4.4.1 What is a notebook?

A **notebook** is a document made of a series of **cells**. A **text** cell (in Markdown) holds an explanation, a heading, a conclusion. A **code** cell holds a few lines of a program; when you run it, its **result** (a number, a table, a chart) appears just below and is kept in the document. Together, the cells tell a story: question, method, result, comment. The **Jupyter** notebook is the standard format for Python (it can also run R); **R Markdown** and **Quarto** are the equivalents on the R side, with text documents that are "knitted" into a report (we will see them in 4.4.4).

Behind a Jupyter notebook there is a **kernel**: a Python program that stays on and **keeps the variables in memory** from one cell to the next. This is what makes the tool so pleasant for exploring (you load the data once and query them ten times); it is also the source of its main pitfall.

### 4.4.2 The hidden state pitfall

The kernel remembers what you ran, **in the order in which you ran it**, not in the order in which the cells are written. Nothing stops you from running cell 5, then cell 2, then editing cell 3 without running it again. In the end, the screen shows results that no longer match the code on display: this is called **hidden state**. The notebook seems to work, but a colleague who runs it from top to bottom gets another result, or an error.

To show this without exaggerating, let us build notebooks **with a program** and really run them in a fresh kernel, with the libraries `nbformat` (which builds the file) and `nbclient` (which runs it). A helper function does this work; it takes a list of cells and returns the executed notebook.

```python
cells = [
    ("md", "# Revenue 2025"),
    ("code", "import pandas as pd\nl = pd.read_csv('data/order_lines.csv')\no = pd.read_csv('data/orders.csv', parse_dates=['order_date'])"),
    ("code", "s = l.merge(o, on='order_id')\nrevenue = s.loc[s['order_date'].dt.year == 2025, 'amount'].sum()"),
    ("code", "print(round(revenue, 2))"),
]
nb, error = T.run_notebook(cells, os.getcwd())
print(T.text_outputs(nb)[-1], error)
```
<!--output-->
```text
1324763.72 None
```

Run **from top to bottom** in a fresh kernel, the notebook gives the 2025 revenue we computed at the start of the chapter, to the cent: this is the basic reproducibility test. Now let us see what the order of execution does. Three cells: A sets a 10% discount, B computes the price after discount, C changes the discount to 20%.

```python
A, B, C = ("code", "discount = 0.10"), ("code", "print(round(100 * (1 - discount), 2))"), ("code", "discount = 0.20")
nb1, _ = T.run_notebook([A, B, C], os.getcwd())
nb2, _ = T.run_notebook([A, C, B], os.getcwd())
print("order A, B, C:", T.text_outputs(nb1)[1], "| order A, C, B:", T.text_outputs(nb2)[2])
```
<!--output-->
```text
order A, B, C: 90.0 | order A, C, B: 80.0
```

Same code, two orders of execution, two results: 90 and 80. If you ran C before B without thinking about it, the screen shows 80, while the document, read again from top to bottom, gives 90. Another common scenario is the **vanished variable**: you delete the cell that defined it, but the kernel keeps it in memory, and everything keeps working… until the day someone else opens the file.

```python
nb3, error = T.run_notebook([("code", "print(tax_rate)"), ("code", "tax_rate = 0.2")], os.getcwd())
print(error)
```
<!--output-->
```text
NameError: name 'tax_rate' is not defined
```

> ⚠️ **Pitfall: a notebook is reproducible only if it runs from top to bottom, in a fresh kernel.** This is the only test that counts. Before you share or use a notebook, always choose **"Restart Kernel and Run All Cells"** (its name in JupyterLab). If an error appears, or if a number changes, some hidden state was concealing a defect from you.

### 4.4.3 The habits of a reliable notebook

A few simple rules prevent most of the trouble. They apply to scripts too, but a notebook is more flexible, so you have to impose them on yourself.

| Do | Avoid |
|---|---|
| **One question per notebook**, stated at the top, with the conclusion written in plain words | A catch-all notebook where three years of explorations have piled up |
| Data as **input** (a relative path, `data/sales.csv`) and results as **output** (a file that is written) | An absolute path that exists only on your computer (`C:\Users\...`) |
| **Import** all the libraries and read all the data **at the top** | An `import` hidden in the middle, which crashes for anyone who does not have the library |
| Fix the random **seeds** and note the library **versions** | A result that changes with every run, and nobody knows why |
| Move **reusable** functions to a `.py` file that the notebook imports | Copying and pasting the same function into ten notebooks |
| **No secrets** in a notebook (password, access key): use environment variables | A password typed in a cell, then shared by email |
| **Clear the outputs** before sharing if they contain sensitive data | Sending a notebook whose outputs show customers' names |

One last practical point: under the hood, a notebook is a JSON file, a mixture of code and results. Two versions of the same notebook are **hard to compare** with a version control tool such as Git. A good practice is to archive only the version with its outputs cleared, or to use a tool that keeps the notebook in sync with a text script (for example Jupytext, not installed here: check what your environment offers).

### 4.4.4 R Markdown and Quarto: writing the report like a program

On the R side, the tradition is different: you write a **text document** (Markdown) in which you insert pieces of R code, and a program (`knitr`, or Quarto, which generalizes it) **runs** the document and produces the final report: the code is executed, and its results are included. Launched with RStudio's *Knit* button or with the command `quarto render`, the document is run from top to bottom in a fresh session: the hidden state pitfall disappears. Here is what such a document looks like (the text between braces, `{r}`, opens a block of R code):

    ---
    title: "Sales 2025"
    ---
    Revenue in 2025 was $`r sprintf("%.2f", revenue)`.

    ```{r}
    sales |> filter(year(order_date) == 2025) |> count(channel)
    ```

(A first block, left out here, reads the data and computes `revenue`; `sprintf` keeps R from writing this large number in scientific notation.) We can have `knitr` produce such a report. The next block builds the document in a temporary folder, has it "knitted", and shows us the resulting text.

```r hide
options(knitr.table.format = "markdown")
folder <- tempfile("report"); dir.create(folder)
rmd <- file.path(folder, "report.Rmd")
writeLines(c("---", "title: Sales 2025", "---", "",
             "Revenue in 2025 was $`r sprintf('%.2f', revenue)`.", "",
             "```{r}", "sales_r |> filter(year(order_date) == 2025) |> count(channel)", "```"), rmd)
knitr::opts_knit$set(root.dir = getwd())
output <- knitr::knit(rmd, output = file.path(folder, "report.md"), quiet = TRUE, envir = globalenv())
text <- readLines(output)
```

```r hide-code
cat(text[grepl("^(Revenue|##)", text)], sep = "\n")
```
<!--output-->
```text
Revenue in 2025 was $1324763.72.
## # A tibble: 3 × 2
##   channel     n
##   <chr>   <int>
## 1 Shop    12611
## 2 Social   3288
## 3 Website 13928
```

The text has become a report (we show only the useful lines: the formatting of the code and tables has been removed): the opening sentence contains the **computed** revenue, \$1,324,763.72, and the table of 2025 order **lines** by channel is the one the code produces (12,611 lines in the shop, 3,288 on social media, 13,928 on the website; `count` counts the rows of the table, and an order has several). If the data change, just run it again: the report updates itself, without copying a single number. This is the most complete form of **reproducibility**: the report **is** the program. **Quarto** (`quarto render report.qmd`) offers the same principle for Python, R, and other languages, with HTML, PDF, or Word output; it is not installed on the machine that produced this book, so the command is not run here.

```bash noexec
quarto render report.qmd --to html      # not run here: Quarto is not installed
```

### 4.4.5 When should you leave the notebook?

The notebook is the right tool to **explore** an analysis and to **tell its story**. It is not as good for **automating**: a task that must run every Monday with nobody in front of the screen is better written as a **script** (a `.py` or `.R` file) called by a scheduler, as in 4.3.6. The classic approach: explore in a notebook, **extract** the stable parts into functions (a code file), then keep the notebook for the narrative. This separation avoids both traps: the unreadable script and the fragile notebook.

> ✅ **Key takeaways.** A notebook mixes text, code, and results; its kernel keeps the variables **in the order of execution**, not in the order of writing: this is **hidden state**. The only reliability test is **"restart and run all"**. A good notebook answers **one** question, reads its input data through a relative path, contains no secrets, and moves its reusable functions out. On the R side, R Markdown and Quarto run the document **from top to bottom** and make the report the program itself.

> 📒 **Practice.** Workbook, chapter 4: application 4.8, exercise 4.11.
