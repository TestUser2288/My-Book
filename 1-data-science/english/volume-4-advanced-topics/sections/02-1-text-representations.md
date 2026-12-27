## 2.1 Text processing and representations

> 💡 **Intuition.** A computer does not read: it calculates. For it to "understand" a review, we must turn the review into a list of numbers (a **vector**) such that **two reviews that say the same thing have vectors that are close**. The whole history of natural language processing lies in the quality of this translation: from simple word counts, to the learned vectors of **embeddings**, then to the **contextual** representations of transformers.

This section climbs the first rungs of the ladder: splitting a text, counting it, weighting the counts, then representing each word by a dense vector. At each step, we measure what the method can do, and what it ignores.

### 2.1.1 From sentence to tokens

Before any calculation, a text must be **normalized** and then **split into tokens**, that is, into elementary units. For an English text, the usual choices are:

- **lowercasing** ("Delivery" and "delivery" become a single word);
- **splitting on spaces and punctuation**, deciding what to do with the apostrophe: is "don't" one token, or two ("do" and "n't")?;
- **keeping or not** certain signs that carry meaning ("!", "?", emojis);
- **removing stop words** ("the", "of", "and"), very frequent but not very informative for classifying a text;
- **bringing words back to a common form**: **stemming** chops off endings with an axe ("deliveries", "delivering" and "delivered" are cut down to something like "deliv"), **lemmatization** uses a dictionary and grammar to find the canonical form ("delivered" becomes "deliver"). The second is cleaner, the first simpler.

None of these choices is neutral. Removing "not" as a stop word would turn "not satisfied" into "satisfied": a disaster for sentiment analysis. Here is our basic tokenizer, applied to a review:

```python
from tools_ch02 import tokenize

print(tokenize("The packaging wasn't neat, very disappointed!"))
```
<!--output-->
```text
['the', 'packaging', "wasn't", 'neat', 'very', 'disappointed', '!']
```

Our tokenizer keeps "wasn't" in one piece, with its negation inside.

> 📒 **Practice.** Workbook, chapter 2: application 2.1 (preprocessing and TF-IDF from scratch), exercises 2.1 and 2.2.

### 2.1.2 Counting words: the bag of words

The simplest representation ignores word order: a text becomes the **bag** (the multiset) of its words. With a vocabulary of $V$ words, each text is a vector of $V$ counts. Three short reviews are enough to understand:

| | Text | Words |
|---|---|---|
| $d_1$ | "fast delivery parcel intact" | 4 |
| $d_2$ | "slow delivery parcel damaged" | 4 |
| $d_3$ | "fast service fast reply" | 4 |

The vocabulary has eight words: *delivery, fast, parcel, intact, slow, damaged, service, reply*. The count vector of $d_3$ is 1 for *service* and *reply*, **2** for *fast*, 0 elsewhere.

A raw count has a flaw: the words that are **frequent everywhere** ("delivery", "parcel") dominate, even though they do not distinguish any review from the others. Hence the idea of **weighting**.

### 2.1.3 TF-IDF, computed by hand

The **TF-IDF** weighting (*term frequency, inverse document frequency*) multiplies two quantities.

- The **term frequency** in the document: $\text{tf}(t,d)=\dfrac{n_{t,d}}{|d|}$, the number of occurrences divided by the length of the document.
- The **inverse document frequency**: $\text{idf}(t)=\ln\dfrac{N}{\text{df}(t)}$, where $N$ is the number of documents and $\text{df}(t)$ the number of documents **containing** $t$.

The weight is $w_{t,d}=\text{tf}(t,d)\times\text{idf}(t)$.

> 📐 **Why a logarithm?** If we pick a document at random, the probability that it contains $t$ is $p=\text{df}(t)/N$. The **information content** (in the sense of information theory) of the event "this document contains $t$" is $-\ln p=\ln\frac{N}{\text{df}(t)}$: a word present in almost all the documents is trivial information (idf close to 0), a rare word is precious information (large idf). TF-IDF therefore weights each word by **how present it is here** and **how surprising it is elsewhere**.

**The calculation.** Here $N=3$. The words *delivery*, *fast* and *parcel* appear in two documents ($\text{df}=2$): $\text{idf}=\ln\frac32\approx0.405$. The five other words appear in only one document ($\text{df}=1$): $\text{idf}=\ln3\approx1.099$.

In $d_1$, each word has $\text{tf}=\frac14=0.25$. The weights are therefore $0.25\times0.405\approx0.101$ for *delivery*, *fast* and *parcel*, and $0.25\times1.099\approx0.275$ for *intact*. In $d_3$, *fast* appears two times out of four: $\text{tf}=0.5$ and the weight is $0.5\times0.405\approx0.203$.

```python hide-code
docs = ["fast delivery parcel intact", "slow delivery parcel damaged", "fast service fast reply"]
words = sorted({w for t in docs for w in t.split()})
tf = np.array([[t.split().count(w) / len(t.split()) for w in words] for t in docs])
df_ = (tf > 0).sum(axis=0)
idf = np.log(len(docs) / df_)
W = tf * idf
print(pd.DataFrame(W.round(3), index=["d1", "d2", "d3"], columns=words).to_string())
```
<!--output-->
```text
    damaged  delivery   fast  intact  parcel  reply  service   slow
d1    0.000     0.101  0.101   0.275   0.101  0.000    0.000  0.000
d2    0.275     0.101  0.000   0.000   0.101  0.000    0.000  0.275
d3    0.000     0.000  0.203   0.000   0.000  0.275    0.275  0.000
```

```python hide
cos = lambda a, b: float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
NUM("idf2", np.log(3 / 2)); NUM("idf1", np.log(3))
NUM("w_del", W[0, words.index("delivery")]); NUM("w_int", W[0, words.index("intact")]); NUM("w_fast3", W[2, words.index("fast")])
NUM("cos12", cos(W[0], W[1])); NUM("cos13", cos(W[0], W[2])); NUM("cos23", cos(W[1], W[2]))
NUM("norm1", np.linalg.norm(W[0])); NUM("norm2", np.linalg.norm(W[1]))
```
<!--output-->
```text
NUM idf2 0.4054651081081644
NUM idf1 1.0986122886681098
NUM w_del 0.1013662770270411
NUM w_int 0.27465307216702745
NUM w_fast3 0.2027325540540822
NUM cos12 0.1522661744056428
NUM cos13 0.14388551287405218
NUM cos23 0.0
NUM norm1 0.3259749628510676
NUM norm2 0.4140276130141786
```

The table above gives the eight weights of each document. The **cosine similarity** between two documents measures the angle between their vectors: $\cos(u,v)=\dfrac{u\cdot v}{\|u\|\,\|v\|}$. Between $d_1$ and $d_2$ (which share *delivery* and *parcel*, two words that discriminate little), it is 0.15; between $d_1$ and $d_3$ (which share *fast*), 0.14; between $d_2$ and $d_3$, which have no word in common, 0.00.

Notice what the calculation **cannot** see: $d_1$ ("*fast* delivery… intact") and $d_2$ ("*slow* delivery… damaged") are reviews with **opposite meanings**, and yet they have a similarity (0.15) comparable to that of $d_1$ with $d_3$, which says the same thing ("fast"). For a bag of words, "fast" and "slow" are two words as different as "fast" and "parcel". This is the structural limit of the method.

> 🧪 **What the library does.** `scikit-learn` uses a variant: $\text{idf}(t)=\ln\frac{1+N}{1+\text{df}(t)}+1$ (the "+1" prevents a word present everywhere from having a zero weight, and the smoothing avoids divisions by zero), then normalizes each vector to a norm of 1. The values therefore differ from our calculation by hand, but the idea is the same, and so is the ranking of the words by importance.

Two common extensions: **n-grams** (also counting pairs of consecutive words, "not really", "very disappointed", which capture a little of the order) and **vocabulary reduction** (keeping only the words present at least twice).

> 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.3.

### 2.1.4 A solid baseline, and how to judge it

Before any sophisticated model, we set up a **baseline** (Volume III, section 1.4): TF-IDF with only the words and the pairs of words, then a logistic regression (Volume II, section 2.2). We classify **positive** reviews (rating of 4 or 5) against **negative** ones (rating of 1 or 2), leaving out the ratings of 3, which leaves 6,766 reviews, 81% of them positive, split into 5,074 training reviews and 1,692 test reviews.

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
model = LogisticRegression(max_iter=3000, C=3).fit(vec.fit_transform(tr["text"]), tr["y"])
print("accuracy on the test set:", round(model.score(vec.transform(te["text"]), te["y"]), 3))
```
<!--output-->
```text
accuracy on the test set: 0.941
```

An accuracy of 94.1%: excellent. But what is this figure worth? The next table breaks it down by **slices** of the test set, identified thanks to the templates of the generator: the reviews that contain a **negated** sentence ("Fast, the delivery? Not really."), the **mixed** reviews (a polarized sentence together with a neutral one), the reviews **in French**, and the **very short** reviews ("Nothing", "ok").

```python hide-code
ok = pd.Series(model.predict(vec.transform(te["text"])) == te["y"].to_numpy(), index=te.index)
rows = [("whole test set", len(te), ok.mean())]
for name, col in [("negated or ironic sentence", "negated"), ("mixed review (polarized + neutral)", "mixed"), ("in French", "french"), ("very short (≤ 2 words)", "short")]:
    rows.append((name, int(te[col].sum()), ok[te[col]].mean()))
tab = pd.DataFrame(rows, columns=["test slice", "reviews", "accuracy"])
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
                        test slice  reviews  accuracy
                    whole test set     1692     0.941
        negated or ironic sentence      755     0.959
mixed review (polarized + neutral)      498     0.954
                         in French       99     0.960
            very short (≤ 2 words)       63     0.825
```

```python hide
NUM("acc_tfidf", ok.mean())
for col in ["negated", "mixed", "french", "short"]:
    NUM("acc_" + col, ok[te[col]].mean()); NUM("n_" + col + "_te", int(te[col].sum()))
```
<!--output-->
```text
NUM acc_tfidf 0.9414893617021277
NUM acc_negated 0.9589403973509933
NUM n_negated_te 755
NUM acc_mixed 0.9538152610441767
NUM n_mixed_te 498
NUM acc_french 0.9595959595959596
NUM n_french_te 99
NUM acc_short 0.8253968253968254
NUM n_short_te 63
```

Two lessons. **First**, the method is solid everywhere, except on the very short reviews, where there is almost nothing to count. Even the negated sentences are classified well (95.9%): the generator uses a limited number of sentences, and the pairs of words ("not really") recognize them as blocks. **Second**, the accuracy hits a ceiling around 94%: for **about 8% of the reviews**, our generator draws the tone of the text at random, without looking at the rating (hence customers who give 5 stars and write a negative text), and other reviews contain only neutral sentences. No model can guess these cases: the **ceiling** of this corpus is therefore somewhere around 92 to 95%. This detail matters for what follows: above 94%, we are no longer measuring understanding but noise.

> ⚠️ **A test cast in the same mold does not separate the models.** All the slices above come from the same generator as the training data: a model that has memorized the templates succeeds on them without understanding anything. To judge **understanding**, we need sentences built in another way.

### 2.1.5 The limits of counting: sentences outside the templates

We wrote by hand **48 test sentences**, 24 positive and 24 negative, that do not exist in the corpus: synonyms ("*Endless*: three weeks to get a simple parcel."), negations ("I was not let down, far from it."), new turns of phrase ("Unbeatable value for money."), and two sentences in French. A human classifies them without hesitating. The same TF-IDF, which scored 94.1% on the corpus test, makes these errors here (the first five):

```python hide-code
p_probe = model.predict_proba(vec.transform(tools.PROBES))[:, 1]
ok_probe_tfidf = (p_probe > 0.5) == tools.Y_PROBES
errors = [tools.PROBES[i] for i in range(len(tools.PROBES)) if not ok_probe_tfidf[i]]
print(pd.DataFrame({"misclassified sentence": errors[:5]}).to_string(index=False))
```
<!--output-->
```text
                      misclassified sentence
            I was not let down, far from it.
                 Unbeatable value for money.
Endless: three weeks to get a simple parcel.
               Nothing worked, it is a scam.
                 The product came in pieces.
```

```python hide
NUM("acc_probes_tfidf", ok_probe_tfidf.mean()); NUM("n_err_probes_tfidf", len(errors)); NUM("n_probes", len(tools.PROBES))
NUM("n_err_neg_tfidf", int((~ok_probe_tfidf[tools.Y_PROBES == 0]).sum())); NUM("share_pos_probes_tfidf", (p_probe > 0.5).mean())
NUM("p_scam", p_probe[tools.PROBES.index("Nothing worked, it is a scam.")])
NUM("n_voc_tfidf", len(vec.vocabulary_))
NUM("unknown_words", sum(w not in vec.vocabulary_ for w in ["endless", "scam", "impeccable", "unbeatable", "nightmare"]))
```
<!--output-->
```text
NUM acc_probes_tfidf 0.5833333333333334
NUM n_err_probes_tfidf 20
NUM n_probes 48
NUM n_err_neg_tfidf 18
NUM share_pos_probes_tfidf 0.8333333333333334
NUM p_scam 0.9688890625599323
NUM n_voc_tfidf 1824
NUM unknown_words 5
```

The accuracy falls to 58.3%: 20 sentences out of 48 are misclassified, a result much closer to chance (50%) than to the score on the corpus. And the errors lean to one side: 18 of the 20 are **negative** sentences declared positive. One important cause: the learned vocabulary has 1,824 entries (words and pairs), **all from the corpus**. Of five words in our sentences ("endless", "scam", "impeccable", "unbeatable", "nightmare"), 5 were never seen: an unknown word has **no weight**, and the model can say nothing about it. It then falls back on what it knows: the majority class (81% of the training reviews are positive) and small words that mislead it. "Nothing worked, it is a scam." is judged positive with a probability of 97%, because in the corpus "nothing" opens mostly happy sentences ("Nothing broken, everything was well protected.").

Counting suffers from three structural ills:

1. **It cannot see synonyms.** "Fast", "lightning", "in the blink of an eye" are three unrelated expressions.
2. **Word order and the scope of negation escape it**, unless it has memorized exact pairs.
3. **It does not generalize to new words**: the vocabulary is frozen.

The solution: give each word a representation in which **words with similar meanings are close**.

> 📒 **Practice.** Workbook, chapter 2: application 2.2, exercise 2.4.

### 2.1.6 Word embeddings: meaning through neighborhood

The **distributional hypothesis** sums up a linguist's intuition in one sentence: *"you shall know a word by the company it keeps"*. "Fast" and "efficient" appear in similar contexts ("the delivery was ___", "a ___ service"), so their meanings are close. We therefore look, for each word, for a small **dense vector** (here 32 numbers, instead of a vector of several hundred zeros) such that words with similar contexts have similar vectors.

**Skip-gram with negative sampling** (the heart of the *word2vec* algorithm) proposes the following game. For a center word $c$, we try to **predict** the words $o$ that surround it at a distance of at most $m$ (the window). Each word has two vectors, $v_c$ (when it is the center) and $u_o$ (when it is the context). The probability that a pair $(c,o)$ is a "true" neighborhood is modeled by $\sigma(u_o\cdot v_c)$, where $\sigma$ is the logistic function. For each true pair, we draw $K$ words at random $k_1,\dots,k_K$ that play the role of **false neighbors**, and we maximize

$$\log\sigma(u_o\cdot v_c)+\sum_{i=1}^{K}\log\sigma(-u_{k_i}\cdot v_c).$$

Maximizing this quantity brings together the vectors of the words that appear together (the dot product $u_o\cdot v_c$ grows) and pushes apart those of the pairs drawn at random. It is exactly a **logistic regression** (Volume II, section 2.2) whose "features" and coefficients are learned at the same time, by gradient descent (Volume I, section 1.3.3).

We programmed it in PyTorch and trained it on the 8,000 reviews (window of 2 words, 5 false neighbors, 32 dimensions, 5 epochs): the vocabulary keeps 289 words (present at least 3 times), and the training takes a few seconds.

```python hide
voc_w, E_w, losses_w = tools.train_word2vec(reviews["text"].tolist(), dim=32, window=2, negatives=5, epochs=5, seed=0)
NUM("n_voc_w2v", len(voc_w) - 4); NUM("loss_w_start", losses_w[0]); NUM("loss_w_end", losses_w[-1])
NUM("cos_fast_slow", tools.cosine(voc_w, E_w, "fast", "slow")); NUM("cos_fast_efficient", tools.cosine(voc_w, E_w, "fast", "efficient"))
NUM("cos_delivery_parcel", tools.cosine(voc_w, E_w, "delivery", "parcel"))
En = E_w / np.linalg.norm(E_w, axis=1, keepdims=True)
v = En[voc_w.stoi["slow"]] - En[voc_w.stoi["fast"]] + En[voc_w.stoi["good"]]
s = En @ v; s[:4] = -9
for w in ("fast", "slow", "good"):
    s[voc_w.stoi[w]] = -9
NUM("analogy", voc_w.itos[int(np.argmax(s))])
```
<!--output-->
```text
NUM n_voc_w2v 289
NUM loss_w_start 2.7927454997918906
NUM loss_w_end 1.366013967212069
NUM cos_fast_slow 0.3856888711452484
NUM cos_fast_efficient 0.5825935006141663
NUM cos_delivery_parcel 0.3531331717967987
NUM analogy this
```

What are the neighbors of a few words, in the sense of the cosine between their vectors?

```python hide-code
rows = []
for word in ["delivery", "fast", "slow", "price", "packaging"]:
    rows.append((word, ", ".join(f"{w} ({s:.2f})" for w, s in tools.neighbors(voc_w, E_w, word, 4))))
print(pd.DataFrame(rows, columns=["word", "4 nearest neighbors (cosine)"]).to_string(index=False))
```
<!--output-->
```text
     word                                   4 nearest neighbors (cosine)
 delivery   delievry (0.76), report (0.58), week (0.58), surprise (0.56)
     fast     fees (0.64), frankly (0.62), overall (0.62), inside (0.59)
     slow damaged (0.84), excessive (0.75), expecting (0.70), bad (0.63)
    price rice (0.76), reasonable (0.65), decent (0.62), complain (0.61)
packaging       packagin (0.77), thep (0.67), service (0.63), bad (0.63)
```

The results are both **encouraging and disappointing**, and this is instructive:

- "Slow" is close to "damaged" and "excessive", which are also words of complaint. Nobody told the algorithm: these words simply occupy the **same slot** in the sentences of the corpus ("The delivery was not *slow* at all", "The packaging was not *damaged* at all", "The price is not *excessive* at all"). This is the distributional hypothesis at work: the embedding groups words that can replace one another in a sentence.
- But this is not synonymy. The neighbors of "fast" ("fees", "frankly", "overall") are mere noise. And the cosine between "fast" and "slow" is 0.39: neither an **opposite** (which would be negative) nor a synonym (close to 1), but a middling value, because the two words appear in the same **constructions** ("the delivery was ___"). This is the classic flaw of static embeddings: they measure **similarity of context**, which mixes synonyms and antonyms.
- The nearest neighbor of "delivery" is a misspelled word ("delievry"), and so is that of "packaging" ("packagin"): a typo appears in the same contexts as the correct word, so it is its neighbor. Embeddings are robust to typos, as long as these are frequent enough to be learned.

> ⚠️ **"Analogies" are fragile.** The arithmetic of embeddings has been much celebrated ("king − man + woman ≈ queen"). On our small corpus, "slow − fast + good" does not give a sensible word (the nearest is "this"). These regularities appear only with corpora of billions of words, and even there they are less universal than people say. Remember: an embedding is an **approximate map** of the neighborhood, not a dictionary of meanings.

```python hide
from sklearn.decomposition import PCA
groups = {"delivery": ["delivery", "parcel", "courier"], "packaging": ["packaging", "box", "protection"],
          "price": ["price", "fees", "expensive", "bargain"], "quality": ["quality", "material"],
          "service": ["service", "customer", "refund"], "judgment": ["fast", "slow", "excellent", "damaged", "broken", "recommend"]}
colors = {"delivery": BLUE, "packaging": AQUA, "price": ORANGE, "quality": VIOLET, "service": RED, "judgment": "#898781"}
words_f = [(m, g) for g, ms in groups.items() for m in ms if m in voc_w.stoi]
X2 = PCA(2, random_state=0).fit_transform(E_w[[voc_w.stoi[m] for m, _ in words_f]])
NUM("n_words_figure", len(words_f))
NUM("pca_axis1", ", ".join(f"{m} {x:.1f}" for (m, _), x in sorted(zip(words_f, X2[:, 0]), key=lambda t: t[1])))
fig, ax = plt.subplots(figsize=(7.4, 4.8))
shift = {"recommend": (-4, -12), "customer": (-14, 7), "parcel": (5, -10), "price": (-14, -13)}      # avoids overlapping labels
for (m, g), (x, y) in zip(words_f, X2):
    ax.scatter(x, y, color=colors[g], s=22)
    ax.annotate(m, (x, y), textcoords="offset points", xytext=shift.get(m, (4, 3)), fontsize=8, color=colors[g])
for g, c in colors.items():
    ax.scatter([], [], color=c, label=g, s=22)
ax.legend(frameon=False, fontsize=8, loc="best", ncol=2)
ax.set_xlabel("first component (PCA)"); ax.set_ylabel("second component"); ax.set_title("The words of the review corpus in the embedding space (projected to 2D)", fontsize=10)
style.save(fig, "ch02-word2vec.png")
```
<!--output-->
```text
NUM n_words_figure 21
NUM pca_axis1 damaged -3.1, slow -2.9, courier -1.4, packaging -0.9, fees -0.5, service -0.4, recommend -0.4, broken -0.3, protection -0.2, customer 0.0, expensive 0.1, parcel 0.3, delivery 0.3, fast 0.5, box 1.0, price 1.0, quality 1.2, excellent 1.2, bargain 1.3, material 1.3, refund 1.9
figure: ch02-word2vec.png
```

![Flat projection (PCA, Volume II, section 3.1) of the word vectors learned on the reviews. "Slow" and "damaged" are isolated on the left, far from "excellent" on the right; the topics (delivery, price, service…) do not form clear-cut groups.](figures/ch02-word2vec.png)

The flat projection tempers the enthusiasm. On the first axis, "slow" and "damaged" stand apart on the left, opposite "excellent", "bargain" or "refund" on the right. But this is not an axis of sentiment: "broken", just as negative as "damaged", is in the middle, because it lives in another construction ("Nothing broken, everything was well protected"). As for the **topics** (delivery, price, service), they do not form clear-cut groups in this plane: a projection onto two dimensions flattens 32 of them, and a corpus of 8,000 very repetitive texts gives coarse vectors. On real reviews, more varied, it would take hundreds of thousands of sentences to obtain finer neighborhoods.

### 2.1.7 Static or contextual?

An embedding like word2vec assigns **a single vector per word**. Yet the meaning of a word depends on the sentence: in "a *fair* price" and "a craft *fair*", "fair" does not have the same meaning; in "Fast, the delivery? Not really", "fast" is negated. A fixed vector can do nothing with these differences.

The answer, which takes up the rest of the chapter, is to compute the vector of a word **as a function of the whole sentence**: a **contextual** representation. This is exactly what the attention mechanism of transformers does (section 2.2), and it is the reason why they have replaced everything that came before.

> ✅ **Key takeaways.**
> - A text becomes numbers in two stages: **splitting it into tokens**, then **representing** these tokens. Each preprocessing choice (stop words, stemming) can help or destroy meaning ("not").
> - **TF-IDF** weights each word by its frequency in the document and its rarity in the corpus ($w=\text{tf}\cdot\ln\frac{N}{\text{df}}$). The **cosine** compares two vectors.
> - TF-IDF + logistic regression is a **formidable baseline**: 94.1% on our corpus. But a test cast in the same mold as the training data does not measure understanding: on 48 sentences outside the templates, it falls to 58.3%.
> - Counting ignores **synonyms, negation and new words**. **Embeddings** (word2vec) give each word a dense vector learned from its context: words with similar contexts are close, but synonyms and antonyms get mixed.
> - A **static** embedding has only one vector per word; **contextual** representations (section 2.2) fix this flaw.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 and 2.2, exercises 2.1 to 2.4.
