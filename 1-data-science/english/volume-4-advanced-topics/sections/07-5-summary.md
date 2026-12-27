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
