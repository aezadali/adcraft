import os
import uuid
import base64
import io
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from PIL import Image

from ..config import settings
from ..templates import template_registry
from ..db.database import get_connection
from ..models.schemas import (
    BannerGenerateRequest,
    BannerGenerateResponse,
    BannerMetadata,
    MultiBannerGenerateRequest,
    MultiBannerGenerateResponse,
    SUPPORTED_DIMENSIONS
)

class BannerService:
    def __init__(self):
        self.output_dir = settings.BANNERS_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _get_brand_kit_defaults(self) -> Dict[str, Any]:
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT brand_name, logo_url, colors, headline_font, body_font, default_cta FROM brand_kit WHERE id = 'default'")
            row = cursor.fetchone()
            conn.close()
            if row:
                colors = json.loads(row["colors"]) if row["colors"] else []
                return {
                    "brand_name": row["brand_name"],
                    "logo_url": row["logo_url"],
                    "colors": colors,
                    "headline_font": row["headline_font"] or "Inter Bold",
                    "body_font": row["body_font"] or "Inter Regular",
                    "default_cta": row["default_cta"] or "Shop Now"
                }
        except Exception as e:
            print(f"[BannerService] Could not fetch brand kit: {e}")
        return {}

    def _record_generation_event(self, banner_id: str, product_name: str, template_name: str, fmt: str):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE analytics SET total_ads_generated = total_ads_generated + 1 WHERE id = 'global'")
            notif_id = str(uuid.uuid4())
            now = datetime.utcnow().isoformat()
            cursor.execute("""
            INSERT INTO notifications (id, type, title, message, read, link, created_at)
            VALUES (?, 'banner_generated', 'Banner Generated', ?, 0, '/studio', ?)
            """, (notif_id, f"Successfully created {template_name} ({fmt}) for {product_name}", now))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[BannerService] Warning: Failed to record generation event: {e}")

    def generate_banner(self, req: BannerGenerateRequest) -> BannerGenerateResponse:
        """
        Generates a single banner image based on the selected template and format.
        Integrates Brand Kit logo and colors if available.
        """
        # 1. Resolve Template
        template = template_registry.get(req.template_id)
        if not template:
            template = template_registry.get("product_focus")
            if not template:
                raise ValueError(f"Template '{req.template_id}' not found and default unavailable.")

        # 2. Resolve Dimensions
        dim_key = req.format if req.format in SUPPORTED_DIMENSIONS else "1080x1080"
        dim_info = SUPPORTED_DIMENSIONS[dim_key]
        width, height = dim_info.width, dim_info.height

        # 3. Resolve Brand Kit
        brand_defaults = self._get_brand_kit_defaults()
        raw_b = req.brand if req.brand is not None else (brand_defaults.get("brand_name") or "")
        if not raw_b.strip():
            raw_b = brand_defaults.get("brand_name") or ""
        brand_name = raw_b if raw_b.lower().strip() not in ("no brand", "nobrand", "none", "null", "undefined", "store brand", "brand", "") else ""
        logo_url = req.logo_url if req.logo_url is not None else (brand_defaults.get("logo_url") or "")
        custom_colors = req.custom_colors if req.custom_colors is not None else []
        headline_font = req.headline_font or brand_defaults.get("headline_font") or "Inter Bold"
        body_font = req.body_font or brand_defaults.get("body_font") or "Inter Regular"
        default_cta = brand_defaults.get("default_cta") or "Shop Now"

        # 4. Prepare payload for template
        render_data = {
            "product_name": req.product_name,
            "product_description": req.product_description,
            "product_image": req.product_image,
            "headline": req.headline,
            "body": req.body,
            "cta": req.cta or default_cta,
            "price": req.price,
            "brand": brand_name,
            "features": req.product_features,
            "logo_url": logo_url,
            "headline_font": headline_font,
            "body_font": body_font,
            "custom_colors": custom_colors,
            "brand_colors": brand_defaults.get("colors") or [],
            "hidden_layers": req.hidden_layers or []
        }

        # 5. Render Banner Image (Pillow Template Engine)
        engine_used = "pillow_template"
        model_used: Optional[str] = None
        response_message = f"Banner successfully generated with {template.name} ({dim_key})"
        try:
            rendered_img = template.render(render_data, width, height)
        except Exception as e:
            # Record failure notification
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                INSERT INTO notifications (id, type, title, message, read, link, created_at)
                VALUES (?, 'generation_failed', 'Generation Failed', ?, 0, '/studio', ?)
                """, (str(uuid.uuid4()), f"Failed to render banner for {req.product_name}: {str(e)[:100]}", datetime.utcnow().isoformat()))
                conn.commit()
                conn.close()
            except Exception:
                pass
            raise RuntimeError(f"Template rendering failed: {str(e)}")

        # 6. Save Output Image
        banner_id = f"banner_{uuid.uuid4().hex[:12]}"
        filename = f"{banner_id}.png"
        filepath = self.output_dir / filename
        
        rendered_img.convert("RGB").save(filepath, format="PNG", optimize=True)
        file_size = filepath.stat().st_size

        # 7. Generate Base64 preview
        buffered = io.BytesIO()
        rendered_img.convert("RGB").save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
        data_uri = f"data:image/png;base64,{img_base64}"

        # 8. Construct URLs & Metadata
        image_url = f"{settings.BASE_URL}/static/banners/{filename}"
        
        metadata = BannerMetadata(
            banner_id=banner_id,
            template_id=template.template_id,
            format=dim_key,
            width=width,
            height=height,
            aspect_ratio=dim_info.aspect_ratio,
            file_format="PNG",
            file_size_bytes=file_size,
            created_at=datetime.utcnow().isoformat(),
            engine_used=engine_used,
            model_used=model_used
        )

        # 9. Record generation event in analytics and notifications
        self._record_generation_event(banner_id, req.product_name, template.name, dim_key)

        return BannerGenerateResponse(
            success=True,
            banner_id=banner_id,
            image_url=image_url,
            image_base64=data_uri,
            template_id=template.template_id,
            dimensions={"width": width, "height": height, "aspect_ratio": dim_info.aspect_ratio},
            metadata=metadata,
            generation_status="completed",
            engine_used=engine_used,
            model_used=model_used,
            message=response_message
        )

    def generate_multiple_banners(self, req: MultiBannerGenerateRequest) -> MultiBannerGenerateResponse:
        results: List[BannerGenerateResponse] = []
        for copy_var in req.ad_copies:
            for template_id in req.template_ids:
                for fmt in req.formats:
                    try:
                        single_req = BannerGenerateRequest(
                            product_name=req.product_name,
                            product_image=req.product_image,
                            headline=copy_var.headline,
                            body=copy_var.body,
                            cta=copy_var.cta,
                            price=req.price,
                            brand=req.brand,
                            template_id=template_id,
                            format=fmt
                        )
                        banner_res = self.generate_banner(single_req)
                        results.append(banner_res)
                    except Exception as e:
                        print(f"[BannerService] Warning: Failed to generate variant: {e}")
                        continue

        return MultiBannerGenerateResponse(
            success=True,
            total_generated=len(results),
            banners=results
        )

banner_service = BannerService()
