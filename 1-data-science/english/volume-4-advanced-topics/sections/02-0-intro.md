# Chapter 2: NLP and Language Models

> "A sentence is not a bag of words: it is a bag of words *in a certain order, with a certain context*."

Chapter 1 taught machines to recognize shapes in numbers and images. That leaves the shop's most abundant raw material: **text**. Customer reviews, emails, product descriptions, questions sent to customer service. A review such as "*Fast, the delivery? Not really.*" is valuable data, but none of the methods seen so far can read it: a model only handles numbers.

This chapter follows, at high speed, the history of one idea: **how to turn text into numbers without losing the meaning**. We start with the simplest method (counting words), we see where it stops, then we climb toward **embeddings**, **transformers** and the **large language models** that make the news. At each step, the same question guides the evaluation: *what can this method do that the previous one could not, and are we really measuring it?*

## The path through this chapter

- **2.1 Text processing and representations**: splitting, counting, weighting (TF-IDF, computed by hand), then representing words as vectors (word2vec).
- **2.2 Transformers**: the **attention** mechanism, worked out step by step, then a mini-transformer written by hand and trained on our reviews.
- **2.3 Large language models in practice**: tokens, next-word probabilities, decoding (temperature, top-k, top-p), and their limits, with a very small pretrained model.
- ➕ **2.4 Text mining, embeddings, sentiment, morphologically rich languages**: discovering the topics of a corpus, searching by meaning, comparing sentiment models honestly.
- ➕ **2.5 Hugging Face, fine-tuning, RAG, prompts, agents**: the ecosystem, adapting a model, retrieval-augmented generation written by hand.

> 🧪 **A simulated corpus, and why it matters.** Our 8,000 reviews (`reviews.csv`) are **generated from sentence templates**: they are more regular than real reviews, and therefore easier. As we will see, a very simple method already reaches about 94% accuracy on them, and several far more sophisticated models do exactly as well *on this corpus*. The lesson is not "sophisticated models are useless", but **"a test cast in the same mold as the training data does not separate the models"**. To separate them, we will build test sentences written by hand, outside the templates.

> ⚠️ **Very small models.** So that everything runs on an ordinary computer, we use a language model with 135 million parameters (SmolLM2) and an embedding model with 118 million (multilingual MiniLM). That is a hundred to ten thousand times smaller than the large commercial models: the language model's answers are often approximate, sometimes off the subject, sometimes gibberish. It is there to **show mechanisms**, never to judge the quality of large models.

```python hide
import os
import re
import sys
import time
import unicodedata
import warnings

import matplotlib
import numpy as np
import pandas as pd
import torch

matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import style
import tools_ch02 as tools
from style import AQUA, BLUE, ORANGE, RED, VIOLET
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

style.setup()
torch.set_num_threads(2)


def NUM(key, value):
    """Prints a number quoted in the prose."""
    print("NUM", key, value)


reviews = tools.label_slices(tools.load_reviews())          # 8,000 reviews + slices (negated, french, mixed, short, unseen)
d = tools.polarity(reviews)                              # clear-cut reviews: positive (rating >= 4) / negative (rating <= 2)
tr, te = train_test_split(d, test_size=0.25, random_state=0, stratify=d["y"])
NUM("n_reviews", len(reviews)); NUM("n_clear", len(d)); NUM("share_pos", d["y"].mean()); NUM("n_tr", len(tr)); NUM("n_te", len(te))
NUM("n_negated", int(d["negated"].sum())); NUM("n_french", int(d["french"].sum())); NUM("n_short", int(d["short"].sum()))
NUM("n_mixed", int(d["mixed"].sum())); NUM("n_unseen", int(d["unseen"].sum()))
```
<!--output-->
```text
NUM n_reviews 8000
NUM n_clear 6766
NUM share_pos 0.8125923736328702
NUM n_tr 5074
NUM n_te 1692
NUM n_negated 2967
NUM n_french 377
NUM n_short 241
NUM n_mixed 2053
NUM n_unseen 1156
```
