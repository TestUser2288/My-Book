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


## 7.1 Why an application?

Before choosing a tool, we need to know **what we want to get** from an application. This section answers three questions: what a demo is for (and what it is not for), how to design an interface that does not lie, and how an interface "knows" that it must recompute when the user touches a slider.


### 7.1.1 What a demo application is

People often speak of three objects that are better not confused.

| Object | Question it answers | Who uses it | What we require of it |
|---|---|---|---|
| **Demo** | "What is this model like when I try it?" | a handful of people, with the author beside them | that it be **clear** and **honest** |
| **Prototype** | "Does this interface suit real use?" | a few pilot users | that it be **usable** without the author |
| **Product** | "Can I rely on it every day?" | the whole organization | reliability, security, monitoring, maintenance |

This chapter aims at the first row and prepares the second. The third is a matter of putting into production (chapter 4). A demo has **no duty to be robust**: it crashes if you feed it nonsense, it loses its state if you refresh the page, it keeps no trace. That is what makes it so quick to build; it is also why **we must never let it become a product by inertia**. We will come back to this trap in 7.4.

> 💡 **The right reflex.** At the top of the application, write a sentence that says what it is: *"Demo model, simulated data."* It costs one line, and it keeps a probability displayed on a screen from being taken for a commitment.

### 7.1.2 Why trying beats reading

A description says what the model **should** do. An application shows what it **does**, and reveals things that the metrics hide. Our model reaches an AUC of 0.849 on 3,600 held-out customers: this is a good score, and it says nothing about how the model behaves on one particular customer. Let us ask the application a few questions, as the owner would.


The table below gives what the application displays, scenario by scenario (the reference profile takes the medians of the dataset: 53 days since the last order, 3 orders over twelve months, satisfaction of 3.7).

| Scenario | Churn risk |
|---|---|
| Reference profile | 3.1% |
| No order for 300 days | 11.5% |
| Low satisfaction (2.0) | 4.2% |
| **Both at once** | **57.4%** |
| Both, with the loyalty program | 46.3% |
| 300 days, satisfaction not available | 10.1% |
| Recency of 30 days, 8 orders | 0.9% |

Three lessons, which only an interface lets you **feel**.

1. **Effects do not add up.** A long absence alone adds 8.4 points of risk, low satisfaction alone 1.1 points; but the two together bring the risk to 57.4%. The gap between the reference profile and the combined scenario (54.3 points) is much larger than the sum of the two effects taken separately (9.5 points). This is exactly the **interaction** that Volume III (section 2.2.6) saw in trees: a linear model would not have written it.
2. **A model reacts to what is missing.** When satisfaction is not available, the risk becomes 10.1%: the model does not "guess" anything, it applies what it learned about customers who do not answer surveys (in Volume III, section 4.1.5, this missingness was judged *probably not at random*: dissatisfied customers answer less often). An interface that forced the user to enter a value would hide this behavior.
3. **The loyalty program partly compensates**: the risk goes from 57.4% down to 46.3%, without returning to its starting level.

> ⚠️ **These scenarios describe the model, not the customers.** Going from 57.4% to 46.3% by ticking a box does not say that *enrolling* the customer in the loyalty program would reduce her risk of leaving: it is an **association** learned from customers, not a causal effect (Volume II, chapter 7).

### 7.1.3 Designing the inputs: few, bounded, with well-chosen defaults

Our model uses eight features. The application exposes only **five** of them, and this is a design choice: we leave out those that the person in front of the screen will not know offhand (the share of purchases on promotion, the email open rate, the tenure) and replace them with the **medians** of the dataset. The next figure is the **mockup** of the resulting screen (drawn with matplotlib: it is not a screenshot).


![Mockup of the churn application (drawn with matplotlib, not a screenshot). On the left, the inputs; on the right, the result, its uncertainty, a suggestion and the explanation. The five numbered callouts correspond to the principles of the following subsections.](figures/ch07-app-mockup.png)

The principles behind the choices of this mockup:

- **Few inputs, and inputs the user knows.** Every field we ask for is a chance to make a mistake and to grow tired. The abstract or technical features are taken from the reference dataset.
- **Bounds.** A recency of −5 days or of 4,000 days makes no sense: the slider forbids these values. A check placed in the interface is better than a check forgotten in the code.
- **Default values that are decisions.** The application opens on a starting profile; it is commonly observed that people stay close to what they are offered, so the default steers the reading. Here, we start from values **close to the medians** (a typical customer) rather than from a flattering or alarming case.
- **Missing is an allowed answer.** The "Satisfaction not available" box exists because satisfaction is often missing from the data: the interface must be able to represent what the model saw during training (Volume III, section 4.1).
- **Combinations never seen in the dataset, flagged.** 103 customers have a satisfaction below 2, 31 have more than 20 orders over twelve months, and **none** has both. If the user enters this combination, the model **extrapolates**: it is better to display a warning and stop than to return a probability with no support in the data. The test of section 7.2.5 checks this guardrail; we will program it in the workbook.

### 7.1.4 State the uncertainty, not just the probability

A probability displayed with one decimal ("5.3%") gives an impression of precision that the model does not have. What do we really know about a customer whose score is 5%? We know what we **observed** among the validation customers whose scores were close to it. This is exactly what the application's caption displays: the churn rate really observed among the 200 validation customers with the closest scores, together with its **confidence interval** (Wilson, 95%).


![Reliability of the model on the validation customers, in 15 score groups of equal size: observed churn rate against the mean score of the group, with a 95% (Wilson) confidence interval. The points follow the diagonal (the model is well calibrated, Volume III, section 5.2) but the bars show that every estimate remains approximate.](figures/ch07-uncertainty.png)

For the reference profile, the model announces 3.1%; among the 200 validation customers with the closest scores, 5.0% really churned, with an interval from 2.7% to 9.0%. For the combined scenario (recency of 300 days and satisfaction of 2.0), the model announces 57.4% and we observe 55.0% (interval from 48.1% to 61.7%). In the figure, the half-width of the intervals varies from 0.8 points to 5.8 points depending on the group (about 240 customers per group).

There are two practical consequences. First, the application **must not display more digits than the model deserves**: one decimal is enough, and the range must be visible. Second, two customers whose scores differ by a few points **cannot be told apart**: ranking customers to the nearest point is an exercise in illusory precision. This reasoning extends the caution of Volume III about calibration and confidence intervals (sections 5.2 and 1.4).

> 💡 **The right format.** "3.1% (among 200 comparable customers, 5.0% churned; from 2.7 to 9.0%)" is a sentence the owner can use. "0.03088" is not.

### 7.1.5 Explaining the prediction on display

A score without a reason pushes people toward blind obedience or rejection. The contributions of each feature to the prediction (Volume III, section 5.3: Shapley values for trees) answer the question: *what, in this customer, pushes the score up or down?* LightGBM provides them directly: for one customer, the sum of the contributions and of a constant term is **exactly** the log-odds of the predicted probability.


![Contributions of the features to the prediction for two profiles: on the left the reference profile, on the right a customer absent for 300 days and not very satisfied. The orange bars push the risk up, the blue bars push it down.](figures/ch07-explanation.png)

For the customer absent for 300 days and not very satisfied, the two strongest contributions are those of **recency (days)** (1.89) and **satisfaction** (1.30): the explanation points to the features that matter, and it matches what the owner would expect. The **efficiency** check passes: the largest gap between the sum of the contributions and the log-odds of the prediction, over four profiles, is below $10^{-8}$, that is, of the order of the rounding error.

> ⚠️ **Reminder.** This explanation is the **model's**. It does not say what would happen if we acted on the feature (Volume III, section 5.3.7). An application that displays "If you reduced the recency, the risk would fall" promises a causal effect that nothing guarantees.

### 7.1.6 Helping to decide, without deciding instead

The application displays a **suggestion** ("contact" or "no priority contact") based on the cost threshold of Volume III: contact as soon as the probability exceeds 16.7% when a missed churner costs five times more than an unnecessary contact (Volume III, section 5.1.7). But three guardrails are needed.

1. **A suggestion is not an action.** The application triggers no contact: a person looks, decides and takes responsibility. The more the decision affects people (credit, employment, health), the truer this is, and it is in fact a legal requirement in many contexts.
2. **The assumed cost is written on the screen.** A threshold that depends on an assumption (here, 5 to 1) must show that assumption; otherwise the user takes it for a fact.
3. **No manipulation.** An interface can push toward a conclusion (garish red, alarming default value, order of the information). For an honest demo, we choose neutral colors and present the number first, then its uncertainty, then the explanation.

### 7.1.7 Two ways to make an interface "live"

When the user moves a slider, something must be recomputed. The two main families of tools answer differently.

- **Rerun the script.** At every interaction, the tool **runs the program again from top to bottom**. This is **Streamlit's** model: very simple to reason about (the script is the truth), but we must avoid redoing the expensive computations (the cache, section 7.2.4).
- **Follow a dependency graph.** The tool knows which values depend on which inputs, and **recomputes only what has been invalidated**. This is **Shiny's** model: more economical by construction, but it asks you to think in terms of dependencies (section 7.3).

We are going to see these two models at work on the same application, and **count** the computations that are really redone.

> ✅ **Key takeaways.**
> - A **demo** is neither a prototype nor a product: write it on the screen.
> - Trying a model reveals what the metrics hide: **interactions**, behavior in the face of **missing values**.
> - A good interface has **few inputs, bounded, with well-chosen defaults**, and accepts missing values.
> - Display the **uncertainty** (rate observed among comparable cases, interval) and an **explanation**; do not display more digits than the model deserves.
> - Offer a **suggestion**, not a decision, and show the cost assumption.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 and 7.2, exercises 7.1 to 7.3.


## 7.2 Streamlit: a script that reruns

Streamlit turns a Python script into a web application. Its principle fits in one sentence: **at every user interaction, the script is run again from top to bottom**. Everything else (widgets, state, cache, forms) is an answer to the consequences of this choice. This section presents these ideas on the churn application of section 7.1, then shows how to **test it without a browser**.


### 7.2.1 The script is the application

Here is the top of the churn application: the whole application fits in a few dozen lines, which you will find step by step in the workbook (application 7.1).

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

```text
                    action   history  script runs
                     start        []            1
recency 200 then "Compute"     [200]            2
 recency 30 then "Compute" [200, 30]            3
                   "Clear"        []            5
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


With `@st.cache_resource`, the model is trained **once** for four runs of the script; without it, **4 times**. For a model of 120 trees on 8,400 customers, the extra cost is of the order of a tenth of a second per interaction on the machine used to write this book (section 7.4.3); for a real model, it is counted in seconds or minutes, and the application seems frozen at every click.

Second measurement, on a small **sales** application with four steps (load the file, filter on the year, aggregate by week, smooth). We launch it, move the smoothing slider three times, then change the year; at each interaction, we record the steps that really ran.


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

```text
first run : cache_data: `3` | cache_resource: `4` 
second run: cache_data: `3` | cache_resource: `5`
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


Each `.run()` reruns the script with the new values; `at.metric[0].value` reads the text of the first metric displayed. The second result is the one in the table of section 7.1 (57.4%), which is no accident: it is the **same** code. The first (2.8%) corresponds to the application's default values (60 days, satisfaction of 4.0), slightly different from the medians of the table (3.1%). A test that compares the displayed value with a reference value immediately detects a regression of the model or of the interface.

What `AppTest` allows: check that no exception is raised; read the values displayed; click, type, select; set test secrets (see below); inspect the session state. What it does **not** allow: judging the **look** (colors, alignment, readability on a phone), the perceived **speed**, or the behavior of the browser's components (the deferred submission of forms, for example). So it replaces the integration tests, not the eye of a human being.

Our measurements revealed two details. First, `AppTest` **ignores** an out-of-range value: when we try to type 100 in a field limited to 60, the value stays unchanged.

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


## 7.3 Shiny: a dependency graph

Streamlit reruns a script; **Shiny** (created for R, now also available for Python) does something else. The developer does not describe a sequence of instructions, but **who depends on what**; the system takes care of recomputing only what is out of date. This section builds this mechanism in miniature, compares it with Streamlit **by counting the computations really redone**, then gives criteria for choosing.

### 7.3.1 Another mental model

A Shiny application contains three kinds of elements.

| Element | Role | Example in the sales application |
|---|---|---|
| **Input** | a value set by the user | the year, the smoothing window |
| **Reactive computation** (*reactive*) | an intermediate result that **depends** on inputs or on other computations; it is **memoized** | load, filter, aggregate |
| **Output** | what is displayed on the screen | the smoothed chart |

The links are deduced **automatically**: when a computation reads an input or another computation, the system records the dependency. When an input changes, it marks as **out of date** everything that depends on it, directly or not, then recomputes only the visible outputs, and only the computations they need.

Here is the same kind of application in Shiny for Python (excerpt **not run**: the library is not installed in the environment used to write this book, and the book writes only outputs really obtained under its blocks).

```python
from shiny import App, reactive, render, ui

app_ui = ui.page_sidebar(
    ui.sidebar(ui.input_slider("recency", "Days since the last order", 0, 365, 60)),
    ui.output_text("risk"))

def server(input, output, session):
    @reactive.calc                      # memoized computation, redone only if `recency` changes
    def score():
        return input.recency() / 365
    @render.text                        # output: updates itself when `score` is out of date
    def risk():
        return f"{100 * score():.1f}%"

app = App(app_ui, server)
```

Three remarks to compare it with Streamlit. The inputs are **called** like functions (`input.recency()`), and it is this call that records the dependency. The layout of the screen (`app_ui`) is **separate** from the computation (`server`), whereas Streamlit mixes them in one script. And a computation decorated with `@reactive.calc` plays a role comparable to that of a well-tuned `@st.cache_data`, but **without our declaring the arguments**: the system knows what has changed.

> 💡 **Shiny for R or for Python?** Both share the same ideas (inputs, reactive computations, outputs); the R version is the older one, the Python version the more recent. The right criterion is not fashion but **the language of the model**: our churn model is in Python (LightGBM), and writing it in R would mean reimplementing it or making the two languages talk to each other. For a team of analysts who work in R, it is the other way around.

### 7.3.2 A reactive graph in miniature

The surest way to understand the mechanism is to build it. A **node** is either an input value or a computation. The essential point is in `__call__`: when a running computation **reads** another node, it registers as its reader.

```python
class Node:
    """An input (f=None) or a computation that depends on other nodes."""
    active = None                                # the node being computed
    def __init__(self, f=None, value=None):
        self.f, self.value, self.valid = f, value, f is None
        self.readers = set()                     # those who have read me
    def __call__(self):
        if Node.active is not None:
            self.readers.add(Node.active)        # we record the dependency
        if not self.valid:                       # lazy: computed on demand
            before, Node.active = Node.active, self
            self.value, self.valid = self.f(), True
            Node.active = before
        return self.value
```

What is missing is the spreading of "out of date": when a node changes, all its readers, and the readers of its readers, must be invalidated.

```python
def invalidate(self):
    """Marks the readers of this node (and their readers) as out of date."""
    self.valid = self.f is None                  # an input stays valid, a computation does not
    readers, self.readers = self.readers, set()
    for n in readers:
        if n.valid:
            n.invalidate()
Node.invalidate = invalidate
```

There remains the "application" side: an **output** is a node that we refresh systematically, and an **input** invalidates its readers only if its value has **really changed**.

```python
OUTPUTS = []
def output(f):
    n = Node(f); OUTPUTS.append(n); return n

def set_input(n, value):
    if value != n.value:                         # same value: nothing to do
        n.value = value
        n.invalidate()

def refresh():
    for s in OUTPUTS:
        if not s.valid:
            s()
```

Some thirty lines are enough for the three properties that define the reactive model: dependencies are **discovered at run time**, computations are **lazy** (nothing is computed until someone asks for it) and **memoized** (they are redone only if they are out of date).

> ⚠️ **What this toy does not do.** A real reactive system also handles errors, the cancellation of a running computation, several users, the precise order of the updates, and dependencies that disappear from one computation to the next. This is only a way to **understand** the principle, not a replacement for it.

### 7.3.3 One scenario, four implementations

Let us take the sales application of section 7.2 again (load the file, filter on the year, aggregate by week, smooth) and write it with our miniature. Each step reports its own execution to a counter. The functions describe the computations; the nodes `load`, `filtered` and `weekly`, created on the next-to-last line, wrap them.


```python
year, window = Node(value=2025), Node(value=4)
def read():         count("load"); return pd.read_csv(os.environ["APP_SALES"], parse_dates=["date"])
def filter_year():  count("filter"); d = load(); return d[d["date"].dt.year == year()]
def aggregate():    count("aggregate"); return filtered().set_index("date")["sales"].resample("W").sum()
def smooth():       count("smooth"); return weekly().rolling(window(), min_periods=1).mean()
load, filtered, weekly = Node(read), Node(filter_year), Node(aggregate)
chart = output(smooth)
```

The sequence of interactions is the same as for Streamlit: start, three moves of the smoothing slider, change of year.


That leaves the same application in **real Shiny for R**, whose behavior can be tested without a browser thanks to `testServer`, the R counterpart of `AppTest`. The server declares three reactive computations and one output; a counter is incremented at each execution.

```r
server <- function(input, output, session) {
  sales <- reactive({ count("load"); read.csv(Sys.getenv("APP_SALES")) })
  in_year <- reactive({ count("filter"); d <- sales(); d[substr(d$date, 1, 4) == input$year, ] })
  weekly <- reactive({ count("aggregate"); d <- in_year()
                       tapply(d$sales, cut(as.Date(d$date), "week"), sum) })
  output$chart <- renderText({
    count("smooth"); k <- input$window
    smoothed <- stats::filter(weekly(), rep(1 / k, k), sides = 1)
    sprintf("%d weeks", length(smoothed))
  })
}
```


```text
             Streamlit without cache  Streamlit with cache  Reactive graph  Shiny for R
start                              4                     4               4            4
smoothing 2                        4                     1               1            1
smoothing 6                        4                     1               1            1
smoothing 9                        4                     1               1            1
year 2024                          4                     3               3            3
TOTAL                             20                    10              10           10
identical step-by-step matrices (cache, miniature, R): True
```


The table gives the steps really run at each interaction (sum of the four steps). The result is clear: the reactive graph, without the developer writing a single line of caching, redoes **10 steps** (miniature) and **10** (real Shiny for R) for the sequence in which Streamlit without a cache redoes 20. The step-by-step detail is **identical** to that of Streamlit with a cache: changing the smoothing window recomputes only the smoothing; changing the year recomputes the filtering, the aggregation and the smoothing, but not the loading.


![What is recomputed after two types of interaction. Top, Streamlit without a cache: the four steps are redone every time. Bottom, reactive graph (or Streamlit with a cache): only the steps downstream of the modified input are redone. Diagram built from the measured counts.](figures/ch07-reactive-graph.png)

> 🧭 **How to read it.** The point is not what is displayed (the four implementations describe the same computation), but **what is recomputed**, and therefore **responsibility**. In Streamlit, it is up to the developer to decide what to cache and to make sure that the arguments allow a computation already done to be recognized. In Shiny, the system discovers the dependency, but the developer must think of the application **as a graph** from the start.

### 7.3.4 Delaying the computation: button and reactive context

When the computation is long, we do not want it to start at every slider move. Streamlit offers the form (section 7.2.3); Shiny offers a computation **triggered by an event**, `eventReactive`, which runs only when a button is clicked and ignores the inputs that change in the meantime. Let us measure it: the slider is moved four times, then the button is clicked, then the slider is moved again, then a second click.

```r
k <- 0
server2 <- function(input, output, session) {
  result <- eventReactive(input$compute, { k <<- k + 1; input$window * 2 })
  output$out <- renderText(result())
}
testServer(server2, {
  state <- function(title, r = output$out) cat(sprintf("%-18s: %s | computations: %d\n", title, r, k))
  for (f in c(4, 2, 6, 9)) session$setInputs(window = f)
  state("before the click", tryCatch(output$out, error = function(e) "(no result)"))
  session$setInputs(compute = 1);  state("after the click")
  session$setInputs(window = 12);  state("slider moved")
  session$setInputs(compute = 2);  state("second click")
})
```
<!--output-->
```text
before the click  : (no result) | computations: 0
after the click   : 18 | computations: 1
slider moved      : 18 | computations: 1
second click      : 24 | computations: 2
```

Before the first click, **no** computation has taken place and no result is displayed; at the click, the computation uses the **last** value of the slider (9, hence 18); moving the slider afterward changes **nothing** on the screen until we click again. This is the behavior we expect of a "Compute" button; according to the documentation, a Streamlit form (section 7.2.3) meets the same need.

One last feature of the reactive model: a reactive value can be read **only in a reactive context** (a computation or an output). The system refuses to read it elsewhere, because it would not know whom to notify when it changes.

```r
value <- reactiveVal(1)
attempt <- tryCatch(value(), error = function(e) strsplit(conditionMessage(e), "\n")[[1]][1])
cat("outside a reactive context:", attempt, "\n")
cat("with isolate()            :", isolate(value()), "\n")
```
<!--output-->
```text
outside a reactive context: Operation not allowed without an active reactive context. 
with isolate()            : 1 
```

So reading a value **outside** a reactive context is an error; `isolate()` lets us read it **without** creating a dependency, which is precisely what we want when a computation must use a value without being run again when it changes. This error message typically signals that an input is read outside a reactive computation, something that is easy to write out of scripting habit.

### 7.3.5 Choosing between Streamlit and Shiny

The following table sums up **general judgments** (none of them is a measurement, apart from the count seen above).

| Criterion | Streamlit | Shiny (R or Python) |
|---|---|---|
| **Model** | a script rerun from top to bottom | a dependency graph |
| **Getting started** | very quick: you write it like a script | a little longer: you must think in inputs, computations, outputs |
| **Expensive computations** | to be protected **by hand** (cache) | memoized **by construction** |
| **Complex interface** (several dependent tabs, rich dashboards) | possible, but the rerun complicates the state | the graph is made for this |
| **Language of the model** | Python | R or Python depending on the version |
| **Test without a browser** | `AppTest` | `testServer` (R) |
| **Ideal for** | a quick demo of a Python model | a long-lived interactive dashboard, or an R team |

There is no universal winner. **To demonstrate the churn model to the owner**, Streamlit is a good fit: a single page, a modest computation, no dependency between several screens. For a dashboard where fifteen filters are chained, the reactive model avoids trouble with the state; for a team that already writes everything in R, Shiny for R is the natural choice. In all cases, **the model's code stays outside the interface**, in a module that can be tested on its own: this is what makes it possible to change tools without rewriting everything.

> ✅ **Key takeaways.**
> - Streamlit **reruns a script**, Shiny **follows a graph**: same result, but two ways of not recomputing.
> - A reactive system fits in a few lines: dependencies **discovered at run time**, **lazy** and **memoized** computations, **cascading** invalidation.
> - Our measurements give 20 steps for Streamlit without a cache, 10 for Streamlit with a cache, 10 for the miniature and 10 for Shiny for R.
> - A computation triggered by a button (`eventReactive`, form) avoids starting again at every slider move.
> - The choice depends on the **language of the model**, on the **complexity** of the screen and on **the team**, not on technical superiority.

> 📒 **Practice.** Workbook, chapter 7: application 7.5, exercises 7.8 to 7.10.


## 7.4 From prototype to real use

A demo that people like almost always ends up receiving the question: *"Can we leave it online for the whole team?"* The honest answer is: **not as it is**. This section lists what separates a prototype from a usable tool (configuration, secrets, privacy, performance, logs, hosting, accessibility, licenses, maintenance) and points out the moment when you should stop polishing the application and change the architecture.

### 7.4.1 Configuration and secrets

An application that works on its author's computer almost always contains **hidden choices**: a file path, a database address, an access key. Two rules make them manageable.

1. **The configuration comes from outside the code**: environment variables or a configuration file, with a reasonable default value. The churn application reads its data file from the variable `APP_DATA`, and we change environments (test, production) without touching the code.
2. **A secret is never written in the code or in the repository.** Streamlit reads secrets from a `secrets.toml` file, which is excluded from the code repository, or from a vault of the hosting platform.

```toml
# .streamlit/secrets.toml  (this file is in .gitignore: it is never put under version control)
API_KEY = "confidential-value"
```

What happens when the secret is missing? We announced it in 7.2.6; here is the measurement, with an application that reads `st.secrets["API_KEY"]` without any precaution, and another that checks first.

```text
raw application, secret missing       : 1 exception displayed
protected application, secret missing : 0 exceptions; Missing configuration: the secret API_KEY is not defined.
protected application, secret present : 0 exceptions; key received, length `6`
```

The "raw" application displays an **error trace** on the screen, which can reveal file paths and installation details to whoever sees it; the "protected" application displays a clear message and stops (`st.stop()`) without revealing anything. The test sets the secrets with `at.secrets[...]`, which makes it possible to check **both cases** without touching a real secret.

> ⚠️ **A leaked secret is a lost secret.** If it is written even once in a repository, a log or a screenshot, it must be **revoked and replaced**, not simply deleted from the file: the repository's history keeps it.

### 7.4.2 Who sees what: privacy and authentication


Our application displays the churn probability of a **profile typed in**, not of an identified customer. This is a design choice that limits the risk: no personal data go in or come out. As soon as the application lets you **look up a real customer** ("show me the risk for customer 1,482"), three questions become mandatory.

- **Who can open the application?** An application without authentication is accessible to anyone who knows the address. Authentication (the organization's accounts, an identity provider) is generally entrusted to the hosting platform or to a server placed in front of the application. The version of Streamlit installed here (1.65.0) also offers built-in sign-in functions (`st.login`, `st.user`); both do exist in this version, but we have **not** exercised them, because they require an external identity provider.
- **Who can see which data?** Signing in is not enough: the manager of one store has no reason to see the customers of another. Permissions are checked **on the server side**, never by hiding a button.
- **What do we keep?** The values typed in are data like any other: we do not put them in a shared cache (7.2.4), we do not write them in the logs (7.4.4), and we state on the screen, in a few words, what is kept.

> 💡 **No real data in a public demo.** The data in this book are simulated for precisely this reason: a demo can be shown to anyone. If it handles real data, it becomes an internal tool, with everything that this implies (access, retention, people's rights).

### 7.4.3 Performance: what we pay only once

At startup, the churn application reads the file and trains the model; after that, each interaction only makes a prediction. The measurement below compares the **first display** with an ordinary interaction, with and without `cache_resource`.

```text
with cache: an interaction is faster than the first display: True
without cache: an interaction costs at least 3 times more than with the cache: True
```

The first line is the behavior we expect of a well-built application: the **first** display is slow (it pays for the loading and the training), the next ones are fast. The second line measures what forgetting the cache would cost. The exact durations depend on the machine and are therefore not reproduced here; only the **ratio** matters.

A few settings, worth knowing without going into detail:

- **Train outside the application.** In real use, the model is not retrained at startup: it is **trained once** (chapter 4), saved, and the application **loads** it. Training inside the application was a shortcut for the demo.
- **Make the cache expire.** According to the documentation, `st.cache_data` accepts a lifetime (parameter `ttl`): a sales table reloaded every hour is not read again at every click, but does not stay out of date for a week either.
- **Several users.** The server shares its resources: two simultaneous users make two simultaneous reruns, and the load adds up. A ten-second computation, bearable for one person, becomes a queueing problem as soon as several users launch it at the same time; we have not measured this here.

### 7.4.4 Logging without betraying

An application in use must **leave traces**: without them, we do not know whether it is useful, whether it crashes, or who uses it for what. But a log is also a copy of the data: what we write in it stays in it. The rules are simple: one event per line, in a machine-readable format (JSON), a **hashed** session identifier, and **never** the values typed in as they are when a range is enough.

```python
import hashlib, time

def log_event(path, event, session, **fields):
    """One JSON line per event; the session is hashed, the values are already ranges."""
    row = {"ts": time.time(), "event": event,
           "session": hashlib.sha256(session.encode()).hexdigest()[:8], **fields}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def to_range(v, bounds):
    return next((f"<{b}" for b in bounds if v < b), f">={bounds[-1]}")
```

Let us use them as the application would: three simulations from two sessions, and one input error.

```python
path = os.path.join(TMP, "log.jsonl")
log_event(path, "simulation", "session-A", recency=to_range(300, [90, 180]), risk=to_range(0.574, [0.1, 0.3]))
log_event(path, "simulation", "session-A", recency=to_range(30, [90, 180]), risk=to_range(0.009, [0.1, 0.3]))
log_event(path, "simulation", "session-B", recency=to_range(120, [90, 180]), risk=to_range(0.25, [0.1, 0.3]))
log_event(path, "error", "session-B", type="input out of bounds")
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
for l in rows:
    print({k: v for k, v in l.items() if k != "ts"})
```
<!--output-->
```text
{'event': 'simulation', 'session': '1b9342d9', 'recency': '>=180', 'risk': '>=0.3'}
{'event': 'simulation', 'session': '1b9342d9', 'recency': '<90', 'risk': '<0.1'}
{'event': 'simulation', 'session': '8e57d96a', 'recency': '<180', 'risk': '<0.3'}
{'event': 'error', 'session': '8e57d96a', 'type': 'input out of bounds'}
```

The log contains neither the exact value of the recency, nor the session identifier in the clear, nor a precise probability: only what is needed to know **how many** simulations take place, **where** the tested profiles lie and **when** an error occurs. This is enough to answer "is the application useful?" without building up a sensitive file. The monitoring of a model in production, which is richer (error rate, drift, alerts), is covered in chapter 4, section 4.3.

### 7.4.5 Packaging and hosting

For an application to run anywhere other than on its author's computer, **everything** must come along: the code, the exact list of libraries, the model or the means to load it. The container is the usual solution: an image that holds the application and its environment, and that starts identically on any server. Here is the file that describes such an image for the churn application (**not run**: no container engine is available in the environment used to write this book; containers are covered in detail in chapter 4, section 4.6).

```dockerfile
FROM python:3.12-slim
# LightGBM needs the system library libgomp, which is absent from the "slim" image
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
EXPOSE 8501
USER nobody
CMD ["streamlit", "run", "app/app_churn.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

The data are not in this image: the application reads them from the location given by the variable `APP_DATA` (7.4.1). What we add next is up to the hosting platform: an address (domain name), a certificate for HTTPS, authentication, automatic restart if the application crashes. The offers range from a managed service where you drop off your code to a server that you administer yourself; they differ in cost, level of control and operating effort (chapter 6 for the overview). **The choice of platform comes after** the choice of architecture (7.4.9), not before.

### 7.4.6 Accessibility

An interface is accessible when it can be used by people who see poorly, who do not distinguish certain colors, or who do not use a mouse. A few rules apply directly to a demo application:

- **Never encode information with color alone.** A "red" bar and a "blue" bar must also be told apart by a label, a sign (+ / −) or a position.
- **Sufficient contrast.** The web accessibility guidelines (WCAG, level AA) ask for a contrast ratio of at least **4.5:1** for body text and **3:1** for large text or graphical elements.
- **Alternative text** for every image that carries information, and explicit labels for every field.
- **Keyboard use**: every field must be reachable without a mouse.

The contrast criterion can be **computed**. The WCAG formula compares the relative luminance of two colors; it fits in a few lines.

```python
def luminance(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)
```

Let us apply it to this book's palette (colored text on the light background of the figures, and white text on each color).

```python
palette = dict(blue=BLUE, orange=ORANGE, aqua=AQUA, violet=VIOLET, red=RED, gray=MUTED)
rows = [(name, contrast(c, style.SURFACE), contrast("#ffffff", c)) for name, c in palette.items()]
tab = pd.DataFrame(rows, columns=["color", "on light background", "white text on it"]).set_index("color")
print(tab.round(2).to_string())
print("colors above 4.5 in both uses:", list(tab[(tab > 4.5).all(axis=1)].index))
```
<!--output-->
```text
        on light background  white text on it
color                                        
blue                   4.30              4.42
orange                 3.12              3.20
aqua                   2.74              2.82
violet                 8.33              8.56
red                    3.85              3.95
gray                   3.50              3.59
colors above 4.5 in both uses: ['violet']
```

The result is instructive: several colors of the palette, very good for telling curves apart, **do not reach 4.5:1** as soon as they carry text. Orange, for example, is a poor background for white text; this is why the figure of section 7.3.3 writes its labels in **black** on the orange boxes. A chart palette is not a text palette: check it before using it as one.

### 7.4.7 Licenses and dependencies

An application assembles libraries, each of which has a **license**. For internal use the risk is low; to distribute the application, or build it into a product, you must know what you have. The inventory starts with reading the installed metadata, which can be automated.

```python
from importlib import metadata as md

def license_of(name):
    m = md.metadata(name)
    classes = [c.split("::")[-1].strip() for c in (m.get_all("Classifier") or []) if c.startswith("License ::")]
    field = (m.get("License") or "").strip().splitlines()
    return m.get("License-Expression") or " ; ".join(classes) or (field[0][:40] if field else "not declared")

for name in ["streamlit", "lightgbm", "pandas", "numpy", "scikit-learn"]:
    print(f"{name:13s} {md.version(name):8s} {license_of(name)}")
```
<!--output-->
```text
streamlit     1.65.0   Apache-2.0
lightgbm      4.7.0    MIT
pandas        3.0.6    BSD License
numpy         2.5.3    BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0
scikit-learn  1.9.1    BSD-3-Clause
```

All these libraries have so-called **permissive** licenses (Apache, MIT, BSD), which allow use, including commercial use, provided that the notices are kept. This is not universal: the R package `shiny`, for example, is published under the **GPL-3** license in the version installed here (1.10.0), which is more demanding if you **distribute** the software (using GPL software on your own server is not the same thing as delivering it to a client). We draw no legal conclusion: the right reflex is to **list** the licenses, spot the ones that stand out, and have them validated if the context requires it. The **data** and the **model** also have their own terms of use, to be noted in the documentation.

### 7.4.8 Maintenance

An application is never finished: it **ages**. Libraries change (this book is a witness to it: the versions are pinned in `requirements.txt` so that the examples stay reproducible), data drift, users change their habits. Four practices keep it from becoming a burden.

1. **Pin the versions.** We generate the list of exact dependencies from the environment that works.
2. **Test at every change**, with the test of section 7.2.5 built into the automation pipeline (chapter 4, section 4.6).
3. **Monitor the model**, not only the application: an application that runs sometimes displays wrong probabilities (chapter 4, section 4.7).
4. **Name someone responsible.** An application without an owner is the first to stay online, out of date, for years.

```python
names = ["streamlit", "lightgbm", "scikit-learn", "pandas", "numpy"]
print("\n".join(f"{n}=={md.version(n)}" for n in names))
```
<!--output-->
```text
streamlit==1.65.0
lightgbm==4.7.0
scikit-learn==1.9.1
pandas==3.0.6
numpy==2.5.3
```

These five lines are the minimal content of the `requirements.txt` file for the container of section 7.4.5 (`scikit-learn` is there because the class `LGBMClassifier` needs it, although LightGBM does not install it by itself).

### 7.4.9 When to replace the application with an API

A demo application is an **interface for humans**, with the model **embedded** in the same process. This architecture stops being suitable when one of these signs appears.

| Sign | Why the application is no longer enough | What we do |
|---|---|---|
| **Another program** must query the model (the website, the customer relationship software) | an interface is not made to be called by a machine | expose the model through a scoring **API** (chapter 4, section 4.2) |
| **Several interfaces** or several teams use the same model | each application embeds its own copy, and the copies diverge | a single prediction service, several clients |
| The model must be **updated** without touching the screens | the model is tied to the interface's code | separate the **versioned model** from the interface (4.2, 4.6) |
| **Availability**, a guaranteed response time or an audit trail is required | a script rerun at every click offers no such guarantees | a dedicated, monitored service (4.3, 4.7) |

The API does not do away with the application: it **simplifies** it. The application becomes one **client** among others, which sends the values typed in to the API and displays the answer; it no longer needs to know the model, or to train it, or to load it.


![Two architectures (diagram drawn with matplotlib). On the left, the demo: the user talks to an application that contains the model. On the right, real use: several clients (including the application) query a prediction service that loads a versioned model.](figures/ch07-architecture.png)

Moving to the API is therefore not a failure of the demo: it is the sign that it has **succeeded**, to the point that others want to use it. What carries over from one architecture to the other is the groundwork of this chapter: the model separated from the interface, the automated test, the log, the external configuration.

> ✅ **Key takeaways.**
> - A demo is not a product: **configuration** and **secrets** come from outside the code, and a missing secret must produce a clear message, not an error trace.
> - The values typed in are data: not in a shared cache, not in the clear in the logs, permissions checked **on the server side**.
> - We train **outside** the application, load once, and cache what is expensive.
> - **Accessibility** and **licenses** are checked with computations and inventories, not by intuition; a chart's palette is not a text's palette.
> - When another program, another team or an availability requirement appears, **the model leaves the application** and becomes an API (chapter 4).

> 📒 **Practice.** Workbook, chapter 7: applications 7.6 and 7.7, exercises 7.11 to 7.14.


## Chapter 7 summary

You can now:

- **tell apart** a demo, a prototype and a product, and **write it on the screen** so that a displayed probability is not taken for a commitment;
- **design** an honest interface: few inputs, **bounded**, with **default values** that are decisions, a **missing** answer that is allowed, and combinations never seen in the data **flagged** rather than predicted;
- **display the uncertainty** of a prediction (rate observed among comparable cases, with its interval) and **explain it** (contributions of the features, whose sum reproduces the score exactly), remembering that **each effect depends on the rest of the profile**: the sum of the separate effects (9.5 points) is very far from the joint effect (54.3 points);
- **suggest without deciding**: a suggestion based on a cost threshold whose assumption is written on the screen, and a person who decides;
- **explain** the two interface models, **rerunning a script** (Streamlit) and **following a dependency graph** (Shiny), and **measure** their difference: 20 steps redone without a cache, 10 with a cache, 10 for the reactive miniature and 10 for Shiny for R;
- **use** `st.session_state`, widgets with keys, forms and the two caches (`cache_data` returns copies, `cache_resource` shares **a single object** between all users);
- **test** an application without a browser (`AppTest`, `testServer`): values displayed, absence of exceptions, guardrails, missing secrets; and know what such a test **does not see** (the look, the perceived speed);
- **go from prototype to real use**: configuration and secrets outside the code, logs without values in the clear, container and hosting, contrast and accessibility (both computable), license inventory, pinned versions, someone named as responsible;
- **recognize** the moment when the application must give way to an **API**: another program, several teams, a versioned model, an availability requirement (chapter 4).

The common thread of the chapter fits in one sentence: **a successful demo is one that can be shown without lying and repeated without its author**. Everything above (bounds, uncertainty, explanation, tests, log, configuration) serves these two goals.

> ⚠️ **An honest reminder.** No screen in this chapter is a screenshot: the mockups and diagrams are **drawn** with matplotlib, and the applications were run **without a browser**. What was measured (probabilities, numbers of computations, test results, contrasts, licenses) comes from real runs; what was not (Shiny for Python, containers, authentication, the visual rendering in a real browser) is marked **not run** or **not measured** wherever it appears. The durations depend on the machine and are not reproduced.

This chapter was an **extra**: the rest of the volume does not assume it. It prepares the **closing project** (deploying the churn model with a pipeline and monitoring), where the application becomes one possible client of a prediction service.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.7 (building the application step by step, uncertainty and explanation, test suite, effect of the cache, mini reactive system, going live, application or API) and exercises 7.1 to 7.14, all with solutions.
