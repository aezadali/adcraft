import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from ..models.schemas import SettingsUpdate, SettingsResponse
from ..services.settings_service import settings_service
from ..config import settings
from .auth import get_optional_user_id

router = APIRouter(prefix="/settings", tags=["Application Settings"])

@router.get("", response_model=SettingsResponse, summary="Get user and workspace settings")
def get_settings(user_id: str = Depends(get_optional_user_id)):
    return settings_service.get_settings(user_id=user_id)

@router.put("", response_model=SettingsResponse, summary="Update user and workspace settings")
def update_settings(payload: SettingsUpdate, user_id: str = Depends(get_optional_user_id)):
    return settings_service.update_settings(payload, user_id=user_id)

@router.post("/avatar", response_model=SettingsResponse, summary="Upload user profile avatar image")
async def upload_avatar(file: UploadFile = File(...), user_id: str = Depends(get_optional_user_id)):
    content_type = file.content_type or ""
    fname = (file.filename or "").lower()
    valid_types = ["image/png", "image/jpeg", "image/jpg", "image/webp"]
    if not any(t in content_type for t in valid_types) and not any(fname.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_IMAGE_TYPE", "message": "Only PNG, JPG, and WEBP avatar images are accepted."}
        )

    contents = await file.read()
    if len(contents) > 2 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "FILE_TOO_LARGE", "message": "Avatar image cannot exceed 2 MB."}
        )

    ext = Path(file.filename).suffix.lower() if file.filename else ".png"
    filename = f"avatar_{uuid.uuid4().hex[:8]}{ext}"
    filepath = settings.UPLOADS_DIR / filename

    with open(filepath, "wb") as f:
        f.write(contents)

    avatar_url = f"/static/uploads/{filename}"
    return settings_service.update_settings(SettingsUpdate(avatar_url=avatar_url), user_id=user_id)

@router.delete("/avatar", response_model=SettingsResponse, summary="Remove user profile avatar image")
def remove_avatar(user_id: str = Depends(get_optional_user_id)):
    return settings_service.update_settings(SettingsUpdate(avatar_url=""), user_id=user_id)
