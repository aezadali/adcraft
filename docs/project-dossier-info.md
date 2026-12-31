# AdCraft AI — Complete Project Information

## 1. Project & Academic Details
- **Project Title:** AdCraft AI — Multi-Variant Social Media Ad Copy & Banner Generator
- **Project ID:** PTUT-PRJ-061
- **University:** Punjab Tianjin University of Technology (PTUT)
- **Department:** Department of Software & Computer Engineering Technology
- **Collaboration:** Academic Support & Training Center (ASTC)
- **Student Name:** Aezad Ali
- **Registration / Student ID:** 24-ST-085
- **Academic Term:** Final Year Project (FYP) — Term 2026
- **GitHub Repository:** https://github.com/aezadali/adcraft
- **Architecture Document (Google Docs):** https://docs.google.com/document/d/1kjA3OGXu1PwZEw_tdVNbYtnctB9XsXBW0Faa_62e-1w/edit?usp=sharing
- **Live Deployment URL:** (https://adcraft-ai-three.vercel.app/)

---

## 2. Project Overview
- **Problem:** E-commerce sellers, small businesses, and digital marketing agencies spend significant time manually writing ad copy variations, designing promotional banners, and resizing graphics for different social media platforms.
- **Solution:** A multi-tenant web application where a user pastes an e-commerce product URL and automatically gets:
  1. Extracted product details (name, exact price in **PKR / `Rs.`**, description, features, images).
  2. **10 persuasive ad copy variations** across distinct marketing angles.
  3. **Customizable social media banners** rendered exclusively using **Python Pillow (PIL)** across **6 templates** and **4 aspect ratios**.
  4. Full live customization (layer toggles, Brand Kit colors/fonts/logo, inline text editing, undo/redo) and **PNG / JPG export**.
  5. **Stripe Checkout subscription billing** (`Free` vs `Premium`) with an enforced **5 ad sets/month** quota on the Free plan and **Unlimited** ad sets on Premium.
- **Target Users:**
  - **E-Commerce Store Owners / Online Sellers** (e.g., Daraz, Shopify, WooCommerce)
  - **Digital Marketing Managers / Agencies**
  - **System Administrators (`Admin` role)**

---

## 3. Technology Stack
| Layer | Technology |
| :--- | :--- |
| **Frontend** | Next.js 16 (App Router, `next ^16.4.3`), React 19, TypeScript 5.7, Tailwind CSS v4 (`@tailwindcss/postcss`) |
| **Backend** | Python 3.13, FastAPI (`>=0.110.0`), Uvicorn, Pydantic v2 |
| **Database** | SQLite (`backend/adcraft.db`, auto-initialized and seeded on startup) |
| **AI Copy Engine** | Google Gemini API (`gemini-3.5-flash-lite` via `google-genai`) + built-in 10-angle deterministic fallback engine |
| **Product Scraper** | BeautifulSoup4 + Requests + JSON-LD metadata parsing |
| **Banner Engine** | Python Pillow (`PIL >= 10.0.0`) — custom masks, alpha compositing, radial glow/shadows, word-wrapping, Brand Kit injection |
| **Payments** | Stripe Checkout (`stripe>=10.0.0`) — subscription checkout, webhook verification, invoice history, local test-mode fallback |
| **Auth & Security** | `bcrypt` (12 salt rounds), HS256 JWT (`PyJWT`, 7-day TTL), SQLite session revocation table, RBAC, XSS sanitization, SSRF guard, security headers |
| **Testing & Tooling** | `pytest`, `pytest-cov`, FastAPI `TestClient`, `pnpm`, Git & GitHub |

---

## 4. Application Modules & Features

1. **Landing Page & Auth Gate (`/` and `/landing`)**
   - Coolors-inspired hero with interactive letter giggle and 2-second hover color (`"Make something adcraftful!"`).
   - Logged-out users see **Log In** and **Sign Up** buttons (Dashboard and workspace are gated behind authentication).
   - Auth Modal with **Log In** / **Sign Up** tabs, password visibility toggle, and quick demo fill (`aezad@auralabs.com` / `adcraft123`).
   - Redirects into Dashboard on login/signup; logout clears JWT and invalidates server-side session.

2. **Dashboard**
   - Real-time KPIs: total projects, ads generated, total downloads, and active **Monthly Usage** ring (`X/5` for Free plan, `∞` / `Unlimited` for Premium).
   - Recent projects list and 4-step quick-start pipeline.

3. **Create Ad / Product URL Analyzer**
   - Accepts a live product URL (starts empty with no prefilled placeholder link).
   - Extracts title, exact price (`Rs.`), description, feature bullets, and product photos with resilient fallbacks.
   - Protected against SSRF (blocks `localhost`, private IPv4 ranges, loopback, cloud metadata `169.254.169.254`, and non-HTTP schemes).

4. **10-Angle Ad Copy Generator**
   - Angles: *Problem–Solution, FOMO, Testimonial, Benefits-focused, Emotional appeal, Social proof, Promotional offer, Curiosity, Feature-focused, Direct response*.
   - Supports tone, language, creativity, CTA customization, inline editing, favorites, clipboard copy, and automatic fallback when Gemini API is unavailable.

5. **Live Banner Studio (Pillow / PIL)**
   - **6 Templates:**
     - `product_focus` — Product Focus (Electronics & Hardware)
     - `promotional` — Promotional Offer (E-commerce & Flash Sales)
     - `modern_social` — Modern Social (Lifestyle & D2C)
     - `minimal_chic` — Minimalist Chic (Fashion & Luxury)
     - `bold_motion` — Bold Movement (Sports & Activewear)
     - `fresh_gourmet` — Fresh Gourmet (Food, Beverage & Wellness)
   - **4 Formats:** `1080×1080` (1:1), `1080×1920` (9:16), `1080×1350` (4:5), `1200×630` (1.91:1).
   - Layer visibility toggles (`headline`, `image`, `cta`, `brand`, `background`), custom image upload, inline headline/CTA editing, Brand Kit palette sync, Undo/Redo history, zoom controls, and real PNG/JPG export with quality control.

6. **My Projects (Multi-Tenant CRUD & Batch Ops)**
   - Grid/list toggle, search (`q`), sort (`newest`, `last_modified`), filter by `status` (`Ready`, `Draft`) and `template_id`.
   - Single-item actions: Open in Studio, Rename, Duplicate, Delete.
   - Batch operations: Multi-select checkboxes with **Mark Ready**, **Mark Draft**, **Delete Selected**, and **Clear**.

7. **Brand Kit & Settings**
   - **Brand Kit:** Brand name, website, default CTA, logo upload/remove (`PNG/JPG/WEBP/SVG`, max 5 MB), custom color palette, headline/body font pairing synced into generated banners.
   - **Settings:** Profile info, avatar upload/remove (max 2 MB), default tone/language/format/template, notification toggles.

8. **Notifications & Analytics**
   - Activity feed with unread badge, mark-as-read, and mark-all-read.
   - Per-user dashboard analytics and download tracking log.

9. **Stripe Billing, Subscriptions & Free Plan Quota**
   - **Free Plan (`$0 / forever`):** Enforces a hard limit of **5 ad sets per calendar month** (resets automatically on the 1st of every month). Creating a 6th project or duplicating at the limit returns HTTP `403` (`PLAN_LIMIT_REACHED`).
   - **Premium Plan (`$19 / month`):** Unlocks unlimited ad sets (`monthly_usage_limit = 0`), all 6 templates & 4 formats, Brand Kit fonts, priority AI copy generation, and high-resolution exports.
   - **Stripe Checkout Integration:** Supports real Stripe Checkout subscription sessions, return-redirect verification (`?screen=billing&checkout=success&session_id=...`), Stripe webhook verification (`checkout.session.completed`, `customer.subscription.deleted`), subscription cancellation, and invoice history table.
   - **Local Test Mode:** When `STRIPE_SECRET_KEY` is not set in development, the UI clearly shows a **Stripe Test Mode** badge and a **Simulate Payment (Test Mode)** button so the full upgrade/cancel/invoice flow can be tested safely.

10. **Admin Workstation (RBAC)**
    - Role-gated to `Admin` users only (`401` unauthenticated, `403` non-admin).
    - Seeded admin account: `admin@auralabs.com` / `admin123`.
    - KPI cards (total users, total campaigns, ads generated, downloads, active JWT sessions), template & format telemetry bar charts, status badges, and RBAC user management table (update role / remove user with self-delete protection).

---

## 5. Database Schema (SQLite — 10 Tables)
1. `users` (`id`, `full_name`, `email` UNIQUE, `password_hash`, `role`, `avatar_url`, `created_at`) — index: `idx_users_email`
2. `sessions` (`token`, `user_id` FK → `users.id`, `created_at`, `expires_at`) — index: `idx_sessions_user_id`
3. `projects` (`id`, `user_id`, `name`, `product_url`, `product_name`, `brand`, `price`, `product_description`, `product_features`, `product_images`, `selected_image`, `target_audience`, `brand_tone`, `generated_copies`, `selected_copy_index`, `selected_template_id`, `selected_format`, `banner_id`, `banner_url`, `banner_base64`, `status`, `downloads_count`, `created_at`, `updated_at`) — index: `idx_projects_user_id`
4. `brand_kit` (`id` [per `user_id`], `brand_name`, `website`, `logo_url`, `colors`, `headline_font`, `body_font`, `default_cta`, `updated_at`)
5. `settings` (`id` [per `user_id`], `first_name`, `last_name`, `email`, `role`, `avatar_url`, `default_tone`, `default_language`, `default_format`, `default_template`, `notify_product_updates`, `notify_generation_complete`, `updated_at`)
6. `notifications` (`id`, `user_id`, `type`, `title`, `message`, `read`, `link`, `created_at`) — index: `idx_notifications_user_id`
7. `downloads_log` (`id`, `banner_id`, `project_id`, `format`, `created_at`)
8. `analytics` (`id`='global', `total_ads_generated`, `total_downloads`)
9. `subscriptions` (`user_id` PK FK → `users.id`, `plan`, `status`, `stripe_customer_id`, `stripe_subscription_id`, `current_period_end`, `updated_at`)
10. `payments` (`id`, `user_id` FK → `users.id`, `stripe_session_id` UNIQUE, `amount_cents`, `currency`, `plan`, `status`, `description`, `created_at`) — index: `idx_payments_user_id`

---

## 6. REST API Endpoints
- **Root / Health:** `GET /`, `GET /api/health`
- **Auth:** `POST /api/auth/signup`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`
- **Scraper:** `POST /api/products/scrape`, `POST /api/products/analyze`
- **Copy Generation:** `POST /api/copy/generate`
- **Banners:** `GET /api/banners/templates`, `GET /api/banners/formats`, `POST /api/banners/generate`, `GET /api/banners/download/{id}?fmt=PNG|JPG&quality=92`
- **Pipeline:** `POST /api/pipeline/run`
- **Projects:** `GET /api/projects?q=&sort=&status=&template_id=`, `GET /api/projects/{id}`, `POST /api/projects` (enforces 5/month Free quota), `PATCH /api/projects/{id}`, `DELETE /api/projects/{id}`, `POST /api/projects/{id}/duplicate` (enforces 5/month Free quota), `PATCH /api/projects/batch-status`, `POST /api/projects/batch-delete`
- **Brand Kit:** `GET /api/brand-kit`, `PUT /api/brand-kit`, `POST /api/brand-kit/logo`, `DELETE /api/brand-kit/logo`
- **Settings:** `GET /api/settings`, `PUT /api/settings`, `POST /api/settings/avatar`, `DELETE /api/settings/avatar`
- **Notifications:** `GET /api/notifications`, `PATCH /api/notifications/{id}/read`, `POST /api/notifications/read-all`
- **Analytics:** `GET /api/analytics/dashboard`
- **Billing (Stripe):** `GET /api/billing/status`, `POST /api/billing/create-checkout-session`, `POST /api/billing/verify-session`, `POST /api/billing/webhook`, `POST /api/billing/cancel`, `POST /api/billing/demo-upgrade`
- **Admin (RBAC):** `GET /api/admin/overview`, `PATCH /api/admin/users/{user_id}/role`, `DELETE /api/admin/users/{user_id}`

---

## 7. Security (OWASP Top 10 Mitigations)
- **A01 Broken Access Control:** Multi-tenant `user_id` isolation across workspace endpoints; `require_admin` RBAC (`401`/`403`) on `/api/admin/*`; session ownership check on Stripe Checkout verification.
- **A02 Cryptographic Failures:** `bcrypt` password hashing (12 rounds) + signed HS256 JWT with server-side `jti` revocation.
- **A03 Injection / XSS:** Parameterized SQLite queries + `sanitize_text()` stripping `<script>` and HTML tags from user/project inputs.
- **A05 Security Misconfiguration:** HTTP security headers middleware (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-XSS-Protection: 1; mode=block`, `Permissions-Policy`).
- **A06 Vulnerable Components:** Next.js `16.5.3` security upgrade commit prepared on branch `chore/next-16.5.3-security` (`ff948ab`).
- **A10 SSRF:** `validate_safe_external_url()` allows only `http://`/`https://` and blocks `localhost`, private RFC1918 ranges, loopback (`127.0.0.0/8`), and cloud metadata IPs (`169.254.169.254`).

---

## 8. Testing & Verification Results
- **Backend Test Suite (`backend/tests/test_core_suite.py`):** `pytest` **9 / 9 passed** (covers security sanitization & SSRF, health/headers, auth lifecycle, project CRUD/filters/batch ops, brand kit/settings/notifications/analytics, admin RBAC & telemetry, scraper SSRF & 6-template banner generation + pipeline, Stripe billing lifecycle, and Free-plan 5/month quota enforcement).
- **Code Coverage:** **71%+** total backend coverage (`>= 70%` target met).
- **TypeScript Check:** `pnpm exec tsc --noEmit` — passed (exit code `0`).
- **Production Build:** `pnpm build` — passed (exit code `0`).

---

## 9. Environment Variables (`backend/.env`)
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_TEXT_MODEL=gemini-3.5-flash-lite
JWT_SECRET=your_jwt_secret

ENVIRONMENT=development

# Optional for live/test Stripe Checkout (local simulation works without these)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PRICE_ID_PREMIUM=
```

---

