"""Shared data loading, preprocessing and evaluation, so every model is compared the same way.

Usage in a notebook:
    from evaluate import load_split, preprocessor, Evaluator
    X_tr, y_tr, X_te, y_te, meta_te = load_split()
    ev = Evaluator()
    ev.evaluate("Decision Tree", fitted_model, X_te, y_te)
    ev.table()
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (ConfusionMatrixDisplay, average_precision_score, f1_score,
                             precision_score, recall_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from plot_style import CMAP
from prep import CATEGORICAL, FEATURES, LEAKY

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed" / "events.csv"
FIGS = ROOT / "figures"
SEED = 42


def load_split(target="label_binary", features=FEATURES, test_year=2024):
    """Time-based split: train on years before `test_year`, test on `test_year`."""
    df = pd.read_csv(DATA, parse_dates=["time"])
    tr, te = df[df.year < test_year], df[df.year == test_year]
    meta_cols = ["id", "time", "place", "latitude", "longitude", "label_multi"]
    return tr[features], tr[target], te[features], te[target], te[meta_cols]


def preprocessor(features=FEATURES, scale=True):
    """Median-impute + (optionally) scale numerics, one-hot the categoricals."""
    cats = [c for c in features if c in CATEGORICAL or c in ("net", "locationSource", "magSource")]
    nums = [c for c in features if c not in cats]
    num_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(num_steps), nums),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=50, sparse_output=False), cats),
    ])


def downsample_majority(X, y, ratio=10, seed=SEED):
    """Keep all minority rows and `ratio` x as many majority rows (for slow models like kNN)."""
    rng = np.random.default_rng(seed)
    maj = y.value_counts().idxmax()
    idx_min = y.index[y != maj]
    idx_maj = y.index[y == maj]
    keep = rng.choice(idx_maj, size=min(len(idx_maj), ratio * len(idx_min)), replace=False)
    idx = np.concatenate([idx_min, keep])
    return X.loc[idx], y.loc[idx]


class Evaluator:
    """Collects one row of metrics per model and draws the comparison table."""

    def __init__(self):
        self.rows, self.preds = [], {}

    def evaluate(self, name, model, X, y, group="", threshold=None):
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X)
        else:
            proba = None
        binary = y.nunique() == 2
        if binary and proba is not None and threshold is not None:
            pred = (proba[:, 1] >= threshold).astype(int)
        else:
            pred = model.predict(X)
        self.preds[name] = pred

        row = {"model": name, "group": group,
               "macro_F1": f1_score(y, pred, average="macro")}
        if binary:
            row.update(precision=precision_score(y, pred), recall=recall_score(y, pred),
                       F1=f1_score(y, pred))
            if proba is not None:
                row["PR_AUC"] = average_precision_score(y, proba[:, 1])
        else:
            for cls, f in zip(sorted(y.unique()), f1_score(y, pred, average=None, labels=sorted(y.unique()))):
                row[f"F1 {cls}"] = f
        self.rows.append(row)
        return row

    def table(self, sort="macro_F1"):
        return (pd.DataFrame(self.rows).set_index("model")
                .sort_values(sort, ascending=False).round(3))

    def confusion(self, name, y, labels=None, ax=None, normalize="true"):
        ConfusionMatrixDisplay.from_predictions(
            y, self.preds[name], display_labels=labels, normalize=normalize,
            values_format=".2f", ax=ax, colorbar=False, cmap=CMAP,
            text_kw={"fontsize": 20})
        (ax or plt.gca()).set_title(name)


def savefig(name):
    FIGS.mkdir(exist_ok=True)
    plt.savefig(FIGS / f"{name}.png", dpi=150, bbox_inches="tight")


__all__ = ["load_split", "preprocessor", "downsample_majority", "Evaluator", "savefig",
           "FEATURES", "LEAKY", "SEED"]
