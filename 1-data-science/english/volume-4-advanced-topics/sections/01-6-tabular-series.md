## 1.6 ➕ Going further: deep learning for tabular data and time series

> 🧭 Optional section. It answers a question you will ask yourself: "if deep learning is so powerful, why keep boosting for my tables?"

### 1.6.1 Why tables are difficult ground for networks

Images, sounds and texts have a **structure** that networks exploit: the neighborhood of pixels, the order of words. A table of customers has none: the "age" column is not a neighbor of the "city" column, the columns are of different kinds (amounts, counts, categories), often **skewed** (a few customers spend enormously) and with missing values. Decision trees cope with this naturally (Volume III, section 2.4.6): a threshold on a skewed feature does not depend on its scale, a category is split into groups. A network requires every column to be **prepared** (standardized, imputed, encoded), and it is sensitive to useless features.

This does not mean that a network is unusable: we know how to give it **embeddings** for the categorical features.

### 1.6.2 Embeddings for categories

Encoding a city with 0/1 columns (*one-hot*) creates as many columns as there are cities. An **embedding** associates with each category a **small vector of learned numbers** (4 values, for example), exactly like the weights of a layer: two cities with similar behavior end up with similar vectors. This is the idea which, applied to words, will be at the heart of chapter 2.

The model below combines one embedding per categorical column with the standardized numerical features, then two dense hidden layers:

```python
class TabularNet(nn.Module):
    def __init__(self, n_categories, n_num):
        super().__init__()
        self.embed = nn.ModuleList([nn.Embedding(n, min(8, n)) for n in n_categories])   # one vector per category
        n_in = sum(min(8, n) for n in n_categories) + n_num
        self.dense = nn.Sequential(nn.Linear(n_in, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
    def forward(self, x_num, x_cat):
        vectors = [e(x_cat[:, i]) for i, e in enumerate(self.embed)]
        return self.dense(torch.cat(vectors + [x_num], dim=1)).squeeze(1)        # churn score (logit)
```

### 1.6.3 The match: logistic regression, network, boosting

We go back to the `customers_ml.csv` dataset of Volume III: predicting the **90-day churn** of 12,000 customers. Three columns are **left out**: `orders_after_target` and `spend_6m` contain the future (a target leak: Volume III, section 1.1.6), and `true_segment` is the hidden truth of the simulation. Missing values are replaced by the median of the **training set** (with a "missing" indicator), the numerical features are standardized, and the four categorical features receive an embedding (or, for logistic regression, a 0/1 encoding).

The comparison uses **5-fold cross-validation repeated twice** (10 evaluations, same folds for the three models) and the **AUC**, the measure of Volume III (section 5.1.4). The boosting model is scikit-learn's `HistGradientBoosting`, with its default settings: we are comparing a **reasonable** network with an **untuned** boosting model, not a network with the best of its competitors.

```python hide
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from scipy import stats
cl = pd.read_csv("data/customers_ml.csv"); yc = cl.churn_90d.values; NUM("n_customers", len(cl))
cats = ["city", "acquisition_channel", "device", "preferred_category"]
nums = [k for k in cl.columns if k not in cats + ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]]
codes = {k: pd.Categorical(cl[k].fillna("missing")).codes for k in cats}; ncat = [len(pd.Categorical(cl[k].fillna("missing")).categories) for k in cats]
N = cl[nums].copy(); miss = N.isna().astype(float).loc[:, N.isna().any()].add_suffix("_miss")
C_all = np.column_stack([codes[k] for k in cats]).astype(np.int64)
D_all = pd.get_dummies(cl[cats].fillna("missing"), dtype=float).values
X_hgb = pd.concat([N, miss], axis=1).assign(**{k: codes[k] for k in cats})
class TabularNet(nn.Module):
    def __init__(self, n_categories, n_num):
        super().__init__()
        self.embed = nn.ModuleList([nn.Embedding(n, min(8, n)) for n in n_categories])
        n_in = sum(min(8, n) for n in n_categories) + n_num
        self.dense = nn.Sequential(nn.Linear(n_in, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
    def forward(self, x_num, x_cat):
        vectors = [e(x_cat[:, i]) for i, e in enumerate(self.embed)]
        return self.dense(torch.cat(vectors + [x_num], dim=1)).squeeze(1)
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=2, random_state=0); res_t = []; t0 = time.time()
for k, (tr, te) in enumerate(cv.split(cl, yc)):
    med = N.iloc[tr].median(); A = N.fillna(med); sc = StandardScaler().fit(A.iloc[tr])
    Z = np.column_stack([sc.transform(A), miss.values]).astype(np.float32)
    set_seed(k); m = TabularNet(ncat, Z.shape[1]); opt = torch.optim.Adam(m.parameters(), 2e-3, weight_decay=1e-4)
    Zt, Ct, yt_ = torch.tensor(Z[tr]), torch.tensor(C_all[tr]), torch.tensor(yc[tr], dtype=torch.float32)
    for e in range(25):
        m.train(); perm = torch.randperm(len(tr))
        for i in range(0, len(tr), 256):
            idx = perm[i:i + 256]; opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(m(Zt[idx], Ct[idx]), yt_[idx]).backward(); opt.step()
    m.eval()
    with torch.no_grad(): pm = torch.sigmoid(m(torch.tensor(Z[te]), torch.tensor(C_all[te]))).numpy()
    hg = HistGradientBoostingClassifier(random_state=0, categorical_features=[X_hgb.columns.get_loc(c) for c in cats]).fit(X_hgb.iloc[tr], yc[tr]); ph = hg.predict_proba(X_hgb.iloc[te])[:, 1]
    XL = np.column_stack([Z, D_all]); pl = LogisticRegression(max_iter=2000).fit(XL[tr], yc[tr]).predict_proba(XL[te])[:, 1]
    res_t.append((roc_auc_score(yc[te], pl), roc_auc_score(yc[te], pm), roc_auc_score(yc[te], ph)))
r_t = np.array(res_t)
for j, key in enumerate(["logit", "mlp", "hgb"]): NUM(f"auc_{key}", r_t[:, j].mean()); NUM(f"sd_{key}", r_t[:, j].std(ddof=1))
def gap(a, b, ratio=0.25):
    d_ = a - b; K = len(d_); t_ = d_.mean() / np.sqrt((1 / K + ratio) * d_.var(ddof=1)); return d_.mean(), 2 * stats.t.sf(abs(t_), K - 1)
for key, (a, b) in {"hgb_mlp": (2, 1), "hgb_logit": (2, 0), "mlp_logit": (1, 0)}.items():
    m_, p_ = gap(r_t[:, a], r_t[:, b]); NUM(f"gap_{key}", m_); NUM(f"p_{key}", p_)
NUM("wins_hgb_mlp", int((r_t[:, 2] > r_t[:, 1]).sum()))
```
<!--output-->
```text
NUM n_customers 12000
NUM auc_logit 0.8626663655677034
NUM sd_logit 0.0118762571722288
NUM auc_mlp 0.8693649305051127
NUM sd_mlp 0.00952220296624717
NUM auc_hgb 0.8959075472756537
NUM sd_hgb 0.008339529603346083
NUM gap_hgb_mlp 0.02654261677054103
NUM p_hgb_mlp 2.032137731750111e-05
NUM gap_hgb_logit 0.03324118170795032
NUM p_hgb_logit 1.4834188051783794e-05
NUM gap_mlp_logit 0.0066985649374092905
NUM p_mlp_logit 0.09814712570305568
NUM wins_hgb_mlp 10
```

| Model | Mean AUC (10 evaluations) | Standard deviation between evaluations |
|---|---|---|
| Logistic regression | 0.8627 | 0.0119 |
| Network with embeddings | 0.8694 | 0.0095 |
| Boosting (`HistGradientBoosting`, default settings) | 0.8959 | 0.0083 |

The comparison is **paired**: the three models see the same folds, and we compare their gaps fold by fold. Since the training sets of cross-validation overlap, the ordinary $t$ test would be too optimistic; we use the Nadeau and Bengio correction (Volume III, section 1.4.2), in its approximate form for repeated cross-validation (ratio of test to training sizes equal to $1/4$).

| AUC gap | Mean gap | $p$ (corrected $t$ test) |
|---|---|---|
| Boosting − network | 0.0265 | $2.0\times10^{-5}$ |
| Boosting − logistic regression | 0.0332 | $1.5\times10^{-5}$ |
| Network − logistic regression | 0.0067 | 0.10 |

Boosting does better than the network in 10 out of 10 evaluations, and the AUC gap (0.027) is far larger than what the randomness of the folds explains. On the other hand, the network does not clearly stand out from logistic regression ($p\approx0.10$): the embedding and the two hidden layers add almost nothing on these data. This is no accident of the example: on medium-sized tables, with heterogeneous features and a structure made mostly of thresholds and simple interactions, **boosted trees remain, in practice, hard to beat**, and they train faster and are easier to tune. The result depends on the dataset: on huge datasets, with many high-cardinality categories, or when the network must be trained **jointly** with text or images, it becomes competitive.

> 💡 **The practical rule.** For a table: logistic regression, then boosting. Add a network only (a) if boosting has reached its limit and you have large volumes, (b) if you combine the table with other types of data (text, images), or (c) if a specific architecture justifies it. And in all cases, **compare with the same rigor** as here.

### 1.6.4 Time series: beyond the LSTM

We saw in 1.3 an LSTM forecasting sales. The field is wider, and the message stays the same: **classical methods are serious opponents** (Volume II, chapter 4).

- There are networks **designed for forecasting**: N-BEATS (2019), **temporal convolutional** networks, the *Temporal Fusion Transformer*, PatchTST (2023). They shine above all when we forecast **many series at once** (thousands of products), as the model shares what it learns between series.
- **Foundation models** for time series, pretrained on very large collections (for example Chronos and TimesFM, 2024), forecast a series **without training** on your data. Their real value depends on the data and has to be measured.
- Several comparative studies have shown that simple linear models on the window of lags match or exceed *transformer*-type architectures on benchmark datasets: complexity does not always buy accuracy.

In all cases, the evaluation procedure is that of Volume II (section 4.3.3: split by time; section 4.3.4: simple baselines), plus a rolling-origin validation when the series is long enough (section 4.3.6). **No result in this subsection is run**: these are landmarks, not measurements made by the book.

> ✅ **Key takeaways.**
> - On **tables**, logistic regression and **boosting** remain the references; a network with **embeddings** can match them, rarely surpass them, on medium-sized data.
> - The comparison is made **on paired folds**, with the **corrected** $t$ test of Nadeau and Bengio.
> - An **embedding** is a vector of numbers learned for each value of a categorical feature.
> - For time series, start with the classical baselines; deep learning is justified above all for **many series** or **multimodal data**.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercise 1.12.
