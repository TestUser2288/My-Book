## 4.5 ➕ R: ggplot2 and Shiny

> 🧭 **Supplementary section.** It presents the two R packages that have earned the language its reputation for communication: **ggplot2** for charts and **Shiny** for interactive applications. Nothing here is needed for the rest of the volume. Volume IV of this series is devoted to visualization and communication; this section gives a foretaste on the R side.

### 4.5.1 The grammar of graphics

`ggplot2` rests on one idea: a chart is not a "type" to pick from a menu (histogram, line, pie), it is an **assembly of layers**, described with the same building blocks every time.

| Building block | Role | Example |
|---|---|---|
| **Data** | the table to draw (ideally in **long** format, see 4.3.4) | `ggplot(monthly, ...)` |
| **Aesthetics** (`aes`) | link columns to visual properties: position, color, size | `aes(x = month, y = revenue, color = channel)` |
| **Geometries** (`geom_*`) | the shape drawn: line, bar, point | `geom_line()`, `geom_col()` |
| **Scales** (`scale_*`) | how to translate a value into a color or a position | `scale_color_manual(values = ...)` |
| **Facets** (`facet_*`) | split into small charts, one per category value | `facet_wrap(~category)` |
| **Theme** (`theme_*`) | the dressing: background, grid, font | `theme_minimal()` |

The layers are put together with the `+` sign. Let us draw the monthly revenue of each channel. The data are in long format (one row per month and per channel), and color is linked to the `channel` column.

```r
monthly <- sales_r |> mutate(month = floor_date(order_date, "month")) |>
  group_by(month, channel) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
palette <- c(Shop = "#2a78d6", Social = "#4a3aa7", Website = "#eb6834")
g <- ggplot(monthly, aes(x = month, y = revenue, color = channel)) +
  geom_line(linewidth = 1) +
  scale_color_manual(values = palette) +
  labs(x = NULL, y = "revenue ($ thousand)", color = NULL) +
  theme_minimal(base_size = 11) + theme(legend.position = "top")
ggsave("figures/ch04-ggplot-monthly.png", g, width = 8, height = 3.6, dpi = 200)
```

![Monthly revenue (in thousands of dollars) by channel, from 2023 to 2025, drawn with ggplot2. The year-end peak is visible every year; the website catches up with the shop, then overtakes it.](figures/ch04-ggplot-monthly.png)

Each line of the code is a decision you can read: `aes` links the month to the horizontal axis, the revenue to the vertical axis, and the channel to the color; `geom_line` draws lines; `scale_color_manual` imposes our palette; `labs` names the axes; `theme_minimal` lightens the background. The chart reads in a few seconds: a very marked season, with a peak at the end of every year, and a website that catches up with the shop. Let us check this last point by calculation rather than by eye: in which month did the website overtake the shop for the first time, and in how many months out of 36 is it ahead?

```r
ahead <- monthly |> pivot_wider(names_from = channel, values_from = revenue) |> filter(Website > Shop)
cat(format(ahead$month[1], "%Y-%m"), nrow(ahead), "\n")
```
<!--output-->
```text
2024-09 13 
```

The website moves ahead for the first time in September 2024, and it leads in 13 months out of 36. A chart does not replace the number: it **points** to the one you should check.

### 4.5.2 Facets: several small charts

When you want to compare several groups, rather than piling six lines onto the same chart, you split them into **small multiples**: one facet per category, all on the same scale. The code hardly changes: one `facet_wrap` layer is enough. Here we draw the revenue of each category in 2025, month by month.

```r
by_cat <- sales_r |> filter(year == 2025) |> mutate(month = month(order_date)) |>
  group_by(category, month) |> summarise(revenue = sum(amount) / 1000, .groups = "drop")
g2 <- ggplot(by_cat, aes(x = month, y = revenue)) +
  geom_col(fill = "#2a78d6", width = 0.8) +
  facet_wrap(~category, ncol = 3) +
  scale_x_continuous(breaks = c(1, 4, 7, 10)) +
  labs(x = "month of 2025", y = "$ thousand") +
  theme_minimal(base_size = 10)
ggsave("figures/ch04-ggplot-facets.png", g2, width = 8, height = 4.2, dpi = 200)
```

![Monthly revenue in 2025 by category (in thousands of dollars), one facet per category, drawn with ggplot2.](figures/ch04-ggplot-facets.png)

Different profiles appear at a glance: garden products peak in summer (July), all the other categories peak in December, and décor has a particularly sharp peak. This comparison with small multiples is one of the most useful techniques in visualization: it keeps the same scale everywhere, and spares the eye from comparing colors.

> 💡 **Intuition.** The grammar of graphics is like the grammar of a language: once you have learned the building blocks (data, aesthetics, geometries, scales, facets, theme), you can say new things without learning new words. This is the strength of `ggplot2`, and the reason why equivalents have been written in Python (`plotnine`, `altair`). In Python, the usual route goes through `matplotlib` and `seaborn`, which work in a more **imperative** way (you draw step by step).

### 4.5.3 Shiny: an interactive application

A fixed chart answers one question. An **application** lets users ask their own questions: choose a channel, a period, a category, and see the result change. **Shiny** lets you build such applications in R, without knowing web development. A Shiny application has two parts: a **user interface** (`ui`), which describes what the user sees (a drop-down list, some text), and a **server** (`server`), which describes how the results are computed from what the user chooses. Between the two, **reactivity**: when the user changes a choice, only the results that depend on it are recomputed.

```r
library(shiny)
app <- shinyApp(
  ui = fluidPage(selectInput("channel", "Channel", c("Shop", "Website", "Social")), textOutput("revenue")),
  server = function(input, output, session) {
    revenue <- reactive(sum(sales_r$amount[sales_r$channel == input$channel & sales_r$year == 2025]))
    output$revenue <- renderText(paste0("2025 revenue: $", format(round(revenue()), big.mark = ",")))
  })
class(app)
```
<!--output-->
```text
[1] "shiny.appobj"
```

The last line confirms that we have built an "application" object, which is not running. The interface declares a drop-down list `channel` and a text area `revenue`. The server declares a **reactive** calculation (`revenue`, which depends on `input$channel`) and an output (`output$revenue`) that displays it. The command `runApp(app)` would start a local server and open the application in a browser; we do not do that here. But the **logic** of the application can be tested without a browser, with `testServer`, which plays the part of the user: it chooses a channel, then reads what is displayed.

```r
testServer(app, {
  session$setInputs(channel = "Website"); cat(output$revenue, "\n")
  session$setInputs(channel = "Shop");    cat(output$revenue, "\n")
})
```
<!--output-->
```text
2025 revenue: $617,715 
2025 revenue: $560,974 
```

Both figures are those of 4.3.4: \$617,715 for the website and \$560,974 for the shop. Testing an application's logic without opening it is a good habit: you check the **calculations**, which are the core of the analyst's responsibility. This test does not see how the application **looks** or how fast it feels; those you judge by eye.

> 🧭 **In practice.** To share a Shiny application, you must host it on a server (a paid service or a company server: check what your organization allows). If you only need to **show** results, an HTML report (section 4.4.4) or a dashboard (Volume IV) is often enough. For an application in Python, tools such as Streamlit play the same role; Volume IV of Series 1 (chapter 7) explains in detail how it works.

> ✅ **Key takeaways.** `ggplot2` describes a chart as an **assembly of layers** (data, aesthetics, geometries, scales, facets, theme) linked by `+`; the data should be in **long format**. **Facets** compare groups on the same scale. Shiny separates the **user interface** from the **server** and recomputes only what depends on a user's choice; the logic can be tested without a browser with `testServer`. A chart **points** to a number, but does not replace it.

> 📒 **Practice.** Workbook, chapter 4: application 4.9.
