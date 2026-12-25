"""Is an email spam, judging by how often 3,000 common words occur in it?"""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, MaxAbsScaler
from sklearn.svm import LinearSVC

from .common import DATA, SEED, classification, compare, save


def load():
    raw = pd.read_csv(DATA / "emails.csv").drop(columns="Email No.")
    # Exact copies would otherwise be in training and test at the same time.
    data = raw.drop_duplicates().reset_index(drop=True)
    return data.drop(columns="Prediction").astype("float32"), data["Prediction"], len(raw)


def models():
    damped = FunctionTransformer(np.log1p, feature_names_out="one-to-one")
    return {
        "Always “not spam”": DummyClassifier(),
        "Nearest neighbours": KNeighborsClassifier(5),
        "Naive Bayes": MultinomialNB(),
        "Linear SVM": make_pipeline(damped, MaxAbsScaler(), LinearSVC(C=0.1, random_state=SEED)),
    }


def run():
    X, y, rows = load()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    table = compare(models(), X_train, y_train, folds, {"f1": "f1", "accuracy": "accuracy"})
    chosen = max(table, key=lambda name: table[name]["f1"][0])
    model = models()[chosen].fit(X_train, y_train)
    score = model.decision_function(X_test) if hasattr(model, "decision_function") else model.predict_proba(X_test)[:, 1]
    results = {
        "rows": rows, "copies_removed": rows - len(X), "test": len(y_test),
        "cross_validation": table, "chosen": chosen,
        "test_scores": classification(y_test, model.predict(X_test), score),
    }
    save("spam", results)
    return results
