## 2.5 ➕ Going further: fuzzy matching and record linkage

> 🧭 **Supplementary section.** It deals with a problem that follows on from everything above: **linking two records that stand for the same thing without being written the same way**. The owner has a customer file (the CRM) in which **the same people appear several times**, and a supplier's catalog that names its products in its own way. Nothing that follows is needed for the rest of the volume; chapter 3 takes up the **reconciliation** of sources, with its thresholds and exception reports.

So far, we have joined tables with **exact** keys: a product number, an order reference. But much data has **no common key**. The CRM recorded the same customer three times, once in capitals, once with the first and last names swapped, once with a typo; the supplier writes "nordic Candle" where the shop writes "Candle nordic". This is called **record linkage**, or **deduplication** when the two files are one and the same. The method combines four ideas: **normalize**, **measure a similarity**, **limit the comparisons** (*blocking*), and **decide** with a threshold.

### 2.5.1 Why exact keys fail

The CRM contains 7,000 rows once its 140 test rows are removed, for 6,000 distinct customers: **one thousand rows are duplicates**. To **judge** the methods of this section, we need to know which rows stand for the same person. In real life, you label a **sample** by hand and evaluate on it; here, the truth file gives us **all** the pairs, which lets us measure exactly. A **true pair** is a couple of CRM rows that stand for the same customer.

```python
import itertools
crm = pd.read_csv("data/crm_customers.csv", dtype=str, keep_default_na=False)
n_total = len(crm)
crm = crm[crm["email"] != "test@example.com"].copy()
crm["crm_id"] = crm["crm_id"].astype(int)
truth_crm = pd.read_csv("data/truth_crm.csv")
groups = crm.merge(truth_crm[["crm_id", "customer_id"]], on="crm_id").groupby("customer_id")["crm_id"].apply(sorted)
true_pairs = {p for g in groups for p in itertools.combinations(g, 2)}
print(len(crm), "rows |", len(true_pairs), "pairs of rows that stand for the same customer")
```
<!--output-->
```text
7000 rows | 1050 pairs of rows that stand for the same customer
```

```python hide
NUM("n_crm", len(crm)); NUM("n_tests_crm", n_total - len(crm)); NUM("n_true", len(true_pairs)); NUM("n_cust_crm", groups.size)
```
<!--output-->
```text
NUM n_crm 7000
NUM n_tests_crm 140
NUM n_true 1050
NUM n_cust_crm 6000
```

So there are 1,050 true pairs to find (a customer recorded three times makes three pairs). The next two functions are the measuring tool for the whole section: `pairs` builds all the pairs of rows that share a key value, and `judge` compares this set with the true pairs. It gives two measures: **precision** (among the pairs proposed, what share is true?) and **recall** (among the true pairs, what share was found?).

```python
def pairs(df, keys):
    out = set()
    for _, g in df.dropna(subset=keys).groupby(keys)["crm_id"]:
        ids = sorted(g)
        if 1 < len(ids) < 100:
            out.update(itertools.combinations(ids, 2))
    return out
def judge(found):
    ok = len(found & true_pairs)
    return {"pairs": len(found), "precision": round(ok / max(1, len(found)), 3), "recall": round(ok / len(true_pairs), 3)}
```

Let us try three **exact** keys, on the text as it is: the email address, the phone number, and the first and last names together.

```python
crm["email_raw"] = crm["email"].replace("", np.nan)
crm["name_raw"] = crm["first_name"] + "|" + crm["last_name"]
for key in ["email_raw", "phone", "name_raw"]:
    print(f"{key:10s}", judge(pairs(crm, [key])))
```
<!--output-->
```text
email_raw  {'pairs': 425, 'precision': 0.993, 'recall': 0.402}
phone      {'pairs': 211, 'precision': 1.0, 'recall': 0.201}
name_raw   {'pairs': 192, 'precision': 0.979, 'recall': 0.179}
```

```python hide
r_email = judge(pairs(crm, ["email_raw"])); r_phone = judge(pairs(crm, ["phone"])); r_name = judge(pairs(crm, ["name_raw"]))
NUM("rec_email_raw", r_email["recall"] * 100); NUM("rec_phone_raw", r_phone["recall"] * 100); NUM("rec_name_raw", r_name["recall"] * 100)
NUM("pre_email_raw", r_email["precision"] * 100)
```
<!--output-->
```text
NUM rec_email_raw 40.2
NUM rec_phone_raw 20.1
NUM rec_name_raw 17.9
NUM pre_email_raw 99.3
```

Exact keys are **very precise** (almost all the pairs proposed are true: 99.3% for the email) but their **recall is poor**: 40% of the true pairs for the email, 20% for the phone, 18% for the name. Strict equality misses everything that is written **slightly** differently. This is the first lesson: an exact key gives few **false positives** and many **false negatives**.

### 2.5.2 Normalize first

The first improvement is the least glamorous and the most profitable: **bring each field to a canonical form** before comparing. For text, we already have `text_key` (2.1.6). We have to add a few features specific to this file: **mojibake** (a UTF-8 text read with the wrong encoding, `SorbertÃ©` instead of `Sorberté`), which the `ftfy` library repairs; **cities** written in six ways, one of them **in Arabic** (`المدينة أ` means "City A"); the **phone number**, which we reduce to its last nine digits (the prefixes and separators vary); and the **birth year**, extracted from a date written in four formats (and ignored if it is impossible).

```python
import ftfy
LETTERS = "أبتثجحخدذرزسشصضطظعغف"
def city_key(s):
    s = s.strip()
    if s.startswith("المدينة"):
        return "city " + chr(97 + LETTERS.index(s.split()[-1]))
    return re.sub(r"^cty", "city", text_key(s))
crm["email_norm"] = crm["email"].str.strip().str.lower().replace("", np.nan)
crm["phone_norm"] = crm["phone"].str.replace(r"\D", "", regex=True).str[-9:]
crm["full_name"] = (crm["first_name"] + " " + crm["last_name"]).map(lambda s: text_key(ftfy.fix_text(s)))
crm["sorted_name"] = crm["full_name"].str.split().map(lambda t: " ".join(sorted(t)))
crm["city_norm"] = crm["city"].map(city_key)
crm["birth_year"] = pd.to_numeric(crm["birth_date"].str.extract(r"(\d{4})")[0]).where(lambda a: a.between(1920, 2010))
print("distinct cities:", crm["city"].nunique(), "->", crm["city_norm"].nunique(), "| usable birth years:", int(crm["birth_year"].notna().sum()))
```
<!--output-->
```text
distinct cities: 119 -> 20 | usable birth years: 6960
```

```python hide
n_city_before = crm["city"].nunique(); n_city_after = crm["city_norm"].nunique()
NUM("n_city_before", n_city_before); NUM("n_city_after", n_city_after); NUM("n_year_ok", crm["birth_year"].notna().sum()); NUM("share_year_ok", crm["birth_year"].notna().mean() * 100)
r_en = judge(pairs(crm, ["email_norm"])); r_pn = judge(pairs(crm, ["phone_norm"]))
NUM("rec_email_norm", r_en["recall"] * 100); NUM("pre_email_norm", r_en["precision"] * 100); NUM("rec_phone_norm", r_pn["recall"] * 100); NUM("pre_phone_norm", r_pn["precision"] * 100)
```
<!--output-->
```text
NUM n_city_before 119
NUM n_city_after 20
NUM n_year_ok 6960
NUM share_year_ok 99.42857142857143
NUM rec_email_norm 66.10000000000001
NUM pre_email_norm 99.4
NUM rec_phone_norm 100.0
NUM pre_phone_norm 100.0
```

The 119 spellings of cities come down to 20 cities, those of the file; 99.4% of the rows have a usable birth year. Let us see the effect on the exact keys.

```python
for key in ["email_norm", "phone_norm"]:
    print(f"{key:10s}", judge(pairs(crm, [key])))
```
<!--output-->
```text
email_norm {'pairs': 698, 'precision': 0.994, 'recall': 0.661}
phone_norm {'pairs': 1050, 'precision': 1.0, 'recall': 1.0}
```

The gain is spectacular for the phone: once reduced to nine digits, it finds **100%** of the true pairs with a precision of 100%, whereas the normalized email finds only 66% of them (it misses the rows whose email is absent or badly written). Here is a case where **normalization is enough** and fuzzy matching would be superfluous: it is the very first thing to try. Our phone number was made intact (it only went through changes of **form**); **in real life, a number changes, is missing, or is shared by a household**, and you do not rely on it alone.

To learn the general method, let us therefore place ourselves in a **frequent** situation: the phone number is **not available** (the file to be linked does not contain it, or data minimization forbids it: chapter 5). Only the name, the email, the city, and the birth year are left, and we need a **measure of similarity**. The phone number will serve as an **independent second opinion** to check the result (2.5.5).

### 2.5.3 Measuring a similarity

Two texts are **similar** if it takes few changes to go from one to the other. The basic measure is the **Levenshtein distance**: the minimum number of elementary operations (insert, delete, or replace **one letter**) needed to turn one word into the other. It is computed with a small table: the cell `(i, j)` contains the distance between the first `i` letters of the first word and the first `j` letters of the second, with the rule

$$d(i,j)=\min\big(d(i-1,j)+1,\;d(i,j-1)+1,\;d(i-1,j-1)+c\big),\qquad c=\begin{cases}0&\text{if the letters are equal}\\1&\text{otherwise.}\end{cases}$$

Let us take two spellings of an invented name, `tavel` and `tavle` (two letters swapped).

```python hide-code
from rapidfuzz.distance import Levenshtein
a, b = "tavel", "tavle"
d = np.zeros((len(a) + 1, len(b) + 1), int)
d[:, 0], d[0, :] = range(len(a) + 1), range(len(b) + 1)
for i in range(1, len(a) + 1):
    for j in range(1, len(b) + 1):
        d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
print(pd.DataFrame(d, index=["∅"] + list(a), columns=["∅"] + list(b)).to_string())
```
<!--output-->
```text
   ∅  t  a  v  l  e
∅  0  1  2  3  4  5
t  1  0  1  2  3  4
a  2  1  0  1  2  3
v  3  2  1  0  1  2
e  4  3  2  1  1  1
l  5  4  3  2  1  2
```

```python hide
assert d[-1, -1] == Levenshtein.distance(a, b)
NUM("lev_tavel", d[-1, -1])
```
<!--output-->
```text
NUM lev_tavel 2
```

The last cell gives the distance: 2. Swapping two letters costs **two** operations (two replacements), whereas a human sees **a single** typo: some variants of the distance (Damerau-Levenshtein) count a swap as one. The distance is turned into a **similarity** between 0 and 100 by relating it to the length: similarity = 100 × (1 − distance / maximum length).

Three other measures complete the toolbox, because none suits every case:

- the **Jaro-Winkler** similarity: designed for **typos in a name**; it rewards **letters in common at roughly the same place** and gives a **bonus to identical beginnings** (a typo in the middle of a name costs less than one at the start);
- the **`token_set_ratio`** of `rapidfuzz`: compares **sets of words**, **ignoring the order** and the extra words: suited to swapped names and to descriptions that add a word;
- the comparison of **initials**: "M. Dormar" probably stands for "Mirelo Dormar".

The simple `ratio` of `rapidfuzz`, a close relative of the Levenshtein similarity (it counts only insertions and deletions), serves as a reference.

```python
from rapidfuzz import fuzz
import jellyfish
cases = [("mirelo dormar", "mirelo dormra"), ("mirelo dormar", "dormar mirelo"), ("mirelo dormar", "m dormar"), ("mirelo dormar", "talina kelmar")]
tab = pd.DataFrame([(x, y, round(fuzz.ratio(x, y)), round(jellyfish.jaro_winkler_similarity(x, y) * 100), round(fuzz.token_set_ratio(x, y))) for x, y in cases],
                   columns=["text 1", "text 2", "ratio", "jaro-winkler", "token_set"])
print(tab.to_string(index=False))
```
<!--output-->
```text
       text 1        text 2  ratio  jaro-winkler  token_set
mirelo dormar mirelo dormra     92            98         92
mirelo dormar dormar mirelo     46            62        100
mirelo dormar      m dormar     76            77         86
mirelo dormar talina kelmar     46            55         38
```

```python hide
NUM("tok_swap", tab.loc[1, "token_set"]); NUM("ratio_swap", tab.loc[1, "ratio"]); NUM("tok_other", tab.loc[3, "token_set"]); NUM("tok_initial", tab.loc[2, "token_set"]); NUM("ratio_typo", tab.loc[0, "ratio"])
```
<!--output-->
```text
NUM tok_swap 100
NUM ratio_swap 46
NUM tok_other 38
NUM tok_initial 86
NUM ratio_typo 92
```

The table shows why you choose the measure **according to the defect you expect**: a typo keeps a high similarity with every measure (92 for the simple ratio); the **swap** of first and last names gives a poor ratio (46) but a **perfect** `token_set_ratio` (100); the initial gives 86, a little less; two different people are at 38. For our data, where the defects are of these three kinds, we will take `token_set_ratio` on the **sorted** words of the name.

### 2.5.4 Limiting the comparisons: blocking

Comparing all the rows of the CRM two by two becomes impossible at a large scale: for 7,000 rows, there are **24,496,500 pairs**. Even at a thousand comparisons per second, it would take almost seven hours. **Blocking** means comparing only **plausible** pairs: those that share a **coarse** and **reliable** value (a blocking key). Here, the **normalized city** and the **birth year**: two rows that stand for the same person almost always have these two values in common.

```python
block = pairs(crm, ["city_norm", "birth_year"])
n_pairs = len(crm) * (len(crm) - 1) // 2
print("pairs to compare:", len(block), "out of", n_pairs, "| share kept:", round(len(block) / n_pairs * 100, 2), "%")
print("blocking:", judge(block))
```
<!--output-->
```text
pairs to compare: 42538 out of 24496500 | share kept: 0.17 %
blocking: {'pairs': 42538, 'precision': 0.024, 'recall': 0.984}
```

```python hide
n_pairs_tot = len(crm) * (len(crm) - 1) // 2
rb = judge(block)
NUM("n_pairs_total", n_pairs_tot); NUM("n_block", len(block)); NUM("share_block", len(block) / n_pairs_tot * 100); NUM("rec_block", rb["recall"] * 100)
NUM("reduction", n_pairs_tot / len(block))
```
<!--output-->
```text
NUM n_pairs_total 24496500
NUM n_block 42538
NUM share_block 0.17364929683832384
NUM rec_block 98.4
NUM reduction 575.8733367812309
```

Blocking divides the number of comparisons by **576**: from 24,496,500 to 42,538 pairs (0.17% of the total). There is a price: the **recall** of the blocking, 98.4%, is an **upper limit** for everything that follows; a true pair that does not share **both** the city and the birth year is never compared (for example if the year is missing or impossible). The choice of the key is a trade-off between speed and recall; you **measure** it, you do not guess it. In practice, people often make **several passes** with different blocking keys (city and year; then email; then the first letters of the name) and take all the pairs found together.

### 2.5.5 One score, three zones

For each pair in the block, we compute a **score** that combines the available clues: the similarity of the names (weighted 60%) and that of the local part of the email, before the `@` (40%), when both emails are present. If one of the two is missing, we can rely only on the name, and we **penalize** the score slightly (90% of the name similarity): fewer clues, less certainty. These weights are **choices**, which could be tuned on a labeled sample.

```python
rec = crm.set_index("crm_id")[["sorted_name", "email_norm"]].to_dict("index")
def local(m): return m.split("@")[0] if isinstance(m, str) else None
def score_pair(a, b):
    name = fuzz.token_set_ratio(rec[a]["sorted_name"], rec[b]["sorted_name"])
    lx, ly = local(rec[a]["email_norm"]), local(rec[b]["email_norm"])
    if lx is None or ly is None:
        return name, np.nan, 0.9 * name
    email = fuzz.ratio(lx, ly)
    return name, email, 0.6 * name + 0.4 * email
S = pd.DataFrame([(a, b, *score_pair(a, b)) for a, b in sorted(block)], columns=["a", "b", "name", "email", "score"])
S["is_true"] = [(a, b) in true_pairs for a, b in zip(S["a"], S["b"])]
print(S.groupby("is_true")["score"].describe()[["count", "mean", "min", "50%", "max"]].round(1).to_string())
```
<!--output-->
```text
           count  mean   min   50%    max
is_true                                  
False    41505.0  36.5   6.9  35.7   92.9
True      1033.0  95.3  60.0  97.9  100.0
```

```python hide
sv = S[S["is_true"]]["score"]; sf = S[~S["is_true"]]["score"]
NUM("score_true_mean", sv.mean()); NUM("score_false_mean", sf.mean()); NUM("score_false_max", sf.max()); NUM("score_true_min", sv.min()); NUM("n_true_block", len(sv)); NUM("score_true_med", sv.median())
```
<!--output-->
```text
NUM score_true_mean 95.28489071829935
NUM score_false_mean 36.45525135942646
NUM score_false_max 92.85714285714286
NUM score_true_min 59.99999999999999
NUM n_true_block 1033
NUM score_true_med 97.93103448275862
```

The two populations are **well separated**: the true pairs have a median score of 98 and a mean of 95; the false pairs (two different people from the same city, born the same year) have a mean of 36. Yet they **overlap** in an intermediate zone: the worst false pair reaches 93, the weakest true pair 60. It is this overlap that calls for a decision with **three zones** rather than two: **accept** automatically above a high threshold, **reject** below a low threshold, and send the **gray zone** to a **manual review**.

```python hide
fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.0))
ax[0].hist(sf, bins=np.arange(0, 101, 5), color=MUTED, alpha=0.8, label="false pairs")
ax[0].hist(sv, bins=np.arange(0, 101, 5), color=BLUE, alpha=0.85, label="true pairs")
ax[0].set_yscale("log"); ax[0].axvline(70, color=ORANGE, lw=1.2); ax[0].axvline(85, color=RED, lw=1.2)
ax[0].set_xlabel("score"); ax[0].set_ylabel("number of pairs (log scale)"); ax[0].set_ylim(0.6, 5e5); ax[0].legend(fontsize=7, loc="upper left"); ax[0].set_title("Distribution of the score", loc="left")
ts = np.arange(50, 101, 2)
pr = [((S["score"] >= t) & S["is_true"]).sum() / max(1, (S["score"] >= t).sum()) for t in ts]
rp = [((S["score"] >= t) & S["is_true"]).sum() / len(true_pairs) for t in ts]
ax[1].plot(ts, pr, color=BLUE, label="precision"); ax[1].plot(ts, rp, color=ORANGE, label="recall")
ax[1].axvline(70, color=ORANGE, lw=1.2, ls=":"); ax[1].axvline(85, color=RED, lw=1.2, ls=":")
ax[1].set_xlabel("score threshold"); ax[1].set_ylim(0, 1.02); ax[1].legend(fontsize=7); ax[1].set_title("Precision and recall by threshold", loc="left")
save(fig, "ch02-matching-scores.png")
```
<!--output-->
```text
figure: ch02-matching-scores.png
```

![On the left, distribution of the score of the pairs compared after blocking (logarithmic scale): the false pairs number in the tens of thousands, with low scores; the true pairs form a small group with high scores. On the right, precision and recall as a function of the threshold. The vertical lines mark the thresholds 70 and 85.](figures/ch02-matching-scores.png)

Let us choose two thresholds: **85** for automatic acceptance and **70** for the lower limit of the manual review. We count what each zone produces, and judge against the true pairs.

```python
auto = S[S["score"] >= 85]
gray = S[(S["score"] >= 70) & (S["score"] < 85)]
print("accepted :", len(auto), "| precision:", round(auto["is_true"].mean(), 3), "| overall recall:", round(auto["is_true"].sum() / len(true_pairs), 3))
print("to review:", len(gray), "| share of true pairs:", round(gray["is_true"].mean(), 3))
print("recall if the manual review decides correctly:", round((auto["is_true"].sum() + gray["is_true"].sum()) / len(true_pairs), 3))
```
<!--output-->
```text
accepted : 975 | precision: 0.998 | overall recall: 0.927
to review: 136 | share of true pairs: 0.397
recall if the manual review decides correctly: 0.978
```

```python hide
NUM("n_auto", len(auto)); NUM("pre_auto", auto["is_true"].mean() * 100); NUM("rec_auto", auto["is_true"].sum() / len(true_pairs) * 100); NUM("n_gray", len(gray)); NUM("share_gray_true", gray["is_true"].mean() * 100)
NUM("rec_review", (auto["is_true"].sum() + gray["is_true"].sum()) / len(true_pairs) * 100); NUM("n_false_auto", (~auto["is_true"]).sum())
NUM("n_gray_true", gray["is_true"].sum()); NUM("n_gray_false", (~gray["is_true"]).sum())
NUM("n_true_not_compared", len(true_pairs - block)); NUM("n_true_below_70", (S["is_true"] & (S["score"] < 70)).sum())
```
<!--output-->
```text
NUM n_auto 975
NUM pre_auto 99.7948717948718
NUM rec_auto 92.66666666666666
NUM n_gray 136
NUM share_gray_true 39.705882352941174
NUM rec_review 97.80952380952381
NUM n_false_auto 2
NUM n_gray_true 54
NUM n_gray_false 82
NUM n_true_not_compared 17
NUM n_true_below_70 6
```

The **automatic** zone proposes only 975 pairs, of which **99.8%** are true (only 2 are false): they can be merged without rereading. It finds 93% of the true pairs. The **gray zone** has 136 pairs, of which 54 are true and 82 false: at the limit of human judgment, and that is precisely why they are **submitted to a human** rather than to a threshold. If the manual review decides correctly, recall rises to 98%: of the 23 pairs still missing, 17 were never compared (the blocking set them aside) and 6 have a score below 70.

In real life, you do not have the true pairs. But you can **audit** with an **independent second clue**, here the phone number that we kept aside: among the pairs with a high score (80 and up, a threshold taken in the middle of the gray zone), how many also share the same number?

```python
phone = crm.set_index("crm_id")["phone_norm"]
S["same_phone"] = [phone[a] == phone[b] for a, b in zip(S["a"], S["b"])]
print(pd.crosstab(S["score"] >= 80, S["same_phone"], rownames=["score ≥ 80"], colnames=["same phone"]).to_string())
```
<!--output-->
```text
same phone  False  True 
score ≥ 80              
False       41496     39
True            9    994
```

```python hide
ct = pd.crosstab(S["score"] >= 80, S["same_phone"])
NUM("acc_phone_yes", ct.loc[True, True]); NUM("acc_phone_no", ct.loc[True, False]); NUM("rej_phone_yes", ct.loc[False, True]); NUM("rej_phone_no", ct.loc[False, False])
NUM("acc_phone_share", ct.loc[True, True] / ct.loc[True].sum() * 100); NUM("acc_phone_total", ct.loc[True].sum())
```
<!--output-->
```text
NUM acc_phone_yes 994
NUM acc_phone_no 9
NUM rej_phone_yes 39
NUM rej_phone_no 41496
NUM acc_phone_share 99.10269192422732
NUM acc_phone_total 1003
```

Among the pairs with a score of at least 80, **994 out of 1,003** share the same number (99.1%), while only 39 pairs with a **lower** score share it too. The two opinions almost always **agree**, which strengthens confidence without ever proving anything: this is a **cross-check with an independent clue**.

> 💡 **Intuition.** A matching score is **not a probability**: 85 does not mean "an 85% chance of being the same customer". It is a **ranking** of the pairs, from the most likely to the least likely. The **threshold** turns this ranking into a decision, and it is **the decision, not the score, that you have to measure** (precision, recall, review workload).

### 2.5.6 The cost of errors decides the threshold

A threshold is neither good nor bad: it depends on **what each error costs**. Two errors are possible: merging two **different** people (a **false positive**: two purchase histories are mixed, someone is written to under another person's name) and **missing** a duplicate (a **false negative**: the same person is counted twice and receives two letters). They are not equally serious, and how serious depends on the use. Let us compute the **total cost** under three cost assumptions, sweeping the threshold (the calculation, a simple weighted sum of false positives and false negatives, is done again in exercise 2.14 of the workbook).

```python hide-code
def cost(threshold, c_false_pos, c_false_neg):
    sel = S["score"] >= threshold
    fp = int((sel & ~S["is_true"]).sum())
    fn = len(true_pairs) - int((sel & S["is_true"]).sum())
    return c_false_pos * fp + c_false_neg * fn
thresholds = range(50, 101, 5)
for name, cfp, cfn in [("equal costs", 1, 1), ("wrong merge 10 times worse", 10, 1), ("missed duplicate 10 times worse", 1, 10)]:
    costs = {t: cost(t, cfp, cfn) for t in thresholds}
    best = min(costs, key=costs.get)
    print(f"{name:35s} optimal threshold: {best} (cost {costs[best]})")
```
<!--output-->
```text
equal costs                         optimal threshold: 75 (cost 55)
wrong merge 10 times worse          optimal threshold: 85 (cost 97)
missed duplicate 10 times worse     optimal threshold: 75 (cost 262)
```

```python hide
cc = {}
for name, cfp, cfn in [("equal", 1, 1), ("fp", 10, 1), ("fn", 1, 10)]:
    costs = {t: cost(t, cfp, cfn) for t in thresholds}; cc[name] = min(costs, key=costs.get)
NUM("threshold_equal", cc["equal"]); NUM("threshold_fp", cc["fp"]); NUM("threshold_fn", cc["fn"])
```
<!--output-->
```text
NUM threshold_equal 75
NUM threshold_fp 85
NUM threshold_fn 75
```

With equal costs, the optimal threshold is **75**; when a **wrong merge is ten times worse** than a missed duplicate (for example because the merge deletes the history), it rises to **85**: you accept less and leave more duplicates; when it is a **missed duplicate that is ten times worse** (an expensive letter sent twice), it is **75** (on a grid of thresholds in steps of five: a finer sweep would shift these optima a little). The practical conclusion: **you do not choose a threshold "in itself"**, you choose it **with the person who bears the consequences**, and you **write down** why.

One last rule, the most important: **never overwrite the original data**. You do not merge by deleting rows: you build a **lookup table** (`crm_id` → `unique_customer_id`) with the score and the decision, which you can reread, correct, and **undo**. A wrong merge without a trace cannot be repaired; a traced merge is undone in one line.

### 2.5.7 Matching the supplier's catalog

The same reasoning applies to the supplier's catalog: link each of its rows to the corresponding product of the shop. Here the most reliable information is not in the text: it is the **purchase price** (to within a few percent). For each row of the catalog, we look, **within the same product family**, for the product whose name is the most similar and whose purchase cost is close, by combining the two clues: from the name similarity we subtract a **penalty proportional to the price gap**. The code (a loop over the rows of the catalog, one name similarity per candidate, one price gap per candidate) is stored in `build/tools_ch02.py` and done again step by step in the workbook (application 2.10); only its result interests us here.

```python hide-code
cat = pd.read_csv("data/supplier_catalog.csv")
cat["key"] = cat["description"].map(text_key); cat["fam"] = cat["family"].map(text_key)
products["fam"] = products["category"].map(text_key)
res = []
for r in cat.itertuples():
    cand = products[products["fam"] == r.fam]
    name = cand["name_key"].map(lambda x: max(fuzz.token_sort_ratio(r.key, x), fuzz.ratio(r.key, x)))
    gap = (r.purchase_price_before_tax / cand["purchase_cost"] - 1).abs()
    i = (name - 100 * gap).idxmax()
    res.append((r.supplier_code, cand.loc[i, "product_id"], name[i], gap[i], cand.loc[name.idxmax(), "product_id"]))
R = pd.DataFrame(res, columns=["supplier_code", "product_id", "similarity", "price_gap", "id_name_only"])
R["accepted"] = (R["similarity"] >= 70) & (R["price_gap"] <= 0.035)
print("catalog rows:", len(R), "| accepted:", int(R["accepted"].sum()), "| rejected:", int((~R["accepted"]).sum()))
```
<!--output-->
```text
catalog rows: 118 | accepted: 108 | rejected: 10
```

We accept a match if the name similarity is **at least 70** **and** if the price gap does not exceed **3.5%** (the catalog was made with a gap of ±3% on the purchase cost: the threshold was chosen **with** this information, the way you would agree on a tolerance with the supplier). Let us judge the result with the truth.

```python
tp = pd.read_csv("data/truth_products.csv").rename(columns={"product_id": "true_id"})
J = R.merge(tp, on="supplier_code", validate="1:1")
real_products = J[J["true_id"] != -1]
print("catalog products that exist at the shop:", len(real_products), "| new items:", int((J["true_id"] == -1).sum()))
print("new items correctly rejected:", int((~J.loc[J["true_id"] == -1, "accepted"]).sum()))
print("correct matches with name and price:", int((real_products["product_id"] == real_products["true_id"]).sum()), "| with the name alone:", int((real_products["id_name_only"] == real_products["true_id"]).sum()))
```
<!--output-->
```text
catalog products that exist at the shop: 108 | new items: 10
new items correctly rejected: 10
correct matches with name and price: 107 | with the name alone: 58
```

```python hide
NUM("n_cat", len(R)); NUM("n_cat_acc", R["accepted"].sum()); NUM("n_cat_real", len(real_products)); NUM("n_cat_new", (J["true_id"] == -1).sum())
NUM("n_cat_rej_ok", (~J.loc[J["true_id"] == -1, "accepted"]).sum()); NUM("n_good_np", (real_products["product_id"] == real_products["true_id"]).sum()); NUM("n_good_name", (real_products["id_name_only"] == real_products["true_id"]).sum())
wrong = real_products[real_products["product_id"] != real_products["true_id"]]
NUM("n_wrong_np", len(wrong)); NUM("id_chosen", wrong["product_id"].iloc[0]); NUM("id_true_w", wrong["true_id"].iloc[0])
NUM("share_good_name", (real_products["id_name_only"] == real_products["true_id"]).mean() * 100); NUM("share_good_np", (real_products["product_id"] == real_products["true_id"]).mean() * 100)
```
<!--output-->
```text
NUM n_cat 118
NUM n_cat_acc 108
NUM n_cat_real 108
NUM n_cat_new 10
NUM n_cat_rej_ok 10
NUM n_good_np 107
NUM n_good_name 58
NUM n_wrong_np 1
NUM id_chosen 62
NUM id_true_w 72
NUM share_good_name 53.70370370370371
NUM share_good_np 99.07407407407408
```

The 108 rows accepted are exactly the 108 products that exist at the shop; the supplier's 10 **new items** (which have no equivalent) are all **rejected** (10 out of 10). The price made the difference: with the **name alone**, only 58 matches out of 108 (54%) are correct, because each name is carried by two products; with the **name and the price**, 107 out of 108 (99%). The only failure (1 row) is product 62 matched instead of product 72: **the two products are indistinguishable** (same name, same purchase cost), as we saw in 2.2.5. No method, human or automatic, could decide without one more piece of information (an item number, a date of entry in the catalog). **Knowing that you cannot decide is a result.**

> ✅ **Key takeaways.**
> - An **exact** key has good precision and poor recall; **normalizing** (case, accents, spaces, mojibake, digits only) is the first gain, and often enough.
> - A **similarity** is measured by a distance (Levenshtein), a similarity (Jaro-Winkler), or a comparison of **sets of words** (`token_set_ratio`): choose according to the **expected defect** (typo, swap, initial).
> - **Blocking** reduces the comparisons by several orders of magnitude; its recall caps that of everything else.
> - Decide with **three zones**: accept, **manual review**, reject; the threshold is chosen according to the **cost of the two errors**, with the people who bear the consequences.
> - A score is not a probability; measure the **decision** (precision, recall) and **audit** with an independent clue.
> - **Do not delete**: keep a traced lookup table. And when two objects are **indistinguishable**, write it down.

> 📒 **Practice.** Workbook, chapter 2: applications 2.9 and 2.10, exercises 2.13 and 2.14.
