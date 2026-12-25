"""python -m ml [fares | spam | churn | diabetes | orders | all]"""

import argparse

from . import churn, diabetes, fares, orders, spam

STUDIES = {
    "fares": (fares.run, lambda r: f"{r['chosen']}: average error ${r['test_scores']['mae']:.2f} on {r['test']:,} rides"),
    "spam": (spam.run, lambda r: f"{r['chosen']}: finds {r['test_scores']['recall']:.1%} of spam, {r['test_scores']['precision']:.1%} of its alarms are right"),
    "churn": (churn.run, lambda r: f"{r['chosen']}: finds {r['test_scores']['recall']:.1%} of leaving customers, accuracy {r['test_scores']['accuracy']:.1%}"),
    "diabetes": (diabetes.run, lambda r: f"{r['chosen']}: ROC AUC {r['test_scores']['roc_auc']:.3f} on {r['test']} records"),
    "orders": (orders.run, lambda r: f"best split has {r['best_k']} groups, silhouette {r['silhouette']['k-means'][r['best_k']]:.2f}"),
}


def main():
    parser = argparse.ArgumentParser(prog="python -m ml", description="Runs the studies and writes results/*.json.")
    parser.add_argument("study", choices=[*STUDIES, "all"], nargs="?", default="all")
    choice = parser.parse_args().study
    for name in STUDIES if choice == "all" else [choice]:
        run, report = STUDIES[name]
        print(f"{name}: {report(run())}", flush=True)


if __name__ == "__main__":
    main()
