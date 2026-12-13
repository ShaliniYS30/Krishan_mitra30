"""Plant disease detection service.

Checks for a real, trained image classification model on disk (`.joblib`/`.pkl`
or `.onnx`). If no trained plant-disease model is installed, this service NEVER
returns fabricated disease names or fake confidence scores—it honestly reports
`model_available: False`, preserves/displays the uploaded image, and provides
general preventive leaf-care guidance.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Optional
import uuid

from fastapi import HTTPException, UploadFile, status
import joblib
import numpy as np
from PIL import Image, UnidentifiedImageError

from ..config import DISEASE_LABELS_PATH, DISEASE_MODEL_PATH, MODELS_DIR, UPLOADS_DIR
from ..database import db_session

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD_BYTES = 8 * 1024 * 1024  # 8 MB

DISEASE_PREVENTION_TIPS = {
    "healthy": {
        "en": [
            "Continue balanced watering and avoid waterlogging around roots.",
            "Inspect leaf undersides weekly for early signs of pests or spots.",
        ],
        "kn": [
            "ಸಮತೋಲಿತ ನೀರಾವರಿ ಮುಂದುವರಿಸಿ ಮತ್ತು ಬೇರುಗಳ ಬಳಿ ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
            "ಕೀಟಗಳು ಅಥವಾ ಚುಕ್ಕೆಗಳ ಆರಂಭಿಕ ಚಿಹ್ನೆಗಳಿಗಾಗಿ ವಾರಕ್ಕೊಮ್ಮೆ ಎಲೆಗಳ ಕೆಳಭಾಗವನ್ನು ಪರಿಶೀಲಿಸಿ.",
        ],
    },
    "default": {
        "en": [
            "Remove and safely dispose of heavily spotted or decaying leaves away from healthy plants.",
            "Avoid overhead watering late in the evening so leaves stay dry overnight.",
            "Improve plant spacing and airflow to reduce fungal moisture buildup.",
            "Consult your local Krishi Vigyan Kendra or agriculture officer before spraying chemical fungicides.",
        ],
        "kn": [
            "ತೀವ್ರವಾಗಿ ಕೊಳೆತ ಅಥವಾ ಚುಕ್ಕೆ ಇರುವ ಎಲೆಗಳನ್ನು ಆರೋಗ್ಯಕರ ಗಿಡಗಳಿಂದ ದೂರ ತೆಗೆದು ನಾಶಪಡಿಸಿ.",
            "ಸಂಜೆಯ ಸಮಯದಲ್ಲಿ ಎಲೆಗಳ ಮೇಲೆ ನೀರು ಸಿಂಪಡಿಸುವುದನ್ನು ತಪ್ಪಿಸಿ.",
            "ಶಿಲೀಂಧ್ರದ ತೇವಾಂಶ ಕಡಿಮೆ ಮಾಡಲು ಗಿಡಗಳ ನಡುವೆ ಸೂಕ್ತ ಅಂತರ ಮತ್ತು ಗಾಳಿಯ ಹರಿವು ಕಾಪಾಡಿ.",
            "ರಾಸಾಯನಿಕ ಶಿಲೀಂಧ್ರನಾಶಕ ಸಿಂಪಡಿಸುವ ಮೊದಲು ಸ್ಥಳೀಯ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        ],
    },
}


def _resolve_model_paths() -> tuple[Optional[Path], Optional[Path]]:
    """Locate configured or default trained plant disease model files."""
    candidates = []
    if DISEASE_MODEL_PATH:
        candidates.append(Path(DISEASE_MODEL_PATH))
    candidates.extend([
        MODELS_DIR / "plant_disease_model.onnx",
        MODELS_DIR / "plant_disease_model.joblib",
        MODELS_DIR / "plant_disease_model.pkl",
    ])

    model_file = next((p for p in candidates if p.exists() and p.is_file()), None)

    label_candidates = []
    if DISEASE_LABELS_PATH:
        label_candidates.append(Path(DISEASE_LABELS_PATH))
    label_candidates.append(MODELS_DIR / "plant_disease_labels.json")
    labels_file = next((p for p in label_candidates if p.exists() and p.is_file()), None)

    return model_file, labels_file


def _load_labels(labels_file: Optional[Path]) -> list[str]:
    if not labels_file:
        return []
    data = json.loads(labels_file.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        # Support {"0": "Healthy", ...} or {"Healthy": 0, ...}
        if all(str(k).isdigit() for k in data.keys()):
            return [data[k] for k in sorted(data.keys(), key=lambda x: int(x))]
        return [k for k, _ in sorted(data.items(), key=lambda item: item[1])]
    if isinstance(data, list):
        return [str(x) for x in data]
    return []



def _run_installed_model(
    model_file: Path, labels_file: Optional[Path], image: Image.Image
) -> Optional[dict[str, Any]]:
    """Run inference using an installed trained plant disease model."""
    labels = _load_labels(labels_file)

    if model_file.suffix.lower() == ".onnx":
        try:
            import onnxruntime as ort
        except ImportError:
            return None

        session = ort.InferenceSession(
            str(model_file),
            providers=["CPUExecutionProvider"]
        )

        input_meta = session.get_inputs()[0]
        input_shape = input_meta.shape

        # This model expects NCHW: [batch, 3, 224, 224]
        if len(input_shape) != 4 or input_shape[1] != 3:
            raise ValueError(
                f"Unsupported ONNX input shape: {input_shape}"
            )

        height = (
            int(input_shape[2])
            if isinstance(input_shape[2], int)
            else 224
        )
        width = (
            int(input_shape[3])
            if isinstance(input_shape[3], int)
            else 224
        )

        # Resize and convert image to RGB.
        image = image.convert("RGB").resize(
            (width, height),
            Image.Resampling.BILINEAR
        )

        # Convert pixels to float32 in range [0, 1].
        arr = np.asarray(image, dtype=np.float32) / 255.0

        # ImageNet normalization used by this DINOv2 model.
        mean = np.array(
            [0.485, 0.456, 0.406],
            dtype=np.float32
        )
        std = np.array(
            [0.229, 0.224, 0.225],
            dtype=np.float32
        )

        arr = (arr - mean) / std

        # HWC -> CHW -> NCHW
        arr = np.transpose(arr, (2, 0, 1))
        arr = np.expand_dims(arr, axis=0)
        arr = np.ascontiguousarray(arr, dtype=np.float32)

        # Run model inference.
        outputs = session.run(
            None,
            {input_meta.name: arr}
        )

        output_names = [
            output.name for output in session.get_outputs()
        ]

        # Select logits output, not the 768-dimensional features.
        if "logits" in output_names:
            logits_index = output_names.index("logits")
        else:
            logits_index = 0

        logits = np.asarray(
            outputs[logits_index],
            dtype=np.float32
        ).reshape(-1)

        if len(logits) != 38:
            raise ValueError(
                f"Expected 38 disease classes, received {len(logits)}"
            )

        if len(labels) != 38:
            raise ValueError(
                f"Expected 38 labels, received {len(labels)}"
            )

        # Numerically stable softmax.
        shifted = logits - np.max(logits)
        probs = np.exp(shifted)
        probs = probs / np.sum(probs)

        best_idx = int(np.argmax(probs))
        predicted = labels[best_idx]

        return {
            "predicted_disease": predicted,
            "confidence": round(
                float(probs[best_idx]) * 100.0, 2
            ),
            "model_name": model_file.name,
        }

    if model_file.suffix.lower() in {".joblib", ".pkl"}:
        model_obj = joblib.load(model_file)

        if hasattr(model_obj, "predict"):
            img_size = (128, 128)
            arr = (
                np.asarray(
                    image.resize(img_size),
                    dtype=np.float32
                ) / 255.0
            ).reshape(1, -1)

            pred = model_obj.predict(arr)[0]
            conf = None

            if hasattr(model_obj, "predict_proba"):
                probs = model_obj.predict_proba(arr)[0]
                conf = round(
                    float(np.max(probs)) * 100.0, 2
                )

            if isinstance(pred, (int, np.integer)) and int(pred) < len(labels):
                pred_label = labels[int(pred)]
            else:
                pred_label = str(pred)

            return {
                "predicted_disease": pred_label,
                "confidence": conf,
                "model_name": model_file.name,
            }

    return None



async def analyze_leaf_image(
    file: UploadFile,
    crop_name: str = "",
    language: str = "en",
    user_id: Optional[int] = None,
) -> dict[str, Any]:
    """Validate & save uploaded leaf image, run trained model if present, else return honest status."""
    filename = file.filename or "leaf.jpg"
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Please upload a JPG, PNG, or WEBP leaf image.",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image size exceeds 8 MB limit.",
        )

    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}{ext}"
    saved_path = UPLOADS_DIR / safe_name
    saved_path.write_bytes(raw_bytes)

    try:
        with Image.open(saved_path) as img:
            rgb_img = img.convert("RGB")
            width, height = rgb_img.size
            image_format = img.format or ext.lstrip(".").upper()
    except (UnidentifiedImageError, OSError) as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not decode uploaded image. Please choose a valid leaf photo.",
        ) from exc

    model_file, labels_file = _resolve_model_paths()
    inference_result = None
    if model_file is not None:
        with Image.open(saved_path) as img:
            inference_result = _run_installed_model(model_file, labels_file, img.convert("RGB"))

    lang_key = "kn" if language == "kn" else "en"

    if inference_result is not None:
        predicted_disease = inference_result["predicted_disease"]
        confidence = inference_result["confidence"]
        model_available = True
        is_healthy = "healthy" in predicted_disease.lower()
        suggestions = DISEASE_PREVENTION_TIPS["healthy" if is_healthy else "default"][lang_key]
        status_message = (
            f"Trained model ({inference_result['model_name']}) prediction completed."
            if lang_key == "en"
            else f"ತರಬೇತಿ ಪಡೆದ ಮಾದರಿ ({inference_result['model_name']}) ವಿಶ್ಲೇಷಣೆ ಪೂರ್ಣಗೊಂಡಿದೆ."
        )
    else:
        predicted_disease = None
        confidence = None
        model_available = False
        suggestions = DISEASE_PREVENTION_TIPS["default"][lang_key]
        status_message = (
            "No trained plant disease image-classification model is currently installed in backend/models/. "
            "Your leaf image was uploaded safely, and KisanMitra will never display fabricated predictions. "
            "Review the preventive crop-care checklist below or consult a local agriculture specialist."
            if lang_key == "en"
            else "ಪ್ರಸ್ತುತ backend/models/ ನಲ್ಲಿ ತರಬೇತಿ ಪಡೆದ ಸಸ್ಯ ರೋಗ ಪತ್ತೆ ಮಾದರಿ (ML model) ಲಭ್ಯವಿಲ್ಲ. "
            "ನಿಮ್ಮ ಎಲೆ ಚಿತ್ರವನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಲಾಗಿದೆ; KisanMitra ಸುಳ್ಳು ರೋಗ ಫಲಿತಾಂಶಗಳನ್ನು ಎಂದಿಗೂ ತೋರಿಸುವುದಿಲ್ಲ. "
            "ಕೆಳಗಿನ ಸಾಮಾನ್ಯ ಮುನ್ನೆಚ್ಚರಿಕೆ ಕ್ರಮಗಳನ್ನು ಅನುಸರಿಸಿ ಅಥವಾ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ."
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        cursor = conn.execute(
            """
            INSERT INTO disease_records
            (user_id, image_filename, crop_name, model_available, predicted_disease,
             confidence, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                safe_name,
                crop_name.strip(),
                1 if model_available else 0,
                predicted_disease,
                confidence,
                status_message,
                now_iso,
            ),
        )
        record_id = int(cursor.lastrowid)

    return {
        "record_id": record_id,
        "image_url": f"/uploads/{safe_name}",
        "image_info": {"width": width, "height": height, "format": image_format},
        "crop_name": crop_name.strip(),
        "model_available": model_available,
        "predicted_disease": predicted_disease,
        "confidence": confidence,
        "status_message": status_message,
        "prevention_suggestions": suggestions,
    }


def get_disease_history(user_id: int, limit: int = 12) -> list[dict]:
    """Retrieve uploaded leaf image history for a logged-in farmer."""
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT id, image_filename, crop_name, model_available, predicted_disease,
                   confidence, notes, created_at
            FROM disease_records
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    results = []
    for row in rows:
        item = dict(row)
        item["model_available"] = bool(item["model_available"])
        item["image_url"] = f"/uploads/{item['image_filename']}"
        results.append(item)
    return results
