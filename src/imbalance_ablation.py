"""Run the Gradient Boosting imbalance ablation experiment (PRD C3)."""

import json
from pathlib import Path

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
BEST_PARAMS_PATH = RESULTS_DIR / "gb" / "best_params.json"
OUTPUT_CSV = RESULTS_DIR / "imbalance_ablation.csv"

VARIANTS: list[tuple[str, str | None]] = [
    ("none", None),
    ("class_weight_balanced", "balanced"),
]


def load_best_params(path: Path = BEST_PARAMS_PATH) -> dict:
    """Return saved Gradient Boosting hyperparameters from JSON."""
    return json.loads(path.read_text())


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
    """Evaluate one imbalance variant via CV on train and single test refit."""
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
    y_pred = fitted.predict(X_test)  # score test set once
    test_metrics = evaluate(y_test, y_pred, labels)

    row = {
        "variant": variant_name,
        "cv_macro_f1_mean": float(np.mean(cv_scores)),
        "cv_macro_f1_std": float(np.std(cv_scores)),
        "test_accuracy": float(test_metrics["accuracy"]),
        "test_macro_f1": float(test_metrics["macro_f1"]),
    }
    for label in labels:
        row[f"recall_{label}"] = float(test_metrics["per_class"][label]["recall"])
    return row


def run_ablation(output_path: Path = OUTPUT_CSV) -> pd.DataFrame:
    """Execute all imbalance variants and write results/imbalance_ablation.csv."""
    X_train, X_test, y_train, y_test = load_split()
    check_cv_feasible(y_train)
    best_params = load_best_params()
    labels = sorted(LABELS)

    rows = [
        evaluate_variant(
            variant_name=variant_name,
            class_weight=class_weight,
            best_params=best_params,
            X_train=X_train,
            X_test=X_test,
            y_train=y_train,
            y_test=y_test,
            labels=labels,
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
    df = pd.DataFrame(rows, columns=columns)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


def main() -> None:
    """CLI entry: python -m src.imbalance_ablation."""
    df = run_ablation()
    for _, row in df.iterrows():
        print(
            f"{row['variant']}: "
            f"cv_macro_f1={row['cv_macro_f1_mean']:.4f} +/- {row['cv_macro_f1_std']:.4f}, "
            f"test_macro_f1={row['test_macro_f1']:.4f}, "
            f"recall_reset-both={row['recall_reset-both']:.4f}"
        )


if __name__ == "__main__":
    main()
