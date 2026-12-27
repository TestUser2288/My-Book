# Chapter 7: ➕ Demo Applications

> "A demo is worth a thousand pages: it lets the other person **try**."

> 🧭 **Extra chapter.** This chapter is entirely optional: the volume can be read without it. It is for anyone who wants to put a model **in someone else's hands** (the owner, a colleague, a client) without writing a full web application.

In Volume III, we built a **churn** model: for each customer, the probability that they will not order again within 90 days. That model lives in a notebook, and only the person who wrote it can question it. But the owner has a concrete question: *"What about this customer, who has not ordered anything for ten months and has complained twice? What does it say for her?"*

A **demo application** meets this need: a few sliders, a result, an explanation. In a few dozen lines of Python, we get an interface that can be shown, tested and criticized. This chapter explains how to build one **properly**, that is, by thinking about what users will understand from what they see, and not only about what the code computes.

## The path through this chapter

- **7.1 Why an application?** What a demo is (and what it is not), the principles of an honest interface (inputs, default values, uncertainty, explanation, a human in the loop), and the two ways to make an interface "live": rerun a script or follow a dependency graph.
- **7.2 Streamlit.** An application is a **script that reruns** at every interaction; widgets, session state, layout, forms, cache, and above all **how to test** an application without a browser.
- **7.3 Shiny.** The other model: the **reactive graph**. We build it in miniature, then compare it with Streamlit **by measuring**, counting the computations that are really redone.
- **7.4 From prototype to real use.** Configuration, secrets, privacy, performance, logs, containers, accessibility, licenses, maintenance, and the moment when the application must be replaced by an **API** (chapter 4, sections 4.2 and 4.6).

> 📦 **Data and tools.** The model is the churn model (`data/customers_ml.csv`, a copy of the Volume III dataset): the columns that leak the future (`orders_after_target`) or that reveal the programmed truth (`true_segment`) are excluded, as in Volume III. The daily sales series (`data/daily_sales.csv`) serves as the example for a second screen. The applications are written to a **temporary folder** and run **without a browser** with Streamlit's testing tool; no network access is needed. The data are **simulated**.

> ⚠️ **No screenshots in this chapter.** The environment in which the book is written has no browser: the images that represent screens are **mockups drawn with matplotlib**, and the book says so every time. What is measured, on the other hand (probabilities, numbers of computations, test results), comes from really running the applications.

```python hide
import os, sys, tempfile, shutil, textwrap, warnings, logging, json
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
logging.getLogger("streamlit").setLevel(logging.CRITICAL)
ROOT = os.getcwd()
TMP = tempfile.mkdtemp(prefix="ch7_", dir=os.environ.get("TMPDIR"))
os.environ["APP_DATA"] = os.path.join(ROOT, "data", "customers_ml.csv")
os.environ["APP_SALES"] = os.path.join(ROOT, "data", "daily_sales.csv")
os.environ["CH7_TMP"] = TMP                       # read by the R blocks of section 7.3
sys.path.insert(0, os.path.join(ROOT, "build"))
sys.path.insert(0, TMP)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED
style.setup()

def fmt(x, d=1):
    """Comma for the thousands, d decimals."""
    return f"{x:,.{d}f}"

NUMS = {}
def NUM(name, value, d=1, suffix=""):
    s = fmt(value, d) + suffix
    NUMS[name] = s
    print("NUM", name, s)

def write(name, content):
    """Writes one of the application's files to the temporary folder."""
    path = os.path.join(TMP, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).lstrip("\n"))
    return path
print("temporary folder ready:", os.path.basename(TMP).startswith("ch7_"))
```
<!--output-->
```text
temporary folder ready: True
```
