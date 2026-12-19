from fastapi import APIRouter
from ..models.schemas import DashboardStatsResponse
from ..services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics & Usage"])

@router.get("/dashboard", response_model=DashboardStatsResponse, summary="Get real dashboard stats and recent projects")
def get_dashboard_analytics():
    return analytics_service.get_dashboard_stats()
