"""Build per-class metrics, misclassified rows and confusion figures."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data import FEATURES, load_split

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"


def _metrics_paths() -> list[Path]:
    """Return every results/<model>/metrics.json path."""
    return sorted(RESULTS_DIR.glob("*/metrics.json"))


def build_per_class_table() -> pd.DataFrame:
    """Return one row per model and class from the saved metrics."""
    rows = []
    for path in _metrics_paths():
        metrics = json.loads(path.read_text(encoding="utf-8"))
        for label in metrics["labels"]:
            values = metrics["test"]["per_class"][label]
            rows.append(
                {
                    "model": metrics["model"],
                    "label": label,
                    "precision": values["precision"],
                    "recall": values["recall"],
                    "f1": values["f1"],
                    "support": values["support"],
                }
            )
    return pd.DataFrame(
        rows, columns=["model", "label", "precision", "recall", "f1", "support"]
    )


def build_misclassified_table() -> pd.DataFrame:
    """Return the CV-best model's wrong test rows with their feature values."""
    comparison = pd.read_csv(RESULTS_DIR / "comparison.csv")
    best_name = str(comparison.iloc[0]["model"])
    predictions = pd.read_csv(RESULTS_DIR / best_name / "preds.csv")
    _, X_test, _, _ = load_split()

    wrong = predictions.loc[predictions["y_true"] != predictions["y_pred"]]
    row_ids = wrong["row_id"].to_numpy(dtype=int)
    features = X_test.reset_index(drop=True).iloc[row_ids].reset_index(drop=True)
    table = wrong[["row_id", "y_true", "y_pred"]].reset_index(drop=True)
    return pd.concat([table, features[FEATURES]], axis=1)


def plot_confusion_matrix(name: str, matrix: np.ndarray, labels: list[str]) -> None:
    """Write a row-normalised confusion matrix with raw counts annotated."""
    row_totals = matrix.sum(axis=1, keepdims=True)
    normalised = np.divide(
        matrix,
        row_totals,
        out=np.zeros_like(matrix, dtype=float),
        where=row_totals > 0,
    )

    figure, axis = plt.subplots(figsize=(6.2, 5.2))
    image = axis.imshow(normalised, cmap="Blues", vmin=0, vmax=1)
    for row in range(matrix.shape[0]):
        for column in range(matrix.shape[1]):
            axis.text(
                column,
                row,
                f"{normalised[row, column]:.2f}\n({matrix[row, column]})",
                ha="center",
                va="center",
                color="white" if normalised[row, column] > 0.5 else "black",
                fontsize=8,
            )
    axis.set_xticks(range(len(labels)), labels, rotation=45, ha="right")
    axis.set_yticks(range(len(labels)), labels)
    axis.set_xlabel("Predicted")
    axis.set_ylabel("True")
    axis.set_title(f"Confusion matrix: {name}")
    figure.colorbar(image, ax=axis, fraction=0.046, pad=0.04)
    figure.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURES_DIR / f"confusion_{name}.png", dpi=200, bbox_inches="tight")
    plt.close(figure)


def run_error_analysis() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Write the per-class table, misclassified rows and all confusion figures."""
    per_class = build_per_class_table()
    per_class.to_csv(RESULTS_DIR / "per_class_recall.csv", index=False)

    misclassified = build_misclassified_table()
    misclassified.to_csv(RESULTS_DIR / "misclassified_best.csv", index=False)

    for path in _metrics_paths():
        metrics = json.loads(path.read_text(encoding="utf-8"))
        matrix = np.asarray(metrics["test"]["confusion_matrix"], dtype=int)
        plot_confusion_matrix(metrics["model"], matrix, metrics["labels"])

    return per_class, misclassified


def main() -> None:
    """Write all error-analysis artifacts."""
    per_class, misclassified = run_error_analysis()
    print(f"per-class rows: {len(per_class)} | misclassified rows: {len(misclassified)}")


if __name__ == "__main__":
    main()
