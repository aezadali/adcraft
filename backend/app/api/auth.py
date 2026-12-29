from typing import Optional
from fastapi import APIRouter, Header, HTTPException, status

from ..db.database import get_default_user_id
from ..models.schemas import AuthResponse, ErrorResponse, LoginRequest, SignupRequest, UserResponse
from ..services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _extract_bearer(authorization: Optional[str]) -> Optional[str]:
    if not authorization:
        return None
    parts = authorization.strip().split(None, 1)
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1].strip()
    return authorization.strip()


def get_optional_user_id(authorization: Optional[str] = Header(None)) -> str:
    """Resolve authenticated user_id from Bearer JWT, falling back to default demo user for unauthenticated calls."""
    token = _extract_bearer(authorization)
    if token:
        user = auth_service.get_user_by_token(token)
        if user:
            return user.id
    return get_default_user_id()


def require_authenticated_user(authorization: Optional[str] = Header(None)) -> UserResponse:
    """Require a valid authenticated Bearer JWT user."""
    token = _extract_bearer(authorization)
    user = auth_service.get_user_by_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": "Authentication required."},
        )
    return user


def require_admin(authorization: Optional[str] = Header(None)) -> UserResponse:
    """Enforce Role-Based Access Control (RBAC) requiring an Admin user."""
    user = require_authenticated_user(authorization)
    if (user.role or "").strip().lower() not in {"admin", "super admin", "administrator"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Admin role required to access this resource."},
        )
    return user


@router.post(
    "/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new AdCraft AI account",
    responses={400: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def signup(payload: SignupRequest):
    try:
        return auth_service.signup(payload)
    except FileExistsError as dup:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "EMAIL_EXISTS", "message": str(dup)},
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_SIGNUP", "message": str(ve)},
        )


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Log in to an existing AdCraft AI account",
    responses={400: {"model": ErrorResponse}, 401: {"model": ErrorResponse}},
)
def login(payload: LoginRequest):
    try:
        return auth_service.login(payload)
    except PermissionError as pe:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_CREDENTIALS", "message": str(pe)},
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_LOGIN", "message": str(ve)},
        )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the currently authenticated user",
    responses={401: {"model": ErrorResponse}},
)
def get_current_user(authorization: Optional[str] = Header(None)):
    token = _extract_bearer(authorization)
    user = auth_service.get_user_by_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": "Session expired or invalid. Please log in again."},
        )
    return user


@router.post(
    "/logout",
    response_model=dict,
    summary="Log out and invalidate the current session token",
)
def logout(authorization: Optional[str] = Header(None)):
    token = _extract_bearer(authorization)
    auth_service.logout(token)
    return {"success": True, "message": "Logged out successfully."}
