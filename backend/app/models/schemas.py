from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# ----------------- Scraper Schemas -----------------
class ScrapeRequest(BaseModel):
    product_url: str = Field(..., description="The URL of the product page to scrape")

class ScrapedProduct(BaseModel):
    product_url: str
    product_name: str
    brand: Optional[str] = ""
    price: Optional[str] = ""
    product_description: str
    product_features: List[str] = Field(default_factory=list)
    product_images: List[str] = Field(default_factory=list)
    target_audience: Optional[str] = ""
    scrape_status: str = Field("success", description="Status: 'success', 'fallback', or 'error'")
    message: Optional[str] = None

# ----------------- AI Copy Generation Schemas -----------------
class AdCopyRequest(BaseModel):
    product_name: str
    product_description: str
    product_features: List[str] = Field(default_factory=list)
    brand: Optional[str] = ""
    price: Optional[str] = ""
    target_audience: Optional[str] = ""
    brand_tone: Optional[str] = "Confident & modern"
    language: Optional[str] = "English (US)"
    creativity: Optional[float] = 0.7
    call_to_action: Optional[str] = "Shop Now"
    num_variations: Optional[int] = 10

class AdCopyVariation(BaseModel):
    id: int
    angle: str
    headline: str
    body: str
    cta: str
    supporting_text: Optional[str] = ""

class AdCopyResponse(BaseModel):
    success: bool
    variations: List[AdCopyVariation]
    model_used: str
    product_name: str
    message: Optional[str] = None

# ----------------- Banner Generation Schemas -----------------
class BannerDimensions(BaseModel):
    width: int
    height: int
    aspect_ratio: str
    label: str

SUPPORTED_DIMENSIONS: Dict[str, BannerDimensions] = {
    "1080x1080": BannerDimensions(width=1080, height=1080, aspect_ratio="1:1", label="Instagram Square (1:1)"),
    "1080x1920": BannerDimensions(width=1080, height=1920, aspect_ratio="9:16", label="Instagram / TikTok Story (9:16)"),
    "1080x1350": BannerDimensions(width=1080, height=1350, aspect_ratio="4:5", label="Instagram Portrait (4:5)"),
    "1200x630": BannerDimensions(width=1200, height=630, aspect_ratio="1.91:1", label="Facebook / Twitter Feed (16:9)")
}

class BannerGenerateRequest(BaseModel):
    product_name: str
    product_description: Optional[str] = ""
    product_image: Optional[str] = ""
    product_features: Optional[List[str]] = Field(default_factory=list)
    headline: str
    body: Optional[str] = ""
    cta: Optional[str] = "Shop Now"
    price: Optional[str] = None
    brand: Optional[str] = ""
    template_id: str = Field(..., description="Template ID: 'product_focus', 'promotional', 'modern_social', 'minimal_chic', 'bold_motion', 'fresh_gourmet'")
    format: Optional[str] = Field("1080x1080", description="Banner dimensions: '1080x1080', '1080x1920', etc.")
    theme_color: Optional[str] = "navy"
    logo_url: Optional[str] = None
    headline_font: Optional[str] = None
    body_font: Optional[str] = None
    custom_colors: Optional[List[str]] = None
    hidden_layers: Optional[List[str]] = Field(default_factory=list, description="Layers to hide: 'headline', 'image', 'cta', 'background', 'brand'")

class BannerMetadata(BaseModel):
    banner_id: str
    template_id: str
    format: str
    width: int
    height: int
    aspect_ratio: str
    file_format: str
    file_size_bytes: int
    created_at: str
    engine_used: Optional[str] = "pillow_template"
    model_used: Optional[str] = None

class BannerGenerateResponse(BaseModel):
    success: bool
    banner_id: str
    image_url: str
    image_base64: Optional[str] = None
    template_id: str
    dimensions: Dict[str, Any]
    metadata: BannerMetadata
    generation_status: str = "completed"
    engine_used: Optional[str] = "pillow_template"
    model_used: Optional[str] = None
    message: Optional[str] = None

class MultiBannerGenerateRequest(BaseModel):
    product_name: str
    product_image: Optional[str] = ""
    ad_copies: List[AdCopyVariation]
    template_ids: List[str] = Field(default_factory=lambda: ["product_focus", "promotional", "modern_social"])
    formats: List[str] = Field(default_factory=lambda: ["1080x1080", "1080x1920"])
    price: Optional[str] = None
    brand: Optional[str] = ""

class MultiBannerGenerateResponse(BaseModel):
    success: bool
    total_generated: int
    banners: List[BannerGenerateResponse]

# ----------------- Template Info Schema -----------------
class TemplateInfo(BaseModel):
    id: str
    name: str
    description: str
    category: str
    preview_placeholder_color: str
    preview_image: str
    platforms: List[str]
    ratios: List[str]
    supported_formats: List[str]

# ----------------- Projects Schemas -----------------
class ProjectCreate(BaseModel):
    name: str
    product_url: Optional[str] = ""
    product_name: str
    brand: Optional[str] = ""
    price: Optional[str] = ""
    product_description: Optional[str] = ""
    product_features: Optional[List[str]] = Field(default_factory=list)
    product_images: Optional[List[str]] = Field(default_factory=list)
    selected_image: Optional[str] = ""
    target_audience: Optional[str] = ""
    brand_tone: Optional[str] = "Confident & modern"
    generated_copies: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    selected_copy_index: Optional[int] = 0
    selected_template_id: Optional[str] = "product_focus"
    selected_format: Optional[str] = "1080x1080"
    banner_id: Optional[str] = ""
    banner_url: Optional[str] = ""
    banner_base64: Optional[str] = ""
    status: Optional[str] = "Ready"

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    product_name: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[str] = None
    product_description: Optional[str] = None
    product_features: Optional[List[str]] = None
    product_images: Optional[List[str]] = None
    selected_image: Optional[str] = None
    target_audience: Optional[str] = None
    brand_tone: Optional[str] = None
    generated_copies: Optional[List[Dict[str, Any]]] = None
    selected_copy_index: Optional[int] = None
    selected_template_id: Optional[str] = None
    selected_format: Optional[str] = None
    banner_id: Optional[str] = None
    banner_url: Optional[str] = None
    banner_base64: Optional[str] = None
    status: Optional[str] = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    product_url: str
    product_name: str
    brand: str
    price: str
    product_description: str
    product_features: List[str]
    product_images: List[str]
    selected_image: str
    target_audience: str
    brand_tone: str
    generated_copies: List[Dict[str, Any]]
    selected_copy_index: int
    selected_template_id: str
    selected_format: str
    banner_id: str
    banner_url: str
    banner_base64: str
    status: str
    downloads_count: int
    created_at: str
    updated_at: str

# ----------------- Brand Kit Schemas -----------------
class BrandKitUpdate(BaseModel):
    brand_name: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    colors: Optional[List[str]] = None
    headline_font: Optional[str] = None
    body_font: Optional[str] = None
    default_cta: Optional[str] = None

class BrandKitResponse(BaseModel):
    id: str
    brand_name: str
    website: str
    logo_url: str
    colors: List[str]
    headline_font: str
    body_font: str
    default_cta: str
    updated_at: str

# ----------------- Settings Schemas -----------------
class SettingsUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    avatar_url: Optional[str] = None
    default_tone: Optional[str] = None
    default_language: Optional[str] = None
    default_format: Optional[str] = None
    default_template: Optional[str] = None
    notify_product_updates: Optional[bool] = None
    notify_generation_complete: Optional[bool] = None

class SettingsResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    role: str
    avatar_url: str
    default_tone: str
    default_language: str
    default_format: str
    default_template: str
    notify_product_updates: bool
    notify_generation_complete: bool
    updated_at: str

# ----------------- Notifications Schemas -----------------
class NotificationResponse(BaseModel):
    id: str
    type: str
    title: str
    message: str
    read: bool
    link: Optional[str] = None
    created_at: str

# ----------------- Analytics & Dashboard Schemas -----------------
class DashboardStatsResponse(BaseModel):
    total_projects: int
    ads_generated: int
    total_downloads: int
    monthly_usage_current: int
    monthly_usage_limit: int
    recent_projects: List[ProjectResponse]

# ----------------- Auth Schemas -----------------
class SignupRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=6, max_length=128)
    role: Optional[str] = "Marketing Manager"

class LoginRequest(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str
    role: str
    avatar_url: str
    created_at: str

class AuthResponse(BaseModel):
    success: bool
    token: str
    user: UserResponse
    message: Optional[str] = None

# ----------------- Batch & Admin Schemas -----------------
class BatchProjectIdsRequest(BaseModel):
    project_ids: List[str] = Field(..., min_length=1)

class BatchStatusUpdateRequest(BaseModel):
    project_ids: List[str] = Field(..., min_length=1)
    status: str = Field(..., min_length=2, max_length=40)

class AdminUserRoleUpdate(BaseModel):
    role: str = Field(..., min_length=2, max_length=60)

# ----------------- Billing / Stripe Schemas -----------------
class CheckoutSessionRequest(BaseModel):
    plan: str = Field("premium", description="Target plan: 'premium'")
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None

class VerifySessionRequest(BaseModel):
    session_id: str = Field(..., min_length=4)

# ----------------- Unified Error Response -----------------
class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    error: ErrorDetail
