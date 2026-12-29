import os
from pathlib import Path
from dotenv import load_dotenv

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
BANNERS_DIR = STATIC_DIR / "banners"
UPLOADS_DIR = STATIC_DIR / "uploads"

# Ensure directories exist
BANNERS_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Load .env file
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")

class Settings:
    PROJECT_NAME: str = "AdCraft AI Backend"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Server config
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Security & External APIs
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_TEXT_MODEL: str = os.getenv("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "adcraft-ai-dev-jwt-secret-key-2026")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24 * 7
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "*"
    ]
    
    # Storage
    BASE_DIR: Path = BASE_DIR
    STATIC_DIR: Path = STATIC_DIR
    BANNERS_DIR: Path = BANNERS_DIR
    UPLOADS_DIR: Path = UPLOADS_DIR
    BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")

settings = Settings()
