## 3.1 Dimensions of quality: accuracy, completeness, consistency, timeliness

Saying that data are "of good quality" means nothing until you have said **in what respect**. An address can be filled in but wrong, correct but out of date, right but written in three ways. Quality practitioners have therefore split the notion into **dimensions**, each with its own question and its own indicator. This section presents the six you will meet most often (the four in the title, plus validity and uniqueness), measures them on the shop's files, then brings them together in a dashboard.

### 3.1.1 Data are of quality "for a use"

The most useful definition is the one found in quality standards: data are of good quality when they are **fit for the use you want to make of them**. They are neither clean nor dirty in themselves. Take the shop's CRM and two uses:

- **sending a newsletter**: you need a well-formed email address, a consent, and a single row per person;
- **splitting customers by age band**: you need a birth date that is readable and plausible; the email does not matter at all.

The same file can be excellent for the second use and poor for the first. That is why every measure of quality starts with the question: *quality for what?* We will come back to these two uses, with numbers, in 3.1.7.

> 💡 **Intuition.** Data quality is like the quality of clothing: a coat that is perfect for winter is useless at the beach. We judge **fitness**, not perfection.

Here are the six dimensions, with the question each one asks.

| Dimension | Question | Example in the shop |
|---|---|---|
| **Completeness** | Are the expected values there? | is the customer's email filled in? |
| **Validity** | Do the values respect the required form and the permitted values? | does the email look like an email? |
| **Uniqueness** | Is each real thing represented only once? | does the customer appear twice? |
| **Consistency** | Do the data avoid contradicting each other, between columns and between sources? | does the register's total equal the sum of its lines? |
| **Accuracy** | Are the values close to reality? | is the order amount the right one? |
| **Timeliness** | Are the data recent enough for the use? | does the export contain yesterday's sales? |

### 3.1.2 Completeness: what is missing

**Completeness** is the share of the expected values that are actually present. It is measured at three levels: the **cell** (what share of a column's cells is filled in?), the **row** (what share of the rows has all its required fields?), and the **table** (do we have all the rows we expect, for example every day of the year?).

A first look at the CRM, column by column, takes one line:

```python
completeness = (crm.notna().mean() * 100).round(1)
print(completeness.sort_values().head(4).to_string())
```
<!--output-->
```text
marketing_consent     69.7
postal_code           94.1
email                 96.8
first_name           100.0
```

```python hide
num("pct_email_missing", round(100 * crm["email"].isna().mean(), 1)); num("pct_postal_missing", round(100 * crm["postal_code"].isna().mean(), 1)); num("pct_consent_missing", round(100 * crm["marketing_consent"].isna().mean(), 1))
complete = crm[["email", "postal_code", "marketing_consent"]].notna().all(axis=1)
num("pct_complete_record", round(100 * complete.mean(), 1)); num("n_complete_record", int(complete.sum()))
```
<!--output-->
```text
NUM pct_email_missing 3.2
NUM pct_postal_missing 5.9
NUM pct_consent_missing 30.3
NUM pct_complete_record 63.8
NUM n_complete_record 4557
```

Three columns have missing values: consent is absent from 30.3% of the rows, the postal code from 5.9%, and the email from 3.2%. But pay attention to what the absence **means**. An empty cell can mean "not asked", "refused", "forgotten", or "does not exist". For a consent, absence does **not** mean "yes": it means "we do not know", and the cautious rule is not to write to the person. At the level of the row, only 63.8% of the rows (4,557) have an email, a postal code, and a consent all at once.

> ⚠️ **Pitfall: absence in disguise.** A "missing" value is not always empty. In another of the shop's files (the stock spreadsheet), absence is written "ND" or "—", and a product out of stock is noted "out" instead of 0; in a form, you will find "0000000000" or "unknown". These values count as **present** for a naive indicator, although they are not usable as they stand. Before measuring completeness, list the placeholder values of each column (chapter 1 of this volume deals with cleaning them).

Missing values are not all alike for the analysis: everything depends on **why** they are missing (at random, according to another variable, or because of the value itself); section 1.1 of this volume sets out the types. Here we only measure their **extent**.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercise 3.1.

### 3.1.3 Validity and uniqueness: form and copies

**Validity** asks whether a value respects the rules of form: an email contains an `@`, a postal code has five digits, a consent is "yes" or "no". You can check it knowing nothing but the rule, often with a **regular expression** (a text pattern). Here is the test for an email, written to accept all ordinary forms and to refuse doubled `@` signs and consecutive dots:

```python
RE_EMAIL = r"[^@\s.]+(\.[^@\s.]+)*@[^@\s.]+(\.[^@\s.]+)+"
filled = crm["email"].notna()
malformed = filled & ~crm["email"].str.fullmatch(RE_EMAIL, na=False)
print("malformed emails:", int(malformed.sum()), "out of", int(filled.sum()))
```
<!--output-->
```text
malformed emails: 95 out of 6909
```

```python hide
bad_postal = crm["postal_code"].notna() & ~crm["postal_code"].str.fullmatch(T.RE_POSTAL, na=False)
num("n_email_bad", int(malformed.sum())); num("pct_email_bad", round(100 * malformed.sum() / filled.sum(), 1))
num("n_postal_bad", int(bad_postal.sum())); num("pct_postal_bad", round(100 * bad_postal.sum() / crm["postal_code"].notna().sum(), 1))
canon = T.canonical_city(crm["city"])
num("n_city_unknown", int(canon.isna().sum())); num("pct_city_unknown", round(100 * canon.isna().mean(), 1))
num("n_city_spellings", int(crm["city"].nunique()))
cons = crm["marketing_consent"].dropna()
num("n_consent_spellings", int(cons.nunique()))
mojibake = crm["last_name"].str.contains("Ã|Â", na=False)
num("n_mojibake", int(mojibake.sum()))
```
<!--output-->
```text
NUM n_email_bad 95
NUM pct_email_bad 1.4
NUM n_postal_bad 199
NUM pct_postal_bad 3.0
NUM n_city_unknown 634
NUM pct_city_unknown 8.9
NUM n_city_spellings 119
NUM n_consent_spellings 7
NUM n_mojibake 213
```

95 addresses, or 1.4% of the emails filled in, are malformed. Likewise, 199 postal codes have only four digits: the leading zero was lost when the postal code was read as a number (we saw this in Volume I, section 5.1.3: an identifier is read as text). The "city" field takes 119 different spellings for 20 cities, and the "consent" field 7. These differences in form are not errors of substance, but they **prevent counting**: you cannot group "City A" and "CITY A" without normalizing them.

**Validity** has two limits. First, it says nothing about **meaning**: `0000000000` is a perfectly valid phone number in form, and it belongs to a test row. Second, a value can respect the form and be wrong (a birth date of `03/04/1980` is valid, whether it stands for April 3 or March 4). Accuracy, which answers this second question, requires a reference (3.1.5).

**Uniqueness** requires that one real thing not be represented several times. For a key such as the order number, the test is simple: no duplicates. For a person, there is no reliable key, and we fall back on a clue, for example the normalized email:

```python
key = crm["email"].str.strip().str.lower()
duplicate = key.notna() & key.ne("test@example.com") & key.duplicated(keep="first")
print("redundant rows by email:", int(duplicate.sum()), "out of", len(crm))
```
<!--output-->
```text
redundant rows by email: 677 out of 7140
```

```python hide
nn = crm["email"].ne("test@example.com")
num("n_redundant", int(duplicate.sum())); num("pct_redundant", round(100 * duplicate.sum() / nn.sum(), 1))
extra = truth_crm["is_duplicate"].sum()
num("n_extra_true", int(extra)); num("pct_extra_true", round(100 * extra / (len(crm) - 140), 1))
num("n_tests", int((crm["email"] == "test@example.com").sum()))
```
<!--output-->
```text
NUM n_redundant 677
NUM pct_redundant 9.7
NUM n_extra_true 1000
NUM pct_extra_true 14.3
NUM n_tests 140
```

The test finds 677 redundant rows, or 9.7% of the file without its 140 test rows. A word of caution: this number is a **measurement**, not the truth. We will see in 3.1.8 how many duplicates it lets through.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.2 and 3.3.

### 3.1.4 Consistency: no contradictions

**Consistency** requires that the data not contradict each other. We look at it on three levels.

- **Between the columns of one row.** A customer cannot have signed up before being born, or at the age of six; a postal code belongs to a city; the amount cannot exceed the quantity multiplied by the price.
- **Between the rows of one table.** Two rows that describe the same customer must not give that customer two birth dates.
- **Between sources.** The total that the register prints at the bottom of its file must equal the sum of its lines; the website's export must match, order by order, what the database records. This last kind of consistency is the business of **reconciliation** (3.3).

Here is a check between columns: the age at signup. The signup date is always written day first; the birth date comes in several formats, which the function `parse_birth` (in `build/tools_ch03.py`) reads, also day first.

```python
birth = T.parse_birth(crm["birth_date"])
signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
signup_age = (signup - birth).dt.days / 365.25
print("signed up before age 16:", int((signup_age < 16).sum()), "| unreadable birth dates:", int(birth.isna().sum()))
```
<!--output-->
```text
signed up before age 16: 277 | unreadable birth dates: 666
```

```python hide
num("n_under16", int((signup_age < 16).sum())); num("n_birth_unreadable", int(birth.isna().sum())); num("pct_birth_unreadable", round(100 * birth.isna().mean(), 1))
impos = truth_crm["defects"].str.contains("birth_impossible").sum()
num("n_birth_impossible", int(impos))
us_ids = truth_crm[truth_crm["defects"].str.contains("birth_us_format")]["crm_id"]
us_raw = crm[crm["crm_id"].astype(int).isin(us_ids)]["birth_date"]
us_read = T.parse_birth(us_raw)
num("n_us", int(len(us_ids))); num("n_us_unreadable", int(us_read.isna().sum())); num("n_us_silent", int(us_read.notna().sum()))
same_day = us_raw.str[:2] == us_raw.str[3:5]
num("n_us_same", int(same_day.sum())); num("n_us_wrong", int((us_read.notna() & ~same_day).sum())); num("n_impossible_unreadable", int(birth.isna().sum() - us_read.isna().sum()))
```
<!--output-->
```text
NUM n_under16 277
NUM n_birth_unreadable 666
NUM pct_birth_unreadable 9.3
NUM n_birth_impossible 68
NUM n_us 1051
NUM n_us_unreadable 622
NUM n_us_silent 429
NUM n_us_same 31
NUM n_us_wrong 398
NUM n_impossible_unreadable 44
```

Two observations. First, 666 birth dates (9.3%) cannot be read at all: 44 do not exist on the calendar (February 31, month 13, and so on), and the other 622 were typed the American way (`month/day/year`) with a day above 12, which our day-first reading takes for a month. Second, and more worrying, there are 1,051 of these American-style entries in all, and the remaining 429 give a **perfectly readable** date: it is right in the 31 cases where the day and the month are the same number, and **wrong** in the other 398 (March 4 has become April 3). The consistency check sees almost none of them. A check catches only what it knows how to see. The age check also flags 277 customers who "signed up before age 16": without investigating, we do not know whether the birth date or the signup date is wrong, and so we **flag** the row instead of correcting it.

> ⚠️ **Pitfall: read without guessing.** When the format of a date is ambiguous, do not choose silently: count the ambiguous rows, flag them, and ask the source which format it uses. Converting 1,051 dates by guesswork gives you a file that looks clean and lies.

### 3.1.5 Accuracy: close to reality

**Accuracy** asks whether the value is close to the reality it describes. It is the most important dimension and the hardest to measure, because in general we do not know what the reality is: we need a **reference**, that is, another source judged more reliable (the database, a statement, a physical inventory, or the built-in truth in the case of our simulated data).

For the shop, the reference database lets us measure the accuracy of the website's export: order by order, is the total read in the export equal to the one in the database?

```python
t_site = site["total"].map(T.site_amount_to_number)
db_total = lines.groupby("order_id")["amount"].sum()
site_in_db = site["order_ref"].str.extract(r"WEB-(\d{6})")[0].astype(float).map(db_total)
exact = (t_site - site_in_db).abs().dropna() <= 0.01
print("orders whose total, as read, is exact:", round(100 * exact.mean(), 1), "%")
```
<!--output-->
```text
orders whose total, as read, is exact: 59.8 %
```

```python hide
num("pct_site_exact", round(100 * exact.mean(), 1)); num("n_site_exact_eval", int(len(exact)))
after = site["created_at"].str.endswith("Z")
num("pct_site_after", round(100 * after.mean(), 1))
num("pct_site_exact_before", round(100 * exact[~after[exact.index]].mean(), 1)); num("pct_site_exact_after", round(100 * exact[after[exact.index]].mean(), 1))
maxi = entered["quantity"] * entered["unit_price"]
plaus = (entered["amount"] > 0) & (entered["amount"] <= maxi + 0.01)
num("pct_entered_plausible", round(100 * plaus.mean(), 1)); num("n_entered_anomalies", int((entered["anomaly"].notna()).sum()))
```
<!--output-->
```text
NUM pct_site_exact 59.8
NUM n_site_exact_eval 6199
NUM pct_site_after 40.2
NUM pct_site_exact_before 100.0
NUM pct_site_exact_after 0.0
NUM pct_entered_plausible 98.6
NUM n_entered_anomalies 85
```

Only 59.8% of the orders are exact. Split the export into two periods and the answer becomes crystal clear: 100.0% accurate **before** September 15, 0.0% **from that day on**. This is not a gradual breakdown: it is a single event (the platform changed the unit of its amounts, which became cents), which 3.2.5 and 3.3.3 will detect and explain.

Accuracy can also be approached without an external reference, through **plausibility bounds**. For the 6,000 order lines typed in by hand, an amount must be strictly positive and must not exceed the quantity multiplied by the price: 98.6% of the lines respect this rule, and the other 85 are the data entry errors injected into the file (shifted decimal point, flipped sign, zero, value 9999). This **plausibility** rule does not prove that a value is accurate, but it does prove the **inaccuracy** of those that break it.

### 3.1.6 Timeliness: how recent is it?

**Timeliness** (also called freshness) measures the gap between the state of the world and the state of the data. You read it in two places: the **date of the last record** (is it recent?) and the **refresh rate** (is the source updated often enough for the use?). A daily dashboard fed by a monthly export is never up to date, however good each row may be.

```python
last = {"CRM (last signup)": signup.max(), "Website (last order)": pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").max(),
        "Register (last sale)": register["date"].max()}
for name, d in last.items():
    print(f"{name:22s} {d:%Y-%m-%d}   delay: {(REF - d.normalize()).days} days")
```
<!--output-->
```text
CRM (last signup)      2025-12-30   delay: 6 days
Website (last order)   2025-12-31   delay: 5 days
Register (last sale)   2025-12-31   delay: 5 days
```

The report is dated January 5, 2026, and the three sources stop on December 30 or 31: the delay is five to six days, which is **normal** for an annual review and **too long** for weekly monitoring. Here again, fitness for use decides.

Timeliness has another, more insidious side: the **stability of the definition over time**. Data can be up to date and change meaning along the way, like the website's amount, which switched to cents on September 15. A long series is consistent only if each column means the same thing from beginning to end; this is what the checks over time of 3.2.5 verify.

### 3.1.7 A quality dashboard

To steer the work, we gather these measures into a **dashboard**: one row per source, one column per dimension, one color per level. Each box is the average of a few simple **indicators** (percentages of compliant rows). The function `quality_indicators` (in `build/tools_ch03.py`) computes twenty-six indicators on our three sources; here is how we put them together:

```python
ind = T.quality_indicators(crm, site, site_l, register, files, orders, lines, products, REF)
sc = ind[ind["dimension"] != "Timeliness"].groupby(["source", "dimension"])["value"].mean().round(1)
print(sc.loc["CRM"].to_string())
```
<!--output-->
```text
dimension
Completeness    86.9
Consistency     95.2
Uniqueness      90.3
Validity        95.0
```

```python hide-code
print(sc.unstack("dimension").reindex(columns=["Completeness", "Validity", "Uniqueness", "Consistency", "Accuracy"]).to_string(na_rep="n/a"))
```
<!--output-->
```text
dimension  Completeness  Validity  Uniqueness  Consistency  Accuracy
source                                                              
CRM                86.9      95.0        90.3         95.2       n/a
Register           96.9       n/a        98.8         25.0      99.5
Website           100.0      79.9        98.1         59.8      59.8
```

```python hide
for (src, dim), v in sc.items():
    num(f"sc_{src}_{dim}", v)
act = ind[ind["dimension"] == "Timeliness"].set_index("source")["value"]
num("act_crm", int(act["CRM"])); num("act_site", int(act["Website"])); num("act_register", int(act["Register"]))
mail_ok = crm["email"].notna() & crm["email"].str.fullmatch(T.RE_EMAIL, na=False) & (T.normalize_consent(crm["marketing_consent"]) == "yes") & nn & ~duplicate
age_ok = (birth.dt.year >= 1925) & (birth <= pd.Timestamp("2009-12-31")) & nn
num("pct_use_mail", round(100 * mail_ok.mean(), 1)); num("n_use_mail", int(mail_ok.sum()))
num("pct_use_age", round(100 * age_ok.mean(), 1)); num("n_use_age", int(age_ok.sum()))
level = lambda v: "green" if v >= 98 else ("orange" if v >= 90 else "red")
flat = sc.reset_index()
flat["level"] = flat["value"].map(level)
num("n_red", int((flat["level"] == "red").sum())); num("n_orange", int((flat["level"] == "orange").sum())); num("n_green", int((flat["level"] == "green").sum()))
cols = ["Completeness", "Validity", "Uniqueness", "Consistency", "Accuracy", "Timeliness"]
fig, ax = plt.subplots(figsize=(7.6, 2.6))
color = {"green": "#bfe8d6", "orange": "#fde3b0", "red": "#f5c0bd", "na": "#ececec"}
for i, src in enumerate(["CRM", "Website", "Register"]):
    for j, dim in enumerate(cols):
        if dim == "Timeliness":
            v = act[src]; lev = "green" if v <= 7 else ("orange" if v <= 30 else "red"); txt = f"{int(v)} days"
        elif (src, dim) in sc.index:
            v = sc[(src, dim)]; lev = level(v); txt = f"{v:.1f}%"
        else:
            lev, txt = "na", "n/a"
        ax.add_patch(plt.Rectangle((j, 2 - i), 0.96, 0.92, color=color[lev]))
        ax.text(j + 0.48, 2 - i + 0.46, txt, ha="center", va="center", fontsize=9)
for j, dim in enumerate(cols):
    ax.text(j + 0.48, 3.12, dim, ha="center", va="bottom", fontsize=8, weight="bold")
for i, src in enumerate(["CRM", "Website", "Register"]):
    ax.text(-0.1, 2 - i + 0.46, src, ha="right", va="center", fontsize=10, weight="bold")
ax.set_xlim(-0.9, 6); ax.set_ylim(-0.1, 3.6); ax.axis("off")
fig.savefig("figures/ch03-dashboard.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM sc_CRM_Completeness 86.9
NUM sc_CRM_Consistency 95.2
NUM sc_CRM_Uniqueness 90.3
NUM sc_CRM_Validity 95.0
NUM sc_Register_Accuracy 99.5
NUM sc_Register_Completeness 96.9
NUM sc_Register_Consistency 25.0
NUM sc_Register_Uniqueness 98.8
NUM sc_Website_Accuracy 59.8
NUM sc_Website_Completeness 100.0
NUM sc_Website_Consistency 59.8
NUM sc_Website_Uniqueness 98.1
NUM sc_Website_Validity 79.9
NUM act_crm 6
NUM act_site 5
NUM act_register 5
NUM pct_use_mail 58.1
NUM n_use_mail 4149
NUM pct_use_age 88.4
NUM n_use_age 6310
NUM n_red 5
NUM n_orange 4
NUM n_green 4
```

The first line of code computes the indicators, and the second averages those that are percentages (timeliness is a delay in days, read separately); the table that follows gives the score of each dimension for each source.

![Quality dashboard of the shop's three sources: score by dimension (percentage of compliance, delay in days for timeliness), colored according to example thresholds (green from 98%, orange from 90% to 98%, red below; for timeliness, green up to 7 days). "n/a": dimension not measured with the data we have.](figures/ch03-dashboard.png)

The thresholds (98% and 90%) are **example conventions**: they must be set with the people who use the data, for each use. Timeliness aside, the dashboard has 5 red boxes, 4 orange, and 4 green. Three readings:

- the **CRM** is orange on uniqueness (90.3%), validity (95.0%), and consistency (95.2%), and its average completeness (86.9%, in red) is dragged down by the consent column;
- the **website** has an accuracy of 59.8%: this is the change of unit on September 15;
- the **register** is accurate line by line (99.5% of its lines are found in the database) but not very **consistent** (25.0% on average): its files do not all have the same format, and not one of its control totals is met.

Back to the use. Is the CRM usable **for sending the newsletter**? We need a well-formed email, a "yes" consent, and a row that is neither a test nor a copy of another: that leaves only 58.1% of the rows (4,149). Is it usable **for splitting customers by age**? We need a plausible birth date: 88.4% of the rows (6,310) qualify. The same file, two verdicts: that is what "quality for a use" means.

> ✅ **Key takeaways.** A quality dashboard is read **by source, by dimension, and by use**. It is there to decide *what to fix first*, not to hand out grades.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.4 and 3.5.

### 3.1.8 Four pitfalls of quality indicators

An indicator is an **instrument**, with its limits. Here are four common mistakes.

**First pitfall: the indicator is not the thing.** The uniqueness test by email found 677 redundant rows (9.7%). The built-in truth, which we can open for once, contains 1,000 (14.3%): the test lets almost a third of them through, because copies do not always share the email (it is missing or damaged, for example with a doubled `@` or a doubled dot). A duplicate indicator measures only **the duplicates it knows how to recognize**.

```python hide
dupl = register.duplicated(subset=["file", "ticket", "date", "time", "item", "qty", "unit_price", "amount"], keep="first")
truth_reg = pd.read_csv(os.path.join(D, "truth_register.csv"))
num("n_copies_flagged", int(dupl.sum())); num("n_copies_true", int(truth_reg["is_duplicate"].sum())); num("pct_copies_flagged", round(100 * dupl.mean(), 1)); num("pct_copies_true", round(100 * truth_reg["is_duplicate"].sum() / len(register), 1))
```
<!--output-->
```text
NUM n_copies_flagged 154
NUM n_copies_true 67
NUM pct_copies_flagged 1.2
NUM pct_copies_true 0.5
```

**Second pitfall: an overzealous indicator is wrong too.** On the register, looking for **identical** lines flags 154 of them, or 1.2% of the lines, whereas double scanning explains only 67 (0.5%): the others are legitimate purchases of the same item on two lines of the same ticket. A rule must be judged on its **false positives** as much as on what it misses.

**Third pitfall: one hundred percent proves nothing.** A "phone" column filled 100% with `0000000000` is complete and valid. An average of scores can also hide a disaster: a dashboard with an average compliance of 97% can contain a vital column at 60%. Look at the **indicators**, not only at their average.

**Fourth pitfall: measuring what is easy.** We readily measure completeness and validity, which need no reference, and neglect accuracy, which does need one. Yet the most expensive errors are often errors of accuracy (a unit that changes, a shifted amount) that neither completeness nor validity can see.

> ✅ **Key takeaways from section 3.1.**
> - Data are of quality **for a use**; we measure **dimensions**: completeness, validity, uniqueness, consistency, accuracy, timeliness.
> - Each dimension is expressed as one or more **percentages of compliant rows** (or a delay in days); a dashboard brings them together by source.
> - Accuracy requires a **reference**; without one, we measure only plausibility.
> - An indicator is an instrument: it misses some cases (unrecognized duplicates) and invents others (false positives).

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.5.
