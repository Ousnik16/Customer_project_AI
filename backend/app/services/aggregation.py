from collections import Counter

from app.core.constants import NEGATIVE, NEUTRAL, POSITIVE
from app.models.schemas import (
    ProductDetailResponse,
    ProductSummaryResponse,
    ReviewResponse,
    SentimentSummary,
    VariantSentimentResponse,
)
from app.services.data_loader import DataLoader
from app.services.nlp.keywords import KeywordExtractor
from app.services.nlp.preprocessing import TextPreprocessor
from app.services.nlp.sentiment import BaseSentimentAnalyzer


class ProductIntelligenceService:
    """Coordinates loading, NLP inference, and product-level review aggregation."""

    def __init__(
        self,
        data_loader: DataLoader,
        preprocessor: TextPreprocessor,
        sentiment_analyzer: BaseSentimentAnalyzer,
        keyword_extractor: KeywordExtractor,
        keyword_count: int = 8,
        keyword_method: str = "frequency",
        overall_sentiment_threshold: float = 0.5,
    ) -> None:
        self.data_loader = data_loader
        self.preprocessor = preprocessor
        self.sentiment_analyzer = sentiment_analyzer
        self.keyword_extractor = keyword_extractor
        self.keyword_count = keyword_count
        self.keyword_method = keyword_method
        self.overall_sentiment_threshold = overall_sentiment_threshold
        self._cache: dict[str, ProductDetailResponse] = {}

    def refresh(self) -> None:
        raw_products = self.data_loader.load()
        self._cache = {
            product_id: self._build_product_detail(product)
            for product_id, product in raw_products.items()
        }

    def list_products(self) -> list[ProductSummaryResponse]:
        if not self._cache:
            self.refresh()
        return [
            ProductSummaryResponse(
                product_id=product.product_id,
                name=product.name,
                description=product.description,
                total_reviews=product.total_reviews,
                sentiment_summary=product.sentiment_summary,
            )
            for product in self._cache.values()
        ]

    def get_product(self, product_id: str) -> ProductDetailResponse | None:
        if not self._cache:
            self.refresh()
        return self._cache.get(str(product_id))

    def _build_product_detail(self, product: dict) -> ProductDetailResponse:
        raw_reviews: list = product.get("reviews", [])
        parsed_reviews: list[ReviewResponse] = []
        tokenized_reviews: list[list[str]] = []
        sentiment_counts = Counter({POSITIVE: 0, NEGATIVE: 0, NEUTRAL: 0})
        variant_sentiments: dict[str, dict] = {}

        for review in raw_reviews:
            normalized_review = self._normalize_review_record(review)
            review_text = normalized_review["text"]
            source_product_id = normalized_review["source_product_id"]
            source_name = normalized_review["source_name"]

            tokens = self.preprocessor.preprocess(review_text)
            tokenized_reviews.append(tokens)
            sentiment, score = self.sentiment_analyzer.analyze(review_text)
            sentiment_counts[sentiment] += 1
            parsed_reviews.append(
                ReviewResponse(text=review_text, sentiment=sentiment, score=round(score, 4))
            )

            if source_product_id not in variant_sentiments:
                variant_sentiments[source_product_id] = {
                    "source_name": source_name,
                    "sentiments": Counter({POSITIVE: 0, NEGATIVE: 0, NEUTRAL: 0}),
                }
            variant_sentiments[source_product_id]["sentiments"][sentiment] += 1

        overall = self._determine_overall_from_counts(sentiment_counts)
        keywords = self.keyword_extractor.extract(
            tokenized_reviews=tokenized_reviews,
            top_n=self.keyword_count,
            method=self.keyword_method,
        )

        variant_breakdown = [
            VariantSentimentResponse(
                source_product_id=variant_id,
                source_name=payload["source_name"],
                review_count=sum(payload["sentiments"].values()),
                sentiment_summary=SentimentSummary(
                    positive=payload["sentiments"][POSITIVE],
                    negative=payload["sentiments"][NEGATIVE],
                    neutral=payload["sentiments"][NEUTRAL],
                    overall=self._determine_overall_from_counts(payload["sentiments"]),
                ),
            )
            for variant_id, payload in variant_sentiments.items()
        ]
        variant_breakdown.sort(key=lambda item: item.review_count, reverse=True)

        return ProductDetailResponse(
            product_id=str(product["product_id"]),
            name=product.get("name", ""),
            description=product.get("description", ""),
            total_reviews=len(raw_reviews),
            sentiment_summary=SentimentSummary(
                positive=sentiment_counts[POSITIVE],
                negative=sentiment_counts[NEGATIVE],
                neutral=sentiment_counts[NEUTRAL],
                overall=overall,
            ),
            top_keywords=keywords,
            reviews=parsed_reviews,
            variant_breakdown=variant_breakdown,
        )

    def _normalize_review_record(self, review: str | dict) -> dict[str, str]:
        if isinstance(review, dict):
            return {
                "text": str(review.get("text", "")).strip(),
                "source_product_id": str(review.get("source_product_id", "unknown")).strip() or "unknown",
                "source_name": str(review.get("source_name", "Unknown Variant")).strip()
                or "Unknown Variant",
            }
        text = str(review).strip()
        return {
            "text": text,
            "source_product_id": "unknown",
            "source_name": "Unknown Variant",
        }

    def _determine_overall_from_counts(self, sentiment_counts: Counter) -> str:
        total = sum(sentiment_counts.values())
        if total <= 0:
            return NEUTRAL

        positive_share = sentiment_counts[POSITIVE] / total
        epsilon = 1e-9

        if positive_share > self.overall_sentiment_threshold:
            return POSITIVE
        if abs(positive_share - self.overall_sentiment_threshold) <= epsilon:
            return NEUTRAL
        return NEGATIVE
