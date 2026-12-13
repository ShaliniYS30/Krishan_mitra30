"""Train and save the KisanMitra scikit-learn Crop Recommendation model.

Generates a reproducible agronomic dataset (`crop_dataset.csv`) across 16 major
Indian & Karnataka crops using realistic soil (N, P, K, pH) and climate
(temperature, humidity, rainfall) ranges, trains a RandomForestClassifier,
prints evaluation accuracy, and saves `crop_model.joblib`.

Run directly:
    python -m backend.models.train_crop_model
"""

import csv
from pathlib import Path
from typing import Dict, Tuple

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

MODELS_DIR = Path(__file__).resolve().parent
DATASET_PATH = MODELS_DIR / "crop_dataset.csv"
MODEL_PATH = MODELS_DIR / "crop_model.joblib"

FEATURE_NAMES = [
    "nitrogen",
    "phosphorus",
    "potassium",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
]

# Agronomic (min, max) profile ranges per crop:
# (N, P, K, temperature_C, humidity_%, pH, rainfall_mm)
CROP_PROFILES: Dict[str, Dict[str, Tuple[float, float]]] = {
    "Rice": {
        "nitrogen": (60, 100),
        "phosphorus": (35, 60),
        "potassium": (35, 45),
        "temperature": (20, 29),
        "humidity": (78, 88),
        "ph": (5.2, 7.2),
        "rainfall": (180, 300),
    },
    "Ragi (Finger Millet)": {
        "nitrogen": (35, 65),
        "phosphorus": (25, 45),
        "potassium": (25, 45),
        "temperature": (22, 31),
        "humidity": (50, 72),
        "ph": (5.0, 7.5),
        "rainfall": (60, 120),
    },
    "Maize": {
        "nitrogen": (60, 100),
        "phosphorus": (35, 60),
        "potassium": (18, 30),
        "temperature": (19, 28),
        "humidity": (55, 75),
        "ph": (5.5, 7.2),
        "rainfall": (65, 115),
    },
    "Wheat": {
        "nitrogen": (55, 95),
        "phosphorus": (30, 55),
        "potassium": (25, 45),
        "temperature": (12, 22),
        "humidity": (45, 65),
        "ph": (6.0, 7.5),
        "rainfall": (50, 100),
    },
    "Chickpea": {
        "nitrogen": (20, 55),
        "phosphorus": (55, 80),
        "potassium": (70, 90),
        "temperature": (16, 24),
        "humidity": (16, 35),
        "ph": (6.0, 8.2),
        "rainfall": (60, 95),
    },
    "Pigeon Pea (Tur)": {
        "nitrogen": (15, 40),
        "phosphorus": (50, 78),
        "potassium": (18, 30),
        "temperature": (21, 34),
        "humidity": (35, 65),
        "ph": (5.2, 7.4),
        "rainfall": (80, 175),
    },
    "Green Gram (Moong)": {
        "nitrogen": (15, 40),
        "phosphorus": (35, 60),
        "potassium": (16, 28),
        "temperature": (26, 32),
        "humidity": (75, 90),
        "ph": (6.2, 7.4),
        "rainfall": (38, 65),
    },
    "Groundnut": {
        "nitrogen": (20, 45),
        "phosphorus": (35, 60),
        "potassium": (25, 45),
        "temperature": (24, 33),
        "humidity": (50, 72),
        "ph": (5.8, 7.2),
        "rainfall": (55, 115),
    },
    "Cotton": {
        "nitrogen": (100, 140),
        "phosphorus": (35, 60),
        "potassium": (18, 30),
        "temperature": (22, 31),
        "humidity": (72, 86),
        "ph": (5.8, 8.0),
        "rainfall": (60, 105),
    },
    "Sugarcane": {
        "nitrogen": (110, 160),
        "phosphorus": (45, 75),
        "potassium": (55, 85),
        "temperature": (23, 34),
        "humidity": (65, 85),
        "ph": (6.0, 7.8),
        "rainfall": (125, 220),
    },
    "Coffee": {
        "nitrogen": (80, 120),
        "phosphorus": (18, 40),
        "potassium": (25, 38),
        "temperature": (20, 27),
        "humidity": (52, 72),
        "ph": (5.5, 6.8),
        "rainfall": (130, 210),
    },
    "Tomato": {
        "nitrogen": (75, 115),
        "phosphorus": (45, 75),
        "potassium": (45, 70),
        "temperature": (19, 28),
        "humidity": (55, 78),
        "ph": (5.8, 7.0),
        "rainfall": (60, 110),
    },
    "Onion": {
        "nitrogen": (65, 105),
        "phosphorus": (35, 60),
        "potassium": (40, 65),
        "temperature": (18, 28),
        "humidity": (45, 68),
        "ph": (6.0, 7.5),
        "rainfall": (45, 85),
    },
    "Potato": {
        "nitrogen": (85, 125),
        "phosphorus": (50, 80),
        "potassium": (60, 95),
        "temperature": (14, 22),
        "humidity": (65, 85),
        "ph": (5.2, 6.6),
        "rainfall": (60, 115),
    },
    "Banana": {
        "nitrogen": (80, 125),
        "phosphorus": (65, 95),
        "potassium": (45, 60),
        "temperature": (24, 32),
        "humidity": (75, 88),
        "ph": (5.6, 7.0),
        "rainfall": (95, 140),
    },
    "Mango": {
        "nitrogen": (15, 45),
        "phosphorus": (18, 42),
        "potassium": (25, 38),
        "temperature": (26, 36),
        "humidity": (44, 60),
        "ph": (5.2, 7.0),
        "rainfall": (85, 120),
    },
}


def generate_dataset(samples_per_crop: int = 100, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Create a reproducible synthetic agronomic dataset and write CSV."""
    rng = np.random.default_rng(seed)
    rows = []
    X_list = []
    y_list = []

    for crop_name, ranges in CROP_PROFILES.items():
        for _ in range(samples_per_crop):
            sample = []
            for feat in FEATURE_NAMES:
                low, high = ranges[feat]
                # Sample near center with realistic spread while staying within bounds
                mean = (low + high) / 2.0
                std = (high - low) / 4.2
                val = float(np.clip(rng.normal(mean, std), low, high))
                sample.append(round(val, 2))
            X_list.append(sample)
            y_list.append(crop_name)
            rows.append([*sample, crop_name])

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATASET_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([*FEATURE_NAMES, "crop"])
        writer.writerows(rows)

    return np.array(X_list, dtype=float), np.array(y_list)


def train_and_save_model() -> dict:
    """Train RandomForestClassifier on the crop dataset and persist with joblib."""
    X, y = generate_dataset(samples_per_crop=100, seed=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=120,
        max_depth=14,
        random_state=42,
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)
    acc = float(accuracy_score(y_test, preds))

    artifact = {
        "model": clf,
        "feature_names": FEATURE_NAMES,
        "crops": sorted(CROP_PROFILES.keys()),
        "test_accuracy": round(acc, 4),
        "model_type": "scikit-learn RandomForestClassifier",
        "samples_count": int(len(y)),
    }
    joblib.dump(artifact, MODEL_PATH)
    return artifact


if __name__ == "__main__":
    info = train_and_save_model()
    print(
        f"Saved {info['model_type']} to {MODEL_PATH} "
        f"(crops={len(info['crops'])}, samples={info['samples_count']}, "
        f"test_accuracy={info['test_accuracy']:.2%})"
    )
