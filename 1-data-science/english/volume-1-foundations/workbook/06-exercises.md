# Chapter 6: Working Tools — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book (Git, notebooks, command line, scripts, reproducibility). The **applications** work through, step by step and in full, the sessions that the book only sketches; the **exercises** (with solutions) let you practice on your own. Everything is typed in a **terminal** (Linux, macOS, Git Bash or WSL); the data file is `orders.csv`, in the folder that the variable `$DATA` points to (on your computer: the place where you put the book's `data/` folder). The Python examples run from the root of the volume. The outputs shown are the real ones.

```bash
mkdir -p ~/workshop
git config --global user.name "The owner"
git config --global user.email "owner@shop.example"
git config --global init.defaultBranch main
```

```bash hide
export GIT_AUTHOR_DATE="2026-03-02T10:00:00+01:00"
export GIT_COMMITTER_DATE="2026-03-02T10:00:00+01:00"
```

> 💡 **A reproducibility trick (not to be copied at home).** So that the Git hashes shown below are always the same, the date of every version is fixed artificially (variables `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE`). On your computer, Git uses the clock: your hashes will be different, which does not matter at all.

## Applications

### Application 6.1 — A Git session from A to Z

**Goal.** Replay the whole life of a small repository: create it, photograph the work, compare, look inside a commit, undo mistakes, ignore files, label a version. *Section of the book: 6.1.*

**Step 1: a folder, a script, a repository.**

```bash
mkdir -p ~/workshop/shop
cd ~/workshop/shop
cp "$DATA/orders.csv" .
git init -q
cat > analysis.py <<'END'
import pandas as pd

df = pd.read_csv("orders.csv")
print("Number of orders:", len(df))
print("Average amount:", round(df["amount"].mean(), 2), "$")
END
python analysis.py
git status
```
<!--output-->
```text
Number of orders: 400
Average amount: 60.25 $
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	analysis.py
	orders.csv

nothing added to commit but untracked files present (use "git add" to track)
```

Git sees two **untracked** files: it has noticed them but is not watching them yet. A reminder of the three areas: working folder → (`git add`) → staging area → (`git commit`) → repository.

**Step 2: two clean commits.** We record the script first, then the data, in two separate photos.

```bash
git add analysis.py
git status --short
git commit -q -m "First script: average order amount"
git add orders.csv
git commit -q -m "Add the data file (400 orders)"
git log --oneline
```
<!--output-->
```text
A  analysis.py
?? orders.csv
8d02a11 Add the data file (400 orders)
c15f678 First script: average order amount
```

`git status --short` shows one letter per file: `A` (added to the staging area) for `analysis.py`, `??` (untracked) for `orders.csv`. After the two commits, `git log --oneline` shows one line per version.

**Step 3: look inside a commit.** The hash of a blob is the SHA-1 of the string `blob`, the size of the content, a null character and the content: we compute it with Git, then by hand with `sha1sum`.

```bash
echo "hello" > hello.txt
git hash-object hello.txt
printf 'blob 6\0hello\n' | sha1sum
rm hello.txt
```
<!--output-->
```text
ce013625030ba8dba906f756967f9e9ca394464a
ce013625030ba8dba906f756967f9e9ca394464a  -
```

The two hashes are identical: Git simply hashes the content. Let us look at the last commit and its tree:

```bash
git cat-file -p HEAD
echo "---"
git cat-file -p 'HEAD^{tree}'
```
<!--output-->
```text
tree 264f4e4ae076764730ad3eab21128dc36ceaa744
parent c15f678c279e6a97895a742b3d1440be0eac1767
author The owner <owner@shop.example> 1772442000 +0100
committer The owner <owner@shop.example> 1772442000 +0100

Add the data file (400 orders)
---
100644 blob c49707727dc1f27c8443464f48647b476c542ae5	analysis.py
100644 blob 538b793b9106d3ad4aeb4881a5ca8b6bdd4ce17c	orders.csv
```

First we read the commit (hash of the tree, of the parent, author, message), then the tree: one line per file, with the mode, the type `blob`, the hash and the name.

**Step 4: the modify, compare, record cycle.** The owner wants the average amount by channel.

```bash
cat >> analysis.py <<'END'
print()
print("Average amount by channel:")
print(df.groupby("channel")["amount"].mean().round(2))
END
git status --short
git diff
```
<!--output-->
```text
 M analysis.py
diff --git a/analysis.py b/analysis.py
index c497077..3bfb9d3 100644
--- a/analysis.py
+++ b/analysis.py
@@ -3,3 +3,6 @@ import pandas as pd
 df = pd.read_csv("orders.csv")
 print("Number of orders:", len(df))
 print("Average amount:", round(df["amount"].mean(), 2), "$")
+print()
+print("Average amount by channel:")
+print(df.groupby("channel")["amount"].mean().round(2))
```

`git diff` shows the differences between the working folder and the last photo (`+`: line added; `-`: line deleted). Let us run the script, record, then reread the history with the detail of the files touched:

```bash
python analysis.py
git add analysis.py
git commit -q -m "Add average amount by channel"
git log --stat | head -n 12
git show --stat HEAD~1 | head -n 8
```
<!--output-->
```text
Number of orders: 400
Average amount: 60.25 $

Average amount by channel:
channel
Shop       74.81
Social     49.01
Website    59.50
Name: amount, dtype: float64
commit fa2fa4852097be505fe75a9f33a50055cfed52b6
Author: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100

    Add average amount by channel

 analysis.py | 3 +++
 1 file changed, 3 insertions(+)

commit 8d02a1106141876c68c3deb74e61845d7507e17b
Author: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100
commit 8d02a1106141876c68c3deb74e61845d7507e17b
Author: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100

    Add the data file (400 orders)

 orders.csv | 401 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 401 insertions(+)
```

**Step 5: undoing a mistake, three situations.** *Situation 1: "I broke a file, I want the version from the last commit."* The owner, who is tired, erases the whole content of her script.

```bash
wc -c analysis.py
> analysis.py
wc -c analysis.py
python analysis.py
git restore analysis.py
wc -c analysis.py
python analysis.py | head -n 2
```
<!--output-->
```text
248 analysis.py
0 analysis.py
248 analysis.py
Number of orders: 400
Average amount: 60.25 $
```

`wc -c` counts the bytes. The line `> analysis.py` **empties** the file: 0 bytes, and the script no longer prints anything. `git restore` brings the file back to its state at the last commit. What Git has never photographed, it cannot find again: **small, frequent commits**.

*Situation 2: "I recorded a mistake; I have already shared it, or I want to keep a trace."* We cancel it with a **new commit** that does the opposite (`git revert`): the history stays intact.

```bash
echo 'print("TODO delete this line")' >> analysis.py
git commit -q -am "Forgotten debug line"
git revert --no-edit HEAD
git log --format='%h  %s'
python analysis.py | tail -n 1
```
<!--output-->
```text
[main 204b391] Revert "Forgotten debug line"
 Date: Mon Mar 2 10:00:00 2026 +0100
 1 file changed, 1 deletion(-)
204b391  Revert "Forgotten debug line"
d3b571f  Forgotten debug line
fa2fa48  Add average amount by channel
8d02a11  Add the data file (400 orders)
c15f678  First script: average order amount
Name: amount, dtype: float64
```

(The `-a` option of `commit` automatically adds all the **already tracked** files that were modified; check with `git status` first all the same.) The history contains the mistake *and* its cancellation, and the script is clean again.

*Situation 3: "I want to see the folder as it was at some past date."* We move temporarily through the history with `git switch --detach`, then come back.

```bash
git switch --detach HEAD~3 2>&1 | head -n 1
cat analysis.py
git switch main
```
<!--output-->
```text
HEAD is now at 8d02a11 Add the data file (400 orders)
import pandas as pd

df = pd.read_csv("orders.csv")
print("Number of orders:", len(df))
print("Average amount:", round(df["amount"].mean(), 2), "$")
Previous HEAD position was 8d02a11 Add the data file (400 orders)
Switched to branch 'main'
```

We see the script as it was, **without** the calculation by channel. You can look at the code and run it, but you should not work there (Git calls this state *detached HEAD*).

**Step 6: ignoring files.** Temporary files, the virtual environment and above all **secrets** have no place in the history.

```bash
mkdir -p .venv __pycache__
touch .venv/pyvenv.cfg __pycache__/analysis.cpython-313.pyc secrets.env
git status --short
cat > .gitignore <<'END'
# environment and temporary files
.venv/
__pycache__/
*.pyc
.ipynb_checkpoints/
# secrets: NEVER in Git
*.env
END
git status --short
```
<!--output-->
```text
?? .venv/
?? __pycache__/
?? secrets.env
?? .gitignore
```

After adding the `.gitignore`, only this file itself remains, which we **do want** to track (so that the whole team ignores the same things). `git check-ignore -v` explains why a file is ignored, and the last commands put a tag on the version and display it:

```bash
git add .gitignore
git commit -q -m "Add .gitignore"
git check-ignore -v secrets.env
git tag -a v1.0-bank-report -m "Version delivered to the bank (March 2026)"
git tag
git show --stat v1.0-bank-report | head -n 6
```
<!--output-->
```text
.gitignore:7:*.env	secrets.env
v1.0-bank-report
tag v1.0-bank-report
Tagger: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100

Version delivered to the bank (March 2026)
```

> ⚠️ **A committed secret is a lost secret.** Removing it in a later commit is not enough: it stays readable in the history. Put `.gitignore` in place **before** you create the secret file.

**Going further.** For each commit in this application, write a message you would understand six months from now; then try `git diff HEAD~1 HEAD` and `git diff --staged` after changing the script without committing it.

### Application 6.2 — Branches, merges and conflicts

**Goal.** Test an idea on a branch, merge (easy case, automatic case, conflicting case) and resolve a conflict by hand. *Follows on from application 6.1 (same repository `~/workshop/shop`). Section of the book: 6.1.8.*

**An experiment on a branch.** The owner wonders from what amount she should offer free shipping. She opens a dedicated branch.

```bash
cd ~/workshop/shop
git branch
git switch -c free-shipping
git branch
```
<!--output-->
```text
* main
Switched to a new branch 'free-shipping'
* free-shipping
  main
```

The star `*` marks the current branch. Let us work on it: we add a free shipping threshold and compute the share of orders concerned.

```bash
cat >> analysis.py <<'END'

THRESHOLD = 80  # free shipping threshold ($)
share = (df["amount"] >= THRESHOLD).mean()
print(f"Share of orders from ${THRESHOLD}: {share:.1%}")
END
python analysis.py | tail -n 2
git commit -q -am 'Free shipping threshold at $80'
git switch main
tail -n 3 analysis.py
```
<!--output-->
```text
Name: amount, dtype: float64
Share of orders from $80: 21.8%
Switched to branch 'main'
print()
print("Average amount by channel:")
print(df.groupby("channel")["amount"].mean().round(2))
```

(The commit message is in **single** quotes: inside double quotes, the terminal would take `$8` for a variable and replace it.) Back on `main`, the threshold lines have **disappeared** from the file, because they exist only on the branch. If you go back to the branch, everything returns.

**Easy merge: the fast-forward.** `main` has not moved since the branch was created: Git simply moves the `main` pointer forward (*fast-forward*).

```bash
git merge free-shipping
git log --oneline --graph | head -n 4
git branch -d free-shipping
```
<!--output-->
```text
Updating 118494d..af2653c
Fast-forward
 analysis.py | 4 ++++
 1 file changed, 4 insertions(+)
* af2653c Free shipping threshold at $80
* 118494d Add .gitignore
* 204b391 Revert "Forgotten debug line"
* d3b571f Forgotten debug line
Deleted branch free-shipping (was af2653c).
```

**Both have moved: automatic merge.** Sam tests a lower threshold (\$60) on a separate branch; the owner, in parallel on `main`, adds an average satisfaction.

```bash
git switch -c threshold-sam
sed -i 's/^THRESHOLD = 80.*/THRESHOLD = 60  # threshold proposed by Sam ($)/' analysis.py
git commit -q -am 'Threshold at $60 (proposed by Sam)'
git switch main
cat >> analysis.py <<'END'

print("Average satisfaction:", round(df["satisfaction"].mean(), 2))
END
git commit -q -am "Add average satisfaction"
git log --oneline --graph --all | head -n 4
```
<!--output-->
```text
Switched to a new branch 'threshold-sam'
Switched to branch 'main'
* 22696d4 Add average satisfaction
| * 0e0a1ae Threshold at $60 (proposed by Sam)
|/  
* af2653c Free shipping threshold at $80
```

The graph is shaped like a "Y": the two branches started from the same commit and each moved forward. Let us merge Sam's:

```bash
git merge --no-edit threshold-sam
git log --oneline --graph | head -n 5
python analysis.py | tail -n 3
```
<!--output-->
```text
Auto-merging analysis.py
Merge made by the 'ort' strategy.
 analysis.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
*   0b8437c Merge branch 'threshold-sam'
|\  
| * 0e0a1ae Threshold at $60 (proposed by Sam)
* | 22696d4 Add average satisfaction
|/  
Name: amount, dtype: float64
Share of orders from $60: 41.0%
Average satisfaction: 3.96
```

Git succeeded **automatically**: the two changes concerned different parts of the file. It created a **merge commit** with two parents. Python confirms that the script works and does apply both changes.

**A conflict.** A conflict arises when two branches change **the same line** in different ways. The owner wants a threshold of \$70, Sam wants \$65.

```bash
git switch -c threshold-owner
sed -i 's/^THRESHOLD = .*/THRESHOLD = 70  # threshold chosen by the owner ($)/' analysis.py
git commit -q -am 'Threshold at $70'
git switch main
sed -i 's/^THRESHOLD = .*/THRESHOLD = 65  # compromise from Sam ($)/' analysis.py
git commit -q -am 'Threshold at $65'
git merge --no-edit threshold-owner
```
<!--output-->
```text
Switched to a new branch 'threshold-owner'
Switched to branch 'main'
Auto-merging analysis.py
CONFLICT (content): Merge conflict in analysis.py
Automatic merge failed; fix conflicts and then commit the result.
```

Git stops: `CONFLICT (content)`. The repository is in the middle of a merge; let us look at the status, then at the file.

```bash
git status --short
grep -n -A6 '<<<<<<<' analysis.py
```
<!--output-->
```text
UU analysis.py
10:<<<<<<< HEAD
11-THRESHOLD = 65  # compromise from Sam ($)
12-=======
13-THRESHOLD = 70  # threshold chosen by the owner ($)
14->>>>>>> threshold-owner
15-share = (df["amount"] >= THRESHOLD).mean()
16-print(f"Share of orders from ${THRESHOLD}: {share:.1%}")
```

Git has written three **markers** around the disputed line: `<<<<<<< HEAD` (the version on the branch we are on: \$65), `=======` (separator) and `>>>>>>> threshold-owner` (the version being merged: \$70). Resolving the conflict means **editing the file** to keep only what you want (here, after discussion, \$70), deleting the markers, declaring the conflict settled with `git add`, and finishing with a commit.

```bash
sed -i '/^<<<<<<< /d; /^=======$/d; /^>>>>>>> /d; /^THRESHOLD = 65/d' analysis.py
grep -n '^THRESHOLD' analysis.py
python analysis.py | tail -n 3
git add analysis.py
git commit -q --no-edit
git log --oneline --graph | head -n 8
git branch -d threshold-sam threshold-owner
```
<!--output-->
```text
10:THRESHOLD = 70  # threshold chosen by the owner ($)
Name: amount, dtype: float64
Share of orders from $70: 29.2%
Average satisfaction: 3.96
*   ad6a58b Merge branch 'threshold-owner'
|\  
| * 6ab8543 Threshold at $70
* | 1389e57 Threshold at $65
|/  
*   0b8437c Merge branch 'threshold-sam'
|\  
| * 0e0a1ae Threshold at $60 (proposed by Sam)
Deleted branch threshold-sam (was 0e0a1ae).
Deleted branch threshold-owner (was 6ab8543).
```

(The long `sed` removes the three marker lines and the line with Sam's version. With an editor such as VS Code, you click "Accept Current Change" or "Accept Incoming Change"; the principle is identical.) Before you validate, **always run the code again**.

**Going further.** Provoke a second conflict, but this time resolve it by keeping **both** changes (for example two thresholds displayed side by side).

### Application 6.3 — A shared repository, simulated without the Internet

**Goal.** Understand `push`, `clone` and `pull` with a "remote" repository that is just another folder. *Follows on from application 6.2. Section of the book: 6.1.10.*

A remote repository is often *bare* (without a working folder, because nobody edits in it directly). The owner creates a shared repository and sends her work to it; Sam clones it.

```bash
cd ~/workshop
git init -q --bare shared-repo.git
cd shop
git remote add origin ~/workshop/shared-repo.git
git remote -v | sed "s|$HOME|~|"
git push -q -u origin main --tags 2>&1 | tail -n 3
cd ..
git clone -q shared-repo.git sam-copy
cd sam-copy
git config user.name "Sam"
git config user.email "sam@shop.example"
git log --oneline | wc -l
```
<!--output-->
```text
origin	~/workshop/shared-repo.git (fetch)
origin	~/workshop/shared-repo.git (push)
13
```

(The `sed` is only there to shorten the path to `~` for display; the two `git config` commands give this clone its own identity, as if Sam were working on another machine.) The last command counts the commits received: the owner's whole history, merges included. Sam works and sends the change; the owner retrieves it.

```bash
echo 'print("Social orders:", (df["channel"] == "Social").sum())' >> analysis.py
git commit -q -am "Add the number of Social orders"
git push -q origin main 2>&1 | tail -n 3
cd ../shop
git pull -q origin main 2>&1 | tail -n 3
git log --format='%an: %s' | head -n 3
python analysis.py | tail -n 1
```
<!--output-->
```text
Sam: Add the number of Social orders
The owner: Merge branch 'threshold-owner'
The owner: Threshold at $65
Social orders: 138
```

Each commit carries its author's name, and the script does display the new line. *With GitHub, the principle is the same* (an address of the form `git@github.com:name/repo.git`), plus the **pull request** for reviewing before merging (not run here: it takes an account and a connection).

**Going further.** Have the owner and Sam change the **same line** before the `pull`: what happens? Resolve the conflict as in application 6.2.

### Application 6.4 — A notebook: make it, run it, export it

**Goal.** See that a notebook is just a JSON file, run it from a program, then export it as a script, as Markdown and as HTML. *Sections of the book: 6.2.2 and 6.2.7.*

**Making the notebook.** Three cells: a title, the loading of the data, a calculation by channel.

```python
import json
import nbformat
from nbformat import v4 as nbf

nb = nbf.new_notebook()
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nb.cells = [
    nbf.new_markdown_cell("# Shop sales\nAverage order amount, by channel.", id="title"),
    nbf.new_code_cell("import pandas as pd\ndf = pd.read_csv('data/orders.csv')\ndf.shape", id="loading"),
    nbf.new_code_cell("df.groupby('channel')['amount'].mean().round(2)", id="by-channel"),
]
text = nbformat.writes(nb)
print(text[:700])
```
<!--output-->
```text
{
 "cells": [
  {
   "cell_type": "markdown",
   "id": "title",
   "metadata": {},
   "source": [
    "# Shop sales\n",
    "Average order amount, by channel."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "loading",
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "df = pd.read_csv('data/orders.csv')\n",
    "df.shape"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "by-channel",
   "metadata": {},
   "outputs": [],
   "source": [
    "df.groupby('channel')['amount'].mean().round(2)"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "pyth
```

We recognize: a list of `cells`; for each cell, its `cell_type` (`markdown` or `code`), its `source`, and, for code cells, `execution_count` (empty as long as the cell has not run) and `outputs` (empty for now). Let us run it with `nbclient`, the library that drives a kernel from a program (this is what the "Run All" button does):

```python
from nbclient import NotebookClient

NotebookClient(nb, timeout=120, kernel_name="python3", record_timing=False,
               resources={"metadata": {"path": "."}}).execute()

for cell in nb.cells:
    if cell.cell_type == "code":
        print(f"[{cell.execution_count}] {cell.source.splitlines()[-1]}")
        for output in cell.outputs:
            print("     ->", output.output_type, ":", output.data["text/plain"].replace("\n", "\n        "))
```
<!--output-->
```text
[1] df.shape
     -> execute_result : (400, 4)
[2] df.groupby('channel')['amount'].mean().round(2)
     -> execute_result : channel
        Shop       74.81
        Social     49.01
        Website    59.50
        Name: amount, dtype: float64
```

Each code cell now carries its **execution number** and its **outputs**, recorded in the file. A chart would be stored under `image/png`, encoded as text: a notebook with many charts becomes bulky.

**Exporting.** `nbconvert` turns a notebook into other formats. First into a Python script (the code alone), then into a Markdown report:

```python
from nbconvert import PythonExporter, MarkdownExporter

script, _ = PythonExporter().from_notebook_node(nb)
print(script)
report, _ = MarkdownExporter().from_notebook_node(nb)
print(report.replace("```", "~~~"))   # ~~~ instead of backticks, for display in the workbook
```
<!--output-->
```text
#!/usr/bin/env python
# coding: utf-8

# # Shop sales
# Average order amount, by channel.

# In[1]:


import pandas as pd
df = pd.read_csv('data/orders.csv')
df.shape


# In[2]:


df.groupby('channel')['amount'].mean().round(2)


# Shop sales
Average order amount, by channel.


~~~python
import pandas as pd
df = pd.read_csv('data/orders.csv')
df.shape
~~~




    (400, 4)




~~~python
df.groupby('channel')['amount'].mean().round(2)
~~~




    channel
    Shop       74.81
    Social     49.01
    Website    59.50
    Name: amount, dtype: float64
```

The script contains the code of each cell, preceded by a comment `# In[1]:`; the Markdown text is turned into comments. The report contains the title, the code of each cell and its outputs. **On the command line**, with the `--execute` option, which first replays the whole notebook in a fresh kernel (the "Restart & Run All" rule, automated):

```bash
mkdir -p ~/workshop/notebook
cd ~/workshop/notebook
cp "$DATA/orders.csv" .
python - <<'END'
import nbformat
from nbformat import v4 as nbf
nb = nbf.new_notebook(cells=[
    nbf.new_markdown_cell("# Satisfaction by channel", id="a"),
    nbf.new_code_cell("import pandas as pd\ndf = pd.read_csv('orders.csv')\ndf.groupby('channel')['satisfaction'].mean().round(2)", id="b"),
])
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbformat.write(nb, "satisfaction.ipynb")
END
jupyter nbconvert --to markdown --execute satisfaction.ipynb 2>&1 | grep -v -i warning
sed 's/```/~~~/' satisfaction.md
```
<!--output-->
```text
[NbConvertApp] Converting notebook satisfaction.ipynb to markdown
[NbConvertApp] Writing 264 bytes to satisfaction.md
# Satisfaction by channel


~~~python
import pandas as pd
df = pd.read_csv('orders.csv')
df.groupby('channel')['satisfaction'].mean().round(2)
~~~




    channel
    Shop       4.49
    Social     3.72
    Website    3.79
    Name: satisfaction, dtype: float64
```

To get an HTML file, replace `markdown` with `html`; for a PDF, `--to pdf` also requires a LaTeX installation.

**Going further.** Add a cell that draws a histogram of the amounts: what happens to the size of the `.ipynb` file after it is run?

### Application 6.5 — Hidden state, the order detector and the output cleaner

**Goal.** Reproduce the main pitfall of notebooks (hidden state), then write two small tools: a detector of suspicious notebooks and a cleaner that removes outputs before a commit. *Follows on from application 6.4 (the notebook `nb` is reused). Sections of the book: 6.2.3, 6.2.4, 6.2.6.*

**Simulating a kernel.** A dictionary `memory` plays the kernel's memory, `run` plays the role of `Shift + Enter`. Three cells compute the price of an order: three items at \$50, 19% tax.

```python
memory = {}

def run(code):
    exec(code, memory)

cells = {
    "A": "unit_price = 50",
    "B": "total = unit_price * 3 * 1.19",
    "C": "print('Total with tax:', round(total, 2), '$')",
}
for name in "ABC":                      # normal run: A, then B, then C
    run(cells[name])
```
<!--output-->
```text
Total with tax: 178.5 $
```

The expected total is $50\times3\times1.19=178.5$ dollars. Now the owner corrects the price to \$80, reruns A, then C… and **forgets B**:

```python
cells["A"] = "unit_price = 80"
run(cells["A"])
run(cells["C"])                         # we rerun C, but not B!
```
<!--output-->
```text
Total with tax: 178.5 $
```

The total is **still \$178.50**: the variable `total` in memory dates from the old run of B. Here is what a clean run gives, on a fresh kernel:

```python
memory = {}
for name in "ABC":
    run(cells[name])
print("Check by hand:", 80 * 3 * 1.19)
```
<!--output-->
```text
Total with tax: 285.6 $
Check by hand: 285.59999999999997
```

The true total is **\$285.60**. (The check line shows `285.59999999999997`: the floating-point artifact seen in 1.5.) **Second example: the deleted cell.** The owner defines a discount in one cell, uses it further down, then deletes the discount cell "to tidy up": everything still works, until a colleague opens the notebook.

```python
memory = {}
run("discount = 0.10")                              # cell D, deleted later
run("discounted_price = 80 * (1 - discount)")       # cell E: uses the variable from D
print("discounted price (owner's kernel):", memory["discounted_price"])

memory = {}                                         # fresh kernel at a colleague's, without cell D
try:
    run("discounted_price = 80 * (1 - discount)")
except NameError as error:
    print("colleague: NameError:", error)
```
<!--output-->
```text
discounted price (owner's kernel): 72.0
colleague: NameError: name 'discount' is not defined
```

**The suspicious order detector.** A notebook run in one go, on a fresh kernel, shows `[1]`, `[2]`, `[3]`… with no gap or jump. Let us write a function that spots numbers out of order, cells that were never run and recorded errors.

```python
import copy

def audit(notebook):
    """Return the list of problems detected in a notebook that has already been run."""
    problems = []
    code = [c for c in notebook.cells if c.cell_type == "code"]
    counts = [c.execution_count for c in code]
    if any(n is None for n in counts):
        problems.append("at least one cell was never run")
    seen = [n for n in counts if n is not None]
    if seen != list(range(1, len(seen) + 1)):
        problems.append(f"execution numbers {counts}: not 1, 2, 3… (suspicious order or kernel)")
    if any(o.output_type == "error" for c in code for o in c.outputs):
        problems.append("an error is recorded in the outputs")
    return problems or ["OK: notebook run in order, without error"]
```

```python
print("owner's notebook     :", audit(nb))
suspicious = copy.deepcopy(nb)                # a "tampered" notebook: cells run out of order
suspicious.cells[1].execution_count = 3
suspicious.cells[2].execution_count = 1
print("tampered notebook    :", audit(suspicious))
```
<!--output-->
```text
owner's notebook     : ['OK: notebook run in order, without error']
tampered notebook    : ['execution numbers [3, 1]: not 1, 2, 3… (suspicious order or kernel)']
```

The detector does not *prove* that a notebook is reproducible (the only proof is to run it again), but it spots the blatant cases in a millisecond. **The output cleaner.** Since the outputs and the numbers are stored in the file, the slightest rerun changes dozens of lines: we keep only the sources in Git.

```python
def clean(notebook):
    """Copy of the notebook without outputs or execution numbers."""
    cleaned = copy.deepcopy(notebook)
    for c in cleaned.cells:
        if c.cell_type == "code":
            c.outputs = []
            c.execution_count = None
    return cleaned

full, cleaned = nbformat.writes(nb), nbformat.writes(clean(nb))
print("lines of JSON with outputs   :", full.count("\n"))
print("lines of JSON without outputs:", cleaned.count("\n"))
cell = json.loads(cleaned)["cells"][2]
print("cell 3 after cleaning:", cell["execution_count"], cell["outputs"])
```
<!--output-->
```text
lines of JSON with outputs   : 81
lines of JSON without outputs: 55
cell 3 after cleaning: None []
```

In practice, the `nbstripout` tool does this cleaning automatically at each commit. **Going further.** Extend `audit` to flag a notebook whose last code cell has no output, or in which a cell contains an absolute path (for example a string that starts with `/home/`).

### Application 6.6 — Exploring a file with the terminal's tools

**Goal.** Find your way around a folder tree, read a CSV without opening it, query the data with `grep`, `cut`, `sort`, `uniq` and `awk`, and save results by redirection. *Sections of the book: 6.3.1 to 6.3.4.*

**A well-organized project.** The raw data is never modified, the notebooks explore, `src` contains the reusable code, `reports` receives the results.

```bash
cd ~/workshop
mkdir -p sales-study/{data,notebooks,src,reports}
cd sales-study
cp "$DATA/orders.csv" data/
touch README.md src/tools.py
pwd | sed "s|^$HOME|~|"
ls
find . -not -name '.' | sort
```
<!--output-->
```text
~/workshop/sales-study
README.md
data
notebooks
reports
src
./README.md
./data
./data/orders.csv
./notebooks
./reports
./src
./src/tools.py
```

The syntax `{a,b,c}` is a **brace expansion**. To **move, rename, delete**:

```bash
mv README.md GUIDE.md             # rename
mv GUIDE.md README.md             # and back again
cp -r reports reports-copy        # copy a whole folder (-r: recursive)
rm -r reports-copy                # delete a folder and its contents (no trash can!)
ls
```
<!--output-->
```text
README.md
data
notebooks
reports
src
```

**Reading a file.**

```bash
cd data
head -n 5 orders.csv
echo "..."
tail -n 3 orders.csv
wc -l orders.csv
```
<!--output-->
```text
channel,amount,delivery_days,satisfaction
Shop,44.8,0,4
Website,34.5,2,4
Social,88.2,5,4
Social,30.1,4,4
...
Website,62.6,4,3
Social,37.5,3,4
Website,31.4,4,4
401 orders.csv
```

**Querying the data.** How many orders come from social media? How many from each channel? What are the three largest?

```bash
grep -c Social orders.csv
tail -n +2 orders.csv | cut -d, -f1 | sort | uniq -c | sort -rn
tail -n +2 orders.csv | sort -t, -k2 -n -r | head -n 3
```
<!--output-->
```text
138
    148 Website
    138 Social
    114 Shop
Website,255.7,4,3
Website,243.8,5,3
Website,217.1,7,4
```

The pipeline on the second line: `tail -n +2` removes the header, `cut -d, -f1` keeps the channel column, `sort` groups, `uniq -c` counts, `sort -rn` ranks. The third line sorts on the 2nd column (`-k2`), numerically (`-n`), from largest to smallest (`-r`): the largest order reaches the maximum seen with `describe()` in chapter 3. For the average amount, we have to calculate, which is what `awk` does: `$2` stands for the 2nd column, `NR` for the line number.

```bash
awk -F, 'NR > 1 { sum += $2; n++ } END { printf "average amount: $%.2f over %d orders\n", sum/n, n }' orders.csv
awk -F, 'NR > 1 { sum[$1] += $2; n[$1]++ }
         END { for (channel in n) printf "%-10s %.2f\n", channel, sum[channel]/n[channel] }' orders.csv | sort
```
<!--output-->
```text
average amount: $60.25 over 400 orders
Shop       74.81
Social     49.01
Website    59.50
```

The second command computes an average **by channel** thanks to an associative array (the equivalent of a Python dictionary): pandas gives the same three averages with `df.groupby("channel")["amount"].mean()`.

**Redirecting to files.** `>` overwrites, `>>` appends, `2>` captures the error messages; `$?` gives the exit code of the last command (0: success).

```bash
cd ..
tail -n +2 data/orders.csv | cut -d, -f1 | sort | uniq -c > reports/orders-by-channel.txt
echo "# generated from the command line" >> reports/orders-by-channel.txt
cat reports/orders-by-channel.txt

ls data/nonexistent.csv 2> reports/errors.txt
echo "exit code: $?"
cat reports/errors.txt
```
<!--output-->
```text
    114 Shop
    138 Social
    148 Website
# generated from the command line
exit code: 2
ls: cannot access 'data/nonexistent.csv': No such file or directory
```

**Going further.** Using only terminal tools, write the list of orders over \$150 delivered in more than 5 days (columns 2 and 3), then count them.

### Application 6.7 — A command-line tool, with its exit codes

**Goal.** Write a Python script that takes a file as an argument and respects the exit code convention (0: success; nonzero: error). *Follows on from application 6.6. Section of the book: 6.3.5.*

The arguments typed after the script's name are in the list `sys.argv` (`sys.argv[0]` is the name of the script).

```bash
cat > src/summary.py <<'END'
"""Quick summary of a CSV file: python src/summary.py file.csv"""
import sys
import pandas as pd

if len(sys.argv) != 2:
    print("usage: python src/summary.py file.csv")
    sys.exit(2)

try:
    df = pd.read_csv(sys.argv[1])
except FileNotFoundError:
    print(f"file not found: {sys.argv[1]}")
    sys.exit(1)

print(f"{len(df)} rows, {df.shape[1]} columns")
print(df.describe().loc[["mean", "min", "max"]].round(2))
END
python src/summary.py data/orders.csv
echo "exit code: $?"
python src/summary.py data/missing.csv
echo "exit code: $?"
python src/summary.py
echo "exit code: $?"
```
<!--output-->
```text
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
min     8.60           0.00          1.00
max   255.70          13.00          5.00
exit code: 0
file not found: data/missing.csv
exit code: 1
usage: python src/summary.py file.csv
exit code: 2
```

The script returns **0** when all is well, **1** for a missing file, **2** for incorrect usage. These codes let other programs chain the steps automatically and stop cleanly if there is a problem. **Going further.** Add an optional argument giving the name of the column to summarize, and an exit code 3 if that column does not exist.

### Application 6.8 — Shell scripts and a small pipeline

**Goal.** Write a shell script with arguments, a test, a loop and command substitution, chain it with the Python script, and measure what `set -e` brings. *Follows on from application 6.7. Sections of the book: 6.4.1 and 6.4.2.*

**A first script.** It shows, for a file of orders, the number of orders by channel and their share. We write it in two parts (`>` creates the file, `>>` appends the rest).

```bash
mkdir -p scripts
cat > scripts/report.sh <<'END'
#!/usr/bin/env bash
# report.sh: number of orders by channel, with their share
# usage: bash scripts/report.sh data/orders.csv
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "usage: $0 file.csv" >&2
    exit 2
fi
file="$1"
if [ ! -f "$file" ]; then
    echo "file not found: $file" >&2
    exit 1
fi
END
```

Second half of the script: the calculation and the loop over the channels.

```bash
cat >> scripts/report.sh <<'END'

total=$(( $(wc -l < "$file") - 1 ))
echo "== Report on $file ($total orders) =="
for channel in Shop Social Website; do
    n=$(grep -c "^$channel," "$file")
    share=$(awk -v n="$n" -v t="$total" 'BEGIN { printf "%.1f", 100 * n / t }')
    echo "  $channel: $n orders ($share%)"
done
END
bash scripts/report.sh data/orders.csv
```
<!--output-->
```text
== Report on data/orders.csv (400 orders) ==
  Shop: 114 orders (28.5%)
  Social: 138 orders (34.5%)
  Website: 148 orders (37.0%)
```

Reread the script: the **shebang** (`#!/usr/bin/env bash`) says which program to run it with; `set -euo pipefail` is the seat belt (`-e`: stop at the first error; `-u`: refuse a variable that was never defined; `-o pipefail`: make a pipeline fail if any of its commands fails); `$#` is the number of arguments, `>&2` writes to standard error; `$(( … ))` does integer arithmetic; `awk` computes the percentage (the shell cannot handle decimals). We can make the script executable and test its safeguards:

```bash
chmod +x scripts/report.sh
./scripts/report.sh data/orders.csv | head -n 2
bash scripts/report.sh data/missing.csv
echo "exit code: $?"
bash scripts/report.sh
echo "exit code: $?"
```
<!--output-->
```text
== Report on data/orders.csv (400 orders) ==
  Shop: 114 orders (28.5%)
file not found: data/missing.csv
exit code: 1
usage: scripts/report.sh file.csv
exit code: 2
```

**A loop over files.** Let us split the data file into one file per channel, copying the header into each. The `*` is a **wildcard** that stands for all the files matching a pattern.

```bash
mkdir -p data/by-channel
for channel in Shop Social Website; do
    (head -n 1 data/orders.csv; grep "^$channel," data/orders.csv) > "data/by-channel/$channel.csv"
done
wc -l data/by-channel/*.csv
```
<!--output-->
```text
 115 data/by-channel/Shop.csv
 139 data/by-channel/Social.csv
 149 data/by-channel/Website.csv
 403 total
```

Each file has one line more than its number of orders (the header); the total is therefore 400 orders + 3 headers.

**A small pipeline.** A real project is a chain of steps. This script calls the shell script, then the Python program from application 6.7.

```bash
cat > scripts/pipeline.sh <<'END'
#!/usr/bin/env bash
set -euo pipefail
echo "[1/3] count by channel"
bash scripts/report.sh "$1" > reports/report.txt
echo "[2/3] summary of the numeric columns"
python src/summary.py "$1" >> reports/report.txt
echo "[3/3] done: report in reports/report.txt"
END
bash scripts/pipeline.sh data/orders.csv
cat reports/report.txt
```
<!--output-->
```text
[1/3] count by channel
[2/3] summary of the numeric columns
[3/3] done: report in reports/report.txt
== Report on data/orders.csv (400 orders) ==
  Shop: 114 orders (28.5%)
  Social: 138 orders (34.5%)
  Website: 148 orders (37.0%)
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
min     8.60           0.00          1.00
max   255.70          13.00          5.00
```

**Failing loudly.** What happens when the data cannot be found, **with** and then **without** the seat belt (a copy of the script from which the `set` line is removed)?

```bash
echo "--- with set -euo pipefail ---"
bash scripts/pipeline.sh data/missing.csv
echo "exit code: $?"
echo
echo "--- without set -e (careless script) ---"
sed '/^set -euo/d' scripts/pipeline.sh > scripts/pipeline-careless.sh
bash scripts/pipeline-careless.sh data/missing.csv
echo "exit code: $?"
```
<!--output-->
```text
--- with set -euo pipefail ---
[1/3] count by channel
file not found: data/missing.csv
exit code: 1

--- without set -e (careless script) ---
[1/3] count by channel
file not found: data/missing.csv
[2/3] summary of the numeric columns
[3/3] done: report in reports/report.txt
exit code: 0
```

With `set -e`, the script stops dead at the first failing step and returns an error code. Without it, the script carries on, announces "done" and returns code 0 (success!) even though **nothing was computed**: the worst possible scenario. **A script that fails must fail loudly.** **Going further.** Add a fourth step to the pipeline that checks that `reports/report.txt` is not empty, and test it by simulating a failure of step 2.

### Application 6.9 — Virtual environments: two worlds on one machine

**Goal.** Create a virtual environment, install a library in it, pin the versions, rebuild the environment elsewhere, and make two versions of the same library coexist. *This application downloads a small package (`tabulate`): it needs a connection. Follows on from application 6.8. Sections of the book: 6.3.6 and 6.4.4.*

```bash
cd ~/workshop/sales-study
python -m venv .venv
source .venv/bin/activate
python -c "import sys; print('virtual environment active:', sys.prefix != sys.base_prefix)"
pip list 2>/dev/null
```
<!--output-->
```text
virtual environment active: True
Package Version
------- -------
pip     25.0
```

The environment is **blank**: it contains only `pip` itself. Let us install a small library, `tabulate` (which formats tables as text), and check that it works:

```bash
pip install --quiet tabulate 2>&1 | grep -v -i -E "notice|warning"
python -c "from tabulate import tabulate; print(tabulate([['Shop', 74.81], ['Social', 49.01], ['Website', 59.5]], headers=['channel', 'average amount'], floatfmt='.2f'))"
pip freeze
pip freeze > requirements.txt
cat requirements.txt
deactivate
```
<!--output-->
```text
channel      average amount
---------  ----------------
Shop                  74.81
Social                49.01
Website               59.50
tabulate==0.10.0
tabulate==0.10.0
```

`pip freeze` lists what is installed with the **exact versions**: this is the key to reproducibility. Anyone who receives the project rebuilds **the same environment** in three commands:

```bash
python -m venv .venv-colleague
source .venv-colleague/bin/activate
pip install --quiet -r requirements.txt 2>&1 | grep -v -i -E "notice|warning"
pip freeze
deactivate
```
<!--output-->
```text
tabulate==0.10.0
```

The list obtained is **identical**. **Two versions of the same library.** Let us create another environment, `.venv-old`, with an older version requested with `==`; the two coexist without getting in each other's way (here we call each environment's `pip` directly, without activating it: it is equivalent, and very handy in a script).

```bash
python -m venv .venv-old
.venv-old/bin/pip install --quiet "tabulate==0.8.10" 2>&1 | grep -v -i -E "notice|warning"
echo "old project:"
.venv-old/bin/pip freeze
echo "recent project:"
.venv/bin/pip freeze
```
<!--output-->
```text
old project:
tabulate==0.8.10
recent project:
tabulate==0.10.0
```

**Going further.** Write a `requirements.txt` by hand that accepts any 0.9.x version of `tabulate` (written `>=0.9,<0.10`) and check what `pip install -r` installs.

### Application 6.10 — A reproducible report, from Markdown to PDF, with `make`

**Goal.** Put the tools together: random seeds, record of the environment, a report whose numbers are computed, conversion with Pandoc, `Makefile`, checksum of the data. *Follows on from application 6.9. Sections of the book: 6.5.2 to 6.5.5 and 6.5.8.*

**Seeds.** Without a seed, two runs give different draws; with the same seed, identical draws.

```python
import numpy as np
import pandas as pd

amounts = pd.read_csv("data/orders.csv")["amount"].to_numpy()

def sample_mean(rng, size=10):
    return amounts[rng.choice(len(amounts), size=size, replace=False)].mean()

a = sample_mean(np.random.default_rng())
b = sample_mean(np.random.default_rng())
print("no seed, two runs identical?", a == b)
c = sample_mean(np.random.default_rng(42))
d = sample_mean(np.random.default_rng(42))
print("seed 42 twice:", round(c, 2), "and", round(d, 2), "-> identical?", c == d)
```
<!--output-->
```text
no seed, two runs identical? False
seed 42 twice: 46.55 and 46.55 -> identical? True
```

The seed serves to **freeze** a run, not to improve it. To check that a result is not an accident of the seed, we look at it for **several seeds**:

```python
means = [sample_mean(np.random.default_rng(seed)) for seed in range(1, 9)]
print("means for seeds 1 to 8      :", [round(float(m), 1) for m in means])
print("true mean of the population :", round(amounts.mean(), 2))
```
<!--output-->
```text
means for seeds 1 to 8      : [54.1, 60.5, 45.2, 63.4, 71.8, 73.3, 59.5, 43.3]
true mean of the population : 60.25
```

**Recording the environment.** At the end of a report, we can print what was actually used:

```python
import sys
import importlib.metadata as meta

def environment_record(packages=("numpy", "pandas", "scipy", "matplotlib")):
    lines = [f"Python {sys.version.split()[0]}"]
    lines += [f"{p} {meta.version(p)}" for p in packages]
    return lines

print("\n".join(environment_record()))
```
<!--output-->
```text
Python 3.13.3
numpy 2.5.3
pandas 3.0.6
scipy 1.18.1
matplotlib 3.11.2
```

**A report that builds itself.** A Python program **writes** a Markdown document, inserting the computed numbers into it (no hard-coded number). We write it in two parts.

```bash
cd ~/workshop/sales-study
cat > src/make_report.py <<'END'
"""Write a Markdown report to standard output: python src/make_report.py orders.csv"""
import sys
import numpy as np
import pandas as pd

def num(x, decimals=2):
    """Number in the report's format: comma for thousands, fixed number of decimals."""
    return f"{x:,.{decimals}f}"

df = pd.read_csv(sys.argv[1])
n = len(df)
a = df["amount"]
margin = 1.96 * a.std() / np.sqrt(n)          # half-width of the 95% confidence interval
by_channel = df.groupby("channel")["amount"].agg(["count", "mean"]).sort_index()
END
```

Second half of the program: writing the document, in Markdown.

```bash
cat >> src/make_report.py <<'END'

print("---")
print('title: "The shop\'s sales"')
print("lang: en")
print("---")
print()
print(f"The file contains **{n} orders**. The average amount is **${num(a.mean())}** "
      f"(95% confidence interval: from ${num(a.mean() - margin)} to ${num(a.mean() + margin)}), "
      f"and the median **${num(a.median())}**.")
print()
print("The interval is computed as $\\bar{x} \\pm 1.96\\,\\frac{s}{\\sqrt{n}}$.")
print()
print("| Channel | Orders | Average amount ($) |")
print("|:--------|-------:|-------------------:|")
for channel, row in by_channel.iterrows():
    print(f"| {channel} | {int(row['count'])} | {num(row['mean'])} |")
print()
print(f"The channel with the highest average order value is **{by_channel['mean'].idxmax()}**.")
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

The file contains **400 orders**. The average amount is **$60.25** (95% confidence interval: from $56.52 to $63.97), and the median **$51.00**.

The interval is computed as $\bar{x} \pm 1.96\,\frac{s}{\sqrt{n}}$.

| Channel | Orders | Average amount ($) |
|:--------|-------:|-------------------:|
| Shop | 114 | 74.81 |
| Social | 138 | 49.01 |
| Website | 148 | 59.50 |

The channel with the highest average order value is **Shop**.
```

(The double backslashes `\\` in the program are Python escapes that produce a single backslash `\` in the LaTeX formula.) **Pandoc** converts the Markdown to HTML, to plain text, to PDF:

```bash
pandoc --standalone --mathml reports/sales-report.md -o reports/sales-report.html
pandoc reports/sales-report.md -t plain | head -n 14
pandoc reports/sales-report.md -o reports/sales-report.pdf --pdf-engine=xelatex
head -c 5 reports/sales-report.pdf; echo
```
<!--output-->
```text
[WARNING] Could not convert TeX math \bar{x} \pm 1.96\,\frac{s}{\sqrt{n}}, rendering as TeX
The file contains 400 orders. The average amount is $60.25 (95%
confidence interval: from $56.52 to $63.97), and the median $51.00.

The interval is computed as $\bar{x} \pm 1.96\,\frac{s}{\sqrt{n}}$.

  Channel     Orders   Average amount ($)
  --------- -------- --------------------
  Shop           114                74.81
  Social         138                49.01
  Website        148                59.50

The channel with the highest average order value is Shop.
%PDF-
```

Pandoc **warns** (`[WARNING]`) that it cannot write a fraction in plain text and leaves the formula in LaTeX: this is normal. The first five bytes of the PDF are `%PDF-`, the signature of the format. **`make`: redo only what has changed.** In a `Makefile`, we describe rules of the form *target: dependencies*, followed by the command; `make` compares the modification dates. (The commands must be indented with a **real tab**; we write `<TAB>`, then a `sed` replaces it.)

```bash
cat > Makefile <<'END'
.PHONY: all clean

all: reports/sales-report.html

reports/sales-report.md: data/orders.csv src/make_report.py
<TAB>python src/make_report.py data/orders.csv > $@

reports/sales-report.html: reports/sales-report.md
<TAB>pandoc --standalone --mathml $< -o $@

clean:
<TAB>rm -f reports/sales-report.md reports/sales-report.html
END
sed -i 's/^<TAB>/\t/' Makefile
make clean
make
echo "--- second call, nothing has changed ---"
make
echo "--- we touch the data file ---"
touch data/orders.csv
make
```
<!--output-->
```text
rm -f reports/sales-report.md reports/sales-report.html
python src/make_report.py data/orders.csv > reports/sales-report.md
pandoc --standalone --mathml reports/sales-report.md -o reports/sales-report.html
--- second call, nothing has changed ---
make: Nothing to be done for 'all'.
--- we touch the data file ---
python src/make_report.py data/orders.csv > reports/sales-report.md
pandoc --standalone --mathml reports/sales-report.md -o reports/sales-report.html
```

In the commands, `$@` stands for the target, `$<` for the first dependency. The first `make` redoes **both** steps, the second answers that there is **nothing to do**, and when we "touch" the data, both steps run again. **A checksum of the data.** We compute the one for `orders.csv`, we note it, and anyone can verify it; a typo sets off the alarm before the analysis even starts.

```bash
sha256sum data/orders.csv > data/CHECKSUMS.sha256
cat data/CHECKSUMS.sha256
sha256sum -c data/CHECKSUMS.sha256
echo "--- a typo slips into the file ---"
sed -i '2s/44.8/448.0/' data/orders.csv
sha256sum -c data/CHECKSUMS.sha256 || echo "ALERT: the data has been modified"
sed -i '2s/448.0/44.8/' data/orders.csv
sha256sum -c data/CHECKSUMS.sha256
```
<!--output-->
```text
2826b2c5607f43d658fedee31515126093c26597979087f8aba5e5ebb483e70b  data/orders.csv
data/orders.csv: OK
--- a typo slips into the file ---
data/orders.csv: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
ALERT: the data has been modified
data/orders.csv: OK
```

**Going further.** Add a `check` target to the `Makefile` that verifies the checksum of the data, and make the report depend on that target: `make` must then refuse to build a report on altered data.

### Application 6.11 — R Markdown and LaTeX

**Goal.** Compile a real R Markdown dynamic document (the text and the numbers are born of the same code), then a tiny LaTeX document. *Sections of the book: 6.5.6 and 6.5.7.*

R Markdown mixes Markdown text and code blocks. Since the format uses the same triple backticks as this workbook, we write the blocks with tildes `~~~`, and a `sed` replaces them before compilation. The document computes the average satisfaction for delivered orders, separating fast deliveries (3 days or less) from the others.

```bash
mkdir -p ~/workshop/rmd-study
cd ~/workshop/rmd-study
cp "$DATA/orders.csv" .
cat > report.Rmd <<'END'
---
title: "Satisfaction of the shop's customers"
output: html_document
---

Here is the link between the delivery time and the satisfaction score.

~~~{r}
d <- read.csv("orders.csv")
d <- d[d$channel != "Shop", ]        # keep only the delivered orders
tapply(d$satisfaction, d$delivery_days <= 3, mean)
~~~

The average satisfaction for delivered orders is **`r round(mean(d$satisfaction), 2)`**
over `r nrow(d)` orders.
END
sed -i 's/^~~~{r}$/```{r}/; s/^~~~$/```/' report.Rmd
Rscript -e 'rmarkdown::render("report.Rmd", quiet = TRUE)'
ls
pandoc report.html -t plain
```
<!--output-->
```text
orders.csv
report.Rmd
report.html
Satisfaction of the shop’s customers

Here is the link between the delivery time and the satisfaction score.

    d <- read.csv("orders.csv")
    d <- d[d$channel != "Shop", ]        # keep only the delivered orders
    tapply(d$satisfaction, d$delivery_days <= 3, mean)

    ##    FALSE     TRUE 
    ## 3.631313 4.034091

The average satisfaction for delivered orders is 3.76 over 286 orders.
```

The number in the text (the expression `r round(…)` written between backticks, in the middle of the sentence) is **computed** at compile time, and the code block is run with its output inserted below it (the `##` lines). `FALSE` corresponds to deliveries of more than 3 days, `TRUE` to deliveries of 3 days or less: customers served quickly are more satisfied. Notice one detail: in the block, R shows the means with six decimals, whereas our Python report in application 6.10 kept two thanks to its `num()` function. **LaTeX** is the language that formats the book's formulas. Let us compile a tiny document:

```bash
mkdir -p ~/workshop/mini-latex
cd ~/workshop/mini-latex
cat > mini.tex <<'END'
\documentclass{article}
\usepackage{fontspec}
\usepackage{amsmath}
\usepackage[english]{babel}
\begin{document}
\section*{Confidence interval}
For a sample of size $n$, with mean $\bar{x}$ and standard deviation $s$,
the 95\% confidence interval for the mean is
\[
  \bar{x} \;\pm\; 1.96\,\frac{s}{\sqrt{n}} .
\]
\end{document}
END
xelatex -interaction=nonstopmode -halt-on-error mini.tex > compilation.log 2>&1
echo "exit code: $?"
head -c 5 mini.pdf; echo
```
<!--output-->
```text
exit code: 0
%PDF-
```

Exit code 0 indicates that the compilation succeeded, and `mini.pdf` does start with `%PDF-`. If an error occurs (a forgotten brace), `xelatex` stops and the reason is in `compilation.log`. **Going further.** Add the formula of the sample standard deviation to the LaTeX document, then deliberately provoke an error (one brace missing) and find it in the log.

## Exercises

> 🧭 First try on your own (typing the commands in a real terminal!), then check, and only after that read the solution. ⭐ = direct application, ⭐⭐ = reasoning, ⭐⭐⭐ = synthesis. The exercises use a fresh working folder, `~/workshop/exercises`, and the file `orders.csv`.

### Exercise 6.1 ⭐ — Finding your way around (section 6.3)

Create the folder `shop-project` containing two subfolders, `data` and `src`, copy `orders.csv` there (into `data`), then (a) display the tree you created, (b) display the **last three** lines of the file, (c) count its lines.

### Exercise 6.2 ⭐ — Pipes (section 6.3)

How many orders received each of the satisfaction scores (1 to 5)? Answer with **a single line** of commands chained with pipes, then check with pandas.

### Exercise 6.3 ⭐ — First steps with Git (section 6.1)

In a new repository `journal`, create a file `notes.txt` containing the line "Hypothesis: Social orders are smaller." and record it (commit 1). Add a second line "Test to do: compare the averages by channel." and record it (commit 2). Then, by accident, you delete `notes.txt` with `rm`. Get it back **without redoing it by hand**, then display the history with one line per commit.

### Exercise 6.4 ⭐⭐ — awk (section 6.3)

For each channel, compute the **percentage of orders rated 4 or 5** (column `satisfaction`), with `awk`. Check with pandas.

### Exercise 6.5 ⭐⭐ — Conflict (section 6.1)

A file `params.txt` contains the line `threshold=50`. On a branch `cautious`, you change the value to `threshold=40`; on `main`, your colleague changes it to `threshold=60`. Merge `cautious` into `main`. What happens? Resolve the conflict by keeping the **higher** value, and finish the merge.

### Exercise 6.6 ⭐⭐ — Hidden state (section 6.2)

A notebook contains, from top to bottom, the following five cells: (A) `n = 100`; (B) `rate = 0.19`; (C) `tax = n * rate`; (D) `n = 200`; (E) `print(tax)`. The owner runs them in the order **A, B, D, C, E** (she ran D before C). (a) What does E display? (b) What would E display after "Restart & Run All"? (c) What do you conclude?

### Exercise 6.7 ⭐⭐ — Environment (section 6.3)

Create a virtual environment `env-a`, install `tabulate==0.8.9` in it and record the versions in `requirements.txt`. Then, in a second environment `env-b`, rebuild **exactly the same** libraries from this file alone, and prove that they are identical.

### Exercise 6.8 ⭐⭐ — Shell script (section 6.4)

Write a script `count.sh` that takes **two arguments**, a CSV file and a column number, and displays the number of occurrences of each value in that column (without the header). It must stop with a message and a nonzero error code if it is given the wrong number of arguments or a file that does not exist. Test it on column 1, then on column 4.

### Exercise 6.9 ⭐⭐⭐ — Makefile (section 6.5)

Write a `Makefile` whose target `summary.txt` depends on `orders.csv` and on the script `summary.py`, and which builds it with `python summary.py orders.csv > summary.txt`. Show that: (a) a first `make` builds the target, (b) a second one does nothing, (c) modifying the script (its modification date) triggers the build again, (d) modifying an **unrelated** file (`README.txt`) does not trigger it.

### Exercise 6.10 ⭐⭐⭐ — Synthesis: a reproducible project (section 6.5)

Set up a mini-project "sales report" that brings the whole chapter together: Git repository with `.gitignore`, data, report script, `Makefile`, `sha256` checksum of the data, a commit tagged `v1.0`. Demonstrate its reproducibility: **clone** the repository into another folder, verify the checksum of the data, run `make`, and prove that the report obtained is **identical byte for byte** to the original.

## Solutions

### Solution 6.1

`mkdir -p` creates the nested folders in one go (and the braces create two of them); `find` displays the tree; `tail -n 3` and `wc -l` answer (b) and (c).

```bash
mkdir -p ~/workshop/exercises
cd ~/workshop/exercises
mkdir -p shop-project/{data,src}
cp "$DATA/orders.csv" shop-project/data/
find shop-project | sort
tail -n 3 shop-project/data/orders.csv
wc -l shop-project/data/orders.csv
```
<!--output-->
```text
shop-project
shop-project/data
shop-project/data/orders.csv
shop-project/src
Website,62.6,4,3
Social,37.5,3,4
Website,31.4,4,4
401 shop-project/data/orders.csv
```

The file has 401 lines: 400 orders plus the header.

### Solution 6.2

The score is in the 4th column. We remove the header (`tail -n +2`), extract the column (`cut`), **sort** (essential before `uniq`), then count the groups (`uniq -c`):

```bash
cd ~/workshop/exercises/shop-project/data
tail -n +2 orders.csv | cut -d, -f4 | sort -n | uniq -c
```
<!--output-->
```text
      1 1
     15 2
     85 3
    195 4
    104 5
```

Check with pandas (we expect the same result):

```python
import pandas as pd
df = pd.read_csv("data/orders.csv")
print(df["satisfaction"].value_counts().sort_index())
```
<!--output-->
```text
satisfaction
1      1
2     15
3     85
4    195
5    104
Name: count, dtype: int64
```

Both methods give the same counts: a score of 4 is the most frequent, and very low scores are rare (a single score of 1), which is consistent with an average satisfaction close to 4 (3.96). The total is indeed 400.

### Solution 6.3

`git restore` brings a deleted or modified file back to its state at the last commit. Since our `rm` deleted the file **without** the deletion being recorded, it is the right command:

```bash
cd ~/workshop/exercises
mkdir journal
cd journal
git init -q
echo "Hypothesis: Social orders are smaller." > notes.txt
git add notes.txt
git commit -q -m "First hypothesis"
echo "Test to do: compare the averages by channel." >> notes.txt
git commit -q -am "Add the test to do"
rm notes.txt
ls
git restore notes.txt
cat notes.txt
git log --oneline
```
<!--output-->
```text
Hypothesis: Social orders are smaller.
Test to do: compare the averages by channel.
6de01d2 Add the test to do
82331b4 First hypothesis
```

After the `rm`, `ls` displays nothing (the file is gone); after `git restore`, the file is back with **both its lines**, because they were in the last commit. All this was possible because we had recorded our work: a file that was never committed would have been lost.

### Solution 6.4

For each channel, we count the total number of orders (`n`) and the number of orders rated 4 or 5 (`good`); at the end, we display the percentage. (In `awk`, an array cell that was never used is worth 0, so `good[c]` works even if a channel has no good score.)

```bash
cd ~/workshop/exercises/shop-project/data
awk -F, 'NR > 1 { n[$1]++; if ($4 >= 4) good[$1]++ }
         END { for (c in n) printf "%-10s %.1f%%\n", c, 100 * good[c] / n[c] }' orders.csv | sort
```
<!--output-->
```text
Shop       95.6%
Social     63.0%
Website    69.6%
```

And the check with pandas:

```python
satisfied = (df["satisfaction"] >= 4).groupby(df["channel"]).mean() * 100
print(satisfied.round(1))
```
<!--output-->
```text
channel
Shop       95.6
Social     63.0
Website    69.6
Name: satisfaction, dtype: float64
```

The two approaches agree. The **shop's** customers are the most satisfied: no delivery time, so no penalty (see how the dataset is built in 3.1.2, where the score goes down as the delivery time goes up).

### Solution 6.5

The two branches changed **the same line**: Git cannot choose, so it reports a conflict. We edit the file to keep `threshold=60`, declare the conflict resolved with `git add`, then finish with a commit.

```bash
cd ~/workshop/exercises
mkdir conflict
cd conflict
git init -q
echo "threshold=50" > params.txt
git add params.txt
git commit -q -m "Initial parameter"
git switch -q -c cautious
echo "threshold=40" > params.txt
git commit -q -am "Cautious threshold"
git switch -q main
echo "threshold=60" > params.txt
git commit -q -am "Ambitious threshold"
git merge --no-edit cautious
echo "----- file in conflict -----"
cat params.txt
```
<!--output-->
```text
Auto-merging params.txt
CONFLICT (content): Merge conflict in params.txt
Automatic merge failed; fix conflicts and then commit the result.
----- file in conflict -----
<<<<<<< HEAD
threshold=60
=======
threshold=40
>>>>>>> cautious
```

The file now contains the markers `<<<<<<<`, `=======` and `>>>>>>>` around the two versions. We resolve the conflict by writing the value we want (here we rewrite it directly, which amounts to deleting the markers and the line `threshold=40`):

```bash
echo "threshold=60" > params.txt
git add params.txt
git commit -q --no-edit
git log --oneline --graph
cat params.txt
```
<!--output-->
```text
*   f064400 Merge branch 'cautious'
|\  
| * e4ecc0e Cautious threshold
* | 02f91c5 Ambitious threshold
|/  
* 5ff83b9 Initial parameter
threshold=60
```

The graph clearly shows the **merge** of two lines of work into one commit with two parents. In a real project, do not forget to **run the code again** before you validate.

### Solution 6.6

We simulate the kernel with a dictionary, as in application 6.5. The key point is the **order in which cells are run**, not the order in which they are written:

```python
def play(order):
    memory = {}
    cells = {"A": "n = 100", "B": "rate = 0.19", "C": "tax = n * rate",
             "D": "n = 200", "E": "print(round(tax, 2))"}
    for name in order:
        exec(cells[name], memory)

print("(a) order A, B, D, C, E:", end=" ")
play("ABDCE")
print("(b) Restart & Run All (A, B, C, D, E):", end=" ")
play("ABCDE")
```
<!--output-->
```text
(a) order A, B, D, C, E: 38.0
(b) Restart & Run All (A, B, C, D, E): 19.0
```

(a) In the order actually played, `n` is already 200 when C computes the tax: E displays $200\times0.19=38$. (b) In the order of the file, C is run while `n` is still 100: E displays $100\times0.19=19$. (c) The **same notebook** gives two different results depending on the order of execution: the number the owner saw on screen (38) is not the one that anybody who opens the file and runs everything will get (19). This is exactly the hidden state: **always** restart and run everything before trusting a result. (A careful look at the notebook's logic would also say that cell D, placed *after* C but changing `n`, is probably in the wrong place.)

### Solution 6.7

We create the first environment, install the exact version requested in it, then pin; the second environment is rebuilt solely from `requirements.txt`.

```bash
cd ~/workshop/exercises
mkdir env-demo
cd env-demo
python -m venv env-a
env-a/bin/pip install --quiet "tabulate==0.8.9" 2>&1 | grep -v -i -E "notice|warning"
env-a/bin/pip freeze > requirements.txt
cat requirements.txt
python -m venv env-b
env-b/bin/pip install --quiet -r requirements.txt 2>&1 | grep -v -i -E "notice|warning"
env-b/bin/pip freeze > freeze-b.txt
cmp requirements.txt freeze-b.txt && echo "the two environments are identical"
```
<!--output-->
```text
tabulate==0.8.9
the two environments are identical
```

The `cmp` command compares two files byte by byte and says nothing if they are identical; our `&& echo` then confirms the success. (We call `env-a/bin/pip` directly instead of activating the environment: it is strictly equivalent.)

### Solution 6.8

The script checks its arguments (`$#`) and that the file exists (`-f`), then chains the tools of application 6.6: `tail` (remove the header), `cut` (extract the column), `sort`, `uniq -c`.

```bash
cd ~/workshop/exercises/shop-project
cat > src/count.sh <<'END'
#!/usr/bin/env bash
# count.sh: count of each value in one column of a CSV
# usage: bash src/count.sh file.csv column_number
set -euo pipefail
if [ "$#" -ne 2 ]; then
    echo "usage: $0 file.csv column_number" >&2
    exit 2
fi
if [ ! -f "$1" ]; then
    echo "file not found: $1" >&2
    exit 1
fi
tail -n +2 "$1" | cut -d, -f"$2" | sort | uniq -c
END
echo "--- column 1 (channel) ---"
bash src/count.sh data/orders.csv 1
echo "--- column 4 (satisfaction) ---"
bash src/count.sh data/orders.csv 4
echo "--- errors ---"
bash src/count.sh data/orders.csv; echo "code: $?"
bash src/count.sh missing.csv 1; echo "code: $?"
```
<!--output-->
```text
--- column 1 (channel) ---
    114 Shop
    138 Social
    148 Website
--- column 4 (satisfaction) ---
      1 1
     15 2
     85 3
    195 4
    104 5
--- errors ---
usage: src/count.sh file.csv column_number
code: 2
file not found: missing.csv
code: 1
```

The counts for column 4 are those of exercise 6.2, and those for column 1 match the counts by channel. The two faulty calls display their message and return codes **2** (incorrect usage) and **1** (missing file), as agreed.

### Solution 6.9

The `Makefile` describes how `summary.txt` depends on its two sources. The script `summary.py` is written here in a few lines so that the exercise stands on its own; for the tab, we use the `<TAB>` substitution again.

```bash
cd ~/workshop/exercises
mkdir make-demo
cd make-demo
cp "$DATA/orders.csv" .
cat > summary.py <<'END'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1])
print(f"{len(df)} rows, {df.shape[1]} columns")
print(df.describe().loc[["mean", "min", "max"]].round(2))
END
echo "Reading notes" > README.txt
cat > Makefile <<'END'
summary.txt: orders.csv summary.py
<TAB>python summary.py orders.csv > summary.txt
END
sed -i 's/^<TAB>/\t/' Makefile
```

```bash
echo "--- (a) first make ---"
make
echo "--- (b) second make ---"
make
echo "--- (c) we touch summary.py ---"
touch summary.py
make
echo "--- (d) we touch README.txt ---"
touch README.txt
make
cat summary.txt
```
<!--output-->
```text
--- (a) first make ---
python summary.py orders.csv > summary.txt
--- (b) second make ---
make: 'summary.txt' is up to date.
--- (c) we touch summary.py ---
python summary.py orders.csv > summary.txt
--- (d) we touch README.txt ---
make: 'summary.txt' is up to date.
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
min     8.60           0.00          1.00
max   255.70          13.00          5.00
```

(a) The first `make` runs the command; (b) the second answers that the target is already up to date; (c) when the script's date changes, `make` detects that the dependency is more recent than the target and **rebuilds**; (d) `README.txt` is not a dependency: `make` does not react to it. Only what is **declared** as a dependency triggers a rebuild, hence the importance of **listing all** the sources in the rule.

### Solution 6.10

This is the chapter's synthesis project. We build it step by step, then **clone** it to replay it elsewhere. First the project, with its report script (very simple, it writes neither a date nor a random value), its `Makefile` and the checksum of the data:

```bash
cd ~/workshop/exercises
mkdir reproducible-sales
cd reproducible-sales
git init -q
mkdir data src reports
cp "$DATA/orders.csv" data/
sha256sum data/orders.csv > data/CHECKSUMS.sha256
cat > src/report.py <<'END'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1])
print("# Sales report")
print()
print(f"- Orders: {len(df)}")
print(f"- Average amount: ${df['amount'].mean():.2f}")
print(f"- Average satisfaction: {df['satisfaction'].mean():.2f} / 5")
END
```

We add the `Makefile`, a `.gitignore` and a `README`, then build the report.

```bash
cat > Makefile <<'END'
reports/report.md: data/orders.csv src/report.py
<TAB>python src/report.py data/orders.csv > $@
END
sed -i 's/^<TAB>/\t/' Makefile
printf '.venv/\n__pycache__/\n*.env\n' > .gitignore
printf 'To reproduce everything: sha256sum -c data/CHECKSUMS.sha256 && make\n' > README.md
make
cat reports/report.md
```
<!--output-->
```text
python src/report.py data/orders.csv > reports/report.md
# Sales report

- Orders: 400
- Average amount: $60.25
- Average satisfaction: 3.96 / 5
```

Then we record in Git: the **report produced** is versioned here too so that we can compare it, but in practice you version only the sources (6.1.11). We put on the tag `v1.0`:

```bash
git add .
git commit -q -m "Reproducible report project"
git tag -a v1.0 -m "Delivered version"
git log --oneline
git status --short
```
<!--output-->
```text
2f2edef Reproducible report project
```

Nothing is left "pending" (`git status` is empty). Now for the **proof**: a colleague clones the repository into a brand-new folder, checks the integrity of the data, rebuilds the report (after deleting the cloned one, to be sure that `make` builds it again), and compares:

```bash
cd ~/workshop/exercises
git clone -q reproducible-sales colleague
cd colleague
git checkout -q v1.0
sha256sum -c data/CHECKSUMS.sha256
rm reports/report.md
make
cmp reports/report.md ../reproducible-sales/reports/report.md && echo "identical reports, byte for byte"
```
<!--output-->
```text
data/orders.csv: OK
python src/report.py data/orders.csv > reports/report.md
identical reports, byte for byte
```

The data is intact (`OK`), the report was rebuilt by `make`, and the `cmp` comparison confirms that it is **identical** to the original. This is the operational definition of reproducibility: *a third party, in a fresh folder, gets exactly the same result with one command*. Each element of the chapter played its part: Git (the code and its versions), the `.gitignore`, the `Makefile`, the checksum of the data, and, for the environment, the `requirements.txt` that you would add in a real project.
