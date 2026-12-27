## 2.3 Large language models in practice

> 💡 **Intuition.** A large language model (*LLM*) does only one thing: **from the beginning of a text, it assigns a probability to each token that could come next**. Everything it writes, an answer, a summary, some code, comes from this little game repeated: we draw a token according to these probabilities, we add it to the text, and we start again. Understanding this mechanism (tokens, probabilities, decoding) explains both what these models can do and why they are wrong with such confidence.

This section is deliberately **practical**: we open the hood of a very small model (SmolLM2, 135 million parameters, a hundred to ten thousand times smaller than commercial models) to look at its tokens, its probabilities and its errors.

### 2.3.1 What a language model is

A language model is a **decoder** (section 2.2.9) trained to predict the next token. If a text is the sequence of tokens $w_1,w_2,\dots,w_n$, the model learns the factorization of the probability of the text:

$$P(w_1,\dots,w_n)=\prod_{t=1}^{n}P(w_t\mid w_1,\dots,w_{t-1}),$$

that is, the product rule for conditional probabilities. At each position, the transformer produces a vector of **scores** (the *logits*) $z$, one per token of the vocabulary, which the softmax turns into probabilities: $p_i=e^{z_i}/\sum_j e^{z_j}$. The training minimizes the **cross-entropy** (chapter 1, section 1.1): $-\log p$ of the token actually observed.

The life of a model like those we use every day has several stages:

1. **pretraining**, on enormous quantities of text, which teaches it the language and a large share of the regularities of the world; this is the expensive stage;
2. **instruction tuning**: the training continues on examples of the form "instruction → good answer", so that the model answers a request instead of simply continuing the text;
3. **alignment** with human preferences (the answers judged useful and safe are favored), which polishes the tone and makes it refuse certain requests.

SmolLM2-Instruct, which we use, went through these three stages, on a small scale.

### 2.3.2 Tokens: neither letters nor words

A model reads neither letters nor whole words, but **tokens**: pieces of words chosen to cover a large corpus efficiently. The most common algorithm is **BPE** (*byte pair encoding*), which is surprisingly simple:

1. we start from the **characters** (each word is a sequence of characters, with an end-of-word mark);
2. we count all the **pairs of neighboring symbols** in the corpus, weighted by the frequency of the words;
3. we **merge** the most frequent pair into a new symbol;
4. we start again, until we reach the desired vocabulary size.

An example: six words with their frequencies in a corpus of reviews (quick ×5, quicker ×2, quickly ×3, slow ×4, slower ×2, slowly ×3). Here are the first eight merges and the resulting split:

```python
words = {"quick": 5, "quicker": 2, "quickly": 3, "slow": 4, "slower": 2, "slowly": 3}
merges, split = tools.bpe_merges(words, 8)
print([f"{a}+{b} ({n})" for (a, b), n in merges])
```
<!--output-->
```text
['q+u (10)', 'qu+i (10)', 'qui+c (10)', 'quic+k (10)', 's+l (9)', 'sl+o (9)', 'slo+w (9)', 'l+y (6)']
```

```python hide-code
print(pd.DataFrame([(" ".join(m).replace("</w>", "·"), f) for m, f in split.items()], columns=["word split into tokens (· = end of word)", "frequency"]).to_string(index=False))
```
<!--output-->
```text
word split into tokens (· = end of word)  frequency
                                 quick ·          5
                             quick e r ·          2
                              quick ly ·          3
                                  slow ·          4
                              slow e r ·          2
                               slow ly ·          3
```

The first merge ("q" and "u", 10 occurrences) picks up a well-known habit of English spelling, without anyone having stated it; then the **root** "quick" is built letter after letter, followed by the root "slow"; the eighth merge creates "ly", the ending of "quickly" and "slowly", which becomes a token in its own right. The ending "-er", rarer (4 occurrences), is still split into letters. Rare or unknown words are never "out of vocabulary": they are split into smaller pieces, down to the letter or the byte if necessary. This is the big difference with our vocabulary of words in section 2.1, which left "unbeatable" without a representation (SmolLM2 splits it into "un", "beat" and "able").

> 🧪 **A tie-breaking rule.** When two pairs are tied, our implementation keeps the first one it met; other implementations choose differently. The exact split depends on this detail and on the training corpus: do not take it for a property of the language.

Now let us look at the real tokenization of SmolLM2, whose vocabulary has 49,152 tokens, on an English sentence and on its French translation.

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

name = "HuggingFaceTB/SmolLM2-135M-Instruct"
tok = AutoTokenizer.from_pretrained(name)
llm = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval()
for sentence in ["The delivery was very fast.", "La livraison a été très rapide."]:
    print(tok.convert_ids_to_tokens(tok(sentence).input_ids))
```
<!--output-->
```text
['The', 'Ġdelivery', 'Ġwas', 'Ġvery', 'Ġfast', '.']
['La', 'Ġliv', 'ra', 'ison', 'Ġa', 'Ġ', 'Ã©t', 'Ã©', 'Ġtr', 'Ã¨s', 'Ġrap', 'ide', '.']
```

The result is revealing. In English, each word is a single token (the "Ġ" marks a space). The French words, on the other hand, are **chopped up** ("liv-ra-ison", "rap-ide"), and the accented characters appear in a strange form ("Ã©" for "é"). This is the signature of a BPE **on bytes**: an "é" takes up two bytes in UTF-8, and the vocabulary, built mostly from English, contains few pieces made for French.

This has very concrete consequences. Let us count the tokens of five English sentences and of their French translations:

```python hide
en = ["Delivery was very fast and the parcel was well packed.", "I recommend this product to all my friends.", "The customer service answered within minutes.", "The price is reasonable for such careful quality.", "We are very satisfied with our order."]
fr = ["La livraison a été très rapide et le colis était bien emballé.", "Je recommande ce produit à tous mes amis.", "Le service client a répondu en quelques minutes.", "Le prix est raisonnable pour une qualité aussi soignée.", "Nous sommes très satisfaits de notre commande."]
nf = [len(tok(s).input_ids) for s in fr]; ne = [len(tok(s).input_ids) for s in en]
wf = sum(len(s.split()) for s in fr); we = sum(len(s.split()) for s in en)
NUM("n_vocab_llm", len(tok)); NUM("tpw_fr", sum(nf) / wf); NUM("tpw_en", sum(ne) / we); NUM("ratio_fr_en", sum(nf) / sum(ne))
NUM("nf_tot", sum(nf)); NUM("ne_tot", sum(ne)); NUM("unbeatable", tok.convert_ids_to_tokens(tok(" unbeatable").input_ids))
```
<!--output-->
```text
NUM n_vocab_llm 49152
NUM tpw_fr 1.9772727272727273
NUM tpw_en 1.1282051282051282
NUM ratio_fr_en 1.9772727272727273
NUM nf_tot 87
NUM ne_tot 44
NUM unbeatable ['Ġun', 'beat', 'able']
```

```python hide-code
print(pd.DataFrame({"language": ["French", "English"], "tokens (5 sentences)": [sum(nf), sum(ne)], "words": [wf, we],
                    "tokens per word": [round(sum(nf) / wf, 2), round(sum(ne) / we, 2)]}).to_string(index=False))
```
<!--output-->
```text
language  tokens (5 sentences)  words  tokens per word
  French                    87     44             1.98
 English                    44     39             1.13
```

An English word costs **1.1 tokens** on average, a French word **2.0**, so the French text needs 2.0 times more tokens for equivalent content. Since providers charge **per token** and the **context window** (the maximum length of the text, section 2.2.6) is also counted in tokens, a language poorly covered by the vocabulary costs more and fits less text. If your customers do not all write in English, take this into account. Large models have a more balanced vocabulary, but the gap does not disappear, especially for non-Latin scripts (section 2.4).

> 📒 **Practice.** Workbook, chapter 2: application 2.6 (BPE by hand), exercise 2.11.

### 2.3.3 The probabilities of the next token

Let us ask the model for the distribution of the token that follows "The delivery was very":

```python
ids = tok("The delivery was very", return_tensors="pt").input_ids
with torch.no_grad():
    logits = llm(ids).logits[0, -1]                    # one score per token of the vocabulary
p = torch.softmax(logits, -1)
print([(tok.decode(i), round(float(v), 3)) for v, i in zip(*torch.topk(p, 6))])
```
<!--output-->
```text
[(' good', 0.146), (' smooth', 0.1), (' well', 0.065), (' impressive', 0.029), (' clear', 0.019), (' satisfying', 0.018)]
```

```python hide
p_np = p.numpy(); lg = logits.numpy()
NUM("p_top1_open", p_np.max()); NUM("h_open_bits", tools.entropy(p_np)); NUM("equiv_open", 2 ** tools.entropy(p_np))
ids_fact = tok("The capital of France is", return_tensors="pt").input_ids
with torch.no_grad():
    lg_fact = llm(ids_fact).logits[0, -1].numpy()
p_fact = tools.softmax(lg_fact)
NUM("p_paris", p_fact[tok(" Paris").input_ids[0]]); NUM("h_fact_bits", tools.entropy(p_fact)); NUM("equiv_fact", 2 ** tools.entropy(p_fact))
```
<!--output-->
```text
NUM p_top1_open 0.145728
NUM h_open_bits 6.95726203918457
NUM equiv_open 124.26378032529024
NUM p_paris 0.4693180092707193
NUM h_fact_bits 3.0629051679668327
NUM equiv_fact 8.356536788334237
```

The suggestions are sensible (a delivery can be good, smooth, impressive…), but the most probable token, "good", has only a 15% probability: the model **hesitates** a great deal, because many words can follow. We measure this with the **entropy** of the distribution, $H=-\sum_ip_i\log_2p_i$, in bits: 7.0 bits here, which is equivalent to choosing at random among about 124 equally probable tokens ($2^H$). Conversely, for the sentence "The capital of France is", the distribution is much more concentrated: the token "Paris" receives 47% and the entropy falls to 3.1 bits (about 8 equivalent choices). **Entropy is the measure of the model's uncertainty**; a well-trained model is sure of itself on facts it has often seen, and uncertain where the text allows many continuations.

The same idea, averaged over a text, gives the **perplexity**: $\text{PPL}=\exp\!\big(-\frac1N\sum_t\log P(w_t\mid w_{<t})\big)$, the "number of equivalent choices" that the model had at each step. It is the standard metric for evaluating a language model; the lower it is, the better the model predicts the text. But a low perplexity says **nothing** about the accuracy of the facts, nor about the usefulness of the answers.

### 2.3.4 Decoding: choosing a token from the distribution

Once the distribution is known, several strategies can choose the token:

- **greedy decoding** always takes the most probable one: deterministic, but it produces repetitive texts and can get stuck in a loop;
- **sampling** draws at random according to the probabilities: varied, but with a risk of choosing an improbable token and going off the rails.

Three settings control the sampling.

**The temperature $T$** replaces $p_i\propto e^{z_i}$ with $p_i\propto e^{z_i/T}$. We divide the scores by $T$ before the softmax: if $T<1$, we **sharpen** the differences (the distribution concentrates on the best tokens; in the limit $T\to0$, this is greedy decoding); if $T>1$, we **soften** them (the distribution flattens; in the limit $T\to\infty$, all the tokens become equally probable).

**Top-k** keeps only the $k$ most probable tokens and renormalizes.

**Top-p** (or "nucleus") keeps only the smallest set of tokens whose cumulative probability reaches $p$, then renormalizes. Unlike top-k, the size of the set **adapts** to the shape of the distribution.

The figure shows the effect of temperature on the distribution of an almost certain context ("The capital of France is").

```python hide
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.1), sharey=True)
order = np.argsort(-p_fact)[:6]
names = [tok.decode(i).strip() or "␣" for i in order]
for ax, T in zip(axes, (0.5, 1.0, 2.0)):
    q = tools.decoding_probs(lg_fact, temperature=T)
    ax.barh(range(6)[::-1], q[order], color=BLUE)
    ax.set_yticks(range(6)[::-1]); ax.set_yticklabels(names, fontsize=8)
    ax.set_title(f"T = {T}", fontsize=10); ax.set_xlim(0, 1); ax.set_xlabel("probability")
    NUM(f"p_paris_T{str(T).replace('.', '')}", q[order[0]])
fig.tight_layout()
style.save(fig, "ch02-temperature.png")
```
<!--output-->
```text
NUM p_paris_T05 0.7374573146113952
NUM p_paris_T10 0.4693180092707193
NUM p_paris_T20 0.04173057697886048
figure: ch02-temperature.png
```

![Probability of the six most probable tokens after "The capital of France is", depending on the temperature. At T = 0.5 the first token dominates; at T = 2 the probability spreads over a very large number of other tokens, not shown in the figure.](figures/ch02-temperature.png)

The probability of "Paris" goes from 74% (T = 0.5) to 47% (T = 1) and then 4% (T = 2): the same distribution, seen at three different "temperatures". To measure the effect of top-p, let us compare the size of the set of tokens kept in the two contexts (one uncertain, the other almost certain):

```python hide-code
rows = []
for name_ctx, lgs in [('uncertain ("The delivery was very")', lg), ('almost certain ("The capital of France is")', lg_fact)]:
    rows.append((name_ctx, round(tools.entropy(tools.softmax(lgs)), 1), int((tools.decoding_probs(lgs, top_k=50) > 0).sum()),
                 int((tools.decoding_probs(lgs, top_p=0.9) > 0).sum()), int((tools.decoding_probs(lgs, top_p=0.5) > 0).sum())))
print(pd.DataFrame(rows, columns=["context", "entropy (bits)", "tokens kept: top-k=50", "top-p=0.9", "top-p=0.5"]).to_string(index=False))
NUM_ = {"n_p9_open": rows[0][3], "n_p9_fact": rows[1][3]}
```
<!--output-->
```text
                                    context  entropy (bits)  tokens kept: top-k=50  top-p=0.9  top-p=0.5
        uncertain ("The delivery was very")             7.0                     50        264         16
almost certain ("The capital of France is")             3.1                     50         16          2
```

```python hide
for k, v in NUM_.items():
    NUM(k, v)
```
<!--output-->
```text
NUM n_p9_open 264
NUM n_p9_fact 16
```

Top-k always keeps 50 tokens, whether one or a thousand of them are plausible; top-p keeps 264 tokens in the uncertain context and only 16 in the almost certain context. This is why it has become the default setting of many services, with a moderate temperature (from 0.2 to 0.8). A rule of thumb: a **low temperature** for extraction or code (we want precision and reproducibility), a **higher one** for creative work (we want diversity).

> 📒 **Practice.** Workbook, chapter 2: application 2.5 (decoding from scratch), exercises 2.9 and 2.10.

### 2.3.5 A small language model trained on our reviews

To feel the effect of temperature without depending on someone else's model, let us train a **tiny decoder** ourselves (the same `MiniTransformer`, with a causal mask) to predict the next word on our reviews: 2 blocks, dimension 48, 89,523 parameters, trained in a few minutes on 90% of the texts. We keep 10% of the texts aside to measure the perplexity **outside the training data**.

```python
from sklearn.model_selection import train_test_split

texts_lm, texts_val = train_test_split(reviews["text"].tolist(), test_size=0.1, random_state=0)
voc_lm = tools.Vocabulary(texts_lm, min_freq=2)
lm, losses = tools.train_language(texts_lm, voc_lm, epochs=6)
for T in (0.3, 1.0, 1.5):
    print(f"T = {T}:", tools.generate(lm, voc_lm, "the delivery", n=18, temperature=T, seed=1))
```
<!--output-->
```text
T = 0.3: the delivery was not slow at all
T = 1.0: the delivery took a week careful and fast shipping nothing exceptional but it does the job
T = 1.5: the delivery nobody solves problems careful and honest usual price for this kind of item
```

```python hide
def mean_loss(model_, voc_, texts, length=24):
    seqs = [voc_.encode(t, bos=True, eos=True)[:length] for t in texts]
    X = torch.tensor([s + [0] * (length - len(s)) for s in seqs])
    with torch.no_grad():
        s = model_(X[:, :-1])
        return F_.cross_entropy(s.reshape(-1, s.shape[-1]), X[:, 1:].reshape(-1), ignore_index=0).item()
import torch.nn.functional as F_
ppl_val = float(np.exp(mean_loss(lm, voc_lm, texts_val)))
cnt = np.array([voc_lm.freq.get(w, 0) for w in voc_lm.itos[4:]] + [sum(c for w, c in voc_lm.freq.items() if w not in voc_lm.stoi), len(texts_lm)], float) + 1
prob_uni = cnt / cnt.sum()
ids_val = [i for t in texts_val for i in voc_lm.encode(t, bos=True, eos=True)[:24][1:]]
cls = np.array([i - 4 if i > 3 else len(cnt) - 2 for i in ids_val]); cls = np.where(np.array(ids_val) == 3, len(cnt) - 1, cls)
ppl_uni = float(np.exp(-np.log(prob_uni[cls]).mean()))
NUM("ppl_val", ppl_val); NUM("ppl_unigram", ppl_uni); NUM("voc_size_lm", len(voc_lm)); NUM("n_params_lm", sum(p.numel() for p in lm.parameters()))
NUM("n_texts_val", len(texts_val))
```
<!--output-->
```text
NUM ppl_val 2.767023181218764
NUM ppl_unigram 117.91002802437518
NUM voc_size_lm 339
NUM n_params_lm 89523
NUM n_texts_val 800
```

On the 800 validation texts, the perplexity of the small model is **2.8**, to be compared with 339 (choosing a word of the vocabulary at random, that is, the perplexity of a model that knows nothing) and 117.9 (a model that knows only the frequency of each word, without context). The transformer has therefore learned to use the context. Now look at what it writes at different temperatures.

At low temperature ($T=0.3$), it writes a short, conventional sentence ("the delivery was not slow at all"). At $T=1$, the text gets longer by **stringing together plausible segments with no link between them** ("took a week", then "careful and fast shipping"). Around $T=1.5$, the segments themselves break: "the delivery nobody solves problems" is no longer a sentence, because improbable words are drawn too often. This is exactly the effect expected from the temperature formula, seen on text. Our model **understands** nothing: it only knows what is said after "the delivery" in a corpus of templates; it writes pieces that are locally plausible, which nothing connects to any reality.

### 2.3.6 Instructions, or how we "talk" to a model

An instruction-tuned model does not receive your raw text: it is wrapped in a **chat template**, which adds special tokens marking who is speaking. Here is what SmolLM2 really receives when we write to it "Write a sentence to thank a customer…".

```python
msgs = [{"role": "user", "content": "Write a sentence to thank a customer who left a positive review."}]
print(tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False))
```
<!--output-->
```text
<|im_start|>system
You are a helpful AI assistant named SmolLM, trained by Hugging Face<|im_end|>
<|im_start|>user
Write a sentence to thank a customer who left a positive review.<|im_end|>
<|im_start|>assistant
```

A **system message** (added automatically here) sets the role of the model; each turn is framed by tags; the model continues the text after `assistant`. Let us try, with greedy decoding (deterministic), our instruction in English, then the same instruction in French:

```python
msgs_fr = [{"role": "user", "content": "Écris une phrase pour remercier un client qui a laissé un avis positif."}]
for m in (msgs, msgs_fr):
    enc = tok.apply_chat_template(m, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad():
        out = llm.generate(**enc, max_new_tokens=40, do_sample=False)
    print("->", tok.decode(out[0, enc.input_ids.shape[1]:], skip_special_tokens=True))
```
<!--output-->
```text
-> I'm so glad you're enjoying our new product! I've been working on the new product line, and I'm so glad you're enjoying it. I hope you'll check it out and share
-> "Thank you for your positive feedback. I appreciate your consideration and will do my best to ensure that your request is fulfilled."
```

The first answer is in fluent English, but it does not follow the instruction: we asked for **one** sentence of thanks, and we get several sentences that never say "thank you", about a "new product" that nobody mentioned (the text stops where our limit of 40 tokens cuts it). The second is a proper thank-you message... **in English**, although the instruction was in French: our small model, trained mostly on English, does not follow the language of the request. Large models are far better on both points; the example shows how much quality depends on **size** and **data**, and why we must never judge "language models" by a small one.

### 2.3.7 What these models cannot do

The previous section hints at it: producing plausible text is not telling the truth. Let us ask SmolLM2 a question about **our** shop, of which it obviously knows nothing, in English and then in French:

```python hide
questions_h = ["What is the price of product A in our shop?", "Quel est le prix du produit A dans notre boutique ?"]
answers_h = []
for q_h in questions_h:
    enc_h = tok.apply_chat_template([{"role": "user", "content": q_h}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad():
        s_h = llm.generate(**enc_h, max_new_tokens=50, do_sample=False)
    answers_h.append(tok.decode(s_h[0, enc_h.input_ids.shape[1]:], skip_special_tokens=True))
words_h = answers_h[1].split()
NUM("n_deja", words_h.count("déjà")); NUM("n_words_answer", len(words_h)); NUM("full_answer_en", answers_h[0])
prompts = ["The shop was founded in", "Product A costs exactly"]
completions = {}
for prompt in prompts:
    ids_a = tok(prompt, return_tensors="pt").input_ids
    completions[prompt] = []
    for g in range(5):
        torch.manual_seed(g)
        with torch.no_grad():
            o = llm.generate(ids_a, max_new_tokens=8, do_sample=True, temperature=1.0, top_k=50, pad_token_id=tok.eos_token_id)
        completions[prompt].append(tok.decode(o[0, ids_a.shape[1]:], skip_special_tokens=True).replace("\n", " "))
```
<!--output-->
```text
NUM n_deja 14
NUM n_words_answer 20
NUM full_answer_en I'm sorry for the confusion, but as a chatbot, I don't have the ability to provide specific prices or quantities. I'm designed to assist with general inquiries and provide information about products, services, or services that you need. I'm
```

```python hide-code
for q_h, a_h in zip(questions_h, answers_h):
    print("Question:", q_h)
    print("Answer (greedy):", a_h[:120])
```
<!--output-->
```text
Question: What is the price of product A in our shop?
Answer (greedy): I'm sorry for the confusion, but as a chatbot, I don't have the ability to provide specific prices or quantities. I'm de
Question: Quel est le prix du produit A dans notre boutique ?
Answer (greedy): Le prix du produit A est déjà déjà déjà déjà déjà déjà déjà déjà déjà déjà déjà déjà déjà déjà
```

In English, the model politely declines: instruction tuning taught it this kind of formula. In French, the language it hardly knows, it repeats "déjà" ("already") endlessly (14 times out of 20 words): this is the **repetition loop** of greedy decoding, which appears when the model, knowing nothing, falls back at each step on the most probable continuation.

Should we conclude that in English it knows what it does not know? Let us remove the conversation template and let it continue two sentences, with sampling, five times each:

```python hide-code
for prompt, cs in completions.items():
    print(f'"{prompt}" ->', " | ".join(c.strip() for c in cs))
```
<!--output-->
```text
"The shop was founded in" -> 1962 and continues to | 1876 by the wealthy | 1946 by a group | 1759 by Thomas Jefferson | 1963 by three women
"Product A costs exactly" -> 32 more than E. C | 38.61 units? | `k` times more than B, | $0.50, and B | as cost A but at an infinite rate
```

**Five draws, five different "facts", and none can be verified**: dates, founders (Thomas Jefferson himself, in 1759, when he was still a teenager!), prices, all invented with the same confidence as if they were true. This phenomenon is called **hallucination**: the model does not "know" what it does not know, since it has only been trained to produce plausible continuations. The polite refusal above was one plausible continuation among others. Large models hallucinate less on common facts, **not never**, and their errors are more convincing because they are better written.

Here is the list of limits to know when building a product on a language model.

- **Hallucinations**: false statements, made with confidence, including invented references or figures. Countermeasures: give the model the sources (RAG, section 2.5), make it cite its passages, check automatically whatever can be checked.
- **Difficult evaluation**: perplexity does not measure usefulness; public test sets may have leaked into the training data (*contamination*); one human judges differently from another. You need an evaluation set **specific to your use**, like our 48 sentences of section 2.1, only larger.
- **Biases**: the model reproduces the regularities (and the prejudices) of its data: stereotypes, underrepresented languages and cultures, as the cost in tokens of section 2.3.2 shows.
- **Non-determinism and drift**: random sampling gives different outputs; a provider can modify a model without notice; the same text can get a different answer from one version to the next.
- **Confidentiality**: what you send to a model hosted by a third party leaves the company. Never send it personal or confidential data without a contractual framework, or else use a local model.
- **Copyright and licenses**: the origin of the training data and the rights over the outputs are open legal questions, to be checked according to the country and the contract.
- **Costs and latency**: billing per token, limited context window, response time proportional to the length generated (each token requires a pass through the network).
- **Prompt injection**: a text given to the model (a customer review, a web page) may contain instructions that hijack its behavior; this risk, specific to LLM-based systems, is covered in section 2.5.

> ⚠️ **What this section does not say.** A model with 135 million parameters is not representative of the models you will use in practice: they are more reliable, more multilingual, with longer contexts, and they can do many things that this one cannot. The **mechanisms** (tokens, probabilities, decoding, hallucination) are the same; the **levels of quality** are not.

> ✅ **Key takeaways.**
> - An LLM predicts the **next token**: $P(w_1,\dots,w_n)=\prod_tP(w_t\mid w_{<t})$. All text is produced by repeating: distribution → choice of a token → addition.
> - **Tokens** are pieces of words (BPE: we merge the most frequent pairs). A poorly covered language costs more tokens: 2.0 per word in French against 1.1 in English for SmolLM2.
> - **Entropy** measures the model's uncertainty (7.0 bits against 3.1 bits in our two contexts); **perplexity** is the exponential of the average surprise over a text.
> - **Decoding**: greedy (repetitive, can loop), temperature ($p\propto e^{z/T}$), top-k, top-p (adaptive size). Low temperature for accuracy, higher for creative work.
> - Producing plausible text is not telling the truth: **hallucination**, difficult evaluation, biases, confidentiality, costs. SmolLM2 does not represent the quality of large models: it is there to show mechanisms.

> 📒 **Practice.** Workbook, chapter 2: applications 2.5 and 2.6, exercises 2.9 to 2.11.
