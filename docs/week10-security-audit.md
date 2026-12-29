# AdCraft AI — Week 10 Automated Testing & OWASP Security Audit

**Project:** PTUT-PRJ-061 – AdCraft AI: Multi-Variant Social Media Ad Copy & Banner Generator  
**Student:** Aezad Ali (`24-ST-085`)  
**Audit Date:** 2026-12-28  

---

## 1. Automated Test Suite & Code Coverage (`>= 70%` Target)

Executed via `pytest --cov=backend/app --cov-report=term-missing backend/tests/test_core_suite.py`:

- **Total Tests Passed:** `7 / 7` (`100%` pass rate)
- **Overall Backend Coverage:** **71%** (`3240` statements, `951` missed) — meets the `>= 70%` Week 10 gate.

| Module | Coverage | Scope Verified |
| :--- | :---: | :--- |
| `app/models/schemas.py` | 100% | Request/response validation schemas |
| `app/services/analytics_service.py` | 100% | Per-user dashboard metrics |
| `app/services/admin_service.py` | 97% | RBAC governance overview, role updates, user removal |
| `app/services/settings_service.py` | 92% | Tenant settings CRUD |
| `app/services/brand_kit_service.py` | 91% | Tenant Brand Kit CRUD |
| `app/api/auth.py` | 90% | Signup, login, `/me`, logout, `require_admin` RBAC |
| `app/services/security.py` | 89% | XSS text sanitization & SSRF URL guard |
| `app/services/auth_service.py` | 80% | `bcrypt` hashing, HS256 JWT, session revocation |
| `app/services/project_service.py` | 76% | Tenant-scoped CRUD, filters, batch status/delete |
| `app/services/gemini_service.py` | 72% | Gemini text/image pipeline + deterministic fallback |

---

## 2. OWASP Top 10 Security Controls Implemented

| OWASP Category | Mitigation Implemented | File(s) |
| :--- | :--- | :--- |
| **A01 Broken Access Control** | Multi-tenant `user_id` scoping on projects, brand kits, settings, and notifications; `require_admin` (`401`/`403`) RBAC guard on `/api/admin/*`. | `backend/app/api/auth.py`, `backend/app/api/admin.py`, `backend/app/services/project_service.py` |
| **A02 Cryptographic Failures** | `bcrypt` (`12` rounds) password hashing + signed HS256 JWT tokens with `jti` server-side revocation. | `backend/app/services/auth_service.py` |
| **A03 Injection / XSS** | Parameterized SQLite queries (`?` placeholders) across all services; `sanitize_text()` strips `<script>`/HTML tags and control characters from user & project inputs. | `backend/app/services/security.py`, `backend/app/services/*.py` |
| **A05 Security Misconfiguration** | HTTP security headers middleware (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `X-XSS-Protection`, `Permissions-Policy`). | `backend/app/main.py` |
| **A06 Vulnerable Components** | Next.js `16.5.3` security upgrade committed on branch `chore/next-16.5.3-security` (`ff948ab`) ready to fast-forward/merge into `main`. | `package.json`, `pnpm-lock.yaml` |
| **A10 SSRF** | `validate_safe_external_url()` restricts scraper targets to `http://`/`https://` and blocks `localhost`, private RFC1918 ranges, loopback (`127.0.0.0/8`), and cloud metadata IPs (`169.254.169.254`). | `backend/app/services/security.py`, `backend/app/api/scraper.py` |
