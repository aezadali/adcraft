from typing import Dict, Any
from PIL import Image, ImageDraw, ImageFilter
from .base_template import BaseBannerTemplate

class ProductFocusTemplate(BaseBannerTemplate):
    """
    Template 1 — Product Focus ("Floating Hero Spotlight"):
    - Dramatic flagship launch aesthetic (Apple / Sony style)
    - Concentric radar halo rings + subtle dot-grid backdrop
    - Elevated floating product card with soft shadow & glowing rim
    - Bottom translucent glassmorphism dock housing copy + CTA button
    """

    def __init__(self):
        super().__init__(
            template_id="product_focus",
            name="Product Focus",
            description="Floating spotlight product showcase with concentric halo rings and glass dock"
        )

    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        is_vertical = height > width
        is_landscape = width > height * 1.25

        pal = self.resolve_palette(
            data,
            default_bg=(11, 18, 36),
            default_accent=(99, 102, 241),
            default_text=(255, 255, 255),
            default_muted=(180, 194, 224)
        )

        show_bg = self.is_layer_visible(data, "background")
        bg_color = (*pal["bg"], 255) if show_bg else (*pal["bg_off"], 255)
        img = Image.new("RGBA", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        headline = data.get("headline") or "ENGINEERED FOR SUPREME FOCUS."
        body = data.get("body") or "Precision acoustics, effortless comfort, all-day performance."
        cta = (data.get("cta") or "Shop Now").upper()
        price = data.get("price")
        image_url = data.get("product_image")
        features = data.get("features") or []
        chip_text = str(features[0])[:28] if features else "FLAGSHIP EDITION"

        # Spotlight center depends on orientation
        if is_landscape:
            spot_cx, spot_cy = int(width * 0.72), int(height * 0.50)
        elif is_vertical:
            spot_cx, spot_cy = width // 2, int(height * 0.36)
        else:
            spot_cx, spot_cy = width // 2, int(height * 0.38)

        if show_bg:
            bg_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            bd = ImageDraw.Draw(bg_overlay)
            dot_col = (15, 23, 42, 22) if pal["is_light"] else (255, 255, 255, 24)
            self.draw_dot_grid(bd, width, height, spacing=38, dot_radius=2, fill=dot_col)

            # Soft radial spotlight aura
            halo_size = int(max(width, height) * 0.9)
            halo = Image.new("RGBA", (halo_size, halo_size), (0, 0, 0, 0))
            hd = ImageDraw.Draw(halo)
            hc = halo_size // 2
            for r in range(hc, 0, -10):
                alpha = int(76 * (1 - r / hc) ** 1.4)
                hd.ellipse([hc - r, hc - r, hc + r, hc + r], fill=(*pal["accent"], alpha))
            halo = halo.filter(ImageFilter.GaussianBlur(radius=28))
            img.alpha_composite(bg_overlay)
            img.alpha_composite(halo, (spot_cx - hc, spot_cy - hc))

            # Concentric precision radar rings (composited cleanly with RGBA alpha)
            ring_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            rd = ImageDraw.Draw(ring_overlay)
            ring_base = int(min(width, height) * 0.24)
            for idx, mult in enumerate([1.0, 1.32, 1.66, 2.02]):
                rr = int(ring_base * mult)
                ring_alpha = max(18, 92 - idx * 20)
                ring_col = (*pal["accent"], ring_alpha)
                rd.ellipse([spot_cx - rr, spot_cy - rr, spot_cx + rr, spot_cy + rr], outline=ring_col, width=2)
            img.alpha_composite(ring_overlay)
            draw = ImageDraw.Draw(img, "RGBA")

        # Top header bar
        pad_x = int(width * 0.06)
        top_y = int(height * 0.05)
        self.draw_brand_header(
            img, draw, data,
            pos=(pad_x, top_y),
            max_logo_size=(int(width * 0.24), 52),
            text_color=pal["text"],
            badge_bg=pal["card_border"] if not pal["is_light"] else pal["accent"],
            font_size=int(min(width, height) * 0.026)
        )

        # Subtle right-side edition pill (composited with RGBA alpha)
        if show_bg and not is_landscape:
            tag_font = self.get_body_font(data, int(min(width, height) * 0.018), bold=True)
            tag_txt = "FEATURED DROP"
            tb = draw.textbbox((0, 0), tag_txt, font=tag_font)
            tw = tb[2] - tb[0] + 32
            tag_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag_overlay)
            self.draw_pill_chip(
                td, tag_txt,
                (width - pad_x - tw, top_y + 4),
                tag_font,
                bg_color=(255, 255, 255, 28) if not pal["is_light"] else (15, 23, 42, 18),
                text_color=pal["text"],
                outline=(*pal["accent"], 160),
                outline_width=2,
                padding=(16, 8)
            )
            img.alpha_composite(tag_overlay)
            draw = ImageDraw.Draw(img, "RGBA")

        price_bg = (240, 255, 107) if not data.get("custom_colors") else pal["accent"]
        price_fg = self.contrast_text_color(price_bg)

        if is_landscape:
            # --- 1200x630 Widescreen Spotlight ---
            dock_x = pad_x
            dock_y = int(height * 0.20)
            dock_w = int(width * 0.48)
            dock_h = int(height * 0.68)
            if show_bg:
                self.draw_rounded_rect(
                    draw, (dock_x, dock_y, dock_x + dock_w, dock_y + dock_h),
                    radius=26, fill=pal["card_bg"], outline=(*pal["accent"], 110), width=2
                )
            tx = dock_x + 36
            tw = dock_w - 72
            if self.is_layer_visible(data, "headline"):
                h_font = self.get_headline_font(data, int(height * 0.082))
                after_h = self.draw_wrapped_text(draw, headline, (tx, dock_y + 38), tw, h_font, pal["text"], line_spacing=8, max_lines=3)
                b_font = self.get_body_font(data, int(height * 0.038))
                self.draw_wrapped_text(draw, body, (tx, after_h + 16), tw, b_font, pal["muted"], line_spacing=6, max_lines=2)
            if self.is_layer_visible(data, "cta"):
                cta_font = self.get_headline_font(data, int(height * 0.042))
                self.draw_button(draw, cta, (tx, dock_y + dock_h - 86), cta_font, pal["accent"], pal["accent_text"], padding=(32, 16), radius=999)

            if self.is_layer_visible(data, "product_image"):
                pw = int(width * 0.36)
                ph = int(height * 0.72)
                px = int(width * 0.58)
                py = (height - ph) // 2
                self.paste_soft_shadow(img, (px, py, px + pw, py + ph), radius=30, blur=26, offset=(0, 18), alpha=150)
                pimg = self.fetch_product_image(image_url, (pw, ph), radius=28)
                img.alpha_composite(pimg, (px, py))
                draw = ImageDraw.Draw(img)
                draw.rounded_rectangle([px, py, px + pw, py + ph], radius=28, outline=(*pal["accent"], 165), width=3)
                if price:
                    pf = self.get_headline_font(data, int(height * 0.044))
                    clean_p = self.clean_price_text(price)
                    pb = draw.textbbox((0, 0), clean_p, font=pf)
                    pw_tag = pb[2] - pb[0] + 40
                    self.draw_price_badge(draw, clean_p, (px + pw - pw_tag + 18, py - 18), pf, bg_color=price_bg, text_color=price_fg)

        elif is_vertical:
            # --- 9:16 Vertical Spotlight ---
            if self.is_layer_visible(data, "product_image"):
                pw = int(width * 0.80)
                ph = int(height * 0.44)
                px = (width - pw) // 2
                py = int(height * 0.14)
                self.paste_soft_shadow(img, (px, py, px + pw, py + ph), radius=38, blur=30, offset=(0, 22), alpha=165)
                pimg = self.fetch_product_image(image_url, (pw, ph), radius=36)
                img.alpha_composite(pimg, (px, py))
                draw = ImageDraw.Draw(img)
                draw.rounded_rectangle([px, py, px + pw, py + ph], radius=36, outline=(*pal["accent"], 180), width=4)

                # Floating feature chip bottom-left of hero
                if show_bg:
                    cf = self.get_body_font(data, int(width * 0.025), bold=True)
                    self.draw_pill_chip(
                        draw, f"●  {chip_text}", (px + 28, py + ph - 66), cf,
                        bg_color=(15, 23, 42, 225), text_color=(255, 255, 255),
                        outline=(*pal["accent"], 160), outline_width=2, padding=(20, 10)
                    )
                if price:
                    pf = self.get_headline_font(data, int(width * 0.044))
                    clean_p = self.clean_price_text(price)
                    pb = draw.textbbox((0, 0), clean_p, font=pf)
                    tag_w = pb[2] - pb[0] + 40
                    self.draw_price_badge(draw, clean_p, (px + pw - tag_w - 16, py + 24), pf, bg_color=price_bg, text_color=price_fg)

            # Bottom glass dock
            dock_x = pad_x
            dock_y = int(height * 0.63)
            dock_w = width - pad_x * 2
            dock_h = int(height * 0.30)
            if show_bg:
                self.draw_rounded_rect(
                    draw, (dock_x, dock_y, dock_x + dock_w, dock_y + dock_h),
                    radius=34, fill=pal["card_bg"], outline=(*pal["accent"], 130), width=2
                )
            cx = width // 2
            if self.is_layer_visible(data, "headline"):
                h_font = self.get_headline_font(data, int(width * 0.062))
                after_h = self.draw_wrapped_text_centered(draw, headline, cx, dock_y + 52, dock_w - 84, h_font, pal["text"], line_spacing=12, max_lines=3)
                b_font = self.get_body_font(data, int(width * 0.033))
                self.draw_wrapped_text_centered(draw, body, cx, after_h + 18, dock_w - 96, b_font, pal["muted"], line_spacing=8, max_lines=2)
            if self.is_layer_visible(data, "cta"):
                cta_font = self.get_headline_font(data, int(width * 0.038))
                cb = draw.textbbox((0, 0), cta, font=cta_font)
                btn_w = cb[2] - cb[0] + 112
                self.draw_button(draw, cta, (cx - btn_w // 2, dock_y + dock_h - 118), cta_font, pal["accent"], pal["accent_text"], padding=(44, 22), radius=999)

        else:
            # --- 1:1 / 4:5 Centered Floating Spotlight ---
            if self.is_layer_visible(data, "product_image"):
                pw = int(width * 0.64)
                ph = int(height * 0.50)
                px = (width - pw) // 2
                py = int(height * 0.13)
                self.paste_soft_shadow(img, (px, py, px + pw, py + ph), radius=34, blur=28, offset=(0, 20), alpha=165)
                pimg = self.fetch_product_image(image_url, (pw, ph), radius=30)
                img.alpha_composite(pimg, (px, py))
                draw = ImageDraw.Draw(img)
                draw.rounded_rectangle([px, py, px + pw, py + ph], radius=30, outline=(*pal["accent"], 175), width=3)

                # Floating feature chip bottom-left overlapping edge
                if show_bg:
                    cf = self.get_body_font(data, int(width * 0.020), bold=True)
                    self.draw_pill_chip(
                        draw, f"●  {chip_text}", (px - 22, py + ph - 52), cf,
                        bg_color=(15, 23, 42, 232), text_color=(255, 255, 255),
                        outline=(*pal["accent"], 180), outline_width=2, padding=(18, 9)
                    )
                if price:
                    pf = self.get_headline_font(data, int(width * 0.031))
                    clean_p = self.clean_price_text(price)
                    pb = draw.textbbox((0, 0), clean_p, font=pf)
                    tag_w = pb[2] - pb[0] + 40
                    self.draw_price_badge(draw, clean_p, (px + pw - tag_w + 26, py + 24), pf, bg_color=price_bg, text_color=price_fg)

            # Bottom sleek glass dock
            dock_x = pad_x
            dock_h = int(height * 0.25)
            dock_y = height - dock_h - int(height * 0.05)
            dock_w = width - pad_x * 2
            if show_bg:
                self.draw_rounded_rect(
                    draw, (dock_x, dock_y, dock_x + dock_w, dock_y + dock_h),
                    radius=28, fill=pal["card_bg"], outline=(*pal["accent"], 125), width=2
                )

            tx = dock_x + 38
            text_w = int(dock_w * 0.62)
            if self.is_layer_visible(data, "headline"):
                h_font = self.get_headline_font(data, int(width * 0.046))
                after_h = self.draw_wrapped_text(draw, headline, (tx, dock_y + 38), text_w, h_font, pal["text"], line_spacing=8, max_lines=2)
                b_font = self.get_body_font(data, int(width * 0.024))
                self.draw_wrapped_text(draw, body, (tx, after_h + 14), text_w, b_font, pal["muted"], line_spacing=6, max_lines=2)

            if self.is_layer_visible(data, "cta"):
                cta_font = self.get_headline_font(data, int(width * 0.026))
                cb = draw.textbbox((0, 0), cta, font=cta_font)
                btn_w = cb[2] - cb[0] + 92
                btn_h = cb[3] - cb[1] + 40
                self.draw_button(
                    draw, cta,
                    (dock_x + dock_w - btn_w - 34, dock_y + (dock_h - btn_h) // 2),
                    cta_font, pal["accent"], pal["accent_text"], padding=(34, 20), radius=999
                )

        return img
