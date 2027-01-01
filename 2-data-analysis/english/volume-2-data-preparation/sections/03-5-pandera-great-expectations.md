## 3.5 ➕ Going further: validation frameworks, pandera and Great Expectations

> 🧭 **Supplementary section.** So far we have written our checks by hand, with pandas functions. That is the right way to **understand**; it is not always the right way to **maintain** a pipeline that runs every week. Two open-source libraries, **pandera** and **Great Expectations**, let you **declare** the rules rather than program them. The rest of the volume does not depend on it.

### 3.5.1 Why a validation framework?

Homemade functions show three weaknesses as the checks multiply. They **scatter** (each analyst writes their own, with their own conventions); they **are hard to read** (a rule is buried in the code that applies it); and they **produce inconsistent reports** (a table here, a message there). A validation framework brings:

- a **declarative language**: you describe what the data must be ("the postal code has five digits"), not how to verify it;
- a **reusable schema**: the same description serves for each delivery, each month, each file;
- a **standard report**: how many rules are met, which ones failed, with which examples;
- **integration** into processing chains: a check that fails can stop the processing.

> 💡 **Intuition.** Moving from homemade functions to a framework is like moving from a **scribbled shopping list** to a **written specification**. The list is enough as long as you are alone and the shopping trips are rare; the specification lets you delegate and repeat.

### 3.5.2 pandera: a schema for a DataFrame

**pandera** is the lighter of the two: a Python library that describes the expected **schema** of a DataFrame (columns, types, checks) and validates it. Here is the schema of four columns of the CRM, including the three whose form we checked by hand:

```python
import pandera.pandas as pa
crm_schema = pa.DataFrameSchema({
    "crm_id": pa.Column(str, unique=True),
    "email": pa.Column(str, pa.Check.str_matches(r"^" + T.RE_EMAIL + r"$"), nullable=True),
    "postal_code": pa.Column(str, pa.Check.str_matches(r"^\d{5}$"), nullable=True),
    "marketing_consent": pa.Column(str, pa.Check.isin(["yes", "no"]), nullable=True),
})
try:
    crm_schema.validate(crm, lazy=True)
except pa.errors.SchemaErrors as e:
    pa_failures = e.failure_cases
print(pa_failures.groupby("column").size().to_string())
```
<!--output-->
```text
column
email                  95
marketing_consent    2428
postal_code           199
```

```python hide
num("pa_email", int((pa_failures["column"] == "email").sum())); num("pa_postal", int((pa_failures["column"] == "postal_code").sum())); num("pa_consent", int((pa_failures["column"] == "marketing_consent").sum()))
num("pa_key_columns", len(pa_failures.columns))
```
<!--output-->
```text
NUM pa_email 95
NUM pa_postal 199
NUM pa_consent 2428
NUM pa_key_columns 6
```

Three things to note. The schema fits in a few readable lines: **it reads like a specification**. The option `nullable=True` says that a missing value is allowed: this is the separation between completeness and validity of 3.2.2. And the option `lazy=True` asks pandera to **check everything** before reporting the failures, instead of stopping at the first one: without it, you would see only one defect at a time. The counts (95 emails, 199 postal codes, 2,428 consents) are exactly those of our homemade functions (3.2.2): the framework invents nothing, it **organizes**.

> ⚠️ **Pitfall: patterns are "anchored" or not.** pandera's `str_matches` check looks for the pattern **at the beginning** of the value (it does not check the end): `\d{5}` would accept "12345678". We anchor the pattern with `^` and `$`, as above. Frameworks do not excuse you from understanding what a rule does.

The `failure_cases` table (here `pa_failures`) lists each failure with its column, the rule, the faulty value, and the **index** of the row: it is the failure report of 3.2.6, produced without effort. Rules **between columns** are declared at the level of the DataFrame:

```python
amount_schema = pa.DataFrameSchema(
    {"quantity": pa.Column(int, pa.Check.ge(1)), "unit_price": pa.Column(float, pa.Check.gt(0)), "amount": pa.Column(float, pa.Check.gt(0))},
    checks=pa.Check(lambda d: d["amount"] <= d["quantity"] * d["unit_price"] + 0.01, name="line amount ≤ qty × price"), strict=False)
try:
    amount_schema.validate(entered, lazy=True)
except pa.errors.SchemaErrors as e:
    amount_failures = e.failure_cases
print(amount_failures.groupby("check")["index"].nunique().to_string())
```
<!--output-->
```text
check
greater_than(0)              32
line amount ≤ qty × price    53
```

```python hide
num("pa_amount_pos", int(amount_failures[amount_failures["check"] == "greater_than(0)"]["index"].nunique())); num("pa_amount_dep", int(amount_failures[amount_failures["check"].str.contains("qty")]["index"].nunique()))
num("pa_amount_tot", int(amount_failures["index"].nunique()))
```
<!--output-->
```text
NUM pa_amount_pos 32
NUM pa_amount_dep 53
NUM pa_amount_tot 85
```

The dependency rule (`line amount ≤ qty × price`) and the range rule (`amount > 0`) find 53 and 32 failing rows: between them, 85 rows, which are the 85 known data entry errors, no more and no less. The framework finds exactly what our functions had found, with a syntax that reads like a specification.

The real gain from pandera appears when **the same schema is used several times**. The register's twelve files have the same logical content: we write the schema once and run it on each file.

```python
register_schema = pa.DataFrameSchema({"qty": pa.Column(int, pa.Check.in_range(1, 20)), "unit_price": pa.Column(float, pa.Check.gt(0)),
                                      "amount": pa.Column(float, pa.Check.gt(0), nullable=False)}, strict=False)
missing = {}
for name, block in register.groupby("file"):
    try:
        register_schema.validate(block, lazy=True)
    except pa.errors.SchemaErrors as e:
        missing[name[-6:-4]] = int(e.failure_cases["index"].nunique())
print(missing)
```
<!--output-->
```text
{'01': 36, '02': 22, '03': 28, '04': 31, '05': 31, '06': 30, '07': 21, '08': 20, '09': 31, '10': 38, '11': 48, '12': 63}
```

```python hide
num("pa_register_total", int(sum(missing.values()))); num("pa_register_months", len(missing))
```
<!--output-->
```text
NUM pa_register_total 399
NUM pa_register_months 12
```

Here we declared the amount **not nullable**: each empty amount becomes a failure, and the loop counts 399 failing lines over 12 files. These are the 398 empty amounts of section 3.3.4, plus one empty amount in a scan copy. One schema, twelve files, one count per file: that is the spirit of a delivery check.

> 📒 **Practice.** Workbook, chapter 3: application 3.9.

### 3.5.3 Great Expectations: expectations, suites, reports

**Great Expectations** (often shortened to GX) is richer and heavier. It starts from the same idea, describing the **expectations** you have of the data, but organizes everything around a few objects: a **data source** (a DataFrame, a file, a database), an **expectation** ("the values of this column match this pattern"), an **expectation suite** that groups several rules, a **validation definition** that links a suite to data, and, finally, **reports** (the *Data Docs*) that nonspecialists can read.

The smallest example validates **one** expectation on a batch of data:

```python
import great_expectations as gx
with T.quiet():
    ctx = gx.get_context(mode="ephemeral")
    batch_def = ctx.data_sources.add_pandas("shop").add_dataframe_asset("crm").add_batch_definition_whole_dataframe("all")
    batch = batch_def.get_batch(batch_parameters={"dataframe": crm})
    res = batch.validate(gx.expectations.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$"))
print("success:", res.success, "| unexpected values:", res.result["unexpected_count"], "out of", res.result["element_count"], "rows")
```
<!--output-->
```text
success: False | unexpected values: 199 out of 7140 rows
```

The `ephemeral` context lives in memory and leaves no file behind; it is the mode for experiments. The expectation fails (199 unexpected values: the four-digit codes), and the result says how many.

> ⚠️ **Pitfall: a count that does not have the same denominator.** For this expectation, Great Expectations reports the percentage of unexpected values **among the values filled in**, not among all the rows: 199 unexpected values make 3.0% of the postal codes filled in, and 2.8% of all the rows. When you compare with your own indicators, make sure that you are dividing by the same thing.

A **suite** groups the expectations that you want to verify together; the option `mostly` sets the **minimum proportion** of compliant values for the expectation to be met (for example 99%), which translates the tolerance thresholds of 3.4.2:

```python
E = gx.expectations
with T.quiet():
    suite = ctx.suites.add(gx.ExpectationSuite(name="crm"))
    for e in [E.ExpectColumnValuesToNotBeNull(column="email", mostly=0.95), E.ExpectColumnValuesToMatchRegex(column="postal_code", regex=r"^\d{5}$", mostly=0.99),
              E.ExpectColumnValuesToBeInSet(column="marketing_consent", value_set=["yes", "no"], mostly=0.9), E.ExpectColumnValuesToBeUnique(column="crm_id")]:
        suite.add_expectation(e)
    definition = ctx.validation_definitions.add(gx.ValidationDefinition(name="crm_def", data=batch_def, suite=suite))
    result = definition.run(batch_parameters={"dataframe": crm})
print("expectations met:", result.statistics["successful_expectations"], "out of", result.statistics["evaluated_expectations"])
for x in result.results:
    print(f"{x.expectation_config.type:42s} {'OK  ' if x.success else 'FAIL'}  {x.result['unexpected_percent']:.1f}% unexpected")
```
<!--output-->
```text
expectations met: 2 out of 4
expect_column_values_to_not_be_null        OK    3.2% unexpected
expect_column_values_to_match_regex        FAIL  3.0% unexpected
expect_column_values_to_be_in_set          FAIL  48.8% unexpected
expect_column_values_to_be_unique          OK    0.0% unexpected
```

```python hide
num("gx_unexpected", int(res.result["unexpected_count"])); num("gx_pct_nn", round(float(res.result["unexpected_percent"]), 1)); num("gx_pct_all", round(100 * float(res.result["unexpected_count"]) / len(crm), 1))
num("gx_met", int(result.statistics["successful_expectations"])); num("gx_evaluated", int(result.statistics["evaluated_expectations"]))
if os.environ.get("REGENERATE_CAPTURES"):
    T.build_data_docs(crm, "figures/ch03-gx-datadocs.png")
```
<!--output-->
```text
NUM gx_unexpected 199
NUM gx_pct_nn 3.0
NUM gx_pct_all 2.8
NUM gx_met 2
NUM gx_evaluated 4
```

Of the four expectations, 2 are met: the email is sufficiently filled in (fewer than 5% missing) and the identifiers are unique. The postal code (too many four-digit codes) and the consent (too many spellings outside the list) fail. The values of `mostly` (95%, 99%, 90%) are choices that depend on the use, like the thresholds of the dashboard in 3.1.7.

### 3.5.4 The Data Docs

The main attraction of Great Expectations is that it produces an **HTML report** that people can open and share without reading a line of code: the *Data Docs*. Here is what the same suite gives, in a complete GX project. This is a **real screenshot** (taken with a headless browser) of the result page that the library produced on our data.

![Validation result page of Great Expectations (Data Docs) for the shop's CRM: four expectations evaluated, two met, two failed. The page's "Failed Only" filter is on: for the first failed expectation (the consent), we see the number of unexpected values and a sample. Real screenshot of open-source software (Apache 2.0 license) run for this book; the logo, which loads from the Internet, has been hidden.](figures/ch03-gx-datadocs.png)

At the top, you can read the overall **status** and the statistics of the suite; below, **each expectation** (here only those that failed), with its description in plain language, the number and percentage of unexpected values, and a **sample** of these values. On the left, a table of contents by column. Note the wording "48.76% of 7140 total rows": as the pitfall above explains, this percentage is in fact computed on the 4,979 consents filled in. This is the kind of page you can put on a shared space so that the owner, or the website team, can look up the state of the data **without you**. Be careful, though: a sample of unexpected values can contain personal data (an email, a name), so decide who may see the page (chapter 5).

### 3.5.5 Choosing: homemade functions, pandera, or Great Expectations?

The three approaches do the same job; they differ in the effort they ask for and in what they give back.

| | Homemade functions | pandera | Great Expectations |
|---|---|---|---|
| **Getting started** | immediate | one dependency, a few minutes | several objects to configure, heavier |
| **Readability of the rules** | depends on the author | **declarative schema**, very readable | named expectations, very readable |
| **Report** | to be written | detailed table of failures | **shareable HTML report** |
| **Thresholds ("at least 99%")** | to be written | possible, with a custom check | built in (`mostly`) |
| **Integration into a pipeline** | free-form | tests in the code | checkpoints, actions, orchestrators |
| **When to adopt it** | explorations, a single file | **recurring chain in Python**, schema validation on input | several teams, reports to share, many sources |

A few common-sense guidelines. To **explore** an unfamiliar file, homemade functions are enough and read better. To **make a recurring treatment written in Python reliable**, pandera gives the best value for its simplicity. To **share the state of the data with people who do not program**, or to manage many sources, Great Expectations earns back its complexity. In every case, **the tool does not replace thinking**: what we check (the rules), the thresholds, the severity, and what we do about a failure remain human decisions, written down in the data documentation (chapter 4).

> ✅ **Key takeaways from section 3.5.**
> - A validation framework **declares** the rules (schema, expectations) instead of programming them, makes them **reusable**, and produces a standard **report**.
> - **pandera** validates a DataFrame against a schema; `lazy=True` reports all the failures; one schema serves for each delivery.
> - **Great Expectations** organizes sources, expectations, suites, and reports (Data Docs); `mostly` translates a tolerance threshold.
> - Watch out for the **pitfalls in reading the results**: unanchored patterns, the denominator of the percentages.
> - Choose according to the use: homemade functions to explore, pandera for a recurring treatment, Great Expectations to share and to scale up.

> 📒 **Practice.** Workbook, chapter 3: application 3.9.
