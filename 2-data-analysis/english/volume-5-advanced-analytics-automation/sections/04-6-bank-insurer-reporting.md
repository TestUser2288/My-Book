## 4.6 ➕ Going further: regulatory and management reporting for banks and insurers

> 🧭 **Optional section.**

Section 4.3 set out the principles. This one puts them into practice on two **reports** built from start to finish: a management report for the insurer and one for the bank, with their **consistency checks** and the way to **justify a gap**. They are **generic mock-ups**: no official format of any authority is reproduced, the line numbers (A01, B03…) are made up, and the thresholds (a change of 5 points, a tolerance of 0.1%) are example choices.

### 4.6.1 A report is a table of numbered lines

A report does not have the freedom of a chart. Each **line** has a **stable number**, a **label**, a **written definition** (the one in the dictionary, section 4.3.2), and a **check**. A well-made report reads from top to bottom like a small calculation: the first lines are **amounts taken from the systems**, the next ones are **lines computed** from the first, and the last ones give the **ratios**. The reader (or the supervisor) can thus **redo the arithmetic**.

```python hide
O.fig_report(d)
```
<!--output-->
```text
figure: ch04-report-mockup.png
```

![Generic mock-up of a management report for the insurer, year 2024: each line has a number, a label, and a value; lines A04 to A06 are computed from lines A01 to A03.](figures/ch04-report-mockup.png)

The stable number is essential: when a report is **changed** from one period to the next (a line added, a definition clarified), the numbering makes it possible to compare **this year's line A05 with last year's line A05**, and to keep a **change history**.

### 4.6.2 Two management reports

Here is the insurer's report for accident year 2024 and the bank's report on June 30, 2025. All the values come from the functions written **once** for the dictionary (section 4.3.2).

```python
ra, rb = O.insurer_report(d, 2024), O.bank_report(d, "2025-06-01")
print(O.show_report(ra).to_string())
print(O.show_report(rb).to_string())
```
<!--output-->
```text
                                  label            value
line                                                    
A01                      Earned premium  $8,847 thousand
A02   Estimated ultimate cost of claims  $6,409 thousand
A03                            Expenses  $2,477 thousand
A04                 Underwriting result    -$40 thousand
A05                          Loss ratio            72.4%
A06                      Combined ratio           100.4%
                             label             value
line                                                
B01             Performing balance  $76,171 thousand
B02            Nonperforming loans   $4,347 thousand
B03       Nonperforming loan ratio              5.4%
B04   Provisions (fictional rates)   $2,928 thousand
B05                 Coverage ratio             67.4%
B06      Concentration index (HHI)             0.298
B07     Number of performing loans             8,315
```

The insurer shows **\$8.85 million** of earned premium, **\$6.41 million** of estimated claims, and **\$2.48 million** of expenses, hence an underwriting result of **−\$40,000**: a combined ratio of **100.4%**, just above break-even. The bank shows a performing balance of **\$76.2 million**, **\$4.3 million** of nonperforming loans (**5.4%**), a coverage ratio of **67%** (with our fictional provision rates), and a concentration index of **0.30**. Every line can be found in sections 4.1, 4.2, and 4.3.

### 4.6.3 Consistency checks

There are four families of checks, from the simplest to the most demanding.

1. **Internal arithmetic checks**: the computed lines are indeed equal to what their definition gives. These checks are almost trivial, but they catch layout errors (a broken formula in a spreadsheet, a misplaced rounding).
2. **Completeness checks**: all the policies or all the loans of the source system are indeed represented (no loan without a record, no claim without a policy).
3. **Checks between sources** (the reconciliations of section 4.3.3): the management number and the accounting number agree, or the gap is explained.
4. **Change checks**: a line that changes by more than a threshold compared with the previous period must come with a **comment**.

```python
print(O.report_checks(ra, rb).to_string())
```
<!--output-->
```text
A04 = A01 - A02 - A03      True
A05 = A02 / A01            True
A06 = A05 + A03 / A01      True
B03 = B02 / (B01 + B02)    True
B05 = B04 / B02            True
0 < HHI <= 1               True
```

The six arithmetic checks pass. **A check that can never fail is useless**: to make sure ours work, we **inject an error** and verify that they detect it. Here, we increase the expenses by 10% without updating the computed lines.

```python
ra_wrong = ra.copy()
ra_wrong.loc["A03", "value"] *= 1.10
print(O.report_checks(ra_wrong, rb).loc[lambda s: ~s].to_string())
```
<!--output-->
```text
A04 = A01 - A02 - A03    False
A06 = A05 + A03 / A01    False
```

Two checks turn red: A04 (the underwriting result no longer equals A01 − A02 − A03) and A06 (the combined ratio no longer equals A05 plus expenses divided by premium). The report's checks work.

```python
prev, curr = O.insurer_kpis(d, 2023), O.insurer_kpis(d, 2024)
change = (curr["loss_ratio"] - prev["loss_ratio"]) * 100
print(round(change, 1), "points of loss ratio:", "comment required" if abs(change) > 5 else "ordinary change")
loans_ok = d["tracking"]["loan_id"].isin(d["loans"]["loan_id"]).all()
claims_ok = d["claims"]["policy_id"].isin(d["policies"]["policy_id"]).all()
print("completeness:", bool(loans_ok), bool(claims_ok))
```
<!--output-->
```text
7.2 points of loss ratio: comment required
completeness: True True
```

```python hide
vp_ = prev["avg_cost"], curr["avg_cost"]
pm_ = by_year["premiums"] / by_year["exposure"]
print(round(vp_[0]), round(vp_[1]), round((vp_[1] / vp_[0] - 1) * 100, 1), round((pm_[2024] / pm_[2023] - 1) * 100, 1), round(prev["loss_ratio"] * 100, 1))
assert round(vp_[0]) == 4305 and round(vp_[1]) == 4976 and round(prev["loss_ratio"] * 100, 1) == 65.3
c_, yr_ = d["claims"]["incurred"], d["claims"]["acc_year"]
cm_ = c_.clip(upper=50000).groupby(yr_).mean()
print((c_ > 50000).groupby(yr_).sum().to_dict(), round((cm_[2024] / cm_[2023] - 1) * 100, 1))
```
<!--output-->
```text
4305 4976 15.6 2.1 65.3
{2021: 4, 2022: 8, 2023: 12, 2024: 22, 2025: 24} 2.9
```

The ultimate loss ratio goes from 65.3% (2023) to 72.4% (2024), or **+7.2 points**: above the 5-point threshold, **a comment is required**. The completeness checks pass: each loan in the tracking file has its record, each claim has its policy.

> 🧭 **In practice: where to put the checks.** Write them **in the code that produces the report**, not in a spreadsheet on the side. Each run **fails** (or at the very least **warns**) if a blocking check fails, and the result of all the checks goes into the log (section 4.3.4). It is the same approach as a program's automated tests.

### 4.6.4 Justifying a gap or a change

A change check or a reconciliation that fails calls for a **written justification**. It always follows the same four-part plan: **the fact** (what changed, by how much), **the established cause** (what we have verified), **the likely cause** (what we suppose, stated as such), **the follow-up** (what has been decided). For the change in the loss ratio above:

> **A05, 2024 loss ratio: +7.2 points (65.3% → 72.4%).** *Fact*: the estimated average cost of a claim goes from \$4,305 to \$4,976 (+15.6%), while the frequency stays stable (7.2% → 7.0%) and the average premium increases by only 2%. *Established cause*: the rise comes from the average cost, not from the frequency (the annual table of section 4.1.1 shows it). *Likely cause*: mostly large claims (22 files above \$50,000, against 12 in 2023; capped at \$50,000, the average cost rises by only 3%), and cost inflation above the yearly rate increase; to be confirmed with the claims department, because we have not broken the change down by type of claim. *Follow-up*: a breakdown by type and by segment, then a review of the rates at the next committee.

The text **does not claim to know the cause** when it does not: it separates what has been verified from what is supposed (this is the rule of section 4.2.6: a drift is **reported**, its causes are **suggested**). The materiality threshold ("from what size do we justify a gap?") is set in advance.

### 4.6.5 What regulatory reporting adds

A report meant for a supervisor takes up everything above and **adds constraints** that we do not simulate.

- **An imposed template**: lines, definitions, and groupings set by the applicable text; the analyst **no longer chooses** the definitions, but **applies** them and documents their interpretation when the text leaves room for doubt.
- **A firm deadline and a calendar**: the report must go out on a given date, which means planning the production, the checks, and the approval backward from it.
- **An audit trail**: it must be possible to **redo the calculation** several years later (data, code, and parameters kept), and to show who approved what.
- **An attestation**: a manager signs the report and vouches for its accuracy, hence the emphasis on checks and on the four-eyes review.
- **A correction procedure**: an error discovered after submission is corrected according to a set procedure, with supporting evidence.

> ⚠️ **An honest reminder.** This chapter does not prepare you to fill in a real regulatory report: the applicable texts (their definitions, their thresholds, their formats) depend on your country, your business, and the version in force; they do not appear here, and you will have to get them from the compliance function. What you take away is the **discipline**: written definitions, checks that can really fail, reconciliation, approval, a log.

> ✅ **Key takeaways.** (1) A report is a table of **numbered lines** that reads like a small calculation; (2) four families of checks: **arithmetic**, **completeness**, **between sources**, **change**; (3) **test your checks** by injecting an error; (4) **justify** a gap by separating the fact, the established cause, the likely cause, and the follow-up; (5) regulatory reporting adds an **imposed template, a deadline, an audit trail, an attestation, a correction procedure**, which we do not simulate.

> 📒 **Practice.** Workbook, chapter 4: exercise 4.12 (writing checks and justifying a gap).
