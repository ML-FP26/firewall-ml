# Internet Firewall Data: Multiclass Classification

Predicting what a firewall did with a network connection (`allow`, `deny`, `drop`, `reset-both`) from 11 traffic features. One notebook, one frozen split, five experiments, one honest conclusion.

The class that matters is `reset-both`: 54 rows in the raw data, 43 in train, 11 in test. It is the firewall's active mitigation signal, and aggregate accuracy hides it completely.

## Dataset

UCI Machine Learning Repository, *Internet Firewall Data* (id 542), DOI [10.24432/C5131M](https://doi.org/10.24432/C5131M), CC BY 4.0.

- 65,532 rows, 12 columns, no missing values
- 8,362 exact duplicate rows removed before splitting
- 57,170 rows left: 45,736 train / 11,434 test, stratified 80/20, `random_state=42`
- 11 numeric features: 4 port columns, 6 byte/packet counters, connection duration
- 4 classes: `allow` (57.4%), `deny` (22.9%), `drop` (19.6%), `reset-both` (0.08%)
- 9 groups of rows share identical features but carry different labels (label noise, kept and reported)

## Protocol

- exact duplicates removed before the split, so no row appears on both sides
- frozen split with sha256 verification; the test file is never used for tuning or selection
- 5-fold stratified cross-validation on train, scored by macro-F1
- every variant refit on the full train file and scored on test exactly once
- `vanilla` vs `balanced` (class weighting / balanced sampling) tested as separate variants
- selection is cost-sensitive, not accuracy-driven: `allow -> reset-both` must stay at zero, then maximise rare recall, then keep false resets on `deny` low

## Results

Test metrics come from one holdout. `reset-both` has only 11 test rows, so one row is about 9 recall points; treat test recall as an indication, not a stable estimate.

| model | variant | CV macro-F1 | CV rare recall | test rare recall | false resets from deny | allow -> reset |
|---|---|---:|---:|---:|---:|---:|
| rf | balanced | **0.8641** | 0.3694 | 5/11 | 2 | 0 |
| gb | balanced | 0.8481 | **0.5111** | 6/11 | 9 | 0 |
| balanced_ensemble | balanced | 0.8512 | 0.4417 | 6/11 | 7 | 0 |
| stacking | balanced | 0.8042 | 0.6556 | 8/11 | 32 | **1** |
| logreg | balanced | 0.6993 | 0.5556 | 9/11 | 441 | **131** |
| logreg | vanilla | 0.7380 | 0.0000 | 0/11 | 0 | 0 |

### Final model: `gb` balanced, raw features

- zero `allow -> reset-both` leaks
- highest CV rare recall among the safe models (0.5111)
- false resets land on `deny`, traffic that was already blocked
- a single model, simple to train and explain

`stacking` is disqualified despite the highest recall: it sends one allowed connection to `reset-both`. `logreg` balanced leaks 131 allowed rows and creates 441 false resets. `rf` balanced is the best all-round classifier and the cleanest on false alarms, but misses more of the class we care about.

### Feature engineering: rejected

Three groups tested on `gb` balanced inside the same CV: port structure, volume shape, and both. None improved CV rare recall (raw 0.5111, ports 0.4889, volume 0.4389, both 0.4861). Test recall stayed 6/11 for every variant. Volume features cut false resets from 9 to 7, which is 2 rows out of 1,608 `deny` rows and not worth a 7-point CV recall loss. The model keeps the raw 11 features.

## Run it

```bash
git clone https://github.com/ML-FP26/firewall-ml.git
cd firewall-ml
git checkout rebuild/clean      # skip once merged into main
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/final_project.ipynb
```

Run all cells. The notebook is self-contained: EDA, protocol, baseline, S1 Random Forest, S2 Gradient Boosting, S3 Balanced Ensemble, S4 Stacking, confusion matrices, S5 feature engineering, and the final decision. A cold run takes about 12 minutes; stacking is the expensive part.

## Limitations

- 43 train and 11 test `reset-both` rows. All rare-class rates are noisy.
- one fixed 80/20 holdout, not repeated resampling.
- features are aggregate counters: no payload, no packet contents, no time of day.
- the model predicts what the firewall did, not whether traffic is malicious.
- not deployed; false-reset cost is estimated from the confusion matrix, not measured in production.

## Team

| Slice | Name | NRP |
|---|---|---|
| Captain: integration, notebook, evaluation | Muhamad Nafi' Mulyo | 5054251005 |
| A: data, freeze, audit | Bima Satriawan | 5054251031 |
| B: Random Forest, stacking, features | Ahmad Zaki Fauzan Nabil | 5054251044 |
| C: protocol, boosting, balanced ensemble | Muhammad Nazwar Fakhrurrozy | 5054251040 |
| D: metrics, baseline, error analysis | Rayyan Binar Ramadhan | 5054251025 |

Group 6, Pembelajaran Mesin. Dataset credit: UCI Machine Learning Repository and the dataset creators.
