# Chapter 12: ➕ HR Analytics

> "Behind every row of this table, there is someone who might read it."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not rely on it. It applies the tools of chapters 1 to 3 (confidence intervals, comparisons, regression) to questions about **people**, with one peculiarity: being allowed to compute something says nothing about being **entitled to conclude from it**, or to share it.

The owner of the shop writes to you after the departure of a shop assistant who had been there for seven years: "*I have been losing employees for a few years. Is it a matter of pay, of overtime, or something else? And while we are at it: are my teams paid fairly?*"

These are the questions where an analyst has the most power and the most responsibility. Power, because figures on departures or salaries influence decisions that affect people. Responsibility, because these figures are **fragile** (the headcounts are small), **sensitive** (pay, gender, health), and **easy to misuse** (a "departure risk score" can become a surveillance tool). This chapter therefore does two things at once: it gives you the tools of HR analytics (turnover rate, absenteeism, survival curves, pay gaps, departure models), and it teaches you to **say what these tools do not allow you to conclude**.

Three ideas organize it. The first is that **uncertainty is the rule**: with about fifty people and about twenty departures in five years, a turnover rate is surrounded by a wide interval, and comparing two teams almost always means comparing noise. The second is that **an adjusted gap is not an explanation**: for the same job and the same tenure, a pay gap between women and men may remain; it signals a question, it neither proves nor disproves discrimination. The third is that **predicting is not deciding**: a departure model built on twenty events predicts nothing useful, and even with more data, using it on people raises ethical questions before it raises technical ones.

> ⚠️ **What this chapter is not.** It is neither legal advice nor a course in human resources management. The rules on employee data (what may be collected, kept, and published, and what people may ask for) depend on the country and the sector: we talk about **common principles** and refer you, for your own case, to the people in charge (the legal department, the data protection officer, the employee representatives).

## The path through this chapter

Each section answers part of the owner's message.

| Section | Question | Central idea |
|---|------|------------|
| 12.1 | How many people leave, how much absence is there, and how long do people stay? | Turnover rate with an exact interval, absenteeism, survival curve; caution with small headcounts |
| 12.2 | Are salaries fair? | Raw gap and adjusted gap, compa-ratio; what you can and cannot conclude; do not publish small groups |
| 12.3 | Can departures be predicted? Should they be? | A logistic model, its honest performance, the missing power; the ethical limits |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/analysis_data_a3.py`): the shop, its employees, and their departures are fictional. No identifier refers to a real person, and we know the **built-in truth**, which we will reveal along the way (sections 12.2.4 and 12.3.4).

- `employee_years.csv`: **245 employee-year rows** (2021 to 2025) with the job, site, gender, tenure, monthly gross salary, overtime hours per month, absence days, annual rating, a promotion flag, and a flag for leaving during the year.
- `departures.csv`: the **20 departures** (date and reason).
- `employees.csv`: the **64 employees** (job, site, gender).

A word of honesty: these employees are those of a **group** to which the shop belongs (warehouse and head office included), not just the people paid through the shop's income statement in chapter 9. Above all, the headcounts are **small** (47 to 52 people a year): this is the dominant feature of the whole chapter, and understanding it matters more than any formula.

```python hide
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2
import tools_ch12 as O
setup()

def NUM(k, v, nd=None):
    if nd is not None:
        v = f"{v:,.{nd}f}"
    elif isinstance(v, (int, np.integer)):
        v = f"{int(v):,}"
    print("NUM", k, str(v).replace("-", "−", 1) if str(v).startswith("-") else v)

ey, dep, emp = O.load()
NUM("n_rows", len(ey)); NUM("n_employees", ey["employee_id"].nunique()); NUM("n_departures", int(ey["left_during_year"].sum()))
hc = ey.groupby("year").size()
NUM("hc_min", hc.min()); NUM("hc_max", hc.max())
```
<!--output-->
```text
NUM n_rows 245
NUM n_employees 64
NUM n_departures 20
NUM hc_min 47
NUM hc_max 52
```

The file has 245 rows for 64 employees and **20 departures** over five years; the number of people present during a year ranges from 47 to 52.
