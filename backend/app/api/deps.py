from functools import lru_cache
#####
from app.core.config import get_settings
from app.services.aggregation import ProductIntelligenceService
from app.services.data_loader import DataLoader
from app.services.nlp.keywords import KeywordExtractor
from app.services.nlp.preprocessing import TextPreprocessor
from app.services.nlp.sentiment import VaderSentimentAnalyzer


@lru_cache
def get_product_intelligence_service() -> ProductIntelligenceService:
    settings = get_settings()
    return ProductIntelligenceService(
        data_loader=DataLoader(
            settings.dataset_path,
            grouping_strategy=settings.product_grouping_strategy,
        ),
        preprocessor=TextPreprocessor(),
        sentiment_analyzer=VaderSentimentAnalyzer(
            positive_threshold=settings.sentiment_positive_threshold,
            negative_threshold=settings.sentiment_negative_threshold,
        ),
        keyword_extractor=KeywordExtractor(),
        keyword_count=settings.keyword_count,
        keyword_method=settings.keyword_method,
        overall_sentiment_threshold=settings.overall_sentiment_threshold,
    )
