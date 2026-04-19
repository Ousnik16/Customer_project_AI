from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_product_intelligence_service
from app.models.schemas import ProductDetailResponse, ProductSummaryResponse
from app.services.aggregation import ProductIntelligenceService

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductSummaryResponse])
def list_products(
    service: ProductIntelligenceService = Depends(get_product_intelligence_service),
) -> list[ProductSummaryResponse]:
    return service.list_products()


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product(
    product_id: str,
    service: ProductIntelligenceService = Depends(get_product_intelligence_service),
) -> ProductDetailResponse:
    product = service.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
