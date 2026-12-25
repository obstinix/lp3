"""Paths and evaluation helpers shared by the studies."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import cross_validate

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "ml" / "data"
RESULTS = ROOT / "results"
SEED = 42


def compare(models, X, y, cv, scoring, groups=None):
    """Cross-validates every model on the same folds and returns {model: {metric: [mean, sd]}}."""
    table = {}
    for name, model in models.items():
        scores = cross_validate(model, X, y, cv=cv, scoring=scoring, groups=groups, n_jobs=-1)
        table[name] = {}
        for metric, scorer in scoring.items():
            values = scores[f"test_{metric}"] * (-1 if scorer.startswith("neg_") else 1)
            table[name][metric] = [values.mean(), values.std(ddof=1)]
    return table


def classification(y, predicted, score):
    """Test results of a yes/no question, where 1 is the answer of interest."""
    return {
        "accuracy": accuracy_score(y, predicted),
        "balanced_accuracy": balanced_accuracy_score(y, predicted),
        "precision": precision_score(y, predicted),
        "recall": recall_score(y, predicted),
        "f1": f1_score(y, predicted),
        "roc_auc": roc_auc_score(y, score),
        "confusion": confusion_matrix(y, predicted).tolist(),
        "always_no_accuracy": 1 - np.mean(y),
    }


def save(name, results):
    def plain(value):
        if isinstance(value, dict):
            return {str(k): plain(v) for k, v in value.items()}
        if isinstance(value, (list, tuple, np.ndarray, pd.Series)):
            return [plain(v) for v in value]
        if isinstance(value, np.generic):
            value = value.item()
        return round(value, 4) if isinstance(value, float) else value

    RESULTS.mkdir(exist_ok=True)
    text = json.dumps(plain(results), indent=1, ensure_ascii=False)
    (RESULTS / f"{name}.json").write_text(text + "\n", encoding="utf-8", newline="\n")
