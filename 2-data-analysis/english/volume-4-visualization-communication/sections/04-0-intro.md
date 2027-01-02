# Chapter 4: Storytelling and Report Writing

> "An analysis is worth something only from the day someone knows what to do with it."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch04 as O
D = os.environ["DATA"]
d = O.load(D)
a = O.promo_analysis(d)
print("days:", len(d["days"]), "| order lines:", len(d["lines"]), "| deliveries:", len(d["deliveries"]))
print("effect of the promotion: %+.1f%% [%+.1f; %+.1f] | margin increment %.0f dollars | tipping point %+.1f%%" % (a["e"] * 100, a["e_low"] * 100, a["e_high"] * 100, a["inc"], a["tipping"] * 100))
assert round(a["e"] * 100, 1) == 19.2 and round(a["inc"]) == -17884 and a["days"] == 153
```
<!--output-->
```text
days: 1096 | order lines: 83905 | deliveries: 19420
effect of the promotion: +19.2% [+13.5; +25.1] | margin increment -17884 dollars | tipping point +35.8%
```

One Tuesday morning, the owner puts back on your desk the report you gave her the week before: twelve pages, seventeen figures, a regression table in the appendix. She has read it. She smiles politely, then asks the question every analyst ends up hearing: "This is very thorough. **So, what do I do?**"

In the previous chapters, you did the hardest part: ask the question, clean the data, estimate an effect, measure its uncertainty. You know that promotions add about 19% more orders and that, in spite of this, they lose margin. But that knowledge is **in your head and in your notebook**. Until it is **in the owner's head**, in a form that lets her **decide**, it has produced no value. That is the subject of this chapter: turning an analysis into a **story** (4.1), into a **report** (4.2), into a **one-page summary** (4.3), and into a **report that writes itself** every week (4.4).

> 💡 **Intuition.** An analysis answers a question; a story answers a question **for someone who has to act**. The story does not add a number: it **selects**, **orders**, and **concludes**. So it is part of the analysis, not its packaging.

This chapter is above all a chapter about **writing**. You will see little code and a lot of text: paragraphs **before** and **after** rewriting, with comments, because we learn to write by comparing. The numbers quoted come from the calculation, as everywhere in this book: an honest story is one in which every number can be traced.

## The path through this chapter

The chapter follows the owner's question, from the raw analysis to the automation of a report.

- **4.1 Structuring a data story.** A story has an **arc** (context, tension, evidence, resolution), starts with the **answer** (Minto's pyramid), and carries **one message per figure and per title**. We build the five-page storyboard of the promotion analysis, we decide what goes into the **appendix**, and we see how a story can become **dishonest** (cherry-picking, implied causality).
- **4.2 Writing clear analysis reports.** The **structure** of a report (summary, question, data, method, results, limitations, recommendations, appendices), the art of writing for a **busy reader**, **numbers** (rounded, compared, with their unit), **tables** and **captions**, a **proofreading checklist**, and the **reproducibility** of the report itself.
- **4.3 ➕ Executive summaries, one-pagers, presentations.** The five-line summary, the single page, and the eight-slide presentation: what we keep and what we cut.
- **4.4 ➕ Automated recurring reports.** A script that produces the week's report every Monday, with **checks before sending** and generated text **that does not dare to conclude when the data do not allow it**.

## The chapter's data

> 📦 **The data.** The shop's files from the previous volumes, **simulated** and clean: `daily_activity.csv` (1,096 days: orders, revenue, weather, promotion, advertising), `orders.csv`, `order_lines.csv`, `products.csv`, and `deliveries.csv`. The analysis we tell is that of the **Volume III project**: the effect of promotions on orders and on margin. The numbers in this chapter are recomputed here by `build/tools_ch04.py`, and we know the **built-in truth**: the promotion increases orders by **18%**.

A word on what we do not do: no presentation or word-processing software is run in this chapter. The mock-ups of pages and slides are **drawn with matplotlib**; the tools (PowerPoint, Keynote, Word, LibreOffice Impress, and so on) are mentioned without reproducing their screens.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.6 and exercises 4.1 to 4.12; each one points to the section of the book that sheds light on it.
