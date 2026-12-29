import uuid
from datetime import datetime
from typing import List, Optional
from ..db.database import get_connection
from ..models.schemas import NotificationResponse

class NotificationService:
    def list_notifications(self, limit: int = 20, user_id: str = "default") -> List[NotificationResponse]:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT ?", (user_id, limit))
        rows = cursor.fetchall()
        conn.close()

        return [
            NotificationResponse(
                id=r["id"],
                type=r["type"],
                title=r["title"],
                message=r["message"],
                read=bool(r["read"]),
                link=r["link"],
                created_at=r["created_at"]
            )
            for r in rows
        ]

    def mark_as_read(self, notification_id: str, user_id: Optional[str] = None) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        if user_id:
            cursor.execute("UPDATE notifications SET read = 1 WHERE id = ? AND user_id = ?", (notification_id, user_id))
        else:
            cursor.execute("UPDATE notifications SET read = 1 WHERE id = ?", (notification_id,))
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return updated

    def mark_all_as_read(self, user_id: str = "default") -> int:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE notifications SET read = 1 WHERE read = 0 AND user_id = ?", (user_id,))
        count = cursor.rowcount
        conn.commit()
        conn.close()
        return count

    def add_notification(self, type: str, title: str, message: str, link: Optional[str] = None, user_id: str = "default") -> NotificationResponse:
        conn = get_connection()
        cursor = conn.cursor()
        notif_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        cursor.execute("""
        INSERT INTO notifications (id, user_id, type, title, message, read, link, created_at)
        VALUES (?, ?, ?, ?, ?, 0, ?, ?)
        """, (notif_id, user_id, type, title, message, link or "", now))
        conn.commit()
        conn.close()

        return NotificationResponse(
            id=notif_id,
            type=type,
            title=title,
            message=message,
            read=False,
            link=link,
            created_at=now
        )

notification_service = NotificationService()
