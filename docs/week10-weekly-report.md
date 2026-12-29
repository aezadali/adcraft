# Weekly Progress Report: Week 10

**Project:** PTUT-PRJ-061 – AdCraft AI: Multi-Variant Social Media Ad Copy & Banner Generator  
**Student:** Aezad Ali  
**Student ID:** 24-ST-085  
**Week:** 10 of 16 (Automated Testing & Security Audits)

**Audit Report:** [docs/week10-security-audit.md](file:///d:/PTUT/5th%20Semester/PROJECT%20I/MyProject/AdCraft-AI/docs/week10-security-audit.md)


### 1. Work Completed

This week focused on automated quality assurance and OWASP Top 10 security hardening across the AdCraft AI backend and frontend. The main tasks completed were:

- Created the automated `pytest` test suite (`backend/tests/test_core_suite.py`) covering security helpers, health/headers, full JWT + `bcrypt` auth lifecycle, multi-tenant project CRUD/filtering/batch operations, Brand Kit, Settings, Notifications, Analytics, Admin RBAC, scraper SSRF blocking, copy generation, and all 6 banner templates.
- Implemented OWASP Top 10 input sanitization and SSRF protection (`backend/app/services/security.py`): `sanitize_text()` strips `<script>`/HTML tags from user and project inputs, and `validate_safe_external_url()` blocks non-HTTP schemes, `localhost`, private IPv4 ranges, and cloud metadata IPs (`169.254.169.254`).
- Added HTTP security headers middleware in `backend/app/main.py` (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `X-XSS-Protection`, `Permissions-Policy`).
- Prepared the Week 10 Security & Test Coverage Audit Report (`docs/week10-security-audit.md`) and verified the Next.js `16.5.3` security patch commit (`ff948ab` on `chore/next-16.5.3-security`).

### 2. Verified Deliverables

The main deliverables for this week are the `>= 70%` code coverage test suite and OWASP security hardening. The following checks were carried out:

- `pytest --cov=backend/app --cov-report=term-missing backend/tests/test_core_suite.py` passed **7 / 7 tests** with **71% total backend coverage** (`80%–100%` across core auth, admin, security, schemas, brand kit, settings, and analytics modules).
- Verified SSRF protection blocks `127.0.0.1`, `localhost`, `192.168.1.10`, `169.254.169.254`, and `ftp://` URLs with `400 Bad Request` / `ValueError`.
- Verified `X-Content-Type-Options` and `X-Frame-Options` security headers on API responses, plus `pnpm exec tsc --noEmit` and `pnpm build` passing with exit code `0`.

### 3. Next Week Objectives

Next week I will move into **Week 11: Zero-Cost Cloud Deployment & CI/CD**, automating continuous integration and preparing production deployment. The planned tasks are:

- Configure a GitHub Actions CI workflow (`.github/workflows/ci.yml`) running `pytest` and Next.js `tsc` / `build` checks on push.
- Prepare deployment configurations for frontend (Vercel) and backend (Render) with environment variables and SSL.
- Verify live production health checks and public URLs.
