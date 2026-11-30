# Best Model and Why
Owner: c
Source files: results/imbalance_ablation.csv, results/gb/metrics.json

## On the slide (max 5 bullets)
- Best model chosen by **CV macro-F1 mean** — never by test score (Decision D8)
- GB (`none`) wins: CV macro-F1 **0.8465 ± 0.0325** (full comparison pending `comparison.csv`)
- Perfect recall on `allow` and `drop`; strong on `deny` (0.9950)
- `reset-both` is the hard class: only 11 test samples, recall 0.18
- Class weighting doubled rare-class recall (0.18 → 0.45) but lowered CV macro-F1 (0.8465 → 0.8090) — trade-off, not a free win

## Figure
figures/imbalance_ablation.png

## Say out loud (3-5 sentences)
The best model is selected by CV macro-F1, because picking by test score would use the test set as a decision tool and break our honest evaluation guarantee. Gradient boosting with no imbalance handling scores 0.8465 CV macro-F1, achieving perfect recall on three of four classes. The rare class `reset-both` has only 11 test samples, making its recall unstable — gradient boosting catches 2 of 11 without weighting. Adding class weighting raises that to 5 of 11 (recall 0.45), but lowers the overall CV macro-F1 by 0.037 and costs some `deny` recall; this trade-off is worth flagging to the lecturer rather than hiding.

## If the lecturer asks
Q: Why not pick the model with the highest test score?
A: Choosing by test score makes the test set part of the model-selection process, so it no longer measures generalisation honestly. CV on the training set is what guides the selection; the test score is reported afterward as an independent check.

Q: Did class weighting help the rare class?
A: Yes — `recall_reset-both` went from 0.18 to 0.45. But CV macro-F1 dropped from 0.8465 to 0.8090 and `deny` recall fell slightly. It's a genuine trade-off: weighting helps the rarest class but slightly hurts overall balance.

Q: What if the two top models are statistically tied?
A: If their CV macro-F1 means differ by less than their standard deviations overlap, they are statistically tied. We would then prefer the simpler or faster model, or the one with better recall on the rare class, and state that reason explicitly rather than pretending there is a clear winner.
