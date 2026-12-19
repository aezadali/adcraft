# AdCraft AI — System Architecture & Deliverables Documentation
**Project:** AdCraft AI – Multi-Variant Social Media Ad Copy & Banner Generator  
**Academic Level:** Final Year Project (FYP)  
**Milestones Covered:** Weeks 5, 6, and 7 Implementation, SQLite Persistence, Brand Kit, Studio & End-to-End Functional Platform (Excluding Billing)  

---

## 1. System Architecture Overview

AdCraft AI enables digital marketers and e-commerce store owners to enter any product URL and automatically:
1. Extract product details, metadata, features, and imagery via resilient scraping.
2. Generate 10 high-converting advertising copy variations across distinct marketing angles using Google Gemini AI with intelligent framework fallbacks.
3. Automatically render social-media-ready banner graphics via customizable Pillow-driven templates with brand colors and logos.
4. Preview, customize, save to project database, and export banners directly through the Next.js frontend UI.
5. Manage complete project lifecycle, Brand Kit assets, user preferences, and real-time activity notifications.

```
+-----------------------------------------------------------------------------------------------+
|                                       NEXT.JS FRONTEND                                        |
|  [Dashboard] <-> [Create Ad] <-> [Studio] <-> [My Projects] <-> [Templates] <-> [Brand Kit]   |
+-----------------------------------------------------------------------------------------------+
                                               │
                         REST API / Next.js Rewrites (:3000 -> :8000)
                                               ▼
+-----------------------------------------------------------------------------------------------+
|                                      FASTAPI BACKEND API                                      |
|  /api/analytics/dashboard    /api/projects          /api/brand-kit      /api/settings         |
|  /api/notifications          /api/banners/generate  /api/templates      /api/products/scrape  |
+-----------------------------------------------------------------------------------------------+
        │                   │                   │                   │                   │
        ▼                   ▼                   ▼                   ▼                   ▼
+---------------+   +---------------+   +---------------+   +---------------+   +---------------+
| ProjectService|   |BrandKitService|   |SettingsService|   |Banner Service |   |Scraper/Gemini |
+---------------+   +---------------+   +---------------+   +---------------+   +---------------+
        │                   │                   │                   │
        └───────────────────┼───────────────────┼───────────────────┘
                            ▼
              +----------------------------+
              |    SQLite Database Layer   |
              |     (backend/adcraft.db)   |
              | - projects                 |
              | - brand_kit                |
              | - settings                 |
              | - notifications            |
              | - downloads_log            |
              | - analytics                |
              +----------------------------+
```

---

## 2. SQLite Persistence Layer (`backend/app/db/database.py`)

A persistent, local SQLite database (`backend/adcraft.db`) powers the entire application data lifecycle:

1. **`projects` Table**:
   - `id`: Unique identifier (UUID).
   - `name`: Campaign or ad name.
   - `product_url`, `product_name`, `brand`, `price`, `product_description`.
   - `product_features`, `product_images`: JSON-encoded lists.
   - `selected_image`: Active image URL or relative path.
   - `target_audience`, `brand_tone`.
   - `generated_copies`: JSON-encoded list of 10 marketing angles.
   - `selected_copy_index`: Active ad copy index.
   - `selected_template_id`: Active template ID.
   - `selected_format`: Active social media aspect ratio.
   - `banner_id`, `banner_url`, `banner_base64`: Rendered creative outputs.
   - `status`: Project status (`Ready`, `Draft`, etc.).
   - `downloads_count`: Real download occurrences.
   - `created_at`, `updated_at`: ISO 8601 timestamps.

2. **`brand_kit` Table**:
   - `id`: Primary key (`default`).
   - `brand_name`, `website`, `logo_url`.
   - `colors`: JSON-encoded hex colors list (`primary`, `secondary`, `accent`, etc.).
   - `headline_font`, `body_font`, `default_cta`.
   - `updated_at`: Timestamp.

3. **`settings` Table**:
   - `id`: Primary key (`default`).
   - `first_name`, `last_name`, `email`, `role`, `avatar_url`.
   - `default_tone`, `default_language`, `default_format`, `default_template`.
   - `notify_product_updates`, `notify_generation_complete`.
   - `updated_at`: Timestamp.

4. **`notifications` Table**:
   - `id`: Notification UUID.
   - `type`: Category (`banner_generated`, `project_saved`, `download_completed`, `info`).
   - `title`: Short heading.
   - `message`: Informative event description.
   - `read`: Read state flag (0 = unread, 1 = read).
   - `link`: Optional target app link.
   - `created_at`: Event timestamp.

5. **`downloads_log` Table**:
   - `id`: Download event UUID.
   - `banner_id`: Banner identifier.
   - `project_id`: Optional associated project ID.
   - `format`: Export format (e.g. `1080x1080 PNG`).
   - `created_at`: Download timestamp.

6. **`analytics` Table**:
   - `id`: Primary key (`global`).
   - `total_ads_generated`: Aggregated count of generated banners.
   - `total_downloads`: Aggregated count of all exports.

---

## 3. Banner Generation Engine & Template Catalog (Weeks 5 & 7)

The banner generation engine is architected using a polymorphic, modular template system in `backend/app/templates/`.

### 3.1 Reusable Template Architecture
Every template inherits from `BaseBannerTemplate`, providing:
- Dynamic font resolution with crisp typography.
- Automatic word-wrapping within specified bounding boxes (`draw_wrapped_text`).
- Rounded rectangle geometry, pill badges, and arrow buttons.
- Ambient radial gradients and backlighting (`ImageFilter.GaussianBlur`).
- Brand Kit integration: automatically fetches and displays the uploaded brand logo and injects custom brand colors.
- Robust image downloader with aspect-ratio preservation and high-end geometric fallback rendering if an image URL is inaccessible.

### 3.2 6 Production Banner Templates

| Template ID | Name | Category | Primary Platforms | Key Visual Characteristic |
|---|---|---|---|---|
| `product_focus` | Product Focus | Electronics / Tech | Instagram, Facebook, TikTok | Large hero showcase, deep navy palette, radial backlighting, price pill |
| `promotional` | Promotional Offer | E-commerce / Retail | Instagram, Facebook, TikTok | High-energy coral badge, urgent promotional messaging, price tag, action button |
| `modern_social` | Modern Social | Lifestyle / Creator | Instagram, TikTok, X | Electric lime badge, bold short headline typography, minimal copy |
| `minimal_chic` | Minimalist Chic | Fashion / Beauty | Instagram, Facebook, TikTok | Editorial aesthetic, warm cream canvas, refined serif headline, subtle border |
| `bold_motion` | Bold Movement | Lifestyle / Sports | Instagram, TikTok, X | Cyberpunk neon accent, high-contrast black backdrop, dynamic typography |
| `fresh_gourmet` | Fresh Gourmet | Food & Beverage | Instagram, Facebook | Deep emerald backdrop, golden badges, appetizing hero showcase |

### 3.3 Supported Dimensions
The engine dynamically adjusts layout compositions based on aspect ratio:
- `1080x1080` (1:1): Instagram / Facebook Square Feed
- `1080x1920` (9:16): Instagram Stories / Reels / TikTok Vertical
- `1080x1350` (4:5): Instagram Portrait Feed
- `1200x630` (1.91:1): Facebook Feed / Twitter Summary Card

---

## 4. External AI Integration & Copy Pipeline (Week 6)

### 4.1 Google Gemini AI Integration
The backend communicates with Google Gemini (`gemini-2.0-flash`) via `backend/app/services/gemini_service.py`:
- `GEMINI_API_KEY` is loaded securely from backend environment variables (`backend/.env`).
- Structured JSON outputs guarantee that all 10 marketing angles are populated:
  1. **Problem–Solution**: Direct pain point resolution.
  2. **FOMO**: Urgency and exclusivity.
  3. **Testimonial / Social Proof**: Relatable user endorsements.
  4. **Benefits-focused**: Outcome and value realization.
  5. **Emotional appeal**: Evocative lifestyle narrative.
  6. **Authority / Social proof**: Industry validation and benchmark ratings.
  7. **Promotional offer**: Deals, discounts, and introductory packages.
  8. **Curiosity hook**: Intrusive, question-driven intrigue.
  9. **Feature-focused**: Technical specifications and build excellence.
  10. **Direct response**: Action-first direct response marketing.
- **Graceful Fallback Guarantee:** If `GEMINI_API_KEY` is absent or network access is restricted, the internal Advertising Framework Engine synthesizes 10 tailored marketing angles from the product's actual extracted attributes, ensuring 100% uptime during demonstrations.

---

## 5. REST API Specification

### 5.1 Analytics & Dashboard
- `GET /api/analytics/dashboard`: Returns real aggregated counts (`total_projects`, `ads_generated`, `total_downloads`, `monthly_usage`), plus the 3 most recently modified projects.

### 5.2 Projects Management
- `GET /api/projects`: List projects with optional search query (`?query=...`) and sorting (`?sort_by=newest|last_modified|name`).
- `POST /api/projects`: Create a new project record.
- `GET /api/projects/{id}`: Retrieve full project details.
- `PUT /api/projects/{id}`: Update project fields.
- `DELETE /api/projects/{id}`: Delete a project.
- `POST /api/projects/{id}/duplicate`: Duplicate an existing project.
- `POST /api/projects/{id}/download`: Record a project export event.

### 5.3 Brand Kit
- `GET /api/brand-kit`: Get active brand identity (brand name, website, logo URL, colors, fonts, CTA).
- `PUT /api/brand-kit`: Update brand identity attributes.
- `POST /api/brand-kit/logo`: Multipart file upload for brand logo (`PNG`, `JPG`, `SVG`, `WebP`) saved to `backend/static/uploads/`.

### 5.4 Settings
- `GET /api/settings`: Get user account and workspace preferences.
- `PUT /api/settings`: Update profile information, default tones, and notification toggles.

### 5.5 Notifications
- `GET /api/notifications`: Retrieve recent notifications list.
- `POST /api/notifications/{id}/read`: Mark single notification as read.
- `POST /api/notifications/mark-all-read`: Mark all notifications as read.

### 5.6 Templates & Formats
- `GET /api/banners/templates`: Retrieve template catalog with multi-filtering (`?category=...&platform=...&ratio=...&query=...`).
- `GET /api/banners/formats`: Retrieve supported banner dimension specifications.

### 5.7 Banner Generation & Export
- `POST /api/banners/generate`: Generate a banner asset using the specified template, copy, and product attributes. Automatically incorporates Brand Kit logos and colors.
- `POST /api/banners/generate-multiple`: Batch generate creative variations across templates and formats.
- `GET /api/banners/download/{id}`: Download the rendered PNG file and record the download event.

### 5.8 Scraping & AI
- `POST /api/products/scrape`: Scrape product title, description, features, price, and image gallery.
- `POST /api/copy/generate`: Generate 10 AI ad copy variations from product brief.
- `POST /api/pipeline/run`: Execute automated end-to-end pipeline (Scrape -> Copy -> Banner).

---

## 6. Comprehensive Test Suite Report

All 16 tests in `backend/test_suite.py` passed with exit code 0:

| Test # | Objective | Result |
|---|---|---|
| **Test 1** | Valid product URL -> scrape -> ad copy -> banner | **PASS** |
| **Test 2** | Product with multiple images -> correct image handling | **PASS** |
| **Test 3** | Different ad copy variation -> distinct banner text | **PASS** |
| **Test 4** | Different template -> distinct visual layout (all 6 templates) | **PASS** |
| **Test 5** | 1080x1080 format -> correctly generated square banner | **PASS** |
| **Test 6** | 1080x1920 format -> correctly generated vertical 9:16 banner | **PASS** |
| **Test 7** | Invalid URL -> proper validation error and domain checking | **PASS** |
| **Test 8** | Missing product image -> high-quality procedural fallback graphic | **PASS** |
| **Test 9** | AI/API failure -> graceful framework fallback with 10 angles | **PASS** |
| **Test 10** | Repeated generation -> 5 consecutive runs with 100% asset integrity | **PASS** |
| **Test 11** | Project CRUD -> Create, Search, Update, Duplicate, Delete | **PASS** |
| **Test 12** | Brand Kit Persistence -> save, update, color swatch persistence | **PASS** |
| **Test 13** | Settings Persistence -> profile updates, preferences, notification toggles | **PASS** |
| **Test 14** | Notification System -> creation, listing, mark read, mark all read | **PASS** |
| **Test 15** | Dashboard Analytics & Downloads -> real download logging and counter increment | **PASS** |
| **Test 16** | Multi-Filter Template Catalog -> platform, ratio, category, and search | **PASS** |

---

## 7. How to Run the Application

### Prerequisites
- Node.js 20+ & pnpm
- Python 3.11+ (Python 3.13 tested)

### 1. Start the FastAPI Backend
```bash
# In the project root or backend directory:
cd backend
python run.py
# Server runs on http://127.0.0.1:8000
# Swagger API documentation available at http://127.0.0.1:8000/docs
```

### 2. Start the Next.js Frontend
```bash
# In the project root:
pnpm dev
# Application UI runs on http://localhost:3000
```

### 3. Run Automated Validation Test Suite
```bash
# In the project root:
python backend/test_suite.py
```
