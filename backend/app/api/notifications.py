from fastapi import APIRouter, HTTPException, status
from typing import List
from ..models.schemas import NotificationResponse
from ..services.notification_service import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get("", response_model=List[NotificationResponse], summary="List all recent notifications")
def list_notifications():
    return notification_service.list_notifications()

@router.patch("/{notification_id}/read", response_model=dict, summary="Mark notification as read")
def mark_read(notification_id: str):
    success = notification_service.mark_as_read(notification_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Notification not found."}
        )
    return {"success": True, "id": notification_id}

@router.post("/read-all", response_model=dict, summary="Mark all notifications as read")
def mark_all_read():
    count = notification_service.mark_all_as_read()
    return {"success": True, "marked_count": count}
