"""Automated API integration tests for KisanMitra."""

import io
from pathlib import Path
import sys

from fastapi.testclient import TestClient
from PIL import Image
import pytest

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend import config, database  # noqa: E402
from backend.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    """Use a fresh temporary SQLite database and upload dir per test session."""
    test_db = tmp_path / "test_kisanmitra.db"
    test_uploads = tmp_path / "uploads"
    monkeypatch.setattr(config, "DATABASE_PATH", test_db)
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)
    monkeypatch.setattr(config, "UPLOADS_DIR", test_uploads)
    monkeypatch.setattr(database, "UPLOADS_DIR", test_uploads)
    from backend.services import disease_service

    monkeypatch.setattr(disease_service, "UPLOADS_DIR", test_uploads)
    database.init_db()


def test_health_and_frontend_served():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "ok"
        assert data["crop_ml_ready"] is True

        home = client.get("/")
        assert home.status_code == 200
        assert "KisanMitra" in home.text


def test_auth_lifecycle_register_login_profile_logout():
    with TestClient(app) as client:
        reg_payload = {
            "full_name": "Basavaraj Patil",
            "phone": "9988776655",
            "email": "basavaraj@example.com",
            "password": "securepass123",
            "location": "Mandya",
            "preferred_language": "kn",
            "farm_size_acres": 4.5,
            "primary_crops": "Ragi, Paddy",
        }
        reg_res = client.post("/api/auth/register", json=reg_payload)
        assert reg_res.status_code == 201
        token = reg_res.json()["access_token"]
        assert reg_res.json()["user"]["full_name"] == "Basavaraj Patil"

        # Duplicate phone fails with 409
        dup_res = client.post("/api/auth/register", json=reg_payload)
        assert dup_res.status_code == 409

        # Profile GET & PUT
        headers = {"Authorization": f"Bearer {token}"}
        me_res = client.get("/api/auth/me", headers=headers)
        assert me_res.status_code == 200
        assert me_res.json()["location"] == "Mandya"

        upd_res = client.put(
            "/api/auth/me",
            headers=headers,
            json={"location": "Mysuru", "farm_size_acres": 5.0},
        )
        assert upd_res.status_code == 200
        assert upd_res.json()["location"] == "Mysuru"
        assert upd_res.json()["farm_size_acres"] == 5.0

        # Logout revokes token
        logout_res = client.post("/api/auth/logout", headers=headers)
        assert logout_res.status_code == 200
        after_logout = client.get("/api/auth/me", headers=headers)
        assert after_logout.status_code == 401

        # Re-login works
        login_res = client.post(
            "/api/auth/login",
            json={"phone": "9988776655", "password": "securepass123"},
        )
        assert login_res.status_code == 200
        assert login_res.json()["access_token"]


def test_crop_recommendation_ml_and_validation():
    with TestClient(app) as client:
        res = client.post(
            "/api/crops/recommend",
            json={
                "nitrogen": 82,
                "phosphorus": 46,
                "potassium": 40,
                "ph": 6.4,
                "temperature": 25.0,
                "humidity": 82.0,
                "rainfall": 220.0,
                "location": "Mandya",
                "language": "en",
            },
        )
        assert res.status_code == 200
        data = res.json()
        assert data["recommended_crop"]
        assert data["confidence"] > 0
        assert len(data["top_alternatives"]) == 3
        assert "RandomForest" in data["model_used"]

        # Out-of-range pH should return 422 validation error
        bad = client.post(
            "/api/crops/recommend",
            json={
                "nitrogen": 80,
                "phosphorus": 40,
                "potassium": 40,
                "ph": 20.0,
                "temperature": 25.0,
                "humidity": 80.0,
                "rainfall": 200.0,
                "location": "Mandya",
            },
        )
        assert bad.status_code == 422


def test_disease_upload_does_not_fabricate_prediction():
    with TestClient(app) as client:
        img = Image.new("RGB", (64, 64), color=(34, 139, 34))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        res = client.post(
            "/api/disease/analyze",
            files={"file": ("leaf.png", buf, "image/png")},
            data={"crop_name": "Tomato", "language": "en"},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["image_url"].startswith("/uploads/")
        assert data["image_info"]["width"] == 64
        # Without a trained model installed, predicted_disease must remain None
        if not data["model_available"]:
            assert data["predicted_disease"] is None
            assert data["confidence"] is None
            assert len(data["prevention_suggestions"]) >= 1


def test_chatbot_market_schemes_and_weather():
    with TestClient(app) as client:
        chat_en = client.post(
            "/api/chatbot/ask",
            json={"message": "Tell me about drip irrigation", "language": "en"},
        )
        assert chat_en.status_code == 200
        assert chat_en.json()["topic"] == "Irrigation"

        chat_kn = client.post(
            "/api/chatbot/ask",
            json={"message": "ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಪರೀಕ್ಷೆ", "language": "kn"},
        )
        assert chat_kn.status_code == 200
        assert chat_kn.json()["language"] == "kn"

        mkt = client.get("/api/market/prices?crop=Ragi")
        assert mkt.status_code == 200
        mkt_data = mkt.json()
        assert mkt_data["data_source"] == "sample"
        assert mkt_data["is_live"] is False
        assert len(mkt_data["prices"]) >= 1

        schemes = client.get("/api/schemes?search=PM-KISAN")
        assert schemes.status_code == 200
        assert schemes.json()["count"] >= 1

        weather = client.get("/api/weather?city=Bengaluru")
        assert weather.status_code == 200
        assert "live_available" in weather.json()
