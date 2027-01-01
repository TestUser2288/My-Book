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
