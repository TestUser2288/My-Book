# Chapter 5: ➕ Data Privacy and Anonymization — exercises and applications

> 🧭 **How to use this chapter.** It extends chapter 5 of the book (supplementary). It has **seven guided applications** (small studies on the shop's files, to redo step by step), then **twelve exercises** ⭐/⭐⭐/⭐⭐⭐ with their solutions. It is **self-contained**: the setup cell below reloads the data and the helper functions (`build/tools_ch05.py`). Reminder: the data are **simulated**, people's names are **invented**, and nothing here replaces legal advice.

```python
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch05 as P

T = P.load()
cus, pro, crm, tcrm, ident, orders, lines = (T[k] for k in ["customers", "profile", "crm", "tcrm", "ident", "orders", "lines"])
x = P.table_to_share(T)                # customers + profile, without names or emails
QI = ["city", "birth_year", "acquisition_channel", "loyalty_card"]
print(len(crm), "CRM rows |", len(x), "customers |", len(orders), "orders")
```
<!--output-->
```text
7140 CRM rows | 6000 customers | 36395 orders
```

## Applications

### Application 5.1 — Classifying the columns and normalizing consent (section 5.1 of the book)

**Goal.** Classify each column of the CRM, then read the consent field as a cautious campaign would.

**Step 1: a classification to write.** Make your own classification (family and treatment), compare it with the following dictionary, then count the columns in each family.

```python
classification = {"crm_id": ("internal identifier", "pseudonym"), "first_name": ("direct", "remove"), "last_name": ("direct", "remove"),
                  "email": ("direct", "remove or key"), "phone": ("direct", "remove or key"), "city": ("quasi", "generalize"),
                  "postal_code": ("quasi", "first digits"), "birth_date": ("quasi", "band"), "signup_date": ("quasi", "year"),
                  "marketing_consent": ("administrative", "normalize"), "entry_source": ("technical", "keep")}
fam = pd.Series({c: f for c, (f, _) in classification.items()})
print(fam.value_counts().to_string())
print("CRM columns not classified:", sorted(set(crm.columns) - set(classification)))
```
<!--output-->
```text
direct                 4
quasi                  4
internal identifier    1
administrative         1
technical              1
CRM columns not classified: []
```

**Your turn.** Does your classification leave out any column of `crm_customers.csv`? Which column is useful to the analyst while carrying almost no risk?

**Step 2: read the consent.** We normalize into three states: agreement (`yes`, `Yes`, `YES`, `Y`, `1`, `TRUE`), explicit refusal (`no`), and **lack of information** (empty).

```python
def consent(v):
    if pd.isna(v):
        return "absent"
    return "agreed" if v in P.YES else "refused"

real = crm[crm["first_name"] != "Test"].copy()                    # the 140 test rows are set aside
real["consent"] = real["marketing_consent"].map(consent)
print(real["consent"].value_counts().to_string())
print(real.groupby("entry_source")["consent"].value_counts(normalize=True).unstack().round(3).to_string())
```
<!--output-->
```text
consent
agreed    4839
absent    2161
consent       absent  agreed
entry_source                
checkout       0.310   0.690
import         0.317   0.683
website        0.305   0.695
```

**Your turn.** Which entry source has the most absent consents? What do you think explains the difference (online form, checkout, import), and what would you suggest to the owner?

### Application 5.2 — Dictionary attack and keyed hashing (section 5.2 of the book)

**Goal.** Redo the attack of 5.2.2, then improve it, then defeat it.

**Step 1: addresses without a number.** We hash the emails and try the simple dictionary.

```python
hashes = ident["email"].map(P.sha256)
dico = P.directory(ident)
r1 = hashes.isin(dico.keys())
print("recovered by the simple dictionary:", int(r1.sum()), f"({r1.mean() * 100:.1f}%)")
```
<!--output-->
```text
recovered by the simple dictionary: 5142 (85.7%)
```

**Step 2: a richer dictionary.** Some addresses carry a number from 1 to 99 after the last name (`first.last63@…`). We add these variants.

```python
rich = dict(dico)
for f, l in zip(ident["first_name"], ident["last_name"]):
    for dom in P.DOMAINS:
        for k in range(1, 100):
            e = f"{P.strip_accents(f).lower()}.{P.strip_accents(l).lower()}{k}@{dom}"
            rich[P.sha256(e)] = e
r2 = hashes.isin(rich.keys())
print("candidates:", len(rich), "| recovered:", int(r2.sum()), f"({r2.mean() * 100:.1f}%)")
```
<!--output-->
```text
candidates: 1798500 | recovered: 6000 (100.0%)
```

**Step 3: the key.** Now hash with `P.hmac256(email, key)` and redo the attack with the rich dictionary.

```python
key = b"workbook-demonstration-key"
keyed = ident["email"].map(lambda e: P.hmac256(e, key))
print("recovered after keyed hashing:", int(keyed.isin(rich.keys()).sum()))
```
<!--output-->
```text
recovered after keyed hashing: 0
```

**Your turn.** How many hashes did the attacker compute for the rich dictionary? What would happen if they knew the key?

### Application 5.3 — The cost of noise and synthesis (section 5.2.4 of the book)

**Goal.** Measure what protections of income cost: noise, then synthesis.

**Step 1: the noise.** Add Gaussian noise with a standard deviation of \$2,000, \$5,000, then \$10,000 to the income, and follow the correlation with age and the standard deviation.

```python
rng = np.random.default_rng(1)
corr = lambda a, b: round(float(np.corrcoef(a, b)[0, 1]), 3)
rows = [("raw", corr(x["age"], x["annual_income"]), round(x["annual_income"].std()))]
for s in (2000, 5000, 10000):
    b = x["annual_income"] + rng.normal(0, s, len(x))
    rows.append((f"noise {s}", corr(x["age"], b), round(b.std())))
print(pd.DataFrame(rows, columns=["version", "age-income correlation", "standard deviation"]).to_string(index=False))
```
<!--output-->
```text
    version  age-income correlation  standard deviation
        raw                   0.360               11212
 noise 2000                   0.355               11382
 noise 5000                   0.336               12208
noise 10000                   0.250               15049
```

**Step 2: a synthesis that keeps the correlation.** We fit a normal distribution in two variables (means and covariance of age and income) and draw new rows.

```python
mu = x[["age", "annual_income"]].mean().values
cov = np.cov(x[["age", "annual_income"]].values.T)
fake = pd.DataFrame(np.random.default_rng(2).multivariate_normal(mu, cov, len(x)), columns=["age", "annual_income"])
print("synthetic correlation:", corr(fake["age"], fake["annual_income"]), "| negative synthetic incomes:", int((fake["annual_income"] < 0).sum()))
```
<!--output-->
```text
synthetic correlation: 0.362 | negative synthetic incomes: 41
```

**Your turn.** Does the synthetic dataset reproduce the correlation? Does it reproduce the **shape** of the income distribution (skewness)? Compare the skewness (`skew()`) of the real income and of the synthetic income.

### Application 5.4 — Uniqueness and k-anonymity on your own combinations (sections 5.3.1 to 5.3.3 of the book)

**Goal.** Explore which combinations of columns single out the most customers, then choose a generalization recipe.

**Step 1: all the pairs.** Among the four quasi-identifiers, which pair singles out the most customers?

```python
from itertools import combinations
res = []
for c in combinations(QI, 2):
    s = P.k_stats(x, list(c))
    res.append((" + ".join(c), s["unique"], s["below_k"]))
print(pd.DataFrame(res, columns=["pair", "unique customers", "customers in a group < 5"]).sort_values("unique customers", ascending=False).to_string(index=False))
```
<!--output-->
```text
                              pair  unique customers  customers in a group < 5
                 city + birth_year               203                      1293
  birth_year + acquisition_channel                13                        74
         birth_year + loyalty_card                 4                        31
        city + acquisition_channel                 0                         0
               city + loyalty_card                 0                         0
acquisition_channel + loyalty_card                 0                         0
```

**Step 2: width of the band and size of the regions.** We generalize the birth year into bands of 5, 10, or 20 years, and the cities into regions of 2, 5, or 10 cities. Which recipe keeps all four columns with the fewest rows to suppress for k = 5?

```python
def recipe(width, cities_per_region):
    g = x.copy()
    g["band"] = (g["birth_year"] // width) * width
    g["region"] = (g["city"].str[-1].map(ord) - 65) // cities_per_region
    s = P.k_stats(g, ["region", "band", "acquisition_channel", "loyalty_card"])
    return s["groups"], s["below_k"], round(s["below_k"] / len(g) * 100, 1)
tab = pd.DataFrame({(w, c): recipe(w, c) for w in (5, 10, 20) for c in (2, 5, 10)}, index=["groups", "rows < 5", "% to suppress"]).T
tab.index.names = ["band (years)", "cities per region"]
print(tab.astype({"groups": int, "rows < 5": int}).to_string())
```
<!--output-->
```text
                                groups  rows < 5  % to suppress
band (years) cities per region                                 
5            2                     663       683           11.4
             5                     301       177            2.9
             10                    163        64            1.1
10           2                     366       272            4.5
             5                     160        76            1.3
             10                     84        25            0.4
20           2                     228       120            2.0
             5                      95        25            0.4
             10                     48         8            0.1
```

**Your turn.** Which recipe requires the fewest suppressions? Which one loses the most resolution? Which would you choose if the service provider is mainly interested in the effect of age?

### Application 5.5 — Linkage by date and amount (section 5.3.5 of the book)

**Goal.** Repeat the attack of 5.3.5 on the **Shop** channel and test some remedies.

**Step 1: the uniqueness of receipts.** We take the physical shop's 2025 orders, with their amounts.

```python
sh = orders[(orders["channel"] == "Shop") & (orders["order_date"] >= "2025-01-01")].copy()
sh["total"] = sh["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
uniq = lambda cols: round((sh.groupby(cols)["total"].transform("size") == 1).mean() * 100, 1)
print("orders:", len(sh), "| unique (date, exact amount):", uniq(["order_date", "total"]), "% | (amount alone):", uniq(["total"]), "%")
```
<!--output-->
```text
orders: 5442 | unique (date, exact amount): 96.6 % | (amount alone): 17.9 %
```

**Step 2: the remedies.** Remove the exact date (keep the week), round the amount to \$10, or do both.

```python
sh["week"] = pd.to_datetime(sh["order_date"]).dt.strftime("%G-W%V")
sh["total_10"] = (sh["total"] / 10).round() * 10
for name, cols in {"date + exact amount": ["order_date", "total"], "week + exact amount": ["week", "total"],
                   "date + amount to $10": ["order_date", "total_10"], "week + amount to $10": ["week", "total_10"]}.items():
    print(f"{name:28s} unique: {uniq(cols)}%")
```
<!--output-->
```text
date + exact amount          unique: 96.6%
week + exact amount          unique: 82.5%
date + amount to $10         unique: 50.4%
week + amount to $10         unique: 7.8%
```

**Your turn.** Which remedy lowers uniqueness the most: removing the date, or rounding the amount? At what level of uniqueness would you agree to send the file, and what would you do with the orders that are still unique?

### Application 5.6 — l-diversity and Laplace noise (sections 5.3.6 and 5.3.7 of the book)

**Goal.** Measure how homogeneous the groups of a 5-anonymous file are, then publish noisy counts.

**Step 1: the homogeneous groups.** We take the 5-anonymous table (region, band, channel, card) and the attribute "very dissatisfied" (satisfaction ≤ 2.5).

```python
g = P.generalize(x)
k5 = g[P.group_sizes(g, P.QI_OUT) >= 5].copy()
k5["very_dissatisfied"] = (k5["avg_satisfaction"] <= 2.5).astype(int)
grp = k5.groupby(P.QI_OUT).agg(n=("very_dissatisfied", "size"), share=("very_dissatisfied", "mean"))
print("share of very dissatisfied:", round(k5["very_dissatisfied"].mean() * 100, 1), "% | groups:", len(grp), "| groups with none:", int((grp["share"] == 0).sum()))
print(grp.sort_values("share").tail(3).round(3).to_string())
```
<!--output-->
```text
share of very dissatisfied: 4.1 % | groups: 136 | groups with none: 52
                                                     n  share
region   band      acquisition_channel loyalty_card          
Region 4 1985-1994 Social              1             6  0.167
         2005-2014 Shop                0             6  0.167
Region 1 1945-1954 Social              1             7  0.286
```

**Step 2: noisy counts.** For each region and band, we publish the number of very dissatisfied customers, with Laplace noise of scale 1/ε (ε = 1), rounded, then set to 0 if it is negative.

```python
true = k5.groupby(["region", "band"])["very_dissatisfied"].sum()
rng = np.random.default_rng(3)
pub = pd.Series([max(0, round(float(P.laplace_noise(v, 1.0, rng)[0]))) for v in true.values], index=true.index)
err = (pub - true).abs()
print("cells:", len(true), "| mean absolute error:", round(err.mean(), 2), "| cells with a true count of zero:", int((true == 0).sum()), "| of which published > 0:", int(((true == 0) & (pub > 0)).sum()))
```
<!--output-->
```text
cells: 28 | mean absolute error: 0.71 | cells with a true count of zero: 5 | of which published > 0: 1
```

**Your turn.** How many cells have a true count of zero, and how many times do we publish a positive count for them? What do you think of the usefulness of these counts for small cells?

### Application 5.7 — The outgoing file, small counts, and the check (section 5.4 of the book)

**Goal.** Build the outgoing file, apply the small-count rule to a table, and run the automatic checklist.

**Step 1: the outgoing file for three values of k.**

```python
key = b"service-provider-project-key"
for k in (3, 5, 10):
    f, removed = P.prepare_outgoing(x, key, k=k)
    c = P.check_before_sending(f, P.QI_OUT, k=k)
    print(f"k = {k:2d}: {len(f)} rows sent, {removed} removed, k obtained {c['k_min']}, ready: {c['ok']}")
```
<!--output-->
```text
k =  3: 5960 rows sent, 40 removed, k obtained 3, ready: True
k =  5: 5921 rows sent, 79 removed, k obtained 5, ready: True
k = 10: 5738 rows sent, 262 removed, k obtained 10, ready: True
```

**Step 2: a summary table without small counts.** We cross the ten-year band and the channel for the number of customers with a card, and mask the cells below 10.

```python
t = pd.crosstab(g["band"], g["acquisition_channel"], values=g["loyalty_card"], aggfunc="sum").fillna(0).astype(int)
print(t.where(t >= 10, "<10").to_string())
```
<!--output-->
```text
acquisition_channel Shop Social Website
band                                   
1935-1944            <10    <10     <10
1945-1954             25    <10      18
1955-1964             93     14      77
1965-1974            178     43     158
1975-1984            286     70     232
1985-1994            235     55     199
1995-2004            148     33     101
2005-2014             64     17      43
```

**Your turn.** How many cells are masked with the threshold of 10? Can a masked cell be recovered if the row totals are published too?

## Exercises

### Exercise 5.1 ⭐ — Four columns to classify (section 5.1.2 of the book)

Classify as a direct identifier, a quasi-identifier, or sensitive data (and say why): (a) a customer's email address; (b) the city; (c) a purchased item that is a prayer book; (d) a customer's loyalty card number.

### Exercise 5.2 ⭐ — A contradictory consent (section 5.1.4 of the book)

A customer has three rows in the CRM: `yes`, an empty value, and `no`. Which reading rule do you use for a campaign? And for a statistic on the share of customers who agree? Justify your answer.

### Exercise 5.3 ⭐⭐ — How many rows do we miss? (section 5.1.5 of the book)

Among the CRM rows that belong to a duplicated customer, what share do we find with a search on the **exact email**, on the **normalized** email, then on the combination of **normalized last name and first name** (lowercase, accents stripped, spaces removed)? Use `truth_crm.csv` to judge.

### Exercise 5.4 ⭐ — The dictionary of a phone number (section 5.2.2 of the book)

A phone number has 10 digits. How many numbers must be tried, at worst, to recover a hashed number? If a million numbers are tested per second, how long does that take? Then measure, on your machine, the speed of SHA-256 over 200,000 numbers.

### Exercise 5.5 ⭐⭐ — One salt per row (section 5.2.3 of the book)

We pseudonymize the emails of the CRM and of the website with a hash in which **each row receives a different random salt** (a salt is a piece of text added before hashing, here stored in the file). Can the CRM and the website still be linked by these fingerprints? Check by calculation and explain the difference from keyed hashing.

### Exercise 5.6 ⭐⭐ — Resampling rows is not anonymizing (section 5.2.4 of the book)

Make a "synthetic" dataset by drawing **whole rows** with replacement from the table `x`. Compare the age-income correlation with the original, then the share of rows that are **exact copies** of real rows. What do you conclude about the protection?

### Exercise 5.7 ⭐ — k-anonymity by hand (section 5.3.2 of the book)

Here are ten customers (region, band, card): (R1, 1980-89, yes), (R1, 1980-89, yes), (R1, 1980-89, no), (R1, 1990-99, yes), (R2, 1980-89, yes), (R2, 1980-89, yes), (R2, 1980-89, yes), (R2, 1990-99, no), (R2, 1990-99, no), (R2, 1990-99, no). What is k? How many customers are unique? What does k become if the card is removed? Check with pandas.

### Exercise 5.8 ⭐⭐ — Choosing the width of the band (section 5.3.3 of the book)

For bands of 5, 10, 15, and 20 years (regions of 5 cities, channel and card kept), compute the share of rows to suppress for k = 5, then the age-income correlation obtained with the middle of the band. Which width do you choose, and why?

### Exercise 5.9 ⭐⭐⭐ — Making an order file harder to attack (section 5.3.5 of the book)

We want to publish the website's 2025 orders (pseudonym, date, amount, delivery mode). Look for a combination of transformations (date → month, amount → rounded, delivery mode removed, and so on) such that **fewer than 5%** of the orders are unique on (date or month, amount or rounded amount, delivery mode). What is the price of this protection for an analysis of the average order value by month?

### Exercise 5.10 ⭐⭐ — Measuring diversity (section 5.3.6 of the book)

In the 5-anonymous table (region, band, channel, card), compute for each group the **number of distinct values** of `avg_satisfaction` rounded to the nearest integer (from 1 to 5). How many groups have fewer than 3 distinct values? How would you repair these groups?

### Exercise 5.11 ⭐⭐ — Masking without giving away (section 5.4.2 of the book)

Here is a table of 3 rows × 3 columns, with its totals published: rows (A: 12, 9, 3), (B: 4, 15, 11), (C: 20, 8, 2). Row totals: 24, 30, 30; column totals: 36, 32, 16. With a threshold of 5, which cells are masked? Show that they can be recovered, then propose a minimal complementary suppression that prevents this reconstruction.

### Exercise 5.12 ⭐⭐⭐ — The transfer note (section 5.4.5 of the book)

Write the transfer note for the outgoing file of application 5.7 (k = 5): purpose, columns sent and columns removed, transformations, value of k and number of rows removed, result of the automatic check, recipient, channel, storage period, key (where it is, who has access to it). Produce the note's numbers with code.

## Solutions

### Solution 5.1

(a) An email address is a **direct identifier**: it points to a person on its own. (b) The city is a **quasi-identifier**: it identifies people only when combined with other columns. (c) A prayer book is a **purchase that may reveal sensitive data** (a religious belief): the shop does not collect religion, but the purchase history makes it possible to **infer** it, and the stronger protection may apply. (d) The loyalty card number is a **direct identifier** as soon as it leaves the organization: it is linked to the person in the shop's system.

### Solution 5.2

For a **campaign**, apply the **cautious** rule: one `no` is enough to exclude the customer, and an empty cell is not an agreement; this customer is therefore **not contacted**. For a **statistic** ("what share of customers agree?"), do not force the value to yes or no, because that would distort the rate: create a category **"contradictory rows"**, count it separately, and report the rule you chose. The reading rule for **action** (cautious) and the reading rule for **measurement** (transparent) are not the same, and that is normal.

### Solution 5.3

```python
d = crm.merge(tcrm, on="crm_id").query("customer_id > 0")
d = d[d.groupby("customer_id")["crm_id"].transform("size") > 1].copy()
truth = ident.set_index("customer_id")
d["true_email"], d["true_last"], d["true_first"] = (d["customer_id"].map(truth[c]) for c in ["email", "last_name", "first_name"])
clean = lambda s: s.fillna("").map(P.strip_accents).str.lower().str.replace(r"\s+", "", regex=True)
exact = d["email"] == d["true_email"]
norm = d["email"].fillna("").str.strip().str.lower() == d["true_email"].str.lower()
fullname = (clean(d["last_name"]) + clean(d["first_name"])) == (clean(d["true_last"]) + clean(d["true_first"]))
print(len(d), "rows | exact email:", int(exact.sum()), "| normalized email:", int(norm.sum()), "| normalized last + first name:", int(fullname.sum()), "| either one:", int((norm | fullname).sum()))
```
<!--output-->
```text
1950 rows | exact email: 1362 | normalized email: 1624 | normalized last + first name: 1477 | either one: 1804
```

The exact search on the email finds only about seven rows in ten; normalizing the email finds more; the normalized last and first names find others, but **not all of them**: rows with the first name cut to an initial (`P.`), with first and last names swapped, or with a typo resist. Of 1,950 rows, 1,362 are found by the exact email (69.8%), 1,624 by the normalized email (83.3%), 1,477 by the normalized last and first names, and 1,804 by either one (92.5%): **146** remain (7.5%). Finding the rest takes the fuzzy matching of section 2.5. **Erasure is a record linkage operation.**

### Solution 5.4

At worst, $10^{10}$ numbers must be tried. At a million tries per second, this takes $10^{4}$ seconds, or about **2 hours 47 minutes**: a motivated attacker does it without difficulty, and much faster with suitable hardware. A phone number **is not** a secret that a bare hash protects. Let us measure the machine's speed on 200,000 numbers (we display a boolean: the duration depends on the machine).

```python
import time
nums = [f"0{i:09d}" for i in range(200_000)]
t0 = time.perf_counter(); hashes = [P.sha256(n) for n in nums]; dt = time.perf_counter() - t0
speed = len(nums) / dt
print("more than 100,000 hashes per second:", speed > 100_000, "| estimated time for 10^10 numbers above one hour:", 1e10 / speed > 3600)
```
<!--output-->
```text
more than 100,000 hashes per second: True | estimated time for 10^10 numbers above one hour: True
```

### Solution 5.5

```python
import hashlib
site = pd.read_csv(os.path.join(P.D, "site_orders.csv"))
nm = lambda s: s.dropna().str.strip().str.lower()
salted = lambda source, i, e: hashlib.sha256(f"{source}-salt{i}-{e}".encode()).hexdigest()           # one salt per row (simplified: a real salt is random)
crm_salt = {salted("crm", i, e) for i, e in enumerate(nm(crm["email"]))}
site_salt = {salted("site", i, e) for i, e in enumerate(nm(site["customer_email"]))}
single_key = lambda s: {P.hmac256(e, b"key") for e in nm(s)}
print("shared fingerprints with one salt per row:", len(crm_salt & site_salt), "| with a single key:", len(single_key(crm["email"]) & single_key(site["customer_email"])))
```
<!--output-->
```text
shared fingerprints with one salt per row: 0 | with a single key: 2845
```

With a **different salt for each row**, two rows that carry the same address receive different fingerprints: no linkage is possible any more. This is sometimes **intended** (to stop a service provider's files from being linked), but it destroys the usefulness of the link. Nor does it replace the key: since the salt is in the file, an attacker can redo the dictionary attack row by row; it takes longer, but it is not impossible. Hashing with a **single key** keeps the link (same address, same fingerprint) while preventing the dictionary attack by anyone who does not have the key.

### Solution 5.6

```python
boot = x.sample(len(x), replace=True, random_state=5).reset_index(drop=True)
reals = set(zip(x["age"], x["annual_income"], x["city"], x["acquisition_channel"]))
copies = pd.Series(list(zip(boot["age"], boot["annual_income"], boot["city"], boot["acquisition_channel"]))).isin(reals).mean()
print("age-income correlation:", round(float(np.corrcoef(boot["age"], boot["annual_income"])[0, 1]), 3), "| rows identical to a real row:", f"{copies * 100:.0f}%", "| real customers absent from the dataset:", int((~x["customer_id"].isin(boot["customer_id"])).sum()))
```
<!--output-->
```text
age-income correlation: 0.358 | rows identical to a real row: 100% | real customers absent from the dataset: 2193
```

Resampling **preserves** the correlation, but **all** the rows drawn are copies of real rows (with repetitions, and **2,193 real customers out of 6,000** absent from the dataset, or more than one in three). This "synthetic" dataset brings **no protection**: the individuals are found in it exactly as they are. Synthesis protects only if it makes **new** rows (with a model) and if you then test that it does not reproduce individuals.

### Solution 5.7

```python
d = pd.DataFrame({"region": ["R1"] * 4 + ["R2"] * 6, "band": ["80", "80", "80", "90", "80", "80", "80", "90", "90", "90"],
                  "card": ["yes", "yes", "no", "yes", "yes", "yes", "yes", "no", "no", "no"]})
g1 = d.groupby(["region", "band", "card"]).size()
print(g1.to_dict(), "| k =", g1.min(), "| unique customers:", int((g1 == 1).sum()))
print("without the card: k =", d.groupby(["region", "band"]).size().min())
```
<!--output-->
```text
{('R1', '80', 'no'): 1, ('R1', '80', 'yes'): 2, ('R1', '90', 'yes'): 1, ('R2', '80', 'yes'): 3, ('R2', '90', 'no'): 3} | k = 1 | unique customers: 2
without the card: k = 1
```

The groups are (R1, 80, yes): 2; (R1, 80, no): 1; (R1, 90, yes): 1; (R2, 80, yes): 3; (R2, 90, no): 3. The smallest group has 1 person: **k = 1**, with **two** unique customers. Without the card, the groups are (R1, 80): 3; (R1, 90): 1; (R2, 80): 3; (R2, 90): 3: k is still 1 because of the customer (R1, 90). To reach k = 3, you would also have to merge the bands of region R1, or remove this customer.

### Solution 5.8

```python
rows = []
for width in (5, 10, 15, 20):
    g = x.copy()
    g["band"] = (g["birth_year"] // width) * width
    g["region"] = (g["city"].str[-1].map(ord) - 65) // 5
    s = P.k_stats(g, ["region", "band", "acquisition_channel", "loyalty_card"])
    middle = 2025 - (g["band"] + (width - 1) / 2)
    rows.append((width, s["below_k"], round(s["below_k"] / len(g) * 100, 1), round(float(np.corrcoef(middle, g["annual_income"])[0, 1]), 3)))
print(pd.DataFrame(rows, columns=["width (years)", "rows < 5", "% to suppress", "correlation with the middle"]).to_string(index=False))
```
<!--output-->
```text
 width (years)  rows < 5  % to suppress  correlation with the middle
             5       177            2.9                        0.360
            10        76            1.3                        0.354
            15        51            0.9                        0.340
            20        25            0.4                        0.337
```

The wider the band, the fewer rows have to be suppressed (2.9%, 1.3%, 0.9%, then 0.4% for 5, 10, 15, and 20 years), and the weaker the correlation becomes (0.360, 0.354, 0.340, then 0.337). The choice is a **trade-off**: the 10-year band suppresses few rows while keeping almost all of the correlation; the 5-year band means suppressing more than twice as many customers; from 15 years on, the loss of information becomes visible without much gain in protection. The final figure depends on the question the service provider is asking. (We find 76 rows here, and not 79 as in the book, because the bands start in 1980 or 1990 and not in 1985 or 1995.)

### Solution 5.9

```python
so = orders[(orders["channel"] == "Website") & (orders["order_date"] >= "2025-01-01")].copy()
so["total"] = so["order_id"].map(lines.groupby("order_id")["amount"].sum().round(2))
so["day"], so["month"] = so["order_date"], so["order_date"].str[:7]
for p in (5, 20, 50):
    so[f"t{p}"] = (so["total"] / p).round() * p
so["t0"] = so["total"]
res = {}
for period in ("day", "month"):
    for amt in ("t0", "t5", "t20", "t50"):
        for deliv in (True, False):
            cols = [period, amt] + (["delivery_mode"] if deliv else [])
            res[(period, amt, "with delivery" if deliv else "without")] = round((so.groupby(cols)["total"].transform("size") == 1).mean() * 100, 1)
print(pd.Series(res, name="% of unique orders").unstack(level=2).to_string())
```
<!--output-->
```text
           with delivery  without
day   t0            98.4     97.2
      t20           51.3     27.3
      t5            82.4     67.2
      t50           29.2     11.1
month t0            71.3     54.3
      t20            2.4      0.7
      t5             9.5      3.0
      t50            1.0      0.3
```

With the **date and the exact amount** (`t0`), almost all the orders are unique (98.4% with the delivery mode); moving to the **month** and rounding the amount to \$20 or \$50 brings uniqueness down to 2.4% and 1.0% (with the delivery mode), whereas rounding to \$5 is not enough (9.5%), unless the delivery mode is removed too (3.0%). The price for an analysis of the average order value by month is measured by comparing the exact and rounded monthly means.

```python
exact = so.groupby("month")["total"].mean()
rounded = so.groupby("month")["t20"].mean()
print("largest gap between exact monthly means and those rounded to $20:", round(float((exact - rounded).abs().max()), 2), "$ | average order value over the year:", round(float(so["total"].mean()), 2), "$")
```
<!--output-->
```text
largest gap between exact monthly means and those rounded to $20: 0.38 $ | average order value over the year: 101.63 $
```

The rounding averages out: the average order value by month is almost unchanged (a gap of at most \$0.38, for an average order value of \$101.63 over the year). What is lost is any **individual** analysis (a specific order, the effect of a promotion on a given day).

### Solution 5.10

```python
g = P.generalize(x)
k5 = g[P.group_sizes(g, P.QI_OUT) >= 5].copy()
k5["sat_round"] = k5["avg_satisfaction"].round().astype(int)
div = k5.groupby(P.QI_OUT)["sat_round"].nunique()
size = k5.groupby(P.QI_OUT).size()
print("groups:", len(div), "| with fewer than 3 distinct values:", int((div < 3).sum()), "| median size of these groups:", int(size[div < 3].median()), "| median size of the others:", int(size[div >= 3].median()))
```
<!--output-->
```text
groups: 136 | with fewer than 3 distinct values: 10 | median size of these groups: 7 | median size of the others: 26
```

Ten groups out of 136 have fewer than 3 distinct values, and they are **among the smallest** (median size 7, against 26 for the others): a handful of people rarely have five different levels of satisfaction. To repair them: **merge** these groups with a neighboring group (wider band, channels combined), which increases both k and diversity; **generalize** the sensitive value (three classes rather than five); or **remove** the sensitive column if the analysis does not need it.

### Solution 5.11

With the threshold of 5, three cells are masked: (A, column 3) = 3, (B, column 1) = 4, and (C, column 3) = 2. Each row has only **one** masked cell, which is recovered by subtracting from the row total, A: 24 − (12 + 9) = 3, B: 30 − (15 + 11) = 4, C: 30 − (20 + 8) = 2. We therefore need a **complementary suppression**: each row and each column that contains a masked cell must contain **at least two**. Let us look for the minimal set by exhaustive search.

```python
import itertools
M = np.array([[12, 9, 3], [4, 15, 11], [20, 8, 2]])
base = {(0, 2), (1, 0), (2, 2)}
def no_leak(S):
    return all(sum((r, c) in S for c in range(3)) != 1 for r in range(3)) and all(sum((r, c) in S for r in range(3)) != 1 for c in range(3))
others = [(r, c) for r in range(3) for c in range(3) if (r, c) not in base]
for k in range(0, 7):
    sol = [set(e) | base for e in itertools.combinations(others, k) if no_leak(set(e) | base)]
    if sol:
        print("minimal complementary suppressions:", k, "| example:", sorted(sol[0] - base), "| masked set:", sorted(sol[0]))
        break
```
<!--output-->
```text
minimal complementary suppressions: 3 | example: [(0, 0), (1, 1), (2, 1)] | masked set: [(0, 0), (0, 2), (1, 0), (1, 1), (2, 1), (2, 2)]
```

We must mask **three more cells**, or six cells in all (for example (A, column 1), (B, column 2), and (C, column 2), which masks two cells per row; Python counts rows and columns from 0): with two masked cells in each row and each column, the totals give only the **sum** of the masked cells, never their exact value. A simpler alternative is to **merge** columns until every cell exceeds the threshold.

### Solution 5.12

```python
key = b"service-provider-project-key"
outgoing, removed = P.prepare_outgoing(x, key, k=5)
c = P.check_before_sending(outgoing, P.QI_OUT, k=5)
print("columns sent:", list(outgoing.columns))
print("columns removed:", sorted(set(x.columns) - {"annual_income", "avg_satisfaction", "loyalty_card", "acquisition_channel"}))
print("rows sent:", len(outgoing), "out of", len(x), "| removed:", removed, "| k =", c["k_min"], "| unique rows:", c["unique"], "| automatic check:", c["ok"])
```
<!--output-->
```text
columns sent: ['pseudonym', 'region', 'band', 'acquisition_channel', 'loyalty_card', 'rounded_income', 'avg_satisfaction']
columns removed: ['age', 'birth_year', 'city', 'customer_id', 'spend_2025']
rows sent: 5921 out of 6000 | removed: 79 | k = 5 | unique rows: 0 | automatic check: True
```

Here is the note, which the numbers above let you fill in.

> **Transfer note.** *Purpose*: study the relationship between age, region, channel, loyalty card, income, and satisfaction (study commissioned by the owner, with no contact with customers). *Columns sent*: pseudonym, region, ten-year band, acquisition channel, loyalty card, income rounded to the thousand, average satisfaction. *Columns removed*: internal identifier, city, exact birth year, exact income, spending, exact age. *Transformations*: keyed pseudonym (HMAC-SHA-256), generalization (city → region, year → band), rounding of income, suppression of groups of fewer than 5 people. *Value of k*: 5 for the four quasi-identifiers; no unique row; 79 rows removed out of 6,000. *Automatic check*: no suspect column, k = 5 (see above). *Recipient and channel*: the service provider, through a secure sharing space with named access. *Storage*: the file is destroyed at the end of the study, no later than six months after it is sent, and this is confirmed in writing. *Key*: kept by the owner in a password vault, outside the transfer folder; the service provider does not receive it. *Limits*: the file is pseudonymized, not anonymized; inference on the satisfaction values is not ruled out (section 5.3.6).

## Hints for the applications

The hints below give the orders of magnitude to expect for the "Your turn" questions; the exact figures come from the applications' code.

**Application 5.1.** The classification has 4 direct identifiers, 4 quasi-identifiers, and one column in each of the three other families; no column is left out. The column `entry_source` says almost nothing about the person, but helps to find where defects come from. Consent is absent for 30.9% of the real rows: 31.0% for the checkout, 31.7% for imports, 30.5% for the website: the gap is small, and in this dataset empty values are simulated independently of the source. In a real situation, a source with clearly more empty values would point to a form or an import to fix upstream. The `no` appears only on the test rows (deliberately set aside here).

**Application 5.2.** The rich dictionary contains 1,798,500 fingerprints (17,985 addresses without a number, plus 99 numbered variants of each): it recovers **all 6,000 addresses**, against 5,142 (85.7%) with the simple dictionary, and none after keyed hashing. If the attacker knew the key, keyed hashing would offer no more protection than bare hashing: the key **is** the secret.

**Application 5.3.** Noise of \$2,000 brings the correlation from 0.360 to 0.355; noise of \$10,000 brings it to 0.250 (and the standard deviation goes from \$11,212 to \$15,049). The normal synthesis reproduces the correlation (0.362) but not the **shape**: the real income is skewed (skewness of 1.17, tail toward high incomes), whereas the normal distribution is symmetric (−0.02 for the synthetic income); it even produces 41 negative incomes.

**Application 5.4.** The pair (city, birth year) singles out the most customers (203 unique, 1,293 customers in a group of fewer than 5). Recipes with wide bands and large regions suppress the fewest rows (0.1% for 20 years and regions of 10 cities) but lose the most resolution; if the interest is in the effect of age, prefer a **narrow band** and a **large region** (5-year band, regions of 10 cities: 1.1% of rows to suppress; age is preserved, geography sacrificed).

**Application 5.5.** Of the shop's 5,442 orders, the date and the exact amount pinpoint 96.6% uniquely. Rounding the amount to \$10 lowers uniqueness more (50.4%) than moving from the date to the week (82.5%); combining the two is the most effective (7.8%). The orders that remain unique after the transformation are **removed** from the file or **merged** into an "other" category. No level of uniqueness is acceptable in absolute terms: it depends on the recipient and on how sensitive the data are, and the threshold you choose is written down.

**Application 5.6.** The share of very dissatisfied customers is 4.1%; 52 groups out of 136 have none, and in the most exposed group they make up 28.6% (2 out of 7). With ε = 1, the mean absolute error of the 28 published counts is 0.71; 5 cells have a true count of zero, and one of them is published with a positive value: for cells whose true count is 0, 1, or 2, this is an error of the same order as the count itself, which illustrates the rule "small groups are masked, not made noisy".

**Application 5.7.** The higher k is, the more rows are removed: 40 for k = 3, 79 for k = 5, 262 for k = 10. The table masked with the threshold of 10 has 4 `<10` cells: three in the row "1935-1944" and one (Social, 1945-1954). With the row totals alone, only one cell can be recovered: (1945-1954, Social). If the column totals are published too, everything can be recovered: the cell (1945-1954, Social) is deduced from its row total, then the cell (1935-1944, Social) from its column total, and the other two cells of the row "1935-1944" from the totals of their columns. A complementary suppression is therefore needed, or the first three bands should be merged.
