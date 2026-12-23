"""Additional vocabulary comparison using the existing development splits and a fresh holdout.

Run after the initial experiment. Do not reuse either test set for further model tuning.
The original cap-excluded reviews have not entered training/selection in either phase.
"""
from pathlib import Path
import hashlib
import json
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from training import SEED, split_data, run_experiments, evaluate, balance_training, comparison_models
from core import CURRENT


def refinement_candidates(df):
    if len(df) <= 10000:
        raise ValueError("This follow-up needs reviews outside the original 10,000-review sample for a new test. Collect more live data first.")
    development, fresh_test = train_test_split(df, train_size=10000, stratify=df.sentiment, random_state=SEED)
    train, val, retired_test = split_data(development)
    tables, models = [], {}
    for cap in [10000, 30000, None]:
        table, winner, selected = run_experiments(train, val, alphas=(.1, .5, 1., 2.), max_features=cap)
        suffix = ' / vocabulary=' + str(cap or 'all')
        table['candidate'] = table['candidate'] + suffix
        table['max_features'] = cap if cap else 'all'
        tables.append(table)
        # Only each cap's validation winner can win the overall validation comparison.
        models[winner + suffix] = selected
    ranking = pd.concat(tables, ignore_index=True).sort_values('validation_macro_f1', ascending=False, kind='stable')
    winner = ranking.iloc[0]['candidate']
    assert set(fresh_test.clean_review).isdisjoint(development.clean_review)
    return ranking, winner, models[winner], train, val, fresh_test, retired_test


def export_refinement(output, ranking, winner, selected, fresh_metrics, train, val, fresh_test, retired_test):
    output = Path(output)
    summary = json.loads((output / 'summary.json').read_text())
    history = output.parent / 'history'
    history.mkdir(exist_ok=True)
    if not (history / 'initial_summary.json').exists():
        (history / 'initial_summary.json').write_text(json.dumps(summary, indent=2))
        (history / 'initial_validation.csv').write_bytes((output / 'validation_results.csv').read_bytes())
    bundle = {'schema_version': 2, 'preprocessing': CURRENT, 'selected': winner, 'models': comparison_models(ranking, train, winner, selected)}
    joblib.dump(bundle, output / 'models.joblib')
    summary.update(selected=winner, dataset_count=len(train)+len(val)+len(fresh_test),
                   train_count=len(train), validation_count=len(val), test_count=len(fresh_test),
                   retired_test_count=len(retired_test), validation_results=ranking.to_dict('records'),
                   metrics={winner:fresh_metrics}, models_sha256=hashlib.sha256((output/'models.joblib').read_bytes()).hexdigest(),
                   class_counts=pd.concat([train,val,fresh_test]).sentiment.value_counts().to_dict(),
                   split_class_counts={name:part.sentiment.value_counts().to_dict() for name,part in [('train',train),('validation',val),('test',fresh_test)]},
                   training_phase='Expanded vocabulary: 96 validation candidates; previous 2,000 test reviews retired; 1,270 cap-excluded reviews used as fresh test in the measured run.',
                   selection='Highest validation macro F1 across vocabulary caps 10000, 30000 and all, alphas 0.1/0.5/1/2; stable loop order resolves ties; no refit on validation.')
    from datetime import datetime, timezone
    summary['generated_utc']=datetime.now(timezone.utc).isoformat()
    (output/'summary.json').write_text(json.dumps(summary,indent=2))
    ranking.to_csv(output/'validation_results.csv',index=False)
    return summary


def refine_and_export(df, output='artifacts'):
    ranking,winner,selected,train,val,fresh_test,retired_test=refinement_candidates(df)
    # Freeze validation winner first, then evaluate the new holdout exactly once.
    metrics=evaluate(selected,fresh_test)
    return export_refinement(output,ranking,winner,selected,metrics,train,val,fresh_test,retired_test),ranking
