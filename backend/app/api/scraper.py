from fastapi import APIRouter, HTTPException, status
from ..models.schemas import ScrapeRequest, ScrapedProduct, ErrorResponse
from ..services.scraper_service import scraper_service
from ..services.security import validate_safe_external_url

router = APIRouter(prefix="/products", tags=["Product Scraping"])

@router.post(
    "/scrape",
    response_model=ScrapedProduct,
    summary="Scrape product details from URL",
    responses={400: {"model": ErrorResponse}, 502: {"model": ErrorResponse}}
)
@router.post(
    "/analyze",
    response_model=ScrapedProduct,
    summary="Analyze product URL (alias for frontend compatibility)",
    responses={400: {"model": ErrorResponse}}
)
def scrape_product_endpoint(payload: ScrapeRequest):
    try:
        safe_url = validate_safe_external_url(payload.product_url)
        product = scraper_service.scrape_product(safe_url)
        return product
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_URL", "message": str(ve)}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"code": "SCRAPE_FAILED", "message": f"Failed to retrieve product: {str(e)}"}
        )
