from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from ..models.schemas import ProjectCreate, ProjectUpdate, ProjectResponse, ErrorResponse
from ..services.project_service import project_service

router = APIRouter(prefix="/projects", tags=["Projects Management"])

@router.get("", response_model=List[ProjectResponse], summary="List all saved projects")
def list_projects(
    q: Optional[str] = Query(None, description="Search query across name, product, brand"),
    sort: Optional[str] = Query("newest", description="Sort by 'newest' or 'last_modified'")
):
    return project_service.list_projects(query=q, sort_by=sort)

@router.get("/{project_id}", response_model=ProjectResponse, summary="Get project by ID")
def get_project(project_id: str):
    proj = project_service.get_project(project_id)
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return proj

@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, summary="Create/Save a new project")
def create_project(payload: ProjectCreate):
    if not payload.name or not payload.name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_NAME", "message": "Project name is required."}
        )
    return project_service.create_project(payload)

@router.patch("/{project_id}", response_model=ProjectResponse, summary="Update an existing project")
def update_project(project_id: str, payload: ProjectUpdate):
    updated = project_service.update_project(project_id, payload)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return updated

@router.post("/{project_id}/duplicate", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, summary="Duplicate a project")
def duplicate_project(project_id: str):
    dup = project_service.duplicate_project(project_id)
    if not dup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return dup

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a project")
def delete_project(project_id: str):
    success = project_service.delete_project(project_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": f"Project '{project_id}' not found."}
        )
    return None
