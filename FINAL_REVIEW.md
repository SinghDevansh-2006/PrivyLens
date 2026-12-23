# PrivyLens final review — 3 December 2026

## UI and copy

The current interface is cohesive and suitable for a mini-project demonstration. The yellow light appearance, cream-on-charcoal dark appearance, original fox-and-lens mark and restrained typography are consistent. Copy uses ordinary task labels rather than promotional slogans. “Field Notes” and the Mozilla Add-ons header badge are absent. “Review Sentiment” and the welcome subtitle capitalization follow the latest instructions.

This is a design judgment, not proof that a UI is “human-made” or perfect. The app was built with AI assistance; visual styling cannot establish authorship. No claim of human authorship is added to the product.

Final changes preserve the approved layout. Following the last clarification, names and short labels use Title Case; actions such as “Classify a review” and full sentences keep normal capitalization. User text and model tokens are not recased.

Presentation changes:

- Show readable extension names in charts, tables and the selector, with horizontal extension bars to avoid long vertical slugs.
- Format validation accuracy as percentages consistently; show whole review counts in the test report and omit redundant row indices in word tables.
- Show final test accuracy and macro F1 explicitly under Evaluation, separately from active-model validation scores.
- Label prediction percentages “Model scores, not measured certainty.” Explain mixed-opinion and indirect-complaint failures under About.
- Describe the actual single-extension test accurately, rather than use a generic warning about random splits.

The welcome renders before heavy model imports and sidebar construction; its fixed composition is centered on the viewport. It cannot replace Streamlit's own browser boot screen before Python delivers content. It is a short introduction, not a progress indicator or promise of instant cold starts. No animated background is present. Only post-classification emoji reactions move, and they respect reduced motion and the visitor's toggle. Models that disagree do not trigger reactions. The same logo is used throughout.

## Original and subsequent requests

The referenced original chat reader returned only the latest three turns with no older cursor. The supplied pasted context adds the initial project brief and proposed alternative ideas. This audit covers those available records and the requests supplied in the current chat; it cannot certify unavailable messages or attachments.

| Request | Status and evidence |
|---|---|
| Real web data, tabular collection, roughly 5–10k usable samples | Implemented: paginated live Mozilla Ratings API, checkpointed CSV collection, 8,275 reviews in the measured train/validation/test study. Source coverage is larger before the training cap. API collection is not HTML crawling; check with faculty if HTML crawling is mandatory. |
| Cleaning, EDA, preprocessing, charts, word clouds | Implemented in notebook/shared modules; descriptive charts and frequencies are not semantic explanations or automatically actionable recommendations. |
| Negation, lemmatization, unigram/bigram representations | Implemented, retrained under a versioned cleaner; stopwords retained for phrase adjacency, dictionary-checked repeated-letter normalization added. WordNet noun lemmatization can produce awkward forms and does not understand sentiment. |
| BoW and TF-IDF MultinomialNB comparison | Implemented: 288 training configurations; original versus balanced training only, training-only vocabulary, validation macro F1 selection. |
| Untouched final test and honest metrics | Frozen winner evaluated on a fresh ClearURLs holdout once: accuracy 78.34%, macro F1 0.7597. That test is now evaluated and must not guide later tuning without a new holdout. |
| Inspect original Samsung PDF/source notebooks; add optional classifier only if supported | Incomplete: original course attachments remain unavailable. Existing PrivyLens source notebook was inspected, but it does not substitute for verification of the originals. No optional classifier was added. |
| Artifact compatibility / migration | Implemented: version-aware cleaning, original models preserved, hash/version checks and explicit retraining instructions. |
| Natural-looking UI, light/dark yellow, consistent branding | Implemented; final desktop review found cohesive presentation. Aesthetic perfection is subjective. |
| Faster, plentiful full-viewport happy/sad faces after classification | Implemented: 56 faces, varied 2.8–4.2 second drift, no blocking interaction. |
| Remove animated background, confetti/rain, Field Notes and unnecessary copy | Implemented according to the later requests, which supersede earlier requests for a moving background and confetti. Essential source, evaluation and privacy information remains. |
| Centered welcome without sidebar, consistent logo | Implemented as the first app render; it cannot precede Streamlit's own frontend bootstrap. |
| Newly written reviews and difficult/synonymous language | Accepts new English text, but reliable semantic generalization is not established. Known errors remain; there are no keyword overrides. |
| Human-label follow-up without changing the approved layout | Completed pilot: 40 training audits and 20 validation labels, 24 retrained variants and two controls. Existing BoW was not beaten; candidates remain separate. No further annotation requested after the user tired. |
| Independent human-labeled final test | Pending. The 17 binary validation cases are small and selected; they are not a final test or evidence of broad improvement. |
| Mac launch, deployment alternatives, privacy requirements | Documented in README; public deployment has not been performed. |
| Initial BrandPulse/intent/summarization proposals | These were alternative project ideas. PrivyLens does not implement intent classification, summarization, ROUGE, aspect sentiment or business recommendations. Do not list them as delivered features. |

## Model limitations and final-project decision

The project is defensible as a classical binary sentiment mini-project with known limitations, subject to the faculty rubric. The model is not reliable enough to treat every review classification as correct. Negative recall on the final ClearURLs test is 64.36%, so false positive sentiment on complaints is a material limitation, not an isolated inconvenience.

The diagnostic review “The interface is beautiful and setup was easy. Unfortunately, it keeps losing my saved passwords, so I’m uninstalling it.” is negative in overall intent; both serving models predicted positive in the observed browser session. This is praise followed by a decisive complaint, not sarcasm. It is recorded as a development failure and not inserted into training or used to change the final-test metrics. High model scores on such errors are not calibrated certainty.

Single-word criticism, indirect dissatisfaction, sarcasm, changed opinions, mixed reviews and some spelling variants remain difficult. A limitation statement describes these weaknesses; it does not fix or justify incorrect predictions. Do not claim all synonyms of “ugly” are handled.

## Deployment decision

Retain Streamlit and use Streamlit Community Cloud first for this mini-project. This is a recommendation based on the existing Python app, small classical model and low-maintenance demonstration goal. It avoids rewriting an approved interface. Resource limits, startup delay and reliance on Streamlit's internal CSS selectors remain tradeoffs; keep the pinned version and recheck the appearance after upgrades.

- Community Cloud: deploy the existing app from GitHub with pinned dependencies, trusted artifact bundle and WordNet. Run a smoke check in the chosen cloud Python environment. Hosting is not yet validated.
- Hugging Face Spaces: use Docker for Streamlit, not the deprecated native Streamlit SDK. Current documentation says creation of Docker Spaces requires a paid plan. The included container still needs a build and artifact smoke check.
- Flask or FastAPI with a custom frontend: useful for precise control over every load state, reusable APIs or accounts. It requires an interface rewrite and additional deployment/maintenance work; it is not needed for the present coursework goal and will not improve model accuracy by itself.

Sources checked for this review: [Streamlit deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app), [Streamlit resource limits](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app), [Hugging Face Streamlit migration](https://huggingface.co/docs/hub/en/spaces-sdks-streamlit), [Spaces overview and eligibility](https://huggingface.co/docs/hub/en/spaces-overview), [FastAPI deployment concepts](https://fastapi.tiangolo.com/deployment/concepts/).

## Artifacts and privacy

Serving artifacts and preprocessing are unchanged by this review. Collection and training run separately from prediction. Typed reviews are sent to the app server and held in the visitor session; this app does not save them to disk or send them to an external AI service. Hosting-provider logging/retention must be reviewed before public launch. The deliverable excludes raw reviews, individual human annotations and split manifests. Publish only trusted artifacts and inspect learned vocabularies/term summaries for sensitive fragments; a SHA-256 match is an integrity check, not a guarantee that a pickle is safe.

## Verification

All 11 automated project checks passed after the presentation changes, including artifact compatibility, preprocessing, training boundaries, annotation safeguards, theme contrast and the Streamlit prediction/empty-input flow. Notebook schema and code cells are checked separately. No model was retrained during this review. The full notebook, Docker build and cloud deployment are not newly executed or claimed.

Desktop Light/Dark views, extension chart, evaluation and word probability tables were inspected in the browser. The welcome initial tree contained no sidebar. A 390px-wide layout was inspected with the sidebar collapsed; metrics stack vertically and navigation wraps. This is a compact-layout check, not an exhaustive cross-device accessibility audit. The temporary viewport was reset. The output folder, Downloads project and archive are synchronized and verified during packaging; the serving model hash remains ebdf7813150f87ebddd6314a5c8494e79ebd511ef93a22133a5c0e3aceb74203.

## Subsequent HTML crawler addition

Traditional HTML crawling is now implemented as an optional separate collection module and notebook stage. The live attempt was blocked by a Client Challenge; successful live HTML review extraction remains pending. Existing API collection is still the only source of the delivered model training data. See HTML_COLLECTION.md.

## Live deployment update

The app is now live at https://privylens.streamlit.app/ on Streamlit Community Cloud, using main/app.py and Python 3.12. Cloud smoke checks passed for core predictions, model selection and evaluation display. UI source and serving artifacts are unchanged. Earlier statements that cloud deployment was not performed describe the historical state. See DEPLOYMENT.md for the current status.
