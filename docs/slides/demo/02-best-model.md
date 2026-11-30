# Best Model and Why
Owner: c
Source files: results/comparison.csv, results/imbalance_ablation.csv, results/gb/metrics.json

## On the slide (max 5 bullets)
- Best model chosen by **CV macro-F1 mean** — never by test score (Decision D8)
- RF rank 1 (CV 0.8655 ± 0.0425) vs GB rank 2 (CV 0.8465 ± 0.0325): gap = 0.019 < RF std → **statistically tied**
- Tie-break favours **RF**: simpler (bagging), faster (1.35 s vs 3.77 s), better recall on rare `reset-both` (0.36 vs 0.18)
- Both models perfect on `allow` and `drop`; similar on `deny` (~0.995)
- `reset-both` is the hard class: only 11 test samples, recall unstable for both models

## Figure
figures/imbalance_ablation.png

## Say out loud (3-5 sentences)
The best model is selected by CV macro-F1, because picking by test score would use the test set as a decision tool and break our honest evaluation guarantee. RF ranks first with 0.8655, GB second with 0.8465 — but the gap of 0.019 is smaller than RF's own CV standard deviation of 0.042, so we cannot call this a clear win. The two models are statistically tied, and we break the tie in favour of RF because it is simpler, trains faster, and handles the rare `reset-both` class slightly better. This is an honest conclusion: we do not pretend there is a winner when the numbers do not support it.

## If the lecturer asks
Q: Why not pick the model with the highest test score?
A: Choosing by test score makes the test set part of the model-selection process, so it no longer measures generalisation honestly. CV on the training set is what guides the selection; the test score is reported afterward as an independent check.

Q: RF and GB are statistically tied — how did you decide?
A: The gap in CV macro-F1 (0.019) is smaller than RF's CV standard deviation (0.042), so the difference is within normal fold-to-fold variation. We call it a tie and break it on secondary criteria: RF is simpler (bagging vs sequential boosting), trains ~2.8× faster, and has better recall on the rarest class (0.36 vs 0.18). We state the tie explicitly rather than pretending there is a clear winner.

Q: Did class weighting help the rare class in GB?
A: Yes — `recall_reset-both` went from 0.18 to 0.45 with `class_weight=balanced`. But CV macro-F1 dropped from 0.8465 to 0.8090 and `deny` recall fell slightly. It is a genuine trade-off, not a free win.
