# KisanMitra ML Models Directory

## 1. Crop Recommendation Model (Included & Active)
- Script: `train_crop_model.py`
- Dataset: `crop_dataset.csv` (16 crops, 1,600 agronomic samples across N, P, K, temperature, humidity, pH, rainfall)
- Artifact: `crop_model.joblib` (trained `scikit-learn` `RandomForestClassifier`)
- Retrain anytime with:
  ```bash
  python backend/models/train_crop_model.py
  ```

## 2. Plant Disease Image Classification Model (Optional Bring-Your-Own-Model)
No pre-trained plant leaf disease image classifier is bundled by default, and KisanMitra **never fabricates predictions** when no trained model is present.

To connect a trained disease detection model later:
1. Place a trained `.pkl`/`.joblib` image classifier (or `.onnx` model with `onnxruntime` installed) in `backend/models/plant_disease_model.joblib` (or set `DISEASE_MODEL_PATH` in `.env`).
2. Provide a `plant_disease_labels.json` list/mapping of class labels (or set `DISEASE_LABELS_PATH` in `.env`).
3. Restart the backend server. `backend/services/disease_service.py` will automatically load the model and run real inference on uploaded leaf images.
