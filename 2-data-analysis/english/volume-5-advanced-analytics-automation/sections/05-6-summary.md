## Chapter 5 summary

This supplementary chapter treated language models as a **fast drafting tool** to surround with checks, never as a source of truth. A colleague suggested handing them the queries and the Monday comment; the owner's answer ("I want to know where the number comes from and who checked it") served as the specification. Here is what you can do now:

- **explain what an LLM is**: a system that predicts plausible fragments of text (tokens), with a limited context window, a cost proportional to the tokens, and a draw controlled by the temperature; plausible is not true, and a model on its own does not calculate reliably;
- **decide what to send it**: the schema, the rules, aggregates; never individual rows to a hosted service without an agreed framework, never a secret;
- **write a prompt like a brief** (role, context, schema, rules, examples, format) and **version** it;
- **frame text-to-SQL** with a harness in three parts (validation with sqlglot, bounded read-only execution, comparison with a reference), **log** it, and tell apart queries that **run** from **correct** queries;
- **produce and test synthetic data**: rule-based generator, battery of checks (integrity, distribution, seasonality, diversity, leak), and not confuse synthetic with anonymous;
- **have a comment written from calculated numbers**, check every number and every direction of change, know the checker's limits, and prefer a template when the report is simple;
- **make it last**: regression suite and go-live threshold, traces, prompt injection, bias, reproducibility, dependence, cost, ethical framework, and what an analyst does not delegate.

The following table sums up what we measured. Remember that **none of it says anything about the quality of a commercial model**: the rows about the small model describe a model with 135 million parameters, and those about the "illustrative answers" describe mistakes written for the example.

| Question | Result |
|--------------------------------------------|--------------------------------------------|
| Tokens of the commented schema, of a report's numbers, of the order lines table, of the whole database | 661; about 100; about 2.5 million; more than 6 million |
| Customers alone in their city with their year of birth (out of 6,000) | 203 |
| Small model, twenty questions, three prompts | 1 correct query out of 60 (copied from an example in the prompt); with the best prompt, 6 queries ran but were wrong, 1 failed, and 12 were refused |
| Illustrative answers, twenty questions | 7 correct, 10 ran but wrong, 1 execution error, 2 refused |
| Rate of queries that run, rate of correct queries (illustrative answers) | 85% against 35% |
| Dangerous queries refused by the validation | 5 out of 5; the read-only engine refuses to write, and the time limit interrupts the absurd query |
| Checks passed out of five: rule-based dataset, naive imitation, noisy copy | 5, 2, and 4; leak of the noisy copy: 95% |
| Numbers of text B not found, contradictory directions | 3 (and 1 chance match), 1 |
| Text D ("9.6%" attached to the wrong subject) | passes the number check: review is indispensable |

The common thread fits in one sentence: **the model proposes, the harness decides, the analyst signs**. Three habits to remember:

> 🧭 **In practice: three habits.**
> 1. **Never run or publish a model's output without an automatic check.** Validate, bound, compare, check every number.
> 2. **Measure on your questions.** A success rate on another set of questions says nothing about yours; when a prompt or a model changes, replay the gold set.
> 3. **Keep the responsibility for the question, the definitions, and the signature.** The rest can be shared.

> ⚠️ **An honest reminder.** No language model service was used. The small model's outputs are real but recorded; the illustrative answers were written by the author; the "naive" generator and the "obedient model" are programmed caricatures. The harness, the validations, the comparisons, and the tests, on the other hand, were really run. No commercial product was tried.

This chapter closes the volume's path. The **volume project** (in the workbook) assembles Chapters 1 to 4 into an automated reporting pipeline that feeds a dashboard; the checks of this chapter (numbers verified, text reviewed) apply to its comment.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.7 (schema prompt, spotting mistakes, extending the harness, gold set, generator, checking a text, usage policy) and exercises 5.1 to 5.12.

```python hide
con.close()
shutil.rmtree(WORK)
```
