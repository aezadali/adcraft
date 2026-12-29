import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from ..models.schemas import BrandKitUpdate, BrandKitResponse, ErrorResponse
from ..services.brand_kit_service import brand_kit_service
from ..config import settings
from .auth import get_optional_user_id

router = APIRouter(prefix="/brand-kit", tags=["Brand Kit"])

@router.get("", response_model=BrandKitResponse, summary="Get current brand kit settings")
def get_brand_kit(user_id: str = Depends(get_optional_user_id)):
    return brand_kit_service.get_brand_kit(user_id=user_id)

@router.put("", response_model=BrandKitResponse, summary="Update brand kit settings")
def update_brand_kit(payload: BrandKitUpdate, user_id: str = Depends(get_optional_user_id)):
    return brand_kit_service.update_brand_kit(payload, user_id=user_id)

@router.post("/logo", response_model=BrandKitResponse, summary="Upload brand logo file (SVG/PNG/JPG)")
async def upload_logo(file: UploadFile = File(...), user_id: str = Depends(get_optional_user_id)):
    # Validate file type
    content_type = file.content_type or ""
    fname = (file.filename or "").lower()
    valid_types = ["image/png", "image/jpeg", "image/jpg", "image/svg+xml", "image/webp"]
    if not any(t in content_type for t in valid_types) and not any(fname.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".svg", ".webp"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_IMAGE_TYPE", "message": "Only PNG, JPG, WEBP, and SVG logo images are accepted."}
        )

    # Validate file size (max 5MB)
    contents = await file.read()
    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "FILE_TOO_LARGE", "message": "Logo image cannot exceed 5 MB."}
        )

    ext = Path(file.filename).suffix.lower() if file.filename else ".png"
    filename = f"logo_{uuid.uuid4().hex[:8]}{ext}"
    filepath = settings.UPLOADS_DIR / filename
    
    with open(filepath, "wb") as f:
        f.write(contents)

    logo_url = f"/static/uploads/{filename}"
    return brand_kit_service.update_brand_kit(BrandKitUpdate(logo_url=logo_url), user_id=user_id)

@router.delete("/logo", response_model=BrandKitResponse, summary="Remove current brand logo")
def remove_logo(user_id: str = Depends(get_optional_user_id)):
    return brand_kit_service.update_brand_kit(BrandKitUpdate(logo_url=""), user_id=user_id)
