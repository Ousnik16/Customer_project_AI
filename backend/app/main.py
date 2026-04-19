import logging
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.api.deps import get_product_intelligence_service
from app.api.routes.health import router as health_router
from app.api.routes.products import router as products_router
from app.core.config import get_settings
from app.services.bm25 import BM25Retriever
from app.services.sarvam_client import SarvamAIClient
from app.services.prompt_builder import build_prompt

settings = get_settings()
logger = logging.getLogger(__name__)


class GenerateResponseRequest(BaseModel):
    query: str = Field(min_length=3, max_length=3000)
    mode: Literal["strict", "friendly"] = "strict"
    temperature: float | None = Field(default=None, ge=0.0, le=1.0)


class RetrievedDocument(BaseModel):
    title: str
    content: str


class GenerateResponseResponse(BaseModel):
    response: str
    documents: list[RetrievedDocument]


bm25_retriever = BM25Retriever(settings.policy_dataset_path)
sarvam_client = SarvamAIClient(
    api_key=settings.api_key,
    model=settings.model,
)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(products_router, prefix=settings.api_prefix)


@app.on_event("startup")
def warmup_cache() -> None:
    get_product_intelligence_service().refresh()
    bm25_retriever.load()


@app.post("/generate-response", response_model=GenerateResponseResponse)
async def generate_response(payload: GenerateResponseRequest) -> GenerateResponseResponse:
    docs, scores, max_score = bm25_retriever.retrieve(payload.query, top_k=3)

    safe_docs = [{"title": doc["title"], "content": doc["content"]} for doc in docs]
    logger.info(
        "Support query received",
        extra={
            "query": payload.query,
            "mode": payload.mode,
            "retrieved_docs": safe_docs,
            "scores": scores,
            "max_score": max_score,
        },
    )

    if max_score < settings.bm25_low_score_threshold:
        return GenerateResponseResponse(
            response="Please escalate this issue to a human support agent.",
            documents=[RetrievedDocument(**doc) for doc in safe_docs],
        )

    prompt, default_temperature, max_tokens = build_prompt(
        query=payload.query,
        mode=payload.mode,
        docs=safe_docs,
    )
    final_temperature = (
        payload.temperature if payload.temperature is not None else default_temperature
    )

    logger.info(
        "Support prompt constructed",
        extra={
            "prompt": prompt,
            "temperature": final_temperature,
            "max_tokens": max_tokens,
        },
    )

    try:
        generated_response = sarvam_client.generate(
            prompt=prompt,
            temperature=final_temperature,
            max_tokens=max_tokens,
        )
    except Exception as exc:  # pragma: no cover - network path
        logger.exception("Failed to generate response from Sarvam AI API")
        raise HTTPException(
            status_code=502,
            detail="Could not generate response from LLM provider.",
        ) from exc

    return GenerateResponseResponse(
        response=generated_response,
        documents=[RetrievedDocument(**doc) for doc in safe_docs],
    )
