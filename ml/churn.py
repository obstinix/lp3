"""Will a bank customer leave?"""

import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .common import DATA, SEED, classification, compare, save

CATEGORIES = ["Geography", "Gender"]


def load():
    data = pd.read_csv(DATA / "Churn_Modelling.csv").drop(columns=["RowNumber", "CustomerId", "Surname"])
    return data.drop(columns="Exited"), data["Exited"]


def models():
    def prepared(model):
        encode = make_column_transformer((OneHotEncoder(sparse_output=False), CATEGORIES), remainder=StandardScaler())
        return make_pipeline(encode, model)

    return {
        "Always “stays”": DummyClassifier(),
        "Logistic regression": prepared(LogisticRegression(max_iter=1000)),
        "Neural network": prepared(MLPClassifier((16, 8), alpha=0.01, early_stopping=True, max_iter=300, random_state=SEED)),
        "Gradient boosting": prepared(HistGradientBoostingClassifier(learning_rate=0.05, max_leaf_nodes=15, random_state=SEED)),
    }


def run():
    X, y = load()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
    folds = StratifiedKFold(5, shuffle=True, random_state=SEED)
    table = compare(models(), X_train, y_train, folds, {"roc_auc": "roc_auc", "accuracy": "accuracy", "recall": "recall"})
    chosen = max(table, key=lambda name: table[name]["roc_auc"][0])
    model = models()[chosen].fit(X_train, y_train)
    results = {
        "rows": len(X), "test": len(y_test), "cross_validation": table, "chosen": chosen,
        "test_scores": classification(y_test, model.predict(X_test), model.predict_proba(X_test)[:, 1]),
    }
    save("churn", results)
    return results
