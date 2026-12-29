# Weekly Progress Report: Week 9

**Project:** PTUT-PRJ-061 – AdCraft AI: Multi-Variant Social Media Ad Copy & Banner Generator  
**Student:** Aezad Ali  
**Student ID:** 24-ST-085  
**Week:** 9 of 16 (Admin Workstation & Consumer UX Polish)

**Repository:** [View the repository on GitHub](https://github.com/aezadali/adcraft)


### 1. Work Completed

This week focused on building a Role-Based Access Control (RBAC) protected **Admin Workstation** with governance telemetry, alongside consumer UX polish and toast notifications. The main tasks completed were:

- Implemented backend RBAC dependencies (`require_authenticated_user`, `require_admin`) in `backend/app/api/auth.py` and seeded an Admin account (`admin@auralabs.com`) in `backend/app/db/database.py`.
- Built `AdminService` (`backend/app/services/admin_service.py`) and `/api/admin/*` endpoints (`backend/app/api/admin.py`) providing system-wide telemetry (`GET /api/admin/overview`), role management (`PATCH /api/admin/users/{id}/role`), and tenant account removal (`DELETE /api/admin/users/{id}`).
- Built the **Admin Portal** view (`AdminPortal` in `src/components/App.tsx`) featuring KPI cards, horizontal telemetry bar charts for template and format usage, status badges, and an RBAC user management table with `403` protection for non-admin users.
- Polished consumer UX with consistent toast notifications across Projects, Studio, Brand Kit, Settings, and Admin actions, plus responsive sidebar/mobile layout support.

### 2. Verified Deliverables

The main deliverables for this week are the RBAC-protected Admin Workstation and telemetry analytics. The following checks were carried out:

- Automated RBAC tests verified that unauthenticated requests to `/api/admin/overview` return `401`, non-admin users receive `403 Forbidden`, and Admin users receive `200 OK` with live telemetry.
- Verified role updates (`PATCH /api/admin/users/{id}/role`), invalid role rejection (`400`), self-deletion protection (`400`), and tenant removal (`200`).
- Verified TypeScript (`pnpm exec tsc --noEmit`) and production build (`pnpm build`) pass with exit code `0`.

### 3. Next Week Objectives

Next week I will move into **Week 10: Automated Testing & Security Audits**, establishing formal test coverage (`>= 70%`) and hardening the application against OWASP Top 10 risks. The planned tasks are:

- Write a comprehensive `pytest` suite achieving `>= 70%` code coverage across backend domain logic and APIs.
- Implement OWASP Top 10 mitigations (XSS sanitization, SSRF URL validation, HTTP security headers, and dependency security review).
- Document all test coverage metrics and security controls in a formal Security & Testing Audit report.
