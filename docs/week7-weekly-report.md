# Weekly Progress Report: Week 7

**Project:** PTUT-PRJ-061 – AdCraft AI: Multi-Variant Social Media Ad Copy & Banner Generator  
**Student:** Aezad Ali  
**Student ID:** 24-ST-085  
**Week:** 7 of 16 (Working Prototype Assembly and End-to-End Testing)

## Mid Term Progress Rport: https://docs.google.com/document/d/1GGBPBRkquKMvRmLDg8Rx5f1Zb2YZtO5-Pqv2oaEXVN4/edit?usp=sharing


### 1. Work Completed

This week focused on assembling the complete AdCraft AI application workflow and validating the end-to-end working prototype ahead of the Week 8 Mid-Term Evaluation. All core modules developed across the previous weeks were integrated into a unified user flow connecting the Next.js 16 frontend, FastAPI backend, SQLite database, Google Gemini AI, and Pillow banner engine. The main tasks completed were:

- Assembled and connected all 10 core operational modules: Landing Page & Authentication, User Dashboard, Create Ad workflow, Product URL Scraper, AI Advertising Copy Generator, Automated Banner Studio, My Projects, Brand Kit, Application Settings, and Logout & Session Management.
- Verified the complete system demonstration flow from user login/registration through URL scraping, 10-angle ad copy generation, 6-template / 4-dimension banner rendering, Brand Kit customization, PNG/JPG export, project saving, and session termination.
- Executed an automated end-to-end smoke test suite (`verify_week5_7.py`) using FastAPI `TestClient` covering health checks, `bcrypt` password verification, HS256 JWT generation, multi-tenant signup and data isolation, ad copy generation, banner rendering, and server-side session revocation.
- Compiled the formal **Mid-Term Progress Report** summarizing Weeks 1–7 achievements, technology stack, demonstration workflow, technical challenges, and remaining roadmap items for the Week 8 Mid-Term Working Prototype Gate.

With the end-to-end prototype assembled and validated, the system is ready for live demonstration and faculty supervisor evaluation.

### 2. Verified Deliverables

The main deliverables for this week are the assembled working prototype, the automated smoke test results, and the Mid-Term Progress Report. The following checks were carried out:

- Automated FastAPI `TestClient` smoke test (`verify_week5_7.py`) passed all 9 backend test cases: API Health Check, Demo Login, `bcrypt` Password Verification, JWT Token Generation, Multi-Tenant Signup, User Data Isolation, Ad Copy Generation, Banner Rendering, and Session Revocation (`ALL_WEEK5_WEEK7_SMOKE_CHECKS_PASSED`).
- Frontend verification checks passed with exit code `0` for both TypeScript Compilation (`pnpm exec tsc --noEmit`) and the Next.js Production Build (`pnpm build`).
- Live browser walkthrough on `http://localhost:3000` confirmed Landing Page auth gating, Demo/User login, Dashboard analytics and recent projects, Create Ad & Studio workflows, Brand Kit/Settings integration, and Log Out session reset.
- Mid-Term Progress Report reviewed against Weeks 1–7 milestones and PTUT FYP evaluation criteria.

### 3. Next Week Objectives

Next week is **Week 8: Mid-Term Evaluation & Working Prototype Demonstration**, where I will present the live prototype to the faculty supervisor and address evaluation feedback before moving into advanced features. The planned tasks are:

- Deliver the live Working Prototype Demonstration following the end-to-end workflow (Auth → Dashboard → Create Ad → Studio Export → My Projects → Brand Kit/Settings → Logout).
- Submit and review the Mid-Term Progress Report with the faculty supervisor and record any feedback or rubric refinements.
- Begin planning and implementing the next-phase enhancements (advanced RBAC / Admin Workstation, expanded automated test coverage, security auditing, and cloud deployment preparation).
