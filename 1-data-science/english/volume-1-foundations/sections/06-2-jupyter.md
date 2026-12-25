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

```bash noexec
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

```bash noexec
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
