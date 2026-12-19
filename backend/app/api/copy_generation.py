from fastapi import APIRouter, HTTPException, status
from ..models.schemas import AdCopyRequest, AdCopyResponse, ErrorResponse
from ..services.gemini_service import gemini_service

router = APIRouter(prefix="/copy", tags=["Ad Copy Generation"])

@router.post(
    "/generate",
    response_model=AdCopyResponse,
    summary="Generate 10 multi-angle advertising copy variations",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}}
)
def generate_copy_endpoint(payload: AdCopyRequest):
    if not payload.product_name or not payload.product_name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "MISSING_PRODUCT_NAME", "message": "Product name is required for copy generation."}
        )

    try:
        response = gemini_service.generate_ad_copies(payload)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "COPY_GENERATION_FAILED", "message": f"Copy generation failed: {str(e)}"}
        )
