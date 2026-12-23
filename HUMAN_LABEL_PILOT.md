# Human-label pilot

## Scope and status

The project author labeled **60 real Mozilla reviews** with star ratings and model predictions hidden: **40 training-audit reviews and 20 validation reviews**. This is a single-annotator pilot. Two training labels were clarified with the author; the original answers and revisions are retained privately. No second annotator or inter-rater agreement is claimed.

The author stopped labeling due to fatigue. **No fresh human-labeled test result is available.** Thirty fresh blind-test items have been prepared privately for a later session; none was evaluated. The approved UI, preprocessing, and serving artifacts remain unchanged.

## Label audit

| Partition | Positive | Negative | Mixed/neutral | Unclear | Binary coverage |
|---|---:|---:|---:|---:|---:|
| Training audit | 17 | 16 | 5 | 2 | 33/40 |
| Human validation | 13 | 4 | 1 | 2 | 17/20 |

Among the 33 binary training annotations, **five differ from the rating-derived label**. Seven ambiguous or unclear training reviews are excluded from corrected binary training. The remaining unaudited training examples retain their explicitly weak, rating-derived labels. The targeted training audit was selected for contextual language; it does not estimate the error rate across the whole corpus.

## Experiments

Twenty-four retrained MultinomialNB variants were compared with two frozen serving-model controls. The registered grid compares BoW/TF-IDF, single words/word pairs, original/balanced training, and human-example weights of 1, 2, or 4. Other vectorizer and classifier settings were frozen from the previous representation winners. Each vocabulary is fitted on its training subset only. No human validation or test example enters fitting.

Selection uses human-validation macro F1, then negative recall, then lower human weight, then stable order. A frozen control wins an exact tie. Only MultinomialNB is used; Logistic Regression and SVM were not introduced because source-course support remains unverified.

## Results on the 17 binary validation reviews

| Model | Correct | Accuracy | Macro F1 | Negative recall |
|---|---:|---:|---:|---:|
| Existing BoW control | 16/17 | 94.1% | 0.9101 | 75% (3/4) |
| Best corrected BoW | 16/17 | 94.1% | 0.9101 | 75% (3/4) |
| Existing TF-IDF control | 15/17 | 88.2% | 0.8365 | 75% (3/4) |
| Best corrected TF-IDF | 16/17 | 94.1% | 0.9101 | 75% (3/4) |

The retrained variants **did not beat the current BoW default**. The registered tie-break retains that existing fitted model. Corrected TF-IDF gained one validation match; that is a development result, not independent evidence of improvement.

The validation sample has only four negative reviews. One error changes overall accuracy by 5.9 percentage points and negative recall by 25 points. Three mixed/unclear reviews are excluded from binary scoring, so coverage is 85%. These numbers must not be advertised as general real-world accuracy or as a test score.

## Deliverables and safeguards

- `human_training.py` validates annotation provenance, applies training-only corrections, compares models and freezes the selected candidate before test labeling.
- `experimental/human_label_pilot/` contains the staged model pair, aggregate validation comparison and freeze receipt. It is not a replacement for `artifacts/`.
- Mixed/unclear labels are retained in the audit and excluded transparently from the binary task.
- Pending labels, foreign training IDs, duplicate normalized text, source/text mismatches and changed frozen artifacts are rejected.
- Raw reviews, individual human labels, review IDs, test questions and prediction-level receipts remain private in the working directory and are excluded from the project ZIP.
- UI-source hashes and the serving-model hash are checked against their pre-work values.

## Remaining work

The prepared blind test can be labeled later, after the candidate choices remain frozen. Report its class counts, ambiguous-case coverage, per-class precision/recall/F1, macro F1 and uncertainty separately from validation. Do not tune against that test or the 14 earlier assistant-written development examples. A larger, independently reviewed annotation set would be needed for stronger conclusions about subtle criticism, sarcasm and mixed sentiment.

All 11 software checks passed, including annotation validation, split guards, frozen-model integrity, UI fingerprinting, existing preprocessing compatibility and Streamlit behavior. The approved UI files and live model bytes match their pre-work hashes.
