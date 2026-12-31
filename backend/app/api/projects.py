from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from ..models.schemas import (
    BatchProjectIdsRequest,
    BatchStatusUpdateRequest,
    ErrorResponse,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)
from ..services.billing_service import billing_service
from ..services.project_service import project_service
from .auth import get_optional_user_id

router = APIRouter(prefix="/projects", tags=["Projects Management"])

@router.get("", response_model=List[ProjectResponse], summary="List all saved projects")
def list_projects(
    q: Optional[str] = Query(None, description="Search query across name, product, brand"),
    sort: Optional[str] = Query("newest", description="Sort by 'newest' or 'last_modified'"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (Ready, Draft)"),
    template_id: Optional[str] = Query(None, description="Filter by template ID"),
    user_id: str = Depends(get_optional_user_id),
):
    return project_service.list_projects(
        query=q,
        sort_by=sort,
        user_id=user_id,
        status_filter=status_filter,
        template_filter=template_id,
    )

@router.post("/batch-delete", response_model=dict, summary="Delete multiple projects in batch")
def batch_delete_projects(payload: BatchProjectIdsRequest, user_id: str = Depends(get_optional_user_id)):
    deleted_count = project_service.batch_delete_projects(payload.project_ids, user_id=user_id)
    return {"success": True, "deleted_count": deleted_count}

@router.patch("/batch-status", response_model=dict, summary="Update status for multiple projects in batch")
def batch_update_status(payload: BatchStatusUpdateRequest, user_id: str = Depends(get_optional_user_id)):
    updated_count = project_service.batch_update_status(payload.project_ids, payload.status, user_id=user_id)
    return {"success": True, "updated_count": updated_count}

@router.get("/{project_id}", response_model=ProjectResponse, summary="Get project by ID")
def get_project(project_id: str, user_id: str = Depends(get_optional_user_id)):
    proj = project_service.get_project(project_id, user_id=user_id)
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return proj

@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, summary="Create/Save a new project")
def create_project(payload: ProjectCreate, user_id: str = Depends(get_optional_user_id)):
    if not payload.name or not payload.name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_NAME", "message": "Project name is required."}
        )
    try:
        billing_service.assert_can_create_project(user_id)
    except PermissionError as pe:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "PLAN_LIMIT_REACHED", "message": str(pe)}
        )
    return project_service.create_project(payload, user_id=user_id)

@router.patch("/{project_id}", response_model=ProjectResponse, summary="Update an existing project")
def update_project(project_id: str, payload: ProjectUpdate, user_id: str = Depends(get_optional_user_id)):
    updated = project_service.update_project(project_id, payload, user_id=user_id)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return updated

@router.post("/{project_id}/duplicate", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, summary="Duplicate a project")
def duplicate_project(project_id: str, user_id: str = Depends(get_optional_user_id)):
    try:
        billing_service.assert_can_create_project(user_id)
    except PermissionError as pe:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "PLAN_LIMIT_REACHED", "message": str(pe)}
        )
    dup = project_service.duplicate_project(project_id, user_id=user_id)
    if not dup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return dup

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a project")
def delete_project(project_id: str, user_id: str = Depends(get_optional_user_id)):
    success = project_service.delete_project(project_id, user_id=user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return None
