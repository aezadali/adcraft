from typing import Dict, Any
from PIL import Image, ImageDraw
from .base_template import BaseBannerTemplate

class PromotionalTemplate(BaseBannerTemplate):
    """
    Template 2 — Promotional Offer ("Diagonal Flash Poster"):
    - High-energy color-block split with bold diagonal wedge
    - Full-bleed top ticker ribbon ('FLASH SALE • LIMITED OFFER')
    - Tilted polaroid/sticker framed product card with hard offset shadow
    - Starburst price seal overlapping the edge
    """

    def __init__(self):
        super().__init__(
            template_id="promotional",
            name="Promotional Offer",
            description="High-energy diagonal poster with top ticker ribbon, tilted hero card, and starburst price seal"
        )

    def _build_tilted_card(self, product_img: Image.Image, border: int = 16, angle: float = -4.5) -> Image.Image:
        pw, ph = product_img.size
        card_w, card_h = pw + border * 2, ph + border * 2 + 18
        # Card + offset shadow canvas
        canvas_pad = 30
        card = Image.new("RGBA", (card_w + canvas_pad, card_h + canvas_pad), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        # Hard neo-brutalist offset shadow
        cd.rounded_rectangle([14, 14, card_w + 14, card_h + 14], radius=18, fill=(10, 8, 22, 220))
        # Crisp white sticker frame
        cd.rounded_rectangle([0, 0, card_w, card_h], radius=18, fill=(255, 255, 255, 255))
        card.paste(product_img, (border, border), product_img)
        return card.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        is_vertical = height > width
        is_landscape = width > height * 1.25

        pal = self.resolve_palette(
            data,
            default_bg=(26, 12, 46),
            default_accent=(255, 77, 77),
            default_text=(255, 255, 255),
            default_muted=(245, 215, 225)
        )
        burst_bg = (255, 212, 59) if not data.get("custom_colors") else (240, 255, 107)
        burst_fg = (18, 12, 32)

        show_bg = self.is_layer_visible(data, "background")
        bg_color = (*pal["bg"], 255) if show_bg else (*pal["bg_off"], 255)
        img = Image.new("RGBA", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        headline = (data.get("headline") or "FLASH SALE. UP TO 40% OFF.").upper()
        body = data.get("body") or "Limited-time savings with express nationwide delivery."
        cta = (data.get("cta") or "CLAIM OFFER").upper()
        price = data.get("price")
        image_url = data.get("product_image")

        # Diagonal split wedge + decorative stripes
        if show_bg:
            if is_vertical:
                draw.polygon([(0, int(height * 0.42)), (width, int(height * 0.30)), (width, height), (0, height)], fill=(*pal["accent"], 255))
                draw.polygon([(0, int(height * 0.44)), (width, int(height * 0.32)), (width, int(height * 0.34)), (0, int(height * 0.46))], fill=(*burst_bg, 255))
            else:
                draw.polygon([(int(width * 0.56), 0), (width, 0), (width, height), (int(width * 0.42), height)], fill=(*pal["accent"], 255))
                draw.polygon([(int(width * 0.545), 0), (int(width * 0.56), 0), (int(width * 0.42), height), (int(width * 0.405), height)], fill=(*burst_bg, 255))

            # Subtle diagonal corner accent lines (RGBA composited)
            stripe_ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            sd = ImageDraw.Draw(stripe_ov)
            for i in range(4):
                off = i * 28
                sd.line([(width - 200 + off, height), (width, height - 200 + off)], fill=(255, 255, 255, 58), width=6)
            img.alpha_composite(stripe_ov)
            draw = ImageDraw.Draw(img, "RGBA")

        # Full-bleed top ticker ribbon
        ribbon_h = int(min(width, height) * 0.068)
        if show_bg:
            draw.rectangle([0, 0, width, ribbon_h], fill=burst_bg)
            rib_font = self.get_headline_font(data, int(ribbon_h * 0.42))
            ticker = "FLASH SALE   •   LIMITED TIME OFFER   •   FAST DELIVERY   •   DON'T MISS OUT   •   " * 2
            draw.text((24, (ribbon_h - int(ribbon_h * 0.48)) // 2), ticker, fill=burst_fg, font=rib_font)

        pad_x = int(width * 0.065)
        self.draw_brand_header(
            img, draw, data,
            pos=(pad_x, ribbon_h + int(height * 0.035)),
            max_logo_size=(int(width * 0.22), 48),
            text_color=burst_fg,
            badge_bg=burst_bg,
            font_size=int(min(width, height) * 0.024),
            fallback_badge="HOT DEAL",
            fallback_bg=burst_bg,
            fallback_text_color=burst_fg
        )

        if is_vertical:
            # Top Copy Stack
            if self.is_layer_visible(data, "headline"):
                h_font = self.get_headline_font(data, int(width * 0.072))
                hy = ribbon_h + int(height * 0.10)
                after_h = self.draw_wrapped_text(draw, headline, (pad_x, hy), int(width * 0.87), h_font, pal["text"], line_spacing=10, max_lines=3)
                b_font = self.get_body_font(data, int(width * 0.032))
                self.draw_wrapped_text(draw, body, (pad_x, after_h + 14), int(width * 0.85), b_font, pal["muted"], line_spacing=8, max_lines=2)

            # Tilted Hero Sticker Card on bright diagonal wedge
            if self.is_layer_visible(data, "product_image"):
                pw, ph = int(width * 0.68), int(height * 0.36)
                raw_p = self.fetch_product_image(image_url, (pw, ph), radius=12)
                tilted = self._build_tilted_card(raw_p, border=16, angle=-4.0)
                tx = (width - tilted.width) // 2
                ty = int(height * 0.39)
                img.alpha_composite(tilted, (tx, ty))
                draw = ImageDraw.Draw(img)

            # Starburst Price Seal
            if price:
                scx, scy = int(width * 0.80), int(height * 0.43)
                out_r, in_r = int(width * 0.115), int(width * 0.094)
                self.draw_starburst(draw, (scx, scy), out_r, in_r, points=18, fill=burst_bg, outline=burst_fg, outline_width=3)
                lbl_f = self.get_headline_font(data, int(width * 0.022))
                lbl = "ONLY"
                lb = draw.textbbox((0, 0), lbl, font=lbl_f)
                draw.text((scx - (lb[2] - lb[0]) // 2, scy - int(out_r * 0.42)), lbl, fill=burst_fg, font=lbl_f)
                pf = self.get_headline_font(data, int(width * 0.034))
                cp = self.clean_price_text(price)
                pb = draw.textbbox((0, 0), cp, font=pf)
                draw.text((scx - (pb[2] - pb[0]) // 2, scy - int(out_r * 0.06)), cp, fill=burst_fg, font=pf)

            if self.is_layer_visible(data, "cta"):
                cta_f = self.get_headline_font(data, int(width * 0.042))
                # Hard offset shadow behind CTA
                cb = draw.textbbox((0, 0), cta, font=cta_f)
                bw = cb[2] - cb[0] + 114
                bh = cb[3] - cb[1] + 44
                bx = (width - bw) // 2
                by = int(height * 0.87)
                draw.rounded_rectangle([bx + 8, by + 8, bx + bw + 8, by + bh + 8], radius=16, fill=(10, 8, 22, 230))
                self.draw_button(draw, cta, (bx, by), cta_f, burst_bg, burst_fg, padding=(45, 22), radius=16)

        else:
            # --- 1:1 / 4:5 / 1200x630 Diagonal Poster ---
            left_w = int(width * 0.43)
            if self.is_layer_visible(data, "headline"):
                h_font = self.get_headline_font(data, int(min(width, height) * (0.066 if is_landscape else 0.060)))
                hy = ribbon_h + int(height * 0.14)
                after_h = self.draw_wrapped_text(draw, headline, (pad_x, hy), left_w, h_font, pal["text"], line_spacing=10, max_lines=4)
                b_font = self.get_body_font(data, int(min(width, height) * 0.028))
                self.draw_wrapped_text(draw, body, (pad_x, after_h + 18), left_w - 16, b_font, pal["muted"], line_spacing=8, max_lines=3)

            if self.is_layer_visible(data, "cta"):
                cta_f = self.get_headline_font(data, int(min(width, height) * 0.032))
                bx, by = pad_x, height - int(height * 0.16)
                cb = draw.textbbox((0, 0), cta, font=cta_f)
                bw = cb[2] - cb[0] + 96
                bh = cb[3] - cb[1] + 36
                draw.rounded_rectangle([bx + 6, by + 6, bx + bw + 6, by + bh + 6], radius=14, fill=(10, 8, 22, 220))
                self.draw_button(draw, cta, (bx, by), cta_f, burst_bg, burst_fg, padding=(36, 18), radius=14)

            if self.is_layer_visible(data, "product_image"):
                pw = int(width * (0.31 if is_landscape else 0.37))
                ph = int(height * (0.58 if is_landscape else 0.56))
                raw_p = self.fetch_product_image(image_url, (pw, ph), radius=10)
                tilted = self._build_tilted_card(raw_p, border=14, angle=-5.0)
                tx = int(width * (0.56 if is_landscape else 0.50))
                ty = ribbon_h + (height - ribbon_h - tilted.height) // 2 + 8
                img.alpha_composite(tilted, (tx, ty))
                draw = ImageDraw.Draw(img)

            # Overlapping Starburst Price Seal
            if price:
                scx = int(width * (0.57 if is_landscape else 0.52))
                scy = int(height * (0.28 if is_landscape else 0.72))
                out_r = int(min(width, height) * 0.105)
                in_r = int(out_r * 0.80)
                self.draw_starburst(draw, (scx, scy), out_r, in_r, points=16, fill=burst_bg, outline=burst_fg, outline_width=3)
                lbl_f = self.get_headline_font(data, int(out_r * 0.20))
                lbl = "NOW"
                lb = draw.textbbox((0, 0), lbl, font=lbl_f)
                draw.text((scx - (lb[2] - lb[0]) // 2, scy - int(out_r * 0.42)), lbl, fill=burst_fg, font=lbl_f)
                pf = self.get_headline_font(data, int(out_r * 0.28))
                cp = self.clean_price_text(price)
                pb = draw.textbbox((0, 0), cp, font=pf)
                draw.text((scx - (pb[2] - pb[0]) // 2, scy - int(out_r * 0.04)), cp, fill=burst_fg, font=pf)

        return img
