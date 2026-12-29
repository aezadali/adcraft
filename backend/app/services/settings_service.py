from datetime import datetime
from ..db.database import get_connection
from ..models.schemas import SettingsUpdate, SettingsResponse

class SettingsService:
    def get_settings(self, user_id: str = "default") -> SettingsResponse:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM settings WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if not row and user_id != "default":
            cursor.execute("SELECT * FROM settings WHERE id = 'default'")
            row = cursor.fetchone()
        conn.close()

        if not row:
            return SettingsResponse(
                id=user_id,
                first_name="Aezad",
                last_name="Ali",
                email="aezad@auralabs.com",
                role="Marketing Manager",
                avatar_url="",
                default_tone="Confident & modern",
                default_language="English (US)",
                default_format="1080x1080",
                default_template="product_focus",
                notify_product_updates=True,
                notify_generation_complete=True,
                updated_at=datetime.utcnow().isoformat()
            )

        return SettingsResponse(
            id=user_id,
            first_name=row["first_name"] or "Aezad",
            last_name=row["last_name"] or "Ali",
            email=row["email"] or "aezad@auralabs.com",
            role=row["role"] or "Marketing Manager",
            avatar_url=row["avatar_url"] or "",
            default_tone=row["default_tone"] or "Confident & modern",
            default_language=row["default_language"] or "English (US)",
            default_format=row["default_format"] or "1080x1080",
            default_template=row["default_template"] or "product_focus",
            notify_product_updates=bool(row["notify_product_updates"]),
            notify_generation_complete=bool(row["notify_generation_complete"]),
            updated_at=row["updated_at"]
        )

    def update_settings(self, data: SettingsUpdate, user_id: str = "default") -> SettingsResponse:
        conn = get_connection()
        cursor = conn.cursor()
        current = self.get_settings(user_id=user_id)
        now = datetime.utcnow().isoformat()

        first_name = data.first_name if data.first_name is not None else current.first_name
        last_name = data.last_name if data.last_name is not None else current.last_name
        email = data.email if data.email is not None else current.email
        role = data.role if data.role is not None else current.role
        avatar_url = data.avatar_url if data.avatar_url is not None else current.avatar_url
        default_tone = data.default_tone if data.default_tone is not None else current.default_tone
        default_language = data.default_language if data.default_language is not None else current.default_language
        default_format = data.default_format if data.default_format is not None else current.default_format
        default_template = data.default_template if data.default_template is not None else current.default_template
        notify_product_updates = data.notify_product_updates if data.notify_product_updates is not None else current.notify_product_updates
        notify_generation_complete = data.notify_generation_complete if data.notify_generation_complete is not None else current.notify_generation_complete

        cursor.execute("""
        INSERT INTO settings (
            id, first_name, last_name, email, role, avatar_url,
            default_tone, default_language, default_format, default_template,
            notify_product_updates, notify_generation_complete, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            first_name = excluded.first_name,
            last_name = excluded.last_name,
            email = excluded.email,
            role = excluded.role,
            avatar_url = excluded.avatar_url,
            default_tone = excluded.default_tone,
            default_language = excluded.default_language,
            default_format = excluded.default_format,
            default_template = excluded.default_template,
            notify_product_updates = excluded.notify_product_updates,
            notify_generation_complete = excluded.notify_generation_complete,
            updated_at = excluded.updated_at
        """, (
            user_id,
            first_name,
            last_name,
            email,
            role,
            avatar_url,
            default_tone,
            default_language,
            default_format,
            default_template,
            1 if notify_product_updates else 0,
            1 if notify_generation_complete else 0,
            now
        ))
        conn.commit()
        conn.close()
        return self.get_settings(user_id=user_id)

settings_service = SettingsService()
