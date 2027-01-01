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


> ✅ **Key takeaways.** Personal data are data that can be tied to a person **by reasonable means**, not only data that carry a name. Classify the columns (identifiers, quasi-identifiers, sensitive) before any export. The principles of purpose, minimization, legal basis, accuracy, limited storage, security, and people's rights guide the work; data quality (normalized consents, duplicates spotted) is a condition for respecting them.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 to 5.3.


## 5.2 Pseudonymization and anonymization

People often believe that it is enough to "make the file anonymous" by replacing names with codes. This section shows why this belief is wrong, what **pseudonymization** really protects, how to do it properly (a secret key, a lookup table kept apart), and what more it takes to speak of **anonymization**. It goes through the usual techniques (suppression, masking, generalization, noise, synthetic data) and measures, for several of them, **what they make you lose**.

### 5.2.1 Pseudonymizing: replacing the identifier with a code

To **pseudonymize** is to replace a direct identifier (a name, an email, a customer number) with a code, the **pseudonym**, so that the file no longer shows who is who. The rows remain **linked to each other**: customer "c_0412" is the same from one order to the next, which lets you rebuild a purchase history, compute an order frequency, or measure a return rate per customer. This is exactly what makes pseudonymization useful for analysis.

The right way to proceed comes down to three rules. **Draw random pseudonyms** (which cannot be deduced from the identifier); **store the lookup table** (identifier ↔ pseudonym) **somewhere else**, with restricted access; **send the pseudonymized file alone**. Here is the principle on the customers table.

```python
rng = np.random.default_rng(42)
pseudo = pd.Series([f"c_{v:08d}" for v in rng.choice(10**8, size=len(x), replace=False)], index=x["customer_id"])
lookup = pseudo.rename("pseudonym").reset_index()                       # to be kept apart, under lock and key
outgoing = x.assign(pseudonym=x["customer_id"].map(pseudo)).drop(columns=["customer_id"]).sort_values("pseudonym")
print(outgoing[["pseudonym", "city", "birth_year", "acquisition_channel"]].head(3).to_string(index=False))
```
<!--output-->
```text
 pseudonym   city  birth_year acquisition_channel
c_00051872 City I        1993             Website
c_00056811 City J        2002                Shop
c_00106742 City L        1980                Shop
```

The outgoing file no longer contains any `customer_id`. Two details matter. We **sorted by pseudonym**: in the original order, the first row would be customer 1, the second customer 2, and the order of the rows alone would undo the work. And the fixed seed (`42`) is there only to make the book reproducible: in real life, pseudonyms are drawn **without a known seed** (with the `secrets` module, for example), otherwise anyone can repeat the draw. For what follows, keep two ideas in mind. First, the lookup table is **the weak point**: whoever holds it undoes the pseudonymization in one step, so it must be protected like a secret. Second, and above all, the remaining columns (`city`, `birth_year`, `acquisition_channel`, and so on) are **quasi-identifiers**: the pseudonym does not protect them (section 5.3).

### 5.2.2 Hashing without a key does not protect

A common temptation is to make the pseudonym **from the identifier**, with a **hash** function (SHA-256, for example). A hash turns any text into a fingerprint of 64 characters, and no reverse calculation leads from the fingerprint back to the text: this is called a one-way function. The same text always gives the same fingerprint, which preserves the links between rows. It looks perfect, and it is not.

The flaw is that hashing is **deterministic and public**: anyone can compute the fingerprint of a text they imagine. To find the email hidden behind a fingerprint, it is enough to **hash all the plausible emails** and compare: this is a **dictionary attack**. The addresses of the shop's customers have the form `first.last@domain`. Suppose an attacker has a directory of names (here, the list of identities) and knows three common domains: they build the candidate addresses, hash them, and compare with the fingerprints in the "protected" file.

```python
hashes = ident["email"].map(P.sha256)                        # file "anonymized" by hashing
dico = P.directory(ident)                                    # fingerprint -> email, for all the plausible addresses
recovered = hashes.isin(dico.keys())
print("candidate addresses:", len(dico), "| fingerprints recovered:", int(recovered.sum()), "out of", len(hashes), f"({recovered.mean() * 100:.1f}%)")
```
<!--output-->
```text
candidate addresses: 17985 | fingerprints recovered: 5142 out of 6000 (85.7%)
```

The attack recovers **more than 85%** of the addresses. The others carry a number (`first.last63@…`) that the dictionary had not anticipated; a richer dictionary would recover them too. The calculation is **instantaneous**: 17,985 addresses are tested in a fraction of a second.

The case of **numeric identifiers** is even worse. If the pseudonym is the hash of the customer number (1, 2, 3, and so on), the space to explore is tiny: we try every integer up to 100,000.

```python
id_table = {P.sha256(i): i for i in range(1, 100_001)}
ids_found = ident["customer_id"].map(P.sha256).isin(id_table.keys())
print("identifiers recovered:", int(ids_found.sum()), "out of", len(ident), "with", len(id_table), "tries")
```
<!--output-->
```text
identifiers recovered: 6000 out of 6000 with 100000 tries
```

Every identifier is recovered. The lesson is general: **a hash protects an unpredictable secret, not a predictable identifier**. As soon as the set of possible inputs is small (numbers), structured (first.last@domain), or guessable (birth dates, phone numbers), a bare hash is only a disguise.

> ⚠️ **Pitfall.** "We hashed the emails, so the file is anonymous" is one of the most widespread mistakes. A hash **without a key** is **not** sufficient protection for predictable identifiers.

### 5.2.3 Keyed hashing, and the separate lookup table

The remedy comes down to one word: **the key**. A keyed hash (for example HMAC with SHA-256) mixes a **secret key** with the identifier before hashing. Without the key, the dictionary attack is impossible: the attacker can compute all the fingerprints they like, and none will match those in the file.

```python
key = b"demonstration-key-to-keep-outside-the-file"
keyed = ident["email"].map(lambda e: P.hmac256(e, key))
print("keyed fingerprints recovered by the same dictionary:", int(keyed.isin(dico.keys()).sum()), "out of", len(keyed))
```
<!--output-->
```text
keyed fingerprints recovered by the same dictionary: 0 out of 6000
```

None. Keyed hashing also keeps the useful property of hashing: **the same email always gives the same fingerprint**, so two files pseudonymized with the same key can be **matched** without anyone seeing the address. Let us check this by matching the CRM and the website export on their addresses (after normalizing to lowercase, without spaces).

```python
site = pd.read_csv(os.path.join(P.D, "site_orders.csv"))
nm = lambda s: s.dropna().str.strip().str.lower()
kc = set(nm(crm["email"]).map(lambda e: P.hmac256(e, key))); ks = set(nm(site["customer_email"]).map(lambda e: P.hmac256(e, key)))
print("shared addresses, seen by key:", len(kc & ks), "| seen in clear:", len(set(nm(crm["email"])) & set(nm(site["customer_email"]))))
```
<!--output-->
```text
shared addresses, seen by key: 2845 | seen in clear: 2845
```

Matching by keyed fingerprints gives exactly the same result as matching in clear: pseudonymization has **preserved the usefulness** (the sources can be linked) while removing the address from the file. Three precautions: the key is **long, random, and stored outside the file** (a vault or a secrets manager, never in shared code); **normalize before hashing** (otherwise `Jane@…` and `jane@…` give two pseudonyms); **change the key** from one project to the next if you do not want a service provider to be able to link its files together.

> 💡 **Intuition.** A bare hash is a padlock whose four-digit code everyone knows; a keyed hash is a padlock whose code is long and secret. And the **lookup table** (5.2.1) is the same idea in another form: the secret is the register that links the pseudonym to the person.

### 5.2.4 Other techniques: what they protect, what they cost

Pseudonymization deals only with **identifiers**. For quasi-identifiers and values, there are other techniques, which remove information in exchange for protection. Each row of the following table is a choice.

| Technique | Example | What it protects | What it costs |
|----------------------|------------------------------|------------------------|------------------------|
| **Suppression** | remove `first_name`, `last_name`, `phone` | the direct identity | the information in the column |
| **Masking** | `z***@courier.test` | against reading at a glance | little: the domain stays useful |
| **Generalization** | birth year → ten-year band; city → region | against recognition by linkage | the detail of the analysis (5.3) |
| **Perturbation** | add noise to an income, round it | the exact value | the precision of the statistics |
| **Aggregation** | provide only totals by group | the individual | all individual detail |
| **Sampling** | pass on only part of the rows | the certainty that a person is in the file | precision, through the sample size |
| **Encryption** | transform with a key, reversibly | against reading without the key | nothing for the holder of the key; no protection once decrypted |
| **Synthetic data** | make up rows that look like the real ones | real individuals (in principle) | the relationships that are not reproduced |

Let us measure two of these costs on the estimated annual income, which is related to age (correlation of 0.36).

```python
rng = np.random.default_rng(42)
noisy = x["annual_income"] + rng.normal(0, 5000, len(x))
rounded = (x["annual_income"] / 1000).round() * 1000
r = lambda s: round(float(np.corrcoef(x["age"], s)[0, 1]), 3)
print("age-income correlation: raw", r(x["annual_income"]), "| noisy", r(noisy), "| rounded to 1,000", r(rounded))
print("mean: raw", round(x["annual_income"].mean()), "| noisy", round(noisy.mean()), "| standard deviation: raw", round(x["annual_income"].std()), "| noisy", round(noisy.std()))
```
<!--output-->
```text
age-income correlation: raw 0.36 | noisy 0.332 | rounded to 1,000 0.36
mean: raw 28322 | noisy 28280 | standard deviation: raw 11212 | noisy 12305
```

Gaussian noise with a standard deviation of \$5,000 **barely changes the mean** (the noise averages out), but it **inflates the standard deviation** and **weakens the correlation** (from 0.36 to about 0.33): this is the typical trade-off, and the smaller the groups you look at, the more visible it is. Rounding to \$1,000 costs the analysis much less, but it also protects much less: the income is still known to within \$500.

That leaves the temptation of **synthetic data**: since we cannot share the real rows, let us make up false ones. The simplest method is to draw each column separately from its own distribution. The means are then preserved, but **the links between columns disappear**.

```python
synth = pd.DataFrame({c: x[c].sample(frac=1, random_state=i).values for i, c in enumerate(["age", "annual_income"])})
print("age-income correlation: real", r(x["annual_income"]), "| synthetic (columns drawn independently)", round(float(np.corrcoef(synth["age"], synth["annual_income"])[0, 1]), 3))
```
<!--output-->
```text
age-income correlation: real 0.36 | synthetic (columns drawn independently) -0.003
```

The correlation of 0.36 has dropped to zero: the synthetic dataset **would no longer show the relationship between age and income**, which is precisely what the service provider wanted to study. Finer methods (generative models) reproduce the links better, but the more faithfully they reproduce the real rows, the more they risk **copying** individuals: a synthetic dataset is not automatically anonymous, and it is tested like any other (5.3).

### 5.2.5 Pseudonymization is not anonymization

The difference is **legal and practical**. In most frameworks, a **pseudonymized** file is still a file of **personal data**: as long as someone holds the key or the lookup table, or the person can be found by linkage, the protection rules apply (purpose, security, people's rights). An **anonymized** file is one in which people can **no longer** be found by any reasonable means, even by whoever produced it: the rules no longer apply, but the bar is high.

To judge whether a dataset is truly anonymous, we ask three questions, which many protection authorities use in similar forms:

1. **Singling out.** Can a person be isolated in the file (a row that has no twins)?
2. **Linkage.** Can this row be linked to another source (another file, a public register, someone's memory)?
3. **Inference.** Can something be deduced about a person **without even identifying them**, because their group is homogeneous?

If the answer to any of the three is "yes", the file is not anonymous. These are exactly the questions that section 5.3 turns into **measurements**: uniqueness and k-anonymity (singling out), the linkage attack (linkage), l-diversity (inference).

| | Pseudonymized | Anonymized |
|---|---|---|
| Direct identity removed | yes | yes |
| Possible way back to the person | yes, with the key or by linkage | no, not by any reasonable means |
| Personal data as defined by protection frameworks | **yes** | no |
| Usefulness for analysis | high (linked rows, exact values) | reduced (generalizations, noise, aggregates) |
| Most frequent mistake | believing you have anonymized | believing you have anonymized without testing it |


> ✅ **Key takeaways.** To pseudonymize is to replace the identifier with a code while keeping the links between rows: it is useful, but it **does not anonymize**. A hash without a key can be undone with a dictionary (more than 85% of the shop's emails, every customer number); a keyed hash and a lookup table kept apart hold up. Every technique (generalization, noise, synthesis) removes information: measure what you lose. A file is anonymous when people can be neither singled out, nor linked, nor inferred about: this has to be **tested**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 and 5.3, exercises 5.4 to 5.6.


## 5.3 Measuring the risk of re-identification

The previous section showed that a file without names is not anonymous for all that. We now have to **measure** this risk, with numbers, to decide what can be sent. We will follow the three questions of 5.2.5: **singling out** (how many people are unique?) with uniqueness and **k-anonymity**, **linkage** (can a row be linked to another source?) with the example of orders, and **inference** (do we learn something from a homogeneous group?) with **l-diversity**. We will end with **differential privacy**, which changes the point of view: instead of modifying the rows, it adds noise to the results.

### 5.3.1 Quasi-identifiers and uniqueness

The table that the owner would like to hand to the service provider contains, for the 6,000 customers, four ordinary columns: city, birth year, acquisition channel, and loyalty card; and some more private measures: estimated income, spending, satisfaction. No name, no email. How many customers are **unique** on these four columns, that is, the only one of their kind in the file?

For a given customer, we count the customers who share exactly the same values: this is the **size of their group**. A customer whose group has size 1 is **unique**: anyone who knows their four characteristics finds them with certainty. Let us add the columns one by one.

```python
QI = ["city", "birth_year", "acquisition_channel", "loyalty_card"]
rows = []
for k in range(1, 5):
    s = P.k_stats(x, QI[:k])
    rows.append([", ".join(QI[:k]), s["groups"], s["unique"], round(s["unique"] / len(x) * 100, 1)])
print(pd.DataFrame(rows, columns=["known columns", "groups", "unique customers", "% unique"]).to_string(index=False))
```
<!--output-->
```text
                                      known columns  groups  unique customers  % unique
                                               city      20                 0       0.0
                                   city, birth_year    1036               203       3.4
              city, birth_year, acquisition_channel    2088               830      13.8
city, birth_year, acquisition_channel, loyalty_card    2968              1581      26.4
```

The result is stark. The **city alone** points to no one (no unique customer); city and birth year already single out 3.4% of customers; adding the channel, 13.8%; with the loyalty card, **more than one customer in four (26.4%)** is unique. Four pieces of information that any relative, neighbor, or colleague may know are enough to pinpoint one customer in four.

Let us see what this means in practice. Imagine an employee of the service provider who knows that an acquaintance lives in City K, was born in 1992, came to the shop through the physical store, and has the loyalty card. They search the table they received.

```python
target = x.query("city == 'City K' and birth_year == 1992 and acquisition_channel == 'Shop' and loyalty_card == 1")
print(len(target), "row found\n" + target[["annual_income", "spend_2025", "avg_satisfaction"]].to_string(index=False))
```
<!--output-->
```text
1 row found
 annual_income  spend_2025  avg_satisfaction
       54000.0         0.0              4.61
```

Only one row matches: the employee has just learned the person's **estimated income**, **spending**, and **satisfaction**, although no name ever appeared in the file. This is the definition of a **re-identification**: the private values have been attached to a known person, through the quasi-identifiers alone.

![Share of unique customers by number of known columns (left) and distribution of group sizes for the four quasi-identifiers (right); groups of fewer than 5 people are in orange.](figures/ch05-uniqueness.png)


> ⚠️ **Pitfall.** People sometimes answer: "but the attacker does not know these four things". The danger is precisely that **you do not know what they know**. The uniqueness calculation does not say that the attack will take place: it says **how many people would be exposed if it did**. It is a safety test, just as a bridge is tested for a load we hope it will never carry.

### 5.3.2 k-anonymity

**k-anonymity** is the measure of this risk. A file is said to be **k-anonymous** for a set of quasi-identifiers if **each combination of values appears at least k times**: each person is then indistinguishable from at least k − 1 others. The smallest group gives the file's value of k. In our table, the smallest group has size 1: the file is **1-anonymous**, which means that it is not anonymous at all.

The calculation is a simple count of groups: we group by the quasi-identifiers and take the size of each group (`groupby(...).size()`, or here `group_sizes`, which copies the group's size onto each row). The distribution of sizes tells us how exposed the file is.

```python
gs = P.group_sizes(x, QI)
classes = pd.cut(gs, [0, 1, 2, 4, 9, 100], labels=["1", "2", "3-4", "5-9", "10 or more"]).value_counts().sort_index().rename_axis("group size")
print(pd.DataFrame({"customers": classes, "%": (classes / len(x) * 100).round(1)}).to_string())
print("customers in a group of fewer than 5:", int((gs < 5).sum()), f"({(gs < 5).mean() * 100:.1f}%)")
```
<!--output-->
```text
            customers     %
group size                 
1                1581  26.4
2                1366  22.8
3-4              1567  26.1
5-9              1293  21.6
10 or more        193   3.2
customers in a group of fewer than 5: 4514 (75.2%)
```

For a common threshold of k = 5, **more than three customers in four** (75.2%) are in a group of fewer than 5 people. There is nothing sacred about the threshold of 5: the larger k is, the stronger the protection and the more the information degrades. You choose it according to how sensitive the data are and the setting (who will receive the file?), and you **write it down** in the dataset's documentation.

### 5.3.3 Generalizing and suppressing to reach k

There are two levers for raising k. **Generalization** replaces a precise value with a broader one: a city with a region, a birth year with a ten-year band. It merges tiny groups into larger ones. **Suppression** removes the rows that remain isolated once the generalization is done.

Here, we group the 20 cities into **4 regions** of 5 cities, and the birth years into **ten-year bands** ("1985-1994"). Let us compare several recipes.

```python
g = P.generalize(x)
recipes = {"raw": QI, "city, 10-year band, channel, card": ["city", "band", "acquisition_channel", "loyalty_card"],
           "region, band, channel, card": ["region", "band", "acquisition_channel", "loyalty_card"], "region, band": ["region", "band"]}
res = pd.DataFrame({name: P.k_stats(g, cols) for name, cols in recipes.items()}).T
res["% to suppress for k = 5"] = (res["below_k"] / len(g) * 100).round(1)
print(res.to_string())
```
<!--output-->
```text
                                   groups  k_min  unique  below_k  % to suppress for k = 5
raw                                  2968      1    1581     4514                     75.2
city, 10-year band, channel, card     710      1     142      741                     12.4
region, band, channel, card           176      1      16       79                      1.3
region, band                           31      4       0        4                      0.1
```

Generalization brings the risk down very quickly. Going from city to region and from year to band, the number of unique customers falls from 1,581 to 16, and the number of customers in a small group from 4,514 to 79. The most generalized recipe (region and band only) has no unique customer but gives up the channel and the card. The recipe "region, band, channel, card" **keeps all four columns** and leaves only 79 customers to suppress to reach k = 5, or **1.3%**.

```python
ng = P.group_sizes(g, recipes["region, band, channel, card"])
k5 = g[ng >= 5]
print("rows kept:", len(k5), "| suppressed:", len(g) - len(k5), "| k obtained:", P.k_stats(k5, recipes["region, band, channel, card"])["k_min"])
```
<!--output-->
```text
rows kept: 5921 | suppressed: 79 | k obtained: 5
```

After suppression, the smallest group has 5 people: the file is **5-anonymous** for these four columns. Note that suppression removed **rare** customers, who may therefore be atypical: it is not neutral, and you have to say how many rows were removed and which ones (for example, the very young or the very old in a sparsely populated region).

### 5.3.4 What you lose

No protection is free. Let us measure what generalization cost for three uses of the table: the correlation between age and income, the mean income, and the **geography** of income.

```python
mid = 2025 - (g["band"].str[:4].astype(int) + 4.5)                       # age approximated by the middle of the band
print("age-income correlation: exact", round(float(np.corrcoef(g["age"], g["annual_income"])[0, 1]), 3), "| with the band", round(float(np.corrcoef(mid, g["annual_income"])[0, 1]), 3))
print("mean income: before", round(g["annual_income"].mean()), "| after suppressing the rare rows", round(k5["annual_income"].mean()))
cm, rm = g.groupby("city")["annual_income"].mean(), g.groupby("region")["annual_income"].mean()
print("gap between the richest and the poorest city:", round(cm.max() - cm.min()), "$ | between regions:", round(rm.max() - rm.min()), "$")
```
<!--output-->
```text
age-income correlation: exact 0.36 | with the band 0.354
mean income: before 28322 | after suppressing the rare rows 28281
gap between the richest and the poorest city: 7638 $ | between regions: 3854 $
```

Three results. The age-income **correlation** is almost intact (0.360 against 0.354): a ten-year band is enough to study the overall relationship. The **mean** income barely moves (\$28,322, then \$28,281): suppressing 1.3% of the rows does not change the overall picture. The **geography**, on the other hand, is lost: the gap in mean income between the richest and the poorest city is \$7,638, whereas the gap between regions is only \$3,854. If the service provider wanted to know which cities have the highest incomes, generalization has **taken the answer away**.

> 💡 **Intuition.** Protection is paid for in **resolution**: you see less finely. The right setting depends on the recipient's question: if it is about overall trends (age, channel), generalization costs little; if it is about particular cases (a neighborhood, a city), it costs a lot, and you must either give up sending the file, or accept a level of risk, or set up **controlled access** instead of sending anything (5.4).

### 5.3.5 Linkage: an amount and a date are enough

Uniqueness is not only about profiles. **Transaction data** are the hardest to protect, because an order is almost always unique. Suppose we want to hand the service provider the website's 2025 orders, **without identities** (one pseudonym per customer), with the date and the amount of each order. Can a third party who knows **a single** order of a customer (because they saw it on a receipt, on a screen, in an email) find this customer in the file?

```python
so = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")].copy()
so["total"] = so["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
so["month"], so["dollar"] = so["order_date"].str[:7], so["total"].round(0)
knowledge = {"the amount alone": ["total"], "the month and the amount": ["month", "total"], "the date and the amount to the dollar": ["order_date", "dollar"], "the date and the exact amount": ["order_date", "total"]}
print(pd.Series({k: round((so.groupby(c)["total"].transform("size") == 1).mean() * 100, 1) for k, c in knowledge.items()}, name="% of unique orders").to_string())
```
<!--output-->
```text
the amount alone                         17.1
the month and the amount                 54.3
the date and the amount to the dollar    90.5
the date and the exact amount            97.2
```

Of the website's 6,078 orders in 2025, the **date and the exact amount** pinpoint **97.2%** uniquely; with the amount rounded to the dollar, 90.5%; the month and the amount, 54.3%; the amount alone, already 17.1%. And once the order is found, you learn **all the rest of the customer's history** under their pseudonym.

```python
known = so.iloc[100]
match = so[(so["order_date"] == known["order_date"]) & (so["total"] == known["total"])]
history = so[so["customer_id"] == match["customer_id"].iloc[0]]
print("known order:", known["order_date"], known["total"], "$ | matching orders:", len(match))
print("customer's other orders:", len(history) - 1, "| customer's total spending:", round(history["total"].sum(), 2), "$")
```
<!--output-->
```text
known order: 2025-01-07 99.81 $ | matching orders: 1
customer's other orders: 3 | customer's total spending: 439.73 $
```

A single known order (January 7, \$99.81) matches **a single row** of the file; by finding it, the attacker discovers that this customer placed 3 other orders on the website in 2025 and spent \$439.73 in all. There was no name in the file: the pattern "date, amount" was enough to link the row to a person known from another source. This is the **linkage** attack.

![Share of the website's orders found uniquely, by what the attacker knows: an amount and a date identify almost any order.](figures/ch05-linkage.png)


There are remedies, but they have a **cost**: remove the exact date (keep the month), round the amounts, or, better, **do not share transactions** and provide instead **indicators per customer** (number of orders, average order value, favorite category), which are harder to use as a linkage key. In every case, **measure** uniqueness again after the transformation, as we have just done.

### 5.3.6 l-diversity: when a homogeneous group gives people away

k-anonymity protects against the **identification** of the row, not against **inference**: if the k people in a group share the same value of a sensitive attribute, knowing which group someone belongs to is enough to know that value, without finding them among the others. **l-diversity** requires that, in each group, the sensitive attribute take **at least l distinct values**.

Let us illustrate this on the 5-anonymous table obtained in 5.3.3. As the "sensitive" attribute, take the fact of being **dissatisfied** (average satisfaction of 3 or less), which applies to 14.9% of customers.

```python
k5 = k5.assign(dissatisfied=(k5["avg_satisfaction"] <= 3).astype(int))
grp = k5.groupby(recipes["region, band, channel, card"]).agg(n=("dissatisfied", "size"), share=("dissatisfied", "mean"))
print("dissatisfaction rate:", round(k5["dissatisfied"].mean() * 100, 1), "% | groups:", len(grp), "| groups with no dissatisfied customer:", int((grp["share"] == 0).sum()), "| customers concerned:", int(grp.loc[grp["share"] == 0, "n"].sum()))
print("most exposed group:", grp.sort_values("share").iloc[-1].round(3).to_dict())
```
<!--output-->
```text
dissatisfaction rate: 14.9 % | groups: 136 | groups with no dissatisfied customer: 13 | customers concerned: 114
most exposed group: {'n': 7.0, 'share': 0.429}
```

Of the 136 groups, **13** have no dissatisfied customer, so their 114 members are known **not** to be dissatisfied, simply from knowing their group. Conversely, in the most exposed group (7 people), 43% are dissatisfied, whereas the overall proportion is 15%: belonging to this group **almost triples** the probability of being unhappy. Here the attribute is not really sensitive; replace it with information about health or finances and the leak becomes serious. k-anonymity is therefore **necessary but not sufficient**: also check the **diversity** of the sensitive values in the groups, and merge the homogeneous groups.

### 5.3.7 Differential privacy, in one page

The previous methods modify the **rows**. **Differential privacy** changes the point of view: the data stay intact inside the organization, and only **noisy results** (counts, means) are published, with noise calculated so that **the presence or absence of one person barely changes** what is published. One parameter, **ε** (epsilon), sets the balance: the smaller ε is, the stronger the noise and the greater the protection.

For a **count**, one person changes the result by at most 1. We then add **Laplace noise of scale 1/ε**: the typical error (the median of the absolute value of the noise) is $\ln 2/\varepsilon \approx 0.69/\varepsilon$, **whatever** the count. Let us simulate it for three group sizes.

```python
rng = np.random.default_rng(0)
err = {e: np.median(np.abs(P.laplace_noise(0, e, rng, 100_000))) for e in (0.1, 0.5, 1, 5)}        # median absolute error
tab = pd.DataFrame({f"count of {n}": {f"ε = {e}": f"{v:.2f} ({v / n * 100:.1f}%)" for e, v in err.items()} for n in (5, 50, 500)})
print(tab.to_string())
```
<!--output-->
```text
            count of 5   count of 50 count of 500
ε = 0.1  6.92 (138.4%)  6.92 (13.8%)  6.92 (1.4%)
ε = 0.5   1.38 (27.5%)   1.38 (2.8%)  1.38 (0.3%)
ε = 1     0.70 (13.9%)   0.70 (1.4%)  0.70 (0.1%)
ε = 5      0.14 (2.8%)   0.14 (0.3%)  0.14 (0.0%)
```

The absolute error depends only on ε (about 7 for ε = 0.1, 0.7 for ε = 1); the **relative error**, however, depends on the size of the group: for a count of 5, the noise at ε = 1 represents about 14%; at ε = 0.1, it exceeds 100%, and the result is unusable. This is the central lesson: **small groups are not protected with noise, they are masked** (section 5.4).

What ε guarantees is easier to see with an attack. Imagine that we publish the number of dissatisfied customers in a group, **then** the same number without a given person (for example, after they leave). With exact counts, the difference reveals that person's value for certain: this is a **differencing attack**. With Laplace noise, the attacker guesses "this person is dissatisfied" when the difference exceeds 0.5. How often does this succeed?

```python
rng = np.random.default_rng(1)
for e in (0.1, 1, 5):
    yes = 1 + rng.laplace(0, 1 / e, 100_000) - rng.laplace(0, 1 / e, 100_000)        # the person is dissatisfied
    no = rng.laplace(0, 1 / e, 100_000) - rng.laplace(0, 1 / e, 100_000)             # the person is not
    print(f"ε = {e}: guesses \"dissatisfied\" in {(yes > 0.5).mean() * 100:.0f}% of cases if they are, {(no > 0.5).mean() * 100:.0f}% if they are not")
```
<!--output-->
```text
ε = 0.1: guesses "dissatisfied" in 51% of cases if they are, 48% if they are not
ε = 1: guesses "dissatisfied" in 62% of cases if they are, 38% if they are not
ε = 5: guesses "dissatisfied" in 91% of cases if they are, 9% if they are not
```

For ε = 0.1, the attacker guesses "dissatisfied" in 51% of cases when the person is, and in 48% when they are not: **they might as well toss a coin**, and they learn almost nothing. For ε = 5, they are right 91% of the time with 9% false alarms: the protection is weak. With exact counts, success would be 100% with 0% false alarms. The parameter ε is therefore an **amount of protection**, which is spent with each published result: publishing the same noisy count ten times lets anyone average the ten, for a result about three times more precise, hence the notion of a **budget**.


![Median relative error of a noisy count by ε, for three group sizes (logarithmic scales): for a count of 5, the error exceeds 10% as soon as ε is below about 1.4.](figures/ch05-noise.png)

> ⚠️ **Pitfall.** Differential privacy protects against attacks **on the published results**, not against a leak of the source file or poor access management. It also assumes a **total budget**: each question put to the file uses up some protection. As an analyst in a small business, remember the idea (calibrated noise, small groups unusable) and leave complete systems to specialized teams.

> ✅ **Key takeaways.** Measure the risk: **uniqueness** (one customer in four is unique with four ordinary columns), **k-anonymity** (size of the smallest group), **linkage** (a date and an amount find 97% of orders), **l-diversity** (a homogeneous group gives people away). Generalization (city → region, year → band) and the suppression of a few rare rows take the table from 1-anonymous to 5-anonymous for 1.3% of rows lost, at the price of a loss of geographic resolution. Differential privacy adds noise to the results: it does not rescue small groups, which are masked instead.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 to 5.6, exercises 5.7 to 5.10.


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


> ✅ **Key takeaways.** An outgoing file is **built**: minimize, separate (keyed pseudonym), generalize, suppress small groups, check. Tables have risks of their own: do not publish small counts, and check that the totals do not reveal them. Take care over outputs (charts, models, screenshots, notebooks). Plan what to do about a leak before it happens. Before sending anything, go through the checklist: purpose, columns, identifiers, pseudonyms, k, small groups, linkage, diversity, recipient, keys, documentation.

> 📒 **Practice.** Workbook, chapter 5: application 5.7, exercises 5.11 and 5.12.


## Chapter 5 summary

You can now:

- **recognize personal data** (data that can be tied to a person by reasonable means), **classify the columns** of a file into direct identifiers, quasi-identifiers, and sensitive data, and state the **common principles** of protection frameworks: purpose, minimization, legal basis, accuracy, limited storage, security, people's rights;
- **see data protection as a quality problem**: a consent field written in seven ways, contradictory rows for the same customer, duplicates that make an erasure fail (371 customers out of 950 entirely found by the exact email);
- **pseudonymize properly**: random pseudonyms, a lookup table kept apart, a **keyed** hash rather than a bare one (the hash without a key let more than 85% of the emails and every customer number be recovered), and know that **pseudonymizing is not anonymizing**;
- **choose a protection technique and put a number on it** (suppression, masking, generalization, noise, synthesis) by **measuring what it makes you lose** (a correlation of 0.36 reduced to 0.33 by noise, wiped out by a column-by-column synthesis);
- **measure a risk of re-identification**: uniqueness (one customer in four is unique with four ordinary columns), **k-anonymity** (size of the smallest group), **linkage** (a date and an amount find 97% of orders), **l-diversity** (a homogeneous group gives people away);
- **bring a file to k = 5** by generalizing and suppressing a few rare rows (1.3% here), and say what is lost (the fine geography);
- (optionally, in this chapter) understand **differential privacy**: Laplace noise of scale 1/ε, a relative error that grows as the group shrinks, the differencing attack;
- **prepare an outgoing file**, **avoid publishing small counts** (and check that the totals do not reveal them), take care over outputs, know what to do if there is a leak, and **go through the checklist** before sending anything.

The chapter put numbers on fears that usually stay vague:

| Question | What we measured |
|----------------------------------------|--------------------------------------------------|
| How many customers are unique on city, birth year, channel, and card? | 1,581 out of 6,000 (26.4%); k = 1 |
| How many customers are in a group of fewer than 5? | 4,514 (75.2%) |
| What does it cost to reach k = 5 (region, ten-year band, channel, card)? | 79 rows suppressed (1.3%); age-income correlation 0.360 → 0.354; geographic income gap \$7,638 → \$3,854 |
| Does a hash without a key protect emails? | 5,142 out of 6,000 recovered (85.7%); with a key: 0 |
| Are the date and amount of a website order enough? | 97.2% of orders are unique; 90.5% with the amount rounded to the dollar |
| Can a group of at least 5 people give them away? | 13 groups out of 136 with no dissatisfied customer; one group of 7 with 43% dissatisfied (15% overall) |
| What does Laplace noise do to a count of 5? | about 14% error for ε = 1, more than 100% for ε = 0.1 |
| Is masking the small cells enough? | no: 7 masked values out of 7 recovered by subtracting from the totals |

The chapter's thread fits in one sentence: **removing the names does not protect people, it is the combination of characteristics that identifies them, and every protection can be measured and has a price**. It is not the analyst's job to settle questions of law, but it is their job to **bring the facts** (columns, uniqueness, k, copies) that let others decide, and to **document** their choices, as chapter 4 teaches for everything else.

> ⚠️ **Reminder.** This chapter does not replace legal advice. Data protection rules depend on the country and change over time: the thresholds (k = 5), deadlines (notifying a leak), and obligations (appointing a person in charge of data protection) mentioned here are **examples** and orders of magnitude, to be checked in your own context.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.7 (classifying the columns and normalizing consent, dictionary attack and keyed hashing, the cost of noise and synthesis, uniqueness and k-anonymity, linkage by date and amount, l-diversity and Laplace noise, outgoing file and small counts) and exercises 5.1 to 5.12.

This supplementary chapter extends the first four of the volume (clean, transform, check, document): once the data are clean and documented, it remains to decide **who gets to see them, and in what form**.
