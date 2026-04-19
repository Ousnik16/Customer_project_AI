import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi


_TOKEN_PATTERN = re.compile(r"\b\w+\b")


class BM25Retriever:
    def __init__(self, dataset_path: Path) -> None:
        self.dataset_path = dataset_path
        self.documents: list[dict[str, str]] = []
        self._bm25: BM25Okapi | None = None

    @staticmethod
    def preprocess(text: str) -> list[str]:
        # Keep preprocessing simple and deterministic for beginner readability.
        return _TOKEN_PATTERN.findall(text.lower())

    def load(self) -> None:
        with self.dataset_path.open("r", encoding="utf-8") as f:
            loaded = json.load(f)

        self.documents = [
            {
                "title": str(doc.get("title", "Untitled")).strip(),
                "content": str(doc.get("content", "")).strip(),
            }
            for doc in loaded
            if isinstance(doc, dict) and doc.get("content")
        ]

        tokenized_docs = [
            self.preprocess(f"{doc['title']} {doc['content']}") for doc in self.documents
        ]
        self._bm25 = BM25Okapi(tokenized_docs)

    def retrieve(self, query: str, top_k: int = 3) -> tuple[list[dict[str, str]], list[float], float]:
        if self._bm25 is None:
            self.load()

        if not query.strip() or not self.documents or self._bm25 is None:
            return [], [], 0.0

        query_tokens = self.preprocess(query)
        scores = self._bm25.get_scores(query_tokens)

        if len(scores) == 0:
            return [], [], 0.0

        indexed_scores = list(enumerate(scores))
        indexed_scores.sort(key=lambda item: item[1], reverse=True)

        top_items = indexed_scores[:top_k]
        top_docs = [self.documents[idx] for idx, _ in top_items]
        top_scores = [float(score) for _, score in top_items]
        max_score = float(top_scores[0]) if top_scores else 0.0

        return top_docs, top_scores, max_score
