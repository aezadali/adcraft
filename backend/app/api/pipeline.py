from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List

from ..models.schemas import (
    ScrapedProduct,
    AdCopyVariation,
    BannerGenerateResponse,
    ErrorResponse
)
from ..services.scraper_service import scraper_service
from ..services.gemini_service import gemini_service
from ..services.banner_service import banner_service
from ..models.schemas import AdCopyRequest, BannerGenerateRequest

router = APIRouter(prefix="/pipeline", tags=["End-to-End Campaign Pipeline"])

class PipelineRunRequest(BaseModel):
    product_url: str
    template_id: Optional[str] = "product_focus"
    format: Optional[str] = "1080x1080"
    brand_tone: Optional[str] = "Confident & modern"
    call_to_action: Optional[str] = "Shop Now"
    selected_copy_index: Optional[int] = 0

class PipelineRunResponse(BaseModel):
    success: bool
    product: ScrapedProduct
    ad_copies: List[AdCopyVariation]
    selected_copy: AdCopyVariation
    banner: BannerGenerateResponse
    execution_summary: str

@router.post(
    "/run",
    response_model=PipelineRunResponse,
    summary="Execute full end-to-end pipeline: Scrape -> Copy -> Banner",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}}
)
def run_end_to_end_pipeline(payload: PipelineRunRequest):
    # Step 1: Scrape
    try:
        product = scraper_service.scrape_product(payload.product_url)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "SCRAPE_FAILED", "message": f"Step 1 (Scraping) failed: {str(e)}"}
        )

    # Step 2: Generate Ad Copies
    try:
        copy_res = gemini_service.generate_ad_copies(AdCopyRequest(
            product_name=product.product_name,
            product_description=product.product_description,
            product_features=product.product_features,
            brand=product.brand,
            price=product.price,
            target_audience=product.target_audience,
            brand_tone=payload.brand_tone,
            call_to_action=payload.call_to_action
        ))
        copies = copy_res.variations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "COPY_FAILED", "message": f"Step 2 (Copy Generation) failed: {str(e)}"}
        )

    # Step 3: Select Ad Copy
    idx = max(0, min(payload.selected_copy_index or 0, len(copies) - 1))
    selected_copy = copies[idx]

    # Step 4: Generate Banner
    try:
        primary_img = product.product_images[0] if product.product_images else ""
        banner_res = banner_service.generate_banner(BannerGenerateRequest(
            product_name=product.product_name,
            product_description=product.product_description,
            product_image=primary_img,
            product_features=product.product_features,
            headline=selected_copy.headline,
            body=selected_copy.body,
            cta=selected_copy.cta or payload.call_to_action or "Shop Now",
            price=product.price,
            brand=product.brand,
            template_id=payload.template_id or "product_focus",
            format=payload.format or "1080x1080"
        ))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "BANNER_FAILED", "message": f"Step 3 (Banner Generation) failed: {str(e)}"}
        )

    return PipelineRunResponse(
        success=True,
        product=product,
        ad_copies=copies,
        selected_copy=selected_copy,
        banner=banner_res,
        execution_summary=(
            f"End-to-end flow succeeded: Scraped '{product.product_name}' -> "
            f"Generated {len(copies)} copies -> Rendered banner '{banner_res.banner_id}' "
            f"using '{banner_res.template_id}' ({payload.format})"
        )
    )
