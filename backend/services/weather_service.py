"""Weather service integrating OpenWeatherMap when configured.

Never fabricates weather readings if an API key is missing or the service fails.
"""

import httpx

from ..config import OPENWEATHER_API_KEY


def _build_weather_advisory(temp_c: float, humidity: float, condition: str, language: str) -> str:
    cond_lower = condition.lower()
    if "rain" in cond_lower or "drizzle" in cond_lower or "thunder" in cond_lower:
        return (
            "ಮಳೆ ಸಾಧ್ಯತೆ ಇರುವುದರಿಂದ ಕೀಟನಾಶಕ ಸಿಂಪಡಣೆ ಮುಂದೂಡಿ ಮತ್ತು ಹೊಲದಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ಬಸಿಗಾಲುವೆ ಸರಿಪಡಿಸಿ."
            if language == "kn"
            else "Rain expected: postpone foliar spraying and verify field drainage channels."
        )
    if temp_c >= 35:
        return (
            "ತಾಪಮಾನ ಹೆಚ್ಚಾಗಿರುವುದರಿಂದ ಬೆಳಗ್ಗೆ ಅಥವಾ ಸಂಜೆ ನೀರಾವರಿ ನೀಡಿ ಮತ್ತು ಮಲ್ಚಿಂಗ್ ಬಳಸಿ."
            if language == "kn"
            else "High heat detected: irrigate during early morning/evening and apply mulching."
        )
    if humidity >= 80:
        return (
            "ಹೆಚ್ಚಿನ ತೇವಾಂಶ ಇರುವುದರಿಂದ ಎಲೆ ರೋಗಗಳು ಬರದಂತೆ ಬೆಳೆಗಳನ್ನು ನಿಯಮಿತವಾಗಿ ಪರಿಶೀಲಿಸಿ."
            if language == "kn"
            else "High humidity: inspect leaves closely for early fungal spots."
        )
    return (
        "ಬೆಳೆ ಚಟುವಟಿಕೆಗಳಿಗೆ ಹವಾಮಾನ ಅನುಕೂಲಕರವಾಗಿದೆ."
        if language == "kn"
        else "Weather conditions are generally favorable for routine field work."
    )


def get_weather(city: str = "Bengaluru", language: str = "en") -> dict:
    """Fetch live weather when OPENWEATHER_API_KEY is configured, else report unavailable."""
    clean_city = (city or "Bengaluru").strip()
    lang = "kn" if language == "kn" else "en"

    if not OPENWEATHER_API_KEY:
        return {
            "live_available": False,
            "city": clean_city,
            "weather": None,
            "message": (
                "Live weather data is currently unavailable because OPENWEATHER_API_KEY is not configured. "
                "Add a free OpenWeatherMap API key in your .env file and restart the server to view real-time weather."
                if lang == "en"
                else "OPENWEATHER_API_KEY ಅನ್ನು .env ಫೈಲ್‌ನಲ್ಲಿ ಸೇರಿಸದ ಕಾರಣ ನೇರ ಹವಾಮಾನ ಮಾಹಿತಿ ಪ್ರಸ್ತುತ ಲಭ್ಯವಿಲ್ಲ. "
                "ಉಚಿತ OpenWeatherMap API ಕೀ ಸೇರಿಸಿ ಸರ್ವರ್ ಮರುಪ್ರಾರಂಭಿಸಿದರೆ ನೇರ ಹವಾಮಾನ ತೋರಿಸಲಾಗುತ್ತದೆ."
            ),
            "advisory": None,
        }

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": clean_city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
    }

    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(url, params=params)
        if resp.status_code == 401:
            return {
                "live_available": False,
                "city": clean_city,
                "weather": None,
                "message": "Configured OPENWEATHER_API_KEY is invalid or not yet activated.",
                "advisory": None,
            }
        if resp.status_code == 404:
            return {
                "live_available": False,
                "city": clean_city,
                "weather": None,
                "message": f"Location '{clean_city}' was not found by the weather service. Try a nearby city or district name.",
                "advisory": None,
            }
        resp.raise_for_status()
        data = resp.json()

        main = data.get("main", {})
        wind = data.get("wind", {})
        weather_list = data.get("weather", [{}])
        condition = weather_list[0].get("main", "Clear")
        description = weather_list[0].get("description", "").title()

        temp_c = float(main.get("temp", 0.0))
        humidity = float(main.get("humidity", 0.0))
        wind_kmh = round(float(wind.get("speed", 0.0)) * 3.6, 1)

        return {
            "live_available": True,
            "city": data.get("name", clean_city),
            "country": data.get("sys", {}).get("country", ""),
            "weather": {
                "temperature_c": round(temp_c, 1),
                "feels_like_c": round(float(main.get("feels_like", temp_c)), 1),
                "humidity": round(humidity, 1),
                "pressure_hpa": main.get("pressure"),
                "wind_kmh": wind_kmh,
                "condition": condition,
                "description": description,
            },
            "message": "Live weather data retrieved from OpenWeatherMap.",
            "advisory": _build_weather_advisory(temp_c, humidity, condition, lang),
        }
    except Exception as exc:
        return {
            "live_available": False,
            "city": clean_city,
            "weather": None,
            "message": f"Unable to reach live weather service right now ({exc}).",
            "advisory": None,
        }
