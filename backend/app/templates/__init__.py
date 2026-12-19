from typing import Dict, List, Optional
from .base_template import BaseBannerTemplate
from .product_focus import ProductFocusTemplate
from .promotional import PromotionalTemplate
from .modern_social import ModernSocialTemplate
from .minimal_chic import MinimalChicTemplate
from .bold_motion import BoldMotionTemplate
from .fresh_gourmet import FreshGourmetTemplate
from ..models.schemas import TemplateInfo

class TemplateRegistry:
    def __init__(self):
        self._templates: Dict[str, BaseBannerTemplate] = {}
        # Register core & extended templates
        self.register(ProductFocusTemplate())
        self.register(PromotionalTemplate())
        self.register(ModernSocialTemplate())
        self.register(MinimalChicTemplate())
        self.register(BoldMotionTemplate())
        self.register(FreshGourmetTemplate())

    def register(self, template: BaseBannerTemplate):
        self._templates[template.template_id] = template

    def get(self, template_id: str) -> Optional[BaseBannerTemplate]:
        return self._templates.get(template_id)

    def list_all(self, category: Optional[str] = None, platform: Optional[str] = None, ratio: Optional[str] = None, query: Optional[str] = None) -> List[TemplateInfo]:
        categories = {
            "product_focus": "Electronics",
            "promotional": "E-commerce",
            "modern_social": "Lifestyle",
            "minimal_chic": "Fashion",
            "bold_motion": "Lifestyle",
            "fresh_gourmet": "Food"
        }
        colors = {
            "product_focus": "#0B1224",
            "promotional": "#FF4D4D",
            "modern_social": "#D4FF4F",
            "minimal_chic": "#FAF6EF",
            "bold_motion": "#090B10",
            "fresh_gourmet": "#1A3626"
        }
        previews = {
            "product_focus": "/templates/product_focus.png",
            "promotional": "/templates/promotional.png",
            "modern_social": "/templates/modern_social.png",
            "minimal_chic": "/templates/minimal_chic.png",
            "bold_motion": "/templates/bold_motion.png",
            "fresh_gourmet": "/templates/fresh_gourmet.png"
        }
        platforms_map = {
            "product_focus": ["Instagram", "Facebook", "TikTok", "Twitter/X"],
            "promotional": ["Instagram", "Facebook", "TikTok"],
            "modern_social": ["Instagram", "TikTok", "Twitter/X"],
            "minimal_chic": ["Instagram", "Facebook", "TikTok"],
            "bold_motion": ["Instagram", "TikTok", "Twitter/X"],
            "fresh_gourmet": ["Instagram", "Facebook"]
        }
        ratios_map = {
            "product_focus": ["1:1 Square", "9:16 Story", "4:5 Portrait"],
            "promotional": ["1:1 Square", "9:16 Story", "1.91:1 Landscape"],
            "modern_social": ["1:1 Square", "9:16 Story"],
            "minimal_chic": ["1:1 Square", "9:16 Story", "4:5 Portrait"],
            "bold_motion": ["1:1 Square", "9:16 Story"],
            "fresh_gourmet": ["1:1 Square", "9:16 Story", "1.91:1 Landscape"]
        }

        results = []
        for t_id, t in self._templates.items():
            cat = categories.get(t_id, "E-commerce")
            t_platforms = platforms_map.get(t_id, ["Instagram", "Facebook"])
            t_ratios = ratios_map.get(t_id, ["1:1 Square", "9:16 Story"])

            # Filter by category
            if category and category.lower() != "all templates" and category.lower() != "all":
                # Check for special matches like "Beauty" or "Fashion"
                if category.lower() == "beauty" and t_id == "minimal_chic":
                    pass
                elif cat.lower() != category.lower():
                    continue

            # Filter by platform
            if platform and platform.lower() != "all platforms" and platform.lower() != "all":
                if not any(platform.lower() in p.lower() for p in t_platforms):
                    continue

            # Filter by ratio
            if ratio and ratio.lower() != "all ratios" and ratio.lower() != "all":
                if not any(ratio.lower() in r.lower() for r in t_ratios):
                    continue

            # Filter by search query
            if query and query.strip():
                q = query.strip().lower()
                matches = (
                    q in t.name.lower() or
                    q in t.description.lower() or
                    q in cat.lower() or
                    any(q in p.lower() for p in t_platforms)
                )
                if not matches:
                    continue

            results.append(TemplateInfo(
                id=t.template_id,
                name=t.name,
                description=t.description,
                category=cat,
                preview_placeholder_color=colors.get(t_id, "#5B5FEF"),
                preview_image=previews.get(t_id, previews["product_focus"]),
                platforms=t_platforms,
                ratios=t_ratios,
                supported_formats=["1080x1080", "1080x1920", "1080x1350", "1200x630"]
            ))

        return results

    list_templates = list_all

template_registry = TemplateRegistry()

__all__ = [
    "BaseBannerTemplate",
    "ProductFocusTemplate",
    "PromotionalTemplate",
    "ModernSocialTemplate",
    "MinimalChicTemplate",
    "BoldMotionTemplate",
    "FreshGourmetTemplate",
    "template_registry"
]
