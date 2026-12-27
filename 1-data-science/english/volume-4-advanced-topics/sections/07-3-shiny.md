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

```python noexec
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

```python hide
CALLS = {k: 0 for k in STEPS}
def count(step):
    CALLS[step] += 1
```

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

```python hide
def measure_mini():
    for k in CALLS: CALLS[k] = 0
    set_input(year, 2025); set_input(window, 4)
    rows, prev = [], dict(CALLS)
    refresh()
    rows.append([CALLS[k] for k in STEPS])
    for target, v in [(window, 2), (window, 6), (window, 9), (year, 2024)]:
        prev = dict(CALLS)
        set_input(target, v); refresh()
        rows.append([CALLS[k] - prev[k] for k in STEPS])
    return np.array(rows)
MEASURES["Reactive graph (miniature)"] = measure_mini()
```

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

```r hide
suppressMessages(library(shiny))
n <- c(load = 0, filter = 0, aggregate = 0, smooth = 0)
count <- function(step) n[step] <<- n[step] + 1
trace <- NULL
testServer(server, {
  session$setInputs(year = "2025", window = 4)
  invisible(output$chart); trace <<- rbind(trace, n)
  for (f in c(2, 6, 9)) {
    prev <- n; session$setInputs(window = f); invisible(output$chart); trace <<- rbind(trace, n - prev)
  }
  prev <- n; session$setInputs(year = "2024"); invisible(output$chart); trace <<- rbind(trace, n - prev)
})
write.csv(trace, file.path(Sys.getenv("CH7_TMP"), "trace_r.csv"), row.names = FALSE)
cat("R total:", sum(trace), "\n")
```
<!--output-->
```text
R total: 10 
```

```python hide-code
tr_r = pd.read_csv(os.path.join(TMP, "trace_r.csv"))[STEPS].to_numpy()
MEASURES["Shiny for R"] = tr_r
tab = pd.DataFrame({name.replace(" (miniature)", ""): m.sum(axis=1) for name, m in MEASURES.items()}, index=INTERACTIONS)
tab.loc["TOTAL"] = tab.sum()
print(tab.to_string())
same = bool((MEASURES["Streamlit with cache"] == MEASURES["Reactive graph (miniature)"]).all() and (MEASURES["Shiny for R"] == MEASURES["Reactive graph (miniature)"]).all())
print("identical step-by-step matrices (cache, miniature, R):", same)
```
<!--output-->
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

```python hide
NUM("total_mini", MEASURES["Reactive graph (miniature)"].sum(), 0)
NUM("total_r", MEASURES["Shiny for R"].sum(), 0)
```
<!--output-->
```text
NUM total_mini 10
NUM total_r 10
```

The table gives the steps really run at each interaction (sum of the four steps). The result is clear: the reactive graph, without the developer writing a single line of caching, redoes **10 steps** (miniature) and **10** (real Shiny for R) for the sequence in which Streamlit without a cache redoes 20. The step-by-step detail is **identical** to that of Streamlit with a cache: changing the smoothing window recomputes only the smoothing; changing the year recomputes the filtering, the aggregation and the smoothing, but not the loading.

```python hide
fig, axes = plt.subplots(2, 2, figsize=(10.2, 4.6))
names = ["load", "filter", "aggregate", "smooth"]
choice = [("Streamlit without cache", "Streamlit without cache"), ("Reactive graph", "Reactive graph (miniature)")]
for i, (row_title, key) in enumerate(choice):
    for j, (inter, col_title) in enumerate([(2, "the smoothing slider moves"), (4, "the year changes")]):
        ax = axes[i, j]; ax.set_axis_off(); ax.set_xlim(0, 10); ax.set_ylim(0, 3.2)
        done = MEASURES[key][inter] > 0
        for k, name in enumerate(names):
            x0 = 0.4 + 2.4 * k
            ax.add_patch(plt.Rectangle((x0, 0.55), 1.9, 1.0, fc=ORANGE if done[k] else "#f0efec", ec=INK2 if done[k] else style.AXIS, lw=1.2))
            ax.text(x0 + 0.95, 1.05, name, ha="center", va="center", fontsize=9, color=INK if done[k] else INK2)
            if k < 3:
                ax.annotate("", xy=(x0 + 2.4, 1.05), xytext=(x0 + 1.9, 1.05), arrowprops=dict(arrowstyle="->", color=MUTED))
        target = 3 if inter == 2 else 1
        ax.annotate("", xy=(0.4 + 2.4 * target + 0.95, 1.6), xytext=(0.4 + 2.4 * target + 0.95, 2.45), arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6))
        ax.text(0.4 + 2.4 * target + 0.95, 2.7, "smoothing" if inter == 2 else "year", ha="center", color=BLUE, fontsize=9)
        ax.set_title(f"{row_title}: {col_title}", fontsize=9, loc="left")
fig.text(0.5, -0.02, "Orange: the step is run again. Gray: the previous result is reused.", ha="center", color=INK2, fontsize=9)
fig.tight_layout()
style.save(fig, "ch07-reactive-graph.png")
```
<!--output-->
```text
figure: ch07-reactive-graph.png
```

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
