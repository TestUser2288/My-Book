## 5.4 The analyst's good practices

The previous three sections gave the concepts and the measurements. This one turns them into **actions**: preparing a file to share (minimize, separate, pseudonymize, generalize), never publishing small groups, taking care over the outputs of models and charts, controlling access, and knowing what to do if there is a leak. It ends with the **checklist** that you can paste into your notebook before sending any file, and with the role of the person in charge of data protection.

### 5.4.1 Minimize and separate: preparing the service provider's file

The owner wanted to send "the CRM as it is". Here, step by step, is what an analyst does instead. The service provider wants to understand the relationship between age, region, acquisition channel, loyalty card, income, and satisfaction: they need neither names, nor emails, nor addresses, nor the exact birth date, nor the precise city.

1. **Minimize**: keep only the columns useful for the question (here: region, age band, channel, card, income, satisfaction).
2. **Separate**: the identity (name, email) stays in the shop's CRM; the analysis file has only a keyed **pseudonym** (5.2.3).
3. **Generalize**: city → region, birth year → ten-year band (5.3.3); income rounded to the thousand (5.2.4).
4. **Suppress small groups**: the rows of groups of fewer than 5 people are removed (5.3.3).
5. **Check**: measure the result (uniqueness, k) before sending.

```python
key = b"a-project-key-to-keep-outside-the-file"
outgoing, removed = P.prepare_outgoing(x, key, k=5)
print(outgoing.head(3).to_string(index=False))
print("rows sent:", len(outgoing), "out of", len(x), "| rows removed (groups of fewer than 5):", removed)
```
<!--output-->
```text
   pseudonym   region      band acquisition_channel  loyalty_card  rounded_income  avg_satisfaction
c_4041093c97 Region 1 1935-1944                Shop             1         16000.0              2.89
c_d1286184b4 Region 1 1935-1944                Shop             1         22000.0              3.99
c_1ace5aa99c Region 1 1935-1944                Shop             1         27000.0              4.05
rows sent: 5921 out of 6000 | rows removed (groups of fewer than 5): 79
```

The outgoing file has 5,921 rows out of 6,000: the 79 customers in groups that were too small have been removed. The rows displayed have the same quasi-identifiers: nothing in these columns tells them apart (the function sorts the rows by value, so that the order of the customer numbers cannot be guessed). The file no longer has any name, email, internal identifier, city, or birth year; the four remaining quasi-identifiers are generalized. Reread it with the three questions of 5.2.5: a customer **can no longer be singled out** by these four columns (the smallest group has 5 people); **linkage** is possible only with information that is already very general; that leaves **inference**, which we measured in 5.3.6. This is not an anonymous file in the strict sense (a person who knew the key could recover the pseudonyms, and the rounded income and the satisfaction are still individual values), but the risk is **greatly reduced** and the process is **documented**.

> 🧭 **In practice.** Keep the **code** that prepares the outgoing file (like the function above) rather than the file itself: if the data change, you can redo the same preparation exactly, and the way the file was made is part of the documentation of chapter 4. Note the value of k, the key used (its name, not its value), the date, the recipient, and the purpose.

### 5.4.2 Small counts: do not publish a group of three people

Protection is not only about files of rows: a **summary table** can also expose people when a cell counts very few individuals. "Two customers in City E without a loyalty card buy through social media" is almost as good as a name for anyone who knows the city. The common rule is to **mask or merge the cells whose count is below a threshold** (5 or 10, depending on the organization).

Take the number of customers by city, acquisition channel, and loyalty card: 20 × 3 × 2 = 120 cells.

```python
ct = pd.crosstab(x["city"], [x["acquisition_channel"], x["loyalty_card"]])
small = ct < 5
print("cells:", ct.size, "| cells with fewer than 5 customers:", int(small.sum().sum()), "| smallest count:", int(ct.min().min()))
print(ct.where(~small, "<5").loc[small.any(axis=1)].head(3).to_string())
```
<!--output-->
```text
cells: 120 | cells with fewer than 5 customers: 7 | smallest count: 2
acquisition_channel Shop     Social     Website    
loyalty_card           0   1      0   1       0   1
city                                               
City L                55  30     17  <5      41  20
City N                47  19     10  <5      41  24
City O                34  22      9  <5      32  13
```

Seven cells are masked, with counts as low as 2. But **masking is not enough** if the totals are published too: when a row has a single masked cell, its value can be found by **subtraction**. This is the problem of **complementary disclosure**.

```python
row_total = ct.sum(axis=1)
visible = ct.where(~small, 0).sum(axis=1)
recovered_cells = (row_total - visible)[small.sum(axis=1) == 1]
true_masked = ct.where(small, 0).sum(axis=1)[small.sum(axis=1) == 1]
print("rows with exactly one masked cell:", len(recovered_cells), "| values recovered by subtraction:", int((recovered_cells == true_masked).sum()))
```
<!--output-->
```text
rows with exactly one masked cell: 7 | values recovered by subtraction: 7
```

All seven masked values are recovered exactly. The remedy is **complementary suppression** (also mask another cell in the row and in the column) or, more simply, **merging**: combine categories (two neighboring cities, two channels) until no cell is too small. Remember the golden rule: **publish only groups large enough for no one to be recognized in them, and check that the totals do not give away what you mask**.

> ⚠️ **Pitfall.** Small counts hide in **filters**. An interactive dashboard that can be filtered by city, age band, channel, and card goes down, in a few clicks, to a group of one person. If you build a dashboard, apply the threshold **in the calculation**, not in the display.

### 5.4.3 Outputs: models, charts, and screenshots

We think of data files, and rarely of the **outputs** of the analysis, which also contain data.

- A **scatter plot** in which each point is a customer is a data file in disguise. A chart of **aggregates** (means by group) is safer, **provided** the groups are large enough and the count is visible.
- A **mean by group** of three people is individual information. In the shop's table, crossing city and ten-year band creates 150 groups, 29 of which have fewer than 5 customers: a map or a ranking "by city and age" would expose some of them.
- A **model** can **memorize** particular cases: a very deep tree or a nearest-neighbor model almost reproduces training rows. Sharing a model, its rules, or its detailed outputs sometimes amounts to sharing data; share **overall metrics** and, if needed, a simple model.
- **Screenshots** (an Excel table, a query, a dashboard) often contain names, emails, or identifiers that no one noticed. Reread every screenshot before you send it or paste it into a presentation, and keep screenshots **in the same vault** as the data.
- **Intermediate exports** (a CSV left on the desktop, a "test" sheet in a workbook, a notebook with the output of a `head()` of the CRM) are where leaks most often begin. A shared notebook keeps the **outputs** of its cells: clear them before sharing.

### 5.4.4 Access, logs, and what to do if there is a leak

Here are a few security principles that you do not have to implement alone, but that you should know and ask for.

- **Least privilege**: each person can access only the data they need. Campaign analysis does not need names; customer service does not need income.
- **Separation**: the identity, the lookup table, and the key are **never** in the same place as the analysis data (5.2.3).
- **Logs**: knowing who accessed what, and when, is the condition for investigating after an incident; a file that circulates without a trace cannot be tracked down.
- **Transfer**: never send a file of personal data as an unprotected attachment; use a controlled sharing space, with an expiration date, or an encrypted file whose password goes through **another channel**.
- **Service providers**: a contract or a clause states what the service provider may do with the data, where they are stored, when they are **destroyed**, and whether they may be passed on to a third party.
- **Storage**: delete working copies as soon as the purpose has been achieved; an extract that has been lying around for a year is a risk without a benefit.

And what if, in spite of everything, **a file went to the wrong address**, or a workbook was published by mistake? Protection frameworks generally include an **obligation to react quickly** (inform the person in charge of data protection, sometimes the authority and the people concerned, within a short time: **check this in your country**). For the analyst, what to do is simple, and is rehearsed in advance:

1. **Stop the spread** (remove access, recall the message, revoke the link).
2. **Immediately tell** the person in charge of data protection (or management), without waiting until you have "understood everything" or formed an idea of how serious it is.
3. **Describe** what went out: which file, which columns, how many people, to whom, since when; the list of columns and the uniqueness measurement of the previous sections are useful here.
4. **Preserve the evidence** (logs, messages), without erasing anything.
5. **Let others decide**: it is up to the person in charge, with the lawyers, to decide on notifications; the analyst provides the facts.

### 5.4.5 The checklist before sending a file

Here is the list we advise you to copy out. It is deliberately short: a list really gets used if it fits on one page.

| # | Question | How to check |
|----|----------------------------------------|------------------------------------|
| 1 | What is the **purpose**? Is it compatible with the collection? | one written sentence, approved by the person responsible |
| 2 | Is each column **necessary**? | classification of the columns (5.1.2), removal of the others |
| 3 | Is there a **direct identifier** left (name, email, phone, internal identifier)? | review of the names **and the contents** of columns |
| 4 | Have the identifiers been replaced with a **keyed pseudonym**? | no hash without a key (5.2.2) |
| 5 | Are the **quasi-identifiers** generalized? | city, age, date reduced |
| 6 | What is the file's **k**? How many rows are unique? | `group_sizes`, `k_stats` (5.3.2) |
| 7 | Are there **small groups** in the tables? Do the totals give away a masked value? | threshold applied, complementary disclosure (5.4.2) |
| 8 | Is **linkage** possible (date and amount, for example)? | uniqueness test on the transaction columns (5.3.5) |
| 9 | Are the **sensitive values** diverse within the groups? | l-diversity (5.3.6) |
| 10 | Who receives the file, **how**, and until **when**? | secure channel, duration, destruction clause |
| 11 | Are the key and the lookup table **somewhere else**? | not in the same folder, nor sent together |
| 12 | Is this process **documented**? | transfer note: date, recipient, value of k, masking rule |

Some of the checks (3, 6) can be automated. The function `check_before_sending` looks for columns whose **name** or **content** suggests a direct identifier (email, phone) and computes k and the number of unique rows. Let us apply it to the raw CRM, to the table of 5.3, and to the outgoing file of 5.4.1.

```python
cases = {"raw CRM": (crm, ["city", "birth_date", "postal_code"]), "customers + profile": (x, QI), "outgoing file": (outgoing, P.QI_OUT)}
for name, (df, qi) in cases.items():
    c = P.check_before_sending(df, qi)
    print(f"{name:20s} suspects: {c['suspect_columns'] or 'none'} | k = {c['k_min']} | unique rows: {c['unique']} | ready to send: {c['ok']}")
```
<!--output-->
```text
raw CRM              suspects: ['crm_id', 'first_name', 'last_name', 'email', 'phone', 'birth_date'] | k = 1 | unique rows: 6308 | ready to send: False
customers + profile  suspects: ['customer_id'] | k = 1 | unique rows: 1581 | ready to send: False
outgoing file        suspects: none | k = 5 | unique rows: 0 | ready to send: True
```

The raw CRM fails with six suspect columns and 6,308 unique rows (not counting the 424 rows in which one of the three columns is empty, which the calculation ignores); the customers + profile table fails because of the internal identifier and its 1,581 unique rows; only the outgoing file passes. This automatic check is a **safety net**, not a **judge**: it sees neither the purpose, nor linkage with a source it does not know, nor an identifier disguised under a harmless column name. A review by a person is still mandatory.

### 5.4.6 The person in charge of data protection

Many organizations appoint a person or a team in charge of data protection (in some frameworks, a **data protection officer**, mandatory depending on the size or nature of the processing; the title and the obligations vary from country to country). Their duties are generally to **advise** on processing operations, keep the **record** of processing operations, be the **point of contact** for individuals and for the supervisory authority, and help handle **rights requests** and **incidents**.

For the analyst, good conduct comes down to three habits. **Ask early**: for each new project, new use, new external recipient, or new kind of data, consult them before building, not after. **Bring facts**: the list of columns, the uniqueness, the k, the inventory of copies, everything this chapter teaches you to produce. **Keep a record**: the choices of minimization, generalization, and threshold are written in the dataset's documentation (chapter 4), so that they can be explained, checked, and redone.

```python hide
print("NUM n_outgoing", len(outgoing)); print("NUM n_removed", removed)
print("NUM n_cells", int(ct.size)); print("NUM n_small", int(small.sum().sum())); print("NUM min_cell", int(ct.min().min()))
print("NUM n_recovered_cells", len(recovered_cells)); print("NUM n_recovered_ok", int((recovered_cells == true_masked).sum()))
cb = g.groupby(["city", "band"]).size(); print("NUM n_cb", len(cb)); print("NUM n_cb_small", int((cb < 5).sum()))
for name, (df, qi) in cases.items():
    c = P.check_before_sending(df, qi); print("NUM check", name, len(c["suspect_columns"]), c["k_min"], c["unique"], c["ok"])
```
<!--output-->
```text
NUM n_outgoing 5921
NUM n_removed 79
NUM n_cells 120
NUM n_small 7
NUM min_cell 2
NUM n_recovered_cells 7
NUM n_recovered_ok 7
NUM n_cb 150
NUM n_cb_small 29
NUM check raw CRM 6 1 6308 False
NUM check customers + profile 1 1 1581 False
NUM check outgoing file 0 5 0 True
```

> ✅ **Key takeaways.** An outgoing file is **built**: minimize, separate (keyed pseudonym), generalize, suppress small groups, check. Tables have risks of their own: do not publish small counts, and check that the totals do not reveal them. Take care over outputs (charts, models, screenshots, notebooks). Plan what to do about a leak before it happens. Before sending anything, go through the checklist: purpose, columns, identifiers, pseudonyms, k, small groups, linkage, diversity, recipient, keys, documentation.

> 📒 **Practice.** Workbook, chapter 5: application 5.7, exercises 5.11 and 5.12.
