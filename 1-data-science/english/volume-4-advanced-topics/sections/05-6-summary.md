## Chapter 5 summary

You can now:

- **design a layered pipeline** (sources, raw staging, cleaned, rejects, marts), **read without guessing** (everything as text, explicit typing) and **lose nothing silently**: the conservation equation (19,700 rows read, 1,700 duplicates, 782 rejects, 17,218 clean orders) is a test every pipeline must pass;
- **write the same transformation in pandas (ETL) and in SQL with DuckDB (ELT)**, and check that the results are equal (17,218 orders, \$893,243.24 in both cases);
- **make a load replayable** with a key and a merge (*upsert*): naively appending a replayed batch inflates the table from 17,218 to 23,111 rows, the merge leaves it at 17,218; and be wary of a **watermark** on the business date, which loses late data;
- **measure quality** by dimension (completeness, validity, uniqueness, consistency, accuracy, freshness), with rules written as small functions, a score (87.4%), decision thresholds and a dashboard over time; **profile** to discover what the rules had not foreseen (359 rows of "unknown customers" that share a single default identifier); and **enforce a data contract** when the file arrives;
- **put a figure on the cost of dirty data**: a naive calculation overestimates revenue by \$94,586.61, or 10.6%;
- **reconcile records**: normalize (from 72.5% to 100% of products matched correctly, with no fuzzy measure), measure similarity (Levenshtein, Jaro-Winkler), **block** to go from 12.5 million to 828 pairs, judge with precision and recall, route doubtful cases to a review queue and build a **golden record** (5,000 records, 4,198 people, against 4,200 in reality);
- (optionally) **trace the lineage** of a table and measure the impact of a change, **govern** (roles, glossary, sensitivity), **pseudonymize with a secret key**, knowing that a bare hash can be recovered with a dictionary (4,200 addresses out of 4,200) and that quasi-identifiers re-identify (99% unique with city, first name and exact date);
- (optionally) **collect data by scraping and through an API** while respecting `robots.txt` and the rate limit, handle pagination and the 429 code, and guard against the empty result that goes unnoticed.

The thread of this chapter fits in one sentence: **data becomes reliable only if every transformation is explicit, measured and replayable**. Rejecting, deduplicating, matching, pseudonymizing: all these decisions encode **business** choices, which must be written down, traced and approved, rather than buried in a script.

Chapter 6 presents the **cloud platforms** where these pipelines run in practice: storage, computing on demand, and the question that decides many projects, **what it costs**.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 and exercises 5.1 to 5.12.

```python hide
shutil.rmtree(TMP, ignore_errors=True)
```
