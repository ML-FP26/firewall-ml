"""Balanced ensemble model definition focused on rare-class (`reset-both`) recall."""

from imblearn.ensemble import BalancedRandomForestClassifier
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier, VotingClassifier
from sklearn.pipeline import Pipeline

NAME = "balanced_ensemble"
PARAM_GRID = {
    "clf__hgb__learning_rate": [0.05, 0.1],
    "clf__hgb__max_iter": [200, 300],
    "clf__brf__n_estimators": [100, 200],
    "clf__brf__max_depth": [None, 20],
    "clf__et__n_estimators": [100, 200],
    "clf__weights": [[2, 2, 1], [1, 2, 1], [2, 1, 1], [1, 1, 1]],
}
SEARCH = "random"
N_ITER = 10


def build_model(**overrides) -> Pipeline:
    """Return an unfitted cost-sensitive & balanced VotingClassifier pipeline."""
    hgb = HistGradientBoostingClassifier(
        random_state=42,
        class_weight="balanced",
    )
    brf = BalancedRandomForestClassifier(
        random_state=42,
        n_jobs=-1,
    )
    et = ExtraTreesClassifier(
        random_state=42,
        class_weight="balanced_subsample",
        n_jobs=-1,
    )
    voting = VotingClassifier(
        estimators=[("hgb", hgb), ("brf", brf), ("et", et)],
        voting="soft",
        **overrides,
    )
    return Pipeline([("clf", voting)])
