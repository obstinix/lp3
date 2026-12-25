import json

import numpy as np
import pandas as pd
import pytest

from ml import churn, common, diabetes, fares, orders, spam


def committed(name):
    return json.loads((common.ROOT / "results" / f"{name}.json").read_text(encoding="utf-8"))


def test_distance():
    # Times Square to JFK airport is about 21.8 km in a straight line.
    assert fares.distance_km(40.7580, -73.9855, 40.6413, -73.7781) == pytest.approx(21.8, abs=0.2)
    assert fares.distance_km(40.7, -74, 40.7, -74) == 0


def test_fares_keep_expensive_rides_and_drop_impossible_ones():
    data, rows = fares.load()
    assert rows == 199_999 and len(data) == committed("fares")["used"]
    assert data["fare"].max() > 100 and data["fare"].min() >= 2.5
    assert data["passengers"].between(1, 6).all() and data["km"].gt(0).all()
    assert data["hour"].value_counts().idxmin() == 5
    assert "fare" not in fares.FEATURES


def test_no_email_is_in_training_and_test():
    X, y, rows = spam.load()
    assert rows - len(X) == committed("spam")["copies_removed"] == 541
    assert not X.duplicated().any()
    assert set(y) == {0, 1}


def test_churn_uses_no_identifiers():
    X, _ = churn.load()
    assert not {"RowNumber", "CustomerId", "Surname", "Exited"} & set(X.columns)


def test_diabetes_zeros_become_missing():
    X, _, missing = diabetes.load()
    assert missing == X[diabetes.MEASURED].isna().sum().to_dict()
    assert (X["Pregnancies"] == 0).any()  # a real zero


@pytest.mark.parametrize("study", [churn, diabetes, orders], ids=lambda m: m.__name__)
def test_results_are_reproducible(study, tmp_path, monkeypatch):
    monkeypatch.setattr(common, "RESULTS", tmp_path)
    study.run()
    name = study.__name__.split(".")[-1]
    new = pd.json_normalize(json.loads((tmp_path / f"{name}.json").read_text(encoding="utf-8"))).iloc[0]
    old = pd.json_normalize(committed(name)).iloc[0]
    assert list(new.index) == list(old.index)
    for key in new.index:
        if isinstance(new[key], (float, np.floating)):
            assert new[key] == pytest.approx(old[key], abs=0.03), key
    if "chosen" in new:
        assert new["chosen"] == old["chosen"]
