## Team and credits

### Who owned what

| Person | Slice | Main outputs |
|---|---|---|
| Muhamad Nafi' Mulyo | Captain | repo, `src/runner.py`, `src/compare.py`, tests, notebook, README, slide assembly |
| Bima Satriawan | A: data | `src/data.py`, data freeze, `results/counts.json`, leakage audit, data findings |
| Ahmad Zaki Fauzan Nabil | B: Random Forest and stacking | `src/models/rf.py`, `src/models/stacking.py`, feature importance, RF and stacking model cards, method slide |
| Muhammad Nazwar Fakhrurrozy | C: protocol, boosting and balanced ensemble | `src/protocol.py`, `src/models/gb.py`, `src/models/balanced_ensemble.py`, imbalance test, GB and balanced-ensemble model cards |
| Rayyan Binar Ramadhan | D: baseline and errors | `src/metrics.py`, `src/models/logreg.py`, error analysis, baseline model card |

Each person worked on their own branch and opened a pull request to `main`. The captain reviewed and merged. Work between people passes only through the files and functions defined in `docs/00-shared-contracts.md`.

### Lessons learned

- **Bima (A):** delete exact duplicates before splitting, and hash the frozen split so any later data change is detected instead of silently invalidating results.
- **Zaki (B):** Gini/impurity importance was visibly biased toward high-cardinality port numbers, so permutation importance on macro-F1 was needed to show that connection duration and destination port actually drive the decisions.
- **Nazwar (C):** class weighting makes the model recognise the rare class more often, but that does not automatically raise CV macro-F1 — imbalance handling has to be judged with CV score and per-class recall together.
- **Rayyan (D):** near-perfect accuracy can hide a model that misses the rare class almost every time; comparing macro-F1 against per-class recall made the baseline's limits obvious.
- **Nafi (captain):** a contract only exists if a test enforces it, and generated artifacts such as `results/comparison.csv` must be regenerated from `metrics.json` rather than hand-merged.

### How AI was used

Claude Code scaffolded the code and documents from the written specifications in `docs/prd/`. Each member reviewed, ran and can explain their own slice, and the tests in `tests/` check that every part meets its contract.

### References

- UCI Machine Learning Repository, *Internet Firewall Data* (id 542). DOI 10.24432/C5131M. CC BY 4.0.
- Pedregosa et al., *Scikit-learn: Machine Learning in Python*, Journal of Machine Learning Research 12, 2011.
