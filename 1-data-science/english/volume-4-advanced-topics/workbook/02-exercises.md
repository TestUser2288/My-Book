# Chapter 2: NLP and Language Models — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** go through, step by step, on the shop's reviews, the calculations that the book only summarized (TF-IDF, attention, decoding, BPE, semantic search, RAG); the **exercises** are first worked by hand, and their **solutions** come at the end. Each exercise names the section of the book that it practices. All the models run offline on an ordinary computer.

## Setup

A single cell loads the libraries and the 8,000 reviews (simulated, generated from sentence templates: see the book, introduction of the chapter), splits the clear-cut reviews (positive: rating ≥ 4, negative: rating ≤ 2) into training (75%) and test (25%), and fits the **baseline** of section 2.1.4: TF-IDF (words and pairs of words) + logistic regression. The applications that follow reuse its names: `reviews` (all the reviews), `tr`, `te` (training, test), `vec` and `model` (the baseline), and `tools.PROBES` (48 sentences written by hand, outside the templates, with their labels `tools.Y_PROBES`). The module `tools_ch02`, in the `build/` folder, contains the tools of the chapter (tokenization, mini-transformer, decoding); its functions are meant to be read.

```python
import sys, warnings, math, os
import numpy as np, pandas as pd, torch
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch02 as tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

torch.set_num_threads(2)
reviews = tools.label_slices(tools.load_reviews())
d = tools.polarity(reviews)
tr, te = train_test_split(d, test_size=0.25, random_state=0, stratify=d["y"])
vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
model = LogisticRegression(max_iter=3000, C=3).fit(vec.fit_transform(tr["text"]), tr["y"])
acc_te = model.score(vec.transform(te["text"]), te["y"])
acc_pr = ((model.predict(vec.transform(tools.PROBES))) == tools.Y_PROBES).mean()
print(len(reviews), len(tr), len(te), "| test accuracy:", round(acc_te, 3), "| on the 48 sentences outside the templates:", round(acc_pr, 3))
```
<!--output-->
```text
8000 5074 1692 | test accuracy: 0.941 | on the 48 sentences outside the templates: 0.583
```

The corpus test gives about 94%, and the handwritten sentences about 58%: this is the gap that the book explains in section 2.1.5.

## Applications

### Application 2.1 — From text to TF-IDF, without a library

*Sections 2.1.1 to 2.1.3 of the book.* **Goal**: redo TF-IDF **from scratch** (tokens, counts, idf, weights, cosine), then check that the `scikit-learn` variant gives the same idea with different values, and that our from-scratch version classifies just as well.

**Step 1 — Tokens and vocabulary.** We split each review into tokens with `tools.tokenize` (lowercase, apostrophe kept), then we build the vocabulary of the words present in at least two reviews.

```python
from collections import Counter
tokens_tr = [tools.tokenize(t) for t in tr["text"]]
df_words = Counter(w for j in tokens_tr for w in set(j))                    # number of documents containing each word
vocab = sorted(w for w, n in df_words.items() if n >= 2)
index = {w: i for i, w in enumerate(vocab)}
print(len(vocab), "words; example of a split:", tokens_tr[0][:8])
```
<!--output-->
```text
303 words; example of a split: ['overall', 'usual', 'price', 'for', 'this', 'kind', 'of', 'item']
```

**Step 2 — The TF-IDF matrix.** For each document, $\text{tf}=n_{t,d}/|d|$; for each word, $\text{idf}=\ln(N/\text{df})$; the weight is their product.

```python
N = len(tokens_tr)
idf = np.array([math.log(N / df_words[w]) for w in vocab])
def tfidf(tokens):
    x = np.zeros(len(vocab))
    for w, n in Counter(tokens).items():
        if w in index:
            x[index[w]] = n / len(tokens) * idf[index[w]]
    return x
X_tr = np.array([tfidf(j) for j in tokens_tr])
X_te = np.array([tfidf(tools.tokenize(t)) for t in te["text"]])
top = np.argsort(-idf)[:3]; low = np.argsort(idf)[:3]
print("rarest words:", [vocab[i] for i in top], "| most frequent:", [vocab[i] for i in low])
```
<!--output-->
```text
rarest words: ['y', 'wsa', 'abd'] | most frequent: ['the', 'not', 'is']
```

**Step 3 — Classifying with our TF-IDF.**

```python
m0 = LogisticRegression(max_iter=3000, C=30).fit(X_tr, tr["y"])
print("accuracy (TF-IDF from scratch, words only):", round(m0.score(X_te, te["y"]), 3))
```
<!--output-->
```text
accuracy (TF-IDF from scratch, words only): 0.946
```

**Step 4 — The cosine between two reviews.** The review closest to a given review, among the first 500 of the training set.

```python
def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
q = 0
sims = [cos(X_tr[q], X_tr[i]) for i in range(1, 500)]
neighbor = 1 + int(np.argmax(sims))
print("review:", tr["text"].iloc[q][:70], "\nneighbor:", tr["text"].iloc[neighbor][:70], "| cosine", round(max(sims), 3))
```
<!--output-->
```text
review: Overall, usual price for this kind of item. Nothing broken, everything 
neighbor: Service was okay. Usual price for this kind of item. | cosine 0.655
```

The rarest words are not the most useful for classifying: they are **typos** (the smallest df). A `min_df` of 2 removes most of them. Our from-scratch TF-IDF, with the words only, does as well as the baseline with words and pairs of words (0.946 against 0.941, a gap of a few reviews): on this corpus, **pairs of words bring nothing**.

*Going further.* Add the pairs of words (bigrams) to your vocabulary and see whether the accuracy improves. Then replace `ln(N/df)` with the `scikit-learn` variant, $\ln\frac{1+N}{1+\text{df}}+1$, and compare.

### Application 2.2 — The baseline and the sentences outside the templates

*Sections 2.1.4 and 2.1.5 of the book.* **Goal**: see **where** the baseline goes wrong on the handwritten sentences, measure the share of unknown words, and write your own test sentences.

**Step 1 — The errors on the 48 sentences.**

```python
p = model.predict_proba(vec.transform(tools.PROBES))[:, 1]
wrong = [i for i in range(len(tools.PROBES)) if (p[i] > 0.5) != tools.Y_PROBES[i]]
print(len(wrong), "errors out of", len(tools.PROBES))
for i in wrong[:6]:
    print(f"   p(positive)={p[i]:.2f}  expected={tools.Y_PROBES[i]}  {tools.PROBES[i]}")
```
<!--output-->
```text
20 errors out of 48
   p(positive)=0.28  expected=1  I was not let down, far from it.
   p(positive)=0.40  expected=1  Unbeatable value for money.
   p(positive)=0.64  expected=0  Endless: three weeks to get a simple parcel.
   p(positive)=0.97  expected=0  Nothing worked, it is a scam.
   p(positive)=0.78  expected=0  The product came in pieces.
   p(positive)=0.78  expected=0  I bitterly regret ordering.
```

**Step 2 — The share of unknown words.** For each sentence, split the way the model does it, the proportion of its words that are missing from the learned vocabulary; we compare the sentences classified correctly and incorrectly (the natural hypothesis: the errors come from the unknown words).

```python
known = set(vec.vocabulary_)
split_words = vec.build_tokenizer()                         # the model's own split: it ignores one-letter words ("I", "a")
def unknown_share(s):
    j = split_words(s.lower())
    return np.mean([w not in known for w in j]) if j else 0.0
unk = np.array([unknown_share(s) for s in tools.PROBES])
ok = np.ones(len(tools.PROBES), bool); ok[wrong] = False
print("average share of unknown words: correct sentences", round(unk[ok].mean(), 3), "| wrong sentences", round(unk[~ok].mean(), 3))
```
<!--output-->
```text
average share of unknown words: correct sentences 0.43 | wrong sentences 0.39
```

**Step 3 — Your own sentences.** Write six sentences (3 positive, 3 negative) that use **no** template of the corpus, and test the baseline on them.

```python
my_sentences = ["Parcel received a week early, bravo.", "No worries, everything matches the description.", "A purchase I do not regret.",
                "Disappointing: the color has nothing to do with the photo.", "The seller never replied to my reminders.", "The item arrived cracked, this is unacceptable."]
my_y = np.array([1, 1, 1, 0, 0, 0])
pm = model.predict_proba(vec.transform(my_sentences))[:, 1]
for s, pp, yy in zip(my_sentences, pm, my_y):
    print(f"p(positive)={pp:.2f}  expected={yy}  {s}")
```
<!--output-->
```text
p(positive)=0.68  expected=1  Parcel received a week early, bravo.
p(positive)=0.93  expected=1  No worries, everything matches the description.
p(positive)=0.03  expected=1  A purchase I do not regret.
p(positive)=0.74  expected=0  Disappointing: the color has nothing to do with the photo.
p(positive)=0.69  expected=0  The seller never replied to my reminders.
p(positive)=0.40  expected=0  The item arrived cracked, this is unacceptable.
```

The share of unknown words is **high everywhere** (about 40% of the words, whether the sentence is classified correctly or not): it is therefore not enough to explain the errors. What counts is the **sign** carried by the few known words, which are often ambiguous ("nothing", "not", "it is"). A sentence made only of unknown words, such as "I bitterly regret ordering.", simply gets the verdict of the majority class: positive. On the six sentences that we wrote, the baseline is wrong in half of the cases: it has memorized only the vocabulary and the phrasing of the corpus.

*Going further.* Extend your set to 30 sentences and compute the uncertainty of the accuracy: the standard deviation of a proportion is $\sqrt{p(1-p)/n}$.

### Application 2.3 — Attention from scratch

*Sections 2.2.2 to 2.2.6 of the book.* **Goal**: write multi-head attention with nothing but `numpy`, compare it with PyTorch, and see the effect of the causal mask.

**Step 1 — One head, with arbitrary projections.** Four tokens of dimension 4, projections $W_Q,W_K,W_V$ drawn at random.

```python
rng = np.random.default_rng(0)
n, d = 4, 4
X = rng.standard_normal((n, d))
Wq, Wk, Wv = (rng.standard_normal((d, d)) for _ in range(3))
def softmax_rows(S):
    e = np.exp(S - S.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)
Q, K, V = X @ Wq, X @ Wk, X @ Wv
A = softmax_rows(Q @ K.T / np.sqrt(d))
output = A @ V
print(A.round(2)); print("row sums:", A.sum(axis=1))
```
<!--output-->
```text
[[0.03 0.01 0.31 0.65]
 [0.   0.   0.13 0.87]
 [0.07 0.08 0.24 0.61]
 [0.14 0.07 0.42 0.37]]
row sums: [1. 1. 1. 1.]
```

**Step 2 — Comparison with PyTorch.**

```python
import torch.nn.functional as F
ref = F.scaled_dot_product_attention(*(torch.tensor(M, dtype=torch.float64)[None] for M in (Q, K, V)))[0].numpy()
print("maximum gap with PyTorch:", float(np.abs(ref - output).max()))
```
<!--output-->
```text
maximum gap with PyTorch: 8.881784197001252e-16
```

**Step 3 — The causal mask.** We replace the scores of the upper triangular part with $-\infty$ before the softmax.

```python
S = Q @ K.T / np.sqrt(d)
S_masked = np.where(np.triu(np.ones((n, n), bool), 1), -np.inf, S)
A_c = softmax_rows(S_masked)
print(A_c.round(2))
```
<!--output-->
```text
[[1.   0.   0.   0.  ]
 [1.   0.   0.   0.  ]
 [0.18 0.2  0.62 0.  ]
 [0.14 0.07 0.42 0.37]]
```

**Step 4 — Several heads.** We split the dimensions into 2 heads of dimension 2, compute each attention, and concatenate.

```python
def head(X, Wq, Wk, Wv):
    q, k, v = X @ Wq, X @ Wk, X @ Wv
    return softmax_rows(q @ k.T / np.sqrt(q.shape[1])) @ v
h = 2
outputs = [head(X, Wq[:, i * 2:(i + 1) * 2], Wk[:, i * 2:(i + 1) * 2], Wv[:, i * 2:(i + 1) * 2]) for i in range(h)]
multi = np.concatenate(outputs, axis=1)
print(multi.shape, "| difference from the single head:", float(np.abs(multi - output).max()))
```
<!--output-->
```text
(4, 4) | difference from the single head: 2.9175532574183047
```

The rows sum to 1, the gap with PyTorch is of the order of $10^{-16}$, and the causal mask makes the matrix lower triangular: the first row looks only at the first token. The two heads of dimension 2 do **not** give back the single head of dimension 4: multi-head attention **is not** the same function as one wide head; it computes several independent attentions, which a last projection mixes together again.

*Going further.* Add the output projection $W_O$ and check that the number of parameters of the whole set $(W_Q,W_K,W_V,W_O)$ is $4d^2$.

### Application 2.4 — Training a mini-transformer, and questioning it

*Sections 2.2.5 to 2.2.8 of the book.* **Goal**: train the mini-transformer on a subsample, compare it with the baseline, and measure its **sensitivity to the order** of the words, which TF-IDF (without pairs of words) cannot have.

**Step 1 — Training on 2,000 reviews.**

```python
small = tr.sample(2000, random_state=0)
voc = tools.Vocabulary(small["text"].tolist(), min_freq=2)
mini = tools.train_classifier(small["text"].tolist(), small["y"].to_numpy(), voc, epochs=4)
p_te = tools.predict_class(mini, voc, te["text"].tolist())
print("parameters:", sum(p.numel() for p in mini.parameters()), "| test accuracy:", round(((p_te > 0.5) == te["y"].to_numpy()).mean(), 3))
```
<!--output-->
```text
parameters: 69842 | test accuracy: 0.931
```

**Step 2 — On the sentences outside the templates.**

```python
ps = tools.predict_class(mini, voc, tools.PROBES)
print("accuracy on the 48 sentences:", round(((ps > 0.5) == tools.Y_PROBES).mean(), 3))
```
<!--output-->
```text
accuracy on the 48 sentences: 0.521
```

**Step 3 — Sensitivity to order.** We shuffle the words of 300 test reviews and measure the average change in the predicted probability, for the mini-transformer and for a TF-IDF with words only.

```python
rng = np.random.default_rng(0)
sample = te["text"].iloc[:300].tolist()
shuffled = [" ".join(rng.permutation(t.split())) for t in sample]
vec1 = TfidfVectorizer(min_df=2).fit(tr["text"]); lr1 = LogisticRegression(max_iter=3000, C=3).fit(vec1.transform(tr["text"]), tr["y"])
gap_mini = np.abs(tools.predict_class(mini, voc, sample) - tools.predict_class(mini, voc, shuffled)).mean()
gap_tfidf = np.abs(lr1.predict_proba(vec1.transform(sample))[:, 1] - lr1.predict_proba(vec1.transform(shuffled))[:, 1]).mean()
print("average change in the probability: mini-transformer", round(gap_mini, 3), "| TF-IDF on words", round(gap_tfidf, 6))
```
<!--output-->
```text
average change in the probability: mini-transformer 0.002 | TF-IDF on words 0.0
```

The TF-IDF with words only is **perfectly insensitive** to order (no change at all: same bag of words). The mini-transformer is **almost** insensitive too (a change of a few thousandths): despite the positional encoding, it has learned, on this corpus where order brings little, to behave mostly like a bag of words. On the sentences outside the templates (52% correct), it does no better than the baseline (58%): attention does not replace pretraining (section 2.2.7). A model that can be sensitive to order is so only if **the data require it**.

*Going further.* Train with `layers=1` then `layers=3` and compare the accuracy and the number of parameters; measure the variation due to the seed (`seed=0, 1, 2`).

### Application 2.5 — Decoding from scratch

*Sections 2.3.3 and 2.3.4 of the book.* **Goal**: implement temperature, top-k and top-p on a small vocabulary, and check by simulation that the observed frequencies follow the probabilities.

**Step 1 — Temperature.** Five tokens, arbitrary scores.

```python
words = ["fast", "slow", "decent", "expensive", "perfect"]
z = np.array([2.0, 0.5, 1.2, -0.3, 1.8])
def probs(z, T=1.0):
    e = np.exp((z - z.max()) / T)
    return e / e.sum()
tab = pd.DataFrame({f"T={T}": probs(z, T) for T in (0.3, 1.0, 3.0)}, index=words).round(3)
tab.loc["entropy (bits)"] = [round(tools.entropy(probs(z, T)), 2) for T in (0.3, 1.0, 3.0)]
print(tab.to_string())
```
<!--output-->
```text
                T=0.3  T=1.0  T=3.0
fast            0.629  0.386  0.265
slow            0.004  0.086  0.161
decent          0.044  0.173  0.203
expensive       0.000  0.039  0.123
perfect         0.323  0.316  0.248
entropy (bits)  1.180  1.980  2.270
```

**Step 2 — Top-k and top-p.**

```python
def top_k(p, k):
    q = np.where(p >= np.sort(p)[-k], p, 0.0)
    return q / q.sum()
def top_p(p, threshold):
    order = np.argsort(-p); cum = np.cumsum(p[order])
    keep = order[: np.searchsorted(cum, threshold) + 1]
    q = np.zeros_like(p); q[keep] = p[keep]
    return q / q.sum()
p1 = probs(z)
print("top-2:", top_k(p1, 2).round(3), "| top-p 0.8:", top_p(p1, 0.8).round(3))
```
<!--output-->
```text
top-2: [0.55 0.   0.   0.   0.45] | top-p 0.8: [0.441 0.    0.198 0.    0.361]
```

**Step 3 — Checking by simulation.** We draw 100,000 tokens at $T=1$ and compare the frequencies with the probabilities.

```python
rng = np.random.default_rng(0)
draws = rng.choice(len(words), size=100000, p=p1)
freq = np.bincount(draws, minlength=len(words)) / len(draws)
print(pd.DataFrame({"theoretical": p1, "observed": freq}, index=words).round(3).to_string())
print("maximum gap:", round(float(np.abs(p1 - freq).max()), 4))
```
<!--output-->
```text
           theoretical  observed
fast             0.386     0.384
slow             0.086     0.088
decent           0.173     0.173
expensive        0.039     0.039
perfect          0.316     0.315
maximum gap: 0.0021
```

At $T=0.3$ the mass concentrates on the two best tokens ("fast" 0.63 and "perfect" 0.32; low entropy); at $T=3$, the distribution is close to uniform (entropy close to the maximum $\log_2 5\approx2.32$ bits). Top-p 0.8 keeps the most probable tokens until it reaches 80% of the mass: here three tokens, and their relative proportions are preserved.

*Going further.* Check that, as $T\to0$, the output tends to greedy decoding (a single token with probability 1), and that top-p = 1 changes nothing.

### Application 2.6 — BPE by hand

*Section 2.3.2 of the book.* **Goal**: train a BPE on the vocabulary of the reviews, then see how it splits a word it has never seen and a typo.

**Step 1 — The algorithm.** A word is a sequence of symbols ending with the mark `·`; at each step, we merge the most frequent pair of neighbors (weighted by the frequency of the words).

```python
def learn_bpe(word_freq, n_merges):
    corpus = {tuple(m) + ("·",): f for m, f in word_freq.items()}
    rules = []
    for _ in range(n_merges):
        pairs = Counter()
        for word, f in corpus.items():
            for a, b in zip(word, word[1:]):
                pairs[(a, b)] += f
        if not pairs:
            break
        a, b = max(pairs, key=pairs.get)
        rules.append((a, b))
        corpus = {merge(word, a, b): f for word, f in corpus.items()}
    return rules

def merge(word, a, b):
    out, i = [], 0
    while i < len(word):
        if i < len(word) - 1 and word[i] == a and word[i + 1] == b:
            out.append(a + b); i += 2
        else:
            out.append(word[i]); i += 1
    return tuple(out)
```

**Step 2 — Training on the reviews.** 200 merges on the words of the training reviews.

```python
word_freq = Counter(w for j in tokens_tr for w in j)
rules = learn_bpe(word_freq, 200)
print(rules[:8], "...", rules[-3:])
```
<!--output-->
```text
[('e', '·'), ('t', '·'), ('t', 'h'), ('y', '·'), ('d', '·'), ('e', 'r'), ('s', '·'), ('i', 'n')] ... [('in', 'd·'), ('with', 'out·'), ('k', 'ind·')]
```

**Step 3 — Splitting any word.** We apply the rules in the order in which they were learned.

```python
def split_word(word, rules):
    s = tuple(word) + ("·",)
    for a, b in rules:
        s = merge(s, a, b)
    return s
for word in ["delivery", "unbeatable", "delviery", "packaging"]:
    print(f"{word:11s} ->", " ".join(split_word(word, rules)))
```
<!--output-->
```text
delivery    -> delivery·
unbeatable  -> un b ea t ab le·
delviery    -> del v i er y·
packaging   -> packaging·
```

The frequent words ("delivery", "packaging") are reduced to a single symbol; a word **never seen**, such as "unbeatable", is split into **smaller pieces** that the BPE knows, without ever being "unknown"; the **typo** "delviery" is split into five short pieces ("del v i er y"). This is the big difference with a vocabulary of whole words.

*Going further.* Vary the number of merges (50, 200, 800) and plot the average number of tokens per word against this number.

### Application 2.7 — Semantic search with MiniLM

*Sections 2.4.2 and 2.2.7 of the book.* **Goal**: build a small search engine on 2,000 reviews with sentence embeddings, and compare it with TF-IDF.

**Step 1 — Encoding the reviews.** The model `paraphrase-multilingual-MiniLM-L12-v2` (118 M parameters) turns each review into a vector of 384 numbers; the vectors are normalized, so the dot product is the cosine.

```python
from sentence_transformers import SentenceTransformer
st = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
corpus = reviews.sample(2000, random_state=1).reset_index(drop=True)
E = st.encode(corpus["text"].tolist(), batch_size=128, normalize_embeddings=True)
print(E.shape)
```
<!--output-->
```text
(2000, 384)
```

**Step 2 — Two engines.**

```python
tf = TfidfVectorizer(min_df=2).fit(corpus["text"]); X_c = tf.transform(corpus["text"])
def search(query, method, k=5):
    if method == "tfidf":
        s = (X_c @ tf.transform([query]).T).toarray()[:, 0]
    else:
        s = E @ st.encode([query], normalize_embeddings=True)[0]
    return np.argsort(-s)[:k]
for q in ["My parcel arrived very late", "I find this too expensive"]:
    print("Query:", q)
    for m in ("tfidf", "minilm"):
        print(f"   {m:7s}", [corpus['topic'][j] + "/" + str(corpus['rating'][j]) for j in search(q, m)])
```
<!--output-->
```text
Query: My parcel arrived very late
   tfidf   ['quality/2', 'service/2', 'delivery/1', 'delivery/2', 'service/2']
   minilm  ['delivery/1', 'delivery/1', 'service/2', 'delivery/2', 'price/2']
Query: I find this too expensive
   tfidf   ['price/2', 'price/1', 'price/1', 'price/1', 'delivery/1']
   minilm  ['price/1', 'price/2', 'price/1', 'price/1', 'quality/1']
```

**Step 3 — Precision at 5 on the book's 15 queries.** A result is **relevant** if its main topic is that of the query and its rating is ≤ 2.

```python
res = []
for tp, qs in tools.QUERIES.items():
    rel = set(np.where((corpus["topic"] == tp) & (corpus["rating"] <= 2))[0])
    for q in qs:
        res.append([tools.precision_at_k(search(q, m, 5), rel, 5) for m in ("tfidf", "minilm")])
res = np.array(res)
print("average precision at 5: TF-IDF", res[:, 0].mean().round(3), "| MiniLM", res[:, 1].mean().round(3), "| queries:", len(res))
```
<!--output-->
```text
average precision at 5: TF-IDF 0.493 | MiniLM 0.6 | queries: 15
```

On this subcorpus, MiniLM is **ahead** (0.60 against 0.49), as it is on the book's 8,000 reviews (0.72 against 0.61). But both figures lose about 12 points when the corpus changes, and the gap (11 points) is barely larger than its standard error (9 points, over 15 queries): the measurement is noisy. MiniLM finds reviews on the same **topic** even without a word in common, but it does not always respect the **tone**: about one in five of its on-topic results has a rating of 3 or more. And the measurement depends on the "main topic" label, which is imperfect for reviews that mix several topics.

*Going further.* Combine the two scores (for example the sum of the reciprocal ranks): does a **hybrid** search do better than each one alone?

### Application 2.8 — A minimal RAG

*Section 2.5.3 of the book.* **Goal**: build the chain *index → retrieve → build the prompt*, and evaluate each link. No generation model is used here: we are interested in what we send to the model.

**Step 1 — Knowledge base and questions.** Eight passages (invented) and nine questions, one of which has no answer in the base.

```python
BASE = ["Returns are accepted for 14 days after receipt, with the product in its original packaging.",
        "Shipping is free from $60 of purchases; below that, it costs $5.90.",
        "Customer service answers from Monday to Friday, 9 am to 5 pm, by email or by phone.",
        "The refund is made within 7 working days of receiving the return, to the original payment method.",
        "Standard delivery takes 3 to 5 working days; express delivery takes 24 hours for an extra $9.",
        "A product damaged on receipt is replaced free of charge if the claim is made within 48 hours with a photo.",
        "Gift cards are valid for one year and are non-refundable.",
        "Product A is guaranteed for two years against manufacturing defects."]
QUESTIONS = ["How long do I have to send an item back?", "From what amount is delivery free?",
             "When can I reach someone on the phone?", "How soon will I get my money back?",
             "Can I get my order the next day?", "My parcel arrived broken, what should I do?",
             "How long does the warranty on product A last?", "Can I get my money back on a gift card?", "What is the price of product A?"]
EXPECTED = [0, 1, 2, 3, 4, 5, 7, 6, None]
E_base = st.encode(BASE, normalize_embeddings=True); E_q = st.encode(QUESTIONS, normalize_embeddings=True)
scores = E_q @ E_base.T
rank = np.argsort(-scores, axis=1)
answerable = [i for i, a in enumerate(EXPECTED) if a is not None]
for k in (1, 3):
    print(f"hits at rank {k}:", sum(EXPECTED[i] in rank[i, :k] for i in answerable), "out of", len(answerable))
```
<!--output-->
```text
hits at rank 1: 6 out of 8
hits at rank 3: 7 out of 8
```

**Step 2 — Building the prompt.** We insert the three best passages, numbered so that the model can **cite** them, and the instruction to refuse if it does not know.

```python
def build_prompt(question, k=3):
    passages = "\n".join(f"[{n + 1}] {BASE[j]}" for n, j in enumerate(rank[QUESTIONS.index(question), :k]))
    return ("Answer the question in English from the passages below and cite the number of the passage used. "
            f"If the answer is not there, answer \"I don't know\".\n\nPassages:\n{passages}\n\nQuestion: {question}")
print(build_prompt(QUESTIONS[5]))
```
<!--output-->
```text
Answer the question in English from the passages below and cite the number of the passage used. If the answer is not there, answer "I don't know".

Passages:
[1] A product damaged on receipt is replaced free of charge if the claim is made within 48 hours with a photo.
[2] Shipping is free from $60 of purchases; below that, it costs $5.90.
[3] Standard delivery takes 3 to 5 working days; express delivery takes 24 hours for an extra $9.

Question: My parcel arrived broken, what should I do?
```

**Step 3 — Can we refuse with a threshold?** The best score of the question outside the base, compared with those of the questions that have an answer.

```python
best = scores.max(axis=1)
print("scores of the questions with an answer:", best[answerable].round(2))
print("score of the question outside the base:", best[8].round(2))
```
<!--output-->
```text
scores of the questions with an answer: [0.59 0.61 0.53 0.59 0.38 0.26 0.48 0.6 ]
score of the question outside the base: 0.36
```

The expected passage is in first position for 6 questions out of 8, and among the first three for 7: providing **three** passages rather than one makes up for some of the retrieval errors, not all of them (for "Can I get my order the next day?", the passage on express delivery comes only fourth). The question outside the base has a score **within the range of the questions that have an answer** (0.36, between 0.26 and 0.61): no threshold cleanly separates the two cases, and a generation model given these passages could **invent** an answer. Hence the citations and the refusal tests of the book (section 2.5.3).

*Going further.* Plug a generation model (SmolLM2, see the book) into `build_prompt`, and evaluate, on the nine questions, the share of correct answers **and** the share of justified refusals.

## Exercises

### Exercise 2.1 ⭐ — Stop words and negation (section 2.1.1)

1. In our training reviews, what proportion of the negative reviews contain the token "not", and what proportion of the positive ones?
2. Remove "not" from the text before vectorizing, and compare the accuracy of the baseline (TF-IDF on words only, logistic regression) with and without this removal.
3. Why is it dangerous for sentiment analysis to remove "not" as a stop word?

### Exercise 2.2 ⭐ — Stemming with an axe (section 2.1.1)

Write a function that removes the endings "-ment", "-ly", "-es" and "-s" from a word (if at least four letters remain). Apply it to "parcels", "parcel", "reasonably", "reasonable", "deliveries", "delivery". Which words are rightly grouped together? Which should be, but are not?

### Exercise 2.3 ⭐⭐ — The idf of `scikit-learn` (section 2.1.3)

Take three documents: "alpha beta", "alpha gamma" and "alpha delta". Compute by hand $\text{idf}(\text{alpha})$ and $\text{idf}(\text{beta})$ with $\ln(N/\text{df})$, then with the smoothed formula of `scikit-learn`, $\ln\frac{1+N}{1+\text{df}}+1$. Check with `TfidfVectorizer`. What property does the smoothed formula have for a word present in all the documents?

### Exercise 2.4 ⭐⭐ — The unknown words (section 2.1.5)

Among the 48 sentences outside the templates, what proportion of the **words** is missing from the vocabulary of the baseline (with the model's own split, `vec.build_tokenizer()`)? Is this proportion higher for the misclassified sentences than for the correctly classified ones? What do you conclude about the explanation "the errors come from the unknown words"?

### Exercise 2.5 ⭐⭐ — Attention with two tokens (section 2.2.2)

Two tokens $x_1=(1,0)$, $x_2=(0,1)$; $W_Q=\begin{pmatrix}2&0\\0&1\end{pmatrix}$, $W_K=W_V=I$. Compute by hand the matrix of attention weights $A$ and the output, with $d_k=2$, and check numerically.

### Exercise 2.6 ⭐⭐⭐ — The variance of the scores, and equivariance (sections 2.2.3 and 2.2.4)

1. Prove that if the components of $q$ and $k$ are independent, with mean 0 and variance 1, then $\mathrm{Var}(q\cdot k)=d_k$.
2. Prove that attention without positions is permutation equivariant: if $P$ is a permutation matrix, $\text{Att}(PX)=P\,\text{Att}(X)$.
3. Check the first property by simulation for $d_k=16$.

### Exercise 2.7 ⭐⭐ — Counting the parameters (section 2.2.5)

A transformer has 12 blocks of dimension $d=768$ (per-token network of width $4d$) and a vocabulary of 30,000 tokens. Estimate the number of parameters of the blocks (formula $12d^2+13d$ per block) and of the input embeddings. What share of the total do the embeddings represent?

### Exercise 2.8 ⭐⭐ — The price of length (section 2.2.6)

A model has 32 heads and 40 layers. If we stored the **whole** attention matrix in 16-bit floats (2 bytes) for a text of $n$ tokens, how much memory would it take for $n=2{,}048$ and for $n=32{,}768$? By what factor is the memory multiplied when $n$ is multiplied by 16? Why do modern implementations avoid storing this matrix?

### Exercise 2.9 ⭐ — Temperature (section 2.3.4)

Scores $z=(2,\,1,\,0)$. Compute the softmax probabilities for $T=1$, $T=0.5$ and $T=2$. What are the limits as $T\to0$ and $T\to\infty$? What happens to the entropy?

### Exercise 2.10 ⭐⭐ — Top-k against top-p (section 2.3.4)

Two distributions over ten tokens: (a) $(0.91,\,0.01,\,0.01,\dots)$, where the remaining mass is spread equally over the nine others; (b) uniform (0.1 each). For each one, how many tokens are kept by top-k with $k=5$ and by top-p with $p=0.85$? Which flaw of top-k does this illustrate?

### Exercise 2.11 ⭐⭐ — BPE by hand (section 2.3.2)

Corpus (word: frequency): "sap" 5, "sappy" 2, "happy" 6, "happily" 3. Starting from the characters with an end-of-word mark, carry out by hand the **first three** merges of BPE (in a tie, keep the first pair met in the order of the corpus) and give the split of "happy". Check with the code of application 2.6.

### Exercise 2.12 ⭐⭐ — Evaluating a search (section 2.4.2)

A query has 4 relevant documents (out of 1,000). The engine returns, in this order, documents whose relevance is: 1, 0, 1, 0, 0, 1, 0, 0, 0, 1. Compute the precision at 3, at 5 and at 10, the recall at 5, and the **reciprocal rank** (the inverse of the rank of the first relevant one). What are the limits of an average precision at 5 over fifteen queries?

### Exercise 2.13 ⭐⭐ — The exploding vocabulary (section 2.4.4)

Measure, on the reviews, the **growth of the vocabulary**: the number of distinct words as a function of the number of reviews read (100, 500, 2,000, 8,000), with the surface forms, then after lowercasing, and after stemming with an axe. What do you observe on this corpus? Why would a language that attaches articles and pronouns to words see its curve rise faster?

### Exercise 2.14 ⭐⭐ — Evaluating a RAG (section 2.5.3)

A RAG answers 100 questions: the retrieval puts the right passage at rank 1 for 70 questions and at rank 2 or 3 for 15; for the other 15, it is not in the first three. When the right passage is in the prompt, the model answers correctly in 90% of the cases; when it is not, in 10% of the cases (by luck or general knowledge). What is the share of correct answers if we provide **one** passage (rank 1)? If we provide **three**? Give two reasons not to provide all the available passages.

## Solutions

### Solution 2.1

1. "not" appears in about 49% of the negative reviews against 28% of the positive ones (see the calculation below).
2. Removing "not" changes **practically nothing** in the accuracy on this corpus (0.943 with, 0.944 without: one review out of 1,692): other clues remain in each review. This does not make the removal harmless elsewhere.
3. "Not" reverses the meaning of the neighboring words: without it, "not satisfied" and "satisfied" become identical.

```python
neg = tr[tr["y"] == 0]["text"].apply(lambda s: "not" in tools.tokenize(s)).mean()
pos = tr[tr["y"] == 1]["text"].apply(lambda s: "not" in tools.tokenize(s)).mean()
def accuracy(remove):
    f = (lambda s: " ".join(w for w in tools.tokenize(s) if w != "not")) if remove else (lambda s: s)
    v = TfidfVectorizer(min_df=2).fit(tr["text"].map(f))
    m = LogisticRegression(max_iter=3000, C=3).fit(v.transform(tr["text"].map(f)), tr["y"])
    return m.score(v.transform(te["text"].map(f)), te["y"])
print(f'"not" in {neg:.1%} of the negative reviews and {pos:.1%} of the positive ones | accuracy with: {accuracy(False):.3f}, without: {accuracy(True):.3f}')
```
<!--output-->
```text
"not" in 49.3% of the negative reviews and 28.1% of the positive ones | accuracy with: 0.943, without: 0.944
```

### Solution 2.2

"parcels" and "parcel" are rightly grouped ("parcel"). "reasonably" becomes "reasonab" while "reasonable" stays "reasonable": they should be grouped, and are not. "deliveries" becomes "deliveri" while "delivery" stays "delivery": not grouped either. Stemming with an axe is **simple and imperfect**: it groups the regular plurals well and misses the words whose spelling changes at the end ("-y" and "-ies", "-le" and "-ly").

```python
def stem(word):
    for suf in ("ment", "ly", "es", "s"):
        if word.endswith(suf) and len(word) - len(suf) >= 4:
            return word[: -len(suf)]
    return word
for m in ["parcels", "parcel", "reasonably", "reasonable", "deliveries", "delivery"]:
    print(f"{m:11s} -> {stem(m)}")
```
<!--output-->
```text
parcels     -> parcel
parcel      -> parcel
reasonably  -> reasonab
reasonable  -> reasonable
deliveries  -> deliveri
delivery    -> delivery
```

### Solution 2.3

With $N=3$: "alpha" is in all 3 documents, "beta" in only one. Textbook version: $\text{idf}(\text{alpha})=\ln1=0$, $\text{idf}(\text{beta})=\ln3\approx1.099$. Smoothed version: $\text{idf}(\text{alpha})=\ln\frac44+1=1$, $\text{idf}(\text{beta})=\ln\frac42+1\approx1.693$. The smoothed formula guarantees that a word present everywhere keeps a **strictly positive weight** (1), instead of being erased (0).

```python
tv = TfidfVectorizer(norm=None).fit(["alpha beta", "alpha gamma", "alpha delta"])
print(dict(zip(tv.get_feature_names_out(), tv.idf_.round(3))), "| by hand:", round(math.log(4 / 2) + 1, 3), round(math.log(3), 3))
```
<!--output-->
```text
{'alpha': np.float64(1.0), 'beta': np.float64(1.693), 'delta': np.float64(1.693), 'gamma': np.float64(1.693)} | by hand: 1.693 1.099
```

### Solution 2.4

Over all the sentences, 39% of the words are unknown, and this share is **similar** for the correctly and incorrectly classified sentences (about 40% in both cases, a little less for the wrong ones). The hypothesis "the errors come from the unknown words" therefore does not hold as it stands: the correctly classified sentences also contain many unknown words; a sentence is classified correctly when the few known words carry the right sign, and incorrectly when they are ambiguous. A hypothesis must be **tested**, not assumed.

```python
known = set(vec.vocabulary_)
p = model.predict_proba(vec.transform(tools.PROBES))[:, 1]
correct = (p > 0.5) == tools.Y_PROBES
split_words = vec.build_tokenizer()
unk = np.array([np.mean([w not in known for w in split_words(s.lower())]) for s in tools.PROBES])
overall = np.mean([w not in known for s in tools.PROBES for w in split_words(s.lower())])
print("share of unknown words: overall", overall.round(3), "| correct sentences", unk[correct].mean().round(3), "| wrong sentences", unk[~correct].mean().round(3))
```
<!--output-->
```text
share of unknown words: overall 0.39 | correct sentences 0.43 | wrong sentences 0.39
```

### Solution 2.5

The raw scores $Q K^\top$: $q_1=(2,0)$, $q_2=(0,1)$, $k_1=(1,0)$, $k_2=(0,1)$ give $\begin{pmatrix}2&0\\0&1\end{pmatrix}$; divided by $\sqrt2$: $\begin{pmatrix}1.414&0\\0&0.707\end{pmatrix}$. The softmax, row by row, gives $A_{1\cdot}=(0.804,\;0.196)$ and $A_{2\cdot}=(0.330,\;0.670)$; the output (with $V=X$) is therefore $\begin{pmatrix}0.804&0.196\\0.330&0.670\end{pmatrix}$ (the matrix $A$ itself, because $V=I$).

```python
X = np.array([[1., 0.], [0., 1.]]); Wq = np.diag([2., 1.])
S = (X @ Wq) @ X.T / np.sqrt(2)
A = np.exp(S) / np.exp(S).sum(axis=1, keepdims=True)
print(A.round(3)); print((A @ X).round(3))
```
<!--output-->
```text
[[0.804 0.196]
 [0.33  0.67 ]]
[[0.804 0.196]
 [0.33  0.67 ]]
```

### Solution 2.6

1. $q\cdot k=\sum_mq_mk_m$. The terms $q_mk_m$ are independent, with mean $E[q_m]E[k_m]=0$ and variance $E[q_m^2k_m^2]=E[q_m^2]E[k_m^2]=1$ (independence of $q_m$ and $k_m$). The variance of a sum of independent terms is the sum of the variances: $\mathrm{Var}(q\cdot k)=d_k$.
2. For $X'=PX$: $Q'=PXW_Q=PQ$, and likewise $K'=PK$, $V'=PV$. Then $Q'K'^\top=PQK^\top P^\top$. The row-by-row softmax commutes with the permutation of the rows **and** of the columns (it normalizes each row, over a set of columns that $P^\top$ merely reorders): $\text{softmax}(PSP^\top)=P\,\text{softmax}(S)P^\top$. So $A'V'=PAP^\top\,PV=PAV$ because $P^\top P=I$: the output is permuted like the input.
3. See the code.

```python
rng = np.random.default_rng(0)
q = rng.standard_normal((200000, 16)); k = rng.standard_normal((200000, 16))
print("variance of q·k:", round(float((q * k).sum(axis=1).var()), 2), "(theory: 16)")
```
<!--output-->
```text
variance of q·k: 15.96 (theory: 16)
```

### Solution 2.7

Per block: $12\times768^2+13\times768=7{,}077{,}888+9{,}984=7{,}087{,}872$; for 12 blocks: about 85.1 M. The input embeddings: $30{,}000\times768=23.04$ M. Total ≈ 108 M, of which the embeddings make up about **21%**.

```python
d, L, V = 768, 12, 30000
blocks = L * (12 * d**2 + 13 * d); emb = V * d
print(f"blocks: {blocks / 1e6:.1f} M | embeddings: {emb / 1e6:.2f} M | share of the embeddings: {emb / (blocks + emb):.1%}")
```
<!--output-->
```text
blocks: 85.1 M | embeddings: 23.04 M | share of the embeddings: 21.3%
```

### Solution 2.8

The whole matrix costs $n^2\times2$ bytes, per head and per layer, so $n^2\times2\times32\times40$ bytes. For $n=2{,}048$: about 10.7 GB; for $n=32{,}768$: about **2.7 TB**. The memory is multiplied by $16^2=256$. Modern implementations compute attention **block by block**, without ever writing the whole matrix in fast memory (and recompute what backpropagation needs).

```python
for n in (2048, 32768):
    print(f"n = {n:6d}: {n * n * 2 * 32 * 40 / 1e9:10.1f} GB")
```
<!--output-->
```text
n =   2048:       10.7 GB
n =  32768:     2748.8 GB
```

### Solution 2.9

The softmax of $(2,1,0)$: $e^2=7.389$, $e^1=2.718$, $e^0=1$, sum 11.107: $T=1$ gives $(0.665,\;0.245,\;0.090)$. At $T=0.5$ ($z/T=(4,2,0)$): $(0.867,\;0.117,\;0.016)$; at $T=2$ ($(1,\,0.5,\,0)$): $(0.506,\;0.307,\;0.186)$. Limits: $T\to0$ gives the distribution (1, 0, 0) (greedy decoding, entropy 0); $T\to\infty$ gives $(\frac13,\frac13,\frac13)$ (maximum entropy $\log_23\approx1.585$ bits).

```python
z = np.array([2., 1., 0.])
for T in (0.01, 0.5, 1, 2, 100):
    pT = tools.softmax(z / T)
    print(f"T={T:<5} p={pT.round(3)}  entropy={tools.entropy(pT):.3f} bits")
```
<!--output-->
```text
T=0.01  p=[1. 0. 0.]  entropy=0.000 bits
T=0.5   p=[0.867 0.117 0.016]  entropy=0.636 bits
T=1     p=[0.665 0.245 0.09 ]  entropy=1.201 bits
T=2     p=[0.506 0.307 0.186]  entropy=1.472 bits
T=100   p=[0.337 0.333 0.33 ]  entropy=1.585 bits
```

### Solution 2.10

(a) A concentrated distribution: top-p 0.85 keeps **only one token** (0.91 ≥ 0.85), whereas top-k with $k=5$ keeps 5, four of them almost zero. (b) A flat distribution: top-p 0.85 keeps **9 tokens** (9 × 0.1 = 0.9 ≥ 0.85), while top-k with $k=5$ keeps only 5 and **arbitrarily eliminates** tokens as probable as those it keeps. Top-k ignores the **shape** of the distribution; top-p adapts to it.

```python
pa = np.array([0.91] + [0.09 / 9] * 9); pb = np.full(10, 0.1)
for name, p_ in (("(a) concentrated", pa), ("(b) flat", pb)):
    print(name, "| top-k=5:", int((tools.decoding_probs(np.log(p_), top_k=5) > 0).sum()), "token(s) | top-p=0.85:", int((tools.decoding_probs(np.log(p_), top_p=0.85) > 0).sum()), "token(s)")
```
<!--output-->
```text
(a) concentrated | top-k=5: 5 token(s) | top-p=0.85: 1 token(s)
(b) flat | top-k=5: 5 token(s) | top-p=0.85: 9 token(s)
```

### Solution 2.11

Words (with their end): s a p · (5), s a p p y · (2), h a p p y · (6), h a p p i l y · (3). Pairs: (a,p) = 5+2+6+3 = 16, (p,p) = 2+6+3 = 11, (y,·) = 2+6+3 = 11, (h,a) = 9, (p,y) = 8, (s,a) = 7. **Merge 1**: (a, p), the most frequent (16), gives "ap". After this merge: (ap, p) = 11, (y, ·) = 11, (h, ap) = 9, (p, y) = 8. There is a tie between (ap, p) and (y, ·); (ap, p) is met first (in "sappy"), hence **merge 2**: "app". After it, (y, ·) = 11 is still the most frequent (ahead of (h, app) = 9 and (app, y) = 8): **merge 3**: "y·". Split of "happy": "h", "app", "y·".

```python
f = learn_bpe({"sap": 5, "sappy": 2, "happy": 6, "happily": 3}, 3)
print(f, "| happy ->", split_word("happy", f))
```
<!--output-->
```text
[('a', 'p'), ('ap', 'p'), ('y', '·')] | happy -> ('h', 'app', 'y·')
```

### Solution 2.12

Relevance: 1, 0, 1, 0, 0, 1, 0, 0, 0, 1. Precision at 3 = 2/3 ≈ 0.667; at 5 = 2/5 = 0.4; at 10 = 4/10 = 0.4. Recall at 5 = 2/4 = 0.5. Reciprocal rank = 1/1 = 1. An average precision at 5 over 15 queries is **very noisy** (a single result shifts a query by 0.2, that is, the average by 0.013), depends on the quality of the relevance judgments, ignores the order within the first five and says nothing about recall.

```python
rel = np.array([1, 0, 1, 0, 0, 1, 0, 0, 0, 1])
print({k: round(rel[:k].mean(), 3) for k in (3, 5, 10)}, "| recall@5:", rel[:5].sum() / 4, "| reciprocal rank:", 1 / (1 + int(np.argmax(rel))))
```
<!--output-->
```text
{3: np.float64(0.667), 5: np.float64(0.4), 10: np.float64(0.4)} | recall@5: 0.5 | reciprocal rank: 1.0
```

### Solution 2.13

The vocabulary grows **more slowly** than the number of reviews (216 forms at 100 reviews, 708 at 8,000: Heaps' law). On this corpus of templates, lowercasing mostly brings together the words that open a sentence and their usual form (708 → 653), and stemming reduces almost nothing more (653 → 646); on a real corpus, the gap would be much larger. In a language that attaches articles, conjunctions and pronouns to words, each base word appears in many rare surface forms: the **curve rises faster and does not level off**, hence a larger vocabulary, more unknown words, and the need to normalize or to switch to subwords.

```python
import re
forms = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?|[!?]")            # same split as tools.tokenize, but keeping the capitals
rng = np.random.default_rng(0)
order = rng.permutation(len(reviews))
def growth(f):
    out = {}
    for n in (100, 500, 2000, 8000):
        out[n] = len({f(w) for i in order[:n] for w in forms.findall(reviews["text"].iloc[i])})
    return out
print(pd.DataFrame({"surface forms": growth(lambda w: w), "lowercase": growth(lambda w: w.lower()), "stemming": growth(lambda w: stem(w.lower()))}).to_string())
```
<!--output-->
```text
      surface forms  lowercase  stemming
100             216        194       193
500             322        286       281
2000            439        396       390
8000            708        653       646
```

### Solution 2.14

With **one** passage: $0.70\times0.9+0.30\times0.1=0.63+0.03=0.66$. With **three**: the right passage is in the prompt in $70+15=85$ cases: $0.85\times0.9+0.15\times0.1=0.765+0.015=0.78$. Providing too many passages is bad for two reasons: the **cost and the latency** increase with the length of the prompt (and the context window is limited), and irrelevant passages **distract** the model and increase the risk of a wrong answer (a hypothesis that we test by measuring the share of correct answers as a function of $k$).

```python
p1 = 0.70 * 0.9 + 0.30 * 0.1; p3 = 0.85 * 0.9 + 0.15 * 0.1
print("one passage:", round(p1, 3), "| three passages:", round(p3, 3))
```
<!--output-->
```text
one passage: 0.66 | three passages: 0.78
```
