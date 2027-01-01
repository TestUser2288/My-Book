# Chapter 5: ➕ Data Privacy and Anonymization

> "Data are not harmless because they sit in a table: they still speak about someone."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not depend on it. Yet it is the one you most regret not having read on the day a file leaves by email. It assumes chapter 1 (cleaning), section 2.5 (record linkage), and a little pandas (Volume I, chapter 4).

The shop's owner writes to you one Monday morning. A service provider has offered to analyze the customer base: "They want a file with our customers, their age, their city, what they bought, whether they are happy. Can I send them the CRM as it is? Or if I take the names out, is that fine?" The owner adds, a little worried: "A customer has also asked me to delete all their data. How long does that take, exactly?"

There is nothing statistical about these two questions, and yet they are an analyst's questions. You are the person who **handles** the files: you know which columns exist, how many rows describe the same person, what comes out when two tables are matched. Lawyers write the rules; it is up to you to know **what a file really contains** and what can be drawn from it. This chapter gives you what you need to answer the owner with numbers rather than impressions.

Two ideas run through it. The first is that **removing the names is almost never enough**: a person can be recognized by a combination of characteristics (a city, a birth year, a channel, a loyalty card) without any name, and even more easily by their buying habits. The second is that there is no magic process: every protection has a **price** in lost information, and you choose a balance, which you document.

> ⚠️ **What this chapter is not.** It is not legal advice. The rules that protect personal data depend on the country, the industry, and the date; we will talk about principles **common to most frameworks** and we will mention, only as an example, the kind of rules found in regional or international texts. For a real decision, consult the person in charge of data protection in your organization, or a lawyer.

## The path through this chapter

| Section | Question | Central idea |
|---------|------------------------------|----------------------------------------|
| 5.1 | What is personal data, and what must we do with it? | A direct identifier is only the visible part: quasi-identifiers identify people too; simple principles guide the analyst |
| 5.2 | How do we replace an identifier without losing it or giving it away? | Pseudonymizing is not anonymizing; a hash without a key can be undone with a dictionary |
| 5.3 | How do we measure the risk of recognizing a person? | Uniqueness, k-anonymity, linkage, l-diversity; differential privacy in one page |
| 5.4 | What do we do in practice, Monday to Friday? | Minimize, separate, aggregate, never publish small groups, check before sending |

## The data for this chapter

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generators `build/shop_data_a1.py` and `build/messy_data_a2.py`): the shop is fictional, so are its customers, and their **names are invented** from syllables, with no particular origin. We therefore know the **truth** (who is who), and we use it to measure what an attacker could find: in practice, you do not know it, and that is precisely the problem.

- `crm_customers.csv`: the shop's CRM, **7,140 rows** for 6,000 customers (duplicates, 140 test rows), with first name, last name, email, phone, city, postal code, birth date, and consent (sections 5.1 and 5.2).
- `truth_crm.csv` and `truth_identities.csv`: the truth (which customer each row belongs to, what the real identity is), used to **judge** the attacks and the cleaning, never as an input to the processing.
- `customers.csv` and `customer_profiles_truth.csv`: the 6,000 customers with their city, birth year, acquisition channel, loyalty card, estimated income, spending, and satisfaction: this is the table we would like to hand to the service provider (sections 5.3 and 5.4).
- `orders.csv` and `order_lines.csv`: the orders from 2023 to 2025, to show that an **amount and a date** are enough to recognize an order (section 5.3).

```python hide
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2, GRID
import tools_ch05 as P
setup()
T = P.load()
cus, pro, crm, tcrm, ident, orders, lines = (T[k] for k in ["customers", "profile", "crm", "tcrm", "ident", "orders", "lines"])
x = P.table_to_share(T)
print("NUM n_crm", len(crm)); print("NUM n_customers", len(cus)); print("NUM n_tests", int((crm["first_name"] == "Test").sum()))
```
<!--output-->
```text
NUM n_crm 7140
NUM n_customers 6000
NUM n_tests 140
```
