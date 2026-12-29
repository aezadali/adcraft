# Weekly Progress Report: Week 5

**Project:** PTUT-PRJ-061 – AdCraft AI: Multi-Variant Social Media Ad Copy & Banner Generator  
**Student:** Aezad Ali  
**Student ID:** 24-ST-085  
**Week:** 5 of 12 (Project Scaffolding & Core Auth Layer)

**Repository:** [View the repository on GitHub](https://github.com/aezadali/adcraft)


### 1. Work Completed

This week focused on transitioning from system design into active implementation by setting up the project scaffolding, database persistence layer, and multi-tenant user authentication. The goal was to establish a clean full-stack codebase and secure account management so that core business features in the coming weeks can operate within isolated user workspaces. The main tasks completed were:

- Initialized the Git repository (`github.com/aezadali/adcraft`) with `.gitignore`, `.env.example`, and branch structure for ongoing development.
- Configured the full-stack directory scaffolding separating the Next.js 16 (App Router + TypeScript) frontend (`src/`) and the Python FastAPI backend (`backend/app/`).
- Verified the SQLite database connection (`backend/adcraft.db`) and initialized indexed multi-tenant tables (`users`, `sessions`, `projects`, `brand_kit`, `settings`, `notifications`, `downloads_log`, and `analytics`).
- Implemented secure multi-tenant user authentication (`POST /api/auth/signup`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`) using `bcrypt` password hashing (12 rounds) and signed HS256 JWT sessions with server-side session revocation, plus `user_id` scoping across projects, brand kits, settings, and notifications.

The authentication flow was also integrated into the frontend Landing Page and Dashboard (`LandingPage.tsx` and `App.tsx`) so unauthenticated visitors see **Log In** and **Sign Up** options first and access their workspace only after signing in.

### 2. Verified Deliverables

The main deliverables for this week are the scaffolded full-stack codebase and verified multi-tenant authentication layer in the project repository. The following checks were carried out:

- Git repository, Next.js frontend, and FastAPI backend scaffolding verified with `pnpm exec tsc --noEmit`, `pnpm build`, and Python `py_compile` (all exited with code `0`).
- Database schema creation, indexes (`idx_projects_user_id`, `idx_notifications_user_id`, `idx_sessions_user_id`, `idx_users_email`), and default demo account seeding (`aezad@auralabs.com`) verified in SQLite.
- `bcrypt` password hashing (`$2b$`) and signed 3-part HS256 JWT issuance/revocation verified via automated API tests (`POST /api/auth/signup`, `/login`, `/me`, `/logout`).
- Multi-tenant isolation verified end-to-end: a newly registered user starts with `0` projects and cannot access another user's project (`404 Not Found`).

### 3. Next Week Objectives

Next week I will move from project scaffolding and authentication to implementing the Core Business Logic and Vertical Slice. The goal is to build the primary product scraping, ad copy generation, and banner rendering engines and connect them end-to-end between the frontend UI, backend API, and database. The planned tasks are:

- Implement the primary core domain engines (product URL scraper, 10-angle ad copy generator, and Pillow-based banner template renderer).
- Set up server-side Pydantic input validation and structured error handling across all core API endpoints.
- Complete the end-to-end vertical slice connecting the Next.js Studio and Create Ad UI to the FastAPI backend and SQLite persistence.
