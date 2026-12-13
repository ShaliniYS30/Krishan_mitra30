"""KisanMitra FastAPI application entrypoint.

Start from the project root with:
    uvicorn backend.main:app --reload
"""

from contextlib import asynccontextmanager
from pathlib import Path
import sys
from typing import Optional

# Allow running either `uvicorn backend.main:app` from project root
# or `uvicorn main:app` from inside `backend/`.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = "backend"

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .auth import get_optional_user
from .config import CORS_ORIGINS, FRONTEND_DIR, OPENWEATHER_API_KEY, UPLOADS_DIR
from .database import db_session, init_db
from .models import UserPublic
from .routes import (
    auth_routes,
    chatbot_routes,
    crop_routes,
    disease_routes,
    market_routes,
    schemes_routes,
    weather_routes,
)
from .services.disease_service import _resolve_model_paths


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite tables, seed data, and upload directories on startup."""
    init_db()
    yield


app = FastAPI(
    title="KisanMitra – Smart Agriculture Assistant API",
    description=(
        "Multilingual, voice-enabled smart agriculture backend with SQLite persistence, "
        "ML crop recommendation, modular disease detection, market info, schemes, and weather."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(auth_routes.router)
app.include_router(crop_routes.router)
app.include_router(disease_routes.router)
app.include_router(chatbot_routes.router)
app.include_router(market_routes.router)
app.include_router(schemes_routes.router)
app.include_router(weather_routes.router)


@app.get("/api/health", tags=["System"])
def health_check():
    """Verify server and database readiness."""
    model_file, _ = _resolve_model_paths()
    return {
        "status": "ok",
        "app": "KisanMitra",
        "crop_ml_ready": True,
        "disease_model_available": model_file is not None,
        "weather_api_configured": bool(OPENWEATHER_API_KEY),
    }


@app.get("/api/dashboard/summary", tags=["System"])
def dashboard_summary(current_user: Optional[UserPublic] = Depends(get_optional_user)):
    """Provide summary metrics for the Home dashboard."""
    with db_session() as conn:
        schemes_count = conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]
        market_count = conn.execute("SELECT COUNT(DISTINCT crop) FROM market_prices").fetchone()[0]
        if current_user:
            crop_runs = conn.execute(
                "SELECT COUNT(*) FROM crop_recommendations WHERE user_id = ?",
                (current_user.id,),
            ).fetchone()[0]
            disease_runs = conn.execute(
                "SELECT COUNT(*) FROM disease_records WHERE user_id = ?",
                (current_user.id,),
            ).fetchone()[0]
            chat_runs = conn.execute(
                "SELECT COUNT(*) FROM chat_messages WHERE user_id = ?",
                (current_user.id,),
            ).fetchone()[0]
            recent_crops = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT recommended_crop, confidence, location, created_at
                    FROM crop_recommendations
                    WHERE user_id = ?
                    ORDER BY id DESC LIMIT 3
                    """,
                    (current_user.id,),
                ).fetchall()
            ]
        else:
            crop_runs = conn.execute("SELECT COUNT(*) FROM crop_recommendations").fetchone()[0]
            disease_runs = conn.execute("SELECT COUNT(*) FROM disease_records").fetchone()[0]
            chat_runs = conn.execute("SELECT COUNT(*) FROM chat_messages").fetchone()[0]
            recent_crops = []

    model_file, _ = _resolve_model_paths()
    return {
        "schemes_count": schemes_count,
        "market_crops_count": market_count,
        "crop_recommendations_count": crop_runs,
        "disease_uploads_count": disease_runs,
        "chat_queries_count": chat_runs,
        "recent_crops": recent_crops,
        "disease_model_available": model_file is not None,
        "weather_api_configured": bool(OPENWEATHER_API_KEY),
    }


# Serve uploaded leaf images and static frontend assets directly through FastAPI
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_frontend():
    """Open the KisanMitra dashboard at the root URL."""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "KisanMitra backend is running. Visit /docs for Swagger UI."}
