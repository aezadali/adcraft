import sys
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402
from app.db.database import get_connection  # noqa: E402
from app.services.security import sanitize_text, validate_safe_external_url  # noqa: E402

client = TestClient(app)


@pytest.fixture()
def tenant_user():
    email = f"pytest_{uuid.uuid4().hex[:8]}@example.com"
    res = client.post(
        "/api/auth/signup",
        json={
            "full_name": "Pytest <b>User</b>",
            "email": email,
            "password": "password123",
            "role": "Marketing Manager",
        },
    )
    assert res.status_code == 201
    data = res.json()
    yield data["user"], data["token"]

    uid = data["user"]["id"]
    conn = get_connection()
    conn.execute("DELETE FROM projects WHERE user_id = ?", (uid,))
    conn.execute("DELETE FROM notifications WHERE user_id = ?", (uid,))
    conn.execute("DELETE FROM brand_kit WHERE id = ?", (uid,))
    conn.execute("DELETE FROM settings WHERE id = ?", (uid,))
    conn.execute("DELETE FROM sessions WHERE user_id = ?", (uid,))
    conn.execute("DELETE FROM users WHERE id = ?", (uid,))
    conn.commit()
    conn.close()


def _admin_headers():
    res = client.post("/api/auth/login", json={"email": "admin@auralabs.com", "password": "admin123"})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['token']}"}, res.json()["user"]["id"]


def test_security_sanitization_and_ssrf():
    cleaned = sanitize_text("<script>alert(1)</script><b>Aura</b> Pro")
    assert "<script>" not in cleaned
    assert "alert(1)" not in cleaned
    assert cleaned == "Aura Pro"

    assert validate_safe_external_url("example.com/product") == "https://example.com/product"
    for bad_url in [
        "http://127.0.0.1:8000/api/health",
        "http://localhost:3000",
        "http://192.168.1.10/admin",
        "http://169.254.169.254/latest/meta-data/",
        "ftp://example.com/file",
    ]:
        with pytest.raises(ValueError):
            validate_safe_external_url(bad_url)


def test_health_root_and_security_headers():
    root = client.get("/")
    assert root.status_code == 200
    assert root.headers.get("X-Content-Type-Options") == "nosniff"
    assert root.headers.get("X-Frame-Options") == "DENY"

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"


def test_auth_lifecycle_and_validation(tenant_user):
    user, token = tenant_user
    assert user["full_name"] == "Pytest User"  # HTML stripped
    assert token.count(".") == 2

    # Duplicate email -> 409
    dup = client.post(
        "/api/auth/signup",
        json={"full_name": "Dup", "email": user["email"], "password": "password123"},
    )
    assert dup.status_code == 409

    # Bad password -> 401
    bad_login = client.post("/api/auth/login", json={"email": user["email"], "password": "wrongpassword"})
    assert bad_login.status_code == 401

    # /me works with valid token
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["id"] == user["id"]

    # Logout revokes session
    out = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert out.status_code == 200
    me_after = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_after.status_code == 401


def test_projects_crud_filters_batch_and_isolation(tenant_user):
    _, token = tenant_user
    headers = {"Authorization": f"Bearer {token}"}

    # Create 2 projects
    p1 = client.post(
        "/api/projects",
        headers=headers,
        json={
            "name": "<script>x</script>Alpha Launch",
            "product_name": "Alpha Watch",
            "brand": "Aura",
            "price": "Rs. 4,999",
            "selected_template_id": "product_focus",
            "status": "Draft",
        },
    )
    p2 = client.post(
        "/api/projects",
        headers=headers,
        json={
            "name": "Beta Drop",
            "product_name": "Beta Shoes",
            "brand": "Aura",
            "price": "Rs. 6,500",
            "selected_template_id": "promotional",
            "status": "Ready",
        },
    )
    assert p1.status_code == 201 and p2.status_code == 201
    id1, id2 = p1.json()["id"], p2.json()["id"]
    assert "<script>" not in p1.json()["name"]

    # Filtering
    ready_list = client.get("/api/projects?status=Ready", headers=headers).json()
    assert [p["id"] for p in ready_list] == [id2]

    tpl_list = client.get("/api/projects?template_id=product_focus", headers=headers).json()
    assert [p["id"] for p in tpl_list] == [id1]

    # Update & Duplicate
    upd = client.patch(f"/api/projects/{id1}", headers=headers, json={"name": "Alpha Launch v2"})
    assert upd.status_code == 200 and upd.json()["name"] == "Alpha Launch v2"

    dup = client.post(f"/api/projects/{id1}/duplicate", headers=headers)
    assert dup.status_code == 201
    id3 = dup.json()["id"]

    # Batch status & batch delete
    batch_stat = client.patch(
        "/api/projects/batch-status",
        headers=headers,
        json={"project_ids": [id1, id3], "status": "Ready"},
    )
    assert batch_stat.status_code == 200 and batch_stat.json()["updated_count"] == 2

    batch_del = client.post(
        "/api/projects/batch-delete",
        headers=headers,
        json={"project_ids": [id1, id2, id3]},
    )
    assert batch_del.status_code == 200 and batch_del.json()["deleted_count"] == 3


def test_brand_kit_settings_notifications_and_analytics(tenant_user):
    _, token = tenant_user
    headers = {"Authorization": f"Bearer {token}"}

    bk = client.get("/api/brand-kit", headers=headers)
    assert bk.status_code == 200
    bk_put = client.put("/api/brand-kit", headers=headers, json={"brand_name": "Test Brand", "default_cta": "Buy Now"})
    assert bk_put.status_code == 200 and bk_put.json()["brand_name"] == "Test Brand"

    st = client.get("/api/settings", headers=headers)
    assert st.status_code == 200
    st_put = client.put("/api/settings", headers=headers, json={"default_tone": "Playful & energetic"})
    assert st_put.status_code == 200 and st_put.json()["default_tone"] == "Playful & energetic"

    notifs = client.get("/api/notifications", headers=headers)
    assert notifs.status_code == 200 and len(notifs.json()) >= 1
    nid = notifs.json()[0]["id"]
    assert client.patch(f"/api/notifications/{nid}/read", headers=headers).status_code == 200
    assert client.post("/api/notifications/read-all", headers=headers).status_code == 200

    dash = client.get("/api/analytics/dashboard", headers=headers)
    assert dash.status_code == 200
    assert "total_projects" in dash.json()


def test_admin_rbac_and_telemetry(tenant_user):
    user, user_token = tenant_user

    # Unauthenticated -> 401
    assert client.get("/api/admin/overview").status_code == 401

    # Non-admin user -> 403 Forbidden
    assert client.get("/api/admin/overview", headers={"Authorization": f"Bearer {user_token}"}).status_code == 403

    # Admin login -> 200
    admin_hdrs, admin_id = _admin_headers()
    ov = client.get("/api/admin/overview", headers=admin_hdrs)
    assert ov.status_code == 200
    body = ov.json()
    assert body["total_users"] >= 2
    assert "template_distribution" in body

    # Role update
    role_res = client.patch(
        f"/api/admin/users/{user['id']}/role",
        headers=admin_hdrs,
        json={"role": "Designer"},
    )
    assert role_res.status_code == 200 and role_res.json()["user"]["role"] == "Designer"

    # Invalid role -> 400
    bad_role = client.patch(
        f"/api/admin/users/{user['id']}/role",
        headers=admin_hdrs,
        json={"role": "SuperHacker"},
    )
    assert bad_role.status_code == 400

    # Admin cannot delete self -> 400
    self_del = client.delete(f"/api/admin/users/{admin_id}", headers=admin_hdrs)
    assert self_del.status_code == 400

    # Admin deletes another temporary user -> 200
    temp_res = client.post(
        "/api/auth/signup",
        json={"full_name": "Temp User", "email": f"temp_{uuid.uuid4().hex[:6]}@example.com", "password": "password123"},
    )
    temp_id = temp_res.json()["user"]["id"]
    del_res = client.delete(f"/api/admin/users/{temp_id}", headers=admin_hdrs)
    assert del_res.status_code == 200 and del_res.json()["success"] is True


def test_scraper_ssrf_and_core_generation(monkeypatch):
    # SSRF blocked at scraper endpoint
    ssrf = client.post("/api/products/scrape", json={"product_url": "http://127.0.0.1:8000/api/health"})
    assert ssrf.status_code == 400

    # Mocked HTML + JSON-LD scrape to verify scraper_service parsing without external network
    from app.services.scraper_service import scraper_service
    sample_html = """
    <html><head>
      <title>Aura Pro Headphones - Store</title>
      <meta property="og:title" content="Aura Pro Headphones"/>
      <meta property="og:description" content="Wireless ANC headphones with 40h battery."/>
      <meta property="og:image" content="https://example.com/img.jpg"/>
      <script type="application/ld+json">
      {"@type": "Product", "name": "Aura Pro Headphones", "brand": {"name": "Aura Labs"},
       "offers": {"price": "8999", "priceCurrency": "PKR"}}
      </script>
    </head><body><ul><li>40-hour battery life</li><li>Adaptive ANC</li></ul></body></html>
    """
    class _FakeResp:
        status_code = 200
        text = sample_html
        def raise_for_status(self): pass
    monkeypatch.setattr("requests.get", lambda *a, **kw: _FakeResp())
    scraped = scraper_service.scrape_product("https://example.com/aura-pro")
    assert "Aura Pro" in scraped.product_name

    # Copy generation (10 angles)
    copy_res = client.post(
        "/api/copy/generate",
        json={
            "product_name": "Aura Pro",
            "product_description": "Noise-cancelling headphones",
            "product_features": ["40h battery"],
            "price": "Rs. 8,999",
        },
    )
    assert copy_res.status_code == 200
    assert len(copy_res.json()["variations"]) == 10

    # Templates & formats
    assert client.get("/api/banners/templates").status_code == 200
    assert client.get("/api/banners/formats").status_code == 200

    # Banner generation across all 6 templates + download
    last_bid = None
    for tpl in ["product_focus", "promotional", "modern_social", "minimal_chic", "bold_motion", "fresh_gourmet"]:
        fmt = "1080x1920" if tpl == "bold_motion" else "1080x1080"
        banner_res = client.post(
            "/api/banners/generate",
            json={
                "product_name": "Aura Pro",
                "headline": "Focus Better",
                "body": "Studio quality wireless sound.",
                "cta": "Shop Now",
                "template_id": tpl,
                "format": fmt,
                "price": "Rs. 8,999",
                "brand": "Aura Labs",
            },
        )
        assert banner_res.status_code == 200, f"Template {tpl} failed"
        last_bid = banner_res.json()["banner_id"]

    dl = client.get(f"/api/banners/download/{last_bid}?fmt=JPG&quality=85")
    assert dl.status_code == 200

    # End-to-end pipeline run
    pipe = client.post(
        "/api/pipeline/run",
        json={
            "product_url": "https://example.com/aura-pro",
            "template_id": "product_focus",
            "format": "1080x1080",
        },
    )
    assert pipe.status_code == 200 and pipe.json()["success"] is True


def test_stripe_billing_lifecycle(tenant_user):
    user, token = tenant_user
    headers = {"Authorization": f"Bearer {token}"}

    # Default free plan
    st = client.get("/api/billing/status", headers=headers)
    assert st.status_code == 200
    assert st.json()["plan"] == "free"
    assert st.json()["payments"] == []

    # Checkout session when STRIPE_SECRET_KEY is not set returns unconfigured cleanly
    cs = client.post("/api/billing/create-checkout-session", headers=headers, json={"plan": "premium"})
    assert cs.status_code == 200
    assert cs.json()["mode"] in ("unconfigured", "stripe")

    if cs.json()["mode"] == "unconfigured":
        # Local test mode upgrade -> creates invoice
        up = client.post("/api/billing/demo-upgrade", headers=headers)
        assert up.status_code == 200
        assert up.json()["plan"] == "premium"
        assert len(up.json()["payments"]) == 1

        # Cancel reverts to free
        cn = client.post("/api/billing/cancel", headers=headers)
        assert cn.status_code == 200
        assert cn.json()["plan"] == "free"

    # Cleanup billing tables for test user
    conn = get_connection()
    conn.execute("DELETE FROM payments WHERE user_id = ?", (user["id"],))
    conn.execute("DELETE FROM subscriptions WHERE user_id = ?", (user["id"],))
    conn.commit()
    conn.close()


def test_free_plan_monthly_limit_enforced(tenant_user):
    user, token = tenant_user
    headers = {"Authorization": f"Bearer {token}"}

    # Free user can create up to 5 projects in the current month
    created_ids = []
    for i in range(5):
        r = client.post(
            "/api/projects",
            headers=headers,
            json={"name": f"Quota Test {i+1}", "product_name": f"Item {i+1}"},
        )
        assert r.status_code == 201, f"Project {i+1} should succeed: {r.text}"
        created_ids.append(r.json()["id"])

    # 6th project is blocked with 403
    r6 = client.post(
        "/api/projects",
        headers=headers,
        json={"name": "Quota Test 6", "product_name": "Item 6"},
    )
    assert r6.status_code == 403

    # Duplicate is also blocked at limit
    dup = client.post(f"/api/projects/{created_ids[0]}/duplicate", headers=headers)
    assert dup.status_code == 403

    # Dashboard reflects 5 of 5 used
    dash = client.get("/api/analytics/dashboard", headers=headers).json()
    assert dash["monthly_usage_current"] == 5
    assert dash["monthly_usage_limit"] == 5

    # Upgrading to Premium unlocks project #6 and shows unlimited (limit=0)
    up = client.post("/api/billing/demo-upgrade", headers=headers)
    assert up.status_code == 200
    r6_prem = client.post(
        "/api/projects",
        headers=headers,
        json={"name": "Quota Test 6 Premium", "product_name": "Item 6"},
    )
    assert r6_prem.status_code == 201
    dash_prem = client.get("/api/analytics/dashboard", headers=headers).json()
    assert dash_prem["monthly_usage_limit"] == 0

    conn = get_connection()
    conn.execute("DELETE FROM payments WHERE user_id = ?", (user["id"],))
    conn.execute("DELETE FROM subscriptions WHERE user_id = ?", (user["id"],))
    conn.execute("DELETE FROM projects WHERE user_id = ?", (user["id"],))
    conn.commit()
    conn.close()
