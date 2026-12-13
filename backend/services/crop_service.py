"""Crop recommendation service backed by a trained scikit-learn RandomForest model."""

from datetime import datetime, timezone
from functools import lru_cache
import importlib.util
from typing import Optional

import joblib
import numpy as np

from ..config import MODELS_DIR
from ..database import db_session
from ..models import (
    CropCandidate,
    CropRecommendationRequest,
    CropRecommendationResponse,
)

MODEL_PATH = MODELS_DIR / "crop_model.joblib"

CROP_KANNADA_NAMES = {
    "Rice": "ಭತ್ತ (ಅಕ್ಕಿ)",
    "Ragi (Finger Millet)": "ರಾಗಿ",
    "Maize": "ಮೆಕ್ಕೆಜೋಳ",
    "Wheat": "ಗೋಧಿ",
    "Chickpea": "ಕಡಲೆ",
    "Pigeon Pea (Tur)": "ತೊಗರಿ",
    "Green Gram (Moong)": "ಹೆಸರು ಕಾಳು",
    "Groundnut": "ಕಡಲೆಕಾಯಿ (ಶೇಂಗಾ)",
    "Cotton": "ಹತ್ತಿ",
    "Sugarcane": "ಕಬ್ಬು",
    "Coffee": "ಕಾಫಿ",
    "Tomato": "ಟೊಮ್ಯಾಟೊ",
    "Onion": "ಈರುಳ್ಳಿ",
    "Potato": "ಆಲೂಗಡ್ಡೆ",
    "Banana": "ಬಾಳೆಹಣ್ಣು",
    "Mango": "ಮಾವು",
}


@lru_cache(maxsize=1)
def _load_crop_artifact() -> dict:
    """Load the trained crop model artifact, training once if missing."""
    if not MODEL_PATH.exists():
        trainer_path = MODELS_DIR / "train_crop_model.py"
        spec = importlib.util.spec_from_file_location("train_crop_model", trainer_path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Could not load crop trainer script at {trainer_path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.train_and_save_model()
    return joblib.load(MODEL_PATH)


def _build_soil_advisory(req: CropRecommendationRequest) -> str:
    """Create practical soil health feedback based on pH and NPK readings."""
    notes_en = []
    notes_kn = []

    if req.ph < 5.5:
        notes_en.append("Soil is acidic (pH < 5.5); consider agricultural lime application after a soil test.")
        notes_kn.append("ಮಣ್ಣು ಆಮ್ಲೀಯವಾಗಿದೆ (pH < 5.5); ಮಣ್ಣು ಪರೀಕ್ಷೆಯ ನಂತರ ಕೃಷಿ ಸುಣ್ಣ ಬಳಸುವುದನ್ನು ಪರಿಗಣಿಸಿ.")
    elif req.ph > 7.8:
        notes_en.append("Soil is alkaline (pH > 7.8); adding organic compost or gypsum helps balance nutrients.")
        notes_kn.append("ಮಣ್ಣು ಕ್ಷಾರೀಯವಾಗಿದೆ (pH > 7.8); ಸಾವಯವ ಗೊಬ್ಬರ ಅಥವಾ ಜಿಪ್ಸಂ ಬಳಕೆ ಪೋಷಕಾಂಶ ಸಮತೋಲನಕ್ಕೆ ಸಹಕಾರಿ.")
    else:
        notes_en.append("Soil pH is in a healthy range for nutrient absorption.")
        notes_kn.append("ಮಣ್ಣಿನ pH ಮಟ್ಟವು ಪೋಷಕಾಂಶ ಹೀರಿಕೊಳ್ಳಲು ಉತ್ತಮವಾಗಿದೆ.")

    if req.nitrogen < 35:
        notes_en.append("Nitrogen is relatively low; organic FYM, green manure, or split nitrogen doses can help.")
        notes_kn.append("ಸಾರಜನಕ (N) ಕಡಿಮೆ ಇದೆ; ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ, ಹಸಿರೆಲೆ ಗೊಬ್ಬರ ಅಥವಾ ಹಂತ ಹಂತವಾಗಿ ಸಾರಜನಕ ನೀಡಿ.")
    if req.phosphorus < 25:
        notes_en.append("Phosphorus is low; basal rock phosphate or DAP supports early root growth.")
        notes_kn.append("ರಂಜಕ (P) ಕಡಿಮೆ ಇದೆ; ಬೇರುಗಳ ಬೆಳವಣಿಗೆಗೆ ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ರಂಜಕಯುಕ್ತ ಗೊಬ್ಬರ ಉಪಯುಕ್ತ.")
    if req.potassium < 25:
        notes_en.append("Potassium is low; potash or wood-ash compost strengthens crop stress tolerance.")
        notes_kn.append("ಪೊಟ್ಯಾಷ್ (K) ಕಡಿಮೆ ಇದೆ; ಪೊಟ್ಯಾಷ್ ಗೊಬ್ಬರವು ಬೆಳೆಗಳಿಗೆ ರೋಗ ನಿರೋಧಕ ಶಕ್ತಿ ನೀಡುತ್ತದೆ.")

    return " ".join(notes_kn if req.language == "kn" else notes_en)


def recommend_crop(
    req: CropRecommendationRequest, user_id: Optional[int] = None
) -> CropRecommendationResponse:
    """Predict the best-suited crop using the trained ML model and log to SQLite."""
    artifact = _load_crop_artifact()
    clf = artifact["model"]

    features = np.array(
        [[
            req.nitrogen,
            req.phosphorus,
            req.potassium,
            req.temperature,
            req.humidity,
            req.ph,
            req.rainfall,
        ]],
        dtype=float,
    )

    probabilities = clf.predict_proba(features)[0]
    classes = list(clf.classes_)
    ranked_indices = np.argsort(probabilities)[::-1][:3]

    top_candidates = []
    for idx in ranked_indices:
        crop_en = str(classes[idx])
        top_candidates.append(
            CropCandidate(
                crop=crop_en,
                crop_kn=CROP_KANNADA_NAMES.get(crop_en, crop_en),
                confidence=round(float(probabilities[idx]) * 100.0, 2),
            )
        )

    best = top_candidates[0]
    if req.language == "kn":
        location_note = (
            f"{req.location} ಪ್ರದೇಶದ ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ಅಂಶಗಳ ಆಧಾರದ ಮೇಲೆ ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ. "
            f"ಬಿತ್ತನೆಗೂ ಮುನ್ನ ಸ್ಥಳೀಯ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರದ ಸಲಹೆ ಪಡೆಯಿರಿ."
        )
    else:
        location_note = (
            f"Recommendation computed for {req.location} based on entered soil and climate parameters. "
            f"Verify local seed variety suitability with your nearest Krishi Vigyan Kendra."
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cursor = conn.execute(
            """
            INSERT INTO crop_recommendations
            (user_id, nitrogen, phosphorus, potassium, ph, temperature, humidity,
             rainfall, location, recommended_crop, confidence, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                req.nitrogen,
                req.phosphorus,
                req.potassium,
                req.ph,
                req.temperature,
                req.humidity,
                req.rainfall,
                req.location.strip(),
                best.crop,
                best.confidence,
                now_iso,
            ),
        )
        record_id = int(cursor.lastrowid)

    return CropRecommendationResponse(
        recommended_crop=best.crop,
        recommended_crop_kn=best.crop_kn,
        confidence=best.confidence,
        model_used=f"{artifact.get('model_type', 'RandomForestClassifier')} (val acc {artifact.get('test_accuracy', 0):.1%})",
        top_alternatives=top_candidates,
        soil_advisory=_build_soil_advisory(req),
        location_note=location_note,
        saved_record_id=record_id,
    )


def get_crop_history(user_id: int, limit: int = 20) -> list[dict]:
    """Fetch saved crop recommendations for a logged-in farmer."""
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT id, nitrogen, phosphorus, potassium, ph, temperature, humidity,
                   rainfall, location, recommended_crop, confidence, created_at
            FROM crop_recommendations
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]
