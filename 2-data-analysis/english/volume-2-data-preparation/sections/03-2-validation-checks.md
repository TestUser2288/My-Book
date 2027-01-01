## 3.2 Validation checks

The previous section **measured** quality. This one **enforces** it: a validation check is a rule that every row (or every file) must respect, verified automatically, with a result that says **how many rows fail, which ones, and what we do about them**. It is the basic tool of any reliable processing chain: without checks, a defect comes to light only on the day someone is surprised by it.

### 3.2.1 A check is a rule that returns its failures

A good check has four qualities.

- **It is explicit**: it has a readable name ("malformed email"), not a number.
- **It returns the failing rows**, not just a "yes" or a "no". Knowing that there are 95 malformed emails is useful; having the list of the 95 rows is what lets you act.
- **It has a severity**: an error that blocks (a total that does not add up) is not a warning (a city written in capitals).
- **It can be rerun**: you launch it again on each new delivery of data, without changing anything.

In pandas, the simplest form of a check is a function that receives a column and returns a **Boolean mask** of the failing rows: `True` wherever the rule is broken. You can then count (`mask.sum()`), look (`df[mask]`), and, later, correct or exclude.

> 💡 **Intuition.** A check is a **smoke detector**: it does not fight the fire, it reports it early, in the exact place. The decision (put it out, evacuate, ignore it) comes afterward (3.2.8).

### 3.2.2 Checks on form: type, format, list of values

The most common checks look at the **form** of a value. Three families cover almost every need.

- **Type**: is the value a number, a date, a text? We test it by trying to convert: `to_numeric` from pandas, with `errors="coerce"`, returns a missing value wherever the conversion fails, and we count those missing values (apart from the cells that were already empty).
- **Format**: does the value match a pattern? We use a **regular expression** (a small pattern language: `\d{5}` means "five digits", `[^@\s]+` "one or more characters that are neither `@` nor a space").
- **List of values**: does the value belong to an allowed set (`yes`, `no`)?

We write the mechanics of the format once, and reuse them for every column:

```python
def format_failures(series, pattern):
    """filled-in rows whose value does not match the pattern (regular expression)"""
    return series.notna() & ~series.str.fullmatch(pattern, na=False)

def list_failures(series, allowed):
    """filled-in rows whose value is not in the list"""
    return series.notna() & ~series.isin(allowed)
```

Both functions deliberately ignore **missing** values: absence is a matter of completeness (3.1.2), not of format. Mixing the two would produce an unreadable report, where every empty cell would count as a "format error".

Let us apply them to the CRM, together with the reading functions for cities and birth dates:

```python
crm_rules = {
    "malformed email": format_failures(crm["email"], T.RE_EMAIL),
    "postal code ≠ 5 digits": format_failures(crm["postal_code"], T.RE_POSTAL),
    "consent outside {yes, no}": list_failures(crm["marketing_consent"], ["yes", "no"]),
    "city not recognized": T.canonical_city(crm["city"]).isna(),
    "unreadable birth date": birth.isna(),
    "test row": crm["email"].eq("test@example.com"),
}
print(T.summarize_checks(crm_rules, len(crm)).to_string(index=False))
```
<!--output-->
```text
                    check  failures  rate_pct
          malformed email        95       1.3
   postal code ≠ 5 digits       199       2.8
consent outside {yes, no}      2428      34.0
      city not recognized       634       8.9
    unreadable birth date       666       9.3
                 test row       140       2.0
```

```python hide
crm_keys = {"malformed email": "email", "postal code ≠ 5 digits": "postal", "consent outside {yes, no}": "consent", "city not recognized": "city",
            "unreadable birth date": "birth", "test row": "test"}
for k, m in crm_rules.items():
    num("crm_" + crm_keys[k], int(m.sum()))
cn = T.normalize_consent(crm["marketing_consent"])
num("n_consent_norm", int(((cn == "yes") & (crm["marketing_consent"] != "yes")).sum())); num("n_consent_no", int((cn == "no").sum()))
```
<!--output-->
```text
NUM crm_email 95
NUM crm_postal 199
NUM crm_consent 2428
NUM crm_city 634
NUM crm_birth 666
NUM crm_test 140
NUM n_consent_norm 2428
NUM n_consent_no 140
```

Here the rates are computed over **all** the rows (95 emails out of 7,140 make 1.3%), whereas 3.1.3 divided by the values filled in (1.4%): always say which denominator you use. The consent check is the noisiest: 2,428 rows fail, because "Yes", "YES", "Y", "1", and "TRUE" are not "yes" in the strict sense. This is an excellent example of a **rule that is too strict**: the check is right (the form is not standardized), but the proper response is to **normalize** (all five spellings mean "yes"), not to reject. Conversely, the 95 malformed emails and the 199 four-digit postal codes call for a correction or an investigation.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercise 3.6.

### 3.2.3 Checks on range and on dependency between columns

A **range check** verifies that a value stays within bounds (a positive amount, an age between 16 and 100). A fixed bound is chosen with the people who know the business; a statistical bound is deduced from the data, like the rule of 1.5 interquartile ranges (see Volume I, section 1.1.3).

A **dependency check** compares several columns of the same row: the amount of an order line cannot exceed the quantity multiplied by the price, and cannot be negative or zero. This second type of rule uses information that the first ignores. Let us compare them on the 6,000 order lines typed in by hand, 85 of which contain a known data entry error (the last line of the calculation uses the truth, only to judge):

```python
q1, q3 = entered["amount"].quantile([0.25, 0.75])
range_rule = entered["amount"] > q3 + 1.5 * (q3 - q1)                         # statistical rule, a single column
cross_rule = (entered["amount"] <= 0) | (entered["amount"] > entered["quantity"] * entered["unit_price"] + 0.01)
true = entered["anomaly"].notna()                                             # the truth (for evaluation only)
for name, r in {"range (1.5 interquartile ranges)": range_rule, "dependency (0 < amount ≤ qty × price)": cross_rule}.items():
    print(f"{name:38s} flagged {int(r.sum()):4d} | true {int((r & true).sum()):3d} | false alarms {int((r & ~true).sum()):3d}")
```
<!--output-->
```text
range (1.5 interquartile ranges)       flagged  403 | true  52 | false alarms 351
dependency (0 < amount ≤ qty × price)  flagged   85 | true  85 | false alarms   0
```

```python hide
num("n_range_flag", int(range_rule.sum())); num("n_range_true", int((range_rule & true).sum())); num("n_range_fp", int((range_rule & ~true).sum()))
num("n_cross_flag", int(cross_rule.sum())); num("n_cross_true", int((cross_rule & true).sum())); num("n_cross_fp", int((cross_rule & ~true).sum()))
num("range_threshold", round(q3 + 1.5 * (q3 - q1), 2))
```
<!--output-->
```text
NUM n_range_flag 403
NUM n_range_true 52
NUM n_range_fp 351
NUM n_cross_flag 85
NUM n_cross_true 85
NUM n_cross_fp 0
NUM range_threshold 109.32
```

The range rule, which looks only at the amount, flags 403 lines above \$109.32 but only 52 of them are true errors; the other 351 are large, perfectly legitimate purchases. The dependency rule flags 85 lines, **all** of them true errors, with 0 false alarms. It even catches the **negative** and **zero** amounts, which the statistical rule, used here only on the high side, does not see. Do not expect such a perfect score in real life: an amount typed too low would still be positive and below quantity × price, and would slip through.

> 💡 **Intuition.** A value is not an outlier on its own: it is one **in relation to something else**. An amount of \$400 is ordinary for ten chairs and absurd for one \$2 pen. The most precise checks compare **columns with each other** (amount and price, order date and delivery date, city and postal code).

### 3.2.4 Checks on uniqueness and counts: control totals

Three very profitable checks have nothing sophisticated about them.

- **The uniqueness of a key**: an order number must appear only once (`series.duplicated()`). On the website's export, the test finds 121 repeated numbers.
- **Control totals**: when a source gives a total, we **recompute** it from the detail. The register prints one at the bottom of each file; comparing it with the sum of the lines is an end-to-end check.
- **Counts between tables**: every header must have its lines, and every line its header.

```python
read = register.groupby("file")["amount"].sum().round(2)
printed = files.set_index("file")["printed_total"]
ctrl = pd.DataFrame({"read": read, "printed": printed, "gap": (read - printed).round(2)})
ctrl["gap_pct"] = (100 * ctrl["gap"] / ctrl["printed"]).round(2)
print(ctrl.head(6).to_string())
```
<!--output-->
```text
                          read   printed      gap  gap_pct
file                                                      
register_2025-01.csv  37826.31  38882.41 -1056.10    -2.72
register_2025-02.csv  32273.46  33079.41  -805.95    -2.44
register_2025-03.csv  37863.67  39038.90 -1175.23    -3.01
register_2025-04.csv  45426.14  45832.57  -406.43    -0.89
register_2025-05.csv  43381.31  44905.92 -1524.61    -3.40
register_2025-06.csv  42277.42  43118.16  -840.74    -1.95
```

```python hide
num("n_ctrl_ko", int((ctrl["gap_pct"].abs() > 0.5).sum())); num("gap_ctrl_total", round(float(ctrl["gap"].sum()), 2)); num("gap_pct_max", round(float(ctrl["gap_pct"].abs().max()), 1)); num("gap_pct_min", round(float(ctrl["gap_pct"].abs().min()), 1))
no_line = ~site["order_ref"].isin(site_l["order_ref"])
no_header = ~site_l["order_ref"].isin(site["order_ref"])
num("n_no_line", int(no_line.sum())); num("n_no_header", int(no_header.sum()))
```
<!--output-->
```text
NUM n_ctrl_ko 12
NUM gap_ctrl_total -13077.49
NUM gap_pct_max 3.4
NUM gap_pct_min 0.9
NUM n_no_line 60
NUM n_no_header 0
```

**Not one** of the twelve files meets its total: the gap ranges from 0.9% to 3.4% in absolute value, and all 12 files exceed the 0.5% tolerance. This is not an error in the total (we will see in 3.3.4 that it is exact), but the sign that the sum of the lines read is **incomplete**: the empty amounts are missing from it. The check does not say *why*; it says *that there is something to explain*, and that is its job.

The count between tables is just as telling:

```python
no_line = ~site["order_ref"].isin(site_l["order_ref"])
print("headers without any line:", int(no_line.sum()), "| lines without a header:", int((~site_l["order_ref"].isin(site["order_ref"])).sum()))
print(site.loc[no_line, "customer_email"].value_counts().to_string())
```
<!--output-->
```text
headers without any line: 60 | lines without a header: 0
customer_email
test@example.com    60
```

The 60 orders without lines all have the same address, `test@example.com`: they are the web team's test orders. A simple referential integrity check ("every order has at least one line") found them without knowing that they existed. Such rows, whose counterpart is missing in the other table, are called **orphans**; they are almost always the symptom of another defect.

### 3.2.5 Checks over time: holes, future dates, and breaks

Series of data have one more dimension, **time**, and three checks go with it.

- **Impossible dates**: in the future (an order dated tomorrow) or before the business started.
- **Holes**: a day or a week without any row although activity is never zero. In the website's export, there are 0 days without an order in 2025; no date is in the future (0).
- **Breaks**: a level, a unit, or a format that changes abruptly. This is the most dangerous one, because each row remains valid.

The break of September 15 is detected by comparing each day with the week before it:

```python
site["date"] = pd.to_datetime(site["created_at"].str.replace("Z", ""), format="ISO8601").dt.normalize()
site["t"] = site["total"].map(T.site_amount_to_number)
daily = site.groupby("date")["t"].median()
daily_ratio = daily / daily.rolling(7).median().shift(1)
first = daily_ratio[daily_ratio > 10]
print("first day whose median amount is more than 10 times that of the week before:", first.index[0].date(), "| ratio:", round(first.iloc[0]))
```
<!--output-->
```text
first day whose median amount is more than 10 times that of the week before: 2025-09-15 | ratio: 147
```

```python hide
num("jump_ratio", round(float(first.iloc[0]))); num("jump_date", first.index[0].strftime("%Y-%m-%d"))
num("median_jump_day", float(daily[first.index[0]])); num("median_week_before", round(float(daily.rolling(7).median().shift(1)[first.index[0]]), 2))
monthly = site.groupby(site["date"].dt.to_period("M"))["t"].median()
num("med_aug", round(float(monthly[pd.Period("2025-08")]), 1)); num("med_oct", round(float(monthly[pd.Period("2025-10")]), 0)); num("ratio_oct_aug", round(float(monthly[pd.Period("2025-10")] / monthly[pd.Period("2025-08")])))
num("n_days_without", int(len(pd.date_range("2025-01-01", "2025-12-31").difference(site["date"].unique())))); num("n_future", int((site["date"] > REF).sum()))
num("n_site_ref_dup", int(site["order_ref"].duplicated().sum()))
fig, ax = plt.subplots(figsize=(6.4, 3.0))
x = [str(p) for p in monthly.index]
ax.bar(x, monthly.values, color=[BLUE if p < pd.Period("2025-09") else ORANGE for p in monthly.index], width=0.65)
ax.set_yscale("log"); ax.set_ylabel("Median amount (log scale)")
ax.set_xticks(range(len(x))); ax.set_xticklabels([pd.Period(p).strftime("%b") for p in x])
ax.annotate("change of unit\n(September 15)", xy=(8, monthly.values[8]), xytext=(4.2, 2500), arrowprops=dict(arrowstyle="->", color=MUTED), fontsize=8)
ax.set_title("Median amount of the website's orders, read without precautions", loc="left", fontsize=10)
fig.savefig("figures/ch03-website-break.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM jump_ratio 147
NUM jump_date 2025-09-15
NUM median_jump_day 11676.5
NUM median_week_before 79.25
NUM med_aug 85.7
NUM med_oct 8396.0
NUM ratio_oct_aug 98
NUM n_days_without 0
NUM n_future 0
NUM n_site_ref_dup 121
```

On September 15, 2025, the ratio is 147: the median amount of an order jumps from about \$80 the week before to more than 11,600. No row, taken on its own, is invalid; it is the **series** that breaks. (A change of unit multiplies by 100; the rest comes from the ordinary variation between days, with about seventeen orders a day.)

![Median amount of the website's orders by month, read without precautions (logarithmic scale). It is around \$80 from January to August, then in the thousands from September on: since September 15, the platform has exported its amounts in cents.](figures/ch03-website-break.png)

The monthly median is \$85.7 in August and 8,396 in October, or 98 times more. An analyst who had simply added up the website's amounts would have announced a revenue forty times the real one (3.3.3). The check over time costs five lines and prevents this mistake.

> ⚠️ **Pitfall: a row-by-row check is blind to breaks.** Checks on form, range, and uniqueness judge each row in isolation. To see a break, you must compare **periods**: a level, an average, a distribution of values. The general rule is to check each quantitative column **over time**, before aggregating it.

> 📒 **Practice.** Workbook, chapter 3: applications 3.3 and 3.4, exercises 3.7 and 3.8.

### 3.2.6 A check report

When checks multiply, we put them in a **report**: one row per rule, with the source, the severity, the number of failures, the rate, and an example. Here is the principle, on the CRM checks; the full report brings the three sources together:

```python
report = T.summarize_checks({f"CRM: {k}": v for k, v in crm_rules.items()}, len(crm))
report["severity"] = ["warning", "error", "warning", "warning", "error", "error"]
print(report.sort_values("rate_pct", ascending=False).head(5).to_string(index=False))
```
<!--output-->
```text
                         check  failures  rate_pct severity
CRM: consent outside {yes, no}      2428      34.0  warning
    CRM: unreadable birth date       666       9.3    error
      CRM: city not recognized       634       8.9  warning
   CRM: postal code ≠ 5 digits       199       2.8    error
                 CRM: test row       140       2.0    error
```

```python hide
register_dupl = register.duplicated(subset=["file", "ticket", "date", "time", "item", "qty", "unit_price", "amount"], keep="first")
tr = {
    "Website: status outside {paid, cancelled}": (~site["status"].isin(["paid", "cancelled"]), "warning", len(site)),
    "Website: repeated order number": (site["order_ref"].duplicated(), "error", len(site)),
    "Website: test order": (site["customer_email"].eq("test@example.com"), "error", len(site)),
    "Website: header without lines": (no_line, "error", len(site)),
    "Website: rows after the change of unit": (site["date"] >= first.index[0], "error", len(site)),
    "Register: empty amount": (register["amount"].isna(), "error", len(register)),
    "Register: exact copy of a line": (register_dupl, "warning", len(register)),
    "Register: amount > qty × price": ((register["amount"] > register["qty"] * register["unit_price"] + 0.01), "error", len(register)),
}
report_rows = [{"check": f"CRM: {k}", "failures": int(m.sum()), "rate_pct": round(100 * m.sum() / len(crm), 1), "severity": g} for (k, m), g in zip(crm_rules.items(), ["warning", "error", "warning", "warning", "error", "error"])]
report_rows += [{"check": k, "failures": int(m.sum()), "rate_pct": round(100 * m.sum() / n, 1), "severity": g} for k, (m, g, n) in tr.items()]
full_report = pd.DataFrame(report_rows).sort_values("rate_pct", ascending=False).reset_index(drop=True)
num("n_rules", len(full_report)); num("n_errors", int((full_report["severity"] == "error").sum()))
num("rate_site_break", float(full_report.loc[full_report["check"].str.contains("change of unit"), "rate_pct"].iloc[0]))
fig, ax = plt.subplots(figsize=(7.0, 3.6))
d = full_report.iloc[::-1]
ax.barh(d["check"], d["rate_pct"], color=[RED if g == "error" else ORANGE for g in d["severity"]], height=0.65)
for i, (v, e) in enumerate(zip(d["rate_pct"], d["failures"])):
    ax.text(v + 0.5, i, f"{v:.1f}% ({e:,})", va="center", fontsize=7.5)
ax.set_xlim(0, d["rate_pct"].max() * 1.35); ax.set_xlabel("Share of failing rows (%)"); ax.tick_params(axis="y", labelsize=7.5)
fig.savefig("figures/ch03-check-report.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM n_rules 14
NUM n_errors 9
NUM rate_site_break 40.2
```

The principle comes down to three moves: **gather** the masks, turn them into a table, **sort** by importance. The figure gives the complete view of the three sources: 14 rules, 9 of them classed as "error".

![Check report: share of failing rows for each rule on the three sources, with the number of rows in parentheses. Red: error (to correct or to block); orange: warning.](figures/ch03-check-report.png)

A good report gives, for each rule, **a few examples of failing rows**: that is what makes the report actionable. Here are three malformed emails from the CRM:

```python
print(crm.loc[crm_rules["malformed email"], ["crm_id", "email"]].head(3).to_string(index=False))
```
<!--output-->
```text
crm_id                         email
  6450  vemonea..ostlin@mail.example
  2108 fevinia..valvane@mail.example
  2106   orlonel..kelkan@example.org
```

The doubled dot jumps out (in other rows, it is the `@` that is doubled): the example tells you the cause faster than the counter does.

### 3.2.7 The same checks in SQL

When the data live in a database, the checks are written in SQL, in two ways.

The first is **preventive**: the database **refuses** an invalid row when it is written, thanks to **constraints** declared on the table (`PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `CHECK`). This is the strongest check, since invalid data never get in:

```python hide
con = sqlite3.connect(":memory:")
crm.to_sql("crm", con, index=False); site.drop(columns=["date", "t"]).to_sql("site", con, index=False); site_l.to_sql("site_lines", con, index=False)
```

```python
con.execute("""CREATE TABLE clean_customers (crm_id INTEGER PRIMARY KEY, postal_code TEXT CHECK (postal_code IS NULL OR length(postal_code) = 5),
                                              consent TEXT CHECK (consent IN ('yes', 'no')))""")
try:
    con.execute("INSERT INTO clean_customers VALUES (1, '1234', 'yes')")
except sqlite3.IntegrityError as e:
    print("row refused:", e)
```
<!--output-->
```text
row refused: CHECK constraint failed: postal_code IS NULL OR length(postal_code) = 5
```

Notice the `IS NULL OR` for the postal code. It is there for the reader: in SQL, a `CHECK` constraint refuses a row only if its condition is **false**, and a condition on an empty value is neither true nor false. An empty consent would therefore be accepted too; to forbid it, add `NOT NULL`.

The second way is **detective**: we query data that are already there, with check queries that return the failing rows. Here is the format check on the postal code:

```sql
SELECT COUNT(*) AS failures FROM crm WHERE postal_code IS NOT NULL AND length(postal_code) <> 5;
```
<!--output-->
```text
 failures
      199
```

the uniqueness check on the normalized email, by grouping:

```sql
SELECT lower(trim(email)) AS normalized_email, COUNT(*) AS n_rows FROM crm
WHERE email IS NOT NULL AND email <> 'test@example.com'
GROUP BY lower(trim(email)) HAVING COUNT(*) > 1 ORDER BY n_rows DESC LIMIT 3;
```
<!--output-->
```text
              normalized_email  n_rows
   zomonin.valgren@example.org       3
    yulono.wenmer@mail.example       3
tamonia.nevtier21@courier.test       3
```

and the orphan check, with an anti-join (Volume I, section 3.2.3):

```sql
SELECT COUNT(*) AS headers_without_lines FROM site s LEFT JOIN site_lines l ON l.order_ref = s.order_ref WHERE l.order_ref IS NULL;
```
<!--output-->
```text
 headers_without_lines
                    60
```

The first and third queries give the same numbers as pandas (199 and 60); the second lists the addresses that are repeated most. The two approaches complement each other: the constraint guards the door, the check query inspects the house. A well-designed database declares its constraints, but files (CSV, exports, spreadsheets) have **no** constraints at all: that is where checks in code are indispensable.

> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercise 3.9.

### 3.2.8 What to do when a check fails?

A check that fails calls for a **decision**, and the decision depends on the severity. There are four possible responses.

| Response | When | Example in the shop |
|---|---|---|
| **Block** | the error invalidates everything that follows | the register's total does not add up: we do not publish the month's revenue |
| **Quarantine** | the faulty rows are set aside, the rest goes through | the test orders are moved to a separate table |
| **Correct** | the correction is certain and reversible | normalize "Yes", "Y", "1" to "yes" |
| **Warn** | the gap is known and tolerable | a city written in capitals |

Three rules of common sense.

1. **Never correct silently.** Every automatic correction must be counted, logged, and reproducible: "2,428 consents normalized to "yes", 140 "no" kept". A file corrected without a trace is a file whose contents nobody knows any longer.
2. **Keep the original.** We do not modify the source: we produce a cleaned version alongside it, and we keep the raw one, which is the only evidence in case of a dispute.
3. **Decide on the severity before launching the checks**, not after seeing the results. A severity set after the fact always ends up playing down whatever is inconvenient.

> ✅ **Key takeaways from section 3.2.**
> - A check is a named rule that **returns the failing rows**, with a severity, and that can be rerun on each delivery.
> - Checks **between columns** are more precise than range checks on one column; **control totals** and **counts between tables** catch defects that no row check can see.
> - A row-by-row check is blind to **breaks over time**: we compare periods.
> - In SQL, we **prevent** (constraints) and we **detect** (check queries); on files, everything has to be written.
> - A check that fails calls for a decision: **block, quarantine, correct, or warn**; never correct silently.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 to 3.4, exercises 3.6 to 3.9.
