"""Market price service with clean Sample vs Live API provider separation."""

from abc import ABC, abstractmethod
from typing import Optional
import httpx

from ..config import MARKET_API_KEY, MARKET_API_URL
from ..database import db_session


class MarketPriceProvider(ABC):
    """Abstract interface so real mandi price APIs can be plugged in seamlessly."""

    @abstractmethod
    def fetch_prices(
        self, crop: Optional[str] = None, location: Optional[str] = None
    ) -> dict:
        """Return market prices with explicit `data_source` metadata."""


class SampleMarketPriceProvider(MarketPriceProvider):
    """SQLite-backed sample mandi dataset for local execution & demos."""

    def fetch_prices(
        self, crop: Optional[str] = None, location: Optional[str] = None
    ) -> dict:
        query = (
            "SELECT id, crop, variety, location, state, min_price, max_price, "
            "modal_price, unit, updated_date FROM market_prices WHERE 1=1"
        )
        params: list[str] = []

        if crop and crop.strip() and crop.strip().lower() != "all":
            query += " AND LOWER(crop) LIKE ?"
            params.append(f"%{crop.strip().lower()}%")

        if location and location.strip() and location.strip().lower() != "all":
            query += " AND LOWER(location) LIKE ?"
            params.append(f"%{location.strip().lower()}%")

        query += " ORDER BY crop ASC, location ASC"

        with db_session() as conn:
            rows = [dict(r) for r in conn.execute(query, params).fetchall()]
            crops = [
                r[0]
                for r in conn.execute(
                    "SELECT DISTINCT crop FROM market_prices ORDER BY crop ASC"
                ).fetchall()
            ]
            locations = [
                r[0]
                for r in conn.execute(
                    "SELECT DISTINCT location FROM market_prices ORDER BY location ASC"
                ).fetchall()
            ]

        return {
            "data_source": "sample",
            "is_live": False,
            "notice": (
                "Showing local sample mandi prices for demonstration. "
                "Configure MARKET_API_KEY and MARKET_API_URL in .env to connect a live market feed."
            ),
            "notice_kn": (
                "ಇವು ಪ್ರದರ್ಶನಕ್ಕಾಗಿ ನೀಡಿರುವ ಮಾದರಿ ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳಾಗಿವೆ (Live ಅಲ್ಲ). "
                "ನೇರ ಮಾರುಕಟ್ಟೆ ದರಗಳಿಗಾಗಿ .env ನಲ್ಲಿ MARKET_API_KEY ಮತ್ತು MARKET_API_URL ಸೇರಿಸಿ."
            ),
            "available_crops": crops,
            "available_locations": locations,
            "prices": rows,
        }


class LiveMarketPriceProvider(MarketPriceProvider):
    """Adapter for external live market price APIs (e.g., data.gov.in Agmarknet)."""

    def __init__(self, api_url: str, api_key: str) -> None:
        self.api_url = api_url
        self.api_key = api_key
        self.fallback = SampleMarketPriceProvider()

    def fetch_prices(
        self, crop: Optional[str] = None, location: Optional[str] = None
    ) -> dict:
        params: dict[str, str] = {"api-key": self.api_key, "format": "json", "limit": "50"}
        if crop and crop.strip() and crop.strip().lower() != "all":
            params["filters[commodity]"] = crop.strip()
        if location and location.strip() and location.strip().lower() != "all":
            params["filters[market]"] = location.strip()

        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.get(self.api_url, params=params)
                resp.raise_for_status()
                payload = resp.json()

            records = payload.get("records", [])
            prices = []
            for idx, rec in enumerate(records, start=1):
                prices.append(
                    {
                        "id": idx,
                        "crop": rec.get("commodity", "Unknown"),
                        "variety": rec.get("variety", "Standard"),
                        "location": rec.get("market", rec.get("district", "Unknown")),
                        "state": rec.get("state", ""),
                        "min_price": float(rec.get("min_price", 0) or 0),
                        "max_price": float(rec.get("max_price", 0) or 0),
                        "modal_price": float(rec.get("modal_price", 0) or 0),
                        "unit": "INR / Quintal",
                        "updated_date": rec.get("arrival_date", ""),
                    }
                )

            crops = sorted({p["crop"] for p in prices})
            locations = sorted({p["location"] for p in prices})
            return {
                "data_source": "live",
                "is_live": True,
                "notice": "Live market prices fetched from configured external market API.",
                "notice_kn": "ಸಂಪರ್ಕಿತ ಬಾಹ್ಯ API ನಿಂದ ನೇರ ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳನ್ನು ಪಡೆಯಲಾಗಿದೆ.",
                "available_crops": crops,
                "available_locations": locations,
                "prices": prices,
            }
        except Exception as exc:
            sample_result = self.fallback.fetch_prices(crop=crop, location=location)
            sample_result["notice"] = (
                f"Live market API request failed ({exc}). Showing clearly labeled sample data instead."
            )
            return sample_result


def get_market_prices(
    crop: Optional[str] = None, location: Optional[str] = None
) -> dict:
    """Select Live provider when configured, otherwise Sample provider."""
    if MARKET_API_KEY and MARKET_API_URL:
        provider: MarketPriceProvider = LiveMarketPriceProvider(
            MARKET_API_URL, MARKET_API_KEY
        )
    else:
        provider = SampleMarketPriceProvider()
    return provider.fetch_prices(crop=crop, location=location)
