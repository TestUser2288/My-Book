"""Tools for chapter 4 (MLOps): churn data and models, PSI, drift scenarios, FastAPI service, mini-orchestrator.

This module is used by the book's hidden blocks (sections/04-*.md). The workbook shows the equivalent code step by step.
Everything is deterministic (fixed seeds), offline, and writes only to temporary folders supplied by the caller.
"""
import hashlib
import math
from graphlib import TopologicalSorter
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

EXCLUDED = ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]
CAT = ["city", "acquisition_channel", "device", "preferred_category"]


def load_data(path="data/customers_ml.csv"):
    """Loads and splits: 60% training / 20% test / 20% "production pool" (seed 0)."""
    c = pd.read_csv(path)
    X, y = c.drop(columns=EXCLUDED), c["churn_90d"]
    num = [k for k in X.columns if k not in CAT]
    Xtr, Xrest, ytr, yrest = train_test_split(X, y, test_size=0.4, random_state=0, stratify=y)
    Xte, Xpool, yte, ypool = train_test_split(Xrest, yrest, test_size=0.5, random_state=0, stratify=yrest)
    return dict(X=X, y=y, num=num, cat=CAT, Xtr=Xtr, ytr=ytr, Xte=Xte, yte=yte, Xpool=Xpool.reset_index(drop=True),
                ypool=ypool.reset_index(drop=True).to_numpy())


def model_v1(d):
    """Logistic regression: median imputation + missingness indicators, scaling, one-hot."""
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=True)), ("sc", StandardScaler())]), d["num"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), d["cat"])])
    return Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=2000))]).fit(d["Xtr"], d["ytr"])


def model_v2(d):
    """Histogram boosting: missing values and categories handled natively."""
    pre = ColumnTransformer([("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=np.nan), d["cat"])],
                            remainder="passthrough", verbose_feature_names_out=False)
    clf = HistGradientBoostingClassifier(random_state=0, categorical_features=list(range(len(d["cat"]))))
    return Pipeline([("pre", pre), ("clf", clf)]).fit(d["Xtr"], d["ytr"])


def hash_file(path, n=12):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:n]


# ------------------------------------------------------------------ drift
def psi(ref, new, k=10, eps=1e-4):
    """Population Stability Index: bounds = deciles of the reference; missing values ignored."""
    ref, new = np.asarray(ref, float), np.asarray(new, float)
    ref, new = ref[~np.isnan(ref)], new[~np.isnan(new)]
    cuts = np.unique(np.quantile(ref, np.linspace(0, 1, k + 1)[1:-1]))
    bounds = np.concatenate([[-np.inf], cuts, [np.inf]])
    pr = np.clip(np.histogram(ref, bounds)[0] / len(ref), eps, None)
    pn = np.clip(np.histogram(new, bounds)[0] / len(new), eps, None)
    return float(((pn - pr) * np.log(pn / pr)).sum())


def week(d, model, k, scenario, n=800, threshold=0.30):
    """One production batch for week k (1 to 4), drawn from the pool.

    scenario = "covariate": the population changes (more bargain hunters, fewer satisfied customers), P(y|x) unchanged;
    scenario = "concept"  : the population is the same, but a retention campaign keeps a growing share of the customers
                            the model flags (score >= threshold): the relationship between x and y changes.
    """
    pool = d["Xpool"]
    rng = np.random.default_rng(100 + k)
    if scenario == "covariate":
        def z(s):
            s = s.fillna(s.median())
            return ((s - s.mean()) / s.std()).to_numpy()
        w = np.exp([0, 0.25, 0.5, 0.75][k - 1] * (z(pool["promo_share"]) - z(pool["average_satisfaction"])))
        w = w / w.sum()
    else:
        w = np.full(len(pool), 1 / len(pool))
    idx = rng.choice(len(pool), n, p=w)
    Xw, yw = pool.iloc[idx].reset_index(drop=True), d["ypool"][idx].copy()
    if scenario == "concept":
        kept = (model.predict_proba(Xw)[:, 1] >= threshold) & (rng.random(n) < [0, 0.25, 0.5, 0.75][k - 1])
        yw[kept] = 0
    return Xw, yw


# ------------------------------------------------------------------ FastAPI service
def create_app(model_path, columns, version="2.0.0"):
    """Scoring service: /health, /predict (one customer), /predict_batch (a list), strict input validation."""
    import joblib
    from fastapi import FastAPI
    from pydantic import BaseModel, Field

    class Customer(BaseModel):
        age: int = Field(ge=18, le=100)
        city: str
        acquisition_channel: str
        device: Optional[str] = None
        tenure_months: int = Field(ge=0)
        orders_12m: int = Field(ge=0)
        average_order: Optional[float] = Field(default=None, ge=0)
        spend_12m: float = Field(ge=0)
        recency_days: int = Field(ge=0, le=365)
        returns_12m: int = Field(ge=0)
        average_satisfaction: Optional[float] = Field(default=None, ge=1, le=5)
        support_tickets_12m: int = Field(ge=0)
        loyalty_program: int = Field(ge=0, le=1)
        promos_received_12m: int = Field(ge=0)
        promo_share: float = Field(ge=0, le=1)
        email_open_rate: float = Field(ge=0, le=1)
        average_delivery_days: Optional[float] = Field(default=None, ge=0)
        preferred_category: str
        area_income: float

    model = joblib.load(model_path)
    app = FastAPI(title="Churn risk", version=version)

    @app.get("/health")
    def health():
        return {"status": "ok", "version": version}

    @app.post("/predict")
    def predict(c: Customer):
        df = pd.DataFrame([c.model_dump()])[columns]
        return {"probability": round(float(model.predict_proba(df)[0, 1]), 4), "version": version}

    @app.post("/predict_batch")
    def predict_batch(batch: list[Customer]):
        if not batch:
            return {"probabilities": [], "version": version}
        df = pd.DataFrame([c.model_dump() for c in batch])[columns]
        return {"probabilities": [round(float(p), 4) for p in model.predict_proba(df)[:, 1]], "version": version}

    app.Customer = Customer
    return app


def row_json(row):
    """Converts a pandas row to a JSON dictionary (NaN -> None, numpy integers -> int)."""
    out = {}
    for k, v in row.to_dict().items():
        if isinstance(v, (float, np.floating)) and math.isnan(v):
            out[k] = None
        elif isinstance(v, np.integer):
            out[k] = int(v)
        elif isinstance(v, np.floating):
            out[k] = float(v)
        else:
            out[k] = v
    return out


# ------------------------------------------------------------------ mini-orchestrator
class MiniOrchestrator:
    """Runs a graph of tasks in topological order, with retries and a log of states. A minimal equivalent of an Airflow DAG."""

    def __init__(self, retries=2):
        self.tasks, self.deps, self.retries, self.log = {}, {}, retries, []

    def task(self, name, depends_on=()):
        def deco(f):
            self.tasks[name], self.deps[name] = f, tuple(depends_on)
            return f
        return deco

    def run(self, day):
        state = {}
        for name in TopologicalSorter(self.deps).static_order():
            if any(state[p] != "ok" for p in self.deps[name]):
                state[name] = "skipped"
                self.log.append((day, name, 0, "skipped"))
                continue
            for attempt in range(1, self.retries + 2):
                try:
                    self.tasks[name](day)
                    state[name] = "ok"
                    self.log.append((day, name, attempt, "ok"))
                    break
                except Exception as e:                                   # noqa: BLE001
                    state[name] = "failed"
                    self.log.append((day, name, attempt, f"failed ({type(e).__name__})"))
        return state
