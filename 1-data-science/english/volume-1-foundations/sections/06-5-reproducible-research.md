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

```python hide
means = [mean(np.random.default_rng(s)) for s in range(1, 9)]
print([round(float(m), 1) for m in means], round(min(means), 1), round(max(means), 1), round(amounts.mean(), 2))
```
<!--output-->
```text
[54.1, 60.5, 45.2, 63.4, 71.8, 73.3, 59.5, 43.3] 43.3 73.3 60.25
```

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

```bash hide
printf 'reports/sales-report.html: reports/sales-report.md\n\tpandoc --standalone reports/sales-report.md -o $@\n\nreports/sales-report.md: data/orders.csv src/make_report.py\n\tpython src/make_report.py data/orders.csv > $@\n' > Makefile
rm -f reports/sales-report.md reports/sales-report.html
```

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

```bash noexec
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

```bash hide
sed -i '2s/448.0/44.8/' data/orders.csv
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
