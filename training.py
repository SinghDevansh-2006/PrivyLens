"""Reproducible experiments: test data never enters fitting or model selection."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import platform
import joblib
import nltk
import numpy as np
import pandas as pd
import sklearn
import scipy
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from core import CURRENT, clean_text

LABELS = ["Negative", "Positive"]
SEED = 42


def prepare(raw, english_words):
    needed = {"Review ID", "Review Text", "Rating", "Extension"}
    if not needed.issubset(raw.columns):
        raise ValueError("Missing columns: " + str(needed - set(raw.columns)))
    df = raw.dropna(subset=["Review Text", "Rating"]).copy()
    df = df[df.Rating.isin([1, 2, 4, 5])].drop_duplicates("Review ID")
    df["sentiment"] = np.where(df.Rating >= 4, "Positive", "Negative")
    import re
    def likely_english(text):
        tokens = re.findall(r"[^\W\d_]+", str(text).lower())
        return bool(tokens) and sum(w in english_words for w in tokens) / len(tokens) >= .7
    df = df[df["Review Text"].map(likely_english)].copy()
    df["clean_review"] = df["Review Text"].map(clean_text)
    df = df[df.clean_review.str.strip().ne("")]
    # Global deduplication is a pre-split integrity step, never a learned transform.
    # Discard all labels of text with conflicting ratings, including normalised duplicates.
    consistent = df.groupby("clean_review").sentiment.transform("nunique").eq(1)
    return df[consistent].drop_duplicates("clean_review").reset_index(drop=True)


def split_data(dataset):
    train_val, test = train_test_split(dataset, test_size=.2, random_state=SEED,
                                     stratify=dataset.sentiment)
    train, val = train_test_split(train_val, test_size=.25, random_state=SEED,
                                 stratify=train_val.sentiment)
    for a, b in [(train, val), (train, test), (val, test)]:
        assert set(a.clean_review).isdisjoint(b.clean_review)
        assert set(a["Review ID"]).isdisjoint(b["Review ID"])
    return train, val, test


def balance_training(train):
    size = int(train.sentiment.value_counts().min())
    return pd.concat([g.sample(n=size, random_state=SEED)
                      for _, g in train.groupby("sentiment")]).sample(frac=1, random_state=SEED)


def run_experiments(train, val, alphas=(.5, 1., 2.), max_features=10000):
    rows, fitted = [], {}
    # Validation has the original class ratio. Each vocabulary sees its own training rows only.
    for sampling in ["original", "balanced"]:
        fit = train if sampling == "original" else balance_training(train)
        for representation, cls in [("BoW", CountVectorizer), ("TF-IDF", TfidfVectorizer)]:
            for ngram in [(1, 1), (1, 2)]:
                vectorizer = cls(max_features=max_features, ngram_range=ngram)
                x = vectorizer.fit_transform(fit.clean_review)
                xv = vectorizer.transform(val.clean_review)
                for alpha in alphas:
                    name = f"{representation} / {'unigram' if ngram == (1, 1) else 'unigram+bigram'} / {sampling} / alpha={alpha:g}"
                    model = MultinomialNB(alpha=alpha).fit(x, fit.sentiment)
                    pred = model.predict(xv)
                    rows.append({"candidate": name, "representation": representation,
                                 "ngram_max": ngram[1], "sampling": sampling, "alpha": alpha,
                                 "fit_count": len(fit), "validation_accuracy": accuracy_score(val.sentiment, pred),
                                 "validation_macro_f1": f1_score(val.sentiment, pred, average="macro", zero_division=0)})
                    fitted[name] = {"vectorizer": vectorizer, "model": model}
    # Stable, predefined tie-break: original loop order. Never inspect test scores here.
    results = pd.DataFrame(rows).sort_values("validation_macro_f1", ascending=False, kind="stable")
    winner = results.iloc[0]["candidate"]
    return results, winner, fitted[winner]


def comparison_models(ranking, train, winner, selected):
    """Fit each representation's validation-selected model on training only.

    Prediction alternatives do not receive additional final-test evaluations.
    The overall winner's existing fitted object is preserved.
    """
    from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
    from sklearn.naive_bayes import MultinomialNB
    models = {winner: selected}
    best = ranking.sort_values('validation_macro_f1', ascending=False, kind='stable').drop_duplicates('representation')
    for row in best.to_dict('records'):
        if row['candidate'] == winner:
            continue
        fit = train if row['sampling'] == 'original' else balance_training(train)
        cap = row.get('max_features', 10000)
        cap = None if str(cap) == 'all' else int(cap)
        cls = CountVectorizer if row['representation'] == 'BoW' else TfidfVectorizer
        vectorizer = cls(max_features=cap, ngram_range=(1, int(row['ngram_max'])))
        matrix = vectorizer.fit_transform(fit.clean_review)
        model = MultinomialNB(alpha=float(row['alpha'])).fit(matrix, fit.sentiment)
        models[row['candidate']] = {'vectorizer': vectorizer, 'model': model}
    return models


def evaluate(selected, test):
    prediction = selected["model"].predict(selected["vectorizer"].transform(test.clean_review))
    return {"accuracy": float(accuracy_score(test.sentiment, prediction)),
            "macro_f1": float(f1_score(test.sentiment, prediction, average="macro")),
            "report": classification_report(test.sentiment, prediction, labels=LABELS, output_dict=True, zero_division=0),
            "confusion": confusion_matrix(test.sentiment, prediction, labels=LABELS).tolist()}


def language_model(train):
    import re
    uni, bi, contexts = Counter(), Counter(), Counter()
    for text in train["Review Text"]:
        tokens = re.findall(r"[a-z]+", text.lower())
        uni.update(tokens)
        pairs = list(zip(tokens, tokens[1:]))
        bi.update(pairs)
        contexts.update(a for a, b in pairs)
    context = "works" if contexts["works"] else contexts.most_common(1)[0][0]
    next_words = sorted([(b, c, c / contexts[context]) for (a,b),c in bi.items() if a == context], key=lambda x:-x[2])[:10]
    return {"context": context, "next_words": next_words,
            "unigrams": [{"Word": w, "Count": c, "P(word)": c/sum(uni.values())} for w,c in uni.most_common(10)]}


def train_and_export(raw, df, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    if len(df) < 5000 or df.sentiment.value_counts().min() < 100:
        raise ValueError("Need at least 5,000 usable unique reviews and 100 per class. Expand live collection.")
    dataset = df
    if len(df) > 10000:
        dataset, _ = train_test_split(df, train_size=10000, stratify=df.sentiment, random_state=SEED)
    train, val, test = split_data(dataset)
    results, winner, selected = run_experiments(train, val)
    # Winner is frozen. Evaluate only this selected fitted model once; no refit on validation.
    test_metrics = evaluate(selected, test)
    coverage = pd.crosstab(df.Extension, df.sentiment).reindex(columns=LABELS, fill_value=0)
    coverage["Total"] = coverage.sum(axis=1)
    coverage["Positive share (%)"] = (100 * coverage.Positive / coverage.Total).round(1)
    terms = {name: Counter(" ".join(g.clean_review).split()).most_common(15)
             for name,g in df[df.sentiment.eq("Negative")].groupby("Extension")}
    deps = {"scikit-learn": sklearn.__version__, "nltk": nltk.__version__, "numpy": np.__version__,
            "pandas": pd.__version__, "joblib": joblib.__version__, "scipy": scipy.__version__}
    bundle = {"schema_version": 2, "preprocessing": CURRENT, "selected": winner,
              "models": comparison_models(results, train, winner, selected)}
    joblib.dump(bundle, output / "models.joblib")
    digest = hashlib.sha256((output / "models.joblib").read_bytes()).hexdigest()
    manifest = []
    for split, frame in [("train", train), ("validation", val), ("test", test)]:
        for row in frame.to_dict("records"):
            manifest.append({"review_id": str(row["Review ID"]), "split": split,
                             "text_sha256": hashlib.sha256(row["clean_review"].encode()).hexdigest()})
    # Local audit files, deliberately excluded from deployment ZIP.
    pd.DataFrame(manifest).to_csv(output / "split_manifest.local.csv", index=False)
    results.to_csv(output / "validation_results.csv", index=False)
    snapshot_hash = hashlib.sha256(raw.to_csv(index=False).encode()).hexdigest()
    summary = {"schema_version": 2, "preprocessing": CURRENT, "selected": winner,
               "selection": "Highest validation macro F1; stable candidate order breaks exact ties; selected model remains fitted on train only.",
               "raw_count": len(raw), "cleaned_count": len(df), "dataset_count": len(dataset),
               "train_count": len(train), "validation_count": len(val), "test_count": len(test),
               "class_counts": dataset.sentiment.value_counts().to_dict(),
               "split_class_counts": {name: part.sentiment.value_counts().to_dict() for name,part in [("train",train),("validation",val),("test",test)]},
               "validation_results": results.to_dict("records"), "metrics": {winner: test_metrics},
               "coverage": coverage.reset_index().to_dict("records"), "terms": terms,
               "language_model": language_model(train), "seed": SEED,
               "sklearn_version": sklearn.__version__, "dependencies": deps, "python_version": platform.python_version(),
               "models_sha256": digest, "snapshot_sha256": snapshot_hash,
               "generated_utc": datetime.now(timezone.utc).isoformat()}
    (output / "summary.json").write_text(json.dumps(summary, indent=2))
    (output / "requirements.lock.txt").write_text("\n".join(f"{k}=={v}" for k,v in deps.items()) + "\n")
    return summary, results
