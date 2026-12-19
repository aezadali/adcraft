import json
from datetime import datetime
from typing import Optional
from ..db.database import get_connection
from ..models.schemas import BrandKitUpdate, BrandKitResponse

class BrandKitService:
    def get_brand_kit(self) -> BrandKitResponse:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM brand_kit WHERE id = 'default'")
        row = cursor.fetchone()
        conn.close()

        if not row:
            return BrandKitResponse(
                id="default",
                brand_name="Aura Labs",
                website="auralabs.com",
                logo_url="",
                colors=["#17213D", "#F0FF6B", "#EEE9DE", "#5B5FEF"],
                headline_font="Inter Bold",
                body_font="Inter Regular",
                default_cta="Shop Now",
                updated_at=datetime.utcnow().isoformat()
            )

        return BrandKitResponse(
            id=row["id"],
            brand_name=row["brand_name"] or "",
            website=row["website"] or "",
            logo_url=row["logo_url"] or "",
            colors=json.loads(row["colors"]) if row["colors"] else ["#17213D", "#F0FF6B", "#EEE9DE", "#5B5FEF"],
            headline_font=row["headline_font"] or "Inter Bold",
            body_font=row["body_font"] or "Inter Regular",
            default_cta=row["default_cta"] or "Shop Now",
            updated_at=row["updated_at"]
        )

    def update_brand_kit(self, data: BrandKitUpdate) -> BrandKitResponse:
        conn = get_connection()
        cursor = conn.cursor()
        current = self.get_brand_kit()
        now = datetime.utcnow().isoformat()

        brand_name = data.brand_name if data.brand_name is not None else current.brand_name
        website = data.website if data.website is not None else current.website
        logo_url = data.logo_url if data.logo_url is not None else current.logo_url
        colors = data.colors if data.colors is not None else current.colors
        headline_font = data.headline_font if data.headline_font is not None else current.headline_font
        body_font = data.body_font if data.body_font is not None else current.body_font
        default_cta = data.default_cta if data.default_cta is not None else current.default_cta

        cursor.execute("""
        UPDATE brand_kit SET
            brand_name = ?,
            website = ?,
            logo_url = ?,
            colors = ?,
            headline_font = ?,
            body_font = ?,
            default_cta = ?,
            updated_at = ?
        WHERE id = 'default'
        """, (
            brand_name,
            website,
            logo_url,
            json.dumps(colors),
            headline_font,
            body_font,
            default_cta,
            now
        ))
        conn.commit()
        conn.close()
        return self.get_brand_kit()

brand_kit_service = BrandKitService()
