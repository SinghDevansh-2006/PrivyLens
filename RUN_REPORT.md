# PrivyLens V3 — measured results

## What was changed

Yellow Light/Dark appearances now cover the whole app, including tables, charts, alerts, expanders and processed text. The main interface uses a compact branded header, readable metric cards, a segmented navigation bar, a structured result card and labeled score bars. Copy was shortened. A brief, skippable welcome screen introduces PrivyLens and Mozilla reviews once per session; its surrounding emojis stay still. The welcome screen stays static for reduced motion. Only post-classification emoji reactions move; there is no animated page background, canvas, rain effect or confetti. Disagreements are shown without an emoji reaction.

## Preprocessing and migration

V3 uses `wordnet-repeat-v3`: regex tokenization and negation expansion, dictionary-checked repeated-letter normalization, then default noun lemmatization. WordNet is used to verify candidate spellings, not to assign sentiment. Valid spellings such as “good”, “cool” and “pretty” are preserved. Repeated-letter candidates keep valid doubles and are bounded to prevent excessive work. Examples: “soooooooo uglyyy” → “so ugly”; “sooooo goooood” → “so good”. This does not fix every spelling error, slang term or sentence meaning.

This preprocessing change was retrained rather than attached to old weights. The application explicitly supports the original regex V1, WordNet V2 and current V3 preprocessing IDs. Old model/summary files are backed up when replacing the project. The WordNet spelling adaptation is a new domain-specific use of the existing regex/WordNet core; exact syllabus permission remains unverified without the original course attachments.

## Selection and fresh test isolation

Retained development data after V3 deduplication: **5,998 training + 2,000 validation**. Review IDs come from the earlier fixed development split; two training rows were removed by the new normalized-text deduplication. All 3,270 previously evaluated test rows were retired and never used in the new training or selection.

Compared **288 candidates**: original/balanced training × BoW or TF-IDF × unigrams or unigrams+bigrams × vocabulary limits 10,000/30,000/all × alpha 0.1/0.5/1/2 × learned/uniform Naive Bayes class priors. TF-IDF additionally compares L2 normalization with unnormalized TF-IDF; BoW remains counts. This gives 96 BoW and 192 TF-IDF candidates. Each vocabulary and each fitted classifier sees training only. The same validation set is used throughout. Select highest validation macro F1; stable loop order breaks exact ties. No validation refit.

| Representation | Best validation macro F1 | Accuracy | Features | Vocabulary | Alpha | Scaling | Prior |
|---|---:|---:|---|---|---:|---|---|
| BoW | 0.8623 | 88.15% | Unigrams + bigrams | all | 0.5 | counts | learned |
| TF-IDF | 0.8587 | 87.60% | Unigrams + bigrams | 30000 | 2 | none | learned |

Both representation winners are exported and selectable. BoW is the overall validation winner and remains the default. Its fitted model is frozen before final-test prediction.

Fresh live ClearURLs collection returned 372 written, non-neutral reviews. After English screening, normalization, conflicting-label removal and exclusion of every normalized text/ID found in the original source corpus, **277 reviews** remained: **101 negative / 176 positive**. This is an **unseen-extension test**, not a random split of the original six extensions. Privacy Badger was also collected but was not evaluated or used in training; its written negative group contained only one record. No holdout was chosen based on prediction performance.

**Final unseen-extension test: accuracy 78.34%, macro F1 0.7597.** Only the overall validation winner was evaluated. Earlier test results are historical and not directly comparable because their test design differs.

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Negative | 0.7303 | 0.6436 | 0.6842 | 101 |
| Positive | 0.8085 | 0.8636 | 0.8352 | 176 |

| Actual / predicted | Negative | Positive |
|---|---:|---:|
| Negative | 65 | 36 |
| Positive | 24 | 152 |

## Diagnostic outcomes and limitations

These sentences were examined only after validation-based selection and the fresh test evaluation. They are known development diagnostics, not an independent human benchmark. No sentence was inserted into training and no sentiment keyword override was introduced.

| Input | BoW | TF-IDF |
|---|---|---|
| the extensions are so ugly | Negative | Negative |
| the extensions are soooooooo uglyyy | Negative | Negative |
| sooooo goooood | Positive | Positive |
| not useful | Negative | Negative |
| ugly (alone) | Positive — still incorrect for the intended sense | Positive — still incorrect for the intended sense |
| I expected better performance from this password manager. | Positive — still incorrect | Positive — still incorrect |

Word normalization improves spelling coverage; it does not provide semantic understanding. Rating-derived labels can conflict with appearance criticism inside otherwise positive reviews. Single-word criticism, indirect dissatisfaction, negated criticism, sarcasm and mixed sentiment still need independently annotated real reviews. No guarantee is made for all synonyms or spelling variants. TF-IDF/Naive Bayes scores can be extreme and are not calibrated confidence. A disagreement is explicitly flagged rather than silently forcing model agreement.

## Verification

Live collection, V3 cleaning, all 288 validation candidates, a frozen-model fresh test and artifact export were executed. Automated checks cover old preprocessing compatibility, negation, preservation of legitimate double letters, stretched-word normalization, disjoint split/vocabulary boundaries, both selectable models, Light/Dark mode, the intro shown once per session, positive/negative inputs and empty input. Contrast checks require text and secondary text to meet 4.5:1 against each main surface in both appearances.

Notebook schema and Python cells are validated; the entire notebook was not executed through Jupyter in this session. Its shared current training module was executed in the measured integration run. Cloud deployment and the Docker build were not performed. The original course PDF and notebooks were not retrievable; syllabus-source verification remains unfinished.

## Reproducibility

Python 3.9.6; scikit-learn 1.6.1, nltk 3.9.2, numpy 2.0.2, pandas 2.3.3, joblib 1.5.3, scipy 1.13.1.

Model SHA-256: `ebdf7813150f87ebddd6314a5c8494e79ebd511ef93a22133a5c0e3aceb74203`

Raw source reviews, held-out review text and split IDs/hashes stay private in the working directory. Deliverable archives exclude them. Model vocabularies and term summaries can still contain review fragments and should be reviewed before publication. History files preserve earlier results with their original test designs.

## Final visual verification

The reference-inspired welcome was inspected in the browser. Its initial accessibility tree contained only the welcome content and skip control, with no sidebar. The brand composition was measured at the viewport center. The subsequent main interface, dark mode, repeated-letter negative classification, comparison table and processed text were also inspected. The same original SVG is shared by welcome, sidebar, header and favicon. Table headers, data cells, score tracks, captions and processed text use the selected palette; no native white grid headers remain.

The final automated suite passed all five checks. A subsequent compact-browser attempt timed out at the browser connection; the temporary viewport override was reset. Final mobile visual QA is therefore not claimed. Desktop welcome, layout, dark result/comparison panels and processed text were inspected successfully.

## Subsequent human-label pilot

The author labeled 60 real reviews: 40 training audits and 20 validation reviews. Five binary rating labels were corrected in experimental fits and seven uncertain cases excluded. The existing BoW default was not beaten, so serving artifacts, preprocessing and the UI remain unchanged. Human validation has only 17 binary examples (four negative); no independent human-test result is claimed. See HUMAN_LABEL_PILOT.md for the full method and comparison.

## Final audit and presentation polish

See FINAL_REVIEW.md for the full requirements audit and remaining gaps. Presentation-only changes improve extension names, table formatting and score/test labeling. All 11 checks passed. Serving artifacts and preprocessing are unchanged. The password-loss mixed-opinion example remains a recorded failure; no new test accuracy or model improvement is claimed.

## HTML collection extension

A robots-aware bounded HTML crawler was implemented and tested separately from the API collector. A live attempt on the uBlock Origin review page was stopped by Mozilla’s Client Challenge; it produced no HTML-derived reviews or training changes. See HTML_COLLECTION.md. The serving UI/model remain unchanged.

## Live deployment update

The app is now live at https://privylens.streamlit.app/ on Streamlit Community Cloud, using main/app.py and Python 3.12. Cloud smoke checks passed for core predictions, model selection and evaluation display. UI source and serving artifacts are unchanged. Earlier statements that cloud deployment was not performed describe the historical state. See DEPLOYMENT.md for the current status.
