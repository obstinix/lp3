"""Do sales orders fall into natural groups by quantity and value?"""

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from .common import DATA, SEED, save

FEATURES = ["QUANTITYORDERED", "SALES"]


def run():
    data = pd.read_csv(DATA / "sales_data_sample.csv", encoding="latin1")[FEATURES]
    X = StandardScaler().fit_transform(data)
    methods = {
        "k-means": lambda k: KMeans(k, n_init=10, random_state=SEED).fit_predict(X),
        "hierarchical": lambda k: AgglomerativeClustering(k).fit_predict(X),
    }
    labels = {(name, k): method(k) for name, method in methods.items() for k in range(2, 9)}
    scores = {name: {k: silhouette_score(X, labels[name, k]) for k in range(2, 9)} for name in methods}

    # The same score on shuffled columns shows what data without any groups would reach.
    rng = np.random.default_rng(SEED)
    shuffled = np.column_stack([rng.permutation(column) for column in X.T])
    without_groups = {k: silhouette_score(shuffled, KMeans(k, n_init=10, random_state=SEED).fit_predict(shuffled)) for k in range(2, 9)}

    best = max(scores["k-means"], key=scores["k-means"].get)
    groups = data.groupby(labels["k-means", best]).agg(lines=("SALES", "size"), quantity=("QUANTITYORDERED", "median"), value=("SALES", "median"))
    results = {
        "rows": len(data), "silhouette": scores, "silhouette_without_groups": without_groups, "best_k": best,
        "agreement_of_both_methods": adjusted_rand_score(labels["k-means", best], labels["hierarchical", best]),
        "groups": groups.sort_values("value").to_dict("records"),
    }
    save("orders", results)
    return results
