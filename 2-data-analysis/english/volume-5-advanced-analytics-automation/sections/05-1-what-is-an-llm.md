## 5.1 What an LLM Is (and Is Not) for an Analyst

Before handing work over to a language model, you need an accurate picture of it, neither magical nor contemptuous. This section gives five pieces of that picture that are useful to an analyst: how it produces a text, what it costs to have it read data, why it may answer differently next time, what you never send it, and how to write instructions for it.

### 5.1.1 An LLM predicts the next word

A **large language model** (LLM) reads a text cut into pieces called **tokens** (words, fragments of words, punctuation marks). For each sequence of tokens, it calculates a **score** for every token that could come next, chooses one, adds it to the text, and starts again. A ten-line answer is therefore the result of a few hundred successive choices: "what is the next plausible token?" The assistants you can talk to have also been trained to follow instructions and hold a conversation, but they still write in this way, one token after another.

Let us look at what a very small model really does (135 million parameters, run offline here, whose scores we recorded) when given the beginning of a sentence from a report.

```python
lg = outputs["logits"]
sc = np.array(lg["scores"])                       # the 12 best scores, recorded
prob = np.exp(sc - sc.max()) / np.exp(sc - sc.max()).sum()
top = pd.DataFrame({"next token": [repr(j) for j in lg["tokens"][:6]],
                    "probability (%)": (100 * prob)[:6].round(1)})
print(lg["prompt_start"] + " ...")
print(top.to_string(index=False))
```
<!--output-->
```text
Revenue in December has ...
  next token  probability (%)
     ' been'             44.9
' increased'             18.7
    ' risen'              6.1
    ' grown'              5.4
        ' a'              4.7
 ' remained'              3.7
```

The most likely token is ` been` (the space at the start belongs to the token), followed by ` increased`, ` risen`, and ` grown`; ` fallen` and ` decreased` are also among the twelve recorded candidates. (The probabilities are calculated among these twelve: those of the thousands of other tokens, all lower, are not counted.) Nothing in this calculation looks up your data: the model does not know whether December revenue went up or down, it only knows which words **usually follow** this beginning of a sentence. Two consequences are crucial for an analyst.

> ⚠️ **Plausible is not true.** A model produces what **looks like** a good answer. When it "knows" the answer (a very common SQL syntax), that is excellent. When it does not (the revenue of **your** December, the exact name of **your** columns), it often produces an answer in the same style all the same, with the same confidence. Its apparent certainty is no proof that it is right.

> ⚠️ **A model on its own does not calculate, it imitates calculations.** Adding up long columns, applying a weighted average, counting rows: recent models get short calculations right more often, but nothing guarantees it. So you **have it write code** (a query, a script) that is run elsewhere; you do not ask it for the result. Some assistants do this by themselves, behind the scenes: then it is the code that calculates, and the code that you check. This is the whole point of the *text-to-SQL* of section 5.2.

### 5.1.2 Tokens, context window, and cost

The text is cut into tokens: with most models, a token covers about four characters of ordinary English on average, but numbers, identifiers, and unusual sequences are cut much more finely. Three quantities depend on it.

- The **context window**: the maximum number of tokens (prompt **and** answer) that the model can consider at once. Depending on the model, from a few thousand tokens to a million or more (in 2026); check the documentation of the model you use.
- The **cost**: hosted services generally charge by the number of tokens read and written (prices change: look up your provider's).
- The **response time**, which also grows with the length.

Let us measure the cutting on a few texts from this chapter, with the small model's tokenizer (recorded counts).

```python
t = pd.DataFrame(outputs["tokens"])[["name", "characters", "tokens"]]
t["characters per token"] = (t["characters"] / t["tokens"]).round(1)
print(t.to_string(index=False))
```
<!--output-->
```text
               name  characters  tokens  characters per token
         schema_ddl        1116     352                   3.2
schema_descriptions        2223     661                   3.4
           csv_rows          64      64                   1.0
           sentence          57      19                   3.0
              query          58      14                   4.1
```

The ratio varies: three to four characters per token for a sentence, a query, or the schema with this small model's tokenizer, and only one for rows of numbers, where almost every digit costs a token. This sets a useful order of magnitude: what would it cost to **paste the data** into the prompt?

```python hide
car = {f: len(open(os.path.join(os.environ["DATA"], f + ".csv"), encoding="utf-8").read()) for f in O.TABLES}      # characters in each CSV
ratio_csv = t.set_index("name").loc["csv_rows", "characters per token"]
ratio_txt = t.set_index("name").loc["sentence", "characters per token"]
month_facts = O.monthly_facts(con)
t_schema = int(t.set_index("name").loc["schema_descriptions", "tokens"])
t_facts = int(len(json.dumps(month_facts, ensure_ascii=False)) / ratio_txt)
t_lines = int(car["order_lines"] / ratio_csv)
t_base = int(sum(car.values()) / ratio_csv)
F.fig_tokens([("commented schema (6 tables)", t_schema), ("numbers of a monthly report", t_facts), ("whole order_lines table", t_lines), ("the shop's whole database", t_base)])
print(t_schema, t_facts, t_lines, t_base)
```
<!--output-->
```text
figure: ch05-tokens.png
661 96 2460587 6166963
```

![Tokens needed to describe the database, to give the numbers of a report, and to paste in the data (estimates based on the ratio measured on three rows).](figures/ch05-tokens.png)

The commented schema weighs about 660 tokens and the numbers of a monthly report about 100, whereas the order lines table alone would require about 2.5 million, and the whole database more than 6 million. The conclusion is clear: **the schema and the calculated numbers fit in a few hundred tokens; a real database does not fit at all.** And even when a file does fit in the window, pasting it is paying for the model to read what it cannot calculate reliably. This works out well, because it is also what you need for accuracy (the model writes the code, the database calculates) and for confidentiality (what you do not send cannot leak).

> 🧭 **In practice.** You do not "paste" a file into a model so that it can analyze it. You give it the **schema**, the **business rules**, a few **examples**, and, for a comment, **numbers already calculated**. The calculation stays in the database or in pandas.

### 5.1.3 Chance and temperature

The model is not forced to choose the most likely token. A setting called **temperature** controls the draw: at a low temperature, it almost always chooses the best candidate; at a high temperature, it explores less likely ones. The chart applies this setting to the small model's **real scores** for the previous sentence.

```python hide
F.fig_temperature(outputs["logits"])
```
<!--output-->
```text
figure: ch05-temperature.png
```

![Probability of the next token at three temperatures, calculated from the small model's real scores (0.3 tightens the distribution, 2 flattens it).](figures/ch05-temperature.png)

For an analyst, the consequence comes down to this: **at a high temperature, two identical requests give two different answers**, which is precious for writing and disastrous for a query you want to be reproducible. Let us simulate ten draws at two settings.

```python
rng = np.random.default_rng(3)
cand = np.array(lg["tokens"][:8])
def draw(T, n=10):
    p = np.exp((sc[:8] - sc[:8].max()) / T)
    return [s.strip() for s in rng.choice(cand, n, p=p / p.sum())]
print("T = 0.3:", draw(0.3))
print("T = 1.5:", draw(1.5))
```
<!--output-->
```text
T = 0.3: ['been', 'been', 'been', 'been', 'been', 'been', 'been', 'been', 'been', 'been']
T = 1.5: ['increased', 'increased', 'increased', 'risen', 'a', 'decreased', 'been', 'grown', 'grown', 'been']
```

At 0.3, the ten draws are identical; at 1.5, they vary, to the point of containing both "increased" and "decreased": two opposite statements about the same month, with no data consulted for either.

> ⚠️ **Zero temperature does not mean reproducible.** Even at the lowest setting, a hosted service can change the model's version without warning, or round differently depending on the load; and several recent models no longer let you choose the temperature at all (2026). Reproducible means: **you record the query you accepted**, not "we'll ask again." That is exactly what this chapter does: the small model's outputs are recorded in a versioned file, and it is this file that the book reads.

### 5.1.4 Which data to send, and where

The question that comes before all the others: **what does the model see?** A **hosted** model receives your text on a provider's machines; a **local** model runs on your machine or your network, at the price of a quality that is often lower and of some installation work. The table sets a simple rule, to be adapted to your organization's policy.

| What the prompt contains | Hosted | Local |
|------------------------------------------|------------------------|------------------------|
| The **schema** (names of tables and columns), business rules, questions | generally acceptable | yes |
| **Aggregates** already calculated (the month's revenue, the late rate) | acceptable if the organization allows it | yes |
| **Individual rows** about customers, employees, patients, contracts | **no**, unless explicitly agreed under a contract | possible, with controlled access |
| **Direct or indirect identifiers** (name, email, phone, address) | **no** | avoid, even locally |
| **Secrets** (passwords, access keys, connection strings) | **never**, under any circumstances | never |

"No name" does not mean "anonymous." Let us measure this on the shop's customers: how many are alone in having their year of birth and their city?

```python
k = con.execute("""SELECT group_size, COUNT(*) AS customers FROM
                   (SELECT COUNT(*) OVER (PARTITION BY birth_year, city) AS group_size FROM customers)
                   GROUP BY group_size ORDER BY group_size LIMIT 3""").fetchdf()
print(k.to_string(index=False))
```
<!--output-->
```text
 group_size  customers
          1        203
          2        326
          3        384
```

Out of 6,000 customers, 203 are **alone** in their city with their year of birth, and another 326 share that combination with only one person. Two harmless-looking columns are therefore enough to single someone out as soon as a little context is added (a signup date, an amount). **Security** comes first from what you do not send, then from contracts, and only after that from good intentions.

### 5.1.5 The prompt: a working document

A **prompt** is not a magic formula, it is a **brief**: what you would write to a colleague who is competent but does not know the company. Six parts come back almost every time.

```python hide
F.fig_prompt()
```
<!--output-->
```text
figure: ch05-prompt-anatomy.png
```

![The six parts of an effective prompt.](figures/ch05-prompt-anatomy.png)

1. **Role and task**: what you expect, in one sentence ("write a SELECT query in the DuckDB dialect").
2. **Context**: who reads the result, and what for.
3. **Schema**: tables, columns, types, descriptions, sometimes sample values.
4. **Business rules**: the definitions and the pitfalls a new colleague would not know.
5. **Examples**: two or three question → answer pairs, in the exact format expected.
6. **Output format**: "one query, nothing else," or a JSON of a given shape, so that the result can be checked by code.

Here is the end of the prompt we will use in 5.2 (rules and examples; the commented schema comes before; long lines are cut).

```python
lines = O.prompt_text("How many customers placed an order in 2025?", "v3").splitlines()
print("\n".join(l[:100] for l in lines[-11:]))
```
<!--output-->
```text
-- Revenue is the sum of order_lines.amount (amounts include sales tax, at an example rate of 20%).
-- Product names are not unique (60 names for 120 products): group by product_id.
-- shipping_fee is one value per order: do not sum it after a join with order_lines.
-- The data run from 2023-01-01 to 2025-12-31: "last quarter" means the 4th quarter of 2025.
-- Write ONE SELECT query in the DuckDB dialect, with no comments.
-- Question: how many orders in 2023?
SELECT COUNT(*) FROM orders WHERE order_date >= DATE '2023-01-01' AND order_date < DATE '2024-01-01'
-- Question: number of lines per product category
SELECT p.category, COUNT(*) AS n FROM order_lines l JOIN products p USING (product_id) GROUP BY p.ca
-- Question: How many customers placed an order in 2025?
SELECT
```

> 🧭 **In practice: a prompt is code.** Put it in a file, give it a **version number**, write down what changed and why, and test it on a fixed set of questions before replacing it. Section 5.5 shows how.

> ✅ **Key takeaways.** An LLM **imitates** plausible texts; on its own, it does not look up your data, does not calculate reliably, and may answer differently tomorrow. So have it **write code** and **write text from calculated numbers**, never read your raw data or guarantee a result: checking is our job.

> 📒 **Practice.** Workbook, chapter 5: application 5.1 (write a schema prompt), exercises 5.1 and 5.2.
