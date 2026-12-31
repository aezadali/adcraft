import sqlite3
import json
import uuid
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
import bcrypt
from ..config import settings

DB_PATH = settings.DB_PATH


def _ensure_db_path():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if settings.IS_VERCEL and not DB_PATH.exists():
        bundled_db = settings.BASE_DIR / "adcraft.db"
        if bundled_db.exists():
            try:
                shutil.copy2(str(bundled_db), str(DB_PATH))
            except OSError:
                pass


def get_connection():
    _ensure_db_path()
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Projects Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id TEXT PRIMARY KEY,
        user_id TEXT DEFAULT 'default',
        name TEXT NOT NULL,
        product_url TEXT,
        product_name TEXT NOT NULL,
        brand TEXT,
        price TEXT,
        product_description TEXT,
        product_features TEXT, -- JSON array
        product_images TEXT,   -- JSON array
        selected_image TEXT,
        target_audience TEXT,
        brand_tone TEXT,
        generated_copies TEXT, -- JSON array
        selected_copy_index INTEGER DEFAULT 0,
        selected_template_id TEXT DEFAULT 'product_focus',
        selected_format TEXT DEFAULT '1080x1080',
        banner_id TEXT,
        banner_url TEXT,
        banner_base64 TEXT,
        status TEXT DEFAULT 'Ready',
        downloads_count INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """)

    # 2. Brand Kit Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS brand_kit (
        id TEXT PRIMARY KEY DEFAULT 'default',
        brand_name TEXT DEFAULT 'Aura Labs',
        website TEXT DEFAULT 'auralabs.com',
        logo_url TEXT,
        colors TEXT, -- JSON array of hex colors
        headline_font TEXT DEFAULT 'Inter Bold',
        body_font TEXT DEFAULT 'Inter Regular',
        default_cta TEXT DEFAULT 'Shop Now',
        updated_at TEXT NOT NULL
    )
    """)

    # 3. Settings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        id TEXT PRIMARY KEY DEFAULT 'default',
        first_name TEXT DEFAULT 'Aezad',
        last_name TEXT DEFAULT 'Ali',
        email TEXT DEFAULT 'aezad@auralabs.com',
        role TEXT DEFAULT 'Marketing Manager',
        avatar_url TEXT,
        default_tone TEXT DEFAULT 'Confident & modern',
        default_language TEXT DEFAULT 'English (US)',
        default_format TEXT DEFAULT '1080x1080',
        default_template TEXT DEFAULT 'product_focus',
        notify_product_updates INTEGER DEFAULT 1,
        notify_generation_complete INTEGER DEFAULT 1,
        updated_at TEXT NOT NULL
    )
    """)

    # 4. Notifications Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id TEXT PRIMARY KEY,
        user_id TEXT DEFAULT 'default',
        type TEXT NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        read INTEGER DEFAULT 0,
        link TEXT,
        created_at TEXT NOT NULL
    )
    """)

    # 5. Downloads Log Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS downloads_log (
        id TEXT PRIMARY KEY,
        banner_id TEXT NOT NULL,
        project_id TEXT,
        format TEXT,
        created_at TEXT NOT NULL
    )
    """)

    # 6. Global Analytics / Counters Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analytics (
        id TEXT PRIMARY KEY DEFAULT 'global',
        total_ads_generated INTEGER DEFAULT 0,
        total_downloads INTEGER DEFAULT 0
    )
    """)

    # 7. Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'Marketing Manager',
        avatar_url TEXT DEFAULT '',
        created_at TEXT NOT NULL
    )
    """)

    # 8. Auth Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        token TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """)

    # 9. Subscriptions Table (Stripe Billing)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscriptions (
        user_id TEXT PRIMARY KEY,
        plan TEXT NOT NULL DEFAULT 'free',
        status TEXT NOT NULL DEFAULT 'active',
        stripe_customer_id TEXT DEFAULT '',
        stripe_subscription_id TEXT DEFAULT '',
        current_period_end TEXT DEFAULT '',
        updated_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """)

    # 10. Payments / Invoices Log Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        stripe_session_id TEXT UNIQUE,
        amount_cents INTEGER NOT NULL,
        currency TEXT NOT NULL DEFAULT 'usd',
        plan TEXT NOT NULL DEFAULT 'premium',
        status TEXT NOT NULL DEFAULT 'paid',
        description TEXT DEFAULT '',
        created_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """)

    conn.commit()

    # Safe schema migrations for existing SQLite databases
    cursor.execute("PRAGMA table_info(projects)")
    project_cols = {row[1] for row in cursor.fetchall()}
    if "user_id" not in project_cols:
        cursor.execute("ALTER TABLE projects ADD COLUMN user_id TEXT DEFAULT 'default'")

    cursor.execute("PRAGMA table_info(notifications)")
    notif_cols = {row[1] for row in cursor.fetchall()}
    if "user_id" not in notif_cols:
        cursor.execute("ALTER TABLE notifications ADD COLUMN user_id TEXT DEFAULT 'default'")

    # Indexes for multi-tenant queries and auth lookups
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects (user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications (user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions (user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users (email)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_payments_user_id ON payments (user_id)")
    conn.commit()

    # Seed default rows if not present
    cursor.execute("SELECT id FROM brand_kit WHERE id = 'default'")
    if not cursor.fetchone():
        now = datetime.utcnow().isoformat()
        cursor.execute("""
        INSERT INTO brand_kit (id, brand_name, website, logo_url, colors, headline_font, body_font, default_cta, updated_at)
        VALUES ('default', 'Aura Labs', 'auralabs.com', '', ?, 'Inter Bold', 'Inter Regular', 'Shop Now', ?)
        """, (json.dumps(["#17213D", "#F0FF6B", "#EEE9DE", "#5B5FEF"]), now))

    cursor.execute("SELECT id FROM settings WHERE id = 'default'")
    if not cursor.fetchone():
        now = datetime.utcnow().isoformat()
        cursor.execute("""
        INSERT INTO settings (id, first_name, last_name, email, role, avatar_url, default_tone, default_language, default_format, default_template, notify_product_updates, notify_generation_complete, updated_at)
        VALUES ('default', 'Aezad', 'Ali', 'aezad@auralabs.com', 'Marketing Manager', '', 'Confident & modern', 'English (US)', '1080x1080', 'product_focus', 1, 1, ?)
        """, (now,))

    cursor.execute("SELECT id FROM analytics WHERE id = 'global'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO analytics (id, total_ads_generated, total_downloads) VALUES ('global', 3, 1)")

    # Seed default user account if users table is empty
    cursor.execute("SELECT id FROM users WHERE LOWER(email) = 'aezad@auralabs.com'")
    demo_row = cursor.fetchone()
    if not demo_row:
        now = datetime.utcnow().isoformat()
        demo_user_id = f"usr_{uuid.uuid4().hex[:10]}"
        pw_hash = bcrypt.hashpw("adcraft123".encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
        cursor.execute("""
        INSERT INTO users (id, full_name, email, password_hash, role, avatar_url, created_at)
        VALUES (?, 'Aezad Ali', 'aezad@auralabs.com', ?, 'Marketing Manager', '', ?)
        """, (demo_user_id, pw_hash, now))
    else:
        demo_user_id = demo_row["id"]

    # Seed default Admin account if not present (for Week 9 RBAC Admin Portal)
    cursor.execute("SELECT id FROM users WHERE LOWER(email) = 'admin@auralabs.com'")
    if not cursor.fetchone():
        now = datetime.utcnow().isoformat()
        admin_pw_hash = bcrypt.hashpw("admin123".encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
        cursor.execute("""
        INSERT INTO users (id, full_name, email, password_hash, role, avatar_url, created_at)
        VALUES (?, 'System Admin', 'admin@auralabs.com', ?, 'Admin', '', ?)
        """, (f"usr_{uuid.uuid4().hex[:10]}", admin_pw_hash, now))

    # Assign legacy 'default' projects & notifications to demo user so Aezad keeps seeded workspace data
    cursor.execute("UPDATE projects SET user_id = ? WHERE user_id IS NULL OR user_id = 'default'", (demo_user_id,))
    cursor.execute("UPDATE notifications SET user_id = ? WHERE user_id IS NULL OR user_id = 'default'", (demo_user_id,))

    # Seed initial projects if table is empty
    cursor.execute("SELECT COUNT(*) as cnt FROM projects")
    if cursor.fetchone()["cnt"] == 0:
        now = datetime.utcnow().isoformat()
        sample_projects = [
            (
                "proj_aura_pro",
                "Aura Pro Headphones Campaign",
                "https://auralabs.com/products/aura-pro",
                "Aura Pro Wireless Headphones",
                "Aura Labs",
                "$249",
                "Premium wireless headphones engineered for all-day focus, with adaptive noise cancellation and immersive spatial audio.",
                json.dumps(["40-hour battery life", "Adaptive noise cancellation", "Memory foam ear cushions"]),
                json.dumps([
                    "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=1200",
                    "https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=900"
                ]),
                "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixlib=rb-4.1.0&q=85&w=1200",
                "Remote professionals, creators and frequent travelers aged 25–45",
                "Confident & modern",
                json.dumps([
                    {"id": 1, "angle": "Problem–Solution", "headline": "Your focus deserves better.", "body": "Block the noise. Find your flow. Aura Pro adapts to your world with intelligent noise cancellation.", "cta": "Shop Now", "supporting_text": "Work without distractions."},
                    {"id": 2, "angle": "FOMO", "headline": "The headphones everyone’s talking about.", "body": "Your playlist has been waiting. Join thousands upgrading to 40-hour sound.", "cta": "Shop Now", "supporting_text": "Don't miss the sound upgrade."}
                ]),
                0,
                "product_focus",
                "1080x1080",
                "banner_initial_aura",
                "/static/banners/banner_08ee8bbeb0df.png",
                "",
                "Ready",
                1,
                now,
                now
            ),
            (
                "proj_glow_serum",
                "Glow Daily Serum Spring Drop",
                "https://glowlab.co/products/daily-serum",
                "Glow Daily Serum",
                "GlowLab",
                "$48",
                "Lightweight hydrating serum packed with active botanical peptides and Vitamin C for a radiant barrier boost.",
                json.dumps(["Triple peptide complex", "Dermatologist tested", "100% vegan formula"]),
                json.dumps(["https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?auto=format&fit=crop&w=500&q=80"]),
                "https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?auto=format&fit=crop&w=500&q=80",
                "Skincare enthusiasts and modern wellness consumers",
                "Playful & energetic",
                json.dumps([
                    {"id": 1, "angle": "Benefits-focused", "headline": "Glow, Every Day.", "body": "Reveal your natural radiance with triple peptides and barrier-nourishing hydration.", "cta": "Get Offer", "supporting_text": "Fast-absorbing botanicals."}
                ]),
                0,
                "promotional",
                "1080x1080",
                "",
                "",
                "",
                "Draft",
                0,
                now,
                now
            ),
            (
                "proj_drift_runner",
                "Drift Runner Sneaker Launch",
                "https://driftsport.com/products/runner",
                "Drift Runner Athletics",
                "Drift Sport",
                "$140",
                "Ultra-responsive carbon foam running shoes built for speed, road endurance, and breathable comfort.",
                json.dumps(["Carbon plate technology", "Responsive foam cushioning", "Reflective night running accents"]),
                json.dumps(["https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=500&q=80"]),
                "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=500&q=80",
                "Athletes, runners and fitness enthusiasts",
                "Confident & modern",
                json.dumps([
                    {"id": 1, "angle": "Direct response", "headline": "Move Different. Run Faster.", "body": "Carbon plate propulsion meets cloud-cushioned comfort in the all-new Drift Runner.", "cta": "Shop Now", "supporting_text": "Lightweight speed."}
                ]),
                0,
                "modern_social",
                "1080x1920",
                "",
                "",
                "",
                "Ready",
                0,
                now,
                now
            )
        ]
        cursor.executemany("""
        INSERT INTO projects (
            id, name, product_url, product_name, brand, price, product_description,
            product_features, product_images, selected_image, target_audience, brand_tone,
            generated_copies, selected_copy_index, selected_template_id, selected_format,
            banner_id, banner_url, banner_base64, status, downloads_count, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_projects)

        # Seed initial notification
        cursor.execute("""
        INSERT INTO notifications (id, user_id, type, title, message, read, link, created_at)
        VALUES (?, ?, 'system', 'Welcome to AdCraft AI', 'Your creative workspace is initialized with real analytics and templates.', 0, '/projects', ?)
        """, (str(uuid.uuid4()), demo_user_id, now))

    # Ensure seeded/legacy rows belong to demo_user_id
    cursor.execute("UPDATE projects SET user_id = ? WHERE user_id IS NULL OR user_id = 'default'", (demo_user_id,))
    cursor.execute("UPDATE notifications SET user_id = ? WHERE user_id IS NULL OR user_id = 'default'", (demo_user_id,))

    conn.commit()
    conn.close()

def get_default_user_id() -> str:
    """Return the seeded demo user ID for unauthenticated/default fallback calls."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE LOWER(email) = 'aezad@auralabs.com'")
    row = cursor.fetchone()
    conn.close()
    return row["id"] if row else "default"

# Initialize upon module import
init_db()
