# Task split and lessons learned
Owner: nafi
Source files: docs/00-shared-contracts.md, docs/lessons/a.md, docs/lessons/b.md, docs/lessons/c.md, docs/lessons/d.md, results/comparison.csv

## On the slide (max 5 bullets)
- Five vertical slices: data (Bima), Random Forest + stacking (Zaki), protocol + boosting + balanced ensemble (Nazwar), metrics + baseline + error analysis (Rayyan), integration (Nafi)
- Each person owns one model or analysis, one README section and one slide card; work meets only through files fixed in `docs/00-shared-contracts.md`
- Adding `stacking` and `balanced_ensemble` needed no runner or notebook change: a new module in `src/models/` is discovered automatically
- Lessons A/B: dedupe before splitting and hash the split; impurity importance favours high-cardinality ports, so permutation importance on macro-F1 drives the feature story
- Lessons C/D/Nafi: class weighting lifts rare recall without guaranteeing CV macro-F1; accuracy hides rare-class failure; contracts need tests, and generated files are regenerated, never hand-merged

## Figure
none

## Say out loud (3-5 sentences)
We split the project into five vertical slices, so each person owns one model or analysis, one README section and one slide, and everything meets through the contracts instead of through each other's code. That is why adding two extra models near the end only meant dropping two new modules into `src/models/` — the runner, the notebook and the comparison picked them up automatically. The honest lessons: clean and hash the data before splitting, trust permutation importance over impurity importance on this data, and judge imbalance handling by per-class recall and CV score rather than accuracy. The one merge conflict we hit was on a generated CSV, which we fixed by regenerating it from `metrics.json` instead of hand-merging.

## If the lecturer asks
Q: How did you split the work?
A: Five vertical slices, each with one model or analysis, one README section and one slide card. The load is balanced and every person can defend their own part, because nobody had to read another person's code — they use the documented file or function.

Q: Did the extra ensemble models help?
A: Yes, on the metric we care about. `balanced_ensemble` raised `reset-both` recall from 0.36 (RF) to 0.55 with only 6 `deny` false positives, and the confusion matrix shows the remaining errors are `reset-both` predicted as `deny`. The trade-off is real but small, and it is visible per class rather than hidden inside one aggregate score.

Q: What would you do differently?
A: Change the contract and the tests in the same commit as a scope change. We updated the PRDs first, the schema lagged behind, and that lag is exactly what produced our only merge conflict.
