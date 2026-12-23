"""Single-annotator label audit, validation-only selection and frozen-test evaluation.

UI files and preprocessing stay untouched. Human Mixed/neutral and Unclear labels
are excluded from the binary fit/score, with coverage reported. Rating labels
remain explicitly weak supervision for the rest of the original training rows.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import copy
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, recall_score
from sklearn.naive_bayes import MultinomialNB
from training import balance_training
from core import CURRENT, clean_text

BINARY = ['Negative','Positive']
LABELS = set(BINARY + ['Mixed / neutral','Unclear'])
UI_FILES = ['app.py','appearance.py','branding.py','assets/privylens-mark.svg','.streamlit/config.toml']


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_ui(base, frozen):
    expected = json.loads(Path(frozen).read_text())
    actual = {name:digest(Path(base)/name) for name in UI_FILES}
    if actual != expected:
        raise ValueError('The approved UI changed during backend work.')
    return actual


def read_annotations(folder, split):
    records=[]
    for path in sorted(Path(folder).glob('batch_*.json')):
        for row in json.loads(path.read_text()):
            if row['split'] != split:
                continue
            if row.get('needs_confirmation') or row.get('label') not in LABELS:
                raise ValueError(f"Incomplete annotation: {row.get('item')}")
            records.append(row)
    if not records:
        raise ValueError('No human annotations for '+split)
    frame=pd.DataFrame(records)
    if frame.review_id.duplicated().any():
        raise ValueError('Duplicate review ID in annotation split.')
    frame['review_id']=frame.review_id.astype(str)
    frame['clean_review']=frame.text.map(lambda text:clean_text(text,CURRENT))
    if frame.clean_review.duplicated().any():
        raise ValueError('Duplicate normalized text in annotation split.')
    return frame


def label_counts(frame):
    return {name:int(frame.label.eq(name).sum()) for name in ['Negative','Positive','Mixed / neutral','Unclear']}


def binary_subset(frame, name, minimum_per_class=3):
    result=frame[frame.label.isin(BINARY)].copy()
    counts=result.label.value_counts()
    if min(counts.get(label,0) for label in BINARY) < minimum_per_class:
        raise ValueError(f'{name} needs at least {minimum_per_class} binary labels per class; request another blind batch.')
    return result


def corrected_training(train, human):
    train=train.copy()
    train['Review ID']=train['Review ID'].astype(str)
    if not set(human.review_id).issubset(set(train['Review ID'])):
        raise ValueError('Human training IDs do not belong to the frozen training partition.')
    lookup=human.set_index('review_id').label.to_dict()
    counts=Counter()
    for rid,label in lookup.items():
        original=train.loc[train['Review ID'].eq(rid),'sentiment'].iloc[0]
        counts['audited']+=1
        if label in BINARY:
            counts['binary']+=1
            counts['changed']+=int(label!=original)
        else:
            counts['excluded_ambiguous']+=1
    ambiguous={rid for rid,label in lookup.items() if label not in BINARY}
    train=train[~train['Review ID'].isin(ambiguous)].copy()
    train['is_human']=train['Review ID'].isin(lookup)
    train['sentiment']=[lookup.get(rid,label) for rid,label in zip(train['Review ID'],train.sentiment)]
    return train,dict(counts)


def predictions(item, frame):
    matrix=item['vectorizer'].transform(frame.clean_review)
    return item['model'].predict(matrix)


def metrics(truth, prediction):
    return dict(accuracy=float(accuracy_score(truth,prediction)),
                macro_f1=float(f1_score(truth,prediction,labels=BINARY,average='macro',zero_division=0)),
                negative_recall=float(recall_score(truth,prediction,pos_label='Negative',zero_division=0)),
                report=classification_report(truth,prediction,labels=BINARY,output_dict=True,zero_division=0),
                confusion=confusion_matrix(truth,prediction,labels=BINARY).tolist())


def prepare_candidate(source_frame, split_manifest, annotation_dir, baseline_dir, candidate_dir):
    """No test annotations are read here. Freeze artifacts before test questions."""
    target=Path(candidate_dir);target.mkdir(parents=True,exist_ok=True)
    source=source_frame.copy();source['Review ID']=source['Review ID'].astype(str)
    source['clean_review']=source['Review Text'].map(lambda text:clean_text(text,CURRENT))
    audit=pd.read_csv(split_manifest,dtype={'review_id':str})
    train=source[source['Review ID'].isin(audit.loc[audit.split.eq('train'),'review_id'])].copy()
    validation_ids=set(audit.loc[audit.split.eq('validation'),'review_id'])
    human=read_annotations(annotation_dir,'training')
    validation_all=read_annotations(annotation_dir,'validation')
    if not set(validation_all.review_id).issubset(validation_ids):
        raise ValueError('Human validation IDs do not match the frozen validation partition.')
    validation=binary_subset(validation_all,'Human validation')
    source_text=source.set_index('Review ID').clean_review.to_dict()
    for annotated in [human,validation_all]:
        if any(source_text.get(row.review_id)!=row.clean_review for row in annotated.itertuples()):
            raise ValueError('Annotation text does not match its source review ID.')
    corrected,changes=corrected_training(train,human)
    if set(corrected.clean_review)&set(validation_all.clean_review):
        raise ValueError('Normalized text overlap between training and human validation.')
    baseline_summary=json.loads((Path(baseline_dir)/'summary.json').read_text())
    baseline=joblib.load(Path(baseline_dir)/'models.joblib')
    rows=[];fits={}
    # Baseline controls are frozen fitted models, not refitted on human validation.
    for old_name,item in baseline['models'].items():
        setting=next(row for row in baseline_summary['validation_results'] if row['candidate']==old_name)
        row=copy.deepcopy(setting)
        name=old_name+' / human=0-control'
        score=metrics(validation.label,predictions(item,validation))
        row.update(candidate=name,human_weight=0.,human_corrected=False,
                   validation_accuracy=score['accuracy'],validation_macro_f1=score['macro_f1'],negative_recall=score['negative_recall'])
        rows.append(row);fits[name]=item
    # Pre-registered small grid: 2 representations x 2 ngrams x 2 sampling x 3 weights.
    for rep in ['BoW','TF-IDF']:
        fixed=next(row for row in baseline_summary['validation_results'] if row['representation']==rep)
        for ngram in [1,2]:
            for sampling in ['original','balanced']:
                fit=corrected if sampling=='original' else balance_training(corrected)
                cap=fixed['max_features'];cap=None if str(cap)=='all' else int(cap)
                if rep=='BoW':
                    vectorizer=CountVectorizer(max_features=cap,ngram_range=(1,ngram))
                else:
                    norm=fixed.get('normalization','l2')
                    vectorizer=TfidfVectorizer(max_features=cap,ngram_range=(1,ngram),norm=None if norm=='none' else norm)
                matrix=vectorizer.fit_transform(fit.clean_review)
                xv=vectorizer.transform(validation.clean_review)
                for weight in [1.,2.,4.]:
                    weights=np.where(fit.is_human,weight,1.)
                    model=MultinomialNB(alpha=float(fixed['alpha']),fit_prior=fixed.get('class_prior','learned')!='uniform')
                    model.fit(matrix,fit.sentiment,sample_weight=weights)
                    pred=model.predict(xv);score=metrics(validation.label,pred)
                    name=f"{rep} / {'unigram' if ngram==1 else 'unigram+bigram'} / {sampling} / human_weight={weight:g}"
                    row=dict(candidate=name,representation=rep,ngram_max=ngram,sampling=sampling,alpha=fixed['alpha'],
                             max_features=fixed['max_features'],normalization=fixed.get('normalization','counts'),
                             class_prior=fixed.get('class_prior','learned'),fit_count=len(fit),human_weight=weight,human_corrected=True,
                             validation_accuracy=score['accuracy'],validation_macro_f1=score['macro_f1'],negative_recall=score['negative_recall'])
                    rows.append(row);fits[name]=dict(vectorizer=vectorizer,model=model)
    ranking=pd.DataFrame(rows).sort_values(['validation_macro_f1','negative_recall','human_weight'],ascending=[False,False,True],kind='stable')
    winner=ranking.iloc[0].candidate
    chosen=ranking.drop_duplicates('representation')
    names=chosen.candidate.tolist();names.sort(key=lambda name:name!=winner)
    bundle=dict(schema_version=2,preprocessing=CURRENT,selected=winner,models={name:fits[name] for name in names})
    joblib.dump(bundle,target/'models.joblib')
    ranking.to_csv(target/'validation_results.csv',index=False)
    receipt=dict(frozen_utc=datetime.now(timezone.utc).isoformat(),models_sha256=digest(target/'models.joblib'),selected=winner,
                 preprocessing=CURRENT,selection='Human validation macro F1; ties: negative recall, then lower human weight, then stable order.',
                 training_changes=changes,training_annotation_counts=label_counts(human),validation_annotation_counts=label_counts(validation_all),
                 human_validation_binary_count=len(validation),train_count=len(corrected),candidate_count=len(ranking),
                 human_annotator='Project author; one annotator, training clarification recorded; no inter-rater agreement claimed.',
                 final_test_accessed=False,baseline_selected=baseline['selected'])
    (target/'candidate_freeze.json').write_text(json.dumps(receipt,indent=2))
    return receipt,ranking


def interval_summary(truth,prediction,seed=42):
    truth=np.asarray(truth);prediction=np.asarray(prediction);n=len(truth)
    p=float(np.mean(truth==prediction));z=1.959963984540054
    denom=1+z*z/n;center=(p+z*z/(2*n))/denom
    width=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/denom
    rng=np.random.default_rng(seed);scores=[]
    class_rows=[np.flatnonzero(truth==label) for label in BINARY]
    for _ in range(1000):
        draw=np.concatenate([rng.choice(idx,size=len(idx),replace=True) for idx in class_rows])
        scores.append(f1_score(truth[draw],prediction[draw],labels=BINARY,average='macro',zero_division=0))
    return dict(accuracy_wilson_95=[max(0.,center-width),min(1.,center+width)],
                macro_f1_stratified_bootstrap_95=np.quantile(scores,[.025,.975]).tolist(),
                note='Exploratory intervals on a small single-annotator sample; bootstrap conditions on observed class counts.')


def evaluate_frozen(candidate_dir,annotation_dir,baseline_dir,known_texts=()):
    target=Path(candidate_dir);freeze=json.loads((target/'candidate_freeze.json').read_text())
    if freeze['models_sha256']!=digest(target/'models.joblib'):
        raise ValueError('Candidate changed after validation freeze.')
    if (target/'human_test_report.json').exists():
        raise ValueError('This test has already been evaluated. Preserve it and collect another holdout before further tuning.')
    all_test=read_annotations(annotation_dir,'test');test=binary_subset(all_test,'Human test')
    if set(test.clean_review)&set(known_texts):raise ValueError('Human test contains previously used source text.')
    for split in ['training','validation']:
        other=read_annotations(annotation_dir,split)
        if set(all_test.review_id)&set(other.review_id) or set(all_test.clean_review)&set(other.clean_review):
            raise ValueError('Test/annotation split overlap.')
    current=joblib.load(target/'models.joblib');baseline=joblib.load(Path(baseline_dir)/'models.joblib')
    selected_pred=predictions(current['models'][current['selected']],test)
    baseline_pred=predictions(baseline['models'][baseline['selected']],test)
    chosen=metrics(test.label,selected_pred);control=metrics(test.label,baseline_pred)
    report=dict(evaluated_utc=datetime.now(timezone.utc).isoformat(),selected=current['selected'],
                selected_metrics=chosen,baseline_metrics=control,intervals=interval_summary(test.label,selected_pred),
                annotation_counts=label_counts(all_test),binary_count=len(test),total_count=len(all_test),
                binary_coverage=len(test)/len(all_test),source_extensions=sorted(all_test.get('extension',pd.Series(dtype=str)).dropna().unique().tolist()),
                caveat='One human annotator; ambiguous/unclear cases excluded and coverage disclosed. No reliable generalization or sarcasm guarantee.')
    (target/'human_test_report.json').write_text(json.dumps(report,indent=2))
    private=pd.DataFrame(dict(review_id=test.review_id,truth=test.label,selected=selected_pred,baseline=baseline_pred))
    private.to_csv(target/'test_predictions.local.csv',index=False)
    return report
