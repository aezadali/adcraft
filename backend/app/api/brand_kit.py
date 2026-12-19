import os
import uuid
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File, status
from ..models.schemas import BrandKitUpdate, BrandKitResponse, ErrorResponse
from ..services.brand_kit_service import brand_kit_service
from ..config import settings

router = APIRouter(prefix="/brand-kit", tags=["Brand Kit"])

@router.get("", response_model=BrandKitResponse, summary="Get current brand kit settings")
def get_brand_kit():
    return brand_kit_service.get_brand_kit()

@router.put("", response_model=BrandKitResponse, summary="Update brand kit settings")
def update_brand_kit(payload: BrandKitUpdate):
    return brand_kit_service.update_brand_kit(payload)

@router.post("/logo", response_model=BrandKitResponse, summary="Upload brand logo file (SVG/PNG/JPG)")
async def upload_logo(file: UploadFile = File(...)):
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
    return brand_kit_service.update_brand_kit(BrandKitUpdate(logo_url=logo_url))

@router.delete("/logo", response_model=BrandKitResponse, summary="Remove current brand logo")
def remove_logo():
    return brand_kit_service.update_brand_kit(BrandKitUpdate(logo_url=""))
