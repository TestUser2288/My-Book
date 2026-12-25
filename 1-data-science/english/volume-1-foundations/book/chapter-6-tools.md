<!-- MAINTENANCE NOTE: the files sections/06-*.md are filled in ONE SINGLE call to fill.py (shared bash sessions, in order 06-0 → 06-6), with:
     DATA=<absolute path of the data/ folder>  PATH=<venv with pandas, nbformat, nbclient, nbconvert, ipykernel first>  NO_COLOR=1
     The workbook (workbook/06-exercises.md) is filled separately, with the same variables; it stands on its own.
     System tools required: git, pandoc, xelatex (+polyglossia), make, R (+rmarkdown, knitr), sha256sum. Network required for 6.3.6 and for the workbook (pip install tabulate).
     The `hide` blocks prepare the state of the bash session (folders, files) without appearing in the book. -->

# Chapter 6: Working Tools

> "You recognize good craftspeople not only by their hands, but by **the order of their workshop**."

You now know how to compute (chapters 1 to 3), to program (chapter 4) and to query a database (chapter 5). One question remains, which nobody dares to ask in class but which shapes a data scientist's daily life: **how do you avoid getting lost in your own work?**

Here is a scene everyone has lived through at least once. The owner opens the folder that holds her sales analysis:

```text
analysis.py
analysis_v2.py
analysis_v2_fixed.py
analysis_FINAL.py
analysis_FINAL_real.py
analysis_FINAL_real_do_not_touch.py
march_report.docx
march_report (copy).docx
```

Which version produced the chart sent to the bank last week? Impossible to say. What happened when she "just changed one little thing" on Tuesday evening and all the numbers started to move? A mystery. And if a colleague wants to help, how do they merge their two versions without overwriting each other's work?

This chapter gives you **four tools** that answer these questions, and that are used by data teams all over the world.

## The path through this chapter

- **6.1 Git and version control**: a time machine for your files. You learn to photograph your work (*commit*), to compare, to undo, to work with others (*branches*, *merges*, *conflicts*) and to share (*remote repositories*).
- **6.2 Jupyter notebooks**: the interactive lab notebook where code, results and explanations live side by side. You also learn to **be wary of it**: a badly used notebook produces results that nobody can reproduce.
- **6.3 Command line and environments**: talking directly to the computer with text, chaining small tools, and isolating each project's libraries in a **virtual environment**.
- ➕ **Going further**: shell scripts and the basics of Docker (6.4); reproducible research, from Pandoc to Quarto by way of LaTeX and Make (6.5).
- **Chapter summary.** The guided applications and solved exercises of this chapter are in the **workbook** (chapter 6); each section points to them.

> 🧭 **The common thread: reproducibility.** A result is only worth something if **someone else (or you, six months from now) can produce it again**. Each tool in this chapter attacks a different cause of non-reproducibility: Git ("which version of the code?"), well-kept notebooks ("in what order were the cells run?"), environments ("with which versions of the libraries?"), random seeds and `Makefile`s ("with which data and which steps?"). The technical term is *computational reproducibility*.

> 🧭 **How to read this chapter.** Unlike in the previous chapters, the examples are typed in a **terminal** (also called a *console* or *shell*), not in Python. On Linux and macOS, open the "Terminal" application. On Windows, install **Git for Windows** (it comes with *Git Bash*, a terminal compatible with all our examples) or, better, **WSL** (the Windows Subsystem for Linux). The lines to type are those in the code blocks; the gray blocks that follow show what the computer answers. The book keeps only the essentials: the full sessions, step by step, are in the workbook.

## The owner's workshop

To keep the examples concrete, we set up a small **workshop**: a working folder into which we copy the book's data file.

> 📦 **About `$DATA`.** The file `orders.csv` comes with the book, in the `data/` folder. In the examples that follow, the variable `$DATA` stands for the **path of that folder** on the machine that runs the code. On your computer, replace `"$DATA"` with the place where you put the file (for example `~/book/data`). The `~` character is shorthand for your home folder; we explain it in 6.3.

```bash
mkdir -p ~/workshop/shop
cd ~/workshop/shop
cp "$DATA/orders.csv" .
ls
```
<!--output-->
```text
orders.csv
```

Each line you type is a **command**: a name (`mkdir`, `cd`, `cp`, `ls`) followed by **arguments**. Here: create a folder (`mkdir`, for *make directory*; the `-p` option also creates the folders in between), move into it (`cd`, *change directory*), copy the file there (`cp`, *copy*; the dot `.` means "the folder I am in"), then list the contents (`ls`, *list*).

> ⚠️ **Honesty about what was run.** All the examples in this chapter that can run without a network or special software were **really run** in a throwaway workshop, and the output shown is the real one. The few exceptions (Docker, Quarto, online services such as GitHub) are clearly marked "**not run**": there we show only the command, never an invented output.


## 6.1 Git and version control

> 💡 **Intuition.** Imagine that you could, at any moment, take a **complete photograph** of your working folder, give it a title ("add the calculation by sales channel"), and file it in an album. Later, you can leaf through the album, compare two photos, go back to the one from a month ago, or even open **two parallel albums** to test a crazy idea without touching the version that works. **Git** is exactly that album, with three gifts on top: it is free, it works offline, and it lets several people work on the same folder without stepping on each other's toes.

This section presents the essential ideas and commands, with short examples. The full sessions, step by step, are in the workbook (applications 6.1 to 6.3).

### 6.1.1 Why not simply "analysis_FINAL_real.py"?

Copying your files with a suffix (`_v2`, `_FINAL`) feels natural, but the drawbacks soon appear:

| Problem | With copies of files | With Git |
|---|---|---|
| "What changed between yesterday and today?" | Open two files and compare by eye | `git diff` lists every modified line |
| "Why did I change that?" | Nobody remembers | Every version carries a dated and signed **message** |
| "I want to go back to the March version" | If it still exists and its name is clear | One command |
| "I want to test an idea without risk" | Duplicate the whole folder | A **branch**, in one second |
| "A colleague and I changed the same file" | One of you overwrites the other, or you copy by hand | Git **merges** and flags only the real conflicts |
| "Which code produced this chart?" | No idea | You find the exact version |

Git was created in 2005 by Linus Torvalds to develop the Linux kernel; today it is the de facto standard, well beyond programming: you will use it for code, notebooks, reports in text form, configuration files.

> 🧭 **Git and GitHub are not the same thing.** *Git* is the software that runs **on your machine** and keeps the history. *GitHub*, *GitLab* and *Bitbucket* are **websites** that host copies of Git repositories so they can be shared. You can use Git for years without ever touching GitHub.

### 6.1.2 First settings

Every recorded version is **signed**: you have to tell Git who you are, once and for all.

```bash
git config --global user.name "The owner"
git config --global user.email "owner@shop.example"
git config --global init.defaultBranch main
git config --global --list
```
<!--output-->
```text
user.name=The owner
user.email=owner@shop.example
init.defaultbranch=main
```

The settings are stored in the `.gitconfig` file of your home folder. The default branch will be called `main` (the old name was `master`).


> 💡 **A reproducibility trick (not to be copied at home).** Each Git version is identified by a hash that depends, among other things, **on the date**. So that the book always shows the same hashes, we artificially fixed the date of every version in this section. On your computer, Git will use the clock and your hashes will differ from ours: no reasoning depends on their value.

### 6.1.3 The first repository: init, add, commit

A **repository** (or *repo*) is a folder that Git watches over. You initialize it with `git init`. Let us write the owner's very first analysis script, which computes the average order amount, then ask Git what it thinks.

```bash
cd ~/workshop/shop
git init -q
cat > analysis.py <<'END'
import pandas as pd
df = pd.read_csv("orders.csv")
print("Average amount:", round(df["amount"].mean(), 2), "$")
END
git status --short
```
<!--output-->
```text
?? analysis.py
?? orders.csv
```

The double question mark `??` means **untracked**: Git has noticed the two files but is not watching them yet. To understand what comes next, you need to know Git's **three areas**:

```text
 working folder            staging area              repository (history)
  (your files)       ──►   (the "index")       ──►   (the filed photos)
                  git add                     git commit
```

- The **working folder** contains your files, as you edit them.
- The **staging area** (or *index*) is the table on which you **prepare the next photo**: you put there only what you want to see in it.
- The **repository** contains the photos taken, forever (the *commits*).

Why this area in between? Because you have often changed three files for three different reasons: this way you can make **three separate, clean commits** rather than one jumble.

```bash
git add analysis.py orders.csv
git commit -q -m "First script and data (400 orders)"
git log --oneline
```
<!--output-->
```text
53e66bd First script and data (400 orders)
```

`git log --oneline` shows one line per version: the short hash, then the message.

> ⚠️ **Write good messages.** A commit message answers the question "**what does** this change do, and why?", in words you will understand six months from now. "update" or "changes" are useless; "Add average amount by sales channel" is excellent. A common convention: a short first line (about fifty characters).

> 📒 **Practice.** Workbook, chapter 6: application 6.1, exercise 6.3.

### 6.1.4 What a commit really contains

> 📐 **Rigor: Git's object model.** A *commit* is not a list of differences: it is a **complete photograph** of the folder, together with metadata and a **pointer to the previous commit** (its *parent*). Each object is stored under a name that is the **hash of its content** (computed by SHA-1, a hash function that turns any content into a number of 40 hexadecimal digits). There are three main kinds of objects:
>
> - a **blob**: the content of a file, without its name;
> - a **tree**: the list of the files in a folder, with the name and the blob hash of each one;
> - a **commit**: the hash of a tree, the hash of the parent or parents, the author, the date, the message.
>
> A crucial consequence: if you change **a single character** in a file, the hash of the blob changes, so the hash of the tree changes, so the hash of the commit changes, and so do those of all its descendants. A Git history therefore cannot be altered on the quiet: that is what makes it trustworthy. Another consequence: two files with identical content share the same blob, and Git stores it only once.

You can check this by hand. The hash of a blob is simply the SHA-1 of the string `blob`, followed by the size of the content, a null character, then the content. Let us compute it with Git, then without Git, using the `sha1sum` tool:

```bash
echo "hello" > hello.txt
git hash-object hello.txt
printf 'blob 6\0hello\n' | sha1sum
```
<!--output-->
```text
ce013625030ba8dba906f756967f9e9ca394464a
ce013625030ba8dba906f756967f9e9ca394464a  -
```

The two hashes are **identical**: Git does nothing magical, it hashes the content (6 bytes: the 5 letters of "hello" plus the line break). Let us look at the last commit "from the inside":

```bash
git cat-file -p HEAD
```
<!--output-->
```text
tree 3d5bb21a1045dbb53989b86107c8dcae850f1164
author The owner <owner@shop.example> 1772442000 +0100
committer The owner <owner@shop.example> 1772442000 +0100

First script and data (400 orders)
```

We can read the hash of the tree (`tree`), the author, the date (in seconds) and the message. This first commit has no `parent` line; the following ones will have one. The word `HEAD` means "the commit I am on right now"; `HEAD~1` is its parent.


### 6.1.5 Modify, compare, record: the working cycle

Daily life with Git is a loop of four gestures: **modify** files, **look at** what changed (`git status`, `git diff`), **choose** what goes into the next photo (`git add`), **record** (`git commit`). The owner now wants the average amount **by sales channel**.

```bash
echo 'print(df.groupby("channel")["amount"].mean().round(2))' >> analysis.py
git diff
git commit -q -am "Add average amount by channel"
git log --oneline
```
<!--output-->
```text
diff --git a/analysis.py b/analysis.py
index e40d1b6..b68ce07 100644
--- a/analysis.py
+++ b/analysis.py
@@ -1,3 +1,4 @@
 import pandas as pd
 df = pd.read_csv("orders.csv")
 print("Average amount:", round(df["amount"].mean(), 2), "$")
+print(df.groupby("channel")["amount"].mean().round(2))
7ef4738 Add average amount by channel
53e66bd First script and data (400 orders)
```

`git diff` shows the differences between the working folder and the last photo: the lines starting with `+` are added, those starting with `-` would be deleted, and the `@@ … @@` block locates the change in the file. The `-a` option of `git commit` automatically adds the **already tracked** files that have changed.

> 💡 **Three useful variants of `git diff`.** `git diff` compares the working folder with the staging area ("what I have not prepared yet"); `git diff --staged` compares the staging area with the last commit ("what will go into the next commit"); `git diff HEAD~1 HEAD` compares two commits. To reread the history with the detail of the files touched: `git log --stat`.

### 6.1.6 Undoing a mistake

This is Git's greatest quality: **almost everything can be recovered**, provided you choose the right command.

| Situation | Command | Effect |
|---|---|---|
| "I broke a file, I want the version from the last commit." | `git restore file` | the file goes back to its state at the last commit |
| "I recorded a mistake in a commit." | `git revert <commit>` | a **new** commit does the opposite; the history stays intact |
| "I want to see the folder as it was at some past date." | `git switch --detach <commit>` | you look at the past without destroying anything; `git switch main` to come back |

Here are the first two in action: the owner empties her script by mistake and gets it back, then commits a debug line that she cancels cleanly.

```bash
> analysis.py                  # oops: the file is emptied
git restore analysis.py        # we get the last commit back
wc -l analysis.py
echo 'print("TODO")' >> analysis.py
git commit -q -am "Forgotten debug line"
git revert --no-edit HEAD
```
<!--output-->
```text
4 analysis.py
[main 71c48ed] Revert "Forgotten debug line"
 Date: Mon Mar 2 10:00:00 2026 +0100
 1 file changed, 1 deletion(-)
```

The file has its 4 lines back; the history now contains the mistake *and* its cancellation, and the script is clean again.

> ⚠️ **`git restore` is irreversible for changes that were not recorded.** What Git has never photographed, it cannot find again. Hence the golden rule: **make small, frequent commits**. And beware of `git reset --hard`, `git clean -fd` and `git push --force`, which destroy work without asking for confirmation; when in doubt, first create a rescue branch (`git branch backup`).

### 6.1.7 What not to track: `.gitignore`

Some files have no place in the history: Python's temporary files (`__pycache__/`), the virtual environment (`.venv/`, section 6.3), passwords, bulky or confidential data. You declare them in a text file named `.gitignore`.


```bash
cat > .gitignore <<'END'
.venv/
__pycache__/
*.env
END
git status --short
git check-ignore -v secrets.env
```
<!--output-->
```text
?? .gitignore
.gitignore:3:*.env	secrets.env
```

Git now sees only `.gitignore` itself (which we **do want** to track, so that the whole team ignores the same things). `git check-ignore -v` explains why a file is ignored: it quotes the rule and the line responsible.

> ⚠️ **A committed secret is a lost secret.** If you record a password or an access key by mistake, removing it in a later commit is not enough: it stays readable in the history. Consider it compromised and **change it**. Prevent the mistake by putting `.gitignore` in place **before** you create the secret file.


### 6.1.8 Branches: testing an idea without risk

A **branch** is a parallel line of work. Technically, it is trivial: a simple **pointer** (a label) to a commit, which moves forward with each new commit. Creating a branch copies nothing: it takes a millisecond, whatever the size of the repository.

#### An experiment on a branch, then the merge

The owner wonders from what amount she should offer free shipping. She opens a branch dedicated to this experiment, rather than changing the main script; once satisfied, she **merges** it into `main`. Since `main` has not moved in the meantime, Git has nothing to reconcile: it simply **moves the pointer forward** (*fast-forward*).

```bash
git switch -c free-shipping
printf 'THRESHOLD = 80\nprint("share >= THRESHOLD:", (df["amount"] >= THRESHOLD).mean())\n' >> analysis.py
git commit -q -am 'Free shipping threshold at $80'
git switch main
git merge free-shipping
```
<!--output-->
```text
Switched to a new branch 'free-shipping'
Switched to branch 'main'
Updating fd98673..1484242
Fast-forward
 analysis.py | 2 ++
 1 file changed, 2 insertions(+)
```

(The message is in **single** quotes because it contains a `$`: inside double quotes, the terminal would take `$8` for a variable and replace it.)

As long as you are on `main`, before the merge, the threshold lines **do not exist** in the file: they live only on the branch, and nothing is lost. After the merge, `main` contains them.

#### When both have moved: automatic merge, then conflict

The interesting case comes when **two people** change the repository in parallel. A colleague, Sam, tests a threshold of \$60 on a separate branch; the owner, on `main`, adds an average satisfaction. The two histories diverge, in a "Y", then join again in a **merge commit** with two parents:

```text
        Sam's branch: threshold at $60
       ●───────────────────────╮
      ╱                         ╲
 ●───●   (starting point)        ●   merge commit
      ╲                         ╱
       ●───────────────────────╯
        main: average satisfaction
```


```bash
git merge --no-edit threshold-sam
```
<!--output-->
```text
Auto-merging analysis.py
Merge made by the 'ort' strategy.
 analysis.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Git succeeded **automatically**: the two changes concerned different parts of the file. A **conflict** arises when both branches change **the same line** in different ways: Git does not know which one to choose and asks you to decide. It is not a disaster, it is the normal way of working with others. Let us provoke one: the owner wants a threshold of \$70, Sam wants \$65.


```bash
git merge --no-edit threshold-owner
grep -n -A4 '<<<<<<<' analysis.py
```
<!--output-->
```text
Auto-merging analysis.py
CONFLICT (content): Merge conflict in analysis.py
Automatic merge failed; fix conflicts and then commit the result.
5:<<<<<<< HEAD
6-THRESHOLD = 65
7-=======
8-THRESHOLD = 70
9->>>>>>> threshold-owner
```

Git stops (`CONFLICT (content)`) and writes three **markers** in the file, around the disputed line: `<<<<<<< HEAD` (start of the version on the branch you are on), `=======` (separator) and `>>>>>>> threshold-owner` (end of the version being merged). Resolving the conflict means **editing the file by hand** to keep only what you want (here, after discussion, \$70), deleting the markers, then declaring the conflict settled with `git add` and finishing with a commit. Before you validate, **always run the code again**: a merge can succeed without conflict and still produce a program that no longer works.


```bash
# (after editing analysis.py: we keep THRESHOLD = 70 and delete the markers)
git add analysis.py
git commit -q --no-edit
git log --oneline --graph | head -n 5
```
<!--output-->
```text
*   53e522c Merge branch 'threshold-owner'
|\  
| * dc7c6c0 Threshold at $70
* | 3e5719c Threshold at $65
|/  
```

> 💡 **Fewer conflicts.** They are all the rarer when branches live a short time, when you often bring `main` into your branch, when you avoid reformatting a whole file while others are working on it, and when you share out the files. A conflict is above all a sign that some **communication** needs catching up.

> 📒 **Practice.** Workbook, chapter 6: application 6.2, exercise 6.5.

### 6.1.9 Labeling a version: tags

When a version has a special meaning ("the report delivered to the bank"), you give it a **tag**, a label that no longer moves, unlike a branch.

```bash
git tag -a v1.0-bank-report -m "Version delivered to the bank"
git tag
```
<!--output-->
```text
v1.0-bank-report
```

This is the answer to the question that opened the chapter: "which code produced the chart sent to the bank?" You only have to note the *tag* in the report.

### 6.1.10 Remote repositories: sharing and backing up

So far everything has happened on a single machine. To collaborate, or simply to **back up your work**, you use a **remote repository** (*remote*): another Git repository, hosted on a server or on a site such as GitHub. Four commands are enough to grasp the essentials:

| Command | Effect |
|---|---|
| `git clone <address>` | full copy of a remote repository (history included) on your machine |
| `git push` | sends your new commits to the remote repository |
| `git fetch` | retrieves the new commits from the remote **without** touching your files |
| `git pull` | `fetch`, then merge into your current branch |

There is nothing mysterious about a remote repository: it is a Git repository like any other, often a *bare* one (without a working folder). So you can **simulate it without the Internet**, with a second folder on the machine: that is what application 6.3 of the workbook does. With a real service, the commands look like this (*not run here: it takes an account and a connection*):

```bash
git remote add origin git@github.com:name/repo.git   # declare the address of the remote repository
git push -u origin main                              # send your work
git pull                                             # retrieve the others' work
```

The standard team workflow is: (1) create a **branch** for each task; (2) push it to the site; (3) open a **pull request**: a page where colleagues review the changes, comment on them, then accept the merge into `main`; (4) delete the branch. A *fork* is a personal copy of a repository that does not belong to you, used to propose changes to it.

> 📒 **Practice.** Workbook, chapter 6: application 6.3.

### 6.1.11 Good practice for data science

1. **One commit = one idea.** Fixing a bug and adding an analysis are two commits.
2. **Do not version large data files or secrets.** For bulky datasets, store them elsewhere and version a small file describing where they come from, or use a dedicated tool (*Git LFS*, *DVC*).
3. **Version the code that produces the results, not the results.** A chart can be regenerated; a script cannot be reconstructed.
4. **Commit often, push regularly.** A hard drive can die; a remote repository is a backup.
5. **Add a `README` file**: what the project is for, how to run it (6.3 and 6.5).
6. **Put tags** on the versions you deliver.

A mini cheat sheet of the section's commands:

| I want to… | Command |
|---|---|
| start a repository | `git init` |
| see the state of the folder | `git status` |
| prepare / record | `git add file` then `git commit -m "message"` |
| see what changed | `git diff`, `git diff --staged` |
| read the history | `git log --oneline --graph` |
| throw away my changes to a file | `git restore file` |
| cancel a commit cleanly | `git revert <commit>` |
| create / switch branch | `git switch -c name`, `git switch name` |
| merge | `git merge name` |
| put a label | `git tag -a name -m "message"` |
| copy / send / retrieve | `git clone`, `git push`, `git pull` |

> ✅ **Key takeaways**
> - Git keeps an **album of complete photographs** of your folder; each photo (*commit*) carries a message, an author, a date and a pointer to its parent.
> - Three areas: working folder → `git add` → staging area → `git commit` → repository.
> - Almost everything can be recovered (`restore`, `revert`, `switch --detach`) **if you recorded it**. Make small, frequent commits.
> - A **branch** is a pointer: creating one costs nothing; you test an idea on it before **merging**.
> - A **conflict** only appears when two changes touch the same line; you edit, `add`, `commit`, and **run the code again**.
> - `.gitignore` for temporary files and secrets; committed secrets are lost secrets.
> - A **remote repository** (GitHub…) is an ordinary Git repository used for sharing and backing up.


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

```bash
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

```bash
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

```bash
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


## 6.4 ➕ Going further: shell scripts, advanced environments and Docker

> 🧭 **Optional section.** It extends section 6.3 for those who want to **automate** their analyses (shell scripts), **isolate** their projects more finely, and discover **Docker**, the tool that packages a project with its whole system. You can go straight to 6.5 without losing the thread.

### 6.4.1 Writing a shell script

When you find yourself typing the same sequence of commands for the third time, you put it in a **shell script**: a text file containing commands, run in one go. Our first script shows, for a file of orders, the number of orders by channel. It introduces the basic ingredients: **arguments** (`$1` is the first argument, `$#` is how many there are), **variables**, a **test** (`if`), a **loop** (`for`) and **command substitution** (`$( … )` inserts the result of one command into another).

```bash
mkdir -p scripts
cat > scripts/report.sh <<'END'
#!/usr/bin/env bash
set -euo pipefail
[ "$#" -eq 1 ] || { echo "usage: $0 file.csv" >&2; exit 2; }
total=$(( $(wc -l < "$1") - 1 ))
echo "== $total orders in $1 =="
for channel in Shop Social Website; do
    echo "  $channel: $(grep -c "^$channel," "$1")"
done
END
bash scripts/report.sh data/orders.csv
```
<!--output-->
```text
== 400 orders in data/orders.csv ==
  Shop: 114
  Social: 138
  Website: 148
```

Let us go through this file:

- The first line, `#!/usr/bin/env bash`, is called the **shebang**: it says which program to run the file with. The lines that start with `#` are **comments**.
- `set -euo pipefail` is a **seat belt** that you put at the top of any serious script: `-e` stops the script at the first command that fails, `-u` refuses to use a variable that was never defined (often a typo), `-o pipefail` makes a pipeline fail if any of its commands fails (and not only the last one).
- The line `[ "$#" -eq 1 ] || { … }` checks that we received exactly one argument; otherwise it prints a usage message **on standard error** (`>&2`) and exits with code 2.
- `total=$(( $(wc -l < "$1") - 1 ))` computes the number of lines minus the header (the double parentheses `$(( … ))` do integer arithmetic).
- The `for` loop goes through each channel; `grep -c "^$channel,"` counts the lines **starting** with the channel's name followed by a comma.

A script can also be made directly executable. Run `chmod +x scripts/report.sh` once; from then on, `./scripts/report.sh` is enough to start it. It can also apply a process to **each file** in a group with a loop (the wildcard `*` stands for all the files matching a pattern, such as `data/*.csv`), or be chained with other scripts in a small **pipeline**.

### 6.4.2 Chaining steps: failing loudly

A real analysis project is a **chain of steps**: check the data, compute, produce the report. The crucial point is what happens when a step fails. With `set -e`, the script **stops dead** at the first failing step and returns an error code: you know immediately that something is wrong. Without this seat belt, it carries on as if nothing had happened, announces "done" and returns code 0 (success!) even though **nothing was computed**: the worst possible scenario, because nobody suspects that the report is empty or partial. Hence the rule: **a script that fails must fail loudly**. Application 6.8 of the workbook puts the two behaviors side by side.

> ⚠️ **The limits of the shell.** The shell is perfect for **chaining programs** and handling files and folders. But as soon as you need calculations, data structures or nontrivial logic, switch to Python: 300 lines of it will be more readable and more testable than 300 lines of shell. A practical rule: if the script goes beyond about fifty lines or needs arrays, it is a Python script.

### 6.4.3 Running a script unattended: `cron`

On Linux and macOS, the **cron** program runs commands at set times. You configure it by adding lines to the **cron table** (`crontab -e`). A line has five time fields (minute, hour, day of the month, month, day of the week) followed by the command. For example, to run our script every day at 7 a.m.:

```bash
# minute hour day month weekday   command
0 7 * * *  cd ~/workshop/sales-study && bash scripts/report.sh data/orders.csv
```

(*Not run: the cron table belongs to the machine's user, and the result would only be visible at 7 a.m.*) The `*` means "all values". On Windows, the equivalent is the *Task Scheduler*. In the cloud, people use richer orchestration services (such as Airflow), which you will meet in the later volumes of the series.

### 6.4.4 Isolating more finely: several versions of the same library

In 6.3.6, we said that separate projects may need **different versions** of the same library: two virtual environments coexist without getting in each other's way, each with **its own** version, requested with `==` in the installation command (application 6.9 of the workbook demonstrates it). In a `requirements.txt` file, the **version numbers** can be written more or less strictly:

| Written as | Meaning |
|---|---|
| `pandas==3.0.0` | exactly this version (maximum reproducibility) |
| `pandas>=3.0,<4` | any 3.x version, from 3.0 onwards |
| `pandas` | any version (not recommended: the result changes over time) |

The good practice to remember: **`==` to reproduce a result** (a report delivered to a client, an article), a **range** for a library under development that must stay compatible with others. Two alternative tools you will come across (*not run here: not installed*):

```bash
conda create --name sales-study python=3.13 pandas   # conda also installs Python itself
uv venv && uv pip install -r requirements.txt        # uv: a very fast installer, compatible with pip
```

### 6.4.5 Docker: packaging the project with its system

A virtual environment isolates the **Python libraries**. But your analysis may depend on something else: a precise version of Python, a system library, a tool such as R, a configuration. "It works on my machine!" is still possible. **Docker** solves this problem by packaging the project with **its whole base operating system**, in a kind of mini virtual computer called a **container**.

> 💡 **An analogy.** A virtual environment is a **personal shelf** in a shared kitchen: your ingredients are yours, but the kitchen (the system) belongs to everyone. Docker is a **meal delivered in a sealed box**: the box contains the food, the cutlery and even the table. Wherever you open the box, the meal is identical.

Three words to remember:

- An **image** is the frozen **template**: the base system, Python, your libraries, your code. You build it once from a **recipe** (the `Dockerfile`).
- A **container** is a **running instance** of an image. You can start ten of them from the same image.
- A **registry** (such as *Docker Hub*) is a warehouse of images, a bit like GitHub for code: you find ready-to-use images there (`python`, `postgres`, `jupyter`…).

Here is the `Dockerfile` of an analysis project like ours:

```dockerfile
# a ready-made Python image
FROM python:3.13-slim
# the working folder in the container
WORKDIR /app
# the list of libraries, installed during the build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# then the rest of the project
COPY . .
# the command launched when the container starts
CMD ["python", "src/summary.py", "data/orders.csv"]
```

`FROM` chooses the base, `WORKDIR` sets the folder, `COPY` copies files from your machine to the image, `RUN` runs a command **during the build**, `CMD` defines what the container will do **at startup**. The order of the lines matters: Docker caches each step, and copying `requirements.txt` **before** the code avoids reinstalling the libraries every time a script changes. You build, then you run:

```bash
docker build -t sales-study .          # builds the image from the Dockerfile
docker run --rm sales-study            # starts a container, removes it at the end
docker run --rm -v "$PWD/reports:/app/reports" sales-study   # shares the reports/ folder
```

The third command shows an essential point: a container is **ephemeral**, and what it writes disappears with it. To get results out, you **mount** a folder of your machine in the container (`-v` option).

> ⚠️ **Not run, honestly.** Docker is not available in the environment where this book was written. Let us check rather than assume:

```bash
command -v docker || echo "docker: missing from this environment"
```
<!--output-->
```text
docker: missing from this environment
```

The `Dockerfile` and the commands above are therefore given **without output**, and were not tested here. They follow the standard pattern of Docker's documentation; if you try them, a syntax or version error is possible, and the error message will guide you.

> 🧭 **Docker in data science: what is it for?** (1) **Reproducing** an analysis years later, identically. (2) **Deploying** a model on a server (volume III). (3) **Working as a team** without everyone having to install the same software stack. (4) Easily launching complex software (a database, Jupyter) without installing it: `docker run postgres`. The cost: a learning curve and bulky images (from a few hundred MB to several GB).

> ✅ **Key takeaways**
> - A **shell script** stores commands in a file: shebang, arguments (`$1`, `$#`), `if`, `for`, `$(…)`. Start it with `set -euo pipefail` so that it fails **loudly**.
> - For anything that is calculation or complex logic, switch to Python; keep the shell for **chaining**.
> - `cron` runs commands at set times (5 time fields + command).
> - Several virtual environments can contain **different versions** of the same library; `==` pins a version, `>=,<` bounds it.
> - **Docker** packages a project with its system (image → container). Here: concepts and recipe given, but **not run**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.8 and 6.9, exercises 6.7 and 6.8.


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

```bash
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


## Chapter 6 summary

You can now:

- **version** your work with Git: photograph it (`add`, `commit`), compare (`diff`), undo (`restore`, `revert`), work in parallel (branches, merges, conflicts) and share (remote repositories);
- **use a notebook** to explore and tell the story, **without falling into the hidden state trap** (Restart & Run All, order detector, not versioning the outputs);
- **use the terminal**: find your way around, read, filter and summarize files with `grep`, `cut`, `sort`, `uniq` and `awk`, assemble commands with pipes and redirections, understand exit codes;
- **isolate each project** in a virtual environment and **pin** its dependencies in `requirements.txt`;
- (optionally) **automate** with shell scripts and `make`, understand Docker, build a **dynamic report** (Python + Pandoc, R Markdown, Quarto, LaTeX), control random seeds and watch over the integrity of the data with a checksum.

The common thread of the whole chapter fits in one sentence: **a result only exists if it can be redone**. You now have all the foundations of the volume: mathematics (chapter 1), probability (2), statistics (3), programming (4), databases (5) and working tools (6). It is time to put everything together in the **volume project** (in the workbook): a complete study of the shop's sales, from the raw data to the report.

> 📒 **Practice.** The workbook (chapter 6) gathers the eleven guided applications and the ten solved exercises of this chapter.
