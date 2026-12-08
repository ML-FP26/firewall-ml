"""Draw the five-model comparison chart from results/comparison.csv."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"


def plot_comparison(table: pd.DataFrame, path: Path) -> None:
    """Write CV macro-F1, recall and weighted-F1 panels sorted by CV rank."""
    table = table.sort_values("rank_by_cv")
    positions = np.arange(len(table))
    rare_column = [column for column in table.columns if column.startswith("recall_")][-1]

    figure, axes = plt.subplots(1, 3, figsize=(12, 5))

    axes[0].bar(
        positions,
        table["cv_macro_f1_mean"],
        yerr=table["cv_macro_f1_std"],
        capsize=4,
        color="#4c72b0",
    )
    axes[0].set_title("CV macro-F1")
    axes[0].set_ylim(0, 1)

    width = 0.38
    axes[1].bar(
        positions - width / 2,
        table["recall_macro"],
        width=width,
        label="recall_macro",
        color="#55a868",
    )
    axes[1].bar(
        positions + width / 2,
        table[rare_column],
        width=width,
        label=rare_column,
        color="#c44e52",
    )
    axes[1].set_title("Recall")
    axes[1].set_ylim(0, 1)
    axes[1].legend(fontsize=8)

    axes[2].bar(positions, table["test_weighted_f1"], color="#8172b2")
    axes[2].set_title("Test weighted-F1")
    axes[2].set_ylim(0, 1)

    for axis in axes:
        axis.set_xticks(positions, table["model"], rotation=35, ha="right")
        axis.grid(axis="y", alpha=0.25)

    figure.suptitle("Firewall action models, ranked by CV macro-F1")
    figure.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    """Write figures/comparison.png from the saved comparison table."""
    table = pd.read_csv(RESULTS_DIR / "comparison.csv")
    plot_comparison(table, FIGURES_DIR / "comparison.png")
    print(f"Wrote {FIGURES_DIR / 'comparison.png'}")


if __name__ == "__main__":
    main()
