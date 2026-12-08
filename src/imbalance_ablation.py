"""Run the Gradient Boosting imbalance ablation and write its table and figure."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import cross_val_score

from src.data import LABELS, load_split
from src.metrics import evaluate
from src.models.gb import build_model
from src.protocol import SCORING, check_cv_feasible, get_cv

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"
BEST_PARAMS_PATH = RESULTS_DIR / "gb" / "best_params.json"
OUTPUT_CSV = RESULTS_DIR / "imbalance_ablation.csv"
OUTPUT_FIGURE = FIGURES_DIR / "imbalance_ablation.png"

VARIANTS = [("none", None), ("class_weight_balanced", "balanced")]


def load_best_params(path: Path = BEST_PARAMS_PATH) -> dict:
    """Return the saved Gradient Boosting hyperparameters."""
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate_variant(
    variant_name: str,
    class_weight: str | None,
    best_params: dict,
    X_train,
    X_test,
    y_train,
    y_test,
    labels: list[str],
) -> dict:
    """Return CV and test metrics for one imbalance variant."""
    estimator = build_model(class_weight=class_weight).set_params(**best_params)
    cv_scores = cross_val_score(
        clone(estimator),
        X_train,
        y_train,
        cv=get_cv(),
        scoring=SCORING,
        n_jobs=-1,
    )

    fitted = clone(estimator)
    fitted.fit(X_train, y_train)
    test_metrics = evaluate(y_test, fitted.predict(X_test), labels)

    row = {
        "variant": variant_name,
        "cv_macro_f1_mean": float(np.mean(cv_scores)),
        "cv_macro_f1_std": float(np.std(cv_scores)),
        "test_accuracy": test_metrics["accuracy"],
        "test_macro_f1": test_metrics["macro_f1"],
    }
    for label in labels:
        row[f"recall_{label}"] = test_metrics["per_class"][label]["recall"]
    return row


def run_ablation(output_path: Path = OUTPUT_CSV) -> pd.DataFrame:
    """Evaluate every variant and write results/imbalance_ablation.csv."""
    X_train, X_test, y_train, y_test = load_split()
    check_cv_feasible(y_train)
    best_params = load_best_params()
    labels = sorted(LABELS)

    rows = [
        evaluate_variant(
            variant_name,
            class_weight,
            best_params,
            X_train,
            X_test,
            y_train,
            y_test,
            labels,
        )
        for variant_name, class_weight in VARIANTS
    ]
    columns = [
        "variant",
        "cv_macro_f1_mean",
        "cv_macro_f1_std",
        "test_accuracy",
        "test_macro_f1",
        *[f"recall_{label}" for label in labels],
    ]
    table = pd.DataFrame(rows, columns=columns)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(output_path, index=False)
    return table


def plot_ablation(table: pd.DataFrame, path: Path) -> None:
    """Write per-class recall by variant."""
    recall_columns = [column for column in table.columns if column.startswith("recall_")]
    labels = [column.removeprefix("recall_") for column in recall_columns]
    positions = np.arange(len(labels))
    width = 0.8 / len(table)

    figure, axis = plt.subplots(figsize=(10, 5.5))
    for index, (_, row) in enumerate(table.iterrows()):
        axis.bar(
            positions + (index - (len(table) - 1) / 2) * width,
            row[recall_columns].to_numpy(dtype=float),
            width=width,
            label=row["variant"],
        )
    axis.set_xticks(positions, labels)
    axis.set_ylabel("Recall")
    axis.set_title("Gradient Boosting imbalance ablation")
    axis.set_ylim(0, 1.05)
    axis.legend()
    figure.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    """Write the ablation table and figure."""
    table = run_ablation()
    plot_ablation(table, OUTPUT_FIGURE)
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
