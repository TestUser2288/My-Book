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

```bash noexec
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
