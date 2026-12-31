import os
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from .config import settings
from .db.database import init_db
from .api.scraper import router as scraper_router
from .api.copy_generation import router as copy_router
from .api.banners import router as banners_router
from .api.pipeline import router as pipeline_router
from .api.projects import router as projects_router
from .api.brand_kit import router as brand_kit_router
from .api.settings import router as settings_router
from .api.notifications import router as notifications_router
from .api.analytics import router as analytics_router
from .api.auth import router as auth_router
from .api.admin import router as admin_router
from .api.billing import router as billing_router

# Initialize database schema
init_db()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend API for AdCraft AI — Multi-Variant Social Media Ad Copy & Banner Generator",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    return response

# Mount static directory for generated banners and uploads
app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")

# Include Routers
app.include_router(scraper_router, prefix=settings.API_V1_STR)
app.include_router(copy_router, prefix=settings.API_V1_STR)
app.include_router(banners_router, prefix=settings.API_V1_STR)
app.include_router(pipeline_router, prefix=settings.API_V1_STR)
app.include_router(projects_router, prefix=settings.API_V1_STR)
app.include_router(brand_kit_router, prefix=settings.API_V1_STR)
app.include_router(settings_router, prefix=settings.API_V1_STR)
app.include_router(notifications_router, prefix=settings.API_V1_STR)
app.include_router(analytics_router, prefix=settings.API_V1_STR)
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(admin_router, prefix=settings.API_V1_STR)
app.include_router(billing_router, prefix=settings.API_V1_STR)

# Custom Validation Error Handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first_msg = errors[0]["msg"] if errors else "Invalid request data"
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": first_msg,
                "details": {"errors": errors}
            }
        }
    )

@app.get("/", tags=["Root"])
def root():
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "operational",
        "documentation": "/docs",
        "endpoints": {
            "health": "/api/health",
            "scrape": "/api/products/scrape",
            "copy": "/api/copy/generate",
            "banners": "/api/banners/generate",
            "templates": "/api/banners/templates",
            "formats": "/api/banners/formats",
            "pipeline": "/api/pipeline/run",
            "projects": "/api/projects",
            "brand_kit": "/api/brand-kit",
            "settings": "/api/settings",
            "notifications": "/api/notifications",
            "analytics": "/api/analytics/dashboard",
            "auth": "/api/auth"
        }
    }

@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "gemini_api_configured": bool(settings.GEMINI_API_KEY),
    }
