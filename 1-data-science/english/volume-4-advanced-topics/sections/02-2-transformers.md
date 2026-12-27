## 2.2 Transformers

> 💡 **Intuition.** In a sentence, each word needs to **look at the others** to know what it means: "not" modifies "really", "fair" changes meaning depending on whether we are talking about a price or an event with stalls. The transformer generalizes this idea: at each layer, **each token builds its new vector as a weighted average of the vectors of all the others**, the weights being computed from the content. This operation, **attention**, is the only new mechanism; all the rest of the architecture we have seen before (linear layers, residuals, normalization, the backpropagation of chapter 1).

This section takes the mechanism apart on an example so small that we compute it by hand, justifies each detail of the formula, then assembles a **mini-transformer** trained on our reviews, and compares it honestly with a pretrained model.

### 2.2.1 The problem that attention solves

The recurrent networks of chapter 1 (section 1.3) read a text **word by word**, summarizing everything they have read in a vector of fixed size. This bottleneck causes two problems: the information of a distant word fades (the gradient is diluted at each step), and the computation is **sequential**: we cannot process the tenth word before the ninth, which prevents us from taking full advantage of the parallel computing of modern processors.

Attention removes both: all the words are processed **at the same time**, and two words, however far apart, are connected **directly**, in a single step.

### 2.2.2 Attention, computed by hand

Each token of the sentence is represented by a vector $x_i$. From $x_i$, attention makes three vectors through three learned **linear projections**:

- a **query** $q_i=x_iW_Q$: "what is this word looking for?";
- a **key** $k_i=x_iW_K$: "what can this word tell us about?";
- a **value** $v_i=x_iW_V$: "what this word contributes if it is looked at".

Token $i$ compares its query with the key of **each** token $j$ through a dot product, normalizes the scores with a softmax, and averages the values with these weights:

$$\text{Attention}(Q,K,V)=\text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V.$$

The rows of $Q$, $K$ and $V$ are the vectors of all the tokens; $QK^\top$ is therefore an $n\times n$ matrix of scores, where $n$ is the number of tokens; the softmax is applied **row by row**, so that each row of weights sums to 1.

**A minimal example.** Three tokens in dimension 2: $x_1=(1,0)$, $x_2=(0,1)$, $x_3=(1,1)$. To keep things simple, let us set $W_Q=W_K=W_V=I$ (the three projections change nothing), so $Q=K=V=X$.

1. The raw scores $XX^\top$ are the pairwise dot products: $x_1\cdot x_1=1$, $x_1\cdot x_2=0$, $x_1\cdot x_3=1$, and so on.
2. We divide by $\sqrt{d_k}=\sqrt2\approx1.41$.
3. We apply the softmax to each row: for token 1, the softmax of $(1,0,1)/\sqrt2$ gives the weights $(0.401,\;0.198,\;0.401)$.
4. The new representation of token 1 is the weighted average $a_{11}x_1+a_{12}x_2+a_{13}x_3=(0.802,\;0.599)$.

```python
X = np.array([[1., 0.], [0., 1.], [1., 1.]])
scores = X @ X.T / np.sqrt(2)
A = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)    # softmax, row by row
output = A @ X
print(A.round(3)); print(output.round(3))
```
<!--output-->
```text
[[0.401 0.198 0.401]
 [0.198 0.401 0.401]
 [0.248 0.248 0.503]]
[[0.802 0.599]
 [0.599 0.802]
 [0.752 0.752]]
```

Token 1 gives the most weight to itself and to token 3 (which resembles it: a dot product of 1) and the least to token 2 (orthogonal). The result is a "mixed" vector, closer to what its neighborhood contains. A cross-check: PyTorch's function `scaled_dot_product_attention`, used in real models, gives the same matrix (maximum difference below $10^{-12}$).

```python hide
import torch.nn.functional as F
Xt = torch.tensor(X, dtype=torch.float64)
ref = F.scaled_dot_product_attention(Xt[None], Xt[None], Xt[None])[0].numpy()
NUM("a11", A[0, 0]); NUM("a12", A[0, 1]); NUM("a13", A[0, 2]); NUM("s1x", output[0, 0]); NUM("s1y", output[0, 1])
NUM("row_sums", A.sum(axis=1).max()); NUM("gap_sdpa", np.abs(ref - output).max())
```
<!--output-->
```text
NUM a11 0.4011120926797859
NUM a12 0.1977758146404282
NUM a13 0.4011120926797859
NUM s1x 0.8022241853595719
NUM s1y 0.5988879073202141
NUM row_sums 1.0
NUM gap_sdpa 0.0
```

Three remarks on this calculation, which hold for all transformers:

- **The weights come from the content**, not from the position: they are dot products between learned vectors. A word "looks for" those whose key resembles its query.
- **The weighted sum is a differentiable operation**: the projections $W_Q,W_K,W_V$ are learned by backpropagation (chapter 1, section 1.1) like any other weight.
- **The whole sentence is processed by two matrix products** ($QK^\top$ then $AV$): this is what makes the architecture so efficient on parallel hardware.

> 📒 **Practice.** Workbook, chapter 2: application 2.3 (attention from scratch), exercises 2.5 and 2.6.

### 2.2.3 Why divide by $\sqrt{d_k}$?

This detail of the formula is not decorative. Suppose that the components of $q$ and $k$ are independent, with mean 0 and variance 1. Then $q\cdot k=\sum_{m=1}^{d_k}q_mk_m$ is a sum of $d_k$ independent terms, each with mean 0 and variance $E[q_m^2]E[k_m^2]=1$; its variance is therefore **$d_k$** and its standard deviation $\sqrt{d_k}$. The larger the dimension, the more spread out the scores.

Now, the softmax of very spread-out scores is almost **"all or nothing"**: it puts nearly all the weight on the best score, and its gradient becomes tiny (the softmax is saturated). Dividing by $\sqrt{d_k}$ brings the variance of the scores back to 1, whatever the dimension. We check this by simulation (10,000 Gaussian queries, each compared with 10 Gaussian keys):

```python hide-code
rng = np.random.default_rng(0)
rows = []
for dk in (4, 64, 512):
    q = rng.standard_normal((10000, dk)); k = rng.standard_normal((10000, 10, dk))
    s = np.einsum("nd,nmd->nm", q, k)
    p_raw, p_sc = [np.mean([tools.softmax(l).max() for l in s[:2000] / f]) for f in (1, np.sqrt(dk))]
    rows.append((dk, s.var(), (s / np.sqrt(dk)).var(), p_raw, p_sc))
print(pd.DataFrame(rows, columns=["d_k", "variance of scores", "after division", "max weight (raw)", "max weight (divided)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 d_k  variance of scores  after division  max weight (raw)  max weight (divided)
   4                4.03            1.01              0.50                  0.31
  64               63.73            1.00              0.86                  0.32
 512              514.88            1.01              0.95                  0.32
```

```python hide
for dk, v, v2, pb, pe_ in rows:
    NUM(f"var_{dk}", v); NUM(f"pmax_raw_{dk}", pb); NUM(f"pmax_scaled_{dk}", pe_)
```
<!--output-->
```text
NUM var_4 4.029464853164176
NUM pmax_raw_4 0.49737398780269576
NUM pmax_scaled_4 0.3061899908521982
NUM var_64 63.733180110048046
NUM pmax_raw_64 0.8602472896205832
NUM pmax_scaled_64 0.31978424529120536
NUM var_512 514.8784937513072
NUM pmax_raw_512 0.95165539261555
NUM pmax_scaled_512 0.319139501941348
```

The variance of the raw scores follows $d_k$ (≈ 4, 64, 512) and that of the divided scores stays at 1. The consequence: with 10 possible keys, the largest weight of an attention **without** division reaches 0.95 in dimension 512 (the softmax has picked a winner), whereas with the division it stays at 0.32, close to the value obtained in dimension 4 (0.31). The model thus keeps a usable gradient in every dimension.

### 2.2.4 Positions: without them, a transformer is a bag of words

Look at the formula: if we permute the input tokens, the rows of $Q$, $K$ and $V$ are permuted in the same way, and the result is **the same output, permuted** (we say that attention is permutation *equivariant*). In other words, without extra information, "the dog bites the man" and "the man bites the dog" produce the same vectors, simply arranged in a different order: it is a bag of words. We check this numerically with the attention layer of our mini-transformer:

```python hide
torch.manual_seed(0)
att = tools.Attention(16, 4).eval()
x = torch.randn(1, 6, 16); perm = torch.tensor([3, 0, 5, 1, 4, 2])
with torch.no_grad():
    without = (att(x[:, perm]) - att(x)[:, perm]).abs().max().item()
    pe = torch.tensor(tools.sinusoidal_encoding(6, 16), dtype=torch.float)
    with_ = (att((x + pe)[:, perm]) - att(x + pe)[:, perm]).abs().max().item()
    # variant: we permute the words but not the positions
    order_ = (att(x[:, perm] + pe) - att(x + pe)[:, perm]).abs().max().item()
NUM("gap_perm_without", without); NUM("gap_perm_with", with_); NUM("gap_order", order_)
```
<!--output-->
```text
NUM gap_perm_without 8.940696716308594e-08
NUM gap_perm_with 8.940696716308594e-08
NUM gap_order 0.09115107357501984
```

When positions are ignored, the gap between "output of the permuted words" and "permutation of the output" stays below $10^{-7}$ (numerical rounding). If, on the other hand, we **add a position code to each vector before the attention** and permute the **words** while leaving the positions in place, the gap becomes 0.09: attention now tells the two sentences apart.

The historical solution is the **sinusoidal positional encoding**: the vector of position $p$ has components

$$PE_{p,2i}=\sin\!\left(\frac{p}{10000^{2i/d}}\right),\qquad PE_{p,2i+1}=\cos\!\left(\frac{p}{10000^{2i/d}}\right).$$

Each pair of dimensions is a **clock** with a different period: the first ones turn fast (they distinguish neighboring positions), the last ones slowly (they locate the area of the sentence). Two different positions always have different codes, and the code of a position shifted by $\delta$ is obtained by a **rotation** of the code of the original position (addition formulas for sine and cosine), which makes it easier to learn "three words further on". Recent models use other variants (learned positions, rotary encodings), but the principle remains: **order is injected from the outside**.

```python hide
pe = tools.sinusoidal_encoding(40, 48)
fig, ax = plt.subplots(figsize=(7.2, 3.6))
im = ax.imshow(pe.T, aspect="auto", cmap="RdBu_r", vmin=-1, vmax=1); ax.grid(False)
ax.set_xlabel("position in the sentence"); ax.set_ylabel("dimension of the vector"); ax.set_title("Sinusoidal positional encoding (40 positions, 48 dimensions)", fontsize=10)
fig.colorbar(im, ax=ax, label="value", shrink=0.85)
style.save(fig, "ch02-positional-encoding.png")
dist = np.linalg.norm(pe[:, None] - pe[None], axis=-1)
NUM("dist_min_pos", dist[np.triu_indices(40, 1)].min())
```
<!--output-->
```text
figure: ch02-positional-encoding.png
NUM dist_min_pos 1.3277961669243408
```

![Sinusoidal positional encoding: each column is the code of one position. The dimensions at the top (small indices) oscillate fast, those at the bottom slowly.](figures/ch02-positional-encoding.png)

### 2.2.5 Several heads, residuals, normalization: the transformer block

A single attention can only look at "one thing at a time". So we run several in parallel, the **heads**: we split the vectors into $h$ subspaces of dimension $d/h$, each head has its own $W_Q,W_K,W_V$ and computes its own attention, then we **concatenate** the results and mix them again with a last projection $W_O$. One head can then follow negation, another proximity, another the subject of the sentence. The computing cost is the same as that of a single attention of dimension $d$.

A **transformer block** then stacks two sublayers:

1. the multi-head attention;
2. a small **per-token** network (two linear layers with a GELU nonlinearity between them, with an intermediate width that is generally $4d$), applied independently at each position.

Around each sublayer, two tools stabilize learning: the **residual connection** (we add the input to the output: $x\leftarrow x+\text{sublayer}(x)$, which lets the gradient through directly, as in the residual networks of chapter 1) and **layer normalization** (each vector is centered and rescaled). The complete model is a word embedding, plus the positional encoding, followed by a stack of $L$ identical blocks.

**How many parameters?** For a dimension $d$, a block contains the projections $Q,K,V$ ($3d^2$ weights), the output projection ($d^2$) and the per-token network ($d\cdot4d+4d\cdot d=8d^2$): about **$12d^2$ parameters** per block (plus terms in $d$ for the biases and the normalizations). Most of the model is therefore in matrix multiplications; there are $12d^2L$ parameters outside the embeddings. We check the formula on our block of dimension 48:

```python hide-code
d_ = 48
block = tools.Block(d_, 4)
n_block = sum(p.numel() for p in block.parameters())
exact = 12 * d_**2 + 13 * d_
print(f"parameters of the block (d = {d_}): {n_block}   |   12 d² + 13 d = {exact}   |   12 d² = {12 * d_**2}")
```
<!--output-->
```text
parameters of the block (d = 48): 28272   |   12 d² + 13 d = 28272   |   12 d² = 27648
```

```python hide
NUM("n_block", n_block); NUM("n_12d2", 12 * d_**2); NUM("d_block", d_)
```
<!--output-->
```text
NUM n_block 28272
NUM n_12d2 27648
NUM d_block 48
```

The gap between the exact count and $12d^2$ comes from the biases and the normalizations, negligible as soon as $d$ is large. This count will be useful again later: a model with 135 million parameters like the one in section 2.3 is a stack of 30 blocks of dimension 576, with a large block of embeddings.

### 2.2.6 The causal mask, and the price of the square

To **generate** text word by word (section 2.3), the model must not "cheat" by looking at the words to come. We add a **causal mask**: before the softmax, the scores in the upper triangular part of $QK^\top$ (the future positions) are replaced by $-\infty$, which gives them a weight of zero. Each token then sees only itself and its predecessors. We check this by changing the last word of a sentence: the output at the previous positions does not move.

```python hide
torch.manual_seed(1)
lm_test = tools.MiniTransformer(50, d=16, heads=2, layers=2, length=10, task="language").eval()
cl_test = tools.MiniTransformer(50, d=16, heads=2, layers=2, length=10, task="classify").eval()
ids = torch.randint(4, 50, (1, 8)); ids2 = ids.clone(); ids2[0, -1] = 7 if ids[0, -1] != 7 else 8
with torch.no_grad():
    diff_causal = (lm_test(ids)[0, :-1] - lm_test(ids2)[0, :-1]).abs().max().item()
    diff_causal_last = (lm_test(ids)[0, -1] - lm_test(ids2)[0, -1]).abs().max().item()
    diff_bidir = (cl_test(ids) - cl_test(ids2)).abs().max().item()
NUM("diff_causal", diff_causal); NUM("diff_causal_last", diff_causal_last); NUM("diff_bidir", diff_bidir)
```
<!--output-->
```text
NUM diff_causal 0.0
NUM diff_causal_last 1.773610234260559
NUM diff_bidir 0.05437234044075012
```

The output at the first 7 positions stays identical (gap below $10^{-12}$); only the last one changes (1.77). Without a mask (a **bidirectional** model, used to understand a text rather than to continue it), everything depends on everything.

The flip side of attention is its **quadratic cost**: the score matrix has $n^2$ entries for $n$ tokens, per head and per layer. Doubling the length of the text multiplies this cost by four.

```python hide-code
rows = []
for n in (512, 4096, 32768, 131072):
    rows.append((n, n * n, n * n * 4 / 1e9))
print(pd.DataFrame(rows, columns=["tokens n", "entries n²", "GB (32-bit floats)"]).round(3).to_string(index=False))
```
<!--output-->
```text
 tokens n  entries n²  GB (32-bit floats)
      512      262144               0.001
     4096    16777216               0.067
    32768  1073741824               4.295
   131072 17179869184              68.719
```

```python hide
for n, _, gb in rows:
    NUM(f"gb_{n}", gb)
```
<!--output-->
```text
NUM gb_512 0.001048576
NUM gb_4096 0.067108864
NUM gb_32768 4.294967296
NUM gb_131072 68.719476736
```

For 512 tokens, the matrix takes about 1 MB; for 131,072 tokens (the length announced by some current models), writing it out would take 69 GB **per head and per layer**. Modern implementations therefore compute attention block by block without ever writing the whole matrix (this is the idea of "FlashAttention"), and variants with local or sparse attention reduce the number of pairs compared. The computing cost, however, remains of order $n^2d$. Hence the **context limit** of language models, and the value of giving them only the useful passages (this is the principle of RAG, section 2.5).

### 2.2.7 A mini-transformer on our reviews

Let us put this into practice. We wrote by hand, in about fifty lines of PyTorch (file `tools_ch02.py`, which you can read), a **tiny** transformer: dimension 48, 4 heads, 2 blocks, a vocabulary made of the words of the corpus, and a classification head that takes the **mean** of the output vectors. It is trained on the positive and negative reviews of the training set (8 epochs, AdamW optimizer; see Volume I, section 1.3.3 for gradient descent).

```python
voc = tools.Vocabulary(tr["text"].tolist(), min_freq=2)
mini = tools.train_classifier(tr["text"].tolist(), tr["y"].to_numpy(), voc, epochs=8)
p_te = tools.predict_class(mini, voc, te["text"].tolist())
print("parameters:", sum(p.numel() for p in mini.parameters()), "| accuracy:", round(((p_te > 0.5) == te["y"].to_numpy()).mean(), 3))
```
<!--output-->
```text
parameters: 71474 | accuracy: 0.941
```

For comparison, we add a **pretrained** model: multilingual MiniLM, a 12-layer transformer already trained by others on a very large corpus of sentence pairs. We do not modify it: we compute the vector of each review (the sentence is read in full, the final vector is the mean of the outputs) and train a simple logistic regression on top.

```python
from sentence_transformers import SentenceTransformer

st = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
Emb = st.encode(reviews["text"].tolist(), batch_size=128, normalize_embeddings=True)      # one vector of 384 numbers per review
clf = LogisticRegression(max_iter=3000, C=10).fit(Emb[tr.index], tr["y"])
```

```python hide
Epr = st.encode(tools.PROBES, normalize_embeddings=True)
p_pr_mini = tools.predict_class(mini, voc, tools.PROBES)
ok_mini_te = ((p_te > 0.5) == te["y"].to_numpy()).mean(); ok_mini_pr = ((p_pr_mini > 0.5) == tools.Y_PROBES).mean()
ok_pre_te = clf.score(Emb[te.index], te["y"]); ok_pre_pr = ((clf.predict_proba(Epr)[:, 1] > 0.5) == tools.Y_PROBES).mean()
n_mini = sum(p.numel() for p in mini.parameters()); n_pre = sum(p.numel() for p in st[0].auto_model.parameters())
err_pre = [tools.PROBES[i] for i in range(len(tools.PROBES)) if (clf.predict_proba(Epr)[i, 1] > 0.5) != tools.Y_PROBES[i]]
NUM("acc_mini_te", ok_mini_te); NUM("acc_mini_pr", ok_mini_pr); NUM("acc_pre_te", ok_pre_te); NUM("acc_pre_pr", ok_pre_pr)
NUM("n_mini", n_mini); NUM("n_pre", n_pre / 1e6); NUM("n_err_pre", len(err_pre)); NUM("n_voc_mini", len(voc))
NUM("se_pr", np.sqrt(0.75 * 0.25 / len(tools.PROBES))); NUM("share_pos_mini", (p_pr_mini > 0.5).mean())
v_ = st.encode(["impeccable", "excellent"], normalize_embeddings=True); NUM("cos_impeccable_excellent", float(v_[0] @ v_[1])); NUM("errors_pre", " / ".join(err_pre))
```
<!--output-->
```text
NUM acc_mini_te 0.9414893617021277
NUM acc_mini_pr 0.5416666666666666
NUM acc_pre_te 0.9456264775413712
NUM acc_pre_pr 0.8541666666666666
NUM n_mini 71474
NUM n_pre 117.65376
NUM n_err_pre 7
NUM n_voc_mini 307
NUM se_pr 0.0625
NUM share_pos_mini 0.7916666666666666
NUM cos_impeccable_excellent 0.7386203408241272
NUM errors_pre Frankly, bravo, this is beautiful work. / Endless: three weeks to get a simple parcel. / Shameful, the item is broken and nobody replies. / It broke on the very first day. / Mediocre quality at an outrageous price. / Terrible experience, stay clear. / Two weeks late without the slightest apology.
```

The table summarizes the three models: the TF-IDF baseline of section 2.1, the mini-transformer trained on the corpus, and the pretrained model followed by a logistic regression.

```python hide-code
tab = pd.DataFrame({
    "model": ["TF-IDF + logistic regression", "mini-transformer (trained here)", "pretrained MiniLM + logistic regression"],
    "parameters": [f"{len(vec.vocabulary_):,}", f"{n_mini:,}", f"{n_pre / 1e6:.0f} M"],
    "corpus test": [ok.mean(), ok_mini_te, ok_pre_te],
    "48 sentences outside templates": [ok_probe_tfidf.mean(), ok_mini_pr, ok_pre_pr]}).round(3)
print(tab.to_string(index=False))
```
<!--output-->
```text
                                  model parameters  corpus test  48 sentences outside templates
           TF-IDF + logistic regression      1,824        0.941                           0.583
        mini-transformer (trained here)     71,474        0.941                           0.542
pretrained MiniLM + logistic regression      118 M        0.946                           0.854
```

The conclusions can be read in the two right-hand columns.

- **On the corpus test**, the three models are tied (around 94%, that is, at the ceiling set by the noise in the labels, section 2.1). **This test does not distinguish the models.**
- **On the sentences outside the templates**, the mini-transformer (54.2%) does no better than TF-IDF (58.3%), even though it has attention layers, positions and a vocabulary of its own. The reason is the same: it learned only from **5,074 very regular reviews**, with a vocabulary of 307 entries; it has nothing to say about a sentence that uses unknown words. Attention is a powerful mechanism, **not a guarantee of understanding**. With 48 sentences, the statistical uncertainty of an accuracy is about 6 or 7 points (one standard deviation): the difference between these two models is therefore noise.
- **The pretrained model reaches 85.4%** (only 7 errors), a difference clearly beyond the noise. It was not trained on our reviews, but on enormous corpora: it already knows that "impeccable" is close to "excellent" (cosine of 0.74), and it recognizes the complaint in "Nothing worked, it is a scam." It is not infallible: it still takes "Endless: three weeks to get a simple parcel." for a compliment. We find the message of section 2.1 again: **the meaning is in the vector**, and vectors learned on a large corpus **transfer**. This is the same principle as the transfer with ResNet-18 in chapter 1 (section 1.5).

> ⚠️ **Two precautions.** The difference is real, but the set of 48 sentences is small and written by the author: it illustrates a phenomenon, it does not quantify a gain. And on a real corpus, where the vocabulary is open and the phrasing varied, it is this kind of test (sentences that the model could not have memorized) that should be the judge.

### 2.2.8 What do the attention heads look at?

People like to look at attention weights: they are a window onto what the model "consults". The figure shows those of our mini-transformer, for the last layer, on a negated review.

```python hide
sentence = "fast, the delivery? not really. poor packaging."
toks = tools.tokenize(sentence)
with torch.no_grad():
    p_sent = mini(torch.tensor([voc.encode(sentence, 40)])).softmax(-1)[0, 1].item()
weights = mini.blocks[-1].att.weights[0, :, : len(toks), : len(toks)].numpy()
fig, axes = plt.subplots(1, 4, figsize=(11, 3.1))
for h, ax in enumerate(axes):
    ax.imshow(weights[h], cmap="Blues", vmin=0, vmax=weights.max()); ax.grid(False)
    ax.set_xticks(range(len(toks))); ax.set_xticklabels(toks, rotation=90, fontsize=7)
    ax.set_yticks(range(len(toks))); ax.set_yticklabels(toks if h == 0 else [], fontsize=7)
    ax.set_title(f"head {h + 1}", fontsize=9)
fig.suptitle("Attention weights of the last layer (row: the token that looks, column: the token looked at)", fontsize=9)
fig.tight_layout()
style.save(fig, "ch02-attention-heads.png")
NUM("p_negated_sentence", p_sent); NUM("n_tokens_sentence", len(toks)); NUM("n_unknown_sentence", sum(t not in voc.stoi for t in toks))
for s_ in ("I was not let down, far from it.", "I am not at all happy with this purchase.", "This is not at all what I was hoping for."):
    NUM("p_mini_probe", f"{p_pr_mini[tools.PROBES.index(s_)]:.2f} {s_}")
NUM("entropy_mean", float(-(weights * np.log(weights + 1e-12)).sum(-1).mean()))
NUM("entropy_unif", float(np.log(len(toks))))
for h in range(4):
    NUM(f"head_{h + 1}_mean_weight_received", " ".join(f"{t}={w:.2f}" for t, w in zip(toks, weights[h].mean(0))))
```
<!--output-->
```text
figure: ch02-attention-heads.png
NUM p_negated_sentence 0.024070046842098236
NUM n_tokens_sentence 8
NUM n_unknown_sentence 0
NUM p_mini_probe 0.04 I was not let down, far from it.
NUM p_mini_probe 0.95 I am not at all happy with this purchase.
NUM p_mini_probe 0.87 This is not at all what I was hoping for.
NUM entropy_mean 0.9556996822357178
NUM entropy_unif 2.0794415416798357
NUM head_1_mean_weight_received fast=0.09 the=0.03 delivery=0.12 ?=0.01 not=0.27 really=0.02 poor=0.43 packaging=0.04
NUM head_2_mean_weight_received fast=0.05 the=0.07 delivery=0.16 ?=0.54 not=0.03 really=0.03 poor=0.07 packaging=0.05
NUM head_3_mean_weight_received fast=0.03 the=0.06 delivery=0.10 ?=0.60 not=0.14 really=0.02 poor=0.03 packaging=0.03
NUM head_4_mean_weight_received fast=0.04 the=0.14 delivery=0.06 ?=0.23 not=0.07 really=0.13 poor=0.30 packaging=0.03
```

![Attention weights of the four heads of the last layer of the mini-transformer on the review "fast, the delivery? not really. poor packaging.": each row shows where the corresponding token draws its information.](figures/ch02-attention-heads.png)

The mini-transformer classifies this review as negative (probability of positive: 2%), and rightly so. What do we read in the figure?

- **The heads specialize, without having been asked to.** In heads 2 and 3, four tokens ("the", "delivery", "not", "really") draw almost everything from the "?" sign; in head 1, "the", "delivery" and "not" draw from "poor", the word that carries the negative sentiment; head 4 is divided mainly between "poor", "?" and "really".
- **Part of what is consulted looks surprising**: a question mark says nothing about sentiment in general. But in our corpus, it appears only in ironic templates ("Fast, the delivery? Not really."), which are all negative: here it is a clue as good as a word. The model has learned the habits of the generator.
- **The word "not" is consulted**, by the "?" sign, "poor" and "packaging" in head 1, for example. It would be tempting to conclude that the model has understood negation. Our handwritten sentences say otherwise: it gives "I am not at all happy with this purchase." a 95% probability of being positive, and "I was not let down, far from it." only 4%. In the templates, "not… at all" mostly appears in compliments ("The delivery was not slow at all"): the model has memorized this association, not the mechanism of negation.

The weights are concentrated: their average entropy is 1.0 nat, against 2.1 for a uniform attention over the 8 tokens.

> ⚠️ **Attention is not an explanation.** The weights show where the information is *drawn from* at a given layer, not what *caused* the decision (the following layers recombine everything). The literature is divided on the explanatory value of these weights (very different ones can be obtained for the same prediction). To explain a decision, we prefer the methods of Volume III (section 5.3, SHAP and attributions) applied to the complete model.

### 2.2.9 Three families of transformers

The same block is the building brick of three large families, which differ only in the mask and the training task:

| Family | Mask | Training task | Examples of use |
|---|---|---|---|
| **Encoder** (bidirectional) | none: each token sees everything | guess masked words in the sentence | classify, compare, search (MiniLM) |
| **Decoder** (causal) | triangular: only the past is visible | predict the next word | generate text: large language models (section 2.3) |
| **Encoder-decoder** | encoder without a mask, causal decoder that consults the encoder | produce an output from an input | translate, summarize |

> ✅ **Key takeaways.**
> - **Attention** computes, for each token, a weighted average of the values of all the tokens, with weights given by softmax$(QK^\top/\sqrt{d_k})$; it processes the whole sentence in parallel and connects two distant words directly.
> - Dividing by $\sqrt{d_k}$ keeps the variance of the scores at 1: without it, the softmax saturates in high dimension (a maximum weight of 0.95 in dimension 512 against 0.32).
> - Attention ignores order: we **add a positional encoding**. A **causal mask** forbids seeing the future (generation). The cost is **quadratic** in the length of the text.
> - A block = multi-head attention + per-token network, surrounded by residuals and normalization; about $12d^2$ parameters per block.
> - Trained on 5,074 very regular reviews, our mini-transformer equals TF-IDF on the test and fails like it outside the templates; **the pretrained model generalizes** (85.4% against 58.3% on the handwritten sentences): the quality comes from the **pretraining**, not from the architecture alone.

> 📒 **Practice.** Workbook, chapter 2: applications 2.3 and 2.4, exercises 2.5 to 2.8.
