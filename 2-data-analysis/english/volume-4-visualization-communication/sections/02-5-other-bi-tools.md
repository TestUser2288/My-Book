## 2.5 ➕ Going further: Looker, Metabase, Superset, Qlik

> 🧭 **Optional section.** It places Power BI and Tableau in a wider landscape and offers a method for **choosing a tool**. None of the products mentioned here was run for this book: the descriptions come from the **public documentation** as we know it, they change fast (features, licenses, plans), and **everything is to be checked** in the current documentation before you decide anything. The figures are drawn mock-ups, without any product's identity.

Dashboard tools resemble one another more than they claim: all of them assemble the **same four building blocks**, with the emphasis on one or another. Understanding these blocks lets you **read** any sales brochure and ask the right questions.

![The four building blocks found, in different proportions, in every dashboard tool: a semantic model, queries on the source, visuals, governance.](figures/ch02-bi-blocks.png)

```python hide
O.fig_other_tools()
```
<!--output-->
```text
figure: ch02-bi-blocks.png
```

- The **semantic model**: the definitions (measures, relationships, dimensions) written **once** for the whole company. This is the block we built in 2.1.
- The **queries**: the way the data are **fetched** from the source (SQL sent to a database, copy in memory).
- The **visuals and dashboards**: the visible part, the most impressive in a sales demo, and the least decisive in the long run.
- **Governance**: permissions, versions, audit, certification, refresh, monitoring. This is what separates a team tool from a company tool.

### 2.5.1 Four families of tools

**Looker** (according to the public documentation) is centered on the **semantic model written as code**: measures and relationships are described in a modeling language, versioned like code, and **each visual generates a SQL query** sent to the data warehouse. There is no prior import: the data stay in the warehouse (only recent results are kept in a cache for a while). Not to be confused with Data Studio, a lighter reporting tool from the same vendor, which was called Looker Studio from 2022 to 2026. Strength: definitions that are **unique and reviewed** like code, and strong governance. Watch out for: it takes modeling and SQL skills, and the warehouse must respond fast.

**Metabase** is an **open source** tool (there is also a hosted offer) designed so that **people without SQL** can ask questions of a database: you build a "question" through menus (filter, group, summarize), or you write SQL, then you place the questions in a dashboard. Strength: a very quick start and an easy learning curve. Watch out for: lighter semantic modeling; in large organizations, the definitions need organizing so that people do not each create their own version of "revenue".

**Superset** is an **open source** project of the Apache foundation: a SQL editor (SQL Lab), a wide variety of charts, "datasets" that carry columns and metrics, dashboards, and a system of roles. Strength: flexibility, no license fee, integration with many databases. Watch out for: you have to **install, configure, and administer it** (or pay for a hosted offer), which takes technical know-how.

**Qlik** relies on an in-memory **associative** engine: when you select a value (a category), the tool shows not only the data linked to it but also the data that are **not** (their color tells them apart). The data are loaded by a load **script**. Strength: very free exploration, without an imposed path. Watch out for: an engine and a scripting language of its own to learn, and governance to organize.

These four descriptions are **shortcuts**, useful for finding your bearings, and not measurements: products change, borrow from one another, and the same feature may exist under another name. The following figure places the tools relative to one another **for guidance only**.

![Indicative positioning of six tools along two axes: way of working (through code and modeling, or through clicks and drag-and-drop) and setting (free use by analysts, or governed use in a company). It shows a tendency drawn from the public documentation, to be checked, not a measurement.](figures/ch02-bi-positioning.png)

```python hide
O.fig_bi_comparison()
```
<!--output-->
```text
figure: ch02-bi-positioning.png
```

> ⚠️ **Pitfall.** A positioning map, even an honest one, **hides the trade-offs**: an "open source" tool is not free of cost (you pay for its administration), a "governed" tool is not heavy if the organization is ready for it, and a "simple" tool becomes complex as soon as a hundred dashboards need governing. It helps you ask questions; it does not answer for your situation.

### 2.5.2 Choosing without being led by the brand

You choose a tool the way you choose a supplier: from **criteria tied to your situation**, not from the impression left by a demo. Seven questions are almost always enough.

1. **Where are the data?** In a company database accessible through SQL, in files, in online services? A tool that connects badly to the source costs more than its license.
2. **Who builds, who reads?** Analysts who write SQL, business users who want to click, a few readers (the owner) or hundreds?
3. **How much governance do you need?** A single revenue figure for the whole company requires a shared and reviewed model; a team's own monitoring gets by with less.
4. **What is the real cost?** Licenses per person, hosting, **administration time**, training, and the cost of leaving if you change tools.
5. **Which skills already exist?** A well-suited tool that nobody can use serves no purpose.
6. **Which integrations?** Email delivery, embedding in an application, row-level security, **data security** (where the data are stored, who has access).
7. **Can you leave?** Are the definitions (measures, relationships) **exportable**, or locked inside the tool?

To decide, **weight** the criteria and **score** each option. This simple method has an important property: it makes **preferences visible** and open to discussion. Take three fictional options, A, B, and C, scored from 1 to 5 on four criteria, with a first set of weights, then a second one in which governance weighs more.

```python
scores = pd.DataFrame({"cost": [5, 2, 4], "ease": [4, 3, 2], "governance": [2, 5, 3],
                       "flexibility": [2, 4, 5]}, index=["A", "B", "C"])
weights_1 = pd.Series({"cost": 3, "ease": 3, "governance": 2, "flexibility": 2})
weights_2 = weights_1.mask(weights_1.index == "governance", 4)
print(pd.DataFrame({"weights 1": scores @ weights_1, "weights 2": scores @ weights_2}))
```
<!--output-->
```text
   weights 1  weights 2
A         35         39
B         33         43
C         34         40
```

With the first set of weights, **A** comes first (35 points, ahead of C with 34 and B with 33); when the weight of governance doubles (from 2 to 4), **B** wins (43 points, ahead of C with 40 and A with 39). No ranking is "the true one": **it depends on what matters to you**, and the discussion about the weights is precisely the useful discussion. These scores are fictional; yours would come from a trial.

The **trial** is the best evidence: take **the same page** (three of the owner's questions, one week of data) and build it in two tools, noting the **time** spent, the **accuracy** of the numbers (acceptance testing, 2.3.5), the result of the **five-second test**, and the **maintenance effort** to expect. Two days of trial are worth more than two weeks of brochures.

> 💡 **Intuition.** The tool is the **last** choice to make: before it come the decisions, the metrics, the definitions, and the model. A clean model and a clear dictionary can be **carried** from one tool to another; a dashboard drawn without them falls apart as soon as you change tools.

### 2.5.3 What the tools do not do for you

No tool **chooses the metrics**, **defines** "active customer", **checks** that a join does not multiply rows, **decides** on the right comparison period, or **knows** whether a number is noise or a signal. It makes beautiful charts of everything you give it, including wrong numbers. What remains for the analyst is the **groundwork** of this chapter: a correct model (2.1), calculations you understand (2.2 and 2.4), a design that starts from the decision (2.3), and acceptance testing that compares two routes. When the tool changes, that work remains.

> ✅ **Key takeaways.**
> - All the tools assemble **four building blocks**: a semantic model, queries, visuals, governance; they differ in the emphasis they put on each.
> - **Looker** (model as code, SQL on the warehouse), **Metabase** (open source, questions through menus), **Superset** (open source, SQL and administration), and **Qlik** (in-memory associative engine): shortcuts to be **checked** in the documentation.
> - Choose with **seven questions** (data, people, governance, real cost, skills, integrations, exit), with **weighted criteria** whose weights are discussed, then a **trial** on the same page in two tools.
> - The tool is the last choice: a clean model, written definitions, and acceptance tests **can be carried** from one tool to another.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercise 2.12.
