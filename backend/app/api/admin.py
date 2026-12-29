from fastapi import APIRouter, Depends, HTTPException, status

from ..models.schemas import AdminUserRoleUpdate, UserResponse
from ..services.admin_service import admin_service
from .auth import require_admin

router = APIRouter(prefix="/admin", tags=["Admin Workstation (RBAC)"])


@router.get("/overview", response_model=dict, summary="Get system-wide governance analytics and telemetry")
def get_admin_overview(_admin: UserResponse = Depends(require_admin)):
    return admin_service.get_governance_overview()


@router.patch("/users/{user_id}/role", response_model=dict, summary="Update a user's RBAC role")
def update_user_role(
    user_id: str,
    payload: AdminUserRoleUpdate,
    _admin: UserResponse = Depends(require_admin),
):
    try:
        updated = admin_service.update_user_role(user_id, payload.role)
        return {"success": True, "user": updated}
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_ROLE", "message": str(ve)},
        )
    except LookupError as le:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "USER_NOT_FOUND", "message": str(le)},
        )


@router.delete("/users/{user_id}", response_model=dict, summary="Remove a user account and tenant data")
def delete_user(user_id: str, admin: UserResponse = Depends(require_admin)):
    try:
        deleted = admin_service.delete_user(user_id, actor_user_id=admin.id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "USER_NOT_FOUND", "message": "User not found."},
            )
        return {"success": True, "deleted_user_id": user_id}
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "CANNOT_DELETE_SELF", "message": str(ve)},
        )
