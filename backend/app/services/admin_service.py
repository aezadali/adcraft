from datetime import datetime
from typing import Any, Dict, List
from ..db.database import get_connection

ALLOWED_ROLES = {"Admin", "Marketing Manager", "Brand Strategist", "Designer", "Agency Owner"}


class AdminService:
    def get_governance_overview(self) -> Dict[str, Any]:
        conn = get_connection()
        cursor = conn.cursor()

        total_users = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        total_projects = cursor.execute("SELECT COUNT(*) FROM projects").fetchone()[0]

        now_iso = datetime.utcnow().isoformat()
        active_sessions = cursor.execute(
            "SELECT COUNT(*) FROM sessions WHERE expires_at > ?", (now_iso,)
        ).fetchone()[0]

        analytics_row = cursor.execute(
            "SELECT total_ads_generated, total_downloads FROM analytics WHERE id = 'global'"
        ).fetchone()
        total_ads_generated = analytics_row["total_ads_generated"] if analytics_row else 0
        dl_count = cursor.execute("SELECT COUNT(*) FROM downloads_log").fetchone()[0]
        total_downloads = max(
            dl_count,
            analytics_row["total_downloads"] if analytics_row else 0,
        )

        # Telemetry: template popularity
        tpl_rows = cursor.execute(
            """
            SELECT COALESCE(NULLIF(selected_template_id, ''), 'product_focus') AS template_id,
                   COUNT(*) AS count
            FROM projects
            GROUP BY template_id
            ORDER BY count DESC
            """
        ).fetchall()
        template_distribution = [{"label": r["template_id"], "count": r["count"]} for r in tpl_rows]

        # Telemetry: status breakdown
        status_rows = cursor.execute(
            """
            SELECT COALESCE(NULLIF(status, ''), 'Ready') AS status_label,
                   COUNT(*) AS count
            FROM projects
            GROUP BY status_label
            ORDER BY count DESC
            """
        ).fetchall()
        status_breakdown = [{"label": r["status_label"], "count": r["count"]} for r in status_rows]

        # Telemetry: format breakdown
        fmt_rows = cursor.execute(
            """
            SELECT COALESCE(NULLIF(selected_format, ''), '1080x1080') AS format_label,
                   COUNT(*) AS count
            FROM projects
            GROUP BY format_label
            ORDER BY count DESC
            """
        ).fetchall()
        format_distribution = [{"label": r["format_label"], "count": r["count"]} for r in fmt_rows]

        # Users + per-user project counts
        user_rows = cursor.execute(
            """
            SELECT u.id, u.full_name, u.email, u.role, u.created_at,
                   COUNT(p.id) AS project_count
            FROM users u
            LEFT JOIN projects p ON p.user_id = u.id
            GROUP BY u.id
            ORDER BY u.created_at DESC
            """
        ).fetchall()
        users = [
            {
                "id": r["id"],
                "full_name": r["full_name"],
                "email": r["email"],
                "role": r["role"] or "Marketing Manager",
                "created_at": r["created_at"],
                "project_count": r["project_count"],
            }
            for r in user_rows
        ]

        # Recent audit/governance events
        notif_rows = cursor.execute(
            "SELECT id, type, title, message, created_at FROM notifications ORDER BY created_at DESC LIMIT 8"
        ).fetchall()
        recent_events = [
            {
                "id": r["id"],
                "type": r["type"],
                "title": r["title"],
                "message": r["message"],
                "created_at": r["created_at"],
            }
            for r in notif_rows
        ]

        conn.close()
        return {
            "total_users": total_users,
            "total_projects": total_projects,
            "total_ads_generated": total_ads_generated,
            "total_downloads": total_downloads,
            "active_sessions": active_sessions,
            "template_distribution": template_distribution,
            "status_breakdown": status_breakdown,
            "format_distribution": format_distribution,
            "users": users,
            "recent_events": recent_events,
        }

    def update_user_role(self, target_user_id: str, new_role: str) -> Dict[str, Any]:
        clean_role = new_role.strip()
        if clean_role not in ALLOWED_ROLES:
            raise ValueError(f"Unsupported role '{clean_role}'. Allowed: {', '.join(sorted(ALLOWED_ROLES))}")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET role = ? WHERE id = ?", (clean_role, target_user_id))
        if cursor.rowcount == 0:
            conn.close()
            raise LookupError("User not found.")
        cursor.execute("UPDATE settings SET role = ? WHERE id = ?", (clean_role, target_user_id))
        conn.commit()
        row = cursor.execute(
            "SELECT id, full_name, email, role, created_at FROM users WHERE id = ?",
            (target_user_id,),
        ).fetchone()
        conn.close()
        return {
            "id": row["id"],
            "full_name": row["full_name"],
            "email": row["email"],
            "role": row["role"],
            "created_at": row["created_at"],
        }

    def delete_user(self, target_user_id: str, actor_user_id: str) -> bool:
        if target_user_id == actor_user_id:
            raise ValueError("Administrators cannot delete their own active account.")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM projects WHERE user_id = ?", (target_user_id,))
        cursor.execute("DELETE FROM notifications WHERE user_id = ?", (target_user_id,))
        cursor.execute("DELETE FROM brand_kit WHERE id = ?", (target_user_id,))
        cursor.execute("DELETE FROM settings WHERE id = ?", (target_user_id,))
        cursor.execute("DELETE FROM sessions WHERE user_id = ?", (target_user_id,))
        cursor.execute("DELETE FROM users WHERE id = ?", (target_user_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted


admin_service = AdminService()
