# 🌾 KisanMitra – AI-Powered Smart Agriculture Assistant

KisanMitra is a beginner-friendly, multilingual (**English & Kannada**), voice-enabled full-stack web application built to help farmers make informed agricultural decisions.

It runs completely locally with **Python FastAPI**, **SQLite**, a trained **scikit-learn** crop recommendation model, and an integrated **HTML/CSS/JavaScript** dashboard served directly by FastAPI—no paid API keys or separate frontend server required.

---

## ✨ Key Features

1. **Farmer Authentication & Profile (`SQLite` + `JWT`)**
   - Register, log in, log out (with token revocation), and edit farmer profile details (location, preferred language, farm size, primary crops).
2. **ML Crop Recommendation (`scikit-learn` RandomForest)**
   - Recommends suitable crops from Nitrogen (`N`), Phosphorus (`P`), Potassium (`K`), Soil `pH`, Temperature, Humidity, Rainfall, and Location.
   - Displays confidence scores, top 3 crop candidates, soil advisory, and saves history for signed-in farmers.
3. **Plant Disease Detection (Modular & Honest)**
   - Upload and preview leaf images (`JPG`, `PNG`, `WEBP`).
   - Automatically loads a trained `.onnx` or `.joblib`/`.pkl` leaf disease classifier if placed in `backend/models/`.
   - **Never fabricates predictions:** when no trained disease model is installed, it clearly reports that no model is connected and shows general preventive leaf-care tips.
4. **Bilingual Agriculture Chatbot + Voice Support**
   - Answers questions on Crop Cultivation, Fertilizers, Irrigation, Pest Management, Soil Health, and Government Schemes in **English** and **ಕನ್ನಡ (Kannada)**.
   - Includes browser **Speech-to-Text** (voice microphone) and **Text-to-Speech** (Read Aloud) where supported by your browser (Chrome/Edge recommended).
5. **Market Prices (Sample vs Live Separation)**
   - Filter mandi prices by crop and market location.
   - Clearly labels local demonstration data as **Sample Data (Not Live)** and provides an adapter (`LiveMarketPriceProvider`) ready for real market APIs (such as Agmarknet / data.gov.in).
6. **Government Schemes**
   - Browse central and Karnataka agricultural schemes (PM-KISAN, PMFBY, Soil Health Card, KCC, PM-KUSUM, e-NAM, Krishi Bhagya) with eligibility, benefits, and official links.
7. **Weather Information**
   - Shows real-time weather and farming advisories when `OPENWEATHER_API_KEY` is configured in `.env`.
   - Clearly informs the user when live weather data is unavailable instead of showing fake readings.

---

## 📁 Project Structure

```text
KishanMitra/
├── backend/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app, lifespan DB init, frontend static serving
│   ├── config.py                # Environment configuration
│   ├── database.py              # SQLite schema auto-creation & starter seed data
│   ├── models.py                # Pydantic validation schemas
│   ├── auth.py                  # PBKDF2 password hashing & JWT auth
│   ├── requirements.txt         # Python dependencies
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── crop_routes.py
│   │   ├── disease_routes.py
│   │   ├── chatbot_routes.py
│   │   ├── market_routes.py
│   │   ├── schemes_routes.py
│   │   └── weather_routes.py
│   ├── services/
│   │   ├── crop_service.py
│   │   ├── disease_service.py
│   │   ├── chatbot_service.py
│   │   ├── market_service.py
│   │   ├── schemes_service.py
│   │   └── weather_service.py
│   ├── models/
│   │   ├── README.md
│   │   ├── train_crop_model.py  # Trains RandomForest crop model
│   │   ├── crop_dataset.csv
│   │   └── crop_model.joblib
│   └── tests/
│       └── test_api.py
├── frontend/
│   ├── index.html               # 8-section responsive dashboard
│   ├── style.css                # Green & white agricultural theme
│   ├── app.js                   # API integration, i18n (EN/KN), Speech-to-Text & TTS
│   └── assets/
│       ├── farmer-hero.svg
│       └── leaf-placeholder.svg
├── .env.example
├── .gitignore
└── README.md
```

---

## 💻 Step-by-Step Installation & Execution (VS Code on Windows)

### Prerequisites
- **Python 3.10+** installed ([python.org](https://www.python.org/downloads/) — check *"Add Python to PATH"* during installation).
- **VS Code** with the Python extension.

### 1. Open Project in VS Code
1. Extract or open the project folder in VS Code (`File -> Open Folder...`).
2. Open the integrated terminal in VS Code (`Ctrl + ~` or `Terminal -> New Terminal`).

### 2. Create and Activate a Virtual Environment
Run in **PowerShell** (or **Command Prompt**):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

*(If PowerShell shows an execution policy warning, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt: `.venv\Scripts\activate.bat`.)*

### 3. Install Dependencies
```powershell
pip install -r backend/requirements.txt
```

### 4. (Optional) Configure Environment Variables
Basic local execution works **without** any `.env` file. To customize settings or enable live weather:
```powershell
copy .env.example .env
```
Edit `.env` if you want to add a free `OPENWEATHER_API_KEY` from [openweathermap.org](https://openweathermap.org/api).

### 5. (Optional) Retrain the Crop ML Model
A pre-trained `backend/models/crop_model.joblib` is already included. To regenerate the dataset and retrain:
```powershell
python backend/models/train_crop_model.py
```

### 6. Start the Application (Single Command)
From the project root folder, run:
```powershell
python -m uvicorn backend.main:app --reload
```

### 7. Open in Browser
- **KisanMitra Web App:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

The SQLite database (`backend/kisanmitra.db`) is created and seeded automatically when the server starts.

---

## 🧪 Running Automated Tests

To verify all API endpoints, authentication, ML recommendations, and database persistence:
```powershell
python -m pytest backend/tests -v
```

---

## 📚 API Documentation Summary

All endpoints can be tested interactively at `http://127.0.0.1:8000/docs`.

| Feature | Method & Endpoint | Description |
| :--- | :--- | :--- |
| Health Check | `GET /api/health` | Check backend, ML crop model, disease model & weather key status |
| Register Farmer | `POST /api/auth/register` | Create farmer account in SQLite & return JWT |
| Login | `POST /api/auth/login` | Authenticate by phone/email and password |
| Logout | `POST /api/auth/logout` | Revoke current JWT token |
| Get / Update Profile | `GET /api/auth/me`, `PUT /api/auth/me` | View or edit signed-in farmer profile |
| Crop Recommendation | `POST /api/crops/recommend` | Predict top crops using RandomForest ML model |
| Crop History | `GET /api/crops/history` | List saved crop recommendations (authenticated) |
| Plant Disease | `POST /api/disease/analyze` | Upload leaf image; runs trained model if installed |
| Disease History | `GET /api/disease/history` | List uploaded leaf records (authenticated) |
| Chatbot | `POST /api/chatbot/ask` | Bilingual EN/KN agricultural Q&A |
| Market Prices | `GET /api/market/prices` | Filter mandi prices (`data_source`: `sample` or `live`) |
| Govt Schemes | `GET /api/schemes` | Search/filter schemes with official portals |
| Weather | `GET /api/weather` | Live OpenWeather forecast when API key is configured |

---

## 🛠️ Troubleshooting

- **`python` is not recognized:** Reinstall Python and make sure **"Add python.exe to PATH"** is checked, then restart VS Code.
- **PowerShell `Activate.ps1` cannot be loaded (Execution Policy error):** Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` in PowerShell, or switch VS Code terminal profile to Command Prompt (`cmd`) and run `.venv\Scripts\activate.bat`.
- **Port `8000` already in use:** Start on another port with `python -m uvicorn backend.main:app --reload --port 8001` and open `http://127.0.0.1:8001`.
- **Voice microphone button disabled or not working:** Browser Speech-to-Text (`Web Speech API`) works best in **Google Chrome** or **Microsoft Edge** on `http://127.0.0.1:8000` or `http://localhost:8000`.
- **Weather says "Live Weather Unavailable":** This is expected when `OPENWEATHER_API_KEY` is blank in `.env`. Add a free key to `.env` and restart the server.
- **Disease Detection says "No Trained Disease Model Installed":** By design, KisanMitra never fakes disease predictions. See `backend/models/README.md` to attach a trained `.onnx` or `.joblib` plant disease classifier.
