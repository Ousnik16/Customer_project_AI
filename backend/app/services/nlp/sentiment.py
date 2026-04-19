from abc import ABC, abstractmethod

import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

from app.core.constants import NEGATIVE, NEUTRAL, POSITIVE


class BaseSentimentAnalyzer(ABC):
    """Abstraction layer to keep NLP model swappable (VADER, transformers, etc.)."""

    @abstractmethod
    def analyze(self, text: str) -> tuple[str, float]:
        """Returns (sentiment_label, score)."""


class VaderSentimentAnalyzer(BaseSentimentAnalyzer):
    def __init__(self, positive_threshold: float = 0.05, negative_threshold: float = -0.05) -> None:
        self.positive_threshold = positive_threshold
        self.negative_threshold = negative_threshold
        self._analyzer = self._build_analyzer()

    def _build_analyzer(self) -> SentimentIntensityAnalyzer:
        try:
            return SentimentIntensityAnalyzer()
        except LookupError:
            nltk.download("vader_lexicon", quiet=True)
            return SentimentIntensityAnalyzer()

    def analyze(self, text: str) -> tuple[str, float]:
        score = self._analyzer.polarity_scores(text).get("compound", 0.0)
        if score >= self.positive_threshold:
            return POSITIVE, score
        if score <= self.negative_threshold:
            return NEGATIVE, score
        return NEUTRAL, score
