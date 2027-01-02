## Chapter 2 summary

The owner wanted to see every Monday where the shop stands, without asking for a file. The owner now has a **page**, six numbers with their reference, a control chart, and two alerts (on-time deliveries at 44.5% against a usual 76.3%, stockouts at 35.0% against a usual 8.4%); and you have a **model** (a fact table of 83,905 rows, four dimensions with unique keys, no orphan row) in which every number can be recomputed by another route.

Here is what to take away from each section.

| Section | What to take away |
|---------------|---------------------------------------------------------|
| **2.1 Power BI** | A dashboard tool chains **connection, preparation, model, measures, visuals, report, publishing, refresh**, and each step can be reproduced by hand. The **star schema** links on **unique identifiers** (linking by name doubles the revenue). A **measure** is recalculated in each filter context; a **ratio** is a sum over a sum; the number of orders **does not add up** (25,163 against 12,946). Schedule the refresh, display the date of the data, never publish internal data to the web. |
| **2.2 Tableau** | A **worksheet** encodes fields through channels (position, color, size); choose the channel according to the question. A **table calculation** works on the displayed table; a **level of detail** expression works at a chosen granularity. A plausible number is not necessarily the one you wanted: recompute one cell in pandas. |
| **2.3 Design** | Start from the **decisions**, not the data; **three levels** (overview, analysis, detail); each number has **the reference that suits it** (the usual level for deliveries, last year for sales); the **five-second** test, the **Z**-shaped path, **computed** contrast (4.5:1 for small text). **Validate** by two routes, **document** in a dictionary, measure **usage**. |
| **➕ 2.4 Advanced Power BI** | **DAX**: filter context, `CALCULATE`, comparisons **over like periods** (nine months against twelve: −26.3%, absurd). **Power Query**: named steps, row counts after each merge. **Row-level security**: the sum of the regions' views equals the full view, an unknown user sees nothing; limits (administrators, exports, small counts). **Deployment**: environments, certified dataset, incremental refresh. |
| **➕ 2.5 Other tools** | Four common building blocks (model, queries, visuals, governance); Looker, Metabase, Superset, Qlik as **families** to check in the documentation; seven questions for choosing, **weighted** criteria (the ranking changes with the weights), then a **trial** on the same page. The tool is the last choice. |

> 💡 **Three ideas to remember from the whole chapter.**
> 1. **A dashboard is a decision tool.** Start from what the person will decide, not from what you know how to compute.
> 2. **The work is done before the screen.** A correct model, written definitions, and acceptance testing that compares two routes matter more than the choice of colors or tool.
> 3. **A number without a reference, a date, and a definition is decoration.** Each card says what it is compared with, when it was updated, and how it is computed.

You can now **design, model, and validate** a dashboard. Chapter 3 shows how to **build visualizations with code** (matplotlib, seaborn, plotly), which gives you full control over every detail and makes it possible to **automate**; chapter 4 explains how to **tell the story** of what the dashboard shows, and how to run a report **every week without touching it**.

> ✅ **Key takeaway, quite simply.** When the owner looks at the page on Monday, five seconds must be enough to know **whether all is well** and, if it is not, **what to do**. The rest is technique in the service of that sentence.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 and exercises 2.1 to 2.12, with their solutions.
