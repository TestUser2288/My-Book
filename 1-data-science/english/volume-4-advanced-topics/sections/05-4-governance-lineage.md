## 5.4 ➕ Going further: governance, lineage and data protection

> 🧭 **Optional section.** It answers three questions every organization faces as soon as its pipelines multiply: *who is responsible for what?*, *where does this figure come from?* and *how do we protect the people behind the data?* You can skip it on a first reading; lineage and pseudonymization come back in the volume project.

As long as there is one file and one script, everything is in its author's head. With ten sources, twenty tables and three teams, nobody knows any more who corrects what, which table depends on which, or whether we have the right to keep the address of a customer who left three years ago. **Data governance** is the set of rules, roles and tools that answer these questions **before** an incident raises them.

### 5.4.1 Who is responsible for what?

Governance starts with **roles**, written down and assigned to named people. Without them, an anomaly reported by an analyst falls into the void.

| Role | Responsibility | Example in the shop |
|---|---|---|
| **Data owner** | decides on use, access and retention period | the owner of the shop, for customer data |
| **Data steward** | maintains the quality and the meaning of the data, settles ambiguous cases | the person who handles the review queue of 5.3 |
| **Producer** | generates the data in the source system | the cash register, the website |
| **Consumer** | uses the data for a specific need | the analyst, the forecasting model |

To these roles we add a **glossary** (what exactly does "active customer" mean?), **sensitivity levels** (public, internal, personal, confidential) and **access rules** (who can read what). A revenue figure for which two departments give different values, because they do not define a "valid order" in the same way, is the classic symptom of a missing glossary.

### 5.4.2 Lineage: where does this figure come from?

**Lineage** is the **family tree** of a piece of data: which tables it comes from, through which transformations. It has three concrete uses: **explaining** a disputed figure, **measuring the impact** of a change ("if the cash register changes its export, which tables are affected?") and **finding the cause** of an error by tracing it back.

The simplest method is to have **each step recorded** by the pipeline itself: its inputs, its outputs, the number of rows before and after. We replay this chapter's pipeline with a log.

```python hide
log = LineageLog()
typed = type_orders(raw)
uniques = typed.drop_duplicates("order_id")
log.record("loading", ["orders_export"], ["stg_orders"], len(raw), len(raw))
log.record("typing and deduplication", ["stg_orders"], ["typed_orders"], len(raw), len(uniques))
reason_r = reject_reason(uniques, known_customers, known_products)
log.record("validation", ["typed_orders", "customers_crm", "product_catalog"], ["clean_orders", "rejected_orders"], len(uniques), int(reason_r.isna().sum()))
log.record("customer matching", ["customers_crm"], ["golden_customers"], len(cl), len(golden))
mart_cat = clean.merge(catalog[["product_id", "category"]], on="product_id").groupby("category")["amount"].sum()
log.record("mart by category", ["clean_orders", "product_catalog"], ["mart_revenue_category"], len(clean), len(mart_cat))
golden_city = cl.set_index("crm_id")["group"].map(golden["city"])          # every CRM number, duplicates included, leads to its golden record
mart_city = clean.groupby(clean["customer_id"].map(golden_city))["amount"].sum()
assert round(mart_city.sum(), 2) == round(clean["amount"].sum(), 2)         # no order lost on the way
log.record("mart by city", ["clean_orders", "golden_customers"], ["mart_revenue_city"], len(clean), len(mart_city))
```
```python hide-code
print(log.table().assign(inputs=lambda d: d["inputs"].map(", ".join), outputs=lambda d: d["outputs"].map(", ".join)).to_string(index=False))
```
<!--output-->
```text
                    step                                       inputs                       outputs  rows_in  rows_out
                 loading                                orders_export                    stg_orders    19700     19700
typing and deduplication                                   stg_orders                  typed_orders    19700     18000
              validation typed_orders, customers_crm, product_catalog clean_orders, rejected_orders    18000     17218
       customer matching                                customers_crm              golden_customers     5000      4198
        mart by category                clean_orders, product_catalog         mart_revenue_category    17218         4
            mart by city               clean_orders, golden_customers             mart_revenue_city    17218        12
```

This log **is** the lineage graph: each row links input tables to output tables. To answer "where does `mart_revenue_category` come from?", we just **walk up** the links, recursively. For impact analysis, we **walk down** them.

```python
def upstream(table, steps):
    found = set()
    for e in steps:
        if table in e["outputs"]:
            for source in e["inputs"]:
                found |= {source} | upstream(source, steps)
    return found
```

```python hide-code
def downstream(table, steps):
    found = set()
    for e in steps:
        if table in e["inputs"]:
            for output in e["outputs"]:
                found |= {output} | downstream(output, steps)
    return found
print("Where does mart_revenue_category come from?", sorted(upstream("mart_revenue_category", log.steps)))
print("What depends on customers_crm?             ", sorted(downstream("customers_crm", log.steps)))
print("What depends on product_catalog?           ", sorted(downstream("product_catalog", log.steps)))
```
<!--output-->
```text
Where does mart_revenue_category come from? ['clean_orders', 'customers_crm', 'orders_export', 'product_catalog', 'stg_orders', 'typed_orders']
What depends on customers_crm?              ['clean_orders', 'golden_customers', 'mart_revenue_category', 'mart_revenue_city', 'rejected_orders']
What depends on product_catalog?            ['clean_orders', 'mart_revenue_category', 'mart_revenue_city', 'rejected_orders']
```

The second question is that of **impact analysis**: if the CRM changes format, **five** tables are affected, including the two marts at the end of the chain (the reject table is affected too, because validation checks that the customer exists). The figure shows the same graph, as a catalog tool would display it.

```python hide
from matplotlib.colors import to_rgb
pos = {"orders_export": (0, 1.7), "product_catalog": (0, -0.1), "customers_crm": (0, -1.9),
       "stg_orders": (1, 1.7), "golden_customers": (1, -1.9), "typed_orders": (2, 1.7),
       "clean_orders": (3, 0.0), "rejected_orders": (3, 1.9), "mart_revenue_category": (4, 1.0), "mart_revenue_city": (4, -1.0)}
def color(t):
    return style.VIOLET if t in ("orders_export", "customers_crm", "product_catalog") else style.RED if t == "rejected_orders" else style.BLUE if t.startswith("mart_") else style.AQUA if t in ("clean_orders", "golden_customers") else style.ORANGE
def pale(c, a=0.22):
    return tuple(a * u + (1 - a) * 1 for u in to_rgb(c))
fig, ax = plt.subplots(figsize=(10.4, 4.6))
ax.axis("off"); ax.grid(False); ax.set_xlim(-0.55, 4.6); ax.set_ylim(-2.6, 2.6)
skip = {("customers_crm", "rejected_orders"), ("product_catalog", "rejected_orders")}     # read by the same validation step
for e in log.steps:
    for s in e["inputs"]:
        for o in e["outputs"]:
            if (s, o) not in skip:
                ax.annotate("", xy=(pos[o][0] - (0.4 if o.startswith("mart_") else 0.3), pos[o][1]), xytext=(pos[s][0] + 0.3, pos[s][1]), zorder=1,
                            arrowprops=dict(arrowstyle="-|>", color=style.MUTED, lw=1.3, shrinkA=0, shrinkB=0))
for tb_, (x, y) in pos.items():
    ax.text(x, y, tb_, ha="center", va="center", fontsize=8.4, color=style.INK, zorder=3,
            bbox=dict(boxstyle="round,pad=0.35", fc=pale(color(tb_)), ec=color(tb_)))
ax.set_title("Pipeline lineage: from left to right, from the source to the dashboard", fontsize=11)
fig.tight_layout(); style.save(fig, "ch05-lineage.png")
```
<!--output-->
```text
figure: ch05-lineage.png
```

![Lineage graph: three sources (orders, CRM, catalog) feed the staging area and then the clean orders, with a branch to the rejects (the link from the CRM and the catalog to the rejects, carried by the same validation step, is not drawn); the clean orders and the customers' golden records feed two marts, by category and by city.](figures/ch05-lineage.png)

> 💡 **The log, cheap insurance.** The tools on the market (dbt, Airflow, commercial catalogs) rebuild this graph automatically from the code of the transformations. The principle is the one we have just written: every process declares **what it reads and what it produces**.

### 5.4.3 A data catalog

The **catalog** is the directory of the tables: for each one, a description, a person in charge, a sensitivity, a freshness. Even in its most modest form (a spreadsheet kept up to date), it saves every newcomer from rediscovering what the others already know.

| Table | Description | Owner | Sensitivity | Updated |
|---|---|---|---|---|
| `clean_orders` | validated, deduplicated orders | sales | internal | every night |
| `golden_customers` | one row per customer, after reconciliation | shop owner | **personal** | every night |
| `rejected_orders` | refused rows with their reason | data steward | internal | every night |
| `mart_revenue_category` | revenue by category | management | public (within the company) | every night |

The **sensitivity** column decides everything else: who can read, how long we keep the data, and whether the table must be **pseudonymized** before it is shared.

### 5.4.4 Protecting people: the principles

As soon as a table contains a person, the law (in Europe, the GDPR) imposes three reflexes that are also good engineering practice: **data minimization** (collect and keep only what we need), **purpose limitation** (use the data only for the announced purpose) and **storage limitation** (do not keep it indefinitely). Technically, we distinguish two operations that are often confused:

- **pseudonymization** replaces the identifier (the name, the email) with a code. The person can still be **re-identified** by whoever holds the key or other information: in the eyes of the law, the data remains personal;
- **anonymization** makes re-identification impossible by any reasonable means. It is much harder to guarantee than people think.

### 5.4.5 Pseudonymizing: hashing is not enough

The first reflex is to replace the email with its **hash**: a one-way function, impossible to invert directly. This is not enough, because the attacker does not need to invert anything: they **compute the hash of every plausible email** and look at which ones match.

```python
import hmac

def fingerprint(value):                       # naive: same input, same hash, for everyone
    return hashlib.sha256(value.lower().encode()).hexdigest()

def pseudonym(value, secret_key):             # with a secret key: without the key, nothing to replay
    return hmac.new(secret_key, value.lower().encode(), hashlib.sha256).hexdigest()
```

Let us simulate the attacker. They know the **format** of the shop's addresses (first name, dot, last name, number) and have lists of common first and last names. They generate 1.6 million candidates, compute their hashes, and compare them with the "pseudonymized" column.

```python hide
t0 = len(set(crm["email"].str.lower()))
first_names = sorted(set(crm["first_name"].str.lower())); last_names = sorted(set(crm["last_name"].str.lower()))
dictionary = {fingerprint(f"{p}.{n}{i}@example.test"): True for p in first_names for n in last_names for i in range(1, 5001)}
emails = crm["email"].str.lower().unique()
naive = [fingerprint(e) for e in emails]
key = b"the-shop-secret-key"
protected = [pseudonym(e, key) for e in emails]
NUM("distinct addresses, candidates generated", (t0, len(dictionary)))
NUM("addresses recovered: naive hash, hash with a secret key", (sum(x in dictionary for x in naive), sum(x in dictionary for x in protected)))
```
<!--output-->
```text
NUM distinct addresses, candidates generated (4200, 1600000)
NUM addresses recovered: naive hash, hash with a secret key (4200, 0)
```

The result: **all** the addresses "anonymized" with a bare hash are recovered, and none of those protected by a secret key. The secret changes the nature of the problem: the attacker can no longer compute in advance, they would need the key. Hence the practical rules: a **secret key** kept **outside** the dataset, never published with it, and renewed if it leaks.

> ⚠️ **Pseudonymizing does not make data anonymous.** Even without an email, a person can be recognized by **the combination** of their attributes: city, first name, signup date. These are called **quasi-identifiers**.

Let us measure this. For each combination of attributes, we compute each person's **k**: the number of people who share exactly the same values (*k-anonymity*). A k of 1 means that the person is **unique**, and therefore identifiable by anyone who knows these attributes.

```python hide-code
people = cl.drop_duplicates("true_id").copy()
people["signup_year"] = people["signup_date"].str[:4]
def share_unique(cols):
    size = people.groupby(cols)["true_id"].transform("size")
    return round(100 * (size == 1).mean(), 1), int(size.min())
combos = [("city", ["city"]), ("city + first name", ["city", "first_name"]), ("city + first name + signup year", ["city", "first_name", "signup_year"]),
          ("city + first name + signup date", ["city", "first_name", "signup_date"])]
print(pd.DataFrame([(n, *share_unique(c)) for n, c in combos], columns=["attributes kept", "unique people (%)", "smallest k"]).to_string(index=False))
```
<!--output-->
```text
                attributes kept  unique people (%)  smallest k
                           city                0.0         324
              city + first name                0.0           8
city + first name + signup year                1.5           1
city + first name + signup date               99.1           1
```

With the city, or the city and the first name, nobody can be identified (the smallest group has 8 people). Add the **exact** signup date, and **99%** of people become unique: a first name, a city and a day are enough to find them. The remedy is **generalization**: replacing the date with the year brings the share of unique people down to 1.5%. We lose analytical precision, we gain protection. The right level depends on the use, and this is precisely a **governance** decision, not a technical one.

> ✅ **Key takeaways (governance and protection).**
> - Governance means **named roles** (owner, steward), a **glossary**, **sensitivity levels** and access rules.
> - **Lineage** links each table to its sources; we build it by having each step **declare** its inputs and outputs, and use it to explain, to measure impact, to find a cause.
> - A **catalog** describes each table: meaning, person in charge, sensitivity, freshness.
> - A bare hash can be **replayed** with a dictionary; we need a **secret key** kept separately.
> - Pseudonymization is not anonymization: **quasi-identifiers** re-identify; we **generalize** and measure *k*-anonymity.

> 📒 **Practice.** Workbook, chapter 5: application 5.8 (lineage and pseudonymization) and exercises 5.10 and 5.11.
