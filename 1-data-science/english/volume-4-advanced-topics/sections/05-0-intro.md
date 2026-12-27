# Chapter 5: Data Engineering

> "A sophisticated model built on doubtful data is a very well calculated mistake."

The previous chapters assumed that **the input table existed**: clean, typed, free of duplicates, with the right columns. In a company, this is almost never the case. Data is born in different systems (the store's cash register, the website, a customer service spreadsheet, a supplier's file), each with **its own formats, keys, habits and errors**. Someone has to bring it in, check it, reconcile it and deliver it, **every day**, without damaging it. This work is called **data engineering**, and it largely decides whether the models in the rest of this volume will be of any use.

The owner of the shop hands you four files "exported as is" from her tools: a list of orders, the customer list from her customer relationship software (the CRM), the catalog of her products, and a supplier's list. This chapter tells, step by step, how to turn them into **reliable tables**.

## The path through this chapter

- **5.1 ETL design**: extract, transform, load; the layers (raw, cleaned, mart); rejecting properly; **idempotence** and incremental loads; ETL in pandas and ELT in SQL with DuckDB.
- **5.2 Data quality**: the dimensions of quality, rules written as small functions, a score, thresholds, and the **concrete cost** of dirty data on revenue.
- **5.3 Reconciliation**: finding out that "Bowl  cotton (lot)" and "Bowl in cotton" are the same product, and that two rows of the CRM are the same person; comparing strings, **blocking** to scale up, measuring precision and recall.
- ➕ **5.4 Governance, lineage and data protection**: who is responsible for what, where each figure comes from, and how to protect personal data (pseudonymization).
- ➕ **5.5 Collecting data by scraping and through an API**: web pages and paginated APIs, rate limiting, politeness and legality, on a **local demo site**.

> 🧭 **This chapter's data.** Four deliberately **dirty** exports, in `data/sources/`: `orders_export.csv`, `customers_crm.csv`, `product_catalog.csv` and `product_supplier.csv`. They are **simulated**, with a known truth (`truth_products.csv`, `truth_customers.csv`) that lets us **measure** the quality of a reconciliation. This is impossible on real data, where the truth is never known. No code in this chapter opens an outside connection: the collection examples query a small site built **on your own machine**.

```python hide
import os, sys, shutil, tempfile, warnings, json, re, hashlib
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd, duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
style.setup()
from tools_ch05 import *

def NUM(name, value):
    print("NUM", name, value)

TMP = tempfile.mkdtemp(prefix="ch05_", dir=os.environ.get("TMPDIR"))      # every intermediate file lives here (deleted at the end of the chapter)
raw = read_source("orders_export")
crm = read_source("customers_crm")
crm["crm_id"] = crm["crm_id"].astype(int)
catalog = read_source("product_catalog")
catalog["list_price"] = catalog["list_price"].astype(float)
supplier = read_source("product_supplier")
supplier["cost_price"] = supplier["cost_price"].astype(float)
NUM("rows", {"orders": len(raw), "crm": len(crm), "catalog": len(catalog), "supplier": len(supplier)})
```
<!--output-->
```text
NUM rows {'orders': 19700, 'crm': 5000, 'catalog': 48, 'supplier': 40}
```

The four files have **19,700**, **5,000**, **48** and **40** rows respectively. The gaps are already a clue: the catalog describes 48 products, the supplier delivers 40 of them; the CRM contains 5,000 rows, but how many people? This is what the chapter will establish.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 and exercises 5.1 to 5.12, section by section.
