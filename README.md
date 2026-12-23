# PrivyLens

**[Open the live app](https://privylens.streamlit.app/)** · [Download the project](https://github.com/SinghDevansh-2006/PrivyLens/releases/latest)

Classical NLP sentiment analysis for Mozilla Firefox privacy-extension reviews. PrivyLens collects live review data, compares Bag of Words and TF-IDF models, and presents predictions and evaluation in a Streamlit app.

The project addresses a practical question: how can extension developers inspect a large volume of feedback and compare positive and negative review patterns? It predicts overall sentiment and shows descriptive word frequencies; it does not assess an extension's security or generate verified product recommendations.

## What it includes

- Live Mozilla Ratings API collection with pagination, CSV output and complete-group checkpoints.
- An optional bounded HTML crawler that follows review-page links and respects robots.txt. The measured attempt encountered a Client Challenge; successful live HTML review extraction is still pending.
- Negation preservation, WordNet noun lemmatization and dictionary-checked repeated-letter normalization.
- 288 Multinomial Naive Bayes configurations comparing BoW/TF-IDF, unigrams/bigrams, original/balanced training, vocabulary size, smoothing and priors.
- Training-only vocabulary fitting and balancing, validation macro F1 selection, and final evaluation of the frozen winner.
- A custom yellow Light/Dark Streamlit interface with consistent local branding, selectable models, comparison tables and optional emoji reactions after classification. Reduced-motion preferences are respected.
- A Colab-compatible notebook and Windows/Mac launch instructions. Prediction uses included models; it does not retrain on submitted reviews.

## Measured results

| Representation | Validation accuracy | Validation macro F1 |
|---|---:|---:|
| Bag Of Words | 88.15% | 0.8623 |
| TF-IDF | 87.60% | 0.8587 |

The validation winner, **Bag Of Words**, achieved **78.34% test accuracy** and **0.7597 test macro F1** on 277 previously unseen ClearURLs reviews. Negative recall was **64.36%**. The measured study used 5,998 training, 2,000 validation and 277 test reviews. Labels were derived from ratings, not independently verified sentiment annotations.

Validation scores were used for selection and are not final test accuracy. The fresh extension holdout is a different distribution from development reviews. The notebook's default new training run collects current data and uses a fresh 60/20/20 split; its results can differ from these delivered migration results. See [the run report](RUN_REPORT.md).

## Run locally

Use **Python 3.12** with the pinned requirements. From this repository's folder:

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows Command Prompt
.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate
```

Then install and start:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address=127.0.0.1
```

Open `http://localhost:8501`. The included `artifacts/` and WordNet resource support prediction without downloading data or rerunning training. Internet is needed for the initial package installation and for optional collection. Always load only trusted joblib artifacts.

For a lab PC, follow [the Windows guide](WINDOWS_LAUNCH.md). For Mac setup, training, migration, Colab and privacy details, read [the project guide](PROJECT_GUIDE.md).

## Notebook and collection

Open [PrivyLens.ipynb](PrivyLens.ipynb) locally or in Colab. The notebook imports the shared project modules, so keep it with this project. In a fresh Colab runtime, upload a complete project ZIP containing the `PrivyLens/` folder as described in the project guide. The included-artifact check does not retrain.

The main API collector is `collect.py`. The optional HTML collection command is:

```bash
python crawl_html.py --addons ublock-origin --pages 2
```

HTML crawling stops on access challenges, unexpected pages or rate limits. It has no bypass or silent API fallback. [HTML collection status](HTML_COLLECTION.md).

## Known limitations

Reviews combining praise and serious criticism, indirect complaints, sarcasm, changed opinions and single-word criticism can be misclassified. Naive Bayes model scores are not calibrated certainty. Neither successful examples nor a disclaimer establish reliable understanding of complex language.

A 60-review author-label pilot did not beat the existing BoW default on its small validation set. Experimental candidates are retained separately and are not served. No fresh human-labeled final-test score is claimed. [Pilot report](HUMAN_LABEL_PILOT.md).

Exact syllabus support remains provisional because the original course PDF and source notebooks have not been independently verified. No optional classifier was added on an unsupported syllabus claim.

## Checks

```bash
python -m unittest discover -s tests -v
```

The local suite passed **17 checks**, covering preprocessing compatibility, split/vocabulary boundaries, UI flows, theme contrast, annotation safeguards and crawler behavior. Fixtures are synthetic software tests, not training data. GitHub Actions runs the suite on Windows and Linux; check the workflow status for the actual remote result.

## Deployment

**Live demo: https://privylens.streamlit.app/**

The app is deployed on Streamlit Community Cloud from this repository, branch `main`, entry point `app.py`, using Python 3.12 and the pinned dependencies. The existing UI, preprocessing and fitted artifacts are unchanged. Cloud smoke checks confirmed positive/negative prediction, the selectable TF-IDF model, Light/Dark controls and the separate final-test report. These are deployment checks, not a new model evaluation. Community Cloud may put an inactive app to sleep; a cold start can take longer.

The repository contains the code and notebook; the Streamlit address serves the interactive application. Updates to the connected branch can rebuild the live app.

Hugging Face Spaces is another option through Docker; the supplied Dockerfile has not been built in this session. Flask/FastAPI with a custom frontend provides more control but requires additional implementation and hosting.

[Streamlit deployment documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app).

## Data and privacy

The repository excludes raw review CSVs, individual human annotations, split manifests and secrets. Submitted review text is processed on the app server and held in the visitor session; this app does not write it to disk or send it to an external AI API. Review the hosting provider's logging and retention before public use.

Review content comes from Mozilla Add-ons and remains subject to applicable source terms. Learned vocabularies and aggregate term summaries may retain review fragments. WordNet is bundled with its license in `nltk_data/corpora/wordnet.zip`. Do not treat a model hash as proof that an arbitrary pickle is safe.

[Mozilla Ratings API](https://mozilla.github.io/addons-server/topics/api/ratings.html) · [Design notes](DESIGN_NOTES.md) · [Final audit](FINAL_REVIEW.md)
