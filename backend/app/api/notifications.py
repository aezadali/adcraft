from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from ..models.schemas import NotificationResponse
from ..services.notification_service import notification_service
from .auth import get_optional_user_id

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("", response_model=List[NotificationResponse], summary="List all recent notifications")
def list_notifications(user_id: str = Depends(get_optional_user_id)):
    return notification_service.list_notifications(user_id=user_id)

@router.patch("/{notification_id}/read", response_model=dict, summary="Mark notification as read")
def mark_read(notification_id: str, user_id: str = Depends(get_optional_user_id)):
    success = notification_service.mark_as_read(notification_id, user_id=user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Notification not found."}
        )
    return {"success": True, "id": notification_id}

@router.post("/read-all", response_model=dict, summary="Mark all notifications as read")
def mark_all_read(user_id: str = Depends(get_optional_user_id)):
    count = notification_service.mark_all_as_read(user_id=user_id)
    return {"success": True, "marked_count": count}
