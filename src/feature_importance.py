"""Compute the Random Forest feature-importance table and figure."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.inspection import permutation_importance

from src.data import FEATURES, load_split
from src.runner import get_fitted_model

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"


def build_importance_table() -> pd.DataFrame:
    """Return impurity and test permutation importance for the saved RF model."""
    _, X_test, _, y_test = load_split()
    model = get_fitted_model("rf")
    classifier = model.named_steps["clf"]
    permutation = permutation_importance(
        model,
        X_test,
        y_test,
        scoring="f1_macro",
        n_repeats=10,
        random_state=42,
        n_jobs=-1,
    )
    table = pd.DataFrame(
        {
            "feature": FEATURES,
            "impurity_importance": classifier.feature_importances_,
            "perm_importance_mean": permutation.importances_mean,
            "perm_importance_std": permutation.importances_std,
        }
    )
    return table.sort_values(
        ["perm_importance_mean", "impurity_importance"],
        ascending=[False, True],
    ).reset_index(drop=True)


def plot_importance(table: pd.DataFrame, path: Path) -> None:
    """Write a horizontal comparison of both importance measures."""
    positions = range(len(table))
    figure, axis = plt.subplots(figsize=(10, 6))
    axis.barh(
        [position - 0.2 for position in positions],
        table["impurity_importance"],
        height=0.4,
        label="Impurity",
    )
    axis.barh(
        [position + 0.2 for position in positions],
        table["perm_importance_mean"],
        height=0.4,
        label="Permutation (test macro-F1)",
    )
    axis.set_yticks(list(positions), table["feature"])
    axis.invert_yaxis()
    axis.set_xlabel("Importance")
    axis.set_title("Random Forest feature importance")
    axis.legend(loc="lower right")
    figure.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    """Write results/feature_importance.csv and figures/feature_importance.png."""
    table = build_importance_table()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(RESULTS_DIR / "feature_importance.csv", index=False)
    plot_importance(table, FIGURES_DIR / "feature_importance.png")
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
