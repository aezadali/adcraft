from ..db.database import get_connection
from ..models.schemas import DashboardStatsResponse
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

        return DashboardStatsResponse(
            total_projects=total_projects,
            ads_generated=ads_generated,
            total_downloads=total_downloads,
            monthly_usage_current=min(total_projects, 5),
            monthly_usage_limit=5,
            recent_projects=recent_projects
        )

analytics_service = AnalyticsService()
