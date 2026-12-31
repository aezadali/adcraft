from ..db.database import get_connection
from ..models.schemas import DashboardStatsResponse
from .billing_service import FREE_MONTHLY_LIMIT, billing_service
from .project_service import project_service

class AnalyticsService:
    def get_dashboard_stats(self, user_id: str = "default") -> DashboardStatsResponse:
        conn = get_connection()
        cursor = conn.cursor()

        # 1. Total projects for this user
        cursor.execute("SELECT COUNT(*) as total FROM projects WHERE user_id = ?", (user_id,))
        total_projects = cursor.fetchone()["total"]

        # 2. Ads generated
        cursor.execute("SELECT total_ads_generated, total_downloads FROM analytics WHERE id = 'global'")
        row = cursor.fetchone()
        ads_generated = row["total_ads_generated"] if row else 0

        # 3. Total downloads
        cursor.execute("SELECT COUNT(*) as dls FROM downloads_log")
        dl_row = cursor.fetchone()
        total_downloads = dl_row["dls"] if dl_row else 0
        if row and row["total_downloads"] > total_downloads:
            total_downloads = row["total_downloads"]

        conn.close()

        # 4. Recent projects (top 3 for this user)
        recent_projects = project_service.list_projects(sort_by="last_modified", user_id=user_id)[:3]

        # 5. Active monthly usage (resets each calendar month)
        is_premium = billing_service.is_user_premium(user_id)
        monthly_used = billing_service.get_monthly_project_count(user_id)

        return DashboardStatsResponse(
            total_projects=total_projects,
            ads_generated=ads_generated,
            total_downloads=total_downloads,
            monthly_usage_current=monthly_used if is_premium else min(monthly_used, FREE_MONTHLY_LIMIT),
            monthly_usage_limit=0 if is_premium else FREE_MONTHLY_LIMIT,
            recent_projects=recent_projects
        )

analytics_service = AnalyticsService()
