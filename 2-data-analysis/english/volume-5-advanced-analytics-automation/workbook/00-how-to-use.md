# How to use this workbook

> "You do not know whether a pipeline works until you have broken it on purpose."

This workbook is the **companion to the book** of Volume V (*Advanced Analytics and Automation*). The book explains the principles; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises**, and their **solutions**, then the **volume project** (an automated reporting pipeline that feeds a dashboard) and the **self-assessment**. In this volume, most exercises ask you to **write, run, or repair** a piece of a system: a query, a loading step, a check, a model, a report.

## How to work with it

1. **Read the section of the book first.** Every section that continues here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Run it, then break it.** For a pipeline, a check, or a query: make it work, then cause a failure (an empty file, a duplicate, a renamed column) and watch what happens. This is the central habit of the volume.
3. **Write the check before the calculation.** For every number you produce, ask yourself: *by what other route could I find this number?*
4. **Try before you look at the solution.** The questions are grouped in the *Exercises* part, the solutions in the *Solutions* part of the same chapter.
5. **Keep a record.** Write down what you tried and what failed: a log of your attempts is part of the method.

## Numbering and levels

Each chapter of the workbook matches the chapter of the book with the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 1.1: first application of chapter 1 |
| Exercise | `Exercise N.k` | Exercise 1.3: third exercise of chapter 1 |
| Solution | `Solution N.k` | Solution 1.3: solution to exercise 1.3 |

Stars show how difficult an exercise is:

| Level | Meaning |
|---|---|
| ⭐ | direct application of an idea or a technique seen in the section |
| ⭐⭐ | asks you to combine two ideas, or to reason a little |
| ⭐⭐⭐ | calls for some thought, a design choice, or a small experiment |

An exercise names the section of the book it practices, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder: the shop's datasets (Volume III), the fictional insurer and bank (chapter 4), and the small datasets specific to each chapter. They are all **simulated**, with fixed seeds (script `build/risk_data_a5.py`): your results will be identical to the book's. The full catalog is in the section "The Volume's Map, Data, and Environment" of the book. Each chapter of the workbook is **self-contained**: it reloads its data and depends on no other chapter.

> ⚠️ **Paths.** Work from the volume's folder (the one that contains `data/` and `build/`), because the paths are relative. If Python answers `FileNotFoundError`, you are almost always in the wrong folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Caution.** The pipeline exercises write to a temporary folder, never to `data/`. If you adapt an exercise to your own data, work on a **copy**.

## Self-assessment and project

The last chapter of the workbook contains the **volume project**, in steps, and **forty self-assessment questions** with solutions. The project goes back over the skills of the whole volume: modeling, loading, checking, calculating, presenting, scheduling.
