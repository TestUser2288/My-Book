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

```python hide
print("NUM n_cand", len(dico)); print("NUM n_recovered", int(recovered.sum())); print("NUM pc_recovered", round(recovered.mean() * 100, 1))
print("NUM n_ids", int(ids_found.sum())); print("NUM n_hmac", int(keyed.isin(dico.keys()).sum()))
print("NUM n_match_key", len(kc & ks)); print("NUM n_match_clear", len(set(nm(crm["email"])) & set(nm(site["customer_email"]))))
print("NUM corr_raw", r(x["annual_income"])); print("NUM corr_noise", r(noisy)); print("NUM corr_rounded", r(rounded)); print("NUM mean_raw", round(x["annual_income"].mean())); print("NUM mean_noise", round(noisy.mean()))
print("NUM sd_raw", round(x["annual_income"].std())); print("NUM sd_noise", round(noisy.std()))
print("NUM corr_synth", round(float(np.corrcoef(synth["age"], synth["annual_income"])[0, 1]), 3))
```
<!--output-->
```text
NUM n_cand 17985
NUM n_recovered 5142
NUM pc_recovered 85.7
NUM n_ids 6000
NUM n_hmac 0
NUM n_match_key 2845
NUM n_match_clear 2845
NUM corr_raw 0.36
NUM corr_noise 0.332
NUM corr_rounded 0.36
NUM mean_raw 28322
NUM mean_noise 28280
NUM sd_raw 11212
NUM sd_noise 12305
NUM corr_synth -0.003
```

> ✅ **Key takeaways.** To pseudonymize is to replace the identifier with a code while keeping the links between rows: it is useful, but it **does not anonymize**. A hash without a key can be undone with a dictionary (more than 85% of the shop's emails, every customer number); a keyed hash and a lookup table kept apart hold up. Every technique (generalization, noise, synthesis) removes information: measure what you lose. A file is anonymous when people can be neither singled out, nor linked, nor inferred about: this has to be **tested**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.2 and 5.3, exercises 5.4 to 5.6.
