"""Stacking ensemble model specification focused on rare-class recall.

Owner: B
Contract: docs/00-shared-contracts.md section 5.1
"""

from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    RandomForestClassifier,
    StackingClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

NAME: str = "stacking"
SEARCH: str = "random"
N_ITER: int = 4

# Keep the grid small to avoid memory oversubscription during nested CV
PARAM_GRID: dict = {
    "clf__final_estimator__C": [0.1, 1.0, 10.0],
    "clf__rf__n_estimators": [100, 150],
    "clf__gb__learning_rate": [0.05, 0.1],
}


def build_model(**overrides) -> Pipeline:
    """Return an unfitted StackingClassifier pipeline with class-weighted learners."""
    rf = RandomForestClassifier(
        n_estimators=150,
        max_depth=20,
        min_samples_leaf=2,
        max_features=0.5,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=1,
    )
    gb = HistGradientBoostingClassifier(
        max_iter=200,
        learning_rate=0.05,
        class_weight="balanced",
        random_state=42,
    )
    logreg = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42)),
        ]
    )
    final_estimator = LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        random_state=42,
    )

    stack_kwargs = {
        "estimators": [("rf", rf), ("gb", gb), ("logreg", logreg)],
        "final_estimator": final_estimator,
        "cv": 5,
        "stack_method": "predict_proba",
        "n_jobs": 1,
    }
    stack_kwargs.update(overrides)

    return Pipeline([("clf", StackingClassifier(**stack_kwargs))])
