import re

import nltk


class TextPreprocessor:
    """Preprocesses raw text to normalized tokens for downstream NLP tasks."""

    def __init__(self) -> None:
        self._stop_words = self._load_stopwords()

    def _load_stopwords(self) -> set[str]:
        try:
            return set(nltk.corpus.stopwords.words("english"))
        except LookupError:
            nltk.download("stopwords", quiet=True)
            return set(nltk.corpus.stopwords.words("english"))

    def preprocess(self, text: str) -> list[str]:
        lowered = text.lower().strip()
        tokens = re.findall(r"[a-zA-Z']+", lowered)
        return [token for token in tokens if token and token not in self._stop_words]
