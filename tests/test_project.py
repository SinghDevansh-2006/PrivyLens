"""Focused checks for compatibility, data leakage and the Streamlit prediction path."""
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import patch
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import nltk
nltk.data.path.insert(0, str(BASE / 'nltk_data'))
import joblib
import pandas as pd
from core import LEGACY, clean_text
from training import split_data, balance_training, run_experiments

class ProjectTests(unittest.TestCase):
    def test_negation_lemma_and_adjacency(self):
        self.assertEqual(clean_text("It isn't useful"), "it is not useful")
        self.assertIn('never', clean_text('I will never use these extensions'))
        self.assertEqual(clean_text('passwords reviews'), 'password review')
        self.assertEqual(clean_text('expected better performance'), 'expected better performance')
        self.assertEqual(clean_text('soooooooo uglyyy'), 'so ugly')
        self.assertEqual(clean_text('sooooo goooood'), 'so good')
        self.assertEqual(clean_text('pretty good'), 'pretty good')
        from core import PREVIOUS
        self.assertEqual(clean_text('sooooo uglyyy', PREVIOUS), 'sooooo uglyyy')

    def test_legacy_preprocessing_exact(self):
        import importlib.util
        # Frozen original text, so the compatibility check is independent of V2.
        import re
        from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
        def original(text):
            text = text.lower().replace('’', "'").replace("can't", 'can not').replace("won't", 'will not')
            text = re.sub(r"n't\b", ' not', text)
            text = re.sub(r'[^a-z\s]', ' ', text)
            return ' '.join(w for w in text.split() if w not in (set(ENGLISH_STOP_WORDS)-{'not','no','never'}))
        data = ["I expected better performance from this password manager.", "It isn't useful", "I won't use this again", "Never fails!", '']
        legacy = joblib.load(BASE/'legacy_artifacts/models.joblib')
        for text in data:
            self.assertEqual(clean_text(text, LEGACY), original(text))
            for item in legacy.values():
                old = item['vectorizer'].transform([original(text)])
                new = item['vectorizer'].transform([clean_text(text, LEGACY)])
                self.assertEqual((old != new).nnz, 0)
                self.assertEqual(item['model'].predict(old)[0], item['model'].predict(new)[0])

    def test_theme_readability(self):
        from appearance import PALETTES
        def luminance(color):
            rgb = [int(color[i:i+2],16)/255 for i in (1,3,5)]
            linear = [c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in rgb]
            return sum(c*w for c,w in zip(linear,[.2126,.7152,.0722]))
        for name,palette in PALETTES.items():
            for text in ['text','muted']:
                for surface in ['background','sidebar','surface','header']:
                    a,b = sorted([luminance(palette[text]),luminance(palette[surface])])
                    self.assertGreaterEqual((b+.05)/(a+.05),4.5,(name,text,surface))

    def test_training_boundaries(self):
        frame = pd.DataFrame([{'Review ID':i, 'clean_review':f'word{i} '+('good' if i%3 else 'bad'),
                               'sentiment':'Positive' if i%3 else 'Negative'} for i in range(120)])
        train, val, test = split_data(frame)
        self.assertEqual((len(train),len(val),len(test)), (72,24,24))
        self.assertEqual(len(balance_training(train).sentiment.value_counts().unique()), 1)
        # Validation-only terms must never enter any fitted vocabulary.
        train = train.copy(); val = val.copy()
        train['clean_review'] = train.sentiment.map({'Positive':'good helpful', 'Negative':'bad broken'})
        val['clean_review'] = val.sentiment.map({'Positive':'good validationonly', 'Negative':'bad validationonly'})
        results, name, selected = run_experiments(train, val)
        self.assertEqual(len(results), 24)
        self.assertNotIn('validationonly', selected['vectorizer'].vocabulary_)
        self.assertEqual(name, results.iloc[0]['candidate'])
        self.assertTrue(set(test['Review ID']).isdisjoint(train['Review ID']))

    def test_streamlit_prediction_and_empty_input(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file(str(BASE/'app.py'), default_timeout=30).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.radio(key='appearance').value, 'Light')
        self.assertTrue(at.session_state["intro_shown"])
        self.assertFalse(any('class="sentiment-weather"' in item.value for item in at.markdown))
        at.radio(key='appearance').set_value('Dark').run()
        self.assertFalse(at.exception)
        self.assertTrue(any('color-scheme:dark' in item.value for item in at.markdown))
        self.assertFalse(any('class="intro-backdrop"' in item.value for item in at.markdown))
        overview = next(item.value for item in at.markdown if 'review-table' in item.value and 'Best validation macro F1' in item.value)
        self.assertIn('Bag Of Words', overview)
        self.assertIn('TF-IDF', overview)
        self.assertFalse(any('class="sentiment-weather"' in item.value for item in at.markdown))
        at.text_area[0].input('This extension is useful and works perfectly.').run()
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state['prediction']['label'], 'Positive')
        overlay = [item.value for item in at.markdown if 'class="sentiment-weather"' in item.value]
        self.assertEqual(len(overlay), 1)
        self.assertEqual(overlay[0].count('<span '), 56)
        candidates = joblib.load(BASE/'artifacts/models.joblib')['models']
        tfidf = next(name for name in candidates if name.startswith('TF-IDF'))
        at.selectbox(key='model_choice').set_value(tfidf).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[2].label, 'Validation Accuracy')
        at.button[0].click().run()
        self.assertEqual(at.session_state['prediction']['choice'], tfidf)
        self.assertEqual(at.session_state['prediction']['label'], 'Positive')
        at.radio(key='appearance').set_value('Light').run()
        self.assertFalse(at.exception)
        at.text_area[0].input('This extension is broken and does not work.').run()
        at.button[0].click().run()
        self.assertEqual(at.session_state['prediction']['label'], 'Negative')
        self.assertEqual(at.session_state['prediction']['text'], 'This extension is broken and does not work.')
        at.radio(key='appearance').set_value('Dark').run()
        at.text_area[0].input('the extensions are soooooooo uglyyy').run()
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.session_state['prediction']['comparisons']), 2)
        self.assertEqual(at.session_state['prediction']['cleaned'], 'the extension are so ugly')
        self.assertEqual({r['Prediction'] for r in at.session_state['prediction']['comparisons']}, {'Negative'})
        if at.session_state['prediction']['disagree']:
            self.assertTrue(at.warning)
            self.assertFalse(any('class="sentiment-weather"' in item.value for item in at.markdown))
        self.assertTrue(any('class="processed-text"' in item.value for item in at.markdown))
        at.text_area[0].input('').run()
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertTrue(at.warning)
        self.assertNotIn('prediction', at.session_state.filtered_state)

if __name__ == '__main__':
    unittest.main()
