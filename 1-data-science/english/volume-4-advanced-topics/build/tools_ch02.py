"""Tools for chapter 2 (NLP and language models), shared by the book's hidden blocks and the workbook.

Contents: a simple tokenizer, labels for the difficult "slices" of the review corpus, word2vec (skip-gram with negative sampling)
written in PyTorch, a mini-transformer (classifier and causal language model) written by hand, decoding functions
(temperature, top-k, top-p), BPE merges, and information retrieval (TF-IDF against embeddings).
Everything is deterministic for a fixed seed, small (a few thousand parameters), and runs on a CPU in seconds to minutes.
"""
import math
import os
import re
import sys

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop_data4  # noqa: E402

torch.set_num_threads(2)

# ------------------------------------------------------------------ corpus and slices
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_reviews():
    return pd.read_csv(os.path.join(ROOT, "data", "reviews.csv")).assign(text=lambda d: d["text"].fillna(""))


def _sentences(source):
    out = {"pos": [], "neu": [], "neg": []}
    for tp in source.values():
        for pol in ("pos", "neu", "neg"):
            out[pol] += list(tp.get(pol, []))
    return out


_SENT, _NEG = _sentences(shop_data4.SENTENCES), _sentences(shop_data4.NEGATED)
_FRE = sum((v for v in shop_data4.FRENCH.values()), [])
# "held-out" negated sentences: never seen in training in the generalization experiment (one in three)
HELD_OUT_SENTENCES = [p for i, p in enumerate(_NEG["pos"] + _NEG["neg"]) if i % 3 == 0]


def label_slices(df):
    """Adds boolean columns: negated (negated/ironic sentence), french, mixed (a polarized sentence AND a neutral one),
    short (at most 2 words), unseen (contains a held-out negated sentence). Relies on the generator's templates: a typo
    can make a text escape the labeling."""
    pos = _SENT["pos"] + _NEG["pos"]
    neg = _SENT["neg"] + _NEG["neg"]
    neu = _SENT["neu"]
    negated = _NEG["pos"] + _NEG["neg"]
    has = lambda s, sentences: any(p.lower() in s.lower() for p in sentences)     # an opening ("Frankly, ...") lowers the first letter
    t = df["text"]
    out = df.copy()
    out["negated"] = t.apply(lambda s: has(s, negated))
    out["french"] = t.apply(lambda s: has(s, _FRE))
    out["mixed"] = t.apply(lambda s: (has(s, pos) or has(s, neg)) and has(s, neu))
    out["short"] = t.str.split().str.len() <= 2
    out["unseen"] = t.apply(lambda s: has(s, HELD_OUT_SENTENCES))
    return out


def polarity(df, pos_threshold=4, neg_threshold=2):
    """Keeps the clear-cut reviews: positive (rating >= 4) = 1, negative (rating <= 2) = 0; drops ratings of 3."""
    d = df[(df["rating"] >= pos_threshold) | (df["rating"] <= neg_threshold)].copy()
    d["y"] = (d["rating"] >= pos_threshold).astype(int)
    return d


# ------------------------------------------------------------------ tokenization
_WORDS = re.compile(r"[a-zàâäçéèêëîïôöûùüÿœæ]+(?:'[a-zàâäçéèêëîïôöûùüÿœæ]+)?|[!?]")


def tokenize(text):
    """Lowercase, words (the apostrophe stays attached: "don't" = 1 token), "!" and "?" kept."""
    return _WORDS.findall(text.lower().replace("’", "'"))


def tokenize_fine(text):
    """Variant that splits at the apostrophe: "don't" -> "don", "'t"."""
    return re.findall(r"'?[a-zàâäçéèêëîïôöûùüÿœæ]+|[!?]", text.lower().replace("’", "'"))


class Vocabulary:
    def __init__(self, texts, min_freq=2, max_size=None, tokenizer=tokenize):
        from collections import Counter
        self.tok = tokenizer
        c = Counter(w for t in texts for w in self.tok(t))
        words = [w for w, n in c.most_common(max_size) if n >= min_freq]
        self.itos = ["<pad>", "<unk>", "<bos>", "<eos>"] + words
        self.stoi = {w: i for i, w in enumerate(self.itos)}
        self.freq = c

    def __len__(self):
        return len(self.itos)

    def encode(self, text, length=None, bos=False, eos=False):
        ids = ([2] if bos else []) + [self.stoi.get(w, 1) for w in self.tok(text)] + ([3] if eos else [])
        if length is not None:
            ids = ids[:length] + [0] * max(0, length - len(ids))
        return ids


# ------------------------------------------------------------------ word2vec (skip-gram, negative sampling)
def train_word2vec(texts, dim=32, window=2, negatives=5, epochs=5, min_freq=3, seed=0, lr=0.01, batch=4096):
    torch.manual_seed(seed)
    voc = Vocabulary(texts, min_freq=min_freq)
    sentences = [[voc.stoi.get(w, 1) for w in voc.tok(t)] for t in texts]
    centers, contexts = [], []
    for st in sentences:
        for i, c in enumerate(st):
            for j in range(max(0, i - window), min(len(st), i + window + 1)):
                if j != i and c > 3 and st[j] > 3:
                    centers.append(c)
                    contexts.append(st[j])
    centers, contexts = torch.tensor(centers), torch.tensor(contexts)
    freq = np.array([voc.freq.get(w, 0) for w in voc.itos], float) ** 0.75
    freq[:4] = 0
    p_neg = torch.tensor(freq / freq.sum(), dtype=torch.float)
    inp, out = nn.Embedding(len(voc), dim), nn.Embedding(len(voc), dim)
    nn.init.normal_(inp.weight, 0, 0.1)
    nn.init.zeros_(out.weight)
    opt = torch.optim.Adam(list(inp.parameters()) + list(out.parameters()), lr=lr)
    n = len(centers)
    losses = []
    for ep in range(epochs):
        perm = torch.randperm(n)
        total = 0.0
        for k in range(0, n, batch):
            idx = perm[k:k + batch]
            c, o = centers[idx], contexts[idx]
            neg = torch.multinomial(p_neg, len(idx) * negatives, replacement=True).view(len(idx), negatives)
            vc = inp(c)
            pos = F.logsigmoid((vc * out(o)).sum(-1))
            nega = F.logsigmoid(-(out(neg) * vc.unsqueeze(1)).sum(-1)).sum(-1)
            loss = -(pos + nega).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
        losses.append(total / n)
    return voc, inp.weight.detach().numpy(), losses


def neighbors(voc, E, word, k=5):
    En = E / (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)
    i = voc.stoi[word]
    s = En @ En[i]
    s[:4] = -1
    order = np.argsort(-s)
    return [(voc.itos[j], float(s[j])) for j in order if j != i][:k]


def cosine(voc, E, a, b):
    va, vb = E[voc.stoi[a]], E[voc.stoi[b]]
    return float(va @ vb / (np.linalg.norm(va) * np.linalg.norm(vb)))


# ------------------------------------------------------------------ mini-transformer
def sinusoidal_encoding(length, d):
    pos = np.arange(length)[:, None]
    i = np.arange(d // 2)[None, :]
    ang = pos / (10000 ** (2 * i / d))
    pe = np.zeros((length, d))
    pe[:, 0::2], pe[:, 1::2] = np.sin(ang), np.cos(ang)
    return pe


class Attention(nn.Module):
    def __init__(self, d, heads, causal=False):
        super().__init__()
        assert d % heads == 0
        self.h, self.dh, self.causal = heads, d // heads, causal
        self.qkv = nn.Linear(d, 3 * d)
        self.out = nn.Linear(d, d)
        self.weights = None

    def forward(self, x, pad_mask=None):
        B, T, d = x.shape
        q, k, v = self.qkv(x).view(B, T, 3, self.h, self.dh).permute(2, 0, 3, 1, 4)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.dh)          # (B, h, T, T)
        if self.causal:
            m = torch.triu(torch.ones(T, T, dtype=torch.bool), 1)
            scores = scores.masked_fill(m, float("-inf"))
        if pad_mask is not None:
            scores = scores.masked_fill(pad_mask[:, None, None, :], float("-inf"))
        a = scores.softmax(-1)
        self.weights = a.detach()
        return self.out((a @ v).transpose(1, 2).reshape(B, T, d))


class Block(nn.Module):
    def __init__(self, d, heads, causal=False, drop=0.1):
        super().__init__()
        self.n1, self.n2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.att = Attention(d, heads, causal)
        self.ffn = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))
        self.drop = nn.Dropout(drop)

    def forward(self, x, pad_mask=None):
        x = x + self.drop(self.att(self.n1(x), pad_mask))
        return x + self.drop(self.ffn(self.n2(x)))


class MiniTransformer(nn.Module):
    """task = 'classify' (sentence classifier, mean of the output vectors) or 'language' (next-word prediction)."""

    def __init__(self, voc_size, d=48, heads=4, layers=2, length=40, task="classify", outputs=2, drop=0.1):
        super().__init__()
        self.task, self.length = task, length
        self.emb = nn.Embedding(voc_size, d, padding_idx=0)
        self.register_buffer("pe", torch.tensor(sinusoidal_encoding(length, d), dtype=torch.float))
        self.blocks = nn.ModuleList([Block(d, heads, causal=(task == "language"), drop=drop) for _ in range(layers)])
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, voc_size if task == "language" else outputs)

    def forward(self, ids):
        pad = ids == 0
        x = self.emb(ids) * math.sqrt(self.emb.embedding_dim) + self.pe[: ids.shape[1]]
        for b in self.blocks:
            x = b(x, None if self.task == "language" else pad)
        x = self.norm(x)
        if self.task == "language":
            return self.head(x)
        m = (~pad).unsqueeze(-1).float()
        return self.head((x * m).sum(1) / m.sum(1).clamp(min=1))


def train_classifier(texts_tr, y_tr, voc, length=40, epochs=8, seed=0, batch=64, lr=2e-3, **kw):
    torch.manual_seed(seed)
    X = torch.tensor([voc.encode(t, length) for t in texts_tr])
    y = torch.tensor(np.asarray(y_tr))
    m = MiniTransformer(len(voc), length=length, task="classify", **kw)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.01)
    for ep in range(epochs):
        m.train()
        perm = torch.randperm(len(X))
        for k in range(0, len(X), batch):
            idx = perm[k:k + batch]
            loss = F.cross_entropy(m(X[idx]), y[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
    return m.eval()


def predict_class(m, voc, texts, length=40):
    X = torch.tensor([voc.encode(t, length) for t in texts])
    with torch.no_grad():
        return m(X).softmax(-1)[:, 1].numpy()


def train_language(texts, voc, length=24, epochs=6, seed=0, batch=64, lr=3e-3, **kw):
    torch.manual_seed(seed)
    seqs = [voc.encode(t, bos=True, eos=True)[:length] for t in texts]
    X = torch.tensor([s + [0] * (length - len(s)) for s in seqs])
    m = MiniTransformer(len(voc), length=length, task="language", **kw)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.01)
    losses = []
    for ep in range(epochs):
        m.train()
        perm = torch.randperm(len(X))
        tot = 0.0
        for k in range(0, len(X), batch):
            xb = X[perm[k:k + batch]]
            out = m(xb[:, :-1])
            loss = F.cross_entropy(out.reshape(-1, out.shape[-1]), xb[:, 1:].reshape(-1), ignore_index=0)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += loss.item() * len(xb)
        losses.append(tot / len(X))
    return m.eval(), losses


def generate(m, voc, prompt="", n=20, temperature=1.0, top_k=None, seed=0):
    g = torch.Generator().manual_seed(seed)
    ids = voc.encode(prompt, bos=True)
    for _ in range(n):
        with torch.no_grad():
            logits = m(torch.tensor([ids[-m.length:]]))[0, -1]
        p = decoding_probs(logits.numpy(), temperature=temperature, top_k=top_k)
        ids.append(int(torch.multinomial(torch.tensor(p, dtype=torch.float), 1, generator=g)))
        if ids[-1] == 3:
            break
    return " ".join(voc.itos[i] for i in ids[1:] if i > 3)


# ------------------------------------------------------------------ decoding
def softmax(z):
    z = np.asarray(z, float)
    e = np.exp(z - z.max())
    return e / e.sum()


def decoding_probs(logits, temperature=1.0, top_k=None, top_p=None):
    """Sampling probabilities after temperature, then top-k, then top-p (nucleus)."""
    p = softmax(np.asarray(logits, float) / max(temperature, 1e-8))
    if top_k is not None:
        keep = np.argsort(-p, kind="stable")[:top_k]           # the first k, even when there are ties
        q = np.zeros_like(p)
        q[keep] = p[keep]
        p = q / q.sum()
    if top_p is not None:
        order = np.argsort(-p)
        cum = np.cumsum(p[order])
        keep = order[: int(np.searchsorted(cum, top_p) + 1)]
        q = np.zeros_like(p)
        q[keep] = p[keep]
        p = q / q.sum()
    return p


def entropy(p):
    p = np.asarray(p)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


# ------------------------------------------------------------------ BPE
def bpe_merges(word_freq, n_merges):
    """word_freq: dict {word: frequency}. Returns the list of merges [(pair, frequency)] and the final corpus (split words)."""
    corpus = {tuple(m) + ("</w>",): f for m, f in word_freq.items()}
    merges = []
    for _ in range(n_merges):
        pairs = {}
        for word, f in corpus.items():
            for a, b in zip(word, word[1:]):
                pairs[(a, b)] = pairs.get((a, b), 0) + f
        if not pairs:
            break
        best = max(pairs, key=pairs.get)          # in a tie: the first pair met
        merges.append((best, pairs[best]))
        new = {}
        for word, f in corpus.items():
            out, i = [], 0
            while i < len(word):
                if i < len(word) - 1 and (word[i], word[i + 1]) == best:
                    out.append(word[i] + word[i + 1])
                    i += 2
                else:
                    out.append(word[i])
                    i += 1
            new[tuple(out)] = f
        corpus = new
    return merges, corpus


# ------------------------------------------------------------------ information retrieval
def precision_at_k(ranking, relevant, k=5):
    """ranking: sorted indices; relevant: set of relevant indices. Share of relevant items among the first k."""
    return float(np.mean([i in relevant for i in ranking[:k]]))


# ------------------------------------------------------------------ probes: 48 handwritten sentences, OUTSIDE the corpus templates
PROBES_POS = [
    "Shipped in the blink of an eye, I am thrilled.", "I can't fault this item, it is superb.", "A magnificent vase, much better than I had hoped.",
    "I was not let down, far from it.", "The parcel came early and in perfect condition.", "Lovely staff, they sorted everything out in an hour.",
    "Not pricey at all for such a finish.", "I would recommend it with my eyes closed.", "A gift that caused a sensation.", "No regrets, I will order again.",
    "Impeccable packaging, nothing had moved.", "The quality is there, thanks to the whole team.", "Gorgeous, exactly what I was looking for.",
    "Impeccable service, instant reply.", "It was really worth the wait.", "Excellent product, lightning-fast delivery.",
    "I am over the moon, my guests love it.", "Frankly, bravo, this is beautiful work.", "Unbeatable value for money.",
    "Rien à redire, superbe article.", "Everything came intact, thank you so much.", "It keeps its promises.",
    "You can feel the care that went into making it.", "I fell in love with it."]
PROBES_NEG = [
    "Endless: three weeks to get a simple parcel.", "Nothing worked, it is a scam.", "The product came in pieces.",
    "I am not at all happy with this purchase.", "This is not at all what I was hoping for.", "I bitterly regret ordering.",
    "Customer service let me down.", "No answer, no solution, nothing.", "Frankly meh, it is not worth the price.",
    "Run away, it is a waste of money.", "Shameful, the item is broken and nobody replies.", "Not up to standard, far from it.",
    "It broke on the very first day.", "Parcel gone missing, never found.", "Mediocre quality at an outrageous price.",
    "Overpriced and shoddy.", "I will never order here again.", "Terrible experience, stay clear.",
    "The box was crushed and the contents ruined.", "Terrible : en retard, cassé, et personne n'a répondu.", "A real nightmare from start to finish.",
    "Let down, the photos are misleading.", "Two weeks late without the slightest apology.", "Nothing good to say about it."]
PROBES = PROBES_POS + PROBES_NEG
Y_PROBES = np.array([1] * len(PROBES_POS) + [0] * len(PROBES_NEG))


QUERIES = {  # 3 wordings per topic, written by hand; relevant = negative reviews (rating <= 2) whose main topic is this one
    "delivery": ["The parcel arrived late", "Delivery far too slow", "My parcel took weeks to arrive"],
    "quality": ["The product is damaged and of poor quality", "Item broken on arrival", "The finish is disappointing"],
    "price": ["It is far too expensive", "The price is not justified", "The shipping fees are excessive"],
    "service": ["Customer service never replies", "Nobody answered my messages", "Refund refused without explanation"],
    "packaging": ["The packaging was torn", "No protection in the box", "The parcel was not well wrapped"],
}
