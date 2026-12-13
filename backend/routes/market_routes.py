"""Market price API routes."""

from typing import Optional

from fastapi import APIRouter, Query

from ..services.market_service import get_market_prices

router = APIRouter(prefix="/api/market", tags=["Market Prices"])


@router.get("/prices")
def fetch_market_prices(
    crop: Optional[str] = Query(default=None, description="Filter by crop name"),
    location: Optional[str] = Query(default=None, description="Filter by market location"),
):
    """Return crop mandi prices with explicit `data_source` ('sample' or 'live')."""
    return get_market_prices(crop=crop, location=location)
