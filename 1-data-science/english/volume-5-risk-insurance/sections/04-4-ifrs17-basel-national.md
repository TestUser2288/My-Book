## 4.4 ➕ Going further: IFRS 17, finalized Basel III, and the national landscape

> 🧭 **Optional section.** It extends sections 4.1 and 4.2 with three pieces of the landscape: how an insurance contract **enters the accounts** (IFRS 17, with its counterpart IFRS 9 for banks), the **capital floor** that bounds internal models (the finalization of Basel III, sometimes called "Basel IV"), and how to **find your way in a national framework** when nobody hands you the text. As everywhere in this chapter: orders of magnitude and logic, **to be checked in the texts in force**.

### 4.4.1 IFRS 17 on one page

For years, the international accounting standard on insurance contracts (IFRS 4) let each country keep its own practices: two insurers with identical contracts could publish results that could not be compared. **IFRS 17**, applied since 2023 in the countries that follow these standards, sets a single model. Its idea is simple to state:

> 💡 **The idea of IFRS 17.** An insurer does not earn its margin **on the day it sells** the contract, but **over the time during which it provides the coverage**. At the outset, we measure what the group of contracts should cost (discounted future cash flows, plus an adjustment for non-financial risk); if the premiums exceed this cost, the difference is not an immediate profit: it is stored in a **contractual service margin** (CSM), which is **released to profit as the service is provided**. If the cost exceeds the premiums, the contract is **onerous** and **the loss is recognized immediately**.

The ingredients, in order:

- The **fulfillment cash flows**: the present value of expected future cash flows (premiums, claims, expenses; this is the best estimate of section 4.2) plus a **risk adjustment**, which pays for non-financial uncertainty (it is not computed like the risk margin of section 4.2; each insurer chooses its method and must disclose the confidence level it implies).
- The **CSM**: premium received minus fulfillment cash flows at inception. It cannot be negative.
- The **release** of the CSM by **coverage units**: a share equal to the coverage provided over the period divided by the total coverage remaining.
- A **general model** (building blocks), a **simplified premium allocation approach** (allowed in particular for coverage of one year or less), and a **variable fee approach** for contracts with direct participation.
- A **presentation** of the income statement in two tiers: an **insurance service result** (insurance revenue minus service expenses) and a **financial result**.

**Worked by hand.** A group of contracts with three years of coverage collects 100 of premiums at the start. Expected claims have a present value of 70, and the risk adjustment is 8 (to keep the calculation readable, we take a zero discount rate, which the standard obviously does not allow). The fulfillment cash flows are therefore $70+8=78$ and the initial CSM is $100-78=22$. If coverage is constant, the CSM is released in thirds: $22/3\approx7.33$ per year. Each year, the **insurance revenue** is the sum of three items: the expected claims released ($70/3\approx23.33$), the risk adjustment released ($8/3\approx2.67$), and the CSM released ($7.33$), that is $33.33$: exactly one third of the premium, as in traditional accounting. If the year's claims are as expected (23.33), the service result is $33.33-23.33=10$ every year.

What changes is the treatment of **bad news**. Suppose that the claims of the first year are 28 instead of 23.33 (an experience variance of 4.67, which hits the result **immediately**), and that at the end of the year the present value of **future** claims is revised by 6. This second variance concerns **future** service: it **adjusts the CSM** (which goes from 14.67 to 8.67) instead of going through profit or loss, and will be released over the two remaining years. The table computed below traces it.

```python hide-code
premium, claims_pv, ra, years = 100.0, 70.0, 8.0, 3
csm0 = premium - (claims_pv + ra)
rows = []
total_rel = 0.0
csm = csm0
for a in range(1, years + 1):
    left = years - a + 1
    adjust = -6.0 if a == 2 else 0.0                 # at the end of year 1: future claims revised by +6
    csm = csm + adjust
    release = csm / left
    rows.append({"year": a, "opening CSM (after adjustment)": round(csm, 2), "CSM release": round(release, 2)})
    total_rel += release
    csm = csm - release
tab = pd.DataFrame(rows)
print("initial CSM:", csm0, "| release without surprises:", round(csm0 / years, 2), "per year")
print("insurance revenue per year (expected claims + adjustment + CSM):", round(claims_pv / 3 + ra / 3 + csm0 / 3, 2))
print(tab.to_string(index=False))
print("total CSM released:", round(total_rel, 2), "= 22 - 6")
shortfall = (95.0 + ra) - premium
print("onerous variant (expected claims 95): immediate loss of", shortfall, "; CSM = 0")
```
<!--output-->
```text
initial CSM: 22.0 | release without surprises: 7.33 per year
insurance revenue per year (expected claims + adjustment + CSM): 33.33
 year  opening CSM (after adjustment)  CSM release
    1                           22.00         7.33
    2                            8.67         4.33
    3                            4.33         4.33
total CSM released: 16.0 = 22 - 6
onerous variant (expected claims 95): immediate loss of 3.0 ; CSM = 0
```

Year 1 takes the surprise of 4.67 straight to the result (revenue stays at 33.33 but claims expenses are 28), while the revision of 6 reduces the CSM and **spreads** its effect over years 2 and 3: the release is now only 4.33 per year instead of 7.33. Results are thus **smoothed** for future variances, but **never for past ones**. As for the onerous contract (expected claims of 95, hence fulfillment cash flows of 103 for a premium of 100), it produces a **loss of 3 on day one**, with no CSM.

> ⚠️ **Pitfall: the CSM is not a prudential reserve.** It is not there to absorb past bad news. It represents a **future**, unearned profit, and it shrinks or is used up when assumptions about the future change. A CSM that melts away is not an accounting incident: it is the signal that the pricing assumptions (chapter 2) were too optimistic.

For the modeler, IFRS 17 moves the work of projection to **groups of contracts** (by portfolio, by expected profitability, by year of issue), requires documented **discounted cash flows** and **risk adjustments**, and brings the actuarial and accounting teams closer together: the assumptions that section 2.2 uses for pricing, section 2.5 for reserving, and section 4.2 for the economic balance sheet **must now be consistent**.

### 4.4.2 IFRS 9 and how it relates to capital

**IFRS 9**, the standard that governs financial instruments (and therefore loans), requires provisions for **expected credit losses** (section 1.5): twelve months of losses for healthy loans, **lifetime losses** for those whose risk has deteriorated sharply. This "accounting expected loss" has a cousin, the **regulatory expected loss** of the IRB formula (PD × LGD × EAD). The two look alike but differ in their conventions: the first is **forward-looking and adjusted to current conditions** (*point in time*), the second is computed with **through-the-cycle** parameters, and the regulatory LGD is that of a downturn. The prudential framework **compares** the two: if accounting provisions are **lower** than the regulatory expected loss, the difference is deducted from capital; if they are higher, the excess can, within a certain limit, be added to it. Remember one rule of prudence: **do not mix the two expected losses in the same report** without saying which one you are using.

### 4.4.3 Finalized Basel III and the capital floor

After the financial crisis of 2007-2008, the framework was strengthened in stages (quality and quantity of capital, buffers, leverage ratio, liquidity ratios: section 4.1) and then **finalized** by a set of reforms sometimes nicknamed "Basel IV" in the press, whose main elements are, to our knowledge:

- a **revised standardized approach**, more risk-sensitive (weights that depend on credit quality and on the nature of the security);
- **restrictions on internal models**: some exposure classes can no longer be treated under IRB, and **floors** apply to certain parameters;
- the **removal of the 1.06 scaling factor** that Basel II applied to risk-weighted assets computed under IRB;
- an **output floor**: a bank's risk-weighted assets cannot fall below **72.5%** of what they would be under the standardized approach;
- revisions to market risk, counterparty credit risk, and operational risk, whose timetable **varies across jurisdictions**.

The floor is the easiest to illustrate. It applies to all of the bank's risk-weighted assets; to show how it works, imagine a bank specializing in the **very good borrowers** of our portfolio (those whose PD is below 2%).

```python hide-code
good = pf[pf["pd"] < 0.02]
rwa_good = good["rwa"].sum()
rwa_std_good = 0.75 * good["ead"].sum()
floor = 0.725 * rwa_std_good
print("loans with PD < 2%:", len(good), "| exposure ($ million):", round(good["ead"].sum() / 1e6, 2))
print("IRB RWA ($ million)          :", round(rwa_good / 1e6, 2), "(average weight", round(100 * rwa_good / good["ead"].sum(), 1), "%)")
print("standardized RWA ($ million) :", round(rwa_std_good / 1e6, 2))
print("72.5% floor ($ million)      :", round(floor / 1e6, 2))
print("RWA retained ($ million)     :", round(max(rwa_good, floor) / 1e6, 2), "| increase due to the floor:", round(100 * (max(rwa_good, floor) / rwa_good - 1), 1), "%")
print("whole portfolio: IRB", round(pf["rwa"].sum() / 1e6, 1), "| floor", round(0.725 * 0.75 * EAD / 1e6, 1), "-> floor not binding")
```
<!--output-->
```text
loans with PD < 2%: 5383 | exposure ($ million): 30.98
IRB RWA ($ million)          : 14.82 (average weight 47.8 %)
standardized RWA ($ million) : 23.23
72.5% floor ($ million)      : 16.84
RWA retained ($ million)     : 16.84 | increase due to the floor: 13.7 %
whole portfolio: IRB 93.0 | floor 73.7 -> floor not binding
```

For these 5,383 very good loans, the internal model gives an average weight of 47.8%, against 75% in the standardized approach; the 72.5% floor brings it up to $0.725\times 75\% = 54.4\%$. Risk-weighted assets go from \$14.8M to \$16.8M: the floor **raises risk-weighted assets by 13.7%** and cancels almost a quarter of the advantage of the internal model (\$2.0M out of \$8.4M). On the whole portfolio, by contrast, it plays no role (\$93.0M under IRB against a floor of \$73.7M): the portfolio mixes borrowers of very different quality, and the correlation that decreases with the PD (section 4.1) means that the internal model falls well below the standardized approach only for **good** borrowers. The floor is therefore **a policy choice**: it limits the gap between banks that use internal models and those that use the standardized approach, at the price of capital that is less sensitive to risk.

### 4.4.4 Finding your way in a national framework

Your real work will take place in a particular jurisdiction. This book deliberately names no country; it is better to give you **the questions to ask** than false certainties. In almost every country, three or four institutions share the field:

- a **banking supervisor** (often the **central bank** or a body attached to it): it licenses banks, receives their ratios, and reviews their internal models;
- an **insurance supervisor**: it licenses insurers, sets the reserving and solvency rules, and receives actuarial reports;
- a **markets authority** (financial disclosure, savings products);
- a **financial intelligence unit**, which receives suspicious activity reports (section 4.6).

> 🧭 **The modeler's list of questions.** Before modeling for a national framework, ask: (1) *Which texts apply to my entity* (bank, insurer, Takaful operator, member of a group)? (2) *Is the capital regime a version of Basel, of Solvency II, or a simpler regime based on flat ratios?* (3) *Which accounting standards apply to my accounts, and from what date?* (4) *Who validates my models, and which documents must be filed (documentation, independent validation, backtesting: section 3.4)?* (5) *Which periodic reports (ratios, actuarial reports, internal assessment), and with what deadlines?* (6) *Which reporting thresholds (cash, suspicion)?* (7) *Which specific rules apply to Takaful?*

A simple national framework (flat ratios, no internal model) does not remove your responsibility: it **moves** the model risk from the bank to the regulator, and the modeler's work toward **documentation** and **traceability**. In every case, what the supervisor expects of you fits in four words: **document, validate, version, reproduce** (Volume IV, chapter 4).

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (the CSM of a group of contracts, step by step) and exercise 4.9.

> ✅ **Key takeaways.**
> - **IFRS 17**: the margin of an insurance contract is **stored** in the CSM and **released** with the service provided; a loss on an onerous contract is **immediate**; a variance about the **future** adjusts the CSM, a variance about the **past** goes through profit or loss.
> - **IFRS 9**: accounting expected loss (forward-looking) ≠ regulatory expected loss (through the cycle); do not confuse them.
> - **Finalized Basel III**: a revised standardized approach, restrictions on internal models, and a **floor at 72.5%** of standardized risk-weighted assets; in our example, it raises the risk-weighted assets of very good borrowers by 13.7% (almost a quarter of the advantage of the internal model) and plays no role on the whole portfolio.
> - You discover a national framework **by asking questions**; documentation, validation, and traceability are always required.
