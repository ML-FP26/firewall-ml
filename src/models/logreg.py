"""Logistic Regression baseline model specification.

Owner: D
Contract: docs/00-shared-contracts.md section 5.1
"""

from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

NAME: str = "logreg"
SEARCH: str = "grid"

PARAM_GRID: dict = {
    "clf__C": [0.01, 0.1, 1, 10],
    "clf__class_weight": [None, "balanced"],
}


def build_model(**overrides) -> Pipeline:
    """Return an unfitted scaled Logistic Regression pipeline."""
    clf_kwargs = {
        "max_iter": 2000,
        "random_state": 42,
    }
    clf_kwargs.update(overrides)

    return Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(**clf_kwargs)),
        ]
    )
