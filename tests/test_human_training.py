"""Human-label and frozen-evaluation guards, using synthetic software fixtures."""
from pathlib import Path
import sys, tempfile, json, unittest
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import nltk
nltk.data.path.insert(0, str(BASE/'nltk_data'))
import pandas as pd
from human_training import corrected_training, read_annotations, evaluate_frozen, verify_ui, digest, UI_FILES

class HumanTrainingTests(unittest.TestCase):
    def test_correct_training_and_exclude_uncertain(self):
        source = pd.DataFrame({'Review ID':['a','b','c','d'], 'sentiment':['Positive','Negative','Positive','Negative']})
        human = pd.DataFrame({'review_id':['a','b','c'], 'label':['Negative','Mixed / neutral','Unclear']})
        result, audit = corrected_training(source, human)
        self.assertEqual(result['Review ID'].tolist(), ['a','d'])
        self.assertEqual(result.sentiment.tolist(), ['Negative','Negative'])
        self.assertEqual(audit['changed'], 1)
        self.assertEqual(audit['excluded_ambiguous'], 2)
        self.assertEqual(source.sentiment.tolist(), ['Positive','Negative','Positive','Negative'])

    def test_foreign_training_id_rejected(self):
        source = pd.DataFrame({'Review ID':['a'], 'sentiment':['Positive']})
        with self.assertRaisesRegex(ValueError, 'training partition'):
            corrected_training(source, pd.DataFrame({'review_id':['outside'], 'label':['Negative']}))

    def test_pending_labels_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder,'batch_01.json').write_text(json.dumps([dict(item=1,review_id='a',text='not useful',split='validation',label=None)]))
            with self.assertRaisesRegex(ValueError,'Incomplete'):
                read_annotations(folder,'validation')

    def test_normalized_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            rows=[dict(item=i,review_id=str(i),text=text,split='validation',label='Positive') for i,text in enumerate(['Good reviews!','Good review'])]
            Path(folder,'batch_01.json').write_text(json.dumps(rows))
            with self.assertRaisesRegex(ValueError,'Duplicate normalized'):
                read_annotations(folder,'validation')

    def test_changed_candidate_rejected_before_test_read(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder,'models.joblib').write_bytes(b'changed')
            Path(folder,'candidate_freeze.json').write_text(json.dumps({'models_sha256':'wrong'}))
            with self.assertRaisesRegex(ValueError,'changed after validation freeze'):
                evaluate_frozen(folder,'missing-test-directory','missing-baseline-directory')

    def test_ui_fingerprint_enforced(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder)
            for name in UI_FILES:
                p=base/name; p.parent.mkdir(exist_ok=True,parents=True); p.write_text('unchanged')
            frozen=base/'frozen.json'
            frozen.write_text(json.dumps({name:digest(base/name) for name in UI_FILES}))
            verify_ui(base,frozen)
            (base/'app.py').write_text('changed')
            with self.assertRaisesRegex(ValueError,'approved UI changed'):
                verify_ui(base,frozen)

if __name__=='__main__':
    unittest.main()
