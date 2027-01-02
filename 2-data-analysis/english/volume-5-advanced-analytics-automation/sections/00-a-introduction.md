# Introduction: From One-Off Analyses to Reproducible Systems

> "A number you cannot reproduce is a number you cannot defend."

## The Monday when you are away

For months, you have prepared the same report for the owner at the start of every month: revenue, margin, late deliveries, stockouts. You export files, clean them, copy formulas, and paste charts into a document. It takes half a day, and it works, **as long as you are the one doing it**.

One Monday, you are on vacation. The logistics manager runs the report in your place, with the file for the **previous** month (the wrong folder). Revenue is off by 8%. Nobody notices: the document is well laid out, the charts look good, and the numbers seem plausible. On Thursday, the owner decides on a restocking order on the strength of that report.

This is not the story of a calculation error. It is the story of a **missing system**: no step checked that the file was the right one, that the month was complete, or that the total looked like the previous month's, and nothing warned anyone that something was wrong. The previous volumes taught you to **find** a correct result and to **show** it. This one teaches you to **produce it reliably, every time, without you**.

> 🧭 **The test.** An analysis is professional when someone else, or you in six months, can **redo** it, **check** it, and **rerun it safely**.

## Seven steps by hand, seven chances to get it wrong

Let us go back to the monthly report, the way it is done by hand.

```python hide
import os, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
sys.path.insert(0, "build")
from style import setup, BLUE, ORANGE, MUTED, INK, INK2, RED
setup()
```

| # | Manual step | How it breaks (without anyone noticing) |
|---|---|---|
| 1 | Download the exports | wrong file, incomplete month, export run before the end of the day |
| 2 | Open them in the spreadsheet | separator, encoding, dates read backward |
| 3 | Clean by hand | a forgotten correction, a row deleted by mistake |
| 4 | Copy last month's formulas | a range shifted by one row |
| 5 | Calculate the metrics | a definition that changes (before tax or with tax?) |
| 6 | Build the charts | an axis that did not update |
| 7 | Send the report | the wrong version, the wrong mailing list |

One simple assumption is enough to measure the risk: suppose that each manual step has a **2%** chance of containing an error, independently of the others.

```python
p_step, n_steps = 0.02, 7
p_report = 1 - (1 - p_step) ** n_steps
p_year = 1 - (1 - p_report) ** 12
print(f"one report: {p_report:.1%} | at least one error in the year: {p_year:.1%}")
```
<!--output-->
```text
one report: 13.2% | at least one error in the year: 81.7%
```

About one report in eight would contain an error, and **more than four years out of five** would have at least one. The 2% figure is an assumption, not a measurement; what it shows is an order of magnitude: **the errors of a manual process add up**, and the longer the process, the less reliable it is. Automation does not make the steps smarter; it makes them **identical every time**, which finally makes it possible to **check** them.

```python hide
fig, ax = plt.subplots(figsize=(10.4, 3.0))
ax.set_xlim(0, 100); ax.set_ylim(0, 30); ax.axis("off")
names = ["Exports", "Spreadsheet", "Cleaning", "Formulas", "Metrics", "Charts", "Sending"]
for i, name in enumerate(names):
    x0 = 0.5 + i * 14.2
    ax.add_patch(FancyBboxPatch((x0, 12), 11.5, 10, boxstyle="round,pad=0.3,rounding_size=1.0", fc="white", ec=BLUE, lw=1.6))
    ax.text(x0 + 5.75, 17, name, ha="center", va="center", fontsize=9.5, color=INK)
    ax.text(x0 + 5.75, 9.3, "?", ha="center", va="center", fontsize=15, color=ORANGE, weight="bold")
    if i < len(names) - 1:
        ax.add_patch(FancyArrowPatch((x0 + 12.0, 17), (x0 + 14.0, 17), arrowstyle="-|>", mutation_scale=10, color=INK2))
ax.text(0.5, 3.3, 'each "?" is a place where nobody checks anything: a 2% error rate per step gives 13.2% for the report (assumption)', fontsize=9, color=MUTED)
fig.savefig("figures/ch00-manual-chain.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figure written")
```
<!--output-->
```text
figure written
```

![The monthly report done by hand: seven steps, each with a question mark, that is, a place where an error can slip through unseen.](figures/ch00-manual-chain.png)

## What changes when the analysis becomes a system

Moving from a one-off analysis to a system does not mean writing more code: it means **adding properties** that a one-off analysis does not need.

| Property | One-off analysis | Reproducible system |
|---|---|---|
| **Reproducible** | "it worked on my computer" | same inputs, same outputs, on any machine |
| **Idempotent** | rerunning duplicates or corrupts | rerunning **adds nothing**: the result is the same |
| **Checked** | we look at whether the number "seems right" | written checks (counts, reconciliation, plausibility) fail loudly |
| **Logged** | "I think it ran" | every run leaves a trace: when, what, how much, why |
| **Scheduled** | someone remembers (or not) | a due date, and a catch-up run if it is missed |
| **Documented** | in the author's head | definitions, diagrams, a person in charge, a procedure for failures |
| **Defined once** | each report recalculates in its own way | a metric is calculated **in one place** and reused |

The last row is the most important one, and it is the reason for the **first chapter** of this volume: as long as every dashboard, every spreadsheet, and every report recalculates revenue in its own way, there will be three different revenues. The solution is to **model the data once** (the warehouse), **load them reliably** (ETL: extract, transform, load), and then build the reports on top.

> 💡 **Intuition.** A reporting system is a production line. You do not inspect every part by hand: you install **checks** at the points where defects appear, and you stop the line when a check fails.

## Three ideas that hold the volume together

1. **One truth, several uses.** The data are modeled and cleaned once; reports, dashboards, and models all read the same source.
2. **Fail loudly.** A pipeline that stays silent when it is wrong is worse than a pipeline that stops: it hands out errors with the authority of a machine.
3. **Predicting is not deciding, and generating is not checking.** Predictive models and assistants built on language models are powerful tools that **need a framework**: a simple baseline to beat, out-of-sample validation, and automatic checks of what they produce.

## Map of the five chapters

The first three chapters form the trunk; chapter 4 applies the method to a specific field, **risk**; chapter 5, which is supplementary, opens onto the use of language models.

| Chapter | Underlying question | What you will be able to do |
|---|---|---|
| **1. Data Warehouses and Modeling** | "How do we get the same number everywhere?" | design a star schema, declare a grain, separate facts and dimensions; ➕ slowly changing dimensions, data marts, cloud warehouses |
| **2. ETL and Workflow Automation** | "How do I make all this run without me?" | load incrementally and idempotently, schedule, log, handle errors; ➕ orchestration tools, APIs, email |
| **3. Introduction to Predictive Analytics** | "What is going to happen, and what should we change?" | build and evaluate a simple model, know when to hand over; ➕ AutoML |
| **4. Risk and Insurance Analytics** | "Is the portfolio getting worse, and how fast?" | claims, portfolio, management reporting; ➕ early warnings, regulatory reporting |
| **➕ 5. Using LLMs for Analysis** | "Can we delegate the queries and the commentary?" | frame and check an assistant: text-to-SQL, synthetic data, reports |
| **Volume project (workbook)** | "The monthly report, without me" | an automated reporting pipeline that feeds a dashboard |

> ✅ **Key takeaways.** An analyst's work does not stop at the result: it stops when the result can be **reproduced, checked, and rerun** by someone else. Automating is not about going faster: it is about becoming **reliable**.
