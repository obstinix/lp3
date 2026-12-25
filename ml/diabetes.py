"""Nearest neighbours on 768 diabetes records. A programming example, not a medical tool."""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .common import DATA, SEED, classification, compare, save

# In these columns a 0 is impossible and means that nothing was measured.
MEASURED = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
NEIGHBOURS = [1, 5, 11, 21, 31, 51]


def load():
    data = pd.read_csv(DATA / "diabetes.csv")
    missing = {name: int((data[name] == 0).sum()) for name in MEASURED}
    data[MEASURED] = data[MEASURED].replace(0, np.nan)
    return data.drop(columns="Outcome"), data["Outcome"], missing


def models():
    def prepared(model):
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), model)

    return {
        "Always “no diabetes”": DummyClassifier(),
        **{f"{k} nearest neighbour{'s' if k > 1 else ''}": prepared(KNeighborsClassifier(k)) for k in NEIGHBOURS},
        "Logistic regression": prepared(LogisticRegression()),
    }


def run():
    X, y, missing = load()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=SEED)
    table = compare(models(), X_train, y_train, folds, {"roc_auc": "roc_auc", "accuracy": "accuracy"})
    chosen = max(table, key=lambda name: table[name]["roc_auc"][0])
    model = models()[chosen].fit(X_train, y_train)
    results = {
        "rows": len(X), "test": len(y_test), "zeros_treated_as_missing": missing,
        "cross_validation": table, "chosen": chosen,
        "test_scores": classification(y_test, model.predict(X_test), model.predict_proba(X_test)[:, 1]),
    }
    save("diabetes", results)
    return results
