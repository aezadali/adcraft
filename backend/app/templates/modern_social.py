from typing import Dict, Any
from PIL import Image, ImageDraw
from .base_template import BaseBannerTemplate

class ModernSocialTemplate(BaseBannerTemplate):
    """
    Template 3 — Modern Social ("Bento Neo-Grid"):
    - Contemporary modular Bento card layout (Gen-Z / D2C style)
    - Contrasting vibrant accent headline tile with crisp dark text
    - Clean rounded hero image tile with floating rating badge
    - Dedicated bottom action strip tile with price + CTA
    """

    def __init__(self):
        super().__init__(
            template_id="modern_social",
            name="Modern Social",
            description="Modular neo-brutalist bento grid with vibrant headline tile and crisp rating pills"
        )

    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        is_vertical = height > width
        is_landscape = width > height * 1.25

        pal = self.resolve_palette(
            data,
            default_bg=(15, 20, 30),
            default_accent=(212, 255, 79),
            default_text=(255, 255, 255),
            default_muted=(156, 170, 192)
        )

        show_bg = self.is_layer_visible(data, "background")
        bg_color = (*pal["bg"], 255) if show_bg else (*pal["bg_off"], 255)
        img = Image.new("RGBA", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        raw_headline = (data.get("headline") or "STYLE. UPGRADED.").upper()
        headline = raw_headline if len(raw_headline.split()) <= 7 else " ".join(raw_headline.split()[:6]) + "."
        body = data.get("body") or "Built for everyday creators who value bold design and effortless utility."
        cta = (data.get("cta") or "Explore").upper()
        price = data.get("price")
        image_url = data.get("product_image")

        gap = int(min(width, height) * 0.022)
        margin = int(min(width, height) * 0.045)
        r = 28
        tile_dark = (*self.shift_color(pal["bg"], 16 if not pal["is_light"] else -12), 255)
        tile_outline = (*self.shift_color(pal["bg"], 42 if not pal["is_light"] else -28), 255)

        if is_vertical:
            # 3-row vertical bento stack:
            # Row 1: Brand + Accent Headline Tile
            # Row 2: Large Product Photo Tile
            # Row 3: Price + Body + CTA Strip Tile
            t1_h = int(height * 0.25)
            t1 = (margin, margin, width - margin, margin + t1_h)

            t2_y = t1[3] + gap
            t2_h = int(height * 0.45)
            t2 = (margin, t2_y, width - margin, t2_y + t2_h)

            t3_y = t2[3] + gap
            t3 = (margin, t3_y, width - margin, height - margin)

            if show_bg:
                self.draw_rounded_rect(draw, t1, radius=r, fill=pal["accent"])
            self.draw_brand_header(
                img, draw, data,
                pos=(t1[0] + 34, t1[1] + 28),
                max_logo_size=(int(width * 0.26), 46),
                text_color=pal["accent_text"],
                prefix="@",
                font_size=int(width * 0.028)
            )
            if self.is_layer_visible(data, "headline"):
                hf = self.get_headline_font(data, int(width * 0.072))
                self.draw_wrapped_text(draw, headline, (t1[0] + 34, t1[1] + 92), (t1[2] - t1[0]) - 68, hf, pal["accent_text"], line_spacing=8, max_lines=3)

            # Right rating pill inside tile 1
            if show_bg:
                rf = self.get_headline_font(data, int(width * 0.024))
                self.draw_pill_chip(draw, "4.9/5  •  TOP RATED", (t1[2] - 270, t1[1] + 30), rf, bg_color=(15, 20, 30, 235), text_color=(255, 255, 255), padding=(16, 8))

            # Tile 2: Product Image
            if self.is_layer_visible(data, "product_image"):
                pw, ph = t2[2] - t2[0], t2[3] - t2[1]
                pimg = self.fetch_product_image(image_url, (pw, ph), radius=r)
                img.alpha_composite(pimg, (t2[0], t2[1]))
                draw = ImageDraw.Draw(img)
                if show_bg:
                    draw.rounded_rectangle(t2, radius=r, outline=tile_outline, width=2)
                    bf = self.get_headline_font(data, int(width * 0.024))
                    self.draw_pill_chip(draw, "NEW DROP", (t2[0] + 24, t2[1] + 24), bf, bg_color=pal["accent"], text_color=pal["accent_text"], padding=(18, 9))
                    if price:
                        pf = self.get_headline_font(data, int(width * 0.042))
                        clean_p = self.clean_price_text(price)
                        self.draw_price_badge(draw, clean_p, (t2[0] + 24, t2[3] - 92), pf, bg_color=(15, 20, 30), text_color=(255, 255, 255))

            # Tile 3: Bottom Action Strip
            if show_bg:
                self.draw_rounded_rect(draw, t3, radius=r, fill=tile_dark, outline=tile_outline, width=2)
            if self.is_layer_visible(data, "headline"):
                bf_body = self.get_body_font(data, int(width * 0.032))
                self.draw_wrapped_text(draw, body, (t3[0] + 34, t3[1] + 36), (t3[2] - t3[0]) - 68, bf_body, pal["muted"], line_spacing=8, max_lines=3)
            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(width * 0.038))
                self.draw_button(draw, cta, (t3[0] + 34, t3[3] - 118), cf, pal["accent"], pal["accent_text"], padding=(42, 20), radius=999)

        elif is_landscape:
            # 2-column Bento Landscape (1200x630)
            left_w = int((width - margin * 2 - gap) * 0.52)
            right_x = margin + left_w + gap

            # Left top: Accent Headline tile
            lt = (margin, margin, margin + left_w, int(height * 0.62))
            # Left bottom: Action strip tile
            lb = (margin, lt[3] + gap, margin + left_w, height - margin)
            # Right: Tall hero photo tile
            rt = (right_x, margin, width - margin, height - margin)

            if show_bg:
                self.draw_rounded_rect(draw, lt, radius=r, fill=pal["accent"])
            self.draw_brand_header(
                img, draw, data,
                pos=(lt[0] + 28, lt[1] + 24),
                max_logo_size=(int(width * 0.18), 40),
                text_color=pal["accent_text"],
                prefix="@",
                font_size=int(height * 0.034)
            )
            if self.is_layer_visible(data, "headline"):
                hf = self.get_headline_font(data, int(height * 0.088))
                self.draw_wrapped_text(draw, headline, (lt[0] + 28, lt[1] + 84), left_w - 56, hf, pal["accent_text"], line_spacing=8, max_lines=3)

            if show_bg:
                self.draw_rounded_rect(draw, lb, radius=r, fill=tile_dark, outline=tile_outline, width=2)
            if self.is_layer_visible(data, "headline"):
                bf_body = self.get_body_font(data, int(height * 0.034))
                self.draw_wrapped_text(draw, body, (lb[0] + 28, lb[1] + 24), int(left_w * 0.58), bf_body, pal["muted"], line_spacing=6, max_lines=3)
            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(height * 0.038))
                cb = draw.textbbox((0, 0), cta, font=cf)
                bw = cb[2] - cb[0] + 84
                bh = cb[3] - cb[1] + 34
                self.draw_button(draw, cta, (lb[2] - bw - 24, lb[1] + (lb[3] - lb[1] - bh) // 2), cf, pal["accent"], pal["accent_text"], padding=(30, 17), radius=999)

            if self.is_layer_visible(data, "product_image"):
                pw, ph = rt[2] - rt[0], rt[3] - rt[1]
                pimg = self.fetch_product_image(image_url, (pw, ph), radius=r)
                img.alpha_composite(pimg, (rt[0], rt[1]))
                draw = ImageDraw.Draw(img)
                if show_bg:
                    draw.rounded_rectangle(rt, radius=r, outline=tile_outline, width=2)
                if price:
                    pf = self.get_headline_font(data, int(height * 0.044))
                    self.draw_price_badge(draw, self.clean_price_text(price), (rt[0] + 24, rt[3] - 78), pf, bg_color=pal["accent"], text_color=pal["accent_text"])

        else:
            # --- 1:1 / 4:5 Asymmetric Bento Grid ---
            col_l_w = int((width - margin * 2 - gap) * 0.48)
            col_r_x = margin + col_l_w + gap
            top_h = int((height - margin * 2 - gap) * 0.72)
            bot_y = margin + top_h + gap

            # Tile A: Vibrant Accent Headline Tile (Top-Left)
            t_head = (margin, margin, margin + col_l_w, margin + top_h)
            # Tile B: Hero Product Photo Tile (Top-Right)
            t_img = (col_r_x, margin, width - margin, margin + top_h)
            # Tile C: Bottom Full-Width Action Bar Tile
            t_bar = (margin, bot_y, width - margin, height - margin)

            if show_bg:
                self.draw_rounded_rect(draw, t_head, radius=r, fill=pal["accent"])

            self.draw_brand_header(
                img, draw, data,
                pos=(t_head[0] + 32, t_head[1] + 30),
                max_logo_size=(int(width * 0.22), 48),
                text_color=pal["accent_text"],
                prefix="@",
                font_size=int(width * 0.025)
            )
            if self.is_layer_visible(data, "headline"):
                hf = self.get_headline_font(data, int(width * 0.060))
                after_h = self.draw_wrapped_text(draw, headline, (t_head[0] + 32, t_head[1] + 106), col_l_w - 64, hf, pal["accent_text"], line_spacing=10, max_lines=4)
                bf = self.get_body_font(data, int(width * 0.025))
                self.draw_wrapped_text(draw, body, (t_head[0] + 32, after_h + 20), col_l_w - 64, bf, (*pal["accent_text"], 210), line_spacing=7, max_lines=3)

            if show_bg:
                rf = self.get_headline_font(data, int(width * 0.020))
                self.draw_pill_chip(draw, "4.9/5  •  TRENDING", (t_head[0] + 32, t_head[3] - 72), rf, bg_color=(15, 20, 30, 235), text_color=(255, 255, 255), padding=(16, 9))

            if self.is_layer_visible(data, "product_image"):
                pw, ph = t_img[2] - t_img[0], t_img[3] - t_img[1]
                pimg = self.fetch_product_image(image_url, (pw, ph), radius=r)
                img.alpha_composite(pimg, (t_img[0], t_img[1]))
                draw = ImageDraw.Draw(img)
                if show_bg:
                    draw.rounded_rectangle(t_img, radius=r, outline=tile_outline, width=2)
                    bf = self.get_headline_font(data, int(width * 0.020))
                    self.draw_pill_chip(draw, "NEW DROP", (t_img[0] + 22, t_img[1] + 22), bf, bg_color=pal["accent"], text_color=pal["accent_text"], padding=(16, 8))

            # Bottom Full-Width Action Bar
            if show_bg:
                self.draw_rounded_rect(draw, t_bar, radius=r, fill=tile_dark, outline=tile_outline, width=2)

            if price:
                lbl_f = self.get_body_font(data, int(width * 0.018), bold=True)
                draw.text((t_bar[0] + 36, t_bar[1] + int((t_bar[3] - t_bar[1]) * 0.24)), "STARTING AT", fill=pal["muted"], font=lbl_f)
                pf = self.get_headline_font(data, int(width * 0.044))
                draw.text((t_bar[0] + 36, t_bar[1] + int((t_bar[3] - t_bar[1]) * 0.42)), self.clean_price_text(price), fill=pal["accent"] if not pal["is_light"] else pal["text"], font=pf)

            if self.is_layer_visible(data, "cta"):
                cf = self.get_headline_font(data, int(width * 0.028))
                cb = draw.textbbox((0, 0), cta, font=cf)
                bw = cb[2] - cb[0] + 96
                bh = cb[3] - cb[1] + 40
                self.draw_button(
                    draw, cta,
                    (t_bar[2] - bw - 32, t_bar[1] + (t_bar[3] - t_bar[1] - bh) // 2),
                    cf, pal["accent"], pal["accent_text"], padding=(36, 20), radius=999
                )

        return img
