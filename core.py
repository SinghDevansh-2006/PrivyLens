"""Versioned preprocessing. Never change legacy preprocessing for an old model."""
import re
from functools import lru_cache
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

LEGACY = "regex-stopwords-v1"
PREVIOUS = "wordnet-noun-v2"
CURRENT = "wordnet-repeat-v3"
SUPPORTED = {LEGACY, PREVIOUS, CURRENT}
stop_words = set(ENGLISH_STOP_WORDS) - {"not", "no", "never"}


def legacy_clean_text(text):
    text = text.lower().replace("’", "'").replace("can't", "can not").replace("won't", "will not")
    text = re.sub(r"n't\b", " not", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(word for word in text.split() if word not in stop_words)


@lru_cache(maxsize=1)
def lemmatizer():
    from nltk.stem import WordNetLemmatizer
    obj = WordNetLemmatizer()
    try:
        obj.lemmatize("reviews")
    except LookupError as exc:
        raise RuntimeError("WordNet is missing. Run: python -m nltk.downloader -d nltk_data wordnet") from exc
    return obj


def clean_text(text, version=CURRENT):
    if version == LEGACY:
        return legacy_clean_text(text)
    if version not in (PREVIOUS, CURRENT):
        raise ValueError("Unsupported preprocessing version: " + version)
    # Keep stopwords: removing them changes natural bigram adjacency and can lose context.
    text = str(text).lower().replace("’", "'")
    text = re.sub(r"\bcan't\b", "can not", text)
    text = re.sub(r"\bwon't\b", "will not", text)
    text = re.sub(r"\bshan't\b", "shall not", text)
    text = re.sub(r"n't\b", " not", text)
    text = re.sub(r"\b(can|could|would|should|will|do|does|did|is|are|was|were)not\b", r"\1 not", text)
    text = re.sub(r"\b(?:https?://|www\.)\S+|[\w.+-]+@[\w.-]+\.[a-z]{2,}", " ", text)
    tokens = re.findall(r"[a-z]+", text)
    # Default noun lemmatization, as demonstrated in the existing PrivyLens notebook.
    # No POS tagger, stemming chain, sentiment rules, or pretrained classifier.
    if version == CURRENT:
        tokens = [normalize_repeated_letters(token) for token in tokens]
    return " ".join(lemmatizer().lemmatize(token) for token in tokens)


@lru_cache(maxsize=30000)
def normalize_repeated_letters(token):
    """Correct elongated spellings only when a WordNet dictionary form exists.

    Known words (good, cool, pretty) are unchanged. Candidate spellings preserve
    valid doubles; no sentiment labels or hand-picked positive/negative lists.
    """
    matches = list(re.finditer(r"([a-z])\1+", token))
    if not matches or len(matches) > 6 or len(token) > 64:
        return token
    lemmatizer()  # Provides a clear resource-setup error before WordNet access.
    from nltk.corpus import wordnet
    if wordnet.synsets(token):
        return token
    from itertools import product
    for lengths in product((2, 1), repeat=len(matches)):
        pieces, end = [], 0
        for match, length in zip(matches, lengths):
            pieces.extend([token[end:match.start()], match.group(1) * length])
            end = match.end()
        candidate = "".join(pieces) + token[end:]
        if candidate != token and wordnet.synsets(candidate):
            return candidate
    return token
