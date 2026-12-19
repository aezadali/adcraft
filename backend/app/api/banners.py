import os
import io
from fastapi import APIRouter, HTTPException, status, Query
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Optional
from PIL import Image

from ..config import settings
from ..templates import template_registry
from ..models.schemas import (
    BannerGenerateRequest,
    BannerGenerateResponse,
    MultiBannerGenerateRequest,
    MultiBannerGenerateResponse,
    TemplateInfo,
    BannerDimensions,
    SUPPORTED_DIMENSIONS,
    ErrorResponse
)
from ..services.banner_service import banner_service
from ..services.project_service import project_service

router = APIRouter(prefix="/banners", tags=["Banner Generation Engine"])

@router.get(
    "/templates",
    response_model=List[TemplateInfo],
    summary="List and filter banner design templates"
)
def list_templates(
    category: Optional[str] = Query(None, description="Category filter (e.g. E-commerce, Fashion, Beauty, Electronics, Food, Lifestyle)"),
    platform: Optional[str] = Query(None, description="Platform filter (e.g. Instagram, Facebook, TikTok, Twitter/X)"),
    ratio: Optional[str] = Query(None, description="Ratio filter (e.g. 1:1, 9:16, 4:5, 1.91:1)"),
    q: Optional[str] = Query(None, description="Search query")
):
    return template_registry.list_all(category=category, platform=platform, ratio=ratio, query=q)

@router.get(
    "/formats",
    summary="List all supported social media banner formats and dimensions"
)
def list_formats():
    return [
        {
            "format": key,
            "width": val.width,
            "height": val.height,
            "aspect_ratio": val.aspect_ratio,
            "label": val.label
        }
        for key, val in SUPPORTED_DIMENSIONS.items()
    ]

@router.post(
    "/generate",
    response_model=BannerGenerateResponse,
    summary="Generate social media advertisement banner using selected template",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}}
)
def generate_banner(payload: BannerGenerateRequest):
    # Validation
    if not payload.headline or not payload.headline.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "MISSING_HEADLINE", "message": "Ad headline is required to generate banner."}
        )

    # Check template existence
    if not template_registry.get(payload.template_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "INVALID_TEMPLATE",
                "message": f"Template '{payload.template_id}' is not recognized. Available: {[t.id for t in template_registry.list_all()]}"
            }
        )

    # Check dimensions
    if payload.format and payload.format not in SUPPORTED_DIMENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "UNSUPPORTED_DIMENSIONS",
                "message": f"Dimension format '{payload.format}' is not supported. Supported: {list(SUPPORTED_DIMENSIONS.keys())}"
            }
        )

    try:
        response = banner_service.generate_banner(payload)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "BANNER_GENERATION_FAILED", "message": f"Failed to generate banner: {str(e)}"}
        )

@router.post(
    "/generate-multiple",
    response_model=MultiBannerGenerateResponse,
    summary="Generate multiple banner variations across templates and formats"
)
def generate_multiple_banners(payload: MultiBannerGenerateRequest):
    if not payload.ad_copies:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "NO_AD_COPIES", "message": "At least one ad copy variation is required."}
        )

    try:
        response = banner_service.generate_multiple_banners(payload)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "MULTI_GENERATION_FAILED", "message": f"Failed to generate banner variations: {str(e)}"}
        )

@router.get(
    "/download/{banner_id}",
    summary="Download generated banner image file directly and track statistics"
)
def download_banner(
    banner_id: str,
    project_id: Optional[str] = Query(None, description="Optional project ID to associate download with"),
    fmt: Optional[str] = Query("PNG", description="File format downloaded: PNG or JPG"),
    quality: Optional[int] = Query(92, ge=50, le=100, description="JPG quality (50-100)")
):
    filename = f"{banner_id}.png"
    filepath = settings.BANNERS_DIR / filename
    if not filepath.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Banner '{banner_id}' not found."}
        )

    normalized_fmt = (fmt or "PNG").upper().strip()
    if normalized_fmt == "JPEG":
        normalized_fmt = "JPG"

    # Track download event
    try:
        project_service.record_download(banner_id=banner_id, project_id=project_id, fmt=normalized_fmt)
    except Exception as e:
        print(f"[Download] Warning: Could not record download event: {e}")

    if normalized_fmt == "JPG":
        img = Image.open(filepath).convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=int(quality or 92), optimize=True)
        buf.seek(0)
        jpg_name = f"{banner_id}.jpg"
        return StreamingResponse(
            buf,
            media_type="image/jpeg",
            headers={"Content-Disposition": f'attachment; filename="{jpg_name}"'}
        )

    return FileResponse(filepath, media_type="image/png", filename=filename)
