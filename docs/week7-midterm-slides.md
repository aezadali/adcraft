# AdCraft AI — Mid-Term Presentation Slide Deck (Week 7)

---

## Slide 1: Title Slide
- **Project:** AdCraft AI — Multi-Variant Social Media Ad Copy & Banner Generator
- **Institution:** Punjab Tianjin University of Technology (PTUT)
- **Department:** Software & Computer Engineering Technology (in collaboration with ASTC)
- **Milestone:** Week 7 — Live Working Prototype Evaluation (Term 2026)

---

## Slide 2: Problem Statement & Solution
- **Problem:** Small e-commerce brands and marketers spend hours manually writing ad variations and resizing social banners across platforms.
- **Solution:** Paste a single product URL → AdCraft AI extracts product data, generates **10 marketing copy angles**, and renders **6 customizable banner templates** across **4 social formats**.

---

## Slide 3: System Architecture (3-Tier)
- **Client Tier:** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4
- **API & Engine Tier:** Python FastAPI, Pydantic v2, Google Gemini AI + Fallback Engine, Pillow (PIL) Banner Renderer, BeautifulSoup4 Scraper
- **Persistence Tier:** SQLite (`adcraft.db`) with indexed multi-tenant tables (`users`, `sessions`, `projects`, `brand_kit`, `settings`, `notifications`)

---

## Slide 4: Week 5 — Security & Multi-Tenant Auth
- **Password Security:** `bcrypt` hashing (`12` rounds) with automatic legacy hash upgrade
- **Token Auth:** Signed HS256 **JWT** (`sub`, `email`, `role`, `jti`, `exp`) + server-side session revocation (`/api/auth/logout`)
- **Tenant Isolation:** Projects, Brand Kit, Settings, and Notifications scoped per `user_id`

---

## Slide 5: Week 6 — Core Business Logic & Vertical Slice
- **URL Scraper:** Extracts title, exact price (`Rs.`), description, features, and images
- **10-Angle Copy Engine:** Problem–Solution, FOMO, Testimonial, Benefits, Emotional, Social Proof, Promo, Curiosity, Feature-Focused, Direct Response
- **6 Banner Templates:** Product Focus, Promotional Offer, Modern Social, Minimalist Chic, Bold Movement, Fresh Gourmet

---

## Slide 6: Live Demo Flow
1. **Landing Page (Logged Out):** Interactive hero + **Log In / Sign Up** gating
2. **Auth Modal:** Sign up a new tenant or sign in with demo account
3. **Dashboard:** Live stats, recent projects, quick-start pipeline
4. **Create Ad & Studio:** URL scrape → 10 copies → 6 templates × 4 aspect ratios → PNG/JPG export

---

## Slide 7: Week 7 Verification & Smoke Test Results
- `GET /api/health` → `200 OK`
- `POST /api/auth/login` & `/signup` → `bcrypt` + HS256 JWT verified
- Multi-tenant isolation verified (Tenant A cannot access Tenant B projects → `404`)
- `POST /api/copy/generate` (10 variations) & `POST /api/banners/generate` → `200 OK`
- `pnpm exec tsc --noEmit` & `pnpm build` → Exit code `0`

---

## Slide 8: Roadmap (Weeks 8–12)
- **Week 9:** Protected Admin Workstation (RBAC) & governance analytics
- **Week 10:** `>= 70%` automated test coverage + OWASP security audit
- **Week 11:** GitHub Actions CI/CD + Vercel/Render deployment
- **Week 12:** Final FYP Report & Viva Defense
