# Chapter 5: Using LLMs for Analysis

> "An assistant that always answers with confidence is an excellent writer and a dangerous witness."

```python hide
import os, sys, json, re, shutil, tempfile, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch05 as O
import figs_ch05 as F

WORK = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))                # the chapter's work folder, deleted in the summary
DB = O.build_warehouse(os.path.join(WORK, "shop.duckdb"))
con = O.open_read_only(DB)                                           # read-only connection: the harness's own
qs = O.gold_questions()
refs = O.references(con, qs)
outputs = O.load_json("ch05-model-outputs.json")
prop = O.load_json("ch05-proposals.json")
print("gold questions:", len(qs), "| tables:", ", ".join(O.TABLES))
```
<!--output-->
```text
gold questions: 20 | tables: orders, order_lines, products, customers, deliveries, returns
```

## A Monday Morning, a Good Idea

A colleague from the team pops their head around your office door:

> "*Every Monday, we lose an hour writing the same queries and the same comment for the owner. Couldn't we ask the AI to write them for us?*"

The idea is excellent, and it is dangerous **for the same reason**: a language model writes very fast, very well, and rarely says "I don't know." A query that counts product names instead of products, a comment that announces "\$1.8 million" when the month's revenue is \$184 thousand: you do not see these mistakes when you read, because they are written with the same confidence as the correct sentences. The owner puts it with their usual common sense:

> "*If it's faster, so much the better. But the day I give a number to the board, I want to know where it comes from and who checked it.*"

This chapter answers that sentence. It will not teach you to "talk to the AI": it will teach you to **put a frame** around a tool that makes mistakes in unpredictable ways. In other words, you will build around it what Chapters 1 and 2 taught you to build around a data source: a **known schema**, **automatic checks**, a **log**, and a **human review** where it is indispensable. The model is a **fast first draft**; the harness is what lets you use it without believing it blindly.

> 💡 **Intuition.** Think of a brilliant, fast intern who has read everything and never checks anything. You give them drafts to write, never documents to sign. The whole chapter lies in the difference between "they wrote it" and "we checked it."

## The Path Through This Chapter

The chapter is supplementary (➕): read it after the first four, whose tools it borrows (SQL from Volume I, the quality tests and the log of Chapter 2, the warehouse of Chapter 1).

- **5.1 What an LLM is for an analyst.** Predicting the next word, tokens and the context window, chance and temperature, confidentiality, hosted or local model, and the anatomy of a good prompt.
- **5.2 Text-to-SQL.** Giving the schema, seeing the typical ways to go wrong, then building **the harness**: validation with sqlglot, read-only access, bounded execution, comparison with a reference, correction loop, and log.
- **5.3 Synthetic data.** Producing test data without touching the real ones, and measuring how much they resemble reality (or resemble it too much).
- **5.4 Writing reports.** Giving the model calculated numbers rather than data, and checking **every number** in the text it produces.
- **5.5 Good practices and limits.** Continuous evaluation, logging, prompt injection, bias, reproducibility, cost, ethical framework, and what an analyst does not delegate.

## The Chapter's Data

> 📦 **The data.** The shop's database from the earlier volumes, **simulated**, loaded into a DuckDB file opened **read-only**: `orders` (with a `shipping_fee` column added for this chapter, one value per order), `order_lines`, `products`, `customers`, `deliveries`, `returns`. A set of **twenty gold questions** (`data/ch05-gold-questions.csv`) pairs each question in plain English with the "gold" SQL query whose result we have checked.

An honest word about the "model outputs" of this chapter, because this is the easiest point to misunderstand. **No language model service is used here**: no Internet access, no account. We therefore have three sources, always **labeled**:

| Source | What it is | What it proves |
|-----------------|------------------------------------------|----------------------------------|
| **Small local model** | a model with 135 million parameters (SmolLM2-135M-Instruct), run offline; its outputs are **recorded** in `data/ch05-model-outputs.json` | a real model, but a tiny one: it makes many mistakes, which is useful for studying the harness |
| **Illustrative answers** | queries and texts **written by the author** to stand for frequent mistakes | a catalog of realistic mistakes, **not** a measure of the quality of a product |
| **Programmed imitations** | a data generator that reproduces typical defects on purpose | a way to test the tests |

No output is attributed to a particular product or version, and **no success rate in this chapter says anything about the quality of a commercial model**. What is, on the other hand, **real and run** from end to end: the warehouse, the validation, the bounded execution, the comparison with the references, the number checker, the tests of the synthetic data. That is what you will reuse with the model of your choice.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.7 and exercises 5.1 to 5.12, section by section.
