from typing import Dict, Any
from PIL import Image, ImageDraw
from .base_template import BaseBannerTemplate

class FreshGourmetTemplate(BaseBannerTemplate):
    """
    Template 6 — Fresh Gourmet ("Artisan Botanical Medallion"):
    - Deep forest sage paired with warm parchment cream ticket card
    - Iconic circular medallion product frame surrounded by golden dashed halo ring
    - Overlapping artisanal stamp badge + centered serif editorial copy
    """

    def __init__(self):
        super().__init__(
            template_id="fresh_gourmet",
            name="Fresh Gourmet",
            description="Artisan organic design with circular medallion product frame, dashed gold ring, and warm cream card"
        )

    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        is_vertical = height > width
        is_landscape = width > height * 1.25

        pal = self.resolve_palette(
            data,
            default_bg=(26, 54, 38),
            default_accent=(229, 169, 60),
            default_text=(26, 48, 34),
            default_muted=(86, 102, 92)
        )
        # Keep warm parchment cream card for signature artisanal contrast
        cream = (250, 244, 232) if not data.get("custom_colors") else ((255, 255, 255) if not pal["is_light"] else pal["bg"])
        card_text = (26, 48, 34) if not data.get("custom_colors") else self.contrast_text_color(cream)
        card_muted = (92, 106, 96) if not data.get("custom_colors") else ((82, 92, 108) if self.color_luminance(cream) > 0.5 else (200, 210, 220))
        on_bg_text = self.contrast_text_color(pal["bg"])

        show_bg = self.is_layer_visible(data, "background")
        bg_color = (*pal["bg"], 255) if show_bg else (*pal["bg_off"], 255)
        img = Image.new("RGBA", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        raw_headline = data.get("headline") or "Pure Taste. Honest Craft."
        body = data.get("body") or "Small-batch curated with natural ingredients and rich authentic flavor."
        cta = (data.get("cta") or "TASTE THE DIFFERENCE").upper()
        price = data.get("price")
        image_url = data.get("product_image")
        h_font_name = data.get("headline_font") or "Georgia Bold"
        if h_font_name.lower() == "inter bold":
            h_font_name = "Georgia Bold"

        if show_bg:
            # Subtle decorative botanical rings in outer corners (RGBA composited)
            ring_ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            rd = ImageDraw.Draw(ring_ov)
            rd.ellipse([-140, -140, 260, 260], outline=(*pal["accent"], 75), width=2)
            rd.ellipse([-90, -90, 210, 210], outline=(*pal["accent"], 45), width=1)
            rd.ellipse([width - 260, height - 260, width + 140, height + 140], outline=(*pal["accent"], 75), width=2)
            img.alpha_composite(ring_ov)
            draw = ImageDraw.Draw(img, "RGBA")

        if is_vertical:
            # --- 9:16 Artisan Vertical Card ---
            cx = width // 2
            top_y = int(height * 0.055)
            self.draw_brand_header(
                img, draw, data,
                pos=(int(width * 0.08), top_y),
                max_logo_size=(int(width * 0.26), 50),
                text_color=pal["accent_text"],
                badge_bg=pal["accent"],
                font_size=int(width * 0.026),
                fallback_badge="100% ORGANIC",
                fallback_bg=pal["accent"],
                fallback_text_color=pal["accent_text"]
            )

            # Warm Cream Ticket Card at bottom half
            card_m = int(width * 0.065)
            card_y = int(height * 0.41)
            card_box = (card_m, card_y, width - card_m, height - int(height * 0.05))
            if show_bg:
                self.draw_rounded_rect(draw, card_box, radius=42, fill=cream, outline=(*pal["accent"], 130), width=3)

            # Circular Medallion Product Frame overlapping top of cream card
            if self.is_layer_visible(data, "product_image"):
                dia = int(width * 0.60)
                mx = cx - dia // 2
                my = int(height * 0.145)
                self.paste_soft_shadow(img, (mx, my, mx + dia, my + dia), radius=dia // 2, blur=26, offset=(0, 18), alpha=130)
                raw_p = self.fetch_raw_fitted_image(image_url, (dia, dia))
                circ = self.apply_circle_mask(raw_p)
                img.alpha_composite(circ, (mx, my))
                draw = ImageDraw.Draw(img)
                if show_bg:
                    self.draw_dashed_circle(draw, (cx, my + dia // 2), dia // 2 + 18, fill=pal["accent"], width=4, segments=36)
                    draw.ellipse([mx, my, mx + dia, my + dia], outline=cream, width=6)

            if self.is_layer_visible(data, "headline"):
                hf = self.get_font(int(width * 0.062), bold=True, font_name=h_font_name)
                after_h = self.draw_wrapped_text_centered(draw, raw_headline, cx, int(height * 0.505), width - card_m * 2 - 80, hf, card_text, line_spacing=12, max_lines=3)
                # Golden divider line with diamond dot
                dy = after_h + 24
                draw.line([(cx - 80, dy), (cx - 16, dy)], fill=pal["accent"], width=2)
                draw.polygon([(cx, dy - 7), (cx + 7, dy), (cx, dy + 7), (cx - 7, dy)], fill=pal["accent"])
                draw.line([(cx + 16, dy), (cx + 80, dy)], fill=pal["accent"], width=2)

                bf = self.get_body_font(data, int(width * 0.032))
                after_b = self.draw_wrapped_text_centered(draw, body, cx, dy + 24, width - card_m * 2 - 90, bf, card_muted, line_spacing=8, max_lines=3)
                if price:
                    pf = self.get_font(int(width * 0.042), bold=True, font_name=h_font_name)
                    clean_p = self.clean_price_text(price)
                    pb = draw.textbbox((0, 0), clean_p, font=pf)
                    tw = pb[2] - pb[0] + 44
                    self.draw_price_badge(draw, clean_p, (cx - tw // 2, after_b + 30), pf, bg_color=pal["bg"], text_color=on_bg_text)

            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(width * 0.034))
                cb = draw.textbbox((0, 0), cta, font=cf)
                bw = cb[2] - cb[0] + 104
                self.draw_button(draw, cta, (cx - bw // 2, card_box[3] - 114), cf, pal["accent"], pal["accent_text"], padding=(40, 20), radius=999)

        else:
            # --- 1:1 / 4:5 / 1200x630 Split Medallion + Warm Cream Ticket Card ---
            card_m = int(min(width, height) * 0.055)
            card_w = int(width * 0.50)
            card_box = (card_m, card_m, card_m + card_w, height - card_m)

            if show_bg:
                self.draw_rounded_rect(draw, card_box, radius=36, fill=cream, outline=(*pal["accent"], 120), width=3)

            card_cx = (card_box[0] + card_box[2]) // 2
            self.draw_brand_header(
                img, draw, data,
                pos=(card_box[0] + 34, card_box[1] + 32),
                max_logo_size=(int(card_w * 0.40), 46),
                text_color=pal["accent_text"],
                badge_bg=pal["accent"],
                font_size=int(min(width, height) * 0.021),
                fallback_badge="100% ORGANIC",
                fallback_bg=pal["accent"],
                fallback_text_color=pal["accent_text"]
            )

            if self.is_layer_visible(data, "headline"):
                hf = self.get_font(int(min(width, height) * (0.068 if is_landscape else 0.056)), bold=True, font_name=h_font_name)
                hy = card_box[1] + int((card_box[3] - card_box[1]) * 0.22)
                after_h = self.draw_wrapped_text_centered(draw, raw_headline, card_cx, hy, card_w - 68, hf, card_text, line_spacing=12, max_lines=3)
                dy = after_h + 24
                draw.line([(card_cx - 72, dy), (card_cx - 14, dy)], fill=pal["accent"], width=2)
                draw.polygon([(card_cx, dy - 7), (card_cx + 7, dy), (card_cx, dy + 7), (card_cx - 7, dy)], fill=pal["accent"])
                draw.line([(card_cx + 14, dy), (card_cx + 72, dy)], fill=pal["accent"], width=2)

                bf = self.get_body_font(data, int(min(width, height) * 0.025))
                after_b = self.draw_wrapped_text_centered(draw, body, card_cx, dy + 28, card_w - 76, bf, card_muted, line_spacing=8, max_lines=3)
                if price:
                    pf = self.get_font(int(min(width, height) * 0.034), bold=True, font_name=h_font_name)
                    clean_p = self.clean_price_text(price)
                    pb = draw.textbbox((0, 0), clean_p, font=pf)
                    tw = pb[2] - pb[0] + 44
                    self.draw_price_badge(draw, clean_p, (card_cx - tw // 2, after_b + 30), pf, bg_color=pal["bg"], text_color=on_bg_text)

                if not is_landscape:
                    note_f = self.get_body_font(data, int(min(width, height) * 0.017), bold=True)
                    self.draw_tracked_text(draw, "SMALL BATCH  •  NATURAL CRAFT", (card_cx, card_box[3] - 134), note_f, card_muted, tracking=2, align="center")

            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(min(width, height) * 0.026))
                cb = draw.textbbox((0, 0), cta, font=cf)
                bw = cb[2] - cb[0] + 84
                bh = cb[3] - cb[1] + 34
                self.draw_button(draw, cta, (card_cx - bw // 2, card_box[3] - bh - 42), cf, pal["accent"], pal["accent_text"], padding=(30, 17), radius=999)

            # Right side: Circular Medallion Hero Photo with Dashed Golden Ring
            if self.is_layer_visible(data, "product_image"):
                right_cx = card_box[2] + (width - card_box[2]) // 2
                right_cy = height // 2
                dia = int(min((width - card_box[2]) * 0.84, height * 0.72))
                mx = right_cx - dia // 2
                my = right_cy - dia // 2
                self.paste_soft_shadow(img, (mx, my, mx + dia, my + dia), radius=dia // 2, blur=24, offset=(0, 16), alpha=140)
                raw_p = self.fetch_raw_fitted_image(image_url, (dia, dia))
                circ = self.apply_circle_mask(raw_p)
                img.alpha_composite(circ, (mx, my))
                draw = ImageDraw.Draw(img)
                if show_bg:
                    self.draw_dashed_circle(draw, (right_cx, right_cy), dia // 2 + 18, fill=pal["accent"], width=4, segments=32)
                    draw.ellipse([mx, my, mx + dia, my + dia], outline=cream, width=5)

        return img
