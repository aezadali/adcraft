from typing import Dict, Any
from PIL import Image, ImageDraw, ImageFilter
from .base_template import BaseBannerTemplate

class BoldMotionTemplate(BaseBannerTemplate):
    """
    Template 5 — Bold Movement ("Dynamic Kinetic Slash"):
    - Nike / Esports / Performance poster aesthetic
    - Multi-layer angled speed chevrons + neon streak lines
    - Giant translucent ghost watermark typography behind the hero
    - Parallelogram-masked product frame + razor-sharp skewed CTA button
    """

    def __init__(self):
        super().__init__(
            template_id="bold_motion",
            name="Bold Movement",
            description="High-octane athletic layout with ghost typography, angled speed slashes, and skewed CTA"
        )

    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        is_vertical = height > width
        is_landscape = width > height * 1.25

        pal = self.resolve_palette(
            data,
            default_bg=(9, 11, 16),
            default_accent=(56, 249, 215),
            default_text=(255, 255, 255),
            default_muted=(185, 194, 206)
        )

        show_bg = self.is_layer_visible(data, "background")
        bg_color = (*pal["bg"], 255) if show_bg else (*pal["bg_off"], 255)
        img = Image.new("RGBA", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        raw_headline = (data.get("headline") or "UNLEASH RAW SPEED.").upper()
        body = data.get("body") or "Built for athletes and creators who refuse to slow down."
        cta = (data.get("cta") or "GEAR UP").upper()
        price = data.get("price")
        image_url = data.get("product_image")
        brand = self.sanitize_brand(data)

        if show_bg:
            # Multi-layer diagonal speed slashes (composited via RGBA overlay)
            slash_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            sd = ImageDraw.Draw(slash_overlay)
            slash_base = int(width * 0.50)
            s1 = (*self.shift_color(pal["bg"], 22 if not pal["is_light"] else -16), 210)
            s2 = (*pal["accent"], 46)
            sd.polygon([(slash_base, 0), (slash_base + 180, 0), (slash_base - 140, height), (slash_base - 320, height)], fill=s1)
            sd.polygon([(slash_base + 195, 0), (slash_base + 235, 0), (slash_base - 85, height), (slash_base - 125, height)], fill=s2)
            # Crisp thin neon speed line
            sd.line([(slash_base + 255, 0), (slash_base - 65, height)], fill=(*pal["accent"], 190), width=4)

            # Giant translucent watermark typography across canvas
            ghost_word = (brand or "PRO").split()[0][:6]
            gf = self.get_font(int(min(width, height) * 0.34), bold=True, font_name="Impact")
            gb = sd.textbbox((0, 0), ghost_word, font=gf)
            gw, gh = gb[2] - gb[0], gb[3] - gb[1]
            ghost_col = (255, 255, 255, 18) if not pal["is_light"] else (15, 23, 42, 14)
            sd.text((width - gw - 10, int(height * 0.04) - 20), ghost_word, fill=ghost_col, font=gf)
            sd.text((-18, height - gh - 18), "01", fill=ghost_col, font=gf)
            img.alpha_composite(slash_overlay)

            # Neon ambient glow behind product
            gs = int(min(width, height) * 0.72)
            glow = Image.new("RGBA", (gs, gs), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            gc = gs // 2
            for r in range(gc, 0, -10):
                alpha = int(56 * (1 - r / gc))
                gd.ellipse([gc - r, gc - r, gc + r, gc + r], fill=(*pal["accent"], alpha))
            glow = glow.filter(ImageFilter.GaussianBlur(radius=30))
            gx = int(width * 0.62) - gc if not is_vertical else width // 2 - gc
            gy = int(height * 0.48) - gc if not is_vertical else int(height * 0.35) - gc
            img.alpha_composite(glow, (gx, gy))
            draw = ImageDraw.Draw(img, "RGBA")

            # Top accent speed bar
            draw.rectangle([0, 0, int(width * 0.36), 10], fill=pal["accent"])

        pad_x = int(width * 0.065)
        self.draw_brand_header(
            img, draw, data,
            pos=(pad_x, int(height * 0.06)),
            max_logo_size=(int(width * 0.24), 48),
            text_color=pal["accent"],
            prefix="// ",
            font_size=int(min(width, height) * 0.026),
            fallback_badge="PERFORMANCE SERIES",
            fallback_bg=pal["accent"],
            fallback_text_color=pal["accent_text"]
        )

        if is_vertical:
            # --- 9:16 Vertical Kinetic Slash ---
            if self.is_layer_visible(data, "product_image"):
                pw, ph = int(width * 0.90), int(height * 0.44)
                px, py = (width - pw) // 2, int(height * 0.14)
                skew = 72
                raw_p = self.fetch_raw_fitted_image(image_url, (pw, ph))
                para = self.apply_parallelogram_mask(raw_p, skew=skew)
                img.alpha_composite(para, (px, py))
                draw = ImageDraw.Draw(img)
                # Neon rim border matching parallelogram
                pts = [(px + skew, py), (px + pw, py), (px + pw - skew, py + ph), (px, py + ph), (px + skew, py)]
                draw.line(pts, fill=pal["accent"], width=5)

            if self.is_layer_visible(data, "headline"):
                hf = self.get_font(int(width * 0.080), bold=True, font_name=data.get("headline_font") or "Impact")
                after_h = self.draw_wrapped_text(draw, raw_headline, (pad_x, int(height * 0.62)), width - pad_x * 2, hf, pal["text"], line_spacing=10, max_lines=3)
                bf = self.get_body_font(data, int(width * 0.032))
                self.draw_wrapped_text(draw, body, (pad_x, after_h + 16), int(width * 0.84), bf, pal["muted"], line_spacing=8, max_lines=2)

            if price:
                lbl_f = self.get_body_font(data, int(width * 0.022), bold=True)
                draw.text((pad_x, int(height * 0.825)), "STARTING PRICE", fill=pal["accent"], font=lbl_f)
                pf = self.get_font(int(width * 0.056), bold=True, font_name="Impact")
                draw.text((pad_x, int(height * 0.85)), self.clean_price_text(price), fill=pal["text"], font=pf)

            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(width * 0.036))
                cb = draw.textbbox((0, 0), cta, font=cf)
                bw = cb[2] - cb[0] + 92
                self.draw_skewed_button(draw, cta, (width - pad_x - bw, int(height * 0.855)), cf, pal["accent"], pal["accent_text"], padding=(36, 20), skew=18)

        else:
            # --- 1:1 / 4:5 / 1200x630 Kinetic Slash ---
            content_w = int(width * 0.44)
            if self.is_layer_visible(data, "headline"):
                hf = self.get_font(int(min(width, height) * (0.080 if is_landscape else 0.068)), bold=True, font_name=data.get("headline_font") or "Impact")
                hy = int(height * 0.20)
                after_h = self.draw_wrapped_text(draw, raw_headline, (pad_x, hy), content_w, hf, pal["text"], line_spacing=8, max_lines=4)
                bf = self.get_body_font(data, int(min(width, height) * 0.026))
                self.draw_wrapped_text(draw, body, (pad_x, after_h + 18), content_w - 14, bf, pal["muted"], line_spacing=8, max_lines=3)

            if price:
                py_label = height - int(height * 0.29)
                lbl_f = self.get_body_font(data, int(min(width, height) * 0.018), bold=True)
                draw.text((pad_x, py_label), "DROP PRICE", fill=pal["accent"], font=lbl_f)
                pf = self.get_font(int(min(width, height) * 0.044), bold=True, font_name="Impact")
                draw.text((pad_x, py_label + int(min(width, height) * 0.026)), self.clean_price_text(price), fill=pal["text"], font=pf)

            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(min(width, height) * 0.030))
                self.draw_skewed_button(draw, cta, (pad_x, height - int(height * 0.15)), cf, pal["accent"], pal["accent_text"], padding=(34, 18), skew=16)

            if self.is_layer_visible(data, "product_image"):
                pw = int(width * (0.42 if is_landscape else 0.46))
                ph = int(height * (0.76 if is_landscape else 0.72))
                px = width - pw - int(width * 0.04)
                py = (height - ph) // 2
                skew = int(pw * 0.16)
                raw_p = self.fetch_raw_fitted_image(image_url, (pw, ph))
                para = self.apply_parallelogram_mask(raw_p, skew=skew)
                img.alpha_composite(para, (px, py))
                draw = ImageDraw.Draw(img)
                pts = [(px + skew, py), (px + pw, py), (px + pw - skew, py + ph), (px, py + ph), (px + skew, py)]
                draw.line(pts, fill=pal["accent"], width=4)

        return img
