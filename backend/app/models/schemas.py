from pydantic import BaseModel, Field


class SentimentSummary(BaseModel):
    positive: int = 0
    negative: int = 0
    neutral: int = 0
    overall: str


class ReviewResponse(BaseModel):
    text: str
    sentiment: str
    score: float


class ProductSummaryResponse(BaseModel):
    product_id: str
    name: str
    description: str
    total_reviews: int
    sentiment_summary: SentimentSummary


class VariantSentimentResponse(BaseModel):
    source_product_id: str
    source_name: str
    review_count: int
    sentiment_summary: SentimentSummary


class ProductDetailResponse(ProductSummaryResponse):
    top_keywords: list[str] = Field(default_factory=list)
    reviews: list[ReviewResponse] = Field(default_factory=list)
    variant_breakdown: list[VariantSentimentResponse] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
