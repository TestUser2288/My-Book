## 5.2 Data sources

Data do not fall from the sky: someone **recorded** them, for a reason, at a given time, on a given population. This section teaches you to ask any source the questions that decide its value: who is in it, who is not, up to what date, who owns it, and what are we allowed to do with it.

### 5.2.1 The sources of a business

We sort sources by their **origin** and by the **way they are produced**.

- **Internal sources** are produced by the activity of the business: the **cash register** system and the online store (the *transactions*), the customer file (the *CRM*, for *customer relationship management*), returns, customer service, website logs. Their advantage is that they are **complete for what they record**, and free; their drawback is that they record only what the business thought worth recording.
- **External sources** come from elsewhere: **open** data published by government agencies or statistics offices, data from **partners** (a carrier, a platform), data **bought** from a specialized provider. They bring context that the business cannot produce (the population of a city, the weather), but their quality, license, and updates are beyond your control.
- **"Wild" spreadsheets** deserve a special mention: Excel files kept by hand in a department, with no rules, which often contain **the** number you need and appear in no inventory. They are precious and fragile, and their owner does not sleep the night before an IT migration.

We also contrast **primary** data, collected **to answer your question** (a survey that you design), and **secondary** data, collected for another purpose and reused (orders serve first to deliver, then to analyze). Secondary data are cheap and often exhaustive, but they do not necessarily measure what you need. Finally, collection is **passive** when it records behavior without stepping in (a click, a purchase) and **active** when it asks something of a person (a survey, an interview). Behavior lies less than statements do, but it does not say why.

Here are the files of this volume sorted in this way.

| File | Origin | Mode | The question it answers best |
|-------------------------|--------------------|----------------|------------------------------|
| `orders`, `order_lines` | internal, transactional | passive, secondary | what do we sell, when, to whom, through which channel? |
| `customers` | internal, CRM | passive (signup) | who are our customers? |
| `returns` | internal | passive | what gets returned, and why? |
| `daily_activity` | internal + weather | passive | how do sales vary with time and promotions? |
| `satisfaction_survey` | internal, **primary** | **active** | what do customers think? |
| `register_export_raw.csv` | internal, register export | passive | what do we sell in the store, receipt by receipt? |
| `sales_2025.xlsx` | internal, spreadsheet | passive | (same question, as a workbook, for chapter 2) |
| a table of cities (section 5.5) | **external**, open data | passive | how many people live around each city? |

### 5.2.2 The identity card of a source

Before you analyze a source, draw up its **identity card**: how many rows, what grain, what key, what period, what share of empty cells, what relationships with the other tables. This check takes a few lines; it is the best investment you can make at the start of a project.

```python
def card(name, d, key, date=None):
    return {"table": name, "rows": len(d), "columns": d.shape[1], "unique key": bool(d[key].is_unique),
            "empty (%)": round(100 * d.isna().mean().mean(), 1), "from": d[date].min().date() if date else "", "to": d[date].max().date() if date else ""}
cards = [card("customers", cust, "customer_id", "signup_date"), card("orders", orders, "order_id", "order_date"),
         card("lines", lines, "line_id"), card("returns", ret, "return_id", "return_date"), card("products", prod, "product_id"), card("survey", survey, "response_id", "response_date")]
print(pd.DataFrame(cards).to_string(index=False))
```
<!--output-->
```text
    table  rows  columns  unique key  empty (%)       from         to
customers  6000        8        True        0.0 2018-01-01 2025-12-30
   orders 36395        7        True       12.0 2023-01-01 2025-12-31
    lines 83905        7        True        0.0                      
  returns  5002        5        True        0.0 2023-01-06 2026-01-19
 products   120        7        True        0.0                      
   survey   958       12        True       11.3 2025-01-06 2026-01-14
```

This table tells us that each table has a unique key (which does not rule out duplicates: a form sent twice gets two numbers, see 5.3.5), that `orders` covers three full years, that `returns` runs on for a few days after the last orders (a return takes place after the purchase), and that the customers table starts in 2018 whereas the orders start only in 2023: the shop has customers who signed up **before** the period covered by the orders. A customer without an order is not an error: it is a dormant customer, or someone who signed up and never bought anything. Remember this last point: **the population of a file is not always the one its name suggests**.

Next, we check the **relationships** between the tables: each line must belong to an order, each order to a known customer.

```python
print("lines without an order:", int((~lines["order_id"].isin(orders["order_id"])).sum()))
print("orders from an unknown customer:", int((~orders["customer_id"].isin(cust["customer_id"])).sum()))
print("returns without a line:", int((~ret["line_id"].isin(lines["line_id"])).sum()))
chk = orders.merge(cust[["customer_id", "signup_date"]], on="customer_id")
print("orders placed before the customer signed up:", int((chk["order_date"] < chk["signup_date"]).sum()))
```
<!--output-->
```text
lines without an order: 0
orders from an unknown customer: 0
returns without a line: 0
orders placed before the customer signed up: 0
```

No anomalies: these tables were built without relationship errors. In a real business this is almost never the case, and this check of the **foreign keys** often reveals orders whose customer has been deleted, returns whose line cannot be found, or inconsistent dates. Volume II devotes a chapter to these quality checks.

### 5.2.3 Rights, licenses, and privacy

Being able to read a piece of data does not give you the right to use it. Four questions must be asked before you use a source, and the answers, **in writing**, are part of the analysis. What follows is deliberately general: the exact rules depend on the country and the industry, and should be checked with the right person in the business.

1. **Who owns the data?** Data collected by a partner are not yours; purchased data are governed by a contract.
2. **Under what license?** Open data are published under a license that sets out what you may do with them (reuse them, modify them, use them commercially) and what you must mention (the source, the date). Data without a license are not free to use by default.
3. **Are they personal data?** A customer file contains some: name, email address, purchase history. In many countries, a data protection law then requires a **purpose** (data are collected for a specific use), **minimization** (only what is necessary is kept), a limited **retention period**, and, depending on the case, the person's **consent**.
4. **What do we do with sensitive information?** Health, opinions, and origin call for stronger precautions.

The shop's file gives a concrete example of consent: `marketing_consent` is 1 for only 60.5% of the customers, and 92% of the customers have a valid address. The set of customers who are **reachable** for a campaign is therefore the intersection of the two: 3,353 customers out of 6,000, or 56%. A survey sent by email reaches only these customers: we will come back to this fact in 5.3.

#### Pseudonymizing is not anonymizing

Replacing a customer's name with their number (`customer_id`) is **pseudonymization**: the person no longer appears in plain sight, but they can still be identified by cross-checking, and the data generally remain personal data. An **anonymized** table no longer makes it possible to find a person, even with other information. The difference matters, because the law often treats the two differently.

An example shows it. For the shop's 6,000 customers, let us remove the names and keep four perfectly routine pieces of information: the city, the birth year, the acquisition channel, and the loyalty card.

```python
for cols in (["city"], ["city", "birth_year"], ["city", "birth_year", "acquisition_channel", "loyalty_card"]):
    size = cust.groupby(cols)["customer_id"].transform("size")
    print(f"{len(cols)} variable(s): {100 * (size == 1).mean():.1f}% of customers are unique; smallest group: {size.min()}")
```
<!--output-->
```text
1 variable(s): 0.0% of customers are unique; smallest group: 50
2 variable(s): 3.4% of customers are unique; smallest group: 1
4 variable(s): 26.4% of customers are unique; smallest group: 1
```

With the city alone, no customer is unique. With the city and the birth year, 3.4% of the customers are alone in their group; with four variables, 26.4% are, which is **about one customer in four**. For these people, anyone who knows their city, birth year, channel, and card can find their row, and their purchase history. These variables are called **quasi-identifiers**. The classic defense is ***k*-anonymity**: allow publication only if each combination of quasi-identifiers covers at least *k* people (five, for example), even if this means grouping ages into bands.

> ⚠️ **Pitfall.** "There are no names in the file" does not mean "the file is anonymous". Before you share a dataset outside the team, count the unique combinations of its descriptive columns.

### 5.2.4 The bias of the source

Every source observes a **part** of the world, and that part is not chosen at random. The resulting bias, called **selection bias**, cannot be seen in the data themselves: a file does not tell you what it does not contain. Four situations come up again and again.

- **The customers who speak up.** The reviews left on a site come from people who have a reason to write one, very happy or very unhappy: their average rating is not that of all customers.
- **The survivors.** An analysis of "current" customers says nothing about those who left: this is **survivorship bias**, which leads you to study the traits of the winners while forgetting that the losers had them too.
- **The channels observed.** A web analytics tool sees only the visitors of the website; the cash register system sees only the customers of the store.
- **The reachable customers.** A contact file contains only the people who gave their email address and their consent.

Here is an example with numbers from the shop: suppose the team estimates the business's **return rate** from the website's system alone, because that is where returns are easiest to record and track.

```python
l_ret = lines.merge(orders[["order_id", "channel"]], on="order_id").assign(returned=lambda d: d["line_id"].isin(ret["line_id"]))
rates = l_ret.groupby("channel")["returned"].agg(lines="size", returned="sum", rate="mean")
print(rates.assign(rate=(100 * rates["rate"]).round(1)).to_string())
print(f"return rate, all channels: {100 * l_ret['returned'].mean():.1f}%")
```
<!--output-->
```text
         lines  returned  rate
channel                       
Shop     39362      1211   3.1
Social    9071       605   6.7
Website  35472      3186   9.0
return rate, all channels: 6.0%
```

The Website channel accounts for 42% of orders, and its return rate is **9.0%**, against 3.1% for the Shop channel and 6.0% for all lines together. Estimating the business's return rate from the website alone **overestimates** it by 3.0 percentage points, or 51% in relative terms: an error that could prove costly in a decision (revising the returns policy, renegotiating with a supplier).

The same reasoning applied to the **average order value** produces almost no bias: it is \$99.77 on the Website, \$100.90 in the Shop, and \$100.38 over all orders, because order values are very similar from one channel to the next. The lesson is important: **selection distorts a number only if it is linked to what you are measuring**. The only way to know is to **compare with a more complete source** when you have one, and to **say which population the source observes** when you do not.

### 5.2.5 Choosing a source

The right source depends on the question. The following table sums up the reasoning; the last column is the one people forget.

| Question | Suitable source | Alternative | The trap to avoid |
|---|---|---|---|
| How much did we sell last quarter? | transactions (register, website) | accounting dashboard | confusing order, line, and revenue **net** of returns |
| Who are our best customers? | transactions + CRM | survey | a "good customer" depends on the period and the definition |
| Are customers satisfied? | survey (primary) | online reviews, customer service | nonresponse, and only some customers speak up |
| Why did a customer leave? | interviews, targeted survey | purchase history (the "when", not the "why") | confusing behavior and motivation |
| Is our store well located? | open data (population, income) + customers | purchased data | the administrative area is not the trade area |
| What are competitors' prices? | manual checks, automated collection (5.5) | purchased data | terms of use of the sites collected |

> ✅ **Key takeaways.**
> - Sort every source by its **origin** (internal or external), its **mode** (passive or active, primary or secondary), and its **population**: who is observed, and who is not?
> - Draw up an **identity card** (rows, grain, key, period, empty cells) and check the **relationships** between tables before any analysis.
> - Document the **rights**: ownership, license, personal data, consent, purpose.
> - **Pseudonymizing is not anonymizing**: count the unique combinations of quasi-identifiers.
> - A source is never neutral: the **selection** of what it observes can distort a number, and only a comparison with another source, or reasoning about how the data were collected, lets you see it.

> 📒 **Practice.** Workbook, chapter 5: application 5.1 (a table's identity card), exercises 5.5 and 5.6.

```python hide
print("NUM pc_consent", round(float(cust["marketing_consent"].mean()), 4)); print("NUM pc_email", round(float(cust["valid_email"].mean()), 4))
reach = (cust["marketing_consent"] == 1) & (cust["valid_email"] == 1)
print("NUM n_reachable", int(reach.sum())); print("NUM pc_reachable", round(float(reach.mean()), 4))
for k, cols in ((2, ["city", "birth_year"]), (4, ["city", "birth_year", "acquisition_channel", "loyalty_card"])):
    print(f"NUM pc_unique{k}", round(float((cust.groupby(cols)["customer_id"].transform("size") == 1).mean()), 4))
order_values = lines.groupby("order_id")["amount"].sum().rename("order_value").reset_index().merge(orders[["order_id", "channel"]], on="order_id")
gb = order_values.groupby("channel")["order_value"].agg(["count", "mean"])
print("NUM pc_website", round(float(gb.loc["Website", "count"] / gb["count"].sum()), 4)); print("NUM order_value_website", round(float(gb.loc["Website", "mean"]), 4))
print("NUM order_value_shop", round(float(gb.loc["Shop", "mean"]), 4)); print("NUM order_value_all", round(float(order_values["order_value"].mean()), 4))
print("NUM rr_website", round(float(rates.loc["Website", "rate"]), 4)); print("NUM rr_shop", round(float(rates.loc["Shop", "rate"]), 4)); print("NUM rr_all", round(float(l_ret["returned"].mean()), 4))
print("NUM rr_gap", round(float(rates.loc["Website", "rate"] - l_ret["returned"].mean()), 4)); print("NUM rr_gap_rel", round(float(rates.loc["Website", "rate"] / l_ret["returned"].mean() - 1), 4))
```
<!--output-->
```text
NUM pc_consent 0.605
NUM pc_email 0.9207
NUM n_reachable 3353
NUM pc_reachable 0.5588
NUM pc_unique2 0.0338
NUM pc_unique4 0.2635
NUM pc_website 0.4249
NUM order_value_website 99.7663
NUM order_value_shop 100.8971
NUM order_value_all 100.3753
NUM rr_website 0.0898
NUM rr_shop 0.0308
NUM rr_all 0.0596
NUM rr_gap 0.0302
NUM rr_gap_rel 0.5066
```
