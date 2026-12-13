"""Weather information API routes."""

from fastapi import APIRouter, Query

from ..services.weather_service import get_weather

router = APIRouter(prefix="/api/weather", tags=["Weather"])


@router.get("")
def fetch_weather(
    city: str = Query(default="Bengaluru", min_length=2, max_length=100),
    language: str = Query(default="en", pattern="^(en|kn)$"),
):
    """Return live weather if an API key is configured, otherwise an honest status."""
    return get_weather(city=city, language=language)
