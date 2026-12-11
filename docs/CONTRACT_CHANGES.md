# Contract changes

Every change to a contract in `00-shared-contracts.md` is logged here.

| Version | Date | Change | Who is affected | Owner |
|---|---|---|---|---|
| v1.1 | 2026-11-24 | N1 fetch mechanism: `ucimlrepo.fetch_ucirepo(542)` fails with `DatasetNotFoundError`, so `data_fetch.fetch()` downloads UCI's static zip instead. Output file, headers, signature and CLI are unchanged. PRD-nafi N1 wording to be updated. | Nobody downstream | Nafi |
| v1.2 | 2026-11-30 | `.gitattributes` keeps `train.csv` and `test.csv` byte-exact (CRLF, as hashed in `freeze.json`). Data, hashes and split unchanged. | A, B, C, D | Nafi |
| v1.3 | 2026-12-05 | Scope grew to 5 models (D3): B7 `stacking` and C7 `balanced_ensemble` join `rf`, `gb`, `logreg`. Comparison schema (§6.1) gains a derived `recall_macro` column (mean of `test.per_class[*].recall`); `evaluate()` and `metrics.json` are unchanged. Reporting emphasis (D6) is now recall (`recall_macro`, `recall_reset-both`), weighted-F1 and the confusion matrix, while tuning/selection stay on CV macro-F1 (D5, D8). Ownership table gains B's and C's new model paths. | A, B, C, D, N3, N4, N5, N6 | Nafi |
| v1.4 | 2026-12-05 | §6.3 C3 gains a required tracked reproducer, `src/imbalance_ablation.py` (CLI `python -m src.imbalance_ablation`), owned by C. It evaluates every variant with train-only CV and scores test once per variant; it is the evidence for leakage-audit check 6. CSV schema and numbers unchanged. | A, C | Nafi |
| v1.5 | 2026-12-11 | Weighted-F1 removed from reporting: `evaluate()` no longer returns `test.weighted_f1`, and `comparison.csv` drops `test_weighted_f1`. Reporting emphasis is recall per class (especially `reset-both`) plus the confusion matrix; macro-F1 remains the selection and balance guardrail. The information stays derivable from `confusion_matrix`. | B, C, D, N3, N4, N5, N6 | Nafi |
