from fastapi import APIRouter, Depends
from ..models.schemas import DashboardStatsResponse
from ..services.analytics_service import analytics_service
from .auth import get_optional_user_id

router = APIRouter(prefix="/analytics", tags=["Analytics & Usage"])

@router.get("/dashboard", response_model=DashboardStatsResponse, summary="Get real dashboard stats and recent projects")
def get_dashboard_analytics(user_id: str = Depends(get_optional_user_id)):
    return analytics_service.get_dashboard_stats(user_id=user_id)
