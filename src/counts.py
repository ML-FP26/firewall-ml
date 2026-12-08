"""Compute results/counts.json from the raw UCI firewall table."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "firewall.csv"
OUTPUT_PATH = ROOT / "results" / "counts.json"

SOURCE = "UCI Internet Firewall Data (id 542)"
LABEL_COLUMN = "Action"


def _dtype_name(dtype) -> str:
    """Return a JSON-friendly dtype name for one column."""
    name = str(dtype)
    return "str" if name in {"object", "string", "str"} else name


def build_counts() -> dict:
    """Return the counts contract computed on the raw file before dedupe."""
    raw = pd.read_csv(RAW_PATH)
    n_rows = int(len(raw))
    class_counts = {
        str(label): int(count)
        for label, count in raw[LABEL_COLUMN].str.lower().value_counts().items()
    }
    return {
        "source": SOURCE,
        "n_rows": n_rows,
        "n_columns": int(raw.shape[1]),
        "n_features": int(raw.shape[1] - 1),
        "label_column": LABEL_COLUMN,
        "class_counts": class_counts,
        "class_share": {
            label: count / n_rows for label, count in class_counts.items()
        },
        "n_exact_duplicates": int(raw.duplicated().sum()),
        "n_missing_cells": int(raw.isna().sum().sum()),
        "column_dtypes": {
            str(column): _dtype_name(raw[column].dtype) for column in raw.columns
        },
    }


def main() -> None:
    """Write results/counts.json."""
    counts = build_counts()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")
    print(f"rows: {counts['n_rows']:,} | classes: {counts['class_counts']}")


if __name__ == "__main__":
    main()
