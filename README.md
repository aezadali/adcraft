# AdCraft AI

**Multi-Variant Social Media Ad Copy & Banner Generator**  
*Final Year Project (FYP) — Punjab Tianjin University of Technology (PTUT), Department of Software & Computer Engineering Technology, in collaboration with Academic Support & Training Center (ASTC).*

Turn any e-commerce product URL into 10 persuasive marketing copy variations and production-ready social media banner graphics in seconds.

---

## Features

- **Landing Page & Workspace Flow**: Interactive Coolors-inspired hero landing page with smooth navigation straight into the workspace dashboard, generator, and template library.
- **Product URL Analyzer**: Extracts product titles, exact pricing (in **Rs.**), descriptions, feature bullets, and product photography via resilient HTML/JSON-LD scraping with intelligent fallbacks.
- **AI Ad Copy Generator**: Generates **10 distinct marketing angles** (Problem–Solution, FOMO, Testimonial, Benefits, Emotional Appeal, Social Proof, Promotional Offer, Curiosity, Feature-Focused, Direct Response) powered by Google Gemini AI with a built-in framework engine fallback. Supports inline editing, tone switching, favorites, clipboard copy, and per-card regeneration.
- **Live Banner Studio**:
  - Switch between **6 distinct templates** and **4 social formats** (`1080×1080`, `1080×1920`, `1080×1350`, `1200×630`).
  - Toggle individual layers (**Headline**, **Product image**, **CTA button**, **Brand / logo**, **Background**).
  - Apply **Brand Kit palettes** or custom swatches, upload custom hero images, edit headline/CTA inline, and step through **Undo / Redo** history.
  - Export real **PNG** or **JPG** (configurable quality) with download tracking.
- **Brand Kit (Live Synced)**: Configure brand name, website, default CTA, upload/remove logos (PNG, JPG, WEBP, SVG), pick up to 5 custom colors or 5 curated presets, and choose headline/body font pairings rendered directly into generated banners.
- **Projects, Search, Settings & Notifications**: Full SQLite CRUD for campaigns (save, reopen, rename, duplicate, delete), topbar search, profile avatar upload, creative defaults, and real-time activity notifications.

---

## Banner Templates

| Product Focus | Promotional Offer | Modern Social |
| :---: | :---: | :---: |
| ![Product Focus](public/templates/product_focus.png) | ![Promotional Offer](public/templates/promotional.png) | ![Modern Social](public/templates/modern_social.png) |
| Floating spotlight, radar rings & glass dock | Diagonal poster, ticker ribbon & starburst seal | Modular bento grid & bold lime tile |

| Minimalist Chic | Bold Movement | Fresh Gourmet |
| :---: | :---: | :---: |
| ![Minimalist Chic](public/templates/minimal_chic.png) | ![Bold Movement](public/templates/bold_motion.png) | ![Fresh Gourmet](public/templates/fresh_gourmet.png) |
| Editorial frame, serif type & arched window | Speed slashes, ghost type & skewed CTA | Parchment ticket card & circular medallion |

---

## Tech Stack

- **Frontend**: Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4
- **Backend**: Python FastAPI, Uvicorn, Pydantic v2
- **Banner Engine**: Pillow (PIL) with custom masks, alpha compositing, shadows & dynamic font mapping
- **AI & Scraping**: Google Gemini API (`gemini-2.0-flash`), BeautifulSoup4, Requests
- **Database**: SQLite (`backend/adcraft.db`, auto-created & seeded on first run)

---

## Getting Started

### Prerequisites
- **Node.js** 18+ (`pnpm` or `npm`)
- **Python** 3.10+

### 1. Backend Setup (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# (Optional) Add your GEMINI_API_KEY inside backend/.env for live Gemini copy generation.
# Without a key, the built-in 10-angle framework engine is used automatically.

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend API & interactive docs will be available at:
- API Root: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

### 2. Frontend Setup (Next.js)

In a second terminal from the project root:

```bash
pnpm install   # or: npm install
# (Optional) Copy .env.example to .env.local to customize NEXT_PUBLIC_API_URL

pnpm dev       # or: npm run dev
```

Open `http://localhost:3000` in your browser.

---

## Project Structure

```text
AdCraft-AI/
├── src/
│   ├── app/                  # Next.js App Router (/, /landing, globals.css)
│   ├── components/           # App.tsx & LandingPage.tsx
│   └── lib/api.ts            # Typed API client with resilient fallbacks
├── public/
│   ├── logo.png              # AdCraft AI & institutional logos (PTUT, ASTC)
│   └── templates/            # Rendered showcase previews for all 6 templates
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI routers (scraper, copy, banners, projects, brand_kit, settings, analytics, notifications, pipeline)
│   │   ├── db/database.py    # SQLite schema initialization & seed data
│   │   ├── models/schemas.py # Pydantic request/response models
│   │   ├── services/         # Business logic & Gemini/scraper services
│   │   └── templates/        # 6 Pillow banner templates + BaseBannerTemplate
│   ├── static/               # Runtime banner outputs & uploaded logos/avatars (gitignored)
│   ├── .env.example
│   └── requirements.txt
├── .env.example
├── DOCUMENTATION.md          # Detailed system architecture notes
└── package.json
```

---

## Core API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health & Gemini configuration check |
| `POST` | `/api/products/scrape` | Scrape product details & images from URL |
| `POST` | `/api/copy/generate` | Generate 10 multi-angle ad copy variations |
| `GET` | `/api/banners/templates` | List & filter banner templates |
| `GET` | `/api/banners/formats` | List supported social media dimensions |
| `POST` | `/api/banners/generate` | Render a banner with selected template, format & Brand Kit |
| `GET` | `/api/banners/download/{id}` | Download rendered banner (`fmt=PNG` or `fmt=JPG&quality=92`) |
| `GET/POST/PATCH/DELETE` | `/api/projects` | Full campaign project CRUD + `/duplicate` |
| `GET/PUT` | `/api/brand-kit` | Retrieve or update Brand Kit |
| `POST/DELETE` | `/api/brand-kit/logo` | Upload or remove brand logo |
| `GET/PUT` | `/api/settings` | Retrieve or update profile & workspace defaults |
| `POST/DELETE` | `/api/settings/avatar` | Upload or remove profile photo |
| `GET` | `/api/analytics/dashboard` | Live dashboard metrics & recent projects |
| `GET/PATCH/POST` | `/api/notifications` | Activity notifications & mark-as-read |

---

## Academic Credits

Developed as a supervised **Final Year Project (2026)** at:
- **Punjab Tianjin University of Technology (PTUT)** — Department of Software & Computer Engineering Technology
- **Academic Support & Training Center (ASTC)**
