# Weekly Progress Report: Week 8

**Project:** PTUT-PRJ-061 – AdCraft AI: Multi-Variant Social Media Ad Copy & Banner Generator  
**Student:** Aezad Ali  
**Student ID:** 24-ST-085  
**Week:** 8 of 16 (Secondary Modules & Third-Party APIs)

**Repository:** [View the repository on GitHub](https://github.com/aezadali/adcraft)


### 1. Work Completed

This week focused on strengthening third-party AI integrations, error fallbacks, and secondary workspace productivity features including advanced filtering and batch project operations. The main tasks completed were:

- Hardened Google Gemini API integration (`backend/app/services/gemini_service.py` and `backend/app/services/ai_banner_service.py`) with automatic fallback to the 10-angle framework engine and Pillow banner renderer whenever external API calls are unavailable.
- Added multi-criteria filtering on `GET /api/projects` (`backend/app/api/projects.py` and `backend/app/services/project_service.py`) supporting search query (`q`), campaign `status` (`Ready`, `Draft`), `template_id`, and sort order.
- Implemented batch campaign operations (`POST /api/projects/batch-delete` and `PATCH /api/projects/batch-status`) in both the FastAPI backend and the Next.js **My Projects** UI (`src/components/App.tsx`, `src/lib/api.ts`).
- Added multi-select checkboxes and a contextual batch action bar (**Mark Ready**, **Mark Draft**, **Delete Selected**, **Clear**) with toast notifications.

### 2. Verified Deliverables

The main deliverables for this week are the resilient external API fallbacks, advanced project filters, and batch operations. The following checks were carried out:

- Automated API tests verified `GET /api/projects?status=Ready`, `GET /api/projects?template_id=product_focus`, `PATCH /api/projects/batch-status`, and `POST /api/projects/batch-delete`.
- Verified Gemini fallback behavior returns all 10 structured ad copy variations (`200 OK`) when external Gemini requests are blocked or rate-limited.
- Verified TypeScript (`pnpm exec tsc --noEmit`) and production build (`pnpm build`) compile cleanly.

### 3. Next Week Objectives

Next week I will move into **Week 9: Admin Workstation & Consumer UX Polish**, adding Role-Based Access Control (RBAC) and system-wide governance telemetry. The planned tasks are:

- Build the protected Admin Workstation (`/admin` view and `/api/admin/*` endpoints) guarded by `require_admin` RBAC.
- Implement governance analytics and telemetry charts (template popularity, format distribution, user counts, and active sessions).
- Polish consumer UX with toast notifications and responsive mobile layouts.
