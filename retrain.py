"""Current course-core experiments and explicit preprocessing migration.

BoW / TF-IDF + MultinomialNB only. Fit vocabulary, counts and priors on training;
select by validation macro F1; evaluate the selected model on test once.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import platform
import shutil
import joblib
import numpy as np
import pandas as pd
import sklearn
import nltk
import scipy
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from training import prepare, split_data, balance_training, evaluate, language_model
from core import CURRENT


def compare(train, validation):
    rows, best_models, best_scores = [], {}, {}
    for sampling in ['original', 'balanced']:
        fit = train if sampling == 'original' else balance_training(train)
        for representation in ['BoW', 'TF-IDF']:
            for ngram in [(1,1), (1,2)]:
                for cap in [10000, 30000, None]:
                    for norm in (['counts'] if representation == 'BoW' else ['l2', 'none']):
                        if representation == 'BoW':
                            vectorizer = CountVectorizer(max_features=cap, ngram_range=ngram)
                        else:
                            vectorizer = TfidfVectorizer(max_features=cap, ngram_range=ngram, norm=None if norm == 'none' else norm)
                        matrix = vectorizer.fit_transform(fit.clean_review)
                        xv = vectorizer.transform(validation.clean_review)
                        for alpha in [.1, .5, 1., 2.]:
                            for learned_prior in [True, False]:
                                model = MultinomialNB(alpha=alpha, fit_prior=learned_prior).fit(matrix, fit.sentiment)
                                prediction = model.predict(xv)
                                score = float(f1_score(validation.sentiment, prediction, average='macro', zero_division=0))
                                name = f"{representation} / {'unigram' if ngram[1]==1 else 'unigram+bigram'} / {sampling} / alpha={alpha:g} / vocabulary={cap or 'all'} / norm={norm} / prior={'learned' if learned_prior else 'uniform'}"
                                rows.append(dict(candidate=name, representation=representation, ngram_max=ngram[1],
                                                 sampling=sampling, alpha=alpha, fit_count=len(fit), max_features=cap or 'all',
                                                 normalization=norm, class_prior='learned' if learned_prior else 'uniform',
                                                 validation_accuracy=float(accuracy_score(validation.sentiment,prediction)), validation_macro_f1=score))
                                if score > best_scores.get(representation, -1):
                                    best_scores[representation] = score
                                    best_models[representation] = (name, dict(vectorizer=vectorizer, model=model))
    ranking = pd.DataFrame(rows).sort_values('validation_macro_f1', ascending=False, kind='stable')
    winner = ranking.iloc[0]['candidate']
    pairs = list(best_models.values())
    pairs.sort(key=lambda item: item[0] != winner)
    return ranking, winner, dict(pairs)


def train_current(raw, english_words, output='artifacts', manifest=None, fresh_raw=None):
    output = Path(output); output.mkdir(exist_ok=True, parents=True)
    df = prepare(raw, english_words)
    if len(df) < 5000 or df.sentiment.value_counts().min() < 100:
        raise ValueError('Need at least 5,000 retained unique reviews and 100 per class.')
    if manifest is None:
        dataset = df
        if len(dataset) > 10000:
            dataset, _ = train_test_split(dataset, train_size=10000, stratify=dataset.sentiment, random_state=42)
        train, validation, test = split_data(dataset)
        design = '60/20/20 stratified split, seed 42, exact normalized text and IDs disjoint.'
        retired = 0
    else:
        if fresh_raw is None:
            raise ValueError('A migration after inspecting prior tests needs fresh holdout data.')
        audit = pd.read_csv(manifest, dtype={'review_id':str}) if isinstance(manifest,(str,Path)) else manifest
        train = df[df['Review ID'].astype(str).isin(audit.loc[audit.split.eq('train'),'review_id'])].copy()
        validation = df[df['Review ID'].astype(str).isin(audit.loc[audit.split.eq('validation'),'review_id'])].copy()
        test = None  # Clean and evaluate fresh holdout only after validation selection below.
        design = 'Prior development split retained by review ID. All previously evaluated test reviews retired. Fresh unseen-extension holdout.'
        retired = 3270
    assert set(train.clean_review).isdisjoint(validation.clean_review)
    ranking, winner, models = compare(train, validation)
    print('Validation-selected:', winner, flush=True)
    if test is None:
        test = prepare(fresh_raw, english_words)
        # Exclude all original normalized texts/IDs, not just development rows.
        test = test[~test.clean_review.isin(df.clean_review) & ~test['Review ID'].isin(df['Review ID'])].copy()
    for part in [train, validation]:
        assert set(part.clean_review).isdisjoint(test.clean_review)
        assert set(part['Review ID']).isdisjoint(test['Review ID'])
    if test.empty or test.sentiment.nunique() != 2:
        raise ValueError('Fresh holdout must contain both classes after screening and duplicate removal.')
    metrics = evaluate(models[winner], test)  # Only this frozen validation winner receives test evaluation.
    if (output/'summary.json').exists():
        history = output.parent/'history';history.mkdir(exist_ok=True)
        if not (history/'pre_v3_summary.json').exists():
            shutil.copy2(output/'summary.json', history/'pre_v3_summary.json')
    retained = pd.concat([df,test]).drop_duplicates('Review ID')
    coverage = pd.crosstab(retained.Extension, retained.sentiment).reindex(columns=['Negative','Positive'],fill_value=0)
    coverage['Total'] = coverage.sum(axis=1)
    coverage['Positive share (%)'] = (100*coverage.Positive/coverage.Total).round(1)
    terms = {}
    for name,group in retained[retained.sentiment.eq('Negative')].groupby('Extension'):
        terms[name] = Counter(w for text in group.clean_review for w in text.split() if w not in ENGLISH_STOP_WORDS).most_common(15)
    bundle = dict(schema_version=2, preprocessing=CURRENT, selected=winner, models=models)
    joblib.dump(bundle,output/'models.joblib')
    dependencies={'scikit-learn':sklearn.__version__,'nltk':nltk.__version__,'numpy':np.__version__,'pandas':pd.__version__,'joblib':joblib.__version__,'scipy':scipy.__version__}
    study = pd.concat([train,validation,test])
    summary=dict(schema_version=2, preprocessing=CURRENT, selected=winner, selection='Highest validation macro F1, stable loop order breaks exact ties; train-only fitted models.',
                 raw_count=len(raw)+(len(fresh_raw) if fresh_raw is not None else 0), cleaned_count=len(retained), dataset_count=len(study),
                 train_count=len(train),validation_count=len(validation),test_count=len(test),retired_test_count=retired,
                 class_counts=study.sentiment.value_counts().to_dict(),
                 split_class_counts={name:part.sentiment.value_counts().to_dict() for name,part in [('train',train),('validation',validation),('test',test)]},
                 test_design=design,test_extensions=sorted(test.Extension.unique().tolist()),
                 validation_results=ranking.to_dict('records'),metrics={winner:metrics},coverage=coverage.reset_index().to_dict('records'),terms=terms,
                 language_model=language_model(train),sklearn_version=sklearn.__version__,dependencies=dependencies,python_version=platform.python_version(),
                 generated_utc=datetime.now(timezone.utc).isoformat(),models_sha256=hashlib.sha256((output/'models.joblib').read_bytes()).hexdigest(),
                 snapshot_sha256=hashlib.sha256(raw.to_csv(index=False).encode()).hexdigest(),
                 serving_note='Best BoW and TF-IDF validation candidates are selectable; final test applies only to overall winner.')
    (output/'summary.json').write_text(json.dumps(summary,indent=2))
    (output/'requirements.lock.txt').write_text('\n'.join(f'{key}=={value}' for key,value in dependencies.items())+'\n')
    ranking.to_csv(output/'validation_results.csv',index=False)
    audit=[]
    for name,part in [('train',train),('validation',validation),('test',test)]:
        audit.extend(dict(review_id=str(row['Review ID']),split=name,text_sha256=hashlib.sha256(row['clean_review'].encode()).hexdigest()) for row in part.to_dict('records'))
    pd.DataFrame(audit).to_csv(output/'split_manifest.local.csv',index=False)
    print('Final test:',metrics,flush=True)
    return summary,ranking
