## Chapter 1 summary

You can now:

- **spot** missing values by column **and by combination**, tell a real absence from a logical zero or a special code (`ND`, `9999`, `out`), **deduce** what can be deduced (101 spending values out of 297), and understand the three missingness mechanisms (**MCAR, MAR, MNAR**), knowing that only the first can be tested and that the last cannot be seen in the observed data;
- **measure what a deletion costs**: 28.7% of the customers lost, young people underrepresented (16.7% → 13.4%), while ignoring the missing answers takes the share of very unhappy customers from 4.1% to 2.8% even though the mean hardly moves;
- **separate** the error, the real extreme, and the rare case; compare statistical methods (interquartile range, z-score, robust z-score) **with business rules**, and never delete a value because it is extreme (126 customers more than three standard deviations away make 14.6% of revenue);
- **define a key** to detect duplicates, exact or fuzzy, measure what a key finds and what it wrongly flags, **choose the record to keep** (the most recent, the most complete, the most reliable, the merge), and **log** what you remove;
- **detect** a change of unit through the distribution over time (the cents of September 15), an ambiguous date (day/month against month/day), a category written in six ways, a broken consistency rule, and **read a series of files whose format changes** with a function that detects instead of assuming;
- (optionally) **normalize text** (spaces, case, accents, Unicode NFC, invisible characters), repair **mojibake**, read with the right **encoding**, understand time zones and daylight saving time, and handle a little **Arabic** without destroying it;
- (optionally) **compare imputations with the truth**, know their effects on the mean, the spread, and the links between variables, **measure the sensitivity** when the mechanism is MNAR, and state the uncertainty with **multiple imputation**.

The chapter put numbers on defects that are usually underestimated:

| Defect | What we measured |
|------------------------------|----------------------------------------------------|
| Missing values | 17.3% of incomes missing; 1,723 customers (28.7%) with at least one hole |
| Deleting the incomplete rows | under-30s: 16.7% → 13.4% |
| Ignoring the missing answers | very unhappy customers: 4.08% → 2.81% |
| Outliers | 85 wrong lines out of 6,000 (1.4%) inflate the total by **75%** |
| Statistical detection | interquartile range: precision 14.8%; z-score: recall 28.2%; business rule: 100% and 100% |
| Website duplicates, tests, canceled orders | revenue from January to August overestimated by 5.2% (\$358,030 against \$340,260) |
| Register duplicates | 67 lines too many; without a reference, 163 would be removed, including \$4,450 of real sales |
| Fuzzy duplicates in the CRM | the normalized email finds 674 of them out of 1,000, with 3 false alarms |
| Change of unit (cents) | raw sum for the website: \$25.0 million; clean revenue: \$600,164 (identical to the truth) |
| Ambiguous dates | 398 birth dates misread, without the slightest error message |
| Categories | 119 spellings of the city for 20 real cities |
| Twelve register files | a gap of \$13,077 between the sum read and the displayed total, explained to the cent |
| Imputing a variable that is hard to predict (income) | an individual error of \$10,000 to \$11,000 whatever the method; standard deviation flattened by 9% by the mean |
| Imputing a predictable variable (spending) | an error of \$107 with regression against \$287 with the mean |
| Imputing under MNAR (satisfaction) | 2.55% of very unhappy customers after imputation, against 4.08% in truth: worse than doing nothing |

The chapter's common thread fits in one sentence: **a cleaning is a series of decisions that you measure, write down, and check against an independent source**. Count before and after, keep the raw data intact, write functions rather than click, and prefer the business rule to the formula: these habits make a cleaning defensible, that is, repeatable and open to discussion.

Chapter 2 takes over: now that the data are clean, they must be **transformed and merged**: creating derived variables, joining sources that do not share the same key (the CRM, the website, the cash register, the supplier's catalog), and matching records that talk about the same thing without being written the same way, which section 1.3 only touched on.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (missing-value report, missingness mechanisms, outliers, website duplicates, change of unit, twelve register files, CRM cleaning, imputations compared with the truth) and exercises 1.1 to 1.12.
