# Model comparison
Owner: a
Source files: results/comparison.csv

## On the slide (max 5 bullets)
- Five models, ranked by train-CV macro-F1; test recall and the confusion matrix are reported alongside it.
- Random Forest ranks first in CV macro-F1 (0.8655), ahead of Balanced Ensemble (0.8583) by 0.0072.
- Random Forest's `reset-both` recall is 0.3636 (4/11) while its three majority-class recalls are near-perfect: the aggregate score hides rare-class misses.
- Stacking has the highest `reset-both` recall (0.7273), but a lower CV macro-F1 (0.7887); do not choose a model by test metrics.

| CV rank | Model | CV macro-F1 mean +/- SD | Test macro recall | Test `reset-both` recall |
|---:|---|---:|---:|---:|
| 1 | rf | 0.8655 +/- 0.0425 | 0.8398 | 0.3636 |
| 2 | balanced_ensemble | 0.8583 +/- 0.0302 | 0.8842 | 0.5455 |
| 3 | gb | 0.8465 +/- 0.0325 | 0.7942 | 0.1818 |
| 4 | stacking | 0.7887 +/- 0.0064 | 0.9226 | 0.7273 |
| 5 | logreg | 0.7380 +/- 0.0005 | 0.7363 | 0.0000 |

## Figure
figures/comparison.png

## Say out loud (3-5 sentences)
Random Forest ranks first by CV macro-F1, but its lead over Balanced Ensemble is only 0.0072. Its `reset-both` recall is only 0.3636 (4/11) even though the three majority classes are near-perfect. Stacking has the strongest `reset-both` recall in this table, but its CV macro-F1 is lower, so these metrics show a trade-off rather than a reason to select by test score. Per-class recall and the confusion matrix are needed to make rare-class misses visible.

## If the lecturer asks
Q: Why isn't accuracy enough to judge the models?
A: It is dominated by common classes, so it can remain high while `reset-both` recall is low. CV macro-F1 is still the model-selection score; per-class recall and confusion matrices show the rare-class behaviour and the kinds of errors.
