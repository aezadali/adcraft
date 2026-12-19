from typing import Dict, Any
from PIL import Image, ImageDraw
from .base_template import BaseBannerTemplate

class MinimalChicTemplate(BaseBannerTemplate):
    """
    Template 4 — Minimalist Chic ("Luxury Editorial Arch"):
    - Vogue / Aesop editorial magazine composition
    - Warm alabaster paper canvas with double hairline border + corner ticks
    - Arched dome window product frame
    - Widely tracked centered masthead + Georgia serif headline
    """

    def __init__(self):
        super().__init__(
            template_id="minimal_chic",
            name="Minimalist Chic",
            description="Editorial luxury layout with double hairline frame, corner ticks, and arched product window"
        )

    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        is_vertical = height > width
        is_landscape = width > height * 1.25

        pal = self.resolve_palette(
            data,
            default_bg=(250, 246, 239),
            default_accent=(28, 25, 23),
            default_text=(28, 25, 23),
            default_muted=(120, 113, 108)
        )

        show_bg = self.is_layer_visible(data, "background")
        bg_color = (*pal["bg"], 255) if show_bg else (*pal["bg_off"], 255)
        img = Image.new("RGBA", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        rule_col = (212, 203, 190) if not data.get("custom_colors") else pal["card_border"]
        tick_col = (145, 134, 120) if not data.get("custom_colors") else pal["accent"]

        if show_bg:
            m1 = int(min(width, height) * 0.036)
            m2 = m1 + 10
            draw.rectangle([m1, m1, width - m1, height - m1], outline=rule_col, width=2)
            draw.rectangle([m2, m2, width - m2, height - m2], outline=rule_col, width=1)
            self.draw_corner_ticks(draw, (m1 - 4, m1 - 4, width - m1 + 4, height - m1 + 4), length=26, color=tick_col, width=2)

        raw_headline = data.get("headline") or "Effortless Elegance."
        body = data.get("body") or "Thoughtfully crafted essentials for timeless everyday living."
        cta = (data.get("cta") or "EXPLORE COLLECTION").upper()
        price = data.get("price")
        image_url = data.get("product_image")
        brand = self.sanitize_brand(data)

        h_font_name = data.get("headline_font") or "Georgia Bold"
        if h_font_name.lower() == "inter bold":
            h_font_name = "Georgia Bold"

        if is_vertical:
            # --- Centered Editorial Arch Story ---
            cx = width // 2
            top_y = int(height * 0.068)
            if self.is_layer_visible(data, "brand"):
                logo_img = self.fetch_logo_image(data.get("logo_url"), max_size=(int(width * 0.28), 52))
                if logo_img is not None:
                    lw, lh = logo_img.size
                    img.paste(logo_img, (cx - lw // 2, top_y), logo_img)
                    top_y += lh + 18
                else:
                    masthead = brand or "SIGNATURE EDIT"
                    mf = self.get_font(int(width * 0.028), bold=True, font_name=h_font_name)
                    tw = self.draw_tracked_text(draw, masthead, (cx, top_y), mf, pal["text"], tracking=8, align="center")
                    draw.line([(int(width * 0.12), top_y + 16), (cx - tw // 2 - 22, top_y + 16)], fill=rule_col, width=1)
                    draw.line([(cx + tw // 2 + 22, top_y + 16), (int(width * 0.88), top_y + 16)], fill=rule_col, width=1)
                    top_y += 56

            # Centered arched dome product window
            if self.is_layer_visible(data, "product_image"):
                aw = int(width * 0.66)
                ah = int(height * 0.44)
                ax = (width - aw) // 2
                ay = top_y + 18
                # Hairline outer arch frame
                if show_bg:
                    f_pad = 12
                    arch_r = (aw + f_pad * 2) // 2
                    draw.arc([ax - f_pad, ay - f_pad, ax + aw + f_pad, ay - f_pad + arch_r * 2], 180, 360, fill=rule_col, width=2)
                    draw.line([(ax - f_pad, ay - f_pad + arch_r), (ax - f_pad, ay + ah + f_pad)], fill=rule_col, width=2)
                    draw.line([(ax + aw + f_pad, ay - f_pad + arch_r), (ax + aw + f_pad, ay + ah + f_pad)], fill=rule_col, width=2)
                    draw.line([(ax - f_pad, ay + ah + f_pad), (ax + aw + f_pad, ay + ah + f_pad)], fill=rule_col, width=2)

                raw_p = self.fetch_raw_fitted_image(image_url, (aw, ah))
                arched = self.apply_arch_mask(raw_p)
                img.alpha_composite(arched, (ax, ay))
                draw = ImageDraw.Draw(img)

            text_y = int(height * 0.62)
            if self.is_layer_visible(data, "headline"):
                hf = self.get_font(int(width * 0.062), bold=True, font_name=h_font_name)
                after_h = self.draw_wrapped_text_centered(draw, raw_headline, cx, text_y, int(width * 0.78), hf, pal["text"], line_spacing=12, max_lines=3)
                # Minimal hairline divider
                draw.line([(cx - 48, after_h + 18), (cx + 48, after_h + 18)], fill=tick_col, width=2)
                bf = self.get_body_font(data, int(width * 0.030))
                after_b = self.draw_wrapped_text_centered(draw, body, cx, after_h + 36, int(width * 0.76), bf, pal["muted"], line_spacing=8, max_lines=2)
                if price:
                    pf = self.get_font(int(width * 0.038), bold=True, font_name=h_font_name)
                    self.draw_tracked_text(draw, self.clean_price_text(price), (cx, after_b + 24), pf, pal["text"], tracking=3, align="center")

            if self.is_layer_visible(data, "cta"):
                cf = self.get_body_font(data, int(width * 0.026), bold=True)
                tw = self.measure_tracked_text(draw, cta, cf, tracking=4)
                bw, bh = tw + 80, 74
                bx, by = cx - bw // 2, int(height * 0.875)
                draw.rectangle([bx, by, bx + bw, by + bh], fill=pal["accent"])
                self.draw_tracked_text(draw, cta, (cx, by + 22), cf, pal["accent_text"], tracking=4, align="center")

        else:
            # --- 1:1 / 4:5 / 1200x630 Split Editorial Arch ---
            # Left column: Centered classic editorial copy stack
            left_cx = int(width * 0.30)
            left_w = int(width * 0.38)
            mid_div_x = int(width * 0.54)

            if show_bg:
                draw.line([(mid_div_x, int(height * 0.12)), (mid_div_x, int(height * 0.88))], fill=rule_col, width=1)

            # Brand Masthead
            top_y = int(height * (0.14 if not is_landscape else 0.13))
            if self.is_layer_visible(data, "brand"):
                logo_img = self.fetch_logo_image(data.get("logo_url"), max_size=(int(width * 0.18), 46))
                if logo_img is not None:
                    lw, lh = logo_img.size
                    img.paste(logo_img, (left_cx - lw // 2, top_y - 10), logo_img)
                    top_y += lh + 14
                else:
                    masthead = brand or "COLLECTION"
                    mf = self.get_body_font(data, int(min(width, height) * 0.020), bold=True)
                    tw = self.draw_tracked_text(draw, masthead, (left_cx, top_y), mf, pal["muted"], tracking=6, align="center")
                    draw.line([(left_cx - tw // 2, top_y + 30), (left_cx + tw // 2, top_y + 30)], fill=rule_col, width=1)
                    top_y += 56

            if self.is_layer_visible(data, "headline"):
                hf = self.get_font(int(min(width, height) * (0.068 if is_landscape else 0.056)), bold=True, font_name=h_font_name)
                hy = max(top_y + 20, int(height * 0.25))
                after_h = self.draw_wrapped_text_centered(draw, raw_headline, left_cx, hy, left_w, hf, pal["text"], line_spacing=12, max_lines=4)
                draw.line([(left_cx - 38, after_h + 18), (left_cx + 38, after_h + 18)], fill=tick_col, width=2)
                bf = self.get_body_font(data, int(min(width, height) * 0.024))
                after_b = self.draw_wrapped_text_centered(draw, body, left_cx, after_h + 34, left_w, bf, pal["muted"], line_spacing=8, max_lines=3)
                if price:
                    pf = self.get_font(int(min(width, height) * 0.032), bold=True, font_name=h_font_name)
                    self.draw_tracked_text(draw, self.clean_price_text(price), (left_cx, after_b + 20), pf, pal["text"], tracking=2, align="center")

            if self.is_layer_visible(data, "cta"):
                cf = self.get_body_font(data, int(min(width, height) * 0.020), bold=True)
                tw = self.measure_tracked_text(draw, cta, cf, tracking=3)
                bw = tw + 64
                bh = int(min(width, height) * 0.058)
                bx = left_cx - bw // 2
                by = height - int(height * 0.16)
                draw.rectangle([bx, by, bx + bw, by + bh], fill=pal["accent"])
                self.draw_tracked_text(draw, cta, (left_cx, by + (bh - int(min(width, height) * 0.024)) // 2), cf, pal["accent_text"], tracking=3, align="center")

            # Right column: Iconic Arched Dome Window
            if self.is_layer_visible(data, "product_image"):
                aw = int(width * (0.31 if is_landscape else 0.34))
                ah = int(height * (0.76 if is_landscape else 0.72))
                ax = mid_div_x + (width - mid_div_x - int(min(width, height) * 0.05) - aw) // 2
                ay = (height - ah) // 2
                if show_bg:
                    f_pad = 12
                    arch_r = (aw + f_pad * 2) // 2
                    draw.arc([ax - f_pad, ay - f_pad, ax + aw + f_pad, ay - f_pad + arch_r * 2], 180, 360, fill=rule_col, width=2)
                    draw.line([(ax - f_pad, ay - f_pad + arch_r), (ax - f_pad, ay + ah + f_pad)], fill=rule_col, width=2)
                    draw.line([(ax + aw + f_pad, ay - f_pad + arch_r), (ax + aw + f_pad, ay + ah + f_pad)], fill=rule_col, width=2)
                    draw.line([(ax - f_pad, ay + ah + f_pad), (ax + aw + f_pad, ay + ah + f_pad)], fill=rule_col, width=2)

                raw_p = self.fetch_raw_fitted_image(image_url, (aw, ah))
                arched = self.apply_arch_mask(raw_p)
                img.alpha_composite(arched, (ax, ay))

        return img
