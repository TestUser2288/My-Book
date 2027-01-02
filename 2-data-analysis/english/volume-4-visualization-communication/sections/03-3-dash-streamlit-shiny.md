## 3.3 ➕ Going further: dashboards with Dash, Streamlit, and Shiny

Dashboard tools with a graphical interface (chapter 2) do not always fit: you may want a dashboard that is **version-controlled**, **tested**, connected to any source, and deployable without license fees. Three **free** tools meet this need in a few dozen lines of code: **Dash** (Python, by the makers of plotly), **Streamlit** (Python), and **Shiny** (R, and since 2023 Python too). This section writes the **same** mini-dashboard in all three, **tests** it without a browser, then **photographs** it for real.

### 3.3.1 The shared specification

The owner asks for: "*one screen with the revenue and the number of orders, the split by category, the change by month, and two settings: the channels to include and the year.*" That makes two **inputs** (channels, year), one shared **calculation** (filter the sales), and **outputs**: two numbers, a bar chart, a line chart. The three tools differ in the way they link the inputs to the outputs: this is their **execution model**.

| Tool | Execution model | What the tool does each time an input changes |
|------------|----------------------|------------------------------|
| **Streamlit** | the script **replays** from top to bottom | runs the whole script again (the loaded data are kept in a cache) |
| **Dash** | declared **callback functions** | calls the function tied to the changed input, with its declared inputs and outputs |
| **Shiny** | a **reactive graph** | recomputes only the expressions that depend on the changed input |

The three apps below are **written in this book**: the code you read is extracted by the chapter's build script, saved in a temporary folder, then **tested and run**. So there is no copy of the app that could drift away from the text.

### 3.3.2 Streamlit: a script that replays

```python noexec
# app_streamlit.py (1/2)
import os, pandas as pd, plotly.express as px, streamlit as st
@st.cache_data
def load():
    d = os.environ["DATA"]
    o = pd.read_csv(f"{d}/orders.csv", parse_dates=["order_date"])
    p = pd.read_csv(f"{d}/products.csv")[["product_id", "category"]]
    l = pd.read_csv(f"{d}/order_lines.csv").merge(p, on="product_id")
    return l.merge(o[["order_id", "order_date", "channel"]], on="order_id")
sales = load()
st.title("The shop's sales")
```

```python noexec
# app_streamlit.py (2/2)
all_channels = sorted(sales["channel"].unique())
channels = st.sidebar.multiselect("Channels", all_channels, default=all_channels)
year = st.sidebar.slider("Year", 2023, 2025, 2025)
v = sales[sales["channel"].isin(channels) & (sales["order_date"].dt.year == year)]
st.metric("Revenue ($)", f"{v['amount'].sum():,.0f}")
st.metric("Orders", f"{v['order_id'].nunique():,}")
st.plotly_chart(px.bar(v.groupby("category", as_index=False)["amount"].sum(), x="category", y="amount"))
by_month = v.groupby(v["order_date"].dt.to_period("M").astype(str), as_index=False)["amount"].sum()
st.plotly_chart(px.line(by_month, x="order_date", y="amount"))
```

The script reads like a page: a title, settings in the sidebar, numbers, two charts. The data are loaded **once** (`@st.cache_data`); otherwise they would be read again at every click. **Testing** a Streamlit app without a browser is possible: `AppTest` runs the script, lets you **operate the widgets**, and **read the elements produced**.

```python
import os, sys
from streamlit.testing.v1 import AppTest
apps = O.apps_folder()
print("apps extracted from the book:", O.extract_apps("sections/03-3-dash-streamlit-shiny.md", apps))
at = AppTest.from_file(os.path.join(apps, "app_streamlit.py"), default_timeout=120).run()
s25 = x[x["year"] == 2025]
print("2025:", [m.value for m in at.metric], "| expected:", O.fmt(s25["amount"].sum()), O.fmt(s25["order_id"].nunique()))
at.sidebar.multiselect[0].unselect("Social").run()
at.sidebar.slider[0].set_value(2024).run()
s24 = x[(x["year"] == 2024) & (x["channel"] != "Social")]
print("2024 without Social:", [m.value for m in at.metric],
      "| expected:", O.fmt(s24["amount"].sum()), O.fmt(s24["order_id"].nunique()), "| exceptions:", len(at.exception))
```
<!--output-->
```text
apps extracted from the book: ['app_dash.py', 'app_shiny.R', 'app_streamlit.py']
2025: ['1,324,764', '12,946'] | expected: 1,324,764 12,946
2024 without Social: ['1,060,674', '10,730'] | expected: 1,060,674 10,730 | exceptions: 0
```

We check what matters: **the numbers displayed are those of the pandas table**, including after removing a channel and changing the year. The test does not see what the page looks like (colors, alignment): it validates the **calculation**, not the **rendering**. That is exactly the division of labor we want: the machine checks the numbers, the eye checks the page.

### 3.3.3 Dash: callback functions

```python noexec
# app_dash.py (1/2)
import os, pandas as pd, plotly.express as px
from dash import Dash, dcc, html, Input, Output
d = os.environ["DATA"]
o = pd.read_csv(f"{d}/orders.csv", parse_dates=["order_date"])[["order_id", "order_date", "channel"]]
p = pd.read_csv(f"{d}/products.csv")[["product_id", "category"]]
v = pd.read_csv(f"{d}/order_lines.csv").merge(p, on="product_id").merge(o, on="order_id")
CHANNELS = sorted(v["channel"].unique())
app = Dash(__name__)
app.layout = html.Div([
    html.H3("The shop's sales"),
    dcc.Checklist(id="channels", options=CHANNELS, value=CHANNELS, inline=True),
    dcc.Slider(2023, 2025, 1, value=2025, id="year", marks={a: str(a) for a in (2023, 2024, 2025)}),
    html.Div(id="kpi", style={"marginTop": "16px"}),
    dcc.Graph(id="cat", style={"height": "230px"}),
    dcc.Graph(id="series", style={"height": "230px"})], style={"width": "760px", "margin": "auto"})
```

```python noexec
# app_dash.py (2/2)
@app.callback(Output("kpi", "children"), Output("cat", "figure"), Output("series", "figure"),
              Input("channels", "value"), Input("year", "value"))
def update(channels, year):
    s = v[v["channel"].isin(channels) & (v["order_date"].dt.year == year)]
    kpi = f"Revenue: ${s['amount'].sum():,.0f} | orders: {s['order_id'].nunique():,}"
    cat = px.bar(s.groupby("category", as_index=False)["amount"].sum(), x="category", y="amount")
    by_month = s.groupby(s["order_date"].dt.to_period("M").astype(str), as_index=False)["amount"].sum()
    return kpi, cat, px.line(by_month, x="order_date", y="amount")
if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 8050)))
```

Dash clearly separates the **layout** (`app.layout`, a tree of components) from the **behavior** (the function `update`, wired up with `Input` and `Output`). Each component has an identifier; the decorator declares "when `channels` or `year` changes, call `update` and put the result in `kpi`, `cat`, and `series`". It is wordier than Streamlit, but the **dependency graph is explicit**, which helps for large apps. The simplest test calls the **callback function directly**, without a server.

```python
import importlib.util
os.environ["PORT"] = "0"
spec = importlib.util.spec_from_file_location("app_dash", os.path.join(apps, "app_dash.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
kpi, fig_cat, fig_series = mod.update(["Shop", "Website"], 2025)
s = x[(x["year"] == 2025) & (x["channel"] != "Social")]
print(kpi, "| expected:", O.fmt(s["amount"].sum()), O.fmt(s["order_id"].nunique()))
print("categories in the chart:", sorted(fig_cat.data[0].x), "| months:", len(fig_series.data[0].x))
```
<!--output-->
```text
Revenue: $1,178,689 | orders: 11,520 | expected: 1,178,689 11,520
categories in the chart: ['Bath', 'Cookware', 'Décor', 'Garden', 'Home', 'Stationery'] | months: 12
```

### 3.3.4 Shiny: a reactive graph

```r noexec
# app_shiny.R (1/2)
library(shiny); library(dplyr, warn.conflicts = FALSE); library(ggplot2)
d <- Sys.getenv("DATA")
p <- read.csv(file.path(d, "products.csv"))[, c("product_id", "category")]
v <- inner_join(read.csv(file.path(d, "order_lines.csv")), read.csv(file.path(d, "orders.csv")), by = "order_id") |>
  inner_join(p, by = "product_id") |>
  mutate(year = as.integer(substr(order_date, 1, 4)), month = substr(order_date, 1, 7))
all_channels <- sort(unique(v$channel))
ui <- fluidPage(titlePanel("The shop's sales"), sidebarLayout(
  sidebarPanel(checkboxGroupInput("channels", "Channels", all_channels, selected = all_channels),
               sliderInput("year", "Year", 2023, 2025, 2025, step = 1, sep = "")),
  mainPanel(textOutput("kpi"), plotOutput("cat", height = 220), plotOutput("series", height = 220))))
```

```r noexec
# app_shiny.R (2/2)
server <- function(input, output, session) {
  sel <- reactive(filter(v, channel %in% input$channels, year == input$year))
  output$kpi <- renderText(paste0("Revenue: $", format(round(sum(sel()$amount)), big.mark = ","),
                                  " | orders: ", format(n_distinct(sel()$order_id), big.mark = ",")))
  output$cat <- renderPlot(sel() |> group_by(category) |> summarise(revenue = sum(amount)) |>
    ggplot(aes(reorder(category, -revenue), revenue)) + geom_col(fill = "#2a78d6") +
    scale_y_continuous(labels = scales::label_comma()) + labs(x = NULL, y = "$") + theme_minimal())
  output$series <- renderPlot(sel() |> group_by(month) |> summarise(revenue = sum(amount)) |>
    ggplot(aes(month, revenue, group = 1)) + geom_line(color = "#eb6834") +
    scale_y_continuous(labels = scales::label_comma()) + labs(x = NULL, y = "$") + theme_minimal())
}
shinyApp(ui, server)
```

The heart of Shiny is `reactive`: the expression `sel()` is computed only **if one of its inputs has changed**, and the three outputs **reuse** it (the filtering is done once, not three times). Streamlit and Dash also filter only once per change here, but for another reason: the Streamlit script filters at the top, and replays in full; in Dash, a single callback function feeds all three outputs. `testServer` runs the server **without a browser**.

```r
library(shiny)
app <- shinyAppFile(file.path(Sys.getenv("TMPDIR"), "ch03-apps", "app_shiny.R"))
testServer(app, {
  session$setInputs(channels = c("Shop", "Website"), year = 2025)
  cat("kpi:", output$kpi, "\n")
  session$setInputs(year = 2024)
  cat("kpi:", output$kpi, "\n")
})
```
<!--output-->
```text
kpi: Revenue: $1,178,689 | orders: 11,520 
kpi: Revenue: $1,060,674 | orders: 10,730 
```

With the same settings, the tools give the **same numbers**: Shop and Website in 2025 for Dash and Shiny, Shop and Website in 2024 for Streamlit and Shiny. Together with the comparison to pandas in the first two tests, this is good evidence that the three apps compute the same thing.

### 3.3.5 The three apps, photographed

We start each app in a local subprocess on a free port, photograph it with a headless browser, then **stop** the process: no app stays running. These are real screenshots of these free tools.

```python
env = {"DATA": os.environ["DATA"], "PORT": "{port}"}
fig_ = lambda name: os.path.join(O.FIG, name)
O.photograph_app([sys.executable, "-m", "streamlit", "run", os.path.join(apps, "app_streamlit.py"),
                  "--server.headless", "true", "--server.address", "127.0.0.1", "--server.port", "{port}",
                  "--browser.gatherUsageStats", "false"],
                 fig_("ch03-app-streamlit.png"), "Revenue", env=env, height=1300)
O.photograph_app([sys.executable, os.path.join(apps, "app_dash.py")],
                 fig_("ch03-app-dash.png"), "Revenue", env=env, height=620)
run_shiny = ("shiny::runApp(file.path(Sys.getenv('TMPDIR'), 'ch03-apps', 'app_shiny.R'), "
             "port = {port}, launch.browser = FALSE)")
O.photograph_app(["Rscript", "-e", run_shiny], fig_("ch03-app-shiny.png"), "Revenue", env=env, height=520)
print(sorted(f for f in os.listdir(O.FIG) if f.startswith("ch03-app-")))
```
<!--output-->
```text
existing screenshot: ch03-app-streamlit.png
existing screenshot: ch03-app-dash.png
existing screenshot: ch03-app-shiny.png
['ch03-app-dash.png', 'ch03-app-shiny.png', 'ch03-app-streamlit.png']
```

![Real screenshot of the Streamlit app: settings on the left, two numbers, two charts.](figures/ch03-app-streamlit.png)

![Real screenshot of the Dash app: the same content, with the layout we wrote ourselves.](figures/ch03-app-dash.png)

![Real screenshot of the Shiny app (R): same settings, same numbers.](figures/ch03-app-shiny.png)

The **default style** differs (Streamlit looks polished with no effort, Dash and Shiny ask for a little styling), but **the content is the same**. We also see the limit of a dashboard produced in a few lines: no titles that state a message, axis labels that are raw column names, no visual hierarchy; section 2.3 (designing a dashboard) explains what you would add before delivering it.

### 3.3.6 Deployment, secrets, and choosing the tool

Making these apps available to other people raises questions the notebook never asked. **Where does it run?** On a server (a company machine, a hosting service) that someone must keep available. **Who is allowed to see it?** You need authentication, or access restricted to the internal network. **Where are the secrets?** The database password, the API keys: **never in the code** or in the repository, but in **environment variables** or a secrets manager (here, the only external setting is the data folder, `DATA`). **Who maintains it?** An app is a small **product**: it has versions, bugs, users. Automating data processing is covered in Volume V, chapter 2.

When should you choose which? **Streamlit** to go fast and get a good-looking result: prototypes, simple internal tools; its model (the script replays) is easy to understand, less suited to highly interactive interfaces. **Dash** for dashboards built around plotly charts, with fine control of the interactions, and when you need a specific component. **Shiny** when the team works in **R**, or for complex reactive graphs. In every case, these tools are for someone who **can program**: for a decision maker who wants to build their own dashboard without code, the tools of chapter 2 remain the right choice.

> ✅ **Key takeaways.** Dash, Streamlit, and Shiny make a dashboard with a few dozen lines of code: replayed script, callback functions, or reactive graph. **Test the calculation** without a browser (`AppTest`, a direct call to the callback, `testServer`) and **look at the page** yourself; keeping secrets out of the code, deploying, and maintaining are real work.

> 📒 **Practice.** Workbook, chapter 3: applications 3.7 and 3.8, exercises 3.13 and 3.14.
