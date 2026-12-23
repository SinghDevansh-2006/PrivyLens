"""PrivyLens: versioned trained models and a compact Streamlit interface."""
from pathlib import Path
import streamlit as st
from branding import LOGO_SVG, SIDEBAR_HTML
from appearance import PALETTES, theme_css, HEADER_HTML, INTRO_HTML

BASE = Path(__file__).resolve().parent
st.set_page_config(page_title="PrivyLens", page_icon=LOGO_SVG, layout="wide")
show_intro = not st.session_state.get("intro_shown", False)
if show_intro:
    startup_mode = st.session_state.get("appearance", "Light")
    if startup_mode not in PALETTES:
        startup_mode = "Light"
    st.markdown(theme_css(PALETTES[startup_mode], startup_mode), unsafe_allow_html=True)
    st.markdown(INTRO_HTML, unsafe_allow_html=True)
    st.markdown('<style>[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stHeader"]{display:none!important}</style>', unsafe_allow_html=True)

# The branded welcome is emitted before sidebar construction and heavy imports.
import hashlib
import html
import json
import random
import altair as alt
import joblib
import nltk
import pandas as pd
import sklearn
from core import CURRENT, LEGACY, SUPPORTED, clean_text
nltk.data.path.insert(0, str(BASE / "nltk_data"))
st.markdown('''<style>
.sentiment-weather{position:fixed;inset:0;z-index:999;pointer-events:none;overflow:hidden}
.sentiment-weather span{position:absolute;top:-70px;left:var(--x);font-size:var(--size);opacity:0;animation:drift var(--duration) linear var(--delay) 1 both;user-select:none}
@keyframes drift{0%{opacity:0;transform:translate3d(0,-8vh,0) rotate(var(--tilt))}10%{opacity:.68}82%{opacity:.58}100%{opacity:0;transform:translate3d(var(--drift),115vh,0) rotate(var(--turn))}}
@media(prefers-reduced-motion:reduce){.sentiment-weather{display:none!important}*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>''', unsafe_allow_html=True)

@st.cache_data
def read_summary(path, modified):
    return json.loads(Path(path).read_text())

@st.cache_resource
def read_models(path, modified):
    return joblib.load(path)

artifact_dir = BASE / "artifacts"
if not (artifact_dir / "models.joblib").exists():
    artifact_dir = BASE / "legacy_artifacts"
summary_path, model_path = artifact_dir / "summary.json", artifact_dir / "models.joblib"
if show_intro:
    # This first pass contains no sidebar or workspace. Warm the trusted local
    # artifact cache, then start the normal interface in a fresh render pass.
    if summary_path.exists() and model_path.exists():
        try:
            startup_summary = read_summary(str(summary_path), summary_path.stat().st_mtime_ns)
            compatible = startup_summary.get("sklearn_version") == sklearn.__version__
            matching = not startup_summary.get("models_sha256") or hashlib.sha256(model_path.read_bytes()).hexdigest() == startup_summary["models_sha256"]
            if compatible and matching:
                read_models(str(model_path), model_path.stat().st_mtime_ns)
        except (ValueError, KeyError, OSError, EOFError):
            pass  # The normal pass presents the model setup/error state.
    st.session_state["intro_shown"] = True
    import time
    time.sleep(1.2)
    st.rerun()
with st.sidebar:
    st.markdown(SIDEBAR_HTML, unsafe_allow_html=True)

    appearance = st.radio("Appearance", ["Light", "Dark"], horizontal=True, key="appearance")
    motion = st.toggle("Emoji Reactions", value=True)

palette = PALETTES[appearance]
st.markdown(theme_css(palette, appearance), unsafe_allow_html=True)

def display_table(data, hide_index=False, **kwargs):
    # Semantic HTML avoids the native grid's light headers and narrow canvas sizing.
    table = data.to_html(index=not hide_index, border=0, classes="review-table",
                         escape=True, float_format=lambda value: f"{value:,.3f}")
    return st.markdown('<div class="table-scroll" tabindex="0">' + table + '</div>', unsafe_allow_html=True)

EXTENSION_NAMES = {
    "ublock-origin": "uBlock Origin", "adblock-plus": "Adblock Plus",
    "bitwarden-password-manager": "Bitwarden", "lastpass-password-manager": "LastPass",
    "adguard-adblocker": "AdGuard", "ghostery": "Ghostery", "clearurls": "ClearURLs",
}

def review_chart(data, horizontal=False):
    frame = data.rename_axis("Item").reset_index().melt(id_vars="Item", var_name="Series", value_name="Value")
    colors = [palette["positive"], palette["negative"]] if len(data.columns) == 2 else [palette["accent"]]
    chart = alt.Chart(frame).mark_bar(cornerRadiusEnd=2).encode(
        x=alt.X("Value:Q", title="Reviews" if len(data.columns) == 2 else "Occurrences", axis=alt.Axis(tickCount=5)) if horizontal else alt.X("Item:N", title=None),
        y=alt.Y("Item:N", title=None, sort="-x") if horizontal else alt.Y("Value:Q", title="Reviews"),
        color=alt.Color("Series:N", scale=alt.Scale(domain=list(data.columns), range=colors), legend=None if len(data.columns) == 1 else alt.Legend(title=None)),
        tooltip=["Item:N", "Series:N", "Value:Q"],
    ).properties(height=340, background=palette["background"]).configure_axis(
        labelFontSize=12, titleFontSize=13, labelColor=palette["muted"], titleColor=palette["muted"], gridColor=palette["border"], domainColor=palette["border"], tickColor=palette["border"]
    ).configure_legend(labelColor=palette["text"], labelFontSize=13).configure_view(strokeWidth=0)
    st.altair_chart(chart, use_container_width=True, theme=None)

if not summary_path.exists() or not model_path.exists():
    st.markdown(HEADER_HTML, unsafe_allow_html=True)
    st.info("The model isn’t set up yet. Run PrivyLens.ipynb, then put its exported files in artifacts/.")
    st.caption("Nothing is predicted or retrained until you run the notebook.")
    st.stop()

try:
    summary = read_summary(str(summary_path), summary_path.stat().st_mtime_ns)
    version = summary.get("schema_version", 1)
    if version not in (1, 2):
        raise ValueError("Unknown artifact format. Use the notebook supplied with this app.")
    if summary["sklearn_version"] != sklearn.__version__:
        raise ValueError(f"This artifact needs scikit-learn {summary['sklearn_version']}. Install that version or retrain in your current environment.")
    if version == 2:
        if summary["preprocessing"] not in SUPPORTED:
            raise ValueError("Preprocessing mismatch. Retrain with this project's notebook.")
        if hashlib.sha256(model_path.read_bytes()).hexdigest() != summary["models_sha256"]:
            raise ValueError("The model and summary do not belong together. Restore both files from one export.")
    # Local trusted artifacts only; no uploads or user-controlled deserialization.
    bundle = read_models(str(model_path), model_path.stat().st_mtime_ns)
    models = bundle["models"] if version == 2 else bundle
    preprocessing = summary["preprocessing"] if version == 2 else LEGACY
    if version == 2 and (bundle.get("preprocessing") != summary.get("preprocessing") or bundle.get("selected") != summary["selected"]):
        raise ValueError("Artifact metadata mismatch. Restore the complete export.")
except (ValueError, KeyError, OSError) as exc:
    st.error(str(exc))
    st.stop()

with st.sidebar:
    st.divider()
    if version == 2:
        choice = st.selectbox("Model", list(models),
                              format_func=lambda name: "Bag Of Words" if name.startswith("BoW") else "TF-IDF",
                              key="model_choice")

    else:
        choice = st.selectbox("Model", list(models))
    st.caption("Multinomial Naive Bayes")
    with st.expander("About"):
        st.markdown("[Mozilla review data](https://mozilla.github.io/addons-server/topics/api/ratings.html)")
        st.caption("Reviews are processed on the server and are not saved to disk.")
        st.caption("English reviews. Positive or negative sentiment. Praise followed by criticism, indirect complaints and sarcasm may be misclassified.")
    if version == 1:
        st.warning("Original model · no bigrams or lemmatization. Retrain in the revised notebook to use V2.")

def sentiment_weather(label):
    # CSS draws over the full app viewport, including its sidebar. No parent-frame scripting.
    # Negative reactions are gentle drifting faces; no flashing or shaking.
    rng = random.Random()
    faces = ["😊", "😄", "😍", "🙂", "🥳"] if label == "Positive" else ["😔", "😟", "😢", "😞", "😭"]
    pieces = []
    for i in range(56):
        pieces.append(f'<span style="--x:{rng.uniform(0, 97):.1f}%;--size:{rng.randint(18, 31)}px;--duration:{rng.uniform(2.8, 4.2):.1f}s;--delay:{rng.uniform(0, .9):.1f}s;--drift:{rng.randint(-110, 110)}px;--tilt:{rng.randint(-25, 25)}deg;--turn:{rng.randint(-65, 65)}deg">{faces[i % len(faces)]}</span>')
    st.session_state['weather_run'] = st.session_state.get('weather_run', 0) + 1
    st.markdown(f'<div class="sentiment-weather" data-run="{st.session_state["weather_run"]}" aria-hidden="true">' + ''.join(pieces) + '</div>', unsafe_allow_html=True)

# Result reactions last for a few seconds after submission, not on every rerun.
reaction = st.session_state.pop("reaction", "")
if reaction in ("Positive", "Negative") and motion:
    sentiment_weather(reaction)
st.markdown(HEADER_HTML, unsafe_allow_html=True)
tested_choice = choice if choice in summary["metrics"] else summary["selected"]
metrics = summary["metrics"][tested_choice]
model_name = "Bag Of Words" if choice.startswith(("BoW", "Bag of Words", "Bag Of Words")) else "TF-IDF"
if version == 2:
    active_validation = next(row for row in summary["validation_results"] if row["candidate"] == choice)
    score_labels = ["Validation Accuracy", "Validation Macro F1"]
    score_values = [f"{active_validation['validation_accuracy']:.1%}", f"{active_validation['validation_macro_f1']:.3f}"]
else:
    score_labels = ["Test Accuracy", "Test Macro F1"]
    score_values = [f"{metrics['accuracy']:.1%}", f"{metrics['macro_f1']:.3f}"]
cols = st.columns(4)
for col, label, value in zip(cols, ["Reviews In Study", "Extensions"] + score_labels,
                             [f"{summary['dataset_count']:,}", len(summary["coverage"])] + score_values):
    col.metric(label, value)
classify, insights, evaluation, language = st.tabs(["Classify", "Extensions", "Evaluation", "Word Probabilities"])
with classify:
    a, b = st.columns([1.2,1], gap="large")
    with a:
        st.subheader("Classify a review")
        text = st.text_area("Review Text", height=235, max_chars=10000, key="review_input", placeholder="Paste an English review…")
        if st.button("Classify review", type="primary", use_container_width=True):
            st.session_state.pop("prediction", None)
            try:
                cleaned = clean_text(text, preprocessing)
                vector = models[choice]["vectorizer"].transform([cleaned])
                if not cleaned or vector.nnz == 0:
                    st.warning("There aren’t enough recognised words. Try a more detailed English review.")
                else:
                    model = models[choice]["model"]
                    label = str(model.predict(vector)[0])
                    comparisons = []
                    for candidate, fitted in models.items():
                        candidate_vector = fitted["vectorizer"].transform([cleaned])
                        candidate_name = "Bag Of Words" if candidate.startswith(("BoW", "Bag of Words", "Bag Of Words")) else "TF-IDF"
                        if candidate_vector.nnz == 0:
                            comparisons.append({"Model": candidate_name, "Prediction": "No recognised features", "Positive score": "—", "Negative score": "—"})
                            continue
                        candidate_label = str(fitted["model"].predict(candidate_vector)[0])
                        candidate_probs = dict(zip(fitted["model"].classes_, fitted["model"].predict_proba(candidate_vector)[0]))
                        comparisons.append({"Model": candidate_name, "Prediction": candidate_label,
                                            "Positive score": f"{candidate_probs['Positive']:.1%}", "Negative score": f"{candidate_probs['Negative']:.1%}"})
                    disagree = len({row["Prediction"] for row in comparisons if row["Prediction"] in ("Positive", "Negative")}) > 1
                    st.session_state["prediction"] = {"text": text, "choice": choice, "label": label,
                        "probs": dict(zip(model.classes_, model.predict_proba(vector)[0])), "cleaned": cleaned,
                        "comparisons": comparisons, "disagree": disagree}
                    if not disagree:
                        st.session_state["reaction"] = label
                    st.rerun()
            except RuntimeError as exc:
                st.error(str(exc))

    with b:
        result = st.session_state.get("prediction")
        if result and result["text"] == text and result["choice"] == choice:
            label = result["label"]
            if result.get("disagree"):
                st.warning("Models disagree. Check both results below.")
            color = palette["positive"] if label == "Positive" else palette["negative"]
            copy = model_name
            face = "🙂" if label == "Positive" else "😔"
            st.markdown(f'<div class="result" role="status" style="border-color:{color}"><div class="result-topline"><span>Sentiment</span><span class="result-face" aria-hidden="true">{face}</span></div><h2 style="color:{color}">{html.escape(label)}</h2><p>{copy}</p></div>', unsafe_allow_html=True)

            for label in ["Positive", "Negative"]:
                p = float(result["probs"][label])
                bar_color = palette["positive"] if label == "Positive" else palette["negative"]
                st.markdown(f'<div class="score-row"><div class="score-label"><span>{label}</span><strong>{p:.1%}</strong></div><div class="score-track" role="progressbar" aria-label="{label} model score" aria-valuenow="{p*100:.1f}" aria-valuemin="0" aria-valuemax="100"><span style="width:{p*100:.2f}%;background:{bar_color}"></span></div></div>', unsafe_allow_html=True)

            st.caption("Model scores, not measured certainty.")

            if result.get("comparisons"):
                with st.expander("Compare both models", expanded=result.get("disagree", False)):
                    comparison_view = pd.DataFrame(result["comparisons"])
                    comparison_view["Score"] = comparison_view.apply(lambda row: row.get(row["Prediction"] + " score", "—"), axis=1)
                    display_table(comparison_view[["Model", "Prediction", "Score"]], hide_index=True, use_container_width=True)

            with st.expander("Words passed to the model"):
                st.markdown('<div class="processed-text">' + html.escape(result["cleaned"]) + '</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="empty-result"><h3>No result yet</h3><p>Enter a review and select Classify review.</p></div>', unsafe_allow_html=True)
with insights:
    st.subheader("Extension Reviews")
    with st.expander("Data Notes"):
        st.caption("All retained reviews, before the model sample cap. 1–2 stars: negative; 4–5: positive. Three-star reviews are excluded. English screening is heuristic and rating labels can be imperfect.")
    coverage = pd.DataFrame(summary["coverage"]).set_index("Extension")
    coverage = coverage.rename(index=EXTENSION_NAMES)
    coverage.index.name = "Extension"
    review_chart(coverage[["Positive", "Negative"]], horizontal=True)
    coverage["Positive share (%)"] = coverage["Positive share (%)"].map(lambda value: f"{value:.1f}")
    display_table(coverage, use_container_width=True)
    st.subheader("Words in negative reviews")
    if summary["terms"]:
        ext = st.selectbox("Extension", list(summary["terms"]), format_func=lambda name: EXTENSION_NAMES.get(name, name))
        terms = pd.DataFrame(summary["terms"][ext], columns=["Word", "Count"]).set_index("Word")
        review_chart(terms, horizontal=True)

with evaluation:
    st.subheader("Model Evaluation")
    if version == 2:
        scores = pd.DataFrame(summary["validation_results"])
        best_by_representation = scores.sort_values("validation_macro_f1", ascending=False, kind="stable").drop_duplicates("representation")
        overview = best_by_representation[["representation", "validation_macro_f1", "validation_accuracy"]].copy()
        overview.columns = ["Representation", "Best validation macro F1", "Validation Accuracy"]
        overview["Validation Accuracy"] = overview["Validation Accuracy"].map(lambda value: f"{value:.1%}")
        overview["Representation"] = overview["Representation"].replace({"BoW": "Bag Of Words"})
        st.write("**Best Validation Results**")
        display_table(overview, hide_index=True, use_container_width=True)

        comparison = scores.copy()
        comparison["validation_accuracy"] = comparison["validation_accuracy"].map(lambda value: f"{value:.1%}")
        comparison["Representation"] = comparison["representation"].replace({"BoW": "Bag Of Words"})
        comparison["Text Features"] = comparison["ngram_max"].map({1: "Single Words", 2: "Words + word pairs"})
        comparison["Training Sample"] = comparison["sampling"].str.capitalize()
        comparison = comparison.rename(columns={"alpha":"Smoothing (alpha)", "validation_macro_f1":"Validation Macro F1", "validation_accuracy":"Validation Accuracy", "max_features":"Vocabulary Limit"})
        shown = ["Representation", "Text Features", "Training Sample", "Smoothing (alpha)"]
        if "Vocabulary Limit" in comparison:
            comparison["Vocabulary Limit"] = comparison["Vocabulary Limit"].astype(str).replace({"all": "All Learned Words"})
            shown.append("Vocabulary Limit")
        for field, label in [("normalization", "TF-IDF Scaling"), ("class_prior", "Class Prior")]:
            if field in comparison:
                comparison = comparison.rename(columns={field: label})
                shown.append(label)
        shown += ["Validation Macro F1", "Validation Accuracy"]
        with st.expander("All Training Configurations"):
            display_table(comparison[shown], hide_index=True, use_container_width=True)
            st.download_button("Download comparison", scores.to_csv(index=False), "validation_comparison.csv", "text/csv")
        with st.expander("Training Details"):
            st.caption(f"{summary['train_count']:,} training / {summary['validation_count']:,} validation / {summary['test_count']:,} test. Balancing affects training only. Vocabulary fitted on training only. No refit on validation.")
            if summary.get("retired_test_count"):
                st.caption(f"{summary['retired_test_count']:,} earlier test reviews were retired before this revision.")
            if summary.get("test_design"):
                st.caption(summary["test_design"])
    else:
        st.info("These are the original 80/20 test results. They do not measure the revised training procedure. Run the revised notebook for validation-based model selection.")
        display_table(pd.DataFrame({name:{"accuracy":m["accuracy"], "macro_f1":m["macro_f1"]} for name,m in summary["metrics"].items()}).T)
    if version == 2:
        tested_name = "Bag Of Words" if tested_choice.startswith("BoW") else "TF-IDF"
        st.write(f"**Final test · {tested_name} (validation winner)**")
        if choice != tested_choice:
            st.caption(f"{model_name} is selected for prediction. The final-test results below belong to {tested_name}.")
    if version == 2:
        test_accuracy, test_f1 = st.columns(2)
        test_accuracy.metric("Test Accuracy", f"{metrics['accuracy']:.1%}")
        test_f1.metric("Test Macro F1", f"{metrics['macro_f1']:.3f}")
    st.write("**Test confusion matrix**")
    display_table(pd.DataFrame(metrics["confusion"], index=["Actual Negative", "Actual Positive"], columns=["Predicted Negative", "Predicted Positive"]), use_container_width=True)
    st.write("**Test precision, recall and F1**")
    class_report = pd.DataFrame({k:metrics["report"][k] for k in ["Negative", "Positive", "macro avg"]}).T
    class_report = class_report.rename(index={"macro avg": "Macro Average"}, columns={"precision": "Precision", "recall": "Recall", "f1-score": "F1", "support": "Reviews"})
    class_report["Reviews"] = class_report["Reviews"].astype(int)
    display_table(class_report, use_container_width=True)
    st.caption("Sentiment labels come from star ratings and can be wrong. This test covers one unseen extension; it does not establish performance across all extensions or future releases.")
with language:
    st.subheader("Which words follow?")
    st.caption("Frequency-based language models built from training reviews only. These are separate from sentiment classification.")
    lm = summary["language_model"]
    a,b = st.columns(2)
    with a:
        display_table(pd.DataFrame(lm["unigrams"]), hide_index=True, use_container_width=True)
    b.write(f"After “{lm['context']}”")
    with b:
        display_table(pd.DataFrame(lm["next_words"], columns=["Next Word", "Count", "P(next | context)"]), hide_index=True, use_container_width=True)
    st.caption("Unigram: count(word) / total tokens. Bigram: count(word, next) / count(word as a preceding token). Review boundaries are preserved.")


