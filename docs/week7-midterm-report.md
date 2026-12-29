# AdCraft AI — Mid-Term Progress Report (Week 7 Milestone Gate)

**Project Title:** AdCraft AI — Multi-Variant Social Media Ad Copy & Banner Generator  
**Institution:** Punjab Tianjin University of Technology (PTUT) — Department of Software & Computer Engineering Technology  
**Collaboration:** Academic Support & Training Center (ASTC)  
**Term:** 2026 | **Milestone:** Week 7 Live Working Prototype Gate  

---

## 1. Executive Summary

AdCraft AI is an AI-powered marketing creative platform that transforms any e-commerce product URL into **10 persuasive ad copy variations** and **production-ready social media banner graphics** across multiple aspect ratios. At the Week 7 Mid-Term Gate, the application is a live, end-to-end working prototype built with **Next.js 16 (App Router + TypeScript)**, **FastAPI (Python)**, **SQLite**, **Pillow (PIL)**, and **Google Gemini AI** with a deterministic fallback engine.

---

## 2. Week 5 Deliverable: Scaffolding & Multi-Tenant Auth Layer

| Requirement | Implementation Status | Details |
| :--- | :--- | :--- |
| **Git Repository & Scaffolding** | Completed | Structured Next.js (`src/`) + FastAPI (`backend/app/`) monorepo with `.env.example`, `.gitignore`, and `origin` remote (`aezadali/adcraft.git`). |
| **Database Connection & Indexing** | Completed | SQLite (`backend/adcraft.db`) with 8 tables (`users`, `sessions`, `projects`, `brand_kit`, `settings`, `notifications`, `downloads_log`, `analytics`) and indexes on `user_id` and `email`. |
| **Password Hashing** | Completed | `bcrypt` (`gensalt(rounds=12)`) in `backend/app/services/auth_service.py` with automatic migration of legacy PBKDF2 hashes upon login. |
| **Session / JWT Authentication** | Completed | Signed **HS256 JWT** tokens containing `sub`, `email`, `role`, `jti`, `iat`, and `exp` (7-day TTL), backed by a `sessions` table for explicit server-side revocation on `/api/auth/logout`. |
| **Multi-Tenant Isolation** | Completed | `projects`, `brand_kit`, `settings`, and `notifications` are scoped per authenticated `user_id` via `get_optional_user_id` in `backend/app/api/auth.py` and `Authorization: Bearer` headers in `src/lib/api.ts`. |

> **Note on GitHub Branch Protection:** Branch protection rules are configured in the GitHub repository settings on `github.com/aezadali/adcraft` (outside local codebase files).

---

## 3. Week 6 Deliverable: Core Business Logic & Vertical Slice

1. **Product URL Scraping (`/api/products/scrape`):** Extracts product title, exact price (formatted in `Rs.`), description, features, and imagery via BeautifulSoup4 + JSON-LD parsing with resilient fallbacks.
2. **10-Angle Ad Copy Engine (`/api/copy/generate`):** Generates 10 distinct marketing angles (*Problem–Solution, FOMO, Testimonial, Benefits-focused, Emotional appeal, Social proof, Promotional offer, Curiosity, Feature-focused, Direct response*) via Google Gemini API with automatic internal framework fallback.
3. **6-Template Banner Engine (`/api/banners/generate`):** Polymorphic Pillow template system (`product_focus`, `promotional`, `modern_social`, `minimal_chic`, `bold_motion`, `fresh_gourmet`) supporting 4 social dimensions (`1080×1080`, `1080×1920`, `1080×1350`, `1200×630`), Brand Kit injection, layer visibility toggles, and PNG/JPG export.
4. **Full Vertical Slice:** Landing Page → Auth Modal (`Log In` / `Sign Up`) → Dashboard → Create Ad → Studio → My Projects → Brand Kit & Settings.

---

## 4. Week 7 Deliverable: End-to-End Smoke Test Verification

Executed automated FastAPI `TestClient` smoke test (`verify_week5_7.py`) and Next.js production checks:

| Check | Result | Verified Behavior |
| :--- | :---: | :--- |
| **API Health** (`GET /api/health`) | Pass | Returns `200 OK` (`healthy`). |
| **Demo Login & `bcrypt` + JWT** (`POST /api/auth/login`) | Pass | Issues 3-part HS256 JWT; DB stores `$2b$` bcrypt hash. |
| **Multi-Tenant Signup & Isolation** | Pass | New user starts with `0` projects; Tenant A receives `404` when requesting Tenant B's project ID. |
| **Ad Copy Generation** (`POST /api/copy/generate`) | Pass | Returns 10 structured ad copy variations (`200 OK`). |
| **Banner Rendering** (`POST /api/banners/generate`) | Pass | Renders PNG banner and returns `success: true` (`200 OK`). |
| **Session Revocation** (`POST /api/auth/logout`) | Pass | Invalidates JWT `jti`; subsequent `GET /api/auth/me` returns `401 Unauthorized`. |
| **TypeScript & Production Build** | Pass | `pnpm exec tsc --noEmit` and `pnpm build` exit with code `0`. |

---

## 5. Live Demo Walkthrough (Faculty Evaluation Script)

1. Open `http://localhost:3000` → Landing Page loads with **Log In** and **Sign Up** buttons (Dashboard gated).
2. Click **Log In** → Use **Fill Demo** (`aezad@auralabs.com` / `adcraft123`) or register a new account via **Sign Up**.
3. Enter Dashboard → View live project metrics, recent campaigns, and quick-start workflow.
4. Open **Create Ad** → Paste a product URL → Scrape product details → Generate 10 ad copy variations.
5. Open **Studio** → Switch across the 6 templates and 4 social dimensions, toggle layers, apply Brand Kit colors, and export PNG/JPG.
6. Save to **My Projects**, inspect **Brand Kit**, and verify **Log Out** returns to the gated Landing Page.

---

## 6. Next Steps (Weeks 8–12)

- **Week 9:** Protected Admin Workstation with Role-Based Access Control (RBAC) & governance telemetry.
- **Week 10:** Automated test suite (`>= 70%` coverage), dependency/OWASP security audit, and merging `chore/next-16.5.3-security`.
- **Week 11–12:** GitHub Actions CI/CD, Vercel + Render cloud deployment, and Final FYP Report & Viva Defense.
