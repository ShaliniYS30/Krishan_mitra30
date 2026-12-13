"""Application configuration for KisanMitra.

Loads optional environment variables from a `.env` file in the project root.
All core features work locally without requiring paid external API keys.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

# Resolve key directories relative to this file so startup works from
# either the project root (`uvicorn backend.main:app`) or `backend/` (`uvicorn main:app`).
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
MODELS_DIR = BACKEND_DIR / "models"
UPLOADS_DIR = BACKEND_DIR / "uploads"

# Load `.env` if present (never fail if absent)
load_dotenv(PROJECT_ROOT / ".env")

SECRET_KEY: str = os.getenv("SECRET_KEY", "kisanmitra-local-dev-secret-key-change-me")
JWT_ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "24"))

_raw_db_path = os.getenv("DATABASE_PATH", str(BACKEND_DIR / "kisanmitra.db"))
DATABASE_PATH: Path = (
    Path(_raw_db_path)
    if Path(_raw_db_path).is_absolute()
    else (PROJECT_ROOT / _raw_db_path)
)

OPENWEATHER_API_KEY: str = os.getenv("OPENWEATHER_API_KEY", "").strip()
MARKET_API_KEY: str = os.getenv("MARKET_API_KEY", "").strip()
MARKET_API_URL: str = os.getenv("MARKET_API_URL", "").strip()

DISEASE_MODEL_PATH: str = os.getenv("DISEASE_MODEL_PATH", "").strip()
DISEASE_LABELS_PATH: str = os.getenv("DISEASE_LABELS_PATH", "").strip()

CORS_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000"
    ).split(",")
    if origin.strip()
]
