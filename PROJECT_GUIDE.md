# PrivyLens

Sentiment analysis of real Mozilla browser extension reviews, using classical NLP and Multinomial Naive Bayes. This revision keeps live API collection, corpus exploration, word clouds, BoW/TF-IDF, statistical unigram/bigram language models, and a Streamlit interface.

## Launch on Windows / Lenovo

Follow WINDOWS_LAUNCH.md. Download the full latest project ZIP, create a new Windows environment with Python 3.12 and install requirements. No Colab or retraining is needed to present the shipped app. Do not copy a Mac virtual environment.

## Launch on a Mac

Extract the revised ZIP. In Finder, right-click its **PrivyLens** folder → Services → New Terminal at Folder. Use Python 3.9–3.12 with the pinned requirements. The included artifacts are tested with Python 3.9.6; using a different Python/dependency environment should be followed by the artifact smoke check below and, if incompatible, retraining.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address printed by Streamlit (normally http://localhost:8501). For later launches:

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

Stop with **Control+C**. Opening an `.ipynb` does not launch the app. If another copy is running, stop it and start from this folder. Refreshing an older app running from another directory will not switch its code.

The included `nltk_data/corpora/wordnet.zip` supports offline prediction. If absent:

```bash
python -m nltk.downloader -d nltk_data wordnet
```

The notebook additionally downloads the NLTK `words` corpus for English screening. To execute the notebook locally, install Jupyter in this environment (`python -m pip install notebook`) and open `PrivyLens.ipynb` from this folder, or upload the revised project ZIP into Colab using the notebook's first cell.

## Interface

The app first renders a standalone, viewport-centered welcome screen with the fox-and-lens mark, PrivyLens name, happy/sad emoji groups and Mozilla review source. No sidebar is constructed during that pass. It warms the trusted artifact cache, then builds the main UI. The same local SVG is reused in the welcome, sidebar, header and favicon. It appears once per session, has a skip control and stays static for reduced motion. The main page has a static background and yellow Light/Dark appearances. Emoji reactions occur only after classification, last a few seconds, and can be disabled. Disagreeing models do not trigger a reaction.

Select **Bag of Words** or **TF-IDF** in the sidebar. Each model uses its own validation-selected vectorizer/classifier. The top metrics are that active model's validation scores; the selected overall winner's independent test results are in Evaluation. Both predictions can be inspected together. About contains the concise privacy and model limitations.

## Current training

`PrivyLens.ipynb` calls the shared `retrain.py` pipeline; `core.py` is also used by the UI. `training.py` retains the common cleaning, split, balancing, language-model helpers and earlier baselines; `refine.py` preserves the historical V2 experiment.

- Collect real, written Mozilla reviews. 1–2 stars are negative, 4–5 positive; exclude 3 stars. Keep the original six extensions and API pagination/checkpoints. Errors stop collection rather than silently training on partial output.
- Use the original dictionary-based English screen. Normalize negation and repeated letters using regex and WordNet, then noun-lemmatize. Preserve stopwords for natural bigram adjacency. Globally remove exact normalized duplicates and conflicting labels before splitting.
- Compare original and undersampled balanced **training only**, with unchanged validation/test. Fit vocabulary only on the relevant training subset.
- Compare BoW and TF-IDF, unigrams and unigrams+bigrams, feature caps 10,000/30,000/all, alpha 0.1/0.5/1/2 and learned/uniform Naive Bayes priors. TF-IDF tests L2 and unnormalized scaling. There are 288 candidates, all using MultinomialNB.
- Choose by validation macro F1, freeze the fitted training model, and evaluate the winner once on test. Export the best BoW and TF-IDF fits for prediction; report final-test metrics only for the overall winner.
- Statistical unigram/bigram probability tables use training reviews only, respecting review boundaries. Corpus frequencies, charts and WordCloud remain separate descriptive steps.

The measured V3 migration kept the earlier training/validation review IDs, retired every old test set, and collected ClearURLs as a new, unseen-extension holdout. It used 5,998 training / 2,000 validation / 277 test reviews. Validation macro F1: BoW 0.8623; TF-IDF 0.8587. BoW's fresh unseen-extension test accuracy is 78.34%, macro F1 0.7597. This test differs from earlier random-review tests; do not treat their scores as direct improvements or regressions. The notebook's default fresh run uses a new 60/20/20 split; the measured migration mode is described in `retrain.py` and the run report.

Both models now label the supplied stretched-word sentence as negative, but “ugly” alone and the previously discussed “expected better performance” sentence still fail. Do not claim complete synonym coverage or a human generalization study. More independently labeled real reviews are needed for those cases.

See `RUN_REPORT.md` and `artifacts/validation_results.csv` for measured evidence, support counts, failures and provenance. Synthetic fixtures are used only for software checks.

## Course-source verification: still required

The original PrivyLens notebook was inspected and already demonstrates WordNet lemmatization, MultinomialNB, BoW/TF-IDF, tokenization and regex processing. It cites `Chapter7_3.ipynb`, `Ch7_1.ipynb`, a fashion-review notebook and Samsung Chapter 7, but those original uploaded course files were unavailable through the referenced chat reader and were not found locally. The web conversation also requires sign-in. **Their algorithm scope and page/cell references have not been independently verified.**

Please supply those original files in this chat to complete that audit. No optional classifier has been added because its course support could not be established. MultinomialNB is not technically compulsory for text classification; the course/faculty requirements determine what is allowed. Do not describe Logistic Regression or SVM as course-supported without checking the originals. This source-access gap does not prevent the project code or training comparisons from running, but syllabus alignment remains provisional.

## Artifacts and migration

V1 artifacts from the existing project are preserved in `legacy_artifacts/`. Their original preprocessor is implemented independently in `legacy_clean_text`; the new cleaner is **never** applied to those fitted vectorizers. Their recorded test results remain historical results, clearly labeled. When current artifacts exist, the app uses the current V3 models by default. If no current artifact exists, it falls back to the original models with an explicit banner.

The current export contains `artifacts/models.joblib`, `summary.json`, `validation_results.csv`, and `requirements.lock.txt`. The bundle and summary agree on the schema, preprocessing ID and selected model; the app checks the recorded scikit-learn version and model SHA-256 before deserializing. A hash detects a mismatched pair, not malicious artifacts. **Load only artifacts you trained or otherwise trust**: joblib/pickle can execute code. The model and vectorizer must move together with their summary, dependency lock and WordNet resource.

There is no valid conversion of unigram weights into a newly lemmatized bigram classifier. Re-run the revised notebook to retrain, then extract its `PrivyLens_model_artifacts.zip` into this project. Back up the old artifacts first. Install the training dependency versions; scikit-learn does not support arbitrary cross-version loading. Keep a private collection snapshot and split manifest for reproducibility. Re-training after looking at test outcomes makes that test part of development; a later final claim requires a new holdout.

[Scikit-learn persistence guidance](https://scikit-learn.org/stable/model_persistence.html).

## Deployment alternatives

| Option | Why choose it | Work and tradeoff |
|---|---|---|
| Streamlit Community Cloud | Recommended for this course demo: host the existing app with minimal changes | Connect a repository, select `app.py`, choose a Python environment compatible with the model, and install pinned requirements. Include trusted artifacts and WordNet, omit raw data. Check current hosting limits before publishing. |
| Hugging Face Spaces | An ML portfolio with a reproducible container | Select the **Docker SDK** and Streamlit template. This project includes a Dockerfile listening on 8501; set `app_port: 8501` in the Space README metadata. Build and validate it before public release. Current Hugging Face documentation says creating a Docker Space requires a paid plan; check your account eligibility. The supplied container has not been built in this session. |
| Flask + HTML/CSS/JS | Full-page visual control with one Python web application | Reuse `core.py` and the fitted model behind a POST prediction route; build the HTML views and charts. Use a production WSGI server, HTTPS, request limits and deliberate logging settings. This is a rewrite of the interface, not a new ML algorithm. |
| FastAPI + custom frontend | A reusable prediction API and maximum UI freedom | Serve a validated POST endpoint using an ASGI server; load artifacts once on startup. Build/host the frontend separately or serve static assets from the backend. Configure HTTPS, origins, rate limits, monitoring and model versioning. More maintenance than this demo needs. |

Streamlit is the UI framework; Community Cloud and Spaces are hosting choices. A Flask/FastAPI frontend is worth considering when fine-grained layout, user accounts or API reuse becomes a requirement. It is not automatically a better academic demo.

[Streamlit deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app) · [Hugging Face Streamlit/Docker guidance](https://huggingface.co/docs/hub/main/spaces-sdks-streamlit) · [Docker Spaces](https://huggingface.co/docs/hub/main/spaces-sdks-docker) · [Flask production deployment](https://flask.palletsprojects.com/en/stable/deploying/) · [FastAPI deployment concepts](https://fastapi.tiangolo.com/deployment/concepts/)

For Hugging Face, merge this metadata into the top of the Space's README (the existing project README is ordinary documentation):

```yaml
---
title: PrivyLens
sdk: docker
app_port: 8501
---
```

No cloud deployment was performed. Choose compatible Python/library versions and smoke-test the artifact before publishing. The Dockerfile uses Python 3.11, while the measured local run used Python 3.9.6; that container environment still needs its own smoke check or a retrain.

## Privacy and publication

Keep collection/training offline from the serving process. The app imports no collector and never retrains when a visitor submits text. It makes no external AI API calls. Typed text is held in that visitor's Streamlit session, not written to disk by this app. On a hosted app it travels to the hosting server: do not describe it as browser-only or promise zero retention by the hosting provider. Configure provider logs and retention and give visitors a suitable privacy notice before collecting private feedback.

Review bodies may contain personal information despite email/URL redaction. Do not publish raw/cleaned/training CSVs, review IDs, split manifests, API responses, screenshots of identifiable reviews, secrets or browser profiles. Do not enable shared prediction caching keyed by user text. The ZIP export excludes review CSVs and local split IDs/hashes. Learned vocabulary and corpus term summaries can still reveal text fragments; inspect them and Mozilla's applicable reuse terms before public distribution. API availability and responses can change.

[Mozilla Ratings API](https://mozilla.github.io/addons-server/topics/api/ratings.html).

## Check the project

From the project folder:

```bash
python -m unittest discover -s tests -v
```

Checks cover exact legacy preprocessing/prediction compatibility, negation and noun lemmatization, disjoint splits and training-only balancing/vocabulary, and the Streamlit positive/empty-input flow. They do not represent a human generalization study. Read `RUN_REPORT.md` for completed UI checks and the measured model result.

## Human-label pilot

The author labeled 40 training-audit and 20 validation reviews. Five binary training labels were corrected and seven ambiguous cases excluded. Twenty-four retrained variants were compared with two controls. The existing BoW default was not beaten, so the live model and UI remain unchanged. Corrected candidates are staged under experimental/human_label_pilot; no fresh human-test score is claimed. Read HUMAN_LABEL_PILOT.md before interpreting its 17-review binary validation results.

## Final review

See FINAL_REVIEW.md for the requirements audit, final presentation adjustments, known limitations, and deployment decision. The approved layout, themes, logo and reaction behavior are retained. Serving weights and preprocessing are unchanged.

## HTML collection extension

The optional crawl_html.py module adds traditional HTML page/link crawling alongside the existing API collection. See HTML_COLLECTION.md for operation and measured status. The live HTML attempt stopped on a Client Challenge and extracted no review rows; do not describe it as successfully performed. The original API corpus, training and UI are unchanged. The current notebook includes the optional crawl step and complete-project export includes its source.

## Live deployment update

The app is now live at https://privylens.streamlit.app/ on Streamlit Community Cloud, using main/app.py and Python 3.12. Cloud smoke checks passed for core predictions, model selection and evaluation display. UI source and serving artifacts are unchanged. Earlier statements that cloud deployment was not performed describe the historical state. See DEPLOYMENT.md for the current status.
