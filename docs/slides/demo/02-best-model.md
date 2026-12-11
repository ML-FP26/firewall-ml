# Best Model and Why
Owner: c
Source files: results/comparison.csv, results/imbalance_ablation.csv, results/balanced_ensemble/metrics.json, results/rf/metrics.json, results/stacking/metrics.json, results/gb/metrics.json

## On the slide (max 5 bullets)
- **Statistically tied at the top (by CV):** `rf` (`0.8655 ± 0.0425`) vs `balanced_ensemble` (`0.8583 ± 0.0302`), gap `0.0072 < std`
- **Tie-break favours `balanced_ensemble` on Recall:** `recall_reset-both` **0.5455** (6/11) vs `rf` **0.3636** (4/11), `recall_macro` **0.8842** vs **0.8398**
- **Majority traffic stays intact:** `balanced_ensemble` keeps `recall_deny` at **0.9913** with only **6** `deny`→`reset-both` false positives, whereas `logreg` misses **100%** of `reset-both` (`0.0000`)
- **Confusion Matrix insight:** standard models misclassify `reset-both` as `deny` (`gb` 9/11, `logreg` 9/11 + 2 `allow`); `stacking` hits **0.7273** recall (8/11) but adds 51 `deny`→`reset-both` false alarms (CV `0.7887`)
- **Key emphasis:** high accuracy (~0.998) hides rare misses — **Recall** + **Confusion Matrix** show the 2 new ensembles genuinely improve `reset-both` detection

## Figure
figures/imbalance_ablation.png

## Say out loud (3-5 sentences)
Across all five models chosen by CV macro-F1, `rf` (`0.8655`) and our new `balanced_ensemble` (`0.8583`) are statistically tied because the `0.0072` gap is well within their CV standard deviations. What we want to emphasize is that high accuracy near `0.998` hides critical failures on `reset-both`, where Confusion Matrices show standard models misclassify almost every rare row as `deny`. Prioritising **Recall** breaks the tie in favour of `balanced_ensemble`, which triples `reset-both` recall over gradient boosting (`0.5455` vs `0.1818`) and beats `rf` (`0.3636`), with only 6 `deny` false positives. Meanwhile, `stacking` reaches the highest `reset-both` recall (`0.7273`) at the expense of precision and lower CV macro-F1 (`0.7887`), proving that balanced ensembling gives the cleanest security-vs-traffic trade-off.

## If the lecturer asks
Q: Why call RF and Balanced Ensemble tied instead of declaring RF the sole winner?
A: Their CV macro-F1 difference (`0.0072`) is much smaller than both standard deviations (`0.0425` and `0.0302`), so claiming RF is definitively better would overstate fold-to-fold noise. Breaking the tie using our primary evaluation emphasis — **Recall** on the rare `reset-both` class (`0.5455` vs `0.3636`) — favours `balanced_ensemble`, while `rf` remains the fastest and simplest option (`1.35 s` vs `4.88 s`).

Q: Why emphasize Recall and Confusion Matrix together?
A: In firewall security, missing a `reset-both` event (low Recall) is dangerous, while the **Confusion Matrix** confirms majority traffic (`allow`, `drop`, `deny`) stays reliable — for `balanced_ensemble`, only 6 `deny` rows become `reset-both`. It also pins down the exact failure mode: errors concentrate between `reset-both` and `deny`, explaining why our 2 new ensemble/stacking models were needed.

Q: Why didn't Stacking win overall even though its `reset-both` recall is 0.7273?
A: Stacking caught 8 of 11 `reset-both` rows, but its Confusion Matrix shows 51 `deny` rows mislabeled as `reset-both`, dropping `reset-both` precision to `0.1333` and CV macro-F1 to `0.7887`. `balanced_ensemble` hits 6 of 11 with only 6 `deny` false positives.
