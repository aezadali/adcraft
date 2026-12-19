import os
import io
import base64
import math
import requests
from abc import ABC, abstractmethod
from typing import Tuple, Optional, List, Dict, Any
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from ..config import settings

class BaseBannerTemplate(ABC):
    """
    Abstract base class for all AdCraft banner templates.
    Provides standard drawing primitives, Brand Kit font/color mapping,
    text wrapping, image/logo loading (HTTP, /static/, and data URIs),
    and composition utilities.
    """

    def __init__(self, template_id: str, name: str, description: str):
        self.template_id = template_id
        self.name = name
        self.description = description
        self._font_cache = {}

    def is_layer_visible(self, data: Dict[str, Any], layer_name: str) -> bool:
        """
        Checks whether a specific visual layer is visible or hidden.
        """
        hidden = data.get("hidden_layers") or []
        norm = layer_name.lower().strip()
        hidden_norm = [str(x).lower().strip() for x in hidden]
        if norm in hidden_norm:
            return False
        if norm in ["headline", "title", "text"] and any(h in hidden_norm for h in ["headline", "title", "text"]):
            return False
        if norm in ["image", "product_image", "product image", "product"] and any(h in hidden_norm for h in ["image", "product_image", "product image", "product"]):
            return False
        if norm in ["cta", "cta button", "button"] and any(h in hidden_norm for h in ["cta", "cta button", "button"]):
            return False
        if norm in ["background", "bg", "glow"] and any(h in hidden_norm for h in ["background", "bg", "glow"]):
            return False
        if norm in ["brand", "logo", "badge"] and any(h in hidden_norm for h in ["brand", "logo"]):
            return False
        return True

    @abstractmethod
    def render(self, data: Dict[str, Any], width: int, height: int) -> Image.Image:
        """
        Renders the banner to a PIL Image.
        """
        pass

    # ----------------- Color Utilities -----------------
    def parse_hex_color(self, hex_str: Optional[str], fallback: Tuple[int, int, int]) -> Tuple[int, int, int]:
        if not hex_str or not isinstance(hex_str, str):
            return fallback
        h = hex_str.strip().lstrip("#")
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        if len(h) != 6:
            return fallback
        try:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        except ValueError:
            return fallback

    def color_luminance(self, rgb: Tuple[int, int, int]) -> float:
        r, g, b = rgb[:3]
        return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    def contrast_text_color(self, bg_rgb: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return (15, 23, 42) if self.color_luminance(bg_rgb) > 0.58 else (255, 255, 255)

    def shift_color(self, rgb: Tuple[int, int, int], delta: int) -> Tuple[int, int, int]:
        return (
            max(0, min(255, rgb[0] + delta)),
            max(0, min(255, rgb[1] + delta)),
            max(0, min(255, rgb[2] + delta))
        )

    def resolve_palette(
        self,
        data: Dict[str, Any],
        default_bg: Tuple[int, int, int],
        default_accent: Tuple[int, int, int],
        default_text: Optional[Tuple[int, int, int]] = None,
        default_muted: Optional[Tuple[int, int, int]] = None
    ) -> Dict[str, Any]:
        """
        Computes effective bg/accent/text colors using explicit Studio custom_colors
        when provided, otherwise preserving the template's signature look.
        """
        custom_colors = data.get("custom_colors") or []
        valid_hex = [c for c in custom_colors if isinstance(c, str) and c.strip().startswith("#")]

        bg = default_bg
        accent = default_accent
        has_custom = len(valid_hex) > 0

        if has_custom:
            primary_rgb = self.parse_hex_color(valid_hex[0], default_bg)
            if len(valid_hex) >= 2:
                # Full palette (e.g. Brand Kit): first color is bg, second is accent
                bg = primary_rgb
                accent = self.parse_hex_color(valid_hex[1], default_accent)
            else:
                # Single swatch clicked in Studio Background tab
                lum = self.color_luminance(primary_rgb)
                if lum < 0.42 or lum > 0.85:
                    bg = primary_rgb
                    accent = default_accent if abs(lum - self.color_luminance(default_accent)) > 0.25 else ((240, 255, 107) if lum < 0.5 else (23, 33, 61))
                else:
                    # Vibrant mid-tone swatch -> use as bold accent glow + button + subtle tinted bg
                    accent = primary_rgb
                    bg = (
                        max(10, int(primary_rgb[0] * 0.16)),
                        max(12, int(primary_rgb[1] * 0.16)),
                        max(18, int(primary_rgb[2] * 0.20)),
                    )

        bg_is_light = self.color_luminance(bg) > 0.58
        text_color = default_text if (not has_custom and default_text is not None) else ((20, 24, 34) if bg_is_light else (255, 255, 255))
        muted_color = default_muted if (not has_custom and default_muted is not None) else ((82, 92, 108) if bg_is_light else (190, 200, 222))
        accent_text = self.contrast_text_color(accent)

        return {
            "bg": bg,
            "bg_off": self.shift_color(bg, -6 if not bg_is_light else -8),
            "accent": accent,
            "accent_text": accent_text,
            "text": text_color,
            "muted": muted_color,
            "is_light": bg_is_light,
            "card_bg": (255, 255, 255, 232) if bg_is_light else (*self.shift_color(bg, 14), 230),
            "card_border": self.shift_color(bg, -24 if bg_is_light else 38),
        }

    # ----------------- Font Utilities -----------------
    def get_font(self, size: int, bold: bool = False, font_name: Optional[str] = None) -> ImageFont.ImageFont:
        size = max(10, int(size))
        fname_norm = (font_name or "").lower().strip()
        cache_key = (size, bold, fname_norm)
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]

        # Map Brand Kit font selections to real Windows system TTF fonts
        candidates: List[str] = []
        if "georgia" in fname_norm or "serif" in fname_norm or "playfair" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/georgiab.ttf" if bold else "C:/Windows/Fonts/georgia.ttf"])
        elif "trebuchet" in fname_norm or "dm sans" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/trebucbd.ttf" if bold else "C:/Windows/Fonts/trebuc.ttf"])
        elif "verdana" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/verdanab.ttf" if bold else "C:/Windows/Fonts/verdana.ttf"])
        elif "impact" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/impact.ttf"])
        elif "times" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf"])
        elif "calibri" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"])
        elif "tahoma" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/tahomabd.ttf" if bold else "C:/Windows/Fonts/tahoma.ttf"])
        elif "arial" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"])
        elif "segoe" in fname_norm or "inter" in fname_norm:
            candidates.extend(["C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"])

        # Fallback candidate fonts on Windows (fixed segoeuib.ttf!)
        candidates.extend([
            "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
            "C:/Windows/Fonts/tahomabd.ttf" if bold else "C:/Windows/Fonts/tahoma.ttf",
        ])

        for path in candidates:
            if os.path.exists(path):
                try:
                    font = ImageFont.truetype(path, size)
                    self._font_cache[cache_key] = font
                    return font
                except Exception:
                    continue

        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()

        self._font_cache[cache_key] = font
        return font

    def get_headline_font(self, data: Dict[str, Any], size: int) -> ImageFont.ImageFont:
        return self.get_font(size, bold=True, font_name=data.get("headline_font"))

    def get_body_font(self, data: Dict[str, Any], size: int, bold: bool = False) -> ImageFont.ImageFont:
        return self.get_font(size, bold=bold, font_name=data.get("body_font"))

    # ----------------- Image Handling -----------------
    def _decode_data_uri(self, data_uri: str) -> Optional[Image.Image]:
        try:
            header, b64_data = data_uri.split(",", 1)
            raw_bytes = base64.b64decode(b64_data)
            return Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
        except Exception as e:
            print(f"[Template] Warning: Failed to decode data URI image: {e}")
            return None

    def fetch_logo_image(self, logo_url: Optional[str], max_size: Tuple[int, int] = (180, 64)) -> Optional[Image.Image]:
        """
        Fetches or loads a brand logo image from /static/, data URI, or http(s) URL.
        """
        if not logo_url or not logo_url.strip():
            return None
        try:
            clean_url = logo_url.strip()
            img = None
            if clean_url.startswith("data:image/"):
                img = self._decode_data_uri(clean_url)
            elif clean_url.startswith("/static/"):
                local_path = settings.BASE_DIR / clean_url.lstrip("/")
                if local_path.exists():
                    img = Image.open(local_path).convert("RGBA")
            elif clean_url.startswith(("http://", "https://")):
                headers = {'User-Agent': 'Mozilla/5.0'}
                resp = requests.get(clean_url, headers=headers, timeout=3)
                if resp.status_code == 200:
                    img = Image.open(io.BytesIO(resp.content)).convert("RGBA")

            if img is not None:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                return img
        except Exception as e:
            print(f"[Template] Warning: Failed to load logo {logo_url[:60]}: {e}")
        return None

    def fetch_product_image(self, image_url: Optional[str], size: Tuple[int, int], radius: int = 24) -> Image.Image:
        """
        Fetches an image from URL, /static/, or data URI, or creates a sleek fallback graphic.
        """
        target_w, target_h = size
        img = None

        if image_url and image_url.strip():
            clean_url = image_url.strip()
            try:
                raw_img = None
                if clean_url.startswith("data:image/"):
                    raw_img = self._decode_data_uri(clean_url)
                elif clean_url.startswith("/static/"):
                    local_path = settings.BASE_DIR / clean_url.lstrip("/")
                    if local_path.exists():
                        raw_img = Image.open(local_path).convert("RGBA")
                elif clean_url.startswith(("http://", "https://")):
                    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                    resp = requests.get(clean_url, headers=headers, timeout=4)
                    if resp.status_code == 200:
                        raw_img = Image.open(io.BytesIO(resp.content)).convert("RGBA")

                if raw_img is not None:
                    img = ImageOps.fit(raw_img, (target_w, target_h), method=Image.Resampling.LANCZOS)
            except Exception as e:
                print(f"[Template] Warning: Failed to fetch image {clean_url[:60]}: {e}")
                img = None

        if img is None:
            # High-end placeholder
            img = Image.new("RGBA", (target_w, target_h), (28, 36, 56, 255))
            draw = ImageDraw.Draw(img)

            for x in range(0, target_w, 40):
                draw.line([(x, 0), (x, target_h)], fill=(40, 50, 75, 255), width=1)
            for y in range(0, target_h, 40):
                draw.line([(0, y), (target_w, y)], fill=(40, 50, 75, 255), width=1)

            cx, cy = target_w // 2, target_h // 2
            r = min(target_w, target_h) // 4
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(45, 58, 88, 255), outline=(91, 95, 239, 255), width=3)

            placeholder_font = self.get_font(int(size[0] * 0.05), bold=True)
            text = "PRODUCT IMAGE"
            bbox = draw.textbbox((0, 0), text, font=placeholder_font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text((cx - tw // 2, cy - th // 2), text, fill=(220, 225, 240, 255), font=placeholder_font)

        if radius > 0:
            mask = Image.new("L", (target_w, target_h), 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.rounded_rectangle([(0, 0), (target_w, target_h)], radius=radius, fill=255)
            img.putalpha(mask)

        return img

    def sanitize_brand(self, data: Dict[str, Any]) -> str:
        raw_brand = (data.get("brand") or "").strip()
        if raw_brand.upper() in ("NO BRAND", "NOBRAND", "NONE", "NULL", "UNDEFINED", "STORE BRAND", "BRAND", ""):
            return ""
        return raw_brand.upper()

    def draw_brand_header(
        self,
        img: Image.Image,
        draw: ImageDraw.ImageDraw,
        data: Dict[str, Any],
        pos: Tuple[int, int],
        max_logo_size: Tuple[int, int],
        text_color: Tuple[int, int, int],
        badge_bg: Optional[Tuple[int, int, int]] = None,
        prefix: str = "",
        font_size: int = 26,
        fallback_badge: Optional[str] = None,
        fallback_bg: Optional[Tuple[int, int, int]] = None,
        fallback_text_color: Optional[Tuple[int, int, int]] = None
    ):
        """
        Renders the Brand Kit logo (with clean subtle pill backing for contrast) or brand name badge/text,
        respecting the 'brand' layer visibility toggle.
        """
        if not self.is_layer_visible(data, "brand"):
            return

        logo_img = self.fetch_logo_image(data.get("logo_url"), max_size=max_logo_size)
        if logo_img is not None:
            lw, lh = logo_img.size
            pad = 10
            pill_box = (pos[0], pos[1], pos[0] + lw + pad * 2, pos[1] + lh + pad * 2)
            self.draw_rounded_rect(draw, pill_box, radius=12, fill=(255, 255, 255, 235))
            img.paste(logo_img, (pos[0] + pad, pos[1] + pad), logo_img)
            return

        brand = self.sanitize_brand(data)
        if brand:
            b_font = self.get_headline_font(data, font_size)
            if badge_bg is not None:
                self.draw_badge(draw, f"{prefix}{brand}", pos, b_font, badge_bg, text_color)
            else:
                draw.text(pos, f"{prefix}{brand}", fill=text_color, font=b_font)
        elif fallback_badge:
            b_font = self.get_headline_font(data, font_size)
            self.draw_badge(
                draw,
                fallback_badge,
                pos,
                b_font,
                fallback_bg or badge_bg or (45, 58, 92),
                fallback_text_color or text_color,
                padding=(18, 8)
            )

    # ----------------- Drawing Helpers -----------------
    def draw_rounded_rect(self, draw: ImageDraw.ImageDraw, box: Tuple[int, int, int, int], radius: int, fill: Tuple[int, ...], outline: Optional[Tuple[int, ...]] = None, width: int = 1):
        draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

    def draw_badge(self, draw: ImageDraw.ImageDraw, text: str, pos: Tuple[int, int], font: ImageFont.ImageFont, bg_color: Tuple[int, int, int], text_color: Tuple[int, int, int], padding: Tuple[int, int] = (16, 8), radius: int = 999):
        bbox = draw.textbbox((0, 0), text.upper(), font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        box = (
            pos[0],
            pos[1],
            pos[0] + text_w + padding[0] * 2,
            pos[1] + text_h + padding[1] * 2
        )
        self.draw_rounded_rect(draw, box, radius=radius, fill=bg_color)
        draw.text((pos[0] + padding[0], pos[1] + padding[1] - bbox[1] // 2), text.upper(), fill=text_color, font=font)
        return box

    def draw_button(self, draw: ImageDraw.ImageDraw, text: str, pos: Tuple[int, int], font: ImageFont.ImageFont, bg_color: Tuple[int, int, int], text_color: Tuple[int, int, int], padding: Tuple[int, int] = (36, 18), radius: int = 14) -> Tuple[int, int, int, int]:
        bbox = draw.textbbox((0, 0), text.upper(), font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        arrow_space = 24
        box = (
            pos[0],
            pos[1],
            pos[0] + text_w + padding[0] * 2 + arrow_space,
            pos[1] + text_h + padding[1] * 2
        )
        self.draw_rounded_rect(draw, box, radius=radius, fill=bg_color)

        text_x = pos[0] + padding[0]
        text_y = pos[1] + padding[1] - bbox[1] // 2
        draw.text((text_x, text_y), text.upper(), fill=text_color, font=font)

        # Arrow icon ->
        ax = text_x + text_w + 12
        ay = pos[1] + (box[3] - box[1]) // 2
        draw.line([(ax, ay), (ax + 10, ay)], fill=text_color, width=3)
        draw.line([(ax + 6, ay - 4), (ax + 10, ay), (ax + 6, ay + 4)], fill=text_color, width=3)

        return box

    def draw_wrapped_text(self, draw: ImageDraw.ImageDraw, text: str, pos: Tuple[int, int], max_width: int, font: ImageFont.ImageFont, fill: Tuple[int, int, int], line_spacing: int = 10, max_lines: int = 4) -> int:
        """
        Wraps text to stay within max_width. Returns the bottom Y coordinate.
        """
        words = text.split()
        if not words:
            return pos[1]

        lines = []
        current_line = []

        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if (bbox[2] - bbox[0]) <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
                    current_line = []

            if len(lines) >= max_lines:
                break

        if current_line and len(lines) < max_lines:
            lines.append(" ".join(current_line))

        y = pos[1]
        for idx, line in enumerate(lines):
            if idx == max_lines - 1 and len(words) > sum(len(l.split()) for l in lines):
                if not line.endswith("..."):
                    line = line.rstrip(".,! ") + "..."
            draw.text((pos[0], y), line, fill=fill, font=font)
            bbox = draw.textbbox((0, 0), line, font=font)
            line_height = bbox[3] - bbox[1]
            y += line_height + line_spacing

        return y

    def draw_price_badge(self, draw: ImageDraw.ImageDraw, price: str, pos: Tuple[int, int], font: ImageFont.ImageFont, bg_color: Tuple[int, int, int] = (240, 255, 107), text_color: Tuple[int, int, int] = (16, 24, 40)) -> Tuple[int, int, int, int]:
        clean_price = self.clean_price_text(price)
        bbox = draw.textbbox((0, 0), clean_price, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad_x, pad_y = 20, 10
        box = (pos[0], pos[1], pos[0] + tw + pad_x * 2, pos[1] + th + pad_y * 2)
        self.draw_rounded_rect(draw, box, radius=999, fill=bg_color)
        draw.text((pos[0] + pad_x, pos[1] + pad_y - bbox[1] // 2), clean_price, fill=text_color, font=font)
        return box

    # ----------------- Advanced Designer Primitives -----------------
    def clean_price_text(self, price: Any) -> str:
        clean_price = str(price).strip()
        if clean_price.startswith('$'):
            clean_price = 'Rs. ' + clean_price[1:].strip()
        elif clean_price and not any(clean_price.lower().startswith(cur) for cur in ('rs', 'pkr', '\u20a8')):
            clean_price = f"Rs. {clean_price}"
        return clean_price

    def paste_soft_shadow(
        self,
        base_img: Image.Image,
        box: Tuple[int, int, int, int],
        radius: int = 24,
        blur: int = 24,
        offset: Tuple[int, int] = (0, 14),
        alpha: int = 120,
        color: Tuple[int, int, int] = (0, 0, 0)
    ):
        pad = blur * 2
        w = max(1, (box[2] - box[0]) + pad * 2)
        h = max(1, (box[3] - box[1]) + pad * 2)
        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle([pad, pad, w - pad, h - pad], radius=radius, fill=(*color, alpha))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=blur))
        base_img.alpha_composite(shadow, (box[0] - pad + offset[0], box[1] - pad + offset[1]))

    def draw_dot_grid(
        self,
        draw: ImageDraw.ImageDraw,
        width: int,
        height: int,
        spacing: int = 36,
        dot_radius: int = 2,
        fill: Tuple[int, ...] = (255, 255, 255, 22),
        area: Optional[Tuple[int, int, int, int]] = None
    ):
        x0, y0, x1, y1 = area if area else (0, 0, width, height)
        for y in range(y0 + spacing // 2, y1, spacing):
            for x in range(x0 + spacing // 2, x1, spacing):
                draw.ellipse([x - dot_radius, y - dot_radius, x + dot_radius, y + dot_radius], fill=fill)

    def fetch_raw_fitted_image(self, image_url: Optional[str], size: Tuple[int, int]) -> Image.Image:
        return self.fetch_product_image(image_url, size, radius=0)

    def apply_arch_mask(self, img: Image.Image) -> Image.Image:
        w, h = img.size
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        arch_r = w // 2
        md.ellipse([0, 0, w, arch_r * 2], fill=255)
        md.rectangle([0, arch_r, w, h], fill=255)
        out = img.convert("RGBA")
        out.putalpha(mask)
        return out

    def apply_circle_mask(self, img: Image.Image) -> Image.Image:
        w, h = img.size
        side = min(w, h)
        # Center crop to square
        left = (w - side) // 2
        top = (h - side) // 2
        sq = img.convert("RGBA").crop((left, top, left + side, top + side))
        mask = Image.new("L", (side, side), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([0, 0, side - 1, side - 1], fill=255)
        sq.putalpha(mask)
        return sq

    def apply_parallelogram_mask(self, img: Image.Image, skew: int = 70) -> Image.Image:
        w, h = img.size
        skew = max(10, min(skew, w // 3))
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        md.polygon([(skew, 0), (w, 0), (w - skew, h), (0, h)], fill=255)
        out = img.convert("RGBA")
        out.putalpha(mask)
        return out

    def draw_dashed_circle(
        self,
        draw: ImageDraw.ImageDraw,
        center: Tuple[int, int],
        radius: int,
        fill: Tuple[int, ...],
        width: int = 3,
        segments: int = 36,
        duty: float = 0.55
    ):
        cx, cy = center
        box = [cx - radius, cy - radius, cx + radius, cy + radius]
        step = 360.0 / segments
        for i in range(segments):
            start = i * step
            end = start + step * duty
            draw.arc(box, start=start, end=end, fill=fill, width=width)

    def draw_starburst(
        self,
        draw: ImageDraw.ImageDraw,
        center: Tuple[int, int],
        outer_r: int,
        inner_r: int,
        points: int = 16,
        fill: Tuple[int, ...] = (240, 255, 107),
        outline: Optional[Tuple[int, ...]] = None,
        outline_width: int = 0
    ):
        cx, cy = center
        coords = []
        for i in range(points * 2):
            angle = (math.pi * i) / points - math.pi / 2
            r = outer_r if i % 2 == 0 else inner_r
            coords.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        draw.polygon(coords, fill=fill, outline=outline)
        if outline and outline_width > 1:
            draw.line(coords + [coords[0]], fill=outline, width=outline_width)

    def measure_tracked_text(self, draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, tracking: int = 4) -> int:
        if not text:
            return 0
        total = 0
        for i, ch in enumerate(text):
            bbox = draw.textbbox((0, 0), ch, font=font)
            total += (bbox[2] - bbox[0]) + (tracking if i < len(text) - 1 else 0)
        return total

    def draw_tracked_text(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        pos: Tuple[int, int],
        font: ImageFont.ImageFont,
        fill: Tuple[int, ...],
        tracking: int = 4,
        align: str = "left"
    ) -> int:
        tw = self.measure_tracked_text(draw, text, font, tracking)
        x = pos[0]
        if align == "center":
            x = pos[0] - tw // 2
        elif align == "right":
            x = pos[0] - tw
        y = pos[1]
        for ch in text:
            draw.text((x, y), ch, fill=fill, font=font)
            bbox = draw.textbbox((0, 0), ch, font=font)
            x += (bbox[2] - bbox[0]) + tracking
        return tw

    def draw_wrapped_text_centered(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        center_x: int,
        top_y: int,
        max_width: int,
        font: ImageFont.ImageFont,
        fill: Tuple[int, ...],
        line_spacing: int = 10,
        max_lines: int = 3
    ) -> int:
        words = text.split()
        if not words:
            return top_y
        lines = []
        current = []
        for word in words:
            test = " ".join(current + [word])
            bbox = draw.textbbox((0, 0), test, font=font)
            if (bbox[2] - bbox[0]) <= max_width:
                current.append(word)
            else:
                if current:
                    lines.append(" ".join(current))
                    current = [word]
                else:
                    lines.append(word)
                    current = []
            if len(lines) >= max_lines:
                break
        if current and len(lines) < max_lines:
            lines.append(" ".join(current))

        y = top_y
        for idx, line in enumerate(lines):
            if idx == max_lines - 1 and len(words) > sum(len(l.split()) for l in lines):
                if not line.endswith("..."):
                    line = line.rstrip(".,! ") + "..."
            bbox = draw.textbbox((0, 0), line, font=font)
            lw = bbox[2] - bbox[0]
            lh = bbox[3] - bbox[1]
            draw.text((center_x - lw // 2, y), line, fill=fill, font=font)
            y += lh + line_spacing
        return y

    def draw_skewed_button(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        pos: Tuple[int, int],
        font: ImageFont.ImageFont,
        bg_color: Tuple[int, ...],
        text_color: Tuple[int, ...],
        padding: Tuple[int, int] = (34, 16),
        skew: int = 16
    ) -> Tuple[int, int, int, int]:
        label = text.upper()
        bbox = draw.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x, y = pos
        w = tw + padding[0] * 2 + skew
        h = th + padding[1] * 2
        draw.polygon([(x + skew, y), (x + w, y), (x + w - skew, y + h), (x, y + h)], fill=bg_color)
        tx = x + (w - tw) // 2
        ty = y + (h - th) // 2 - bbox[1] // 2 - 2
        draw.text((tx, ty), label, fill=text_color, font=font)
        return (x, y, x + w, y + h)

    def draw_pill_chip(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        pos: Tuple[int, int],
        font: ImageFont.ImageFont,
        bg_color: Tuple[int, ...],
        text_color: Tuple[int, ...],
        outline: Optional[Tuple[int, ...]] = None,
        outline_width: int = 1,
        padding: Tuple[int, int] = (18, 9),
        radius: int = 999
    ) -> Tuple[int, int, int, int]:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        box = (pos[0], pos[1], pos[0] + tw + padding[0] * 2, pos[1] + th + padding[1] * 2)
        self.draw_rounded_rect(draw, box, radius=radius, fill=bg_color, outline=outline, width=outline_width)
        draw.text((pos[0] + padding[0], pos[1] + padding[1] - bbox[1] // 2), text, fill=text_color, font=font)
        return box

    def draw_corner_ticks(
        self,
        draw: ImageDraw.ImageDraw,
        box: Tuple[int, int, int, int],
        length: int = 24,
        color: Tuple[int, ...] = (180, 170, 155),
        width: int = 2
    ):
        x0, y0, x1, y1 = box
        # Top-left
        draw.line([(x0, y0 + length), (x0, y0), (x0 + length, y0)], fill=color, width=width)
        # Top-right
        draw.line([(x1 - length, y0), (x1, y0), (x1, y0 + length)], fill=color, width=width)
        # Bottom-left
        draw.line([(x0, y1 - length), (x0, y1), (x0 + length, y1)], fill=color, width=width)
        # Bottom-right
        draw.line([(x1 - length, y1), (x1, y1), (x1, y1 - length)], fill=color, width=width)
