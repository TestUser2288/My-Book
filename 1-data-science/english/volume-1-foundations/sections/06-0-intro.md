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
