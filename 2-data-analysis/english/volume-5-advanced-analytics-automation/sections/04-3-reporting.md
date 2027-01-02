## 4.3 Management and regulatory reporting

An analyst in a bank or an insurance company spends a large part of their time producing **reports** (or returns): tables of indicators, sent every month or every quarter to management, sometimes to the supervisor. What they have in common with everything you have seen in this book is that each number is read by someone who **decides**. What sets them apart is that a mistake is **costly**: a wrong decision, a penalty, a loss of trust. This section describes what distinguishes the two main families of reports, then the four habits that make them reliable: a **single definition**, a **reconciliation** with accounting, a **four-eyes review**, a **log**.

### 4.3.1 Two families of reports

**Management reporting** is for steering the business: it is read by management, the credit committee, the underwriting teams. Its form and its indicators are **chosen by the company**. **Regulatory reporting** is required by a **supervisory authority** (the "supervisor"): its form, its definitions, and its deadlines are **imposed from outside**.

| | Management reporting | Regulatory reporting |
|----------------------|------------------------------|------------------------------------|
| **Who reads it** | management, committees, team leaders | the supervisor, sometimes the public |
| **Who sets the definitions** | the company | an external rule, to be applied to the letter |
| **Frequency** | suited to steering (weekly, monthly) | imposed (quarterly, annual…) |
| **Form** | free, readable | imposed templates, numbered lines |
| **Deadline** | "as soon as possible" | firm deadline |
| **Tolerance for errors** | an error is corrected in the next issue | an error can lead to an official correction, or even a penalty |
| **Evidence to keep** | useful | **mandatory**: calculation, version, approval, source data |

Internationally, a few large **families of rules** come up in these reports. For banks, rules on **capital** and **liquidity** (the Basel family); for the measurement of **expected credit losses** and the classification of loans by level of risk, the accounting standard IFRS 9; for **insurance contracts**, the standard IFRS 17; for **insurers' capital**, "Solvency"-type regimes. We mention them **as examples**. No calculation in this chapter is a regulatory calculation: definitions, thresholds, and formats vary from one country to another and change over time, and it is up to your company's **compliance function** to give them to you. Your role as an analyst is to **produce numbers that stand up to verification**.

> 🧭 **In practice: the two families are more alike than people think.** A good management report has the same discipline as a regulatory report (written definitions, checks, a log); it is simply less constrained. Bringing the habits of the second to the first is good protection: today's management numbers often become tomorrow's supervisory numbers.

### 4.3.2 One indicator, one definition, one calculation, one owner

Two people who compute "the nonperforming balance" can find two numbers (from 90 days past due, or from 91? the balance on the date of the default, or the principal still owed on the date of the report? with or without interest?). To avoid this, we keep an **indicator dictionary**. Each row answers five questions: *what definition* (written, unambiguous), *what source*, *who owns it*, *what check* validates it, *what reference date*.

| Indicator | Written definition | Source | Owner | Check |
|---------------|--------------------------|----------------|---------------|------------------------|
| Earned premium | annual premium × exposure of the period | policy management system | technical department | reconciliation with accounting |
| Frequency | number of claims of the accident year ÷ exposure | policy and claims management | technical department | nonzero exposure; count consistent with the previous month |
| Ultimate loss ratio | estimated ultimate cost ÷ earned premium | triangle and case files | actuarial team | gap between methods explained |
| Combined ratio | ultimate loss ratio + (expenses ÷ earned premium) | cost accounting | finance department | recomputed by another person |
| Performing balance | principal owed on loans less than 90 days past due on the report date | loan system | credit department | sum of the buckets = total |
| Nonperforming loans | balance of the loans in default (90 days or more) | loan system | risk department | reconciliation with accounting |
| Coverage ratio | provisions ÷ nonperforming loans | accounting | risk department | provisions = sum by bucket |
| Concentration (HHI) | sum of the squared shares of the balance by sector | loan system | risk department | shares add up to 1 |

> 💡 **Intuition.** This dictionary is to a report what the **data dictionary** is to a database (Volume II, section 4.2): without it, each reader makes their own reading, and two numbers diverge without anyone knowing which one to believe. It is also the rule "one number, one calculation" (Volume III, section 6.3.6) applied to the organization.

Here is the "pack" of numbers that the dictionary lets us produce, for the insurer (accident year 2024) and for the bank (June 30, 2025). The functions that compute them are **written once** and called by all the reports.

```python
ka, kb = O.insurer_kpis(d, 2024), O.bank_kpis(d, "2025-06-01")
print("insurer:", {k: round(float(ka[k]), 3) for k in ("frequency", "loss_ratio", "combined")})
print("bank   :", {"npl_$M": round(float(kb["npl"]) / 1e6, 2),
                   "npl_ratio": round(float(kb["npl_ratio"]), 3),
                   "coverage": round(float(kb["coverage"]), 3)})
```
<!--output-->
```text
insurer: {'frequency': 0.07, 'loss_ratio': 0.724, 'combined': 1.004}
bank   : {'npl_$M': 4.35, 'npl_ratio': 0.054, 'coverage': 0.674}
```

### 4.3.3 Reconciliation with accounting

**Reconciliation** (Volume II, chapter 3) is the most important check: we compare a management number with **another number that is supposed to represent the same thing**, taken from another system, in this case accounting. If the two do not agree, **one of them is wrong**, or else the difference is **explained** (a different booking date, for example).

In our example, the insurer's fictional accounting gives the booked premium of each year (`ch04-premium-ledger.csv`). We compare it with the earned premium of the management system and set a **tolerance**: a relative gap of 0.1% is accepted without explanation.

```python
ledger = pd.read_csv(os.path.join(D, "ch04-premium-ledger.csv"))
rec = O.reconcile(d, ledger, tolerance=0.001)
print(rec.assign(rel_gap=(rec["rel_gap"] * 100).round(2)).to_string())
```
<!--output-->
```text
      management      ledger      gap  rel_gap           verdict
year                                                            
2021   2470714.0   2470714.0      0.0     0.00  within tolerance
2022   5226472.0   5226472.0      0.0     0.00  within tolerance
2023   7178339.0   7178339.0      0.0     0.00  within tolerance
2024   8846669.0   8767049.0  79620.0     0.91        to explain
2025  10517276.0  10517276.0      0.0     0.00  within tolerance
```

Four years agree to the dollar. In **2024**, the management system gives \$8,846,669 and accounting \$8,767,049, a **gap of \$79,620** (0.91%), nine times the tolerance: it must be **explained** before publishing. The file of accounting adjustments contains six rows, all dated January 2025 (premium adjustments, late endorsements, one late cancellation): management recorded them in the 2024 year, but accounting recorded them in January 2025, on a separate line reserved for prior years (which is why the 2025 total above, which does not include them, still agrees).

```python
adj = pd.read_csv(os.path.join(D, "ch04-adjustments.csv"))
explained = adj["amount"].sum() == rec.loc[2024, "gap"]
print(adj["amount"].sum(), "=", rec.loc[2024, "gap"], "->",
      "gap fully explained" if explained else "residual gap")
```
<!--output-->
```text
79620.0 = 79620.0 -> gap fully explained
```

The six adjustments explain **the whole** gap. An honest report says so in one line ("gap of \$79,620 between management and accounting, explained by six adjustments booked in January 2025") and keeps the list. An **unexplained** gap, even a small one, must block publication: investigate it first.

Reconciliation does not only catch timing differences: it also catches **your own calculation errors**. One of the most frequent is **row multiplication** after a join. If we join premiums (one row per policy and per year) to claims (one row per claim) to compute a ratio, a policy that has had two claims sees its premium **counted twice**.

```python
x = d["ex"].merge(d["claims"][["policy_id", "acc_year"]], how="left",
                  left_on=["policy_id", "year"], right_on=["policy_id", "acc_year"])
print("rows before:", len(d["ex"]), "| after:", len(x))
before, after = d["ex"]["earned_premium"].sum() / 1e6, x["earned_premium"].sum() / 1e6
print(f"premium before: ${before:.2f} million | after: ${after:.2f} million")
```
<!--output-->
```text
rows before: 84875 | after: 85216
premium before: $34.24 million | after: $34.56 million
```

The number of rows goes from 84,875 to 85,216 and total premium from \$34.24 million to \$34.56 million (+0.9%, nine times the tolerance). No error message appears, no chart looks suspicious; only the **reconciliation with accounting** (or a simple check "number of rows before = number of rows after") reveals the problem. The right way is to **summarize the claims first** at the policy-year level (one row per policy and per year), then join.

> ⚠️ **Pitfall: a silent join.** A join between a table of unique keys and a table in which the key is repeated **multiplies** the rows of the first. The numbers look plausible (a little too large). The checks to make every time: **compare the row counts and the totals before and after** each join, and **reconcile** the final total with an independent source.

### 4.3.4 Four-eyes review, versions, and log

Even with automatic checks, a second person reviews the work. This is the **four-eyes** rule: whoever produces a report is not the one who approves it. The reviewer does not redo everything; they check four things: the **definitions** (they are indeed those of the dictionary), the **checks** (they have run and passed), the **changes** (those above a threshold come with a comment), and the **consistency with the previous report**. Their approval is **recorded**, with the date.

```python hide
O.fig_flow()
```
<!--output-->
```text
figure: ch04-reporting-flow.png
```

![The chain behind a reliable report: extraction and input checks, versioned calculations, reconciliation and four-eyes review, publication; the run log keeps track of each step.](figures/ch04-reporting-flow.png)

The **run log** keeps what is needed to **redo and prove** a number: the **version of the code** that computed it, the **cutoff date of the data** ("as of December 31, 2025"), the **result of each check**, the **name of the reviewer**. A simple test: redoing the calculation from the same data and the same code must give **exactly the same numbers**. This can be proven with a **fingerprint** (a hash) of all the published numbers.

```python
import hashlib, json
pack = {"insurer": {k: round(float(v), 4) for k, v in ka.items()},
        "bank": {k: round(float(v), 4) for k, v in kb.items()}}
print(hashlib.sha256(json.dumps(pack, sort_keys=True).encode()).hexdigest()[:16])
```
<!--output-->
```text
907ca23f353ff3f4
```

This fingerprint (sixteen characters of a cryptographic digest) changes **as soon as a single number changes**. It does not say that the number is right; it says that **we find exactly the same one again**. When the next month's report is computed, we keep the fingerprint of the previous one: if it is disputed, we redo the calculation and compare.

### 4.3.5 Calendar, corrections, and tolerance

Three practical rules complete the system.

- **One cutoff date per report.** Every number is "as of…". Data that arrive after the cutoff go into the next report: we **do not slip them silently** into a report that has already been approved.
- **One version per report.** When an error is discovered after publication, we **publish a corrected version** ("v2") with the list of what changed and why, rather than editing the existing file. Readers must be able to know **which number was seen when**.
- **A tolerance set in advance.** Saying "a 0.1% reconciliation gap needs no explanation" before computing keeps you from rationalizing afterward. The tolerance depends on what is at stake: at the bank, a tolerance on a regulatory report will be much tighter than on a team dashboard.

> ✅ **Key takeaways.** (1) **Management reporting** is chosen by the company, **regulatory reporting** is imposed: the discipline is the same, the tolerance for error is not; (2) each indicator has a **written definition, a source, an owner, a check** (the dictionary); (3) management numbers are **reconciled** with accounting, with a tolerance set in advance, and an unexplained gap blocks publication; (4) a **second person** approves, a **log** is kept (version, cutoff date, checks, reviewer) along with a **fingerprint** to prove that the same numbers are found again; (5) the most frequent errors are **silent joins**: compare the row counts and the totals before and after.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (reconciliation and join), exercises 4.7 and 4.8.
