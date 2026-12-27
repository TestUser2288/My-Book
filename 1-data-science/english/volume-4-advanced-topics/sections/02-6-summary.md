## Chapter 2 summary

You can now:

- **turn a text into numbers**: normalize it and split it into tokens, count (bag of words), weight with **TF-IDF** ($w=\text{tf}\cdot\ln\frac N{\text{df}}$) and compare with the **cosine**, and compute all this **by hand** on three reviews;
- set up a **solid baseline** (TF-IDF + logistic regression: 94.1% here) and not be fooled by a test **cast in the same mold** as the training data: on handwritten sentences, outside the templates, the same method falls to 58.3%;
- explain **word embeddings** (distributional hypothesis, skip-gram with negative sampling) and their limits: synonyms and antonyms mixed together, **a single vector per word**;
- compute **attention** $\text{softmax}(QK^\top/\sqrt{d_k})V$ on an example, justify the division by $\sqrt{d_k}$ (variance of the scores = $d_k$), explain the role of the **positions**, the **causal mask**, the **heads**, the **residuals**, the **quadratic cost** and the approximately $12d^2$ parameters per block;
- build a **mini-transformer**, and understand that **pretraining**, more than the architecture, brings generalization (85.4% for MiniLM against 54.2% for our model trained on 5,074 reviews);
- describe **BPE** and the **cost in tokens** depending on the language, read a **next-token distribution** (entropy, perplexity) and set the **decoding** (temperature, top-k, top-p);
- list the **limits** of language models (hallucination, evaluation, biases, confidentiality, copyright, cost, prompt injection) and not judge large models by a small one;
- **explore** a corpus (NMF, LDA), **search by meaning**, compare **sentiment** models slice by slice, and adapt your processing pipelines to **morphologically rich languages** and non-Latin scripts;
- use the **Hugging Face** ecosystem (license, pinned revision), adapt a model (**linear probe**, **LoRA**), build a **RAG** and evaluate each of its links, **measure a prompt**, and write an **agent loop** whose security is in the harness.

Here is a grid to help you choose.

| Need | Start with | Move to a pretrained model when… | Main pitfall |
|---|---|---|---|
| Classify texts | TF-IDF + logistic regression | the vocabulary is open, the phrasing varied, the classes subtle | a test cast in the same mold, which distinguishes nothing |
| Search for a document | TF-IDF (exact words) | the queries rephrase, or the language changes | embeddings that capture the topic but not the tone |
| Summarize, write, answer | instruction-tuned language model | always: this is its home ground | hallucination, confidentiality, cost |
| Answer from your documents | RAG, with citations | the documents change often | one faulty link gives an answer that is false and confident |
| Act (tools) | fixed flow, without an agent | the range of tasks requires it | prompt injection, irreversible actions |

Three ideas to take away. **First, representation is the heart of the problem**: every advance in text processing is a better way of turning words into vectors, from counting to attention. **Next, measurement comes before sophistication**: a simple baseline, and a test set that breaks out of the mold, say more than any architecture. **Finally, a language model produces the plausible, not the true**: any system that uses one is built around this limit (sources, checks, reduced rights to act).

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 and exercises 2.1 to 2.14.

Chapter 3 changes scale: when the data no longer fit in the memory of one machine, we must spread them over several, and this is the subject of **distributed computing** and Spark.
