## 7.2 Streamlit: a script that reruns

Streamlit turns a Python script into a web application. Its principle fits in one sentence: **at every user interaction, the script is run again from top to bottom**. Everything else (widgets, state, cache, forms) is an answer to the consequences of this choice. This section presents these ideas on the churn application of section 7.1, then shows how to **test it without a browser**.

```python hide
from streamlit.testing.v1 import AppTest
app_path = os.path.join(TMP, "app_churn.py")
src_app = open(app_path, encoding="utf-8").read().splitlines()

def excerpt(source, marker, n):
    """Prints n lines of the application, starting from the first line that contains `marker`."""
    lines = source if isinstance(source, list) else open(os.path.join(TMP, source), encoding="utf-8").read().splitlines()
    i = next(k for k, l in enumerate(lines) if marker in l)
    print("\n".join(lines[i:i + n]))

write("app_state.py", '''
    import os, sys
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    counters.runs += 1
    if "history" not in st.session_state:
        st.session_state.history = []
    with st.form("simulation"):
        rec = st.slider("Recency", 0, 365, 60, key="rec")
        submitted = st.form_submit_button("Compute")
    if submitted:
        st.session_state.history.append(rec)
    st.write("Simulations:", st.session_state.history)
    if st.button("Clear", key="clear"):
        st.session_state.history = []
        st.rerun()
''')
write("app_bounds.py", '''
    import streamlit as st
    n = st.number_input("Orders", 0, 60, 3, key="n")
    sat = st.slider("Satisfaction", 1.0, 5.0, 4.0, 0.1, key="s")
    if sat < 2 and n > 20:
        st.warning("Implausible combination: check the values.")
        st.stop()
    st.write("ok", n, sat)
''')
write("app_cache.py", '''
    import streamlit as st

    @st.cache_data
    def copied():
        return {"list": [1, 2, 3]}

    @st.cache_resource
    def shared():
        return {"list": [1, 2, 3]}

    a, b = copied(), shared()
    a["list"].append(99)
    b["list"].append(99)
    st.write("cache_data:", len(copied()["list"]), "| cache_resource:", len(shared()["list"]))
''')
write("app_secret.py", '''
    import streamlit as st
    key = st.secrets["API_KEY"]
    st.write("key of length", len(key))
''')
write("app_pipeline.py", '''
    import os, sys
    import pandas as pd
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    cache = st.cache_data if os.environ.get("WITH_CACHE") == "1" else (lambda f: f)

    @cache
    def load(path):
        counters.steps["load"] += 1
        return pd.read_csv(path, parse_dates=["date"])

    @cache
    def filter_year(d, year):
        counters.steps["filter"] += 1
        return d[d["date"].dt.year == year]

    @cache
    def aggregate(d):
        counters.steps["aggregate"] += 1
        return d.set_index("date")["sales"].resample("W").sum()

    year = st.selectbox("Year", [2023, 2024, 2025], index=2, key="year")
    window = st.slider("Smoothing (weeks)", 1, 12, 4, key="window")
    s = aggregate(filter_year(load(os.environ["APP_SALES"]), year))
    counters.steps["smooth"] += 1
    st.line_chart(s.rolling(window, min_periods=1).mean())
''')
# churn application WITHOUT a cache, to count the trainings
write("app_churn_no_cache.py", open(app_path, encoding="utf-8").read().replace("@st.cache_resource\n", ""))
import counters
```

### 7.2.1 The script is the application

Here is the top of the churn application: the whole application fits in a few dozen lines, which you will find step by step in the workbook (application 7.1).

```python hide-code
excerpt(src_app, "st.title", 9)
```
<!--output-->
```text
st.title("Churn risk within 90 days")
M = load(os.environ["APP_DATA"])
with st.sidebar:
    rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
    nb = st.number_input("Orders over 12 months", 0, 60, 3, key="orders")
    sat_na = st.checkbox("Satisfaction not available", key="sat_na")
    sat = st.slider("Average satisfaction", 1.0, 5.0, 4.0, 0.1, key="satisfaction", disabled=sat_na)
    tick = st.number_input("Support tickets (12 months)", 0, 20, 0, key="tickets")
    loy = st.checkbox("Loyalty program", key="loyalty")
```

A few remarks. The lines run **in order**, as in any script: `st.title` draws a title, `st.slider` draws a slider **and returns its current value** (here `rec`), `st.metric` displays a result. There is no callback function to write, and no HTML page: we describe the screen by running it. When the user moves a slider, the browser sends the new value to the server, which **runs the whole script again**; `st.slider` then returns the new value and the rest follows.

This model has a huge advantage: **you reason about it as about an ordinary script**. It has a consequence to keep in mind: anything expensive (reading a file, training a model, querying a database) would be redone at every interaction. In our application, training the model each time a slider moves would be absurd; this is what the cache is for, below.

### 7.2.2 Widgets, keys and session state

Each widget (slider, checkbox, drop-down list, button) returns a value. Two important points.

- **The key (`key`).** Giving a widget a key (`key="recency"`) provides it with a stable identifier: we can find it again in the tests, and two identical widgets are not confused. Without a key, Streamlit (according to its documentation) makes one from the label and the parameters: changing the label amounts to creating *another* widget, which starts again from its default value.
- **A button is "true" for a single rerun only.** `st.button` returns `True` for the run that follows the click, then `False` from the next interaction on. To **keep a piece of information** from one rerun to the next (a history of simulations, a cart), we use the **session state**: `st.session_state`, a dictionary specific to each user that survives reruns (but **not** a page refresh).

```python hide-code
at_s = AppTest.from_file(os.path.join(TMP, "app_state.py"), default_timeout=60).run()
traces = [("start", list(at_s.session_state.history), counters.runs)]
for rec in (200, 30):
    at_s.slider(key="rec").set_value(rec)
    at_s.button[0].click().run()
    traces.append((f'recency {rec} then "Compute"', list(at_s.session_state.history), counters.runs))
at_s.button(key="clear").click().run()
traces.append(('"Clear"', list(at_s.session_state.history), counters.runs))
print(pd.DataFrame(traces, columns=["action", "history", "script runs"]).to_string(index=False))
```
<!--output-->
```text
                    action   history  script runs
                     start        []            1
recency 200 then "Compute"     [200]            2
 recency 30 then "Compute" [200, 30]            3
                   "Clear"        []            5
```

```python hide
NUM("total_runs", counters.runs, 0)
```
<!--output-->
```text
NUM total_runs 5
```

The trace above, produced by the small application `app_state.py` (a form and a button that clears the history), shows both phenomena: the history **accumulates** from one rerun to the next thanks to `session_state`, and the script ran 5 times for the start and three interactions (the "Clear" button causes two runs, one for the click and the other for the explicit `st.rerun()`).

### 7.2.3 Layout and forms

The layout is described with **containers** that we write into: `st.sidebar` (the side panel for the inputs), `st.columns` (columns side by side), `st.tabs` (tabs), `st.expander` (a collapsible area). The code of the churn application places the inputs in `with st.sidebar:` and the results in the main area: there is no need to know HTML.

A **form** (`st.form`) groups several widgets and a submit button. According to the Streamlit documentation, the changes made inside a form **trigger no rerun** until the submit button is clicked: this is useful when the computation is heavy and the user must set several parameters before launching it. *(This behavior depends on the browser: the testing tool we are about to use does not reproduce it, so we have not measured it here.)*

> 💡 **When should you use a form?** If moving a slider launches a computation of several seconds, the application seems frozen at every move. A form lets the user set all the parameters, then launch the computation **only once**.

### 7.2.4 The cache: do not redo what does not change

Streamlit offers two caches, which meet two different needs.

| | `st.cache_data` | `st.cache_resource` |
|---|---|---|
| **For what?** | **data**: a DataFrame, the result of a computation | **resources**: a model, a connection |
| **What you get back** | a **copy** at every call | **the same object** at every call |
| **Shared between users?** | yes (the results), but each one receives their own copy | yes, **a single object for everyone** |
| **Pitfall** | recomputes if the arguments change | modifying the object modifies it for everyone |

The "copy" and "same object" row of the table is measured below; the sharing between users is as described in the documentation, and we have not measured it with several sessions.

The cache key is computed from the function's **arguments**: same arguments, same cached result; different arguments, new computation. We are going to measure what this changes, first on the model of the churn application: by removing `@st.cache_resource` from it, we count how many trainings take place for the start and three slider moves.

```python hide
def measure_trainings(file):
    counters.trainings = 0
    a = AppTest.from_file(os.path.join(TMP, file), default_timeout=120).run()
    for v in (300, 150, 60):
        a.slider(key="recency").set_value(v).run()
    assert not a.exception
    return counters.trainings
train_with = measure_trainings("app_churn.py")
train_without = measure_trainings("app_churn_no_cache.py")
NUM("train_with", train_with, 0)
NUM("train_without", train_without, 0)
```
<!--output-->
```text
NUM train_with 1
NUM train_without 4
```

With `@st.cache_resource`, the model is trained **once** for four runs of the script; without it, **4 times**. For a model of 120 trees on 8,400 customers, the extra cost is of the order of a tenth of a second per interaction on the machine used to write this book (section 7.4.3); for a real model, it is counted in seconds or minutes, and the application seems frozen at every click.

Second measurement, on a small **sales** application with four steps (load the file, filter on the year, aggregate by week, smooth). We launch it, move the smoothing slider three times, then change the year; at each interaction, we record the steps that really ran.

```python hide
STEPS = ["load", "filter", "aggregate", "smooth"]
def count_steps(with_cache):
    os.environ["WITH_CACHE"] = "1" if with_cache else "0"
    for k in counters.steps: counters.steps[k] = 0
    a = AppTest.from_file(os.path.join(TMP, "app_pipeline.py"), default_timeout=60).run()
    rows, prev = [dict(counters.steps)], dict(counters.steps)
    for action in [("window", 2), ("window", 6), ("window", 9), ("year", 2024)]:
        if action[0] == "window":
            a.slider(key="window").set_value(action[1]).run()
        else:
            a.selectbox(key="year").select(action[1]).run()
        rows.append({k: counters.steps[k] - prev[k] for k in STEPS})
        prev = dict(counters.steps)
    assert not a.exception
    return np.array([[r[k] for k in STEPS] for r in rows])
MEASURES = {"Streamlit without cache": count_steps(False), "Streamlit with cache": count_steps(True)}
INTERACTIONS = ["start", "smoothing 2", "smoothing 6", "smoothing 9", "year 2024"]
NUM("total_without", MEASURES["Streamlit without cache"].sum(), 0)
NUM("total_with", MEASURES["Streamlit with cache"].sum(), 0)
```
<!--output-->
```text
NUM total_without 20
NUM total_with 10
```

```python hide-code
def label(row):
    return ", ".join(e for e, n in zip(STEPS, row) if n) or "none"
tab = pd.DataFrame({name.replace("Streamlit ", ""): [label(r) for r in m] for name, m in MEASURES.items()}, index=INTERACTIONS)
print("Steps run at each interaction")
print(tab.to_string())
```
<!--output-->
```text
Steps run at each interaction
                               without cache                       with cache
start        load, filter, aggregate, smooth  load, filter, aggregate, smooth
smoothing 2  load, filter, aggregate, smooth                           smooth
smoothing 6  load, filter, aggregate, smooth                           smooth
smoothing 9  load, filter, aggregate, smooth                           smooth
year 2024    load, filter, aggregate, smooth        filter, aggregate, smooth
```

Without a cache, each of the five runs redoes **all four steps**: 20 steps in total, even though a single slider moved. With `@st.cache_data` on the first three, only the steps whose **arguments changed** are redone: 10 steps. Moving the smoothing slider now redoes only the smoothing step; changing the year redoes the filtering and the aggregation, but not the loading of the file.

The last subtlety is the **nature** of what the cache returns. Two identical functions, one under `cache_data`, the other under `cache_resource`, each return a dictionary that holds a list of three items; the application adds an item to it, then displays the length of the list it sees when it calls the function again.

```python hide-code
a_c = AppTest.from_file(os.path.join(TMP, "app_cache.py"), default_timeout=60).run()
l1 = a_c.markdown[0].value
a_c.run()
l2 = a_c.markdown[0].value
print("first run :", l1, "\nsecond run:", l2)
```
<!--output-->
```text
first run : cache_data: `3` | cache_resource: `4` 
second run: cache_data: `3` | cache_resource: `5`
```

```python hide
import re as _re
v1 = [int(x) for x in _re.findall(r"`(\d+)`", l1)]
v2 = [int(x) for x in _re.findall(r"`(\d+)`", l2)]
NUM("cd1", v1[0], 0); NUM("cr1", v1[1], 0); NUM("cd2", v2[0], 0); NUM("cr2", v2[1], 0)
```
<!--output-->
```text
NUM cd1 3
NUM cr1 4
NUM cd2 3
NUM cr2 5
```

With `cache_data`, the list always has 3 items (3 again on the next run): each call receives a **copy**, and the modification is lost. With `cache_resource`, the list has 4 items, then 5 on the next run: the modification **accumulates**, because everyone shares the same object.

> ⚠️ **A privacy pitfall.** An object under `cache_resource` is shared between **all the users** of the application. Storing in it anything specific to one user (the values they have just entered, a customer identifier) leaks that information to the next user. What belongs to one person goes in `st.session_state`.

### 7.2.5 Testing an application without a browser

An application that is not tested breaks without warning: a library update, a column that changes name, and the screen displays an error trace. Streamlit provides a tool, `AppTest`, which **runs the script as the server would**, without a browser, and exposes the elements drawn (widgets, texts, metrics, exceptions) so that tests written in Python can read and manipulate them. Here is the test of the churn application: it opens it, moves two sliders as the owner would, and reads what is displayed.

```python
at = AppTest.from_file(app_path, default_timeout=120).run()
print("at the start:", at.metric[0].value)
at.slider(key="recency").set_value(300).run()
at.slider(key="satisfaction").set_value(2.0).run()
print("recency 300, satisfaction 2.0:", at.metric[0].value, "|", at.info[0].value)
assert not at.exception          # no error is displayed on the screen
```
<!--output-->
```text
at the start: 2.8%
recency 300, satisfaction 2.0: 57.4% | Suggestion: contact.
```

```python hide
start = AppTest.from_file(app_path, default_timeout=120).run().metric[0].value
NUM("p_default", float(start.replace("%", "")), 1, "%")
```
<!--output-->
```text
NUM p_default 2.8%
```

Each `.run()` reruns the script with the new values; `at.metric[0].value` reads the text of the first metric displayed. The second result is the one in the table of section 7.1 (57.4%), which is no accident: it is the **same** code. The first (2.8%) corresponds to the application's default values (60 days, satisfaction of 4.0), slightly different from the medians of the table (3.1%). A test that compares the displayed value with a reference value immediately detects a regression of the model or of the interface.

What `AppTest` allows: check that no exception is raised; read the values displayed; click, type, select; set test secrets (see below); inspect the session state. What it does **not** allow: judging the **look** (colors, alignment, readability on a phone), the perceived **speed**, or the behavior of the browser's components (the deferred submission of forms, for example). So it replaces the integration tests, not the eye of a human being.

Our measurements revealed two details. First, `AppTest` **ignores** an out-of-range value: when we try to type 100 in a field limited to 60, the value stays unchanged.

```python hide-code
b = AppTest.from_file(os.path.join(TMP, "app_bounds.py"), default_timeout=60).run()
b.number_input(key="n").set_value(100).run()
print("value of the field after set_value(100):", b.number_input(key="n").value)
b = AppTest.from_file(os.path.join(TMP, "app_bounds.py"), default_timeout=60).run()
b.slider(key="s").set_value(1.5)
b.number_input(key="n").set_value(30)
b.run()
warns = [w.value for w in b.warning]
shows_ok = any(m.value.startswith("ok") for m in b.markdown)
print("warnings:", warns, "| result displayed:", shows_ok)
```
<!--output-->
```text
value of the field after set_value(100): 3
warnings: ['Implausible combination: check the values.'] | result displayed: False
```

The value of the field after `set_value(100)` stayed at **3** (its default value). Second, an **invalid combination** (satisfaction of 1.5 with 30 orders) does trigger the warning "Implausible combination: check the values." and the `st.stop()` instruction prevents the result from being displayed: this is the consistency check of section 7.1.3, and it can be tested.

### 7.2.6 Classic pitfalls

- **Forgetting that the script reruns.** An ordinary variable is **reset** at every rerun; only `st.session_state` remembers. A counter written `n = 0 ... n += 1` never counts beyond 1.
- **The order of the widgets.** A widget is drawn when the script **reaches** its line; you cannot use its value before creating it.
- **The computation hidden in an innocent line.** `pd.read_csv` in the middle of the script is read again at every interaction. The measurements above (20 steps against 10) show the scale of the waste.
- **A missing secret crashes the application.** An application that reads `st.secrets["API_KEY"]` when the secret is not defined **raises an exception** and displays a trace on the screen. The absence must be tested (see 7.4.1).
- **Results that are not reproducible.** A random draw without a seed gives a different result at every rerun: the slider "shakes" although the user has touched nothing. Always set the seed.

> ✅ **Key takeaways.**
> - Streamlit **reruns the script** at every interaction: it is simple to think about, but you must **cache** what is expensive.
> - `st.session_state` keeps information from one rerun to the next; an ordinary variable is lost.
> - `cache_data` returns **copies**, `cache_resource` **shares one object** between all users: never put in it what belongs to one person.
> - **Test** the application with `AppTest`: values displayed, absence of exceptions, invalid combinations. The look, however, still has to be looked at.

> 📒 **Practice.** Workbook, chapter 7: applications 7.3 and 7.4, exercises 7.4 to 7.7.
