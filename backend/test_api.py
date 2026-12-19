import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from app.main import root, health_check
from app.api.banners import list_templates, list_formats, generate_banner
from app.api.scraper import scrape_product_endpoint
from app.api.copy_generation import generate_copy_endpoint
from app.api.pipeline import run_end_to_end_pipeline, PipelineRunRequest
from app.models.schemas import ScrapeRequest, AdCopyRequest, BannerGenerateRequest

def test_endpoints():
    print("\n--- Testing API Endpoints (Direct Router Invocation) ---")
    
    # 1. Root & Health
    r = root()
    assert r["status"] == "operational"
    print("[PASS] GET / -> 200 OK (operational)")

    h = health_check()
    assert h["status"] == "healthy"
    print("[PASS] GET /api/health -> 200 OK (healthy)")

    # 2. Templates
    templates = list_templates()
    assert len(templates) >= 3
    print(f"[PASS] GET /api/banners/templates -> 200 OK ({len(templates)} templates: {[t.id for t in templates]})")

    # 3. Formats
    formats = list_formats()
    assert len(formats) >= 2
    print(f"[PASS] GET /api/banners/formats -> 200 OK ({len(formats)} formats: {[f['format'] for f in formats]})")

    # 4. Scrape
    product = scrape_product_endpoint(ScrapeRequest(product_url="https://auralabs.com/products/aura-pro"))
    assert product.product_name
    print(f"[PASS] POST /api/products/scrape -> 200 OK ({product.product_name})")

    # 5. Copy Generation
    copies = generate_copy_endpoint(AdCopyRequest(
        product_name=product.product_name,
        product_description=product.product_description,
        product_features=product.product_features,
        brand=product.brand,
        price=product.price
    ))
    assert len(copies.variations) == 10
    print(f"[PASS] POST /api/copy/generate -> 200 OK (10 variations generated via {copies.model_used})")

    # 6. Banner Generation
    top_copy = copies.variations[0]
    banner = generate_banner(BannerGenerateRequest(
        product_name=product.product_name,
        product_image=product.product_images[0] if product.product_images else "",
        headline=top_copy.headline,
        body=top_copy.body,
        cta=top_copy.cta,
        price=product.price,
        template_id="product_focus",
        format="1080x1080"
    ))
    assert banner.success is True
    assert banner.banner_id
    assert banner.image_base64.startswith("data:image/png;base64,")
    print(f"[PASS] POST /api/banners/generate -> 200 OK (Banner ID: {banner.banner_id}, Format: {banner.metadata.format})")

    # 7. Pipeline End-to-End
    pipe = run_end_to_end_pipeline(PipelineRunRequest(
        product_url="https://auralabs.com/products/aura-pro",
        template_id="modern_social",
        format="1080x1920"
    ))
    assert pipe.success is True
    assert pipe.banner.dimensions["width"] == 1080 and pipe.banner.dimensions["height"] == 1920
    print(f"[PASS] POST /api/pipeline/run -> 200 OK ({pipe.execution_summary})")

    print("\nALL FASTAPI API ROUTE ENDPOINTS VERIFIED AND PASSING!\n")

if __name__ == "__main__":
    test_endpoints()
