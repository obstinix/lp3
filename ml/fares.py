"""What does a taxi ride in New York cost?

The file is published as "Uber fares", but it starts in 2009, two years before Uber opened in New York.
"""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, train_test_split

from .common import DATA, SEED, compare, save

FEATURES = ["km", "year", "month", "weekday", "hour", "passengers", "from_lat", "from_lon", "to_lat", "to_lon"]


def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance on the globe (haversine formula)."""
    lat1, lon1, lat2, lon2 = (np.radians(v) for v in (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def load():
    raw = pd.read_csv(DATA / "uber.csv").dropna()
    # Labelled UTC, but already local time: rides are rarest at 5 and most frequent at 19 hours.
    time = pd.to_datetime(raw["pickup_datetime"], utc=True)
    data = pd.DataFrame({
        "fare": raw["fare_amount"], "passengers": raw["passenger_count"],
        "from_lat": raw["pickup_latitude"], "from_lon": raw["pickup_longitude"],
        "to_lat": raw["dropoff_latitude"], "to_lon": raw["dropoff_longitude"],
        "year": time.dt.year, "month": time.dt.month, "weekday": time.dt.day_of_week, "hour": time.dt.hour,
    })
    data["km"] = distance_km(data["from_lat"], data["from_lon"], data["to_lat"], data["to_lon"])
    in_city = data[["from_lat", "to_lat"]].ge(40.5).all(axis=1) & data[["from_lat", "to_lat"]].le(41.0).all(axis=1)
    in_city &= data[["from_lon", "to_lon"]].ge(-74.3).all(axis=1) & data[["from_lon", "to_lon"]].le(-73.6).all(axis=1)
    # Only impossible records are dropped. High fares stay in, since they are part of the question.
    valid = in_city & data["km"].gt(0) & data["fare"].ge(2.5) & data["passengers"].between(1, 6)
    return data[valid].reset_index(drop=True), len(raw)


def models():
    return {
        "Always the median fare": DummyRegressor(strategy="median"),
        "Linear regression": LinearRegression(),
        "Random forest": RandomForestRegressor(n_estimators=100, min_samples_leaf=5, max_features=0.5, random_state=SEED),
        "Gradient boosting": HistGradientBoostingRegressor(max_iter=300, random_state=SEED),
    }


def run():
    data, rows = load()
    X, y = data[FEATURES], data["fare"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED)
    folds = KFold(3, shuffle=True, random_state=SEED)
    table = compare(models(), X_train, y_train, folds, {"mae": "neg_mean_absolute_error"})
    chosen = min(table, key=lambda name: table[name]["mae"][0])
    predicted = models()[chosen].fit(X_train, y_train).predict(X_test)
    usual = y_test <= 22.25
    results = {
        "rows": rows, "used": len(data), "test": len(y_test), "first_year": data["year"].min(), "last_year": data["year"].max(),
        "distance_fare_correlation": data["km"].corr(data["fare"]),
        "cross_validation": table, "chosen": chosen,
        "test_scores": {
            "mae": mean_absolute_error(y_test, predicted), "rmse": root_mean_squared_error(y_test, predicted), "r2": r2_score(y_test, predicted),
            "mae_up_to_22_dollars": mean_absolute_error(y_test[usual], predicted[usual]),
            "mae_above_22_dollars": mean_absolute_error(y_test[~usual], predicted[~usual]),
            "share_above_22_dollars": 1 - usual.mean(),
        },
    }
    save("fares", results)
    return results
