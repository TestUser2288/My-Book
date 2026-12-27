## 2.4 ➕ Text mining, embeddings, sentiment, morphologically rich languages

> 🧭 **Optional section.** It extends the three previous ones with four common uses, in the order in which companies meet them: **exploring** a corpus (which topics?), **searching by meaning**, **measuring sentiment**, and remembering that **not all languages can be tokenized like English**. In each case, we keep the same discipline: a simple baseline, a measurement, an honest conclusion.

### 2.4.1 Exploring a corpus: count, then discover topics

**Text mining** consists in extracting information from a large set of texts without reading every document. The first step is almost always the same: **count**, after removing the stop words and the words too frequent to be informative.

```python hide
STOP = ["the", "an", "and", "is", "it", "in", "to", "of", "for", "was", "were", "are", "be", "my", "me", "them", "they", "this", "that", "than", "with",
        "at", "on", "by", "from", "very", "really", "frankly", "honestly", "overall", "not", "no", "nothing", "any", "all", "but", "what", "would", "will",
        "did", "does", "don't", "so", "more", "good", "well"]
long_ = reviews[reviews["text"].str.split().str.len() > 3]
sample = long_.sample(3000, random_state=0)
```

```python
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer

tfidf = TfidfVectorizer(min_df=5, max_df=0.3, stop_words=STOP, token_pattern=r"[a-zàâçéèêëîïôûùüÿœ]{3,}")
X = tfidf.fit_transform(sample["text"])                       # 3,000 reviews x a few hundred words
nmf = NMF(5, random_state=0, init="nndsvd", max_iter=500).fit(X)
words = np.array(tfidf.get_feature_names_out())
for k, c in enumerate(nmf.components_):
    print(f"topic {k + 1}:", ", ".join(words[np.argsort(-c)[:6]]))
```
<!--output-->
```text
topic 1: price, quality, about, average, decent, item
topic 2: service, customer, two, days, replied, after
topic 3: delivery, week, took, fine, fast, slow
topic 4: received, parcel, within, time, announced, standard
topic 5: expensive, cheap, nor, neither, packaging, simple
```

**Non-negative matrix factorization** (NMF) writes the document × word matrix $X$ as a product $X\approx WH$ of two matrices with **non-negative** coefficients: $H$ (topic × word) says which words define each topic, $W$ (document × topic) says how much of each topic a document contains. Non-negativity forces the topics to be **additions** of words, which makes them readable. **Latent Dirichlet allocation** (LDA) is its probabilistic cousin: each document is a mixture of topics, each topic a distribution over words, and the algorithm infers these mixtures.

What do we find? The topics are **partly interpretable**: the second gathers the words of customer service, the third those of delivery. But the others are mixtures: the first combines price and quality, the last combines price ("expensive", "cheap") and packaging. A number makes this objective: the **adjusted Rand index** (ARI) compares two partitions of the same documents (1 for identical partitions, 0 for an agreement due to chance). Let us compare the dominant topic of each review with the **main topic** that the generator gave it:

```python hide
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import adjusted_rand_score

ari_nmf = adjusted_rand_score(sample["topic"], nmf.transform(X).argmax(1))
cv = CountVectorizer(min_df=5, max_df=0.3, stop_words=STOP, token_pattern=r"[a-zàâçéèêëîïôûùüÿœ]{3,}")
Xc = cv.fit_transform(sample["text"])
lda = LatentDirichletAllocation(5, random_state=0, max_iter=20, learning_method="batch").fit(Xc)
ari_lda = adjusted_rand_score(sample["topic"], lda.transform(Xc).argmax(1))
km = KMeans(5, n_init=10, random_state=0).fit(Emb[sample.index])
ari_km = adjusted_rand_score(sample["topic"], km.labels_)
NUM("ari_nmf", ari_nmf); NUM("ari_lda", ari_lda); NUM("ari_km", ari_km)
```
<!--output-->
```text
NUM ari_nmf 0.1767860630079448
NUM ari_lda 0.05721644791695903
NUM ari_km 0.32293204187030683
```

```python hide-code
print(pd.DataFrame({"method": ["NMF on TF-IDF", "LDA on counts", "k-means on MiniLM embeddings"], "ARI with the main topic": [ari_nmf, ari_lda, ari_km]}).round(2).to_string(index=False))
```
<!--output-->
```text
                      method  ARI with the main topic
               NMF on TF-IDF                     0.18
               LDA on counts                     0.06
k-means on MiniLM embeddings                     0.32
```

The two word-counting methods have a **low** ARI (0.18 and 0.06). The sentence embeddings do better (0.32), but they too are far from 1: no method really recovers the main topic. This does not mean that they "fail": a review in our corpus **mixes several topics** ("Fast, the delivery? Not really. Poor packaging, damaged product."), and the main topic is a label of the generator. Unsupervised methods discover a structure, which is not necessarily the one we expect.

> ⚠️ **Discovered topics require a human reading.** The number of topics is chosen (5 here, arbitrarily), the results change with the seed, the stop words and the thresholds, and a "topic" may be only an artifact (a writing style, a polite formula). We use them to **explore**, never as a truth: when reliable labels are needed, we label a sample by hand and switch to supervised learning.

### 2.4.2 Searching by meaning

**Semantic search** compares a query with documents no longer by the words they share but by the closeness of their **sentence vectors**: we encode each document once, we encode the query, we rank by cosine similarity (section 2.1.3). The expected benefit: a query such as "nobody answered my messages" finds a review that says "customer service never replies", without a single word in common.

On our 8,000 reviews, we compare the TF-IDF of section 2.1 and the MiniLM embeddings already computed in section 2.2. To judge, we wrote **15 queries** (3 wordings per topic: delivery, quality, price, service, packaging); a review is **relevant** if it is negative (rating ≤ 2) and its main topic is that of the query. We measure the **precision at 5**: among the first 5 results, the share of relevant ones.

```python
tfidf_all = TfidfVectorizer(min_df=2)
X_all = tfidf_all.fit_transform(reviews["text"])
def ranking(query, method):
    if method == "tfidf":
        return np.argsort(-(X_all @ tfidf_all.transform([query]).T).toarray()[:, 0])
    return np.argsort(-(Emb @ st.encode([query], normalize_embeddings=True)[0]))
```

```python hide
rows = []
for tp, qs in tools.QUERIES.items():
    rel_strict = set(np.where((reviews["topic"] == tp) & (reviews["rating"] <= 2))[0])
    rel_topic = set(np.where(reviews["topic"] == tp)[0])
    for q in qs:
        r = {m: ranking(q, m) for m in ("tfidf", "minilm")}
        rows.append((tp, q, *[tools.precision_at_k(r[m], rel_strict, 5) for m in ("tfidf", "minilm")], *[tools.precision_at_k(r[m], rel_topic, 5) for m in ("tfidf", "minilm")]))
res = pd.DataFrame(rows, columns=["topic", "query", "tfidf_strict", "minilm_strict", "tfidf_topic", "minilm_topic"])
for c in ["tfidf_strict", "minilm_strict", "tfidf_topic", "minilm_topic"]:
    NUM("p5_" + c, res[c].mean())
NUM("n_queries", len(res))
NUM("n_minilm_wins", int((res["minilm_strict"] > res["tfidf_strict"]).sum())); NUM("n_tfidf_wins", int((res["minilm_strict"] < res["tfidf_strict"]).sum()))
gap = res["minilm_strict"] - res["tfidf_strict"]
NUM("gap_mean", gap.mean()); NUM("gap_se", gap.std(ddof=1) / np.sqrt(len(gap)))
```
<!--output-->
```text
NUM p5_tfidf_strict 0.6133333333333333
NUM p5_minilm_strict 0.7200000000000001
NUM p5_tfidf_topic 0.7333333333333333
NUM p5_minilm_topic 0.84
NUM n_queries 15
NUM n_minilm_wins 6
NUM n_tfidf_wins 4
NUM gap_mean 0.1066666666666667
NUM gap_se 0.09333333333333334
```

```python hide-code
print(res.groupby("topic")[["tfidf_strict", "minilm_strict", "tfidf_topic", "minilm_topic"]].mean().round(2).rename(columns={
    "tfidf_strict": "TF-IDF (topic + negative)", "minilm_strict": "MiniLM (topic + negative)", "tfidf_topic": "TF-IDF (topic only)", "minilm_topic": "MiniLM (topic only)"}).to_string())
```
<!--output-->
```text
           TF-IDF (topic + negative)  MiniLM (topic + negative)  TF-IDF (topic only)  MiniLM (topic only)
topic                                                                                                    
delivery                        0.73                       0.67                 0.93                 0.93
packaging                       0.87                       0.60                 0.87                 0.67
price                           0.80                       0.93                 0.87                 1.00
quality                         0.07                       0.53                 0.33                 0.60
service                         0.60                       0.87                 0.67                 1.00
```

A few concrete results show what the embeddings return, and why the measurement is trickier than it looks:

```python hide-code
for q in ["The product is damaged and of poor quality", "My parcel took weeks to arrive"]:
    print(f"Query: {q}")
    for j in ranking(q, "minilm")[:3]:
        print(f"   topic = {reviews['topic'][j]:<9} rating = {reviews['rating'][j]}   {reviews['text'][j][:78]}")
```
<!--output-->
```text
Query: The product is damaged and of poor quality
   topic = packaging rating = 1   Poor packaging, damaged product.
   topic = packaging rating = 2   Poor packaging, damaged product.
   topic = packaging rating = 2   Poor packaging, damaged product.
Query: My parcel took weeks to arrive
   topic = delivery  rating = 3   Honestly, parcel received within the announced time. The delivery took a week.
   topic = delivery  rating = 3   Frankly, parcel received within the announced time. The delivery took a week.
   topic = delivery  rating = 5   Really. Parcel received within the announced time. The delivery took a week.
```

On our 15 queries, the average precision at 5 (reviews on the right topic **and** negative) is 61% for TF-IDF and 72% for MiniLM; if we ask only for the right topic, 73% against 84%. MiniLM wins on 6 queries, loses on 4, and ties on the others. The advantage goes to the embeddings, but it is **fragile**: the average gap (11 points) is barely larger than its standard error (9 points). By topic, MiniLM is clearly better on quality and service, where the wording of our queries does not repeat the words of the corpus ("nobody answered my messages" for "customer service never replies"), slightly better on price, about level on delivery, and less good on packaging, where the exact words ("torn", "protection", "box") are enough. The results above explain why these figures must be treated with caution:

- **The relevance label is imperfect.** For "The product is damaged and of poor quality", the first results of MiniLM say "Poor packaging, damaged product.": they answer the query reasonably well, but their *main topic* is "packaging", and the measurement counts them as errors.
- **Embeddings capture the topic, not the degree or the polarity.** For "My parcel took weeks to arrive", MiniLM returns "The delivery took a week", with ratings of 3 or 5: the topic is right, the complaint is ignored. This is the limit already seen for "fast" and "slow" (section 2.1.6).
- **The corpus is very repetitive.** The first results of a query are sometimes **the same text**, repeated; the precision at 5 is then not that of a real search engine.
- **Fifteen queries are not enough**: with so few, a handful of results shifts a figure by ten points.

In practice, we **measure on our own queries**, judged by humans, and we often combine the two approaches (**hybrid** search: exact words for proper names and references, vectors for rephrasings).

### 2.4.3 Measuring sentiment: comparing honestly

Sentiment analysis is the textbook case of this chapter: we already have three models (section 2.2.7) that do **practically the same thing on the corpus test**. To complete the comparison, let us break down the accuracy **by slice** of the test set (negated, mixed, French, very short reviews) and look at the errors they share.

```python hide
p_tfidf = model.predict(vec.transform(te["text"]))
p_mini = (p_te > 0.5).astype(int)
p_pre = clf.predict(Emb[te.index])
y_te = te["y"].to_numpy()
rows = [("whole set", len(te), (p_tfidf == y_te).mean(), (p_mini == y_te).mean(), (p_pre == y_te).mean())]
for name, col in [("negated sentence", "negated"), ("mixed review", "mixed"), ("in French", "french"), ("very short", "short")]:
    m_ = te[col].to_numpy()
    rows.append((name, int(m_.sum()), (p_tfidf == y_te)[m_].mean(), (p_mini == y_te)[m_].mean(), (p_pre == y_te)[m_].mean()))
tab_sl = pd.DataFrame(rows, columns=["test slice", "reviews", "TF-IDF", "mini-transformer", "MiniLM + logistic"])
NUM("acc_short_tfidf", tab_sl.iloc[4, 2]); NUM("acc_short_mini", tab_sl.iloc[4, 3]); NUM("acc_short_pre", tab_sl.iloc[4, 4])
NUM("n_short_te2", int(tab_sl.iloc[4, 1]))
m_c = te["short"].to_numpy()
NUM("n_same_short", int(((p_tfidf != y_te) & (p_mini != y_te) & (p_pre != y_te))[m_c].sum()))
NUM("n_err_short", " ".join(str(int((q != y_te)[m_c].sum())) for q in (p_tfidf, p_mini, p_pre)))
NUM("n_same_all", int(((p_tfidf != y_te) & (p_mini != y_te) & (p_pre != y_te)).sum())); NUM("n_err_all", " ".join(str(int((q != y_te).sum())) for q in (p_tfidf, p_mini, p_pre)))
```
<!--output-->
```text
NUM acc_short_tfidf 0.8253968253968254
NUM acc_short_mini 0.8253968253968254
NUM acc_short_pre 0.8253968253968254
NUM n_short_te2 63
NUM n_same_short 11
NUM n_err_short 11 11 11
NUM n_same_all 83
NUM n_err_all 99 99 92
```

```python hide-code
print(tab_sl.round(3).to_string(index=False))
```
<!--output-->
```text
      test slice  reviews  TF-IDF  mini-transformer  MiniLM + logistic
       whole set     1692   0.941             0.941              0.946
negated sentence      755   0.959             0.960              0.959
    mixed review      498   0.954             0.956              0.958
       in French       99   0.960             0.960              0.960
      very short       63   0.825             0.825              0.825
```

The three models are practically indistinguishable on all the slices (at most half a point apart), and they even share most of their errors: of the 92 to 99 reviews that each one gets wrong, 83 are the same for all three. Only one slice stands out, and it stands out for all of them: the **very short reviews** (63 reviews of one or two words, such as "Nothing" or "ok"), where they all have the same score (83%) and are wrong on the **same** 11 reviews. These reviews are **ambiguous by nature**: "ok" can go with a rating of 5 as well as 1, and our generator even draws these short texts without looking at the rating; the error is not a flaw of the model but information missing from the text. As for the negated sentences and the reviews in French, **they are no harder than the rest** for a method as simple as TF-IDF: the negations of this corpus come from a limited list of sentences, which pairs of words are enough to recognize, and the French sentences are templates as regular as the English ones.

What should we conclude? Three things, which hold well beyond this corpus.

1. **Always start with the simplest baseline.** Here TF-IDF + logistic regression equals a pretrained transformer with 118 million parameters on the test: the difference in cost (training, hardware, response time) is several orders of magnitude.
2. **A test cast in the same mold does not reveal the difference.** It appears **outside the mold** (section 2.2.7: 58.3% against 85.4%), and that gap is what pretraining buys. On real reviews, where the vocabulary and the phrasing vary, this gap is the one that counts.
3. **The remaining errors are missing information.** Once we are at the ceiling set by the noise in the labels (section 2.1.4), improving the model is useless; we must improve **the data** or **the question asked**.

> ⚠️ **"Sentiments" are conventions.** Is a rating of 3 out of 5 positive? An ironic review ("Great, the parcel arrived… a month later") is negative with positive words. We must decide on a definition (here: rating ≥ 4 against ≤ 2, ratings of 3 left out) and **document it**: changing the threshold changes the performance and the conclusions.

### 2.4.4 Morphologically rich languages and non-Latin scripts

Everything we have done quietly assumes that **words are separated by spaces** and that **a word is a stable unit**. This is roughly true for English. It is a little less so for French, where a verb or an adjective takes many more forms ("rapide", "rapides", "livré", "livrée", "livrés"). And it is not true for all languages. Arabic is a good example, also because it is spoken by hundreds of millions of people, who may well be among your customers, colleagues or users.

**A morphology "of roots".** Most Arabic words are built from a **root** of three consonants, on which **patterns** (of vowels and affixes) build nouns, verbs and adjectives. The root k-t-b (to write) gives, for example, [كتب]{.arabic} ("he wrote"), [كتاب]{.arabic} ("book"), [كاتب]{.arabic} ("writer"), [مكتب]{.arabic} ("office") and [مكتبة]{.arabic} ("library"). For a model that counts surface forms, none of these words resembles the others.

**Words stuck together.** Articles, conjunctions, prepositions and pronouns **attach** to the word: [وكتبهم]{.arabic} ("and their books") is written as **a single word**, which corresponds to three English words. The vocabulary of such a language explodes: the same base word appears in dozens of surface forms, many of them rare; the TF-IDF of section 2.1 treats them as unrelated words ("[الكتاب]{.arabic}", "the book", and "[كتاب]{.arabic}", "book", are two distinct columns).

**A script with its pitfalls.** It is written from right to left; the letters change shape according to their position in the word; the **short vowels** are signs (diacritics) generally omitted in everyday use but present in certain texts; several variants of the same letter coexist (certain forms of the *alif*); and alongside standard Arabic there are many **dialects**, often written without a standard, sometimes in Latin letters mixed with digits. A processing pipeline must therefore **normalize**: remove the diacritics, unify the letter variants, separate the attached words if need be.

Let us measure these effects on review sentences ("The delivery was fast" and its neighbors, with their translations) with two tokenizers: that of SmolLM2 (section 2.3, trained mostly on English) and that of MiniLM, a multilingual model trained on some fifty languages.

```python hide
import unicodedata
sent_ar = ["التوصيل كان سريعا", "التوصيل كان بطيئا جدا", "المنتج مكسور"]
sent_en = ["The delivery was fast.", "The delivery was very slow.", "The product is broken."]
sent_fr = ["La livraison était rapide.", "La livraison était très lente.", "Le produit est cassé."]
tok_st = st.tokenizer
def tpw(tk, sentences):
    return sum(len(tk(s, add_special_tokens=False).input_ids) for s in sentences) / sum(len(s.split()) for s in sentences)
r_smol_ar, r_smol_fr, r_smol_en = tpw(tok, sent_ar), tpw(tok, sent_fr), tpw(tok, sent_en)
r_st_ar, r_st_fr, r_st_en = tpw(tok_st, sent_ar), tpw(tok_st, sent_fr), tpw(tok_st, sent_en)
for k, v in dict(tpw_smol_ar=r_smol_ar, tpw_smol_fr=r_smol_fr, tpw_smol_en=r_smol_en, tpw_st_ar=r_st_ar, tpw_st_fr=r_st_fr, tpw_st_en=r_st_en).items():
    NUM(k, v)
def normalize_ar(s):
    s = "".join(c for c in unicodedata.normalize("NFKC", s) if unicodedata.category(c) != "Mn")     # removes the diacritics
    s = s.replace("ـ", "")                                                                          # removes the decorative elongation
    return s.translate(str.maketrans("أإآ", "ااا"))                                                    # unifies the forms of the alif
vocalized = "كَتَبَ"
NUM("n_chars_vocalized", len(vocalized)); NUM("n_chars_normalized", len(normalize_ar(vocalized)))
NUM("alif_ok", int(normalize_ar("أخبار") == normalize_ar("اخبار")))
sim = st.encode(sent_ar + sent_en, normalize_embeddings=True)
S = sim[:3] @ sim[3:].T
NUM("sim_diag_min", min(S[i, i] for i in range(3))); NUM("sim_off_diag_max", max(S[i, j] for i in range(3) for j in range(3) if i != j))
```
<!--output-->
```text
NUM tpw_smol_ar 5.333333333333333
NUM tpw_smol_fr 2.230769230769231
NUM tpw_smol_en 1.2307692307692308
NUM tpw_st_ar 1.8888888888888888
NUM tpw_st_fr 1.3076923076923077
NUM tpw_st_en 1.2307692307692308
NUM n_chars_vocalized 6
NUM n_chars_normalized 3
NUM alif_ok 1
NUM sim_diag_min 0.7256011
NUM sim_off_diag_max 0.17873739
```

```python hide-code
print(pd.DataFrame({"tokenizer": ["SmolLM2 (mostly English)", "MiniLM (multilingual)"],
                    "tokens per word, English": [round(r_smol_en, 2), round(r_st_en, 2)],
                    "French": [round(r_smol_fr, 2), round(r_st_fr, 2)],
                    "Arabic": [round(r_smol_ar, 2), round(r_st_ar, 2)]}).to_string(index=False))
```
<!--output-->
```text
               tokenizer  tokens per word, English  French  Arabic
SmolLM2 (mostly English)                      1.23    2.23    5.33
   MiniLM (multilingual)                      1.23    1.31    1.89
```

With the tokenizer of SmolLM2, an Arabic sentence costs **5.3 tokens per word** on average, against 1.2 for the corresponding English sentences and 2.2 for the French ones: since the vocabulary has not learned Arabic, it splits it almost **letter by letter**. With the multilingual tokenizer of MiniLM, the gap narrows (1.9 for Arabic, 1.3 for French, 1.2 for English). The choice of the model and its vocabulary is therefore **a product decision** for languages other than English: cost, context length and quality depend on it.

Multilingual models have another advantage: their sentence vectors are **aligned across languages**. Let us compare the three Arabic sentences with their three English translations:

```python hide-code
print(pd.DataFrame(S.round(2), index=["ar: fast delivery", "ar: very slow delivery", "ar: broken product"],
                   columns=["en: fast delivery", "en: very slow delivery", "en: broken product"]).to_string())
```
<!--output-->
```text
                        en: fast delivery  en: very slow delivery  en: broken product
ar: fast delivery                    0.73                    0.09               -0.12
ar: very slow delivery               0.13                    0.83                0.18
ar: broken product                  -0.05                    0.13                0.94
```

Each Arabic sentence is closer to **its translation** than to any other sentence (minimum similarity on the diagonal: 0.73, against 0.18 at most off the diagonal). We can therefore search in **English** reviews with an **Arabic** query, or classify Arabic reviews with a classifier trained on English: this is **cross-lingual transfer**. The quality drops on dialects and on short texts, and must be checked with a test set **in the target language**, written or proofread by a native speaker.

Here are the basic moves for a language of this type, illustrated by the function `normalize_ar` (hidden code, a few lines): remove the vowel signs (the word [كَتَبَ]{.arabic}, written with its vowels, goes from 6 to 3 characters), delete the decorative elongation, unify the letter variants (two spellings of the same word become identical), then, depending on the tool, **segment** the attached words (with a dedicated morphological analyzer, to be chosen and checked) or rely on a subword tokenizer.

> ⚠️ **On this subject, honesty requires three precautions.** (1) The demonstrations above are based on **three short sentences**: they illustrate mechanisms, they do not measure quality. (2) No set of Arabic reviews comes with this volume; a real project would require an annotated corpus, with the target dialects. (3) The same reasoning applies to any language with a non-Latin script or a rich morphology (Turkish, Finnish, Hebrew, Chinese without spaces): **do not assume that English is the norm**.

> ✅ **Key takeaways.**
> - Exploring a corpus: **clean, count, then bring out topics** (NMF, LDA, k-means on embeddings). Topics are **read and validated by hand**; here they recover the labeled topic poorly (ARI from 0.06 to 0.32), because the reviews mix several topics.
> - **Semantic search** compares sentence vectors; it helps when the query and the documents do not use the same words, but it does not beat TF-IDF everywhere (precision at 5 of 72% against 61% on our 15 queries, with 4 queries where TF-IDF wins): **measure it on your queries**.
> - In sentiment analysis, the TF-IDF baseline equals the sophisticated models on a test cast in the same mold; the difference appears **outside the mold**, and the remaining errors are often **missing information**.
> - For morphologically rich languages and non-Latin scripts: **normalize, choose a vocabulary that covers them** (cost in tokens: 5.3 against 1.9 per word in Arabic depending on the model), and **evaluate in the target language**.

> 📒 **Practice.** Workbook, chapter 2: application 2.7 (semantic search), exercises 2.12 and 2.13.
