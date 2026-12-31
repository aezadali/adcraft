import json
import os
import tempfile
from pathlib import Path
from dotenv import load_dotenv

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))

if IS_VERCEL:
    RUNTIME_DIR = Path(tempfile.gettempdir()) / "adcraft"
else:
    RUNTIME_DIR = BASE_DIR

STATIC_DIR = RUNTIME_DIR / "static"
BANNERS_DIR = STATIC_DIR / "banners"
UPLOADS_DIR = STATIC_DIR / "uploads"
DB_PATH = RUNTIME_DIR / "adcraft.db"

# Ensure writable directories exist (never fail import on read-only FS)
try:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    BANNERS_DIR.mkdir(parents=True, exist_ok=True)
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
except OSError:
    pass

# Load .env file (local development)
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")


def _load_cors_origins() -> list:
    defaults = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "https://adcraft-ai-three.vercel.app",
    ]
    raw = os.getenv("CORS_ORIGINS", "").strip()
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                for item in parsed:
                    if isinstance(item, str) and item not in defaults and item != "*":
                        defaults.append(item.rstrip("/"))
        except Exception:
            for item in raw.split(","):
                cleaned = item.strip().rstrip("/")
                if cleaned and cleaned not in defaults and cleaned != "*":
                    defaults.append(cleaned)
    return defaults


class Settings:
    PROJECT_NAME: str = "AdCraft AI Backend"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    IS_VERCEL: bool = IS_VERCEL

    # Server config
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "production" if IS_VERCEL else "development")

    # Security & External APIs
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_TEXT_MODEL: str = os.getenv("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "adcraft-ai-dev-jwt-secret-key-2026")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24 * 7

    # Stripe Payment Config
    STRIPE_SECRET_KEY: str = os.getenv("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET: str = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    STRIPE_PRICE_ID_PREMIUM: str = os.getenv("STRIPE_PRICE_ID_PREMIUM", "")
    FRONTEND_URL: str = os.getenv(
        "FRONTEND_URL",
        "https://adcraft-ai-three.vercel.app" if IS_VERCEL else "http://localhost:3000",
    )

    # CORS
    CORS_ORIGINS: list = _load_cors_origins()

    # Storage
    BASE_DIR: Path = BASE_DIR
    RUNTIME_DIR: Path = RUNTIME_DIR
    STATIC_DIR: Path = STATIC_DIR
    BANNERS_DIR: Path = BANNERS_DIR
    UPLOADS_DIR: Path = UPLOADS_DIR
    DB_PATH: Path = DB_PATH
    BASE_URL: str = os.getenv(
        "BASE_URL",
        "https://adcraft-eight-steel.vercel.app" if IS_VERCEL else "http://localhost:8000",
    )


settings = Settings()
