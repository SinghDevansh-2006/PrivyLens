# PrivyLens final run report

## Final result

Live Mozilla collection and training were performed. The first 24-candidate experiment was followed by a requested vocabulary expansion. Its validation search compared **96 candidates**: BoW/TF-IDF × unigram/unigram+bigram × original/balanced training × alpha {0.1, 0.5, 1, 2} × vocabulary caps {10,000, 30,000, all training features}.

Final selected model: **Bag of Words + unigrams/bigrams, original training proportions, alpha 0.5, all learned training features**. Validation macro F1 **0.8629**, compared with **0.8607** for the initial 10,000-feature winner. No test metric entered candidate selection.

**Final fresh-test accuracy: 86.69%; macro F1: 0.8459.**

## Data and test isolation

18,896 live records from six Mozilla extensions → 11,270 retained unique normalized reviews. Original development sample: 10,000. Its fixed seed-42 split remains **6,000 training + 2,000 validation**. The previous 2,000-review test was retired after its first evaluation and never reused to fit, select or evaluate the revised final model. The **1,270 reviews excluded by the original cap** became a fresh final test, evaluated only after freezing the 96-candidate validation winner. All normalized texts and IDs are disjoint across these groups.

The final study total shown in the UI is 9,270 (6,000 train + 2,000 validation + 1,270 fresh test); 2,000 retired test reviews remain excluded. Corpus charts describe all 11,270 retained reviews. Balanced candidates undersample only training to 3,682 rows, with no alteration of validation or final-test class distributions. The selected model remains fitted on its 6,000 original training rows; there is no validation refit.

| Final split | Negative | Positive |
|---|---:|---:|
| train | 1841 | 4159 |
| validation | 613 | 1387 |
| test | 389 | 881 |

## Validation comparison

The full ranking is in `artifacts/validation_results.csv`. Best setting per representation/ngram/sampling combination:

| Representation | Features | Training | Alpha | Vocabulary | Validation macro F1 |
|---|---|---|---:|---|---:|
| BoW | Words + word pairs | original | 0.5 | all | 0.8629 |
| TF-IDF | Words + word pairs | original | 0.1 | 10000 | 0.8570 |
| BoW | Single words | original | 2 | 10000 | 0.8439 |
| BoW | Words + word pairs | balanced | 0.5 | 10000 | 0.8373 |
| TF-IDF | Words + word pairs | balanced | 0.1 | 10000 | 0.8344 |
| TF-IDF | Single words | original | 0.1 | 10000 | 0.8209 |
| BoW | Single words | balanced | 0.5 | 10000 | 0.8141 |
| TF-IDF | Single words | balanced | 0.1 | 10000 | 0.8046 |

## Final test metrics

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Negative | 0.7670 | 0.8123 | 0.7890 | 389 |
| Positive | 0.9149 | 0.8910 | 0.9028 | 881 |

| Actual / predicted | Negative | Positive |
|---|---:|---:|
| Negative | 316 | 73 |
| Positive | 96 | 785 |

## Requested criticism-word coverage: unresolved

**A larger vocabulary did not reliably fix the requested criticism examples.** These diagnostics were checked after freezing the model and were not injected into training or used as a selection metric. They are development examples, not a separate accuracy benchmark.

| Diagnostic | Final prediction | Assessment |
|---|---|---|
| ugly | Positive | Incorrect for the intended negative sense |
| The interface is ugly. | Positive | Incorrect |
| The design is hideous. | Positive | Incorrect |
| This looks awful. | Positive | Incorrect |
| The interface is horrible. | Negative | Correct |
| The layout is unattractive. | Negative | Correct, despite the unseen adjective |
| The interface is not ugly anymore. | Negative | Incorrect for the intended positive sense |
| I expected better performance from this password manager. | Positive | Still incorrect |

Training support explains some limitations: “ugly” occurs in only nine training reviews (five positive-rated, four negative-rated); “hideous” and “unattractive” occur in none. “Awful” occurs in 10 negative-rated and two positive-rated reviews, “horrible” in 26 negative-rated and six positive-rated reviews, and “disgusting” in one of each. Rating-derived labels reflect the whole review and can conflict with criticism of one aspect. More vocabulary alone does not provide missing sentiment supervision. No keyword override or automatic synonym sentiment rule was added.

To improve this reliably, obtain a separately annotated, real review set with enough appearance/quality criticism, negated praise and criticism, and mixed sentiment. Re-label whole-review sentiment independently of star ratings. Reserve a new test before making further changes; both test sets above are now consumed. Original course attachments are still needed to determine whether an additional classifier or lexical method is allowed. No claim is made that the final model handles all synonyms, sarcasm, or indirect criticism.

## Software and UI verification

The collection/cleaning/training/export modules were executed on the real API extraction. Focused tests cover exact legacy model compatibility, negation and noun lemmatization, disjoint splits, training-only balancing/vocabulary, positive/negative Streamlit predictions, a 56-emoji overlay and empty input. Notebook schema and code-cell syntax were validated; the entire notebook was not run through a Jupyter kernel.

Browser checks covered narrow and desktop layouts, positive/negative results, and the decorative overlay: 56 elements, viewport-sized bounds, pointer-events:none, randomized 2.8–4.2-second durations and staggered starts. Reduced motion is implemented in CSS; the OS preference was not toggled during this session. The follow-up UI revision replaces the six palettes with yellow Light and Dark appearances. The best BoW and TF-IDF validation results are shown prominently, and both validation-selected representations are selectable for prediction. The existing BoW fitted object and final-test metrics were preserved; a TF-IDF model was fitted on training only using its already selected configuration, reproducing validation macro F1 0.8570275081. No final-test predictions were made for that comparison export. The main model panel uses readable names; detailed settings belong to the evaluation table.

## Compatibility, provenance and remaining audit

Original V1 artifacts remain in `legacy_artifacts/` with their exact legacy cleaner. V2 artifacts use `wordnet-noun-v2` and matching model/vectorizer/summary/hash/dependency versions. Raw text and local split IDs are excluded from the deliverable. Model vocabulary may still reveal review fragments; inspect before public distribution.

Python 3.9.6; scikit-learn 1.6.1, nltk 3.9.2, numpy 2.0.2, pandas 2.3.3, joblib 1.5.3, scipy 1.13.1.

Model SHA-256: `dfa4381450bd2540fd749be216717bdd540a784433da275c7040fba58624bc39`

Snapshot SHA-256: `d46189dcf672ef17577caed8c95d108a6c44eb1c81d6df4a11809b8f69174b58`

**Course-source audit is incomplete.** The original PrivyLens ZIP/notebook were inspected, but the original Samsung PDF and lab notebooks were unavailable through the recent-turn chat reader, local search and unsigned-in browser. Their page/cell claims are provisional. No optional classifier was added. Supply those files in this chat to finish that audit.

The initial 24-candidate report and 2,000-review test result (87.2% / 0.8548) are preserved under `history/` as historical evidence, not the final model metrics. Final and historical test sets differ, so their scores must not be interpreted as a direct improvement comparison. Cloud deployment and the Docker build have not been performed.

## Latest interface correction

Yellow Light/Dark modes now apply to the static page/header, inputs, result cards, charts and table cells. The moving background and “Field Notes” title were removed. Only post-classification emojis animate. Both BoW and TF-IDF can be selected, and the displayed validation scores/prediction label follow that choice; the final-test report remains explicitly attached to the BoW winner. The word-frequency chart ValueError (a duplicate `Count` column name during reshaping) was fixed by using a distinct value-column name.

The final regression checks passed with both selectable models and both yellow appearances. Live browser verification showed no error panels, no animated background iframe, no emoji overlay before classification, and no “Field Notes” heading.

For the observed review “the extensions are so ugly”, shared preprocessing produces “the extension are so ugly”. BoW predicts Negative (70.71% model score); TF-IDF predicts Positive (63.98%). BoW retains “so ugly” in its 78,730-feature vocabulary; the validation-selected TF-IDF model's 10,000-feature vocabulary omits that bigram. Both fits use a positive training prior of 69.32%. This is a documented model limitation, not an explanation based on overall accuracy and not an artifact mismatch. The UI now shows both predictions and flags disagreements; it does not force labels to agree or fabricate a successful model correction. The processed-text panel and expander label use high-contrast dark-mode colors.
