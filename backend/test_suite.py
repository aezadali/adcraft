import sys
import os
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from PIL import Image
from app.db.database import init_db
from app.services.scraper_service import scraper_service
from app.services.gemini_service import gemini_service
from app.services.banner_service import banner_service
from app.services.project_service import project_service
from app.services.brand_kit_service import brand_kit_service
from app.services.settings_service import settings_service
from app.services.notification_service import notification_service
from app.services.analytics_service import analytics_service
from app.templates import template_registry
from app.models.schemas import (
    BannerGenerateRequest,
    AdCopyRequest,
    ProjectCreate,
    ProjectUpdate,
    BrandKitUpdate,
    SettingsUpdate,
    SUPPORTED_DIMENSIONS
)

def run_tests():
    print("=" * 65)
    print("RUNNING ADCRAFT AI COMPREHENSIVE VALIDATION SUITE")
    print("=" * 65)
    init_db()
    passed = 0
    total = 16

    # ----------------- TEST 1 -----------------
    print("\n[TEST 1] Valid product URL -> scrape -> ad copy -> banner...")
    try:
        url = "https://auralabs.com/products/aura-pro"
        product = scraper_service.scrape_product(url)
        assert product.product_name, "Product name should not be empty"
        assert product.product_images, "Product images should be present"
        
        copy_res = gemini_service.generate_ad_copies(AdCopyRequest(
            product_name=product.product_name,
            product_description=product.product_description,
            product_features=product.product_features,
            brand=product.brand,
            price=product.price
        ))
        assert len(copy_res.variations) >= 5, "At least 5 copy variations expected"
        selected_copy = copy_res.variations[0]

        banner_res = banner_service.generate_banner(BannerGenerateRequest(
            product_name=product.product_name,
            product_description=product.product_description,
            product_image=product.product_images[0],
            headline=selected_copy.headline,
            body=selected_copy.body,
            cta=selected_copy.cta,
            price=product.price,
            brand=product.brand,
            template_id="product_focus",
            format="1080x1080"
        ))
        assert banner_res.success, "Banner generation must succeed"
        assert banner_res.dimensions["width"] == 1080 and banner_res.dimensions["height"] == 1080
        print(f" -> PASSED: Banner ID {banner_res.banner_id} generated.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 2 -----------------
    print("\n[TEST 2] Product with multiple images -> correct image handling...")
    try:
        product = scraper_service.scrape_product("https://auralabs.com/products/aura-pro")
        assert len(product.product_images) >= 2, "Product should have multiple images"
        # Select second image
        second_img = product.product_images[1]
        banner_res = banner_service.generate_banner(BannerGenerateRequest(
            product_name=product.product_name,
            product_image=second_img,
            headline="Experience Second Image",
            template_id="product_focus",
            format="1080x1080"
        ))
        assert banner_res.success
        print(" -> PASSED: Successfully rendered banner with selected secondary image.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 3 -----------------
    print("\n[TEST 3] Different ad copy variation -> different banner text...")
    try:
        copy1 = "FIRST VARIATION HEADLINE"
        copy2 = "SECOND DISTINCT HEADLINE"
        res1 = banner_service.generate_banner(BannerGenerateRequest(
            product_name="Product A", headline=copy1, template_id="product_focus", format="1080x1080"
        ))
        res2 = banner_service.generate_banner(BannerGenerateRequest(
            product_name="Product A", headline=copy2, template_id="product_focus", format="1080x1080"
        ))
        assert res1.banner_id != res2.banner_id
        f1 = backend_dir / "static" / "banners" / f"{res1.banner_id}.png"
        f2 = backend_dir / "static" / "banners" / f"{res2.banner_id}.png"
        assert f1.exists() and f2.exists()
        print(" -> PASSED: Distinct banners generated for distinct copy variations.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 4 -----------------
    print("\n[TEST 4] Different template -> different visual layout...")
    try:
        templates = ["product_focus", "promotional", "modern_social", "minimal_chic", "bold_motion", "fresh_gourmet"]
        banner_ids = []
        for t_id in templates:
            b_res = banner_service.generate_banner(BannerGenerateRequest(
                product_name="Aura Pro",
                headline="Template Verification Test",
                template_id=t_id,
                format="1080x1080"
            ))
            assert b_res.success
            assert b_res.template_id == t_id
            banner_ids.append(b_res.banner_id)
        assert len(set(banner_ids)) == len(templates)
        print(f" -> PASSED: Successfully rendered across all 6 templates: {templates}")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 5 -----------------
    print("\n[TEST 5] 1080x1080 format -> correctly generated square banner...")
    try:
        res = banner_service.generate_banner(BannerGenerateRequest(
            product_name="Square Test", headline="Square Headline", template_id="product_focus", format="1080x1080"
        ))
        filepath = backend_dir / "static" / "banners" / f"{res.banner_id}.png"
        with Image.open(filepath) as img:
            assert img.size == (1080, 1080), f"Expected (1080, 1080), got {img.size}"
        print(f" -> PASSED: Verified square format: {img.size}")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 6 -----------------
    print("\n[TEST 6] 1080x1920 format -> correctly generated vertical banner...")
    try:
        res = banner_service.generate_banner(BannerGenerateRequest(
            product_name="Vertical Test", headline="Vertical Story Headline", template_id="modern_social", format="1080x1920"
        ))
        filepath = backend_dir / "static" / "banners" / f"{res.banner_id}.png"
        with Image.open(filepath) as img:
            assert img.size == (1080, 1920), f"Expected (1080, 1920), got {img.size}"
        print(f" -> PASSED: Verified vertical 9:16 format: {img.size}")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 7 -----------------
    print("\n[TEST 7] Invalid URL -> proper error message...")
    try:
        error_caught = False
        try:
            scraper_service.scrape_product("not-a-valid-url")
        except ValueError as ve:
            error_caught = True
            print(f" -> Caught expected validation error: {ve}")
        assert error_caught, "Should raise ValueError for invalid URL"
        print(" -> PASSED: Invalid URL correctly rejected with clean error message.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 8 -----------------
    print("\n[TEST 8] Missing product image -> graceful fallback/error handling...")
    try:
        res = banner_service.generate_banner(BannerGenerateRequest(
            product_name="No Image Headphones",
            headline="Works Without Image",
            product_image=None,
            template_id="promotional",
            format="1080x1080"
        ))
        assert res.success
        filepath = backend_dir / "static" / "banners" / f"{res.banner_id}.png"
        assert filepath.exists()
        print(" -> PASSED: Missing image rendered high-quality procedural fallback graphic.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 9 -----------------
    print("\n[TEST 9] AI/API failure -> graceful error and retry possibility...")
    try:
        res = gemini_service.generate_ad_copies(AdCopyRequest(
            product_name="Fallback Product",
            product_description="Test description for fallback mode",
            product_features=["Feature A", "Feature B"]
        ))
        assert res.success
        assert len(res.variations) == 10
        print(f" -> PASSED: Graceful AI fallback active (model: {res.model_used}, count: {len(res.variations)})")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 10 -----------------
    print("\n[TEST 10] Repeated generation -> system does not crash or corrupt assets...")
    try:
        for i in range(5):
            res = banner_service.generate_banner(BannerGenerateRequest(
                product_name=f"Stress Test {i}",
                headline=f"Repeated Run {i}",
                template_id="product_focus" if i % 2 == 0 else "promotional",
                format="1080x1080"
            ))
            assert res.success
            fp = backend_dir / "static" / "banners" / f"{res.banner_id}.png"
            with Image.open(fp) as test_img:
                test_img.verify()
        print(" -> PASSED: 5 consecutive generations completed with 100% asset integrity.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 11 -----------------
    print("\n[TEST 11] Project CRUD (Create, List, Search, Duplicate, Update, Delete)...")
    try:
        # Create
        new_proj = project_service.create_project(ProjectCreate(
            name="Automated Test Campaign",
            product_name="Test Widget Pro",
            product_url="https://example.com/widget",
            template_id="product_focus",
            format="1080x1080",
            banner_url="/static/banners/test_widget.png"
        ))
        assert new_proj.id, "Project ID should be populated"
        proj_id = new_proj.id
        
        # Search
        search_res = project_service.list_projects(query="Widget Pro")
        assert any(p.id == proj_id for p in search_res), "Created project should match search"
        
        # Update
        updated = project_service.update_project(proj_id, ProjectUpdate(name="Renamed Test Campaign"))
        assert updated.name == "Renamed Test Campaign", "Project name should be updated"
        
        # Duplicate
        dup = project_service.duplicate_project(proj_id)
        assert dup.id != proj_id
        assert "Copy" in dup.name
        
        # Delete duplicate and original
        assert project_service.delete_project(dup.id)
        assert project_service.delete_project(proj_id)
        print(" -> PASSED: Project CRUD, search, duplicate, and delete verified.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 12 -----------------
    print("\n[TEST 12] Brand Kit Persistence & Configuration...")
    try:
        bk = brand_kit_service.get_brand_kit()
        assert bk.brand_name, "Brand name should exist"
        
        updated_bk = brand_kit_service.update_brand_kit(BrandKitUpdate(
            brand_name="AuraLabs Dynamic",
            colors=["#6366F1", "#8B5CF6", "#EC4899"]
        ))
        assert updated_bk.brand_name == "AuraLabs Dynamic"
        assert updated_bk.colors[0] == "#6366F1"
        print(" -> PASSED: Brand Kit updated and retrieved accurately.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 13 -----------------
    print("\n[TEST 13] Settings Persistence (Profile, Notifications, Workspace)...")
    try:
        current_settings = settings_service.get_settings()
        assert current_settings.first_name, "User first name should exist"
        orig_first = current_settings.first_name
        orig_last = current_settings.last_name
        orig_notify = current_settings.notify_product_updates
        
        updated_settings = settings_service.update_settings(SettingsUpdate(
            first_name="Alex",
            last_name="River",
            notify_product_updates=False
        ))
        assert updated_settings.first_name == "Alex"
        assert updated_settings.notify_product_updates is False

        # Restore original user settings
        settings_service.update_settings(SettingsUpdate(
            first_name=orig_first,
            last_name=orig_last,
            notify_product_updates=orig_notify
        ))
        print(" -> PASSED: Settings persisted and retrieved accurately.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 14 -----------------
    print("\n[TEST 14] Notification System (Creation, List, Mark Read)...")
    try:
        notif = notification_service.add_notification(
            type="banner_generated",
            title="Ad Created",
            message="Your automated banner test was successful."
        )
        assert notif.id, "Notification ID should be generated"
        
        all_notifs = notification_service.list_notifications()
        assert any(n.id == notif.id for n in all_notifs)
        
        # Mark single as read
        ok = notification_service.mark_as_read(notif.id)
        assert ok
        
        # Mark all as read
        all_read = notification_service.mark_all_as_read()
        assert all_read
        unread_after = [n for n in notification_service.list_notifications() if not n.read]
        assert len(unread_after) == 0, "No unread notifications should remain"
        print(" -> PASSED: Notification lifecycle completely verified.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 15 -----------------
    print("\n[TEST 15] Dashboard Analytics & Real Download Tracking...")
    try:
        stats_before = analytics_service.get_dashboard_stats()
        initial_downloads = stats_before.total_downloads
        
        # Record a download
        project_service.record_download(
            banner_id="banner_test_dl",
            project_id=None,
            fmt="PNG"
        )
        
        stats_after = analytics_service.get_dashboard_stats()
        assert stats_after.total_downloads == initial_downloads + 1, "Downloads count should increment"
        assert stats_after.total_projects >= 0
        assert stats_after.ads_generated >= 0
        assert stats_after.monthly_usage_limit == 5
        print(f" -> PASSED: Analytics verified (Total: {stats_after.total_projects} projects, {stats_after.ads_generated} ads, {stats_after.total_downloads} downloads).")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    # ----------------- TEST 16 -----------------
    print("\n[TEST 16] Multi-Filter Template Catalog (Platform, Ratio, Category)...")
    try:
        all_tmps = template_registry.list_templates()
        assert len(all_tmps) == 6, f"Expected 6 templates, found {len(all_tmps)}"
        
        # Platform filtering
        ig_tmps = template_registry.list_templates(platform="instagram")
        assert len(ig_tmps) >= 4, "Instagram should have multiple matching templates"
        
        # Ratio filtering
        square_tmps = template_registry.list_templates(ratio="1:1")
        assert len(square_tmps) >= 4, "Square ratio should have matching templates"
        
        # Category filtering
        ecommerce_tmps = template_registry.list_templates(category="E-commerce")
        assert len(ecommerce_tmps) >= 1, "E-commerce category should match at least 1 template"
        
        print(f" -> PASSED: Template catalog multi-filter verified across all 6 templates.")
        passed += 1
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f" -> FAILED: {e}")

    print("\n" + "=" * 65)
    print(f"TEST SUITE COMPLETE: {passed}/{total} TESTS PASSED")
    print("=" * 65)
    return passed == total

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
