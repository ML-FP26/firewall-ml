# Model comparison
Owner: a
Source files: results/comparison.csv

## On the slide (max 5 bullets)
- Five models, ranked by train-CV macro-F1; test recall and weighted-F1 are reported alongside it.
- Random Forest ranks first in CV macro-F1 (0.8655), ahead of Balanced Ensemble (0.8583) by 0.0072.
- Random Forest's test weighted-F1 is 0.9985, while its `reset-both` recall is 0.3636: the overall weighted score hides rare-class misses.
- Stacking has the highest `reset-both` recall (0.7273), but a lower CV macro-F1 (0.7887); do not choose a model by test metrics.

| CV rank | Model | CV macro-F1 mean +/- SD | Test macro recall | Test `reset-both` recall | Test weighted-F1 |
|---:|---|---:|---:|---:|---:|
| 1 | rf | 0.8655 +/- 0.0425 | 0.8398 | 0.3636 | 0.9985 |
| 2 | balanced_ensemble | 0.8583 +/- 0.0302 | 0.8842 | 0.5455 | 0.9984 |
| 3 | gb | 0.8465 +/- 0.0325 | 0.7942 | 0.1818 | 0.9982 |
| 4 | stacking | 0.7887 +/- 0.0064 | 0.9226 | 0.7273 | 0.9961 |
| 5 | logreg | 0.7380 +/- 0.0005 | 0.7363 | 0.0000 | 0.9900 |

## Figure
figures/comparison.png

## Say out loud (3-5 sentences)
Random Forest ranks first by CV macro-F1, but its lead over Balanced Ensemble is only 0.0072. Its test weighted-F1 is 0.9985 even though it finds only 0.3636 of the `reset-both` test cases. Stacking has the strongest `reset-both` recall in this table, but its CV macro-F1 is lower, so these metrics show a trade-off rather than a reason to select by test score. Weighted-F1 describes performance across the observed class proportions; recall and confusion matrices are needed to make rare-class misses visible.

## If the lecturer asks
Q: Why isn't weighted-F1 enough to judge the models?
A: It is weighted toward common classes, so it can remain high while `reset-both` recall is low. CV macro-F1 is still the model-selection score; per-class recall and confusion matrices show the rare-class behaviour and the kinds of errors.
