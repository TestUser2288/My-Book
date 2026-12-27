## 5.3 Reconciliation: finding out that two rows describe the same thing

The shop's catalog says "Bowl in cotton"; the supplier's list says "BOWL cotton". In the CRM, the same customer sometimes appears twice, under two spellings. To a human, this is obvious. To a SQL join, these are **different values**, and therefore different entities: a product's revenue is cut in two, the number of customers is inflated. Finding out that two records refer to the same entity is called **reconciliation** (*entity resolution*, or *record linkage*).

### 5.3.1 The problem, on our data

```python hide-code
print(catalog.head(4)[["product_id", "label"]].to_string(index=False))
print(supplier.head(4)[["supplier_ref", "description"]].to_string(index=False))
```
<!--output-->
```text
product_id           label
      P001  Dish in cotton
      P002   Dish in glass
      P003 Dish in ceramic
      P004 Bowl in ceramic
supplier_ref         description
     F-15128  Dish  cotton (lot)
     F-47481          Glass dish
     F-80941 Dish  ceramic (lot)
     F-60568        Ceramic bowl
```

There is no common key: the catalog uses `P001`, the supplier `F-15128`. We have to compare the **labels**, and these differ in case, double spaces, word order ("Ceramic bowl"), stray words ("(lot)") and abbreviations ("Throw cer."). The approach is always the same, in three steps: **normalize** the texts, **measure** how similar they are, **decide** according to a threshold.

### 5.3.2 Normalize before comparing

Nine times out of ten, normalization does most of the work. It puts everything in lowercase, removes accents and stop words, expands abbreviations and **sorts the words** so that their order no longer matters.

```python hide-code
examples = ["Dish  cotton (lot)", "BOWL cotton", "Ceramic bowl", "Throw cer."]
print(pd.DataFrame({"raw label": examples, "normalized": [normalize(e) for e in examples]}).to_string(index=False))
```
<!--output-->
```text
         raw label    normalized
Dish  cotton (lot)   cotton dish
       BOWL cotton   bowl cotton
      Ceramic bowl  bowl ceramic
        Throw cer. ceramic throw
```

After normalization, "Ceramic bowl" and "Bowl in ceramic" become the **same** text: `bowl ceramic`. The comparison becomes trivial again.

### 5.3.3 Measuring the similarity between two texts

When two texts are **not** identical after normalization (a typo, a missing letter), we measure the distance between them. Three common measures:

- **Levenshtein distance**: the smallest number of edits (inserting, deleting or replacing one character) needed to go from one word to the other. "dawson" → "dawosn" takes 2 replacements. We convert it into a similarity between 0 and 1 with $1 - d / \max(|a|, |b|)$.
- **Jaro-Winkler similarity**: designed for **people's names**. It counts the common characters that are close to each other, penalizes transpositions and **rewards an identical beginning**, which suits typos, since they tend to affect the end of a word.
- **Token-based comparison** (*token sort*, *token set*): we split into words before comparing, in order to ignore word order or extra words.

```python
from rapidfuzz.distance import Levenshtein, JaroWinkler
print(Levenshtein.distance("dawson", "dawosn"), round(JaroWinkler.similarity("dawson", "dawosn"), 3))
```
<!--output-->
```text
2 0.961
```

```python hide-code
example_pairs = [("dawson", "dawosn"), ("daniel", "danielle"), ("morris", "moran"), ("martin", "harper")]
t = pd.DataFrame([(a, b, Levenshtein.distance(a, b), round(1 - Levenshtein.distance(a, b) / max(len(a), len(b)), 2),
                   round(JaroWinkler.similarity(a, b), 2)) for a, b in example_pairs],
                 columns=["a", "b", "Levenshtein", "similarity (Lev.)", "Jaro-Winkler"])
print(t.to_string(index=False))
```
<!--output-->
```text
     a        b  Levenshtein  similarity (Lev.)  Jaro-Winkler
dawson   dawosn            2               0.67          0.96
daniel danielle            2               0.75          0.95
morris    moran            3               0.50          0.79
martin   harper            4               0.33          0.56
```

The transposition "dawson / dawosn" stays very close (Jaro-Winkler 0.96), and so does "daniel / danielle" (0.95). More subtle: "morris / moran" are **two different names** but already score 0.79, far from the 0.56 of two unrelated names. No measure can tell whether two similar names are the same person: this is why we **combine** similarity with other clues (5.3.5).

### 5.3.4 Matching the products

Let us compare each supplier description with the 48 labels of the catalog and keep the best one. A test on the 40 references **for which we know the right answer** measures the quality of each level of text preparation.

```python
from rapidfuzz import fuzz

def best_product(description, prepare):
    scores = [fuzz.ratio(prepare(description), prepare(l)) for l in catalog["label"]]
    k = int(np.argmax(scores))
    return catalog["product_id"][k], scores[k]
```

```python hide
truth_p = read_source("truth_products")
right = dict(zip(truth_p["supplier_ref"], truth_p["product_id"]))
levels = [("Raw texts", str),
          ("+ lowercase", lambda s: str(s).lower()),
          ("+ spaces, accents, stop words", lambda s: normalize(s, expand=False, sort=False)),
          ("+ sorted words, expanded abbreviations", lambda s: normalize(s))]
rows = []
for name, prep in levels:
    correct = sum(best_product(d, prep)[0] == right[r] for r, d in zip(supplier["supplier_ref"], supplier["description"]))
    rows.append((name, correct, round(100 * correct / len(supplier), 1)))
progress = pd.DataFrame(rows, columns=["text preparation", "right answers (out of 40)", "accuracy (%)"])
NUM("lowest best score after full normalization", min(best_product(d, normalize)[1] for d in supplier["description"]))
```
<!--output-->
```text
NUM lowest best score after full normalization 100.0
```
```python hide-code
print(progress.to_string(index=False))
```
<!--output-->
```text
                      text preparation  right answers (out of 40)  accuracy (%)
                             Raw texts                         29          72.5
                           + lowercase                         37          92.5
         + spaces, accents, stop words                         37          92.5
+ sorted words, expanded abbreviations                         40         100.0
```

The progression is the result to remember: **preparing the text matters more than choosing the measure**. On raw texts, more than one match in four fails. Lowercase alone recovers eight products; cleaning up spaces and stop words adds nothing by itself here, because the three labels that still fail have their **words in reverse order** ("Glass dish"); sorting the words fixes them. With full normalization, we reach **100%**. In this particular case, the best score is even **exactly 100** for all 40 references: after normalization, the labels are **identical**, and "fuzzy similarity" is no longer needed. A simple join on the normalized text would have been enough.

> 💡 **Do not bring out the fuzzy artillery too early.** Approximate comparison is expensive (every row against all the others) and risky (it accepts near-matches that are not matches). We normalize first, try the exact join, and only go fuzzy for what is left.

The supplier gives one more clue, already useful: its **cost price**. A product bought for \$15 cannot be sold for \$12. This cross-check (on our known data, the cost price is between 45% and 65% of the list price) is used to **rule out** absurd candidates when two labels are ambiguous.

### 5.3.5 Matching the customers: blocking, score, decision

Customers are a harder case: there is no label to normalize, but records (first name, last name, city, signup date) in which we may find two people with the **same name**, and one person **entered twice with a typo**. Here the truth is known: out of 5,000 records, **800 are duplicates** of another record.

> 🧭 **An easy key, but not always available.** The email address, put in lowercase, finds **all 800 duplicates** without a single error. When it is reliable, it is the best identifier and we should stop there. To make the exercise instructive, we assume that it is **unavailable** (empty field, or personal address replaced by a work address), which happens more often in practice than one might think. We also add **typos** to the last name in 35% of the recent duplicates, as manual entry would.

```python hide
truth_c = read_source("truth_customers")
cl, n_typos = crm_with_typos(crm, truth_c)
for c in ["first_name", "last_name", "city"]:
    cl[c + "_n"] = cl[c].map(lambda s: normalize(s, expand=False, sort=False))
true_pairs = int(cl.groupby("true_id").size().pipe(lambda g: g * (g - 1) // 2).sum())
NUM("records, true duplicate pairs, typos added", (len(cl), true_pairs, n_typos))
NUM("pairs found by the lowercase email", int(cl["email"].str.lower().groupby(cl["email"].str.lower()).transform("size").gt(1).sum() // 2))
```
<!--output-->
```text
NUM records, true duplicate pairs, typos added (5000, 800, 288)
NUM pairs found by the lowercase email 800
```

**First attempt: exact equality** on (first name, last name, city, date). On the raw texts, then on the normalized ones:

```python hide-code
def equal_pairs(d, cols):
    P = candidate_pairs(d, cols)
    return len(P), sum(d["true_id"][i] == d["true_id"][j] for i, j in P)
raw_cols = ["first_name", "last_name", "city", "signup_date"]
norm_cols = ["first_name_n", "last_name_n", "city_n", "signup_date"]
te = pd.DataFrame([equal_pairs(cl, raw_cols), equal_pairs(cl, norm_cols)], columns=["pairs found", "of which true"],
                  index=["equality on raw texts", "equality on normalized texts"])
print(te.assign(**{"recall (%)": (100 * te["of which true"] / true_pairs).round(1)}).to_string())
```
<!--output-->
```text
                              pairs found  of which true  recall (%)
equality on raw texts                   2              0         0.0
equality on normalized texts          530            528        66.0
```

On the raw texts, equality finds **none** of the duplicates: the two pairs it returns are different people with the same name who signed up on the same day. Normalization raises recall from **0% to 66.0%** (528 true pairs out of 800); what remains is the duplicates whose **last name has a typo**. For these, we need an approximate comparison. But comparing each of the 5,000 records with the 4,999 others means nearly **12.5 million** pairs. With a million records, it would be $5 \times 10^{11}$. We must **reduce** the number of pairs to examine.

**Blocking** means comparing only records that **already share the same value** on a coarse key (same city, same first name, same signup date). The choice of key is a trade-off: too broad, it leaves too many pairs; too narrow, it **separates duplicates** that will never be compared.

```python hide-code
def block_pairs(cols):
    g = cl.groupby(cols).size()
    return int((g * (g - 1) // 2).sum())
n_all = len(cl) * (len(cl) - 1) // 2
blocks = [("No blocking (all pairs)", n_all), ("Same city", block_pairs(["city_n"])),
          ("Same first name and same city", block_pairs(["first_name_n", "city_n"])),
          ("Same first name, city and signup date", block_pairs(["first_name_n", "city_n", "signup_date"]))]
tb = pd.DataFrame(blocks, columns=["blocking key", "pairs to compare"])
tb["share of pairs (%)"] = (100 * tb["pairs to compare"] / n_all).round(3)
print(tb.to_string(index=False))
```
<!--output-->
```text
                         blocking key  pairs to compare  share of pairs (%)
              No blocking (all pairs)          12497500             100.000
                            Same city           1041310               8.332
        Same first name and same city             53153               0.425
Same first name, city and signup date               828               0.007
```

With the narrowest key, we go from more than 12 million pairs to fewer than a thousand, a factor of **15,000**. It remains to **compare** each candidate pair and to decide. We measure the similarity of the **last names** with Jaro-Winkler.

```python
keys = ["first_name_n", "city_n", "signup_date"]
pairs = candidate_pairs(cl, keys)                          # blocking
scores = [JaroWinkler.similarity(cl["last_name_n"][i], cl["last_name_n"][j]) for i, j in pairs]
same_person = [cl["true_id"][i] == cl["true_id"][j] for i, j in pairs]     # truth, for evaluation
```

### 5.3.6 Precision, recall and the review queue

For each similarity threshold, two errors are possible: **wrongly merging** two different people (false positive), or **leaving apart** two records of the same person (false negative). We summarize them with two rates, already met in Volume III for classification:

$$\text{precision} = \frac{\text{pairs rightly merged}}{\text{pairs merged}}, \qquad \text{recall} = \frac{\text{pairs rightly merged}}{\text{true duplicate pairs}}$$

Low precision **destroys** customers (two people melted into one); low recall **leaves** duplicates. Their relative cost decides the threshold. The figure compares two strategies: **broad** blocking (same first name and same city) with the last name as the only clue, then **narrow** blocking, which adds the signup date.

```python hide
def curve(d, cols, thresholds, require_date=False):
    P = candidate_pairs(d, cols)
    a = np.array([p[0] for p in P]); b = np.array([p[1] for p in P])
    s = np.array([JaroWinkler.similarity(d["last_name_n"][i], d["last_name_n"][j]) for i, j in P])
    ok = d["true_id"].to_numpy()[a] == d["true_id"].to_numpy()[b]
    if require_date:
        mm = d["signup_date"].to_numpy()[a] == d["signup_date"].to_numpy()[b]
        s = np.where(mm, s, -1)
    out = []
    for th in thresholds:
        sel = s >= th
        out.append((th, int(sel.sum()), ok[sel].mean() if sel.any() else 1.0, ok[sel].sum() / true_pairs))
    return pd.DataFrame(out, columns=["threshold", "pairs", "precision", "recall"])
thresholds = np.round(np.arange(0.60, 1.001, 0.05), 2)
broad = curve(cl, ["first_name_n", "city_n"], thresholds)
narrow = curve(cl, ["first_name_n", "city_n"], thresholds, require_date=True)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.0))
a1.plot(broad["recall"] * 100, broad["precision"] * 100, "o-", color=style.RED, lw=2, label="last name only (broad blocking)")
a1.plot(narrow["recall"] * 100, narrow["precision"] * 100, "o-", color=style.AQUA, lw=2, label="last name + same signup date")
a1.set_xlabel("recall (%)"); a1.set_ylabel("precision (%)"); a1.set_xlim(55, 102); a1.set_ylim(0, 105)
a1.set_title("Precision and recall by threshold", fontsize=11); a1.legend(loc="center left", fontsize=8.5)
for th in (0.8, 0.95, 1.0):
    r = narrow[narrow["threshold"] == th].iloc[0]
    a1.annotate(f"threshold {th}", (r["recall"] * 100, r["precision"] * 100), textcoords="offset points", xytext=(-6, -16), fontsize=8, ha="right", color=style.INK2)
a2.bar(["all\npairs", "same\ncity", "first name\n+ city", "first name\n+ city\n+ date"], tb["pairs to compare"], color=[style.MUTED, style.ORANGE, style.BLUE, style.AQUA])
a2.set_yscale("log"); a2.set_ylabel("pairs to compare (log scale)"); a2.set_title("What blocking saves", fontsize=11)
for i, v in enumerate(tb["pairs to compare"]):
    a2.text(i, v * 1.25, f"{v:,}", ha="center", fontsize=8.5, color=style.INK2)
a2.set_ylim(300, 6e7); a2.grid(axis="x", visible=False)
fig.tight_layout(); style.save(fig, "ch05-reconciliation-pr.png")
```
<!--output-->
```text
figure: ch05-reconciliation-pr.png
```

![Left, precision-recall curves for the comparison of last names: without the signup date, precision stays very low; with it, it exceeds 99% at 100% recall. Right, number of pairs to compare according to the blocking key, from 12.5 million to 828.](figures/ch05-reconciliation-pr.png)

```python hide-code
print(narrow.assign(precision=(100 * narrow["precision"]).round(1), recall=(100 * narrow["recall"]).round(1)).iloc[[0, 4, 6, 7, 8]].to_string(index=False))
print(broad.assign(precision=(100 * broad["precision"]).round(1), recall=(100 * broad["recall"]).round(1)).iloc[[0, 4, 6, 7, 8]].to_string(index=False))
```
<!--output-->
```text
 threshold  pairs  precision  recall
      0.60    803       99.6   100.0
      0.80    803       99.6   100.0
      0.90    803       99.6   100.0
      0.95    729       99.7    90.9
      1.00    530       99.6    66.0
 threshold  pairs  precision  recall
      0.60   8945        8.9   100.0
      0.80   4445       18.0   100.0
      0.90   3938       20.3   100.0
      0.95   3783       19.2    90.9
      1.00   3338       15.8    66.0
```

Two lessons. **The last name alone is not enough**: many people share a first name, a last name and a city, so precision never gets much above 20%, and even a perfect similarity gives only 15.8%. **The cross-check with the signup date changes everything**: precision rises above 99% **without losing any recall**, as long as the threshold stays reasonable. The lesson is general: a threshold on **one** clue is fragile, a solid decision combines **several independent clues**.

That leaves the choice of threshold. A serious organization uses **three zones** rather than a single threshold: above 0.95, the merge is automatic; below 0.80, the records stay apart; in between, the pair goes to a **review queue** for a human to decide.

```python hide-code
sc = np.array(scores); ok_ = np.array(same_person)
zones = {"automatic merge (≥ 0.95)": sc >= 0.95, "review queue (0.80 to 0.95)": (sc >= 0.80) & (sc < 0.95), "kept apart (< 0.80)": sc < 0.80}
print(pd.DataFrame([(z, int(m.sum()), int(ok_[m].sum())) for z, m in zones.items()], columns=["zone", "pairs", "true duplicates"]).to_string(index=False))
```
<!--output-->
```text
                       zone  pairs  true duplicates
   automatic merge (≥ 0.95)    729              727
review queue (0.80 to 0.95)     74               73
        kept apart (< 0.80)     25                0
```

The review queue contains only **74 pairs** to read (73 of which are true duplicates), against 729 merged automatically: automation handles the obvious, the human the ambiguous. That leaves **three wrong pairs** out of 803 (two in the automatic zone, one in the review queue). They come from **people with the same name who signed up on the same day**, whom the data cannot tell apart. Only a human or another source (the email, a phone number) can separate them.

### 5.3.7 The golden record

Once the duplicates are identified, we build for each person a **golden record** that replaces their multiple records. We must decide, field by field, which value **survives**: this is a **survivorship rule**. Some usual rules: keep the most recent value, the most complete one, or the one from the most reliable source. Here, we keep the **oldest record** and fill its empty fields with those of the other one.

```python hide-code
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
merges = [(i, j) for (i, j), s in zip(pairs, scores) if s >= 0.80]
idx = {k: n for n, k in enumerate(cl.index)}
m = coo_matrix(([1] * len(merges), ([idx[i] for i, _ in merges], [idx[j] for _, j in merges])), shape=(len(cl), len(cl)))
n_comp, group = connected_components(m, directed=False)
cl["group"] = group
golden = cl.sort_values("crm_id").groupby("group").first()
print("records before, golden records after, truth:", (len(cl), len(golden), cl["true_id"].nunique()))
```
<!--output-->
```text
records before, golden records after, truth: (5000, 4198, 4200)
```

Five thousand records become **4,198 people**, against 4,200 in reality: the number of customers goes from a value inflated by 19% to one that is exact to within two records, which correspond to the people with the same name who were wrongly merged. This is the concrete result of reconciliation, and a simple count of the CRM's rows would never have revealed it.

> ✅ **Key takeaways (reconciliation).**
> - The approach is always the same: **normalize**, **block**, **compare**, **decide**, then build a golden record.
> - **Normalization** (case, accents, stop words, abbreviations, sorted words) does most of the work: on our products, from 72.5% to 100% right answers, with no fuzzy measure.
> - Levenshtein and Jaro-Winkler measure **typos**; no measure can tell apart two **people with the same name**.
> - **Blocking** cuts the cost by several orders of magnitude; a key that is too narrow separates duplicates.
> - We evaluate with **precision** and **recall** against a known truth, and we combine **several clues** rather than rely on a single threshold.
> - Three zones (merge, review, keep apart): the machine handles the obvious, the human the uncertain.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 and 5.7 (matching the products, matching the customers) and exercises 5.7 to 5.9.
