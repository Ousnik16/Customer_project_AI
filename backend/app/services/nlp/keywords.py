from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer


class KeywordExtractor:
    """Extracts top keywords from review corpora."""

    def extract(self, tokenized_reviews: list[list[str]], top_n: int = 8, method: str = "frequency") -> list[str]:
        if not tokenized_reviews:
            return []
        if method == "tfidf":
            return self._extract_tfidf(tokenized_reviews, top_n)
        return self._extract_frequency(tokenized_reviews, top_n)

    def _extract_frequency(self, tokenized_reviews: list[list[str]], top_n: int) -> list[str]:
        words = [token for tokens in tokenized_reviews for token in tokens]
        return [word for word, _ in Counter(words).most_common(top_n)]

    def _extract_tfidf(self, tokenized_reviews: list[list[str]], top_n: int) -> list[str]:
        corpus = [" ".join(tokens) for tokens in tokenized_reviews if tokens]
        if not corpus:
            return []
        vectorizer = TfidfVectorizer(max_features=max(top_n * 3, top_n))
        matrix = vectorizer.fit_transform(corpus)
        scores = matrix.sum(axis=0).A1
        vocabulary = vectorizer.get_feature_names_out()
        ranked = sorted(zip(vocabulary, scores), key=lambda item: item[1], reverse=True)
        return [word for word, _ in ranked[:top_n]]
