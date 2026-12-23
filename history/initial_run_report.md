# PrivyLens measured run

Completed on 03 December 2026, 18:52 IST.

## Data and execution

Fresh live Mozilla collection completed for all 12 extension/rating groups: **18,896 reviews**, **11,270 retained unique English-screened reviews**, stratified model sample **10,000**. No synthetic examples are used in these metrics.

Class distributions:

| Split | Negative | Positive |
|---|---:|---:|
| train | 1841 | 4159 |
| validation | 613 | 1387 |
| test | 613 | 1387 |

Only training was undersampled for balanced candidates (3,682 rows: 1,841 per class). Validation and test remained unchanged. Each candidate vocabulary was fitted on its own training subset. Seed 42; 10,000 features; alpha 0.5, 1, 2; 24 candidates. No refit on validation.

## Validation comparison

Best smoothing value within each representation/ngram/sampling configuration, ranked by validation macro F1. The full 24-row ranking is in `artifacts/validation_results.csv`.

| Representation | Ngrams | Training | Alpha | Validation macro F1 | Validation accuracy |
|---|---|---|---:|---:|---:|
| BoW | 1–2 | original | 0.5 | 0.8607 | 87.75% |
| BoW | 1 | original | 2 | 0.8439 | 86.90% |
| TF-IDF | 1–2 | original | 0.5 | 0.8401 | 86.85% |
| BoW | 1–2 | balanced | 0.5 | 0.8373 | 85.10% |
| TF-IDF | 1–2 | balanced | 0.5 | 0.8330 | 84.55% |
| BoW | 1 | balanced | 0.5 | 0.8141 | 82.95% |
| TF-IDF | 1 | balanced | 0.5 | 0.8001 | 81.30% |
| TF-IDF | 1 | original | 0.5 | 0.7641 | 82.50% |

Selected **BoW / unigram+bigram / original / alpha=0.5**, with validation macro F1 **0.8607**.

## Untouched test evaluation

The winner was frozen before the 2,000-review test evaluation. **Accuracy: 87.20%; macro F1: 0.8548.** No other candidate's test performance was used or reported for selection.

| Label | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Negative | 0.7554 | 0.8613 | 0.8049 | 613 |
| Positive | 0.9347 | 0.8767 | 0.9048 | 1387 |

| Actual / predicted | Negative | Positive |
|---|---:|---:|
| Negative | 528 | 85 |
| Positive | 171 | 1216 |

## Known failure and scope

**The known diagnostic “I expected better performance from this password manager.” still predicts Positive**, with a model score of 99.09%. That is a misclassification, not a successful fix. It was checked only after model selection/test evaluation and was not added to training. This illustrates why Naive Bayes scores should not be presented as calibrated confidence. Bigrams cannot learn a phrase’s negative meaning without useful training evidence. No sentence-specific rule was introduced.

The revised method outperformed the other tested configurations on validation in this run. Its test score is not directly comparable to the old saved 80/20 score: preprocessing, sample and split have changed. No claim is made of proven improvement on independently written human reviews, sarcasm, indirect criticism, future versions or unseen extensions. Near duplicates and correlated authors can remain despite exact normalized deduplication. Rating labels and English screening are imperfect.

## Software and UI checks

- Full live collection → cleaning → all 24 validation candidates → selected-model test evaluation → artifact export completed through the shared project modules.
- Notebook schema validated and every code cell parsed. The entire notebook was not executed through a Jupyter kernel in this session; its shared collection/training modules were executed in the integration run above.
- Exact legacy preprocessing and predictions matched the preserved original vectorizer/model pairs on regression examples.
- Focused tests check preserved negation, noun lemmatization, disjoint train/validation/test IDs/texts, balanced training only, and exclusion of validation-only tokens from the learned vocabulary.
- Streamlit AppTest covers positive and negative predictions, 56-emoji overlay creation, empty-input handling and removal of stale results.
- Running browser checked at narrow and desktop breakpoints. Positive and negative results rendered; the live DOM confirmed 56 decorative emoji elements, full viewport bounds and pointer-events:none. Individual motion durations are randomized from 2.8 to 4.2 seconds, with starts staggered up to 0.9 seconds.
- Reduced-motion handling is implemented in both CSS and the canvas media-query listener. The test browser had reduced motion off; an OS-level reduced-motion preference was not toggled during this session.
- Cloud publishing and the Docker build were not performed.

## Source audit gap

The original project ZIP and PrivyLens notebook were inspected. The original Samsung course PDF and source lab notebooks were not retrievable from the recent-turn chat reader, local files, or the unsigned-in browser conversation. The source notebook’s citations are preserved as provisional context, not independently verified evidence. Supply those original attachments to finish the requested algorithm-scope audit. No optional classifier was added.

## Reproducibility and compatibility

Python 3.9.6; scikit-learn 1.6.1; nltk 3.9.2; numpy 2.0.2; pandas 2.3.3; joblib 1.5.3; scipy 1.13.1.

Snapshot SHA-256: `d46189dcf672ef17577caed8c95d108a6c44eb1c81d6df4a11809b8f69174b58`

Model SHA-256: `be2f49b7ba4bec34476200a9b07c483c5dfc6f296355aaa5f7e40501c953fd94`

Input project ZIP SHA-256: `32c93da56cda54c6adb38371116295f5f4044e207bf522968af912c3bd9c3bec`

Raw reviews, cleaned text and the split manifest are retained privately in the working directory, excluded from the deliverable ZIP. Public model vocabulary can still reveal review fragments; inspect before publishing. Artifacts are tied to preprocessing ID `wordnet-noun-v2`. Legacy artifacts remain separately available under their exact original regex/stopword cleaner.
