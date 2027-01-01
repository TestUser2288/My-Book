## 5.1 Personal data and principles

Before you can protect a file, you have to know **what needs protecting in it**. This section sets out the vocabulary (identifiers, quasi-identifiers, sensitive data) and the principles shared by most data protection frameworks, then applies them to the shop's CRM: which columns are at risk, how to read a consent field written in seven ways, and why deleting a person means knowing **how many rows** describe them.

### 5.1.1 What personal data is

**Personal data** is information that relates to an **identified or identifiable** person. The decisive word is the second one: data do not need to carry a name to be personal; it is enough that someone could, **by reasonable means**, find out who they are about. A customer number, an email address, a phone number, a loyalty card number, an IP address, a sufficiently detailed purchase history: all of these are personal data. Revenue by channel is not: it is not about any one person.

There are two practical consequences. First, whether data are personal depends **on the context and on what they can be matched with**. A birth year alone points to no one; combined with a city, a purchase channel, and a loyalty card, it can point to a single person among 6,000 (we will measure this in 5.3). Second, the question is not "does this file contain a name?" but "**could someone find the person?**", and it comes up at every transformation, not only when the file is sent.

> 💡 **Intuition.** Think of a file as a masked crowd. Removing the names means removing the badges; but if everyone wears a coat of an unusual color, a scarf, and a cane, people in the crowd can still be recognized. The more "particular" a participant is (rare in the table), the easier they are to find.

### 5.1.2 Direct identifiers, quasi-identifiers, sensitive data

The columns of a file are usually sorted into three families, which do not call for the same vigilance.

- **Direct identifiers** point to a person on their own: last name, first name, email address, phone number, full postal address, customer or card number (when it circulates outside the organization), photograph.
- **Quasi-identifiers** point to no one separately but **identify people when combined**: city, postal code, birth date or birth year, sex, occupation, acquisition channel, signup date, loyalty card, and also the amount and date of an order.
- **Sensitive data** get stronger protection in most frameworks: health, origin, political or religious opinions, sex life, biometric data, criminal convictions. A home and decoration shop does not officially collect any; but a purchase history can **reveal** some (a health item, a religious item): inference matters as much as collection.

Here is how you would classify the columns of the shop's CRM before sending anything at all.

| Column | Family | Risk | Usual treatment |
|------------------------------|--------------------|------------|------------------------------------|
| `first_name`, `last_name` | direct identifier | high | remove, or replace with a pseudonym |
| `email`, `phone` | direct identifier | high | remove, or pseudonymize with a secret key (5.2) |
| `crm_id` | internal identifier | medium | replace with a pseudonym that cannot be deduced |
| `city`, `postal_code` | quasi-identifier | medium | generalize (city → region, postal code → first digits) |
| `birth_date` | quasi-identifier | high | reduce to the year, then to a band (5.3) |
| `signup_date` | quasi-identifier | medium | reduce to the year |
| `marketing_consent` | administrative data | low in itself | normalize (5.1.4) and respect it in use |
| `entry_source` | technical data | low | keep if useful |

A table like this is not final: you discuss it with the person in charge of data protection, and you **redo** it when the file changes. But it forces you to look at every column, which people too often skip when they export "the whole CRM".

### 5.1.3 The principles common to protection frameworks

The texts that protect personal data vary from one country to another, but almost all of them rest on the same principles. As an **example of a framework** (which does not replace legal advice, and from which yours may differ), the European data protection regulation states most of them; you will find these ideas under other names in the law of your country.

1. **Purpose.** Data are collected for a **specific, stated** goal (delivering an order, sending an offer), and they are not reused for an incompatible one. Sending the CRM to a service provider for an analysis is a **new use**: you have to ask whether customers would have expected it.
2. **Minimization.** You keep and pass on only the data **needed** for the goal. This is the principle that matters most for an analyst: the question "do I need this column?" is worth more than any masking tool.
3. **Legal basis.** Every processing operation rests on an accepted justification, for example: the contract (delivering the order), a legal obligation (keeping an invoice), legitimate interest, or the person's **consent** (sending marketing offers, in many frameworks).
4. **Accuracy.** Data must be correct and kept up to date: a duplicate, an outdated address, a contradictory consent are **quality defects that become compliance defects**.
5. **Storage limitation.** You do not keep data forever: a period is set, and the data are deleted or anonymized afterwards.
6. **Security.** Restricted access, encryption, logs: data are protected against loss and disclosure.
7. **People's rights.** A person can generally **access** their data, have them **corrected**, ask for their **erasure**, **object** to certain uses, and sometimes **take them elsewhere** (portability).
8. **Accountability.** The organization must be able to **demonstrate** that it follows these rules: keep a record of its processing operations, document its choices.

> 🧭 **In practice.** Before any export, ask yourself four questions, and write the answers in your transfer note: *What for?* (purpose); *Which columns are needed?* (minimization); *On what basis may we do it?* (legal basis); *Who will have access, and for how long?* (security, storage). If one of the answers is "I don't know", the file does not leave.

For the analyst, these principles have a very concrete effect. They turn data preparation into a **responsibility**: the cleaning work of chapter 1, the duplicate detection of section 1.3, and the reconciliation of chapter 3 are also **compliance** work, and conversely a clean file is easier to protect than a messy one.

### 5.1.4 Marketing consent and its codings

One example shows that data quality and data protection are two sides of the same work. The shop's CRM has a column, `marketing_consent`, which says whether the customer agreed to receive offers. Let us read what this column really contains.

```python
print(crm["marketing_consent"].fillna("(empty)").value_counts().to_string())
```
<!--output-->
```text
marketing_consent
yes        2411
(empty)    2161
Yes         703
1           687
Y           369
TRUE        338
YES         331
no          140
```

Seven ways of writing "yes" or nothing at all (and "no" for the test rows). For a mailing campaign, the reading rule to follow is the **cautious** one: only values that clearly express agreement count as consent; **an empty cell is not a yes**. Let us normalize, then count over the 7,000 rows that are not test rows. (To know which rows are tests and which rows belong to which customer, we use the **truth** file here; in a real situation, the deduplication of chapter 1 and section 2.5 would provide this grouping.)

```python
real = crm.merge(tcrm, on="crm_id").query("customer_id > 0").copy()
real["consent"] = real["marketing_consent"].isin(P.YES).astype(int)
print("rows with consent:", round(real["consent"].mean() * 100, 1), "% | empty rows:", round(real["marketing_consent"].isna().mean() * 100, 1), "%")
```
<!--output-->
```text
rows with consent: 69.1 % | empty rows: 30.9 %
```

There remains a trap that only duplicates reveal. When a customer appears on several rows (chapter 1, section 1.3, and section 2.5 showed where this comes from), those rows can **contradict each other**: one row says yes, the other is empty. How many customers are affected, and what difference does the rule we choose to settle the matter make?

```python
by_customer = real.groupby("customer_id")["consent"].agg(["min", "max", "size"])
print("customers on several rows:", int((by_customer["size"] > 1).sum()), "| customers with contradictory rows:", int(((by_customer["min"] == 0) & (by_customer["max"] == 1)).sum()))
print("consent if 'at least one row':", round((by_customer["max"] == 1).mean() * 100, 1), "% | if 'all rows':", round((by_customer["min"] == 1).mean() * 100, 1), "%")
```
<!--output-->
```text
customers on several rows: 950 | customers with contradictory rows: 397
consent if 'at least one row': 72.4 % | if 'all rows': 65.8 %
```

The two rules give different results: 72.4% of customers could be contacted under the "at least one row" rule (which **may** contact a person who has another row with no agreement on it), 65.8% under the cautious "all rows" rule. The gap of **6.6 points** represents customers we would contact **without being sure they agreed**. The choice is not statistical but ethical and legal; the analyst's job is to **make it visible**, document the rule chosen (chapter 4), and measure its effect.

> ⚠️ **Pitfall.** An empty cell is not an agreement, but it is not necessarily a refusal either: it is a **lack of information**. For a mailing, treat it as a no; for an analysis ("what share of customers agree?"), treat it as a **missing value** and report it.

### 5.1.5 People's rights: to delete, you first have to find

The owner mentioned a customer asking for their data to be erased. Deleting a person means **finding every row about them**, in every source. Yet we have seen that the CRM contains badly written duplicates: the same customer can appear on two or three rows, with emails that differ, are in capitals, or are missing.

Let us simulate an erasure request for the 950 customers who have several rows in the CRM. First method: look for the rows whose email is **exactly** the one the customer gave. Second method: normalize before comparing (lowercase, spaces removed).

```python
true_email = ident.set_index("customer_id")["email"]
dupl = real[real["customer_id"].isin(by_customer[by_customer["size"] > 1].index)].copy()
dupl["true_email"] = dupl["customer_id"].map(true_email)
exact = dupl["email"] == dupl["true_email"]
norm = dupl["email"].fillna("").str.strip().str.lower() == dupl["true_email"].str.lower()
print("rows concerned:", len(dupl), "| found by exact email:", int(exact.sum()), "| after normalization:", int(norm.sum()))
found = dupl.assign(ex=exact, no=norm).groupby("customer_id").agg(n=("ex", "size"), ex=("ex", "sum"), no=("no", "sum"))
print("customers with ALL their rows found: exact", int((found["n"] == found["ex"]).sum()), "| normalized", int((found["n"] == found["no"]).sum()), "out of", len(found))
```
<!--output-->
```text
rows concerned: 1950 | found by exact email: 1362 | after normalization: 1624
customers with ALL their rows found: exact 371 | normalized 628 out of 950
```

With the exact search, only 371 customers out of 950 are **entirely** erased; normalization brings this to 628. The other rows (email missing, invalid, or different) can only be found with the **fuzzy matching** methods of section 2.5, or with a shared internal key. The moral: **deduplication is also a compliance obligation**. An organization that erases "the row" of a person while leaving two copies of their name in the file has not honored the request. This is also the answer to the owner: deleting rows takes a second; **finding them all** is what takes time. In most frameworks, this right also has limits: an invoice that the law requires you to keep, for example, is not erased on request.

> 🧭 **In practice.** To be able to answer an access or erasure request, keep a **map**: which tables contain personal data, how they are linked (preferably by a shared key), and where the **copies** are (Excel exports, backups, files sent to service providers). Data you cannot locate are data you cannot protect.

```python hide
n_yes = int(real["marketing_consent"].isin(P.YES).sum())
print("NUM n_yes", n_yes); print("NUM n_empty", int(real["marketing_consent"].isna().sum()))
print("NUM pc_yes", round(real["consent"].mean() * 100, 1)); print("NUM pc_empty", round(real["marketing_consent"].isna().mean() * 100, 1))
print("NUM n_multi", int((by_customer["size"] > 1).sum())); print("NUM n_contra", int(((by_customer["min"] == 0) & (by_customer["max"] == 1)).sum()))
print("NUM pc_any", round((by_customer["max"] == 1).mean() * 100, 1)); print("NUM pc_all", round((by_customer["min"] == 1).mean() * 100, 1))
print("NUM consent_gap", round(((by_customer["max"] == 1).mean() - (by_customer["min"] == 1).mean()) * 100, 1))
print("NUM n_dupl_rows", len(dupl)); print("NUM n_exact", int(exact.sum())); print("NUM n_norm", int(norm.sum()))
print("NUM cu_exact", int((found["n"] == found["ex"]).sum())); print("NUM cu_norm", int((found["n"] == found["no"]).sum()))
```
<!--output-->
```text
NUM n_yes 4839
NUM n_empty 2161
NUM pc_yes 69.1
NUM pc_empty 30.9
NUM n_multi 950
NUM n_contra 397
NUM pc_any 72.4
NUM pc_all 65.8
NUM consent_gap 6.6
NUM n_dupl_rows 1950
NUM n_exact 1362
NUM n_norm 1624
NUM cu_exact 371
NUM cu_norm 628
```

> ✅ **Key takeaways.** Personal data are data that can be tied to a person **by reasonable means**, not only data that carry a name. Classify the columns (identifiers, quasi-identifiers, sensitive) before any export. The principles of purpose, minimization, legal basis, accuracy, limited storage, security, and people's rights guide the work; data quality (normalized consents, duplicates spotted) is a condition for respecting them.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 to 5.3.
