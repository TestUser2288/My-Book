## 3.4 ➕ Going further: reconciliation rules, tolerance thresholds, exception reports

> 🧭 **Supplementary section.** It does not change the method of 3.3; it puts it on a **production footing**. When a reconciliation is done once, an analysis notebook is enough. When it is repeated every month, you need written rules, thresholds decided in advance, and an exception report that other people can work through without you. The rest of the volume does not depend on it.

### 3.4.1 Writing a reconciliation rule

A reconciliation rule is a **contract** between two sources. It is described in eight fields.

| Field | Question | Example (register against database) |
|---|---|---|
| **Identifier** | what do we call it? | R3 |
| **Measure** | what are we comparing? | revenue with tax, after discounts |
| **Source A, source B** | which one is the reference? | A: register files; B: database (reference) |
| **Scope** | which rows? | Shop channel, year 2025 |
| **Key** | how do we match? | ticket + item + quantity + price + rank |
| **Tolerance** | what gap do we accept? | \$1 on the total, \$0.01 per line |
| **Severity** | what happens if there is a gap? | error: we do not publish the month's revenue |
| **Owner** | who deals with the gap? | register team |

Writing these eight fields before running the rule forces you to settle questions that would otherwise be decided by feel ("the website and the register are close, that will do"). Two rules in the same table do not contradict each other, because each has its own scope and its own reference.

### 3.4.2 Tolerance thresholds

A gap of zero is rare as soon as the sources do not round in the same way; so you must decide **from what gap on you start to worry**. There are three ways to set a threshold.

- **Absolute**: a gap of more than \$1 on the total, of more than one cent on a line. Suited to amounts in dollars and to totals whose order of magnitude is known.
- **Relative**: a gap of more than 0.5% of the reference total. Suited to cases where the order of magnitude varies (a month of December weighs twice as much as a month of February).
- **Combined**: we accept the gap if it is below the **larger** of the two thresholds (one dollar **or** 0.01%), which prevents a relative threshold from becoming ridiculously small for a very small total.

We also distinguish the tolerance **per line** (each amount agrees to the cent) from the tolerance **on the total** (the sum agrees). The two do not say the same thing: a total can agree because errors of opposite signs **cancel each other out**. The golden rule is to check both, and to look also at the sum of the gaps **in absolute value**: if it is much larger than the algebraic sum, errors are canceling out and deserve a look.

```python
def within_tolerance(a, b, abs_tol=0.01, rel_tol=0.0):
    """true if |a − b| does not exceed the larger of the two tolerances"""
    return abs(a - b) <= max(abs_tol, rel_tol * abs(b))

read_t, ref_t = register["amount"].sum(), db_shop["amount"].sum()
print("raw sum:", within_tolerance(read_t, ref_t, abs_tol=1.0), "| within 0.5%:", within_tolerance(read_t, ref_t, abs_tol=1.0, rel_tol=0.005))
```
<!--output-->
```text
raw sum: False | within 0.5%: False
```

```python hide
num("tol_gap_pct", round(100 * float(abs(read_t - ref_t) / ref_t), 2))
alg = float(diff.sum()); absu = float(np.abs(diff).sum())
num("rounding_alg", round(alg, 3)); num("rounding_abs", round(absu, 2))
```
<!--output-->
```text
NUM tol_gap_pct 2.33
NUM rounding_alg 0.078
NUM rounding_abs 3.09
```

The register's raw sum passes **neither** threshold: the gap is 2.33% of the total, more than four times the 0.5% tolerance. Let us return to the website example (3.3.3): the rounding gaps between the header total and the sum of the lines come to \$0.078 as an algebraic sum and \$3.09 in absolute value. This difference between the two sums (the algebraic sum is much smaller than the sum of the absolute values) says that the errors have opposite signs and cancel out, as rounding errors do: this is the behavior of **noise**, not of a bias. If the two sums had been equal, all the gaps would have had the same sign, and we would have had to look for a **systematic** cause (a rounding rule that differs from one source to the other, for example).

> ⚠️ **Pitfall: a tolerance that swallows a bias.** A wide threshold makes reconciliation easy and useless. Set the thresholds **before** seeing the gaps, **justify them** (for example: half a cent of rounding per line, multiplied by the square root of the number of lines), and keep an eye on the **trend**: a gap of 0.3% every month, always in the same direction, is a bias even if it is below the threshold.

### 3.4.3 Applying the rules: before and after cleaning

Let us put the rules to work on the website and the register. Each rule is evaluated **before** and then **after** the corrections of 3.3, which gives a reconciliation dashboard (A is the source, B the reference):

```python
rules = [("R1", "Website revenue (all orders)", t_export.sum(), db_revenue, 1.0, 0.0, clean["usd"].sum()),
         ("R2", "Website orders", len(site), len(db_site), 0, 0.0, len(clean)),
         ("R3", "Register revenue", read_t, ref_t, 1.0, 0.0, tab_r["running_total"].iloc[-1]),
         ("R4", "Register lines", len(register), len(db_shop), 0, 0.0, int((r["_merge"] == "both").sum())),
         ("R6", "Website rounding (algebraic sum)", float(diff.sum()), 0.0, 1.0, 0.0, float(diff.sum()))]
res = pd.DataFrame([{"rule": i, "label": n, "A": round(a, 2), "B": round(b, 2), "before": "OK" if within_tolerance(a, b, at, rt) else "GAP",
                     "after": "OK" if within_tolerance(ap, b, at, rt) else "GAP"} for i, n, a, b, at, rt, ap in rules])
print(res.to_string(index=False))
```
<!--output-->
```text
rule                            label           A         B before after
  R1     Website revenue (all orders) 25012599.35 617715.45    GAP    OK
  R2                   Website orders     6259.00   6078.00    GAP    OK
  R3                 Register revenue   547896.42 560973.91    GAP    OK
  R4                   Register lines    12678.00  12611.00    GAP    OK
  R6 Website rounding (algebraic sum)        0.08      0.00     OK    OK
```

```python hide
num("n_rules_ok_before", int((res["before"] == "OK").sum())); num("n_rules_ok_after", int((res["after"] == "OK").sum())); num("n_rules_recon", len(res))
```
<!--output-->
```text
NUM n_rules_ok_before 1
NUM n_rules_ok_after 5
NUM n_rules_recon 5
```

Before cleaning, 1 rule out of 5 is met (rounding, where there is nothing to clean); afterward, all 5 are. This is the expected result: the cleaning of 3.3 **resolved** the gaps in counts and totals. Rule R5, on the catalog (match rate), is not in this table because it compares no two totals: it measures a **rate** (78 codes out of 118 here, or 66%) that simple normalization is not enough to bring up to the threshold, and it stays open until fuzzy matching (section 2.5).

For the tolerance per line, we check that each amount read in the register agrees, to the cent, with the database:

```python
both = r[r["_merge"] == "both"].dropna(subset=["amount"])
line_gap = (both["amount"] - both["amount_db"]).abs()
print("lines compared:", len(both), "| off by more than one cent:", int((line_gap > 0.01).sum()), "| largest gap:", round(float(line_gap.max()), 4))
```
<!--output-->
```text
lines compared: 12213 | off by more than one cent: 0 | largest gap: 0.0
```

```python hide
num("n_lines_comp", len(both)); num("n_lines_out_tol", int((line_gap > 0.01).sum()))
```
<!--output-->
```text
NUM n_lines_comp 12213
NUM n_lines_out_tol 0
```

Of the 12,213 lines compared, not one falls outside the one-cent tolerance (0): when the register has an amount, it is **right**; it was the **missing** amounts that were the problem.

### 3.4.4 The exception report

A reconciliation in production yields two deliverables: the **dashboard** of the rules (above) and the **list of exceptions**, that is, the rows or batches of rows that break a rule and require an action. An exception includes at least:

- **where**: the source and the reference (file and ticket, order number, supplier code);
- **what**: the nature of the gap (copy, empty amount, test, unrecognized description);
- **how much**: the amount at stake, when there is one;
- **why**: the probable cause;
- **who**: the owner, the person who can correct it **at the source**;
- **where it stands**: the status (to do, in progress, corrected at the source, accepted).

We gather the exceptions from our three pairs into a common table. To keep it narrow, we leave out the probable cause, which is the same for all the exceptions of one nature:

```python
def exceptions(source, nature, ref, amount, owner):
    return pd.DataFrame({"source": source, "nature": nature, "reference": ref, "amount": amount, "owner": owner, "status": "to do"})

exc_report = pd.concat([
    exceptions("Register", "scan copy", copies["file"] + " / " + copies["ticket"], copies["amount"], "register team"),
    exceptions("Register", "empty amount", empty["file"] + " / " + empty["ticket"], empty["amount_db"], "register team"),
    exceptions("Website", "export duplicate", site.loc[copy, "order_ref"], t_usd[copy], "web team"),
    exceptions("Website", "test order", site.loc[test, "order_ref"], t_usd[test], "web team"),
    exceptions("Catalog", "unrecognized description", rest["supplier_code"], np.nan, "purchasing")], ignore_index=True)
print(exc_report.sort_values("amount", ascending=False).head(5).to_string(index=False))
```
<!--output-->
```text
  source           nature                     reference  amount         owner status
Register        scan copy register_2025-04.csv / T26399  485.76 register team  to do
Register     empty amount register_2025-05.csv / T27879  364.32 register team  to do
 Website export duplicate                    WEB-025612  287.60      web team  to do
 Website export duplicate                    WEB-028792  279.38      web team  to do
 Website export duplicate                    WEB-031582  274.31      web team  to do
```

```python hide
num("n_exceptions", len(exc_report)); num("n_exc_amount", int(exc_report["amount"].notna().sum()))
by_nature = exc_report.groupby(["source", "nature"]).agg(rows=("reference", "count"), amount=("amount", lambda s: s.sum(min_count=1))).reset_index()
```
<!--output-->
```text
NUM n_exceptions 686
NUM n_exc_amount 645
```

The report has 686 exceptions, 645 of which have an amount. Each one is **actionable**: an owner and a reference are enough for someone other than you to deal with it. (The 2 ambiguous catalog codes of 3.3.5 would have to be added as well.) Note what the report does **not** contain: the website's amounts in cents. That is not a row-by-row exception but a **batch defect** (2,518 rows at once), which is dealt with in one go, at the source, by a single decision ("export in dollars"). A good report separates **systemic defects**, which are corrected upstream, from **individual exceptions**, which are dealt with one by one.

### 3.4.5 Sorting: where is the money?

When there are many exceptions, we do not deal with them in order of arrival but in order of **weight**. An exception has two weights: its **amount** and its **count**. We summarize them by nature:

```python
print(by_nature.sort_values("amount", ascending=False).round(2).to_string(index=False))
```
<!--output-->
```text
  source                   nature  rows   amount
Register             empty amount   398 16203.78
 Website         export duplicate   121 12051.53
Register                scan copy    67  3126.29
 Website               test order    60    36.24
 Catalog unrecognized description    40      NaN
```

```python hide
tot_m = by_nature["amount"].sum()
num("share_empty", round(100 * float(by_nature.loc[by_nature["nature"] == "empty amount", "amount"].iloc[0] / tot_m), 0)); num("share_copy_site", round(100 * float(by_nature.loc[by_nature["nature"] == "export duplicate", "amount"].iloc[0] / tot_m), 0))
num("n_cat_exc", int(by_nature.loc[by_nature["source"] == "Catalog", "rows"].iloc[0]))
d = by_nature[by_nature["amount"] > 0].sort_values("amount")
fig, ax = plt.subplots(figsize=(6.4, 2.8))
ax.barh(d["source"] + ": " + d["nature"], d["amount"], color=BLUE, height=0.6)
for i, (v, n) in enumerate(zip(d["amount"], d["rows"])):
    ax.text(v + 150, i, f"${v:,.0f} ({n} rows)", va="center", fontsize=8)
ax.set_xlim(0, d["amount"].max() * 1.45); ax.set_xlabel("Amount at stake ($)")
ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
fig.savefig("figures/ch03-exceptions.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM share_empty 52.0
NUM share_copy_site 38.0
NUM n_cat_exc 40
```

![Reconciliation exceptions by nature: amount at stake and number of rows. The catalog's exceptions have no amount and do not appear.](figures/ch03-exceptions.png)

The empty amounts account for 52% of the amount of the exceptions that have one, and the website's export duplicates for 38%: two natures weigh almost everything, and dealing with these two settles most of the financial stakes. The 40 catalog descriptions without a match have **no** amount, but they block another use (tracking purchase costs): the criterion for priority does not come down to dollars.

> 💡 **Intuition.** This is the Pareto principle again: one or two natures of exception carry the largest share of the stakes. Look for them first, but do not forget that an exception that costs little **today** can be the early sign of a wider defect (the test orders, harmless in dollars, showed up as orphans in 3.2.4).

### 3.4.6 Resolving and tracking

An exception is not resolved when you **exclude** it from the analysis, but when its **cause** has been dealt with. A simple life cycle is enough:

| Status | Meaning | Who decides |
|---|---|---|
| **To do** | detected, nobody has dealt with it yet | the analyst |
| **In progress** | an owner has taken on the case | the owner of the exception |
| **Corrected at the source** | the data are corrected where they are produced | the owner of the exception |
| **Accepted** | the gap is known and tolerable, with a written justification | the shop's owner, with the analyst |

Three habits make the tracking last.

1. **Go back to the root cause.** Correcting 121 export duplicates is pointless if the export produces 121 new ones the following month. For each nature, ask: *what has to change at the source so that this exception does not come back?* (a unique key in the export, a check for breaks in the unit, a form that enforces the date format).
2. **Measure the stock and the age of the exceptions.** The number of open exceptions and how old they are indicate the health of the process: a growing stock is a symptom.
3. **Rerun on each delivery.** The rules run on each new export, and the results are archived: you can see whether a gap comes back, and you can prove, three months later, that it was known.

> ✅ **Key takeaways from section 3.4.**
> - A reconciliation rule is written in **eight fields** (identifier, measure, sources, scope, key, tolerance, severity, owner) **before** it is run.
> - A tolerance is set **in advance**: absolute, relative, or combined, per line **and** on the total; comparing the sum of the gaps with the sum of their absolute values distinguishes noise from a bias.
> - An exception report gives, for each exception, **where, what, how much, why, who, where it stands**; we separate **batch defects**, dealt with at the source, from individual exceptions.
> - We sort by weight (amount and count) and go back to the **root cause** so that the exception does not come back.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercise 3.12.
