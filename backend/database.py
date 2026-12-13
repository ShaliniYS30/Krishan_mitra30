"""SQLite database connection, schema creation, and initial seed data."""

from contextlib import contextmanager
from datetime import datetime, timezone
import sqlite3
from typing import Iterator

from .config import DATABASE_PATH, UPLOADS_DIR


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection with Row mapping and foreign keys enabled."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DATABASE_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    """Context manager that commits on success, rolls back on error, and closes."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create required database tables and seed starter reference data."""
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

    with db_session() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT UNIQUE NOT NULL,
                email TEXT DEFAULT '',
                password_hash TEXT NOT NULL,
                location TEXT NOT NULL,
                preferred_language TEXT NOT NULL DEFAULT 'en',
                farm_size_acres REAL DEFAULT 0,
                primary_crops TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS revoked_tokens (
                token_jti TEXT PRIMARY KEY,
                revoked_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS crop_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                nitrogen REAL NOT NULL,
                phosphorus REAL NOT NULL,
                potassium REAL NOT NULL,
                ph REAL NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                rainfall REAL NOT NULL,
                location TEXT NOT NULL,
                recommended_crop TEXT NOT NULL,
                confidence REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS disease_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                image_filename TEXT NOT NULL,
                crop_name TEXT DEFAULT '',
                model_available INTEGER NOT NULL,
                predicted_disease TEXT,
                confidence REAL,
                notes TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                language TEXT NOT NULL,
                user_message TEXT NOT NULL,
                bot_reply TEXT NOT NULL,
                topic TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS market_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop TEXT NOT NULL,
                variety TEXT NOT NULL,
                location TEXT NOT NULL,
                state TEXT NOT NULL,
                min_price REAL NOT NULL,
                max_price REAL NOT NULL,
                modal_price REAL NOT NULL,
                unit TEXT NOT NULL,
                updated_date TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name_en TEXT NOT NULL,
                name_kn TEXT NOT NULL,
                category TEXT NOT NULL,
                description_en TEXT NOT NULL,
                description_kn TEXT NOT NULL,
                eligibility_en TEXT NOT NULL,
                eligibility_kn TEXT NOT NULL,
                benefits_en TEXT NOT NULL,
                benefits_kn TEXT NOT NULL,
                official_url TEXT NOT NULL
            );
            """
        )

        _seed_market_prices(conn)
        _seed_schemes(conn)


def _seed_market_prices(conn: sqlite3.Connection) -> None:
    """Populate sample market price rows if the table is empty."""
    existing = conn.execute("SELECT COUNT(*) FROM market_prices").fetchone()[0]
    if existing > 0:
        return

    sample_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows = [
        ("Rice (Paddy)", "Sona Masoori", "Bengaluru", "Karnataka", 2650, 3150, 2900, "INR / Quintal", sample_date),
        ("Rice (Paddy)", "Jaya", "Mysuru", "Karnataka", 2400, 2850, 2620, "INR / Quintal", sample_date),
        ("Ragi (Finger Millet)", "GPU-28", "Bengaluru", "Karnataka", 3600, 4150, 3890, "INR / Quintal", sample_date),
        ("Ragi (Finger Millet)", "Indaf-8", "Mandya", "Karnataka", 3550, 4000, 3780, "INR / Quintal", sample_date),
        ("Maize", "Hybrid Yellow", "Hubballi", "Karnataka", 2100, 2450, 2280, "INR / Quintal", sample_date),
        ("Maize", "Local", "Belagavi", "Karnataka", 2050, 2380, 2210, "INR / Quintal", sample_date),
        ("Tomato", "Hybrid", "Kolar", "Karnataka", 1200, 2100, 1650, "INR / Quintal", sample_date),
        ("Tomato", "Nati", "Bengaluru", "Karnataka", 1400, 2300, 1850, "INR / Quintal", sample_date),
        ("Onion", "Bellary Red", "Hubballi", "Karnataka", 1800, 2700, 2250, "INR / Quintal", sample_date),
        ("Onion", "Rose Onion", "Bengaluru", "Karnataka", 2100, 2950, 2520, "INR / Quintal", sample_date),
        ("Groundnut", "TMV-2", "Raichur", "Karnataka", 5800, 6600, 6200, "INR / Quintal", sample_date),
        ("Cotton", "DCH-32", "Raichur", "Karnataka", 6900, 7650, 7280, "INR / Quintal", sample_date),
        ("Tur Dal (Pigeon Pea)", "Red Gram", "Kalaburagi", "Karnataka", 8800, 9950, 9400, "INR / Quintal", sample_date),
        ("Sugarcane", "Co-86032", "Mandya", "Karnataka", 3050, 3300, 3150, "INR / Tonne", sample_date),
        ("Wheat", "Lokwan", "Belagavi", "Karnataka", 2550, 2950, 2760, "INR / Quintal", sample_date),
        ("Potato", "Jyoti", "Hassan", "Karnataka", 1650, 2250, 1950, "INR / Quintal", sample_date),
    ]
    conn.executemany(
        """
        INSERT INTO market_prices
        (crop, variety, location, state, min_price, max_price, modal_price, unit, updated_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _seed_schemes(conn: sqlite3.Connection) -> None:
    """Populate official Indian and Karnataka agricultural schemes if empty."""
    existing = conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]
    if existing > 0:
        return

    schemes_rows = [
        (
            "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
            "ಪಿಎಂ-ಕಿಸಾನ್ (ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ)",
            "Income Support",
            "Direct annual income support scheme providing financial assistance to landholding farmer families across India.",
            "ಭಾರತದಾದ್ಯಂತ ಭೂಹಿಡುವಳಿ ಹೊಂದಿರುವ ರೈತ ಕುಟುಂಬಗಳಿಗೆ ನೇರ ವಾರ್ಷಿಕ ಆರ್ಥಿಕ ನೆರವು ನೀಡುವ ಯೋಜನೆ.",
            "All landholding farmer families with cultivable land records (subject to institutional/income exclusions).",
            "ಸಾಗುವಳಿ ಭೂ ದಾಖಲೆ ಹೊಂದಿರುವ ಎಲ್ಲಾ ರೈತ ಕುಟುಂಬಗಳು (ನಿಯಮಾವಳಿಗಳಿಗೆ ಒಳಪಟ್ಟು).",
            "INR 6,000 per year transferred directly to bank accounts in three equal installments of INR 2,000.",
            "ವರ್ಷಕ್ಕೆ ರೂ. 6,000/- ಮೂರು ಸಮಾನ ಕಂತುಗಳಲ್ಲಿ (ತಲಾ ರೂ. 2,000) ನೇರವಾಗಿ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ ಜಮೆಯಾಗುತ್ತದೆ.",
            "https://pmkisan.gov.in/",
        ),
        (
            "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
            "ಪ್ರಧಾನ ಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ (PMFBY)",
            "Crop Insurance",
            "Comprehensive crop insurance scheme protecting farmers against yield loss caused by natural calamities, pests, and diseases.",
            "ಪ್ರಕೃತಿ ವಿಕೋಪಗಳು, ಕೀಟಗಳು ಮತ್ತು ರೋಗಗಳಿಂದ ಉಂಟಾಗುವ ಬೆಳೆ ನಷ್ಟದಿಂದ ರೈತರಿಗೆ ರಕ್ಷಣೆ ನೀಡುವ ಬೆಳೆ ವಿಮಾ ಯೋಜನೆ.",
            "All farmers including sharecroppers and tenant farmers growing notified crops in notified areas.",
            "ಅಧಿಸೂಚಿತ ಪ್ರದೇಶಗಳಲ್ಲಿ ಬೆಳೆ ಬೆಳೆಯುವ ಎಲ್ಲಾ ರೈತರು (ಗೇಣಿ ಮತ್ತು ಪಾಲುಗಾರ ರೈತರು ಸೇರಿ).",
            "Low farmer premium (2% Kharif, 1.5% Rabi, 5% commercial/horticultural crops) with full insured claim coverage.",
            "ಕಡಿಮೆ ಪ್ರೀಮಿಯಂ ದರ (ಖರೀಫ್ 2%, ರಬಿ 1.5%, ವಾಣಿಜ್ಯ ಬೆಳೆ 5%) ಮತ್ತು ಸಂಪೂರ್ಣ ವಿಮಾ ರಕ್ಷಣೆ.",
            "https://pmfby.gov.in/",
        ),
        (
            "Soil Health Card Scheme",
            "ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಯೋಜನೆ",
            "Soil & Fertilizer",
            "Provides farmers with soil nutrient status reports and crop-wise fertilizer recommendations to improve soil fertility.",
            "ಮಣ್ಣಿನ ಪೋಷಕಾಂಶಗಳ ಸ್ಥಿತಿಗತಿ ವರದಿ ಮತ್ತು ಬೆಳೆವಾರು ರಸಗೊಬ್ಬರ ಶಿಫಾರಸುಗಳನ್ನು ನೀಡುವ ಯೋಜನೆ.",
            "All farmers across India can get their agricultural land soil tested through state agriculture centers.",
            "ರಾಜ್ಯ ಕೃಷಿ ಕೇಂದ್ರಗಳ ಮೂಲಕ ತಮ್ಮ ಜಮೀನಿನ ಮಣ್ಣನ್ನು ಪರೀಕ್ಷಿಸಲು ಬಯಸುವ ಎಲ್ಲಾ ರೈತರು.",
            "Free soil testing every 2 years with customized NPK and micronutrient dosage guidance.",
            "ಪ್ರತಿ 2 ವರ್ಷಕ್ಕೊಮ್ಮೆ ಉಚಿತ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಹಾಗೂ NPK ಮತ್ತು ಸೂಕ್ಷ್ಮ ಪೋಷಕಾಂಶಗಳ ನಿಖರ ಮಾರ್ಗದರ್ಶನ.",
            "https://soilhealth.dac.gov.in/",
        ),
        (
            "Kisan Credit Card (KCC)",
            "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC)",
            "Credit & Loans",
            "Affordable short-term institutional credit for crop cultivation, seeds, fertilizers, and allied agricultural needs.",
            "ಬೆಳೆ ಸಾಗುವಳಿ, ಬೀಜ, ಗೊಬ್ಬರ ಮತ್ತು ಕೃಷಿ ಸಂಬಂಧಿತ ಅಗತ್ಯಗಳಿಗಾಗಿ ಕಡಿಮೆ ಬಡ್ಡಿದರದ ಅಲ್ಪಾವಧಿ ಕೃಷಿ ಸಾಲ ಸೌಲಭ್ಯ.",
            "Individual farmers, joint borrowers, tenant farmers, SHGs, and fish/dairy farmers.",
            "ವೈಯಕ್ತಿಕ ರೈತರು, ಗೇಣಿ ರೈತರು, ಸ್ವಸಹಾಯ ಗುಂಪುಗಳು ಹಾಗೂ ಹೈನುಗಾರಿಕೆ/ಮೀನುಗಾರಿಕೆ ರೈತರು.",
            "Timely credit up to INR 3 lakh at subsidized interest rates (4% effective rate on prompt repayment).",
            "ರೂ. 3 ಲಕ್ಷದವರೆಗೆ ಸಬ್ಸಿಡಿ ಬಡ್ಡಿದರದಲ್ಲಿ ಸಾಲ (ಸಮಯಕ್ಕೆ ಸರಿಯಾಗಿ ಮರುಪಾವತಿ ಮಾಡಿದರೆ ಶೇ. 4 ರಷ್ಟು ಬಡ್ಡಿದರ).",
            "https://www.myscheme.gov.in/schemes/kcc",
        ),
        (
            "PM-KUSUM (Solar Pump & Renewable Energy)",
            "ಪಿಎಂ-ಕುಸುಮ್ (ಸೌರ ಪಂಪ್ ಯೋಜನೆ)",
            "Irrigation & Energy",
            "Supports installation of standalone solar agriculture water pumps and solarization of grid-connected irrigation pumps.",
            "ಕೃಷಿ ನೀರಾವರಿಗಾಗಿ ಸೌರಶಕ್ತಿ ಚಾಲಿತ ಪಂಪ್‌ಸೆಟ್‌ಗಳ ಅಳವಡಿಕೆಗೆ ಸಹಾಯಧನ ನೀಡುವ ಯೋಜನೆ.",
            "Individual farmers, farmer groups, FPOs, and water user associations with agricultural land.",
            "ಕೃಷಿ ಭೂಮಿ ಹೊಂದಿರುವ ರೈತರು, ರೈತ ಗುಂಪುಗಳು ಮತ್ತು ಎಫ್‌ಪಿಒಗಳು.",
            "Substantial central and state government subsidy on solar pumps, reducing diesel and electricity costs.",
            "ಸೌರ ಪಂಪ್‌ಸೆಟ್ ಅಳವಡಿಕೆಗೆ ಕೇಂದ್ರ ಮತ್ತು ರಾಜ್ಯ ಸರ್ಕಾರದಿಂದ ಹೆಚ್ಚಿನ ಸಹಾಯಧನ ಹಾಗೂ ವಿದ್ಯುತ್ ವೆಚ್ಚ ಉಳಿತಾಯ.",
            "https://pmkusum.mnre.gov.in/",
        ),
        (
            "e-NAM (National Agriculture Market)",
            "ಇ-ನಾಮ್ (ರಾಷ್ಟ್ರೀಯ ಕೃಷಿ ಮಾರುಕಟ್ಟೆ)",
            "Market Access",
            "Pan-India electronic trading portal networking existing APMC mandis for transparent price discovery.",
            "ಪಾರದರ್ಶಕ ಬೆಲೆ ನಿರ್ಧಾರಕ್ಕಾಗಿ ಎಪಿಎಂಸಿ ಮಂಡಿಗಳನ್ನು ಸಂಪರ್ಕಿಸುವ ರಾಷ್ಟ್ರೀಯ ಆನ್‌ಲೈನ್ ಕೃಷಿ ಮಾರುಕಟ್ಟೆ.",
            "Farmers registered with local APMC mandis with valid bank account and ID proof.",
            "ಸ್ಥಳೀಯ ಎಪಿಎಂಸಿ ಮಂಡಿಗಳಲ್ಲಿ ನೋಂದಾಯಿತ ಬ್ಯಾಂಕ್ ಖಾತೆ ಮತ್ತು ಗುರುತಿನ ಚೀಟಿ ಹೊಂದಿರುವ ರೈತರು.",
            "Transparent online bidding, wider buyer reach, and direct digital payments to farmer accounts.",
            "ಪಾರದರ್ಶಕ ಆನ್‌ಲೈನ್ ಹರಾಜು, ಹೆಚ್ಚಿನ ಖರೀದಿದಾರರ ಸಂಪರ್ಕ ಮತ್ತು ನೇರ ಡಿಜಿಟಲ್ ಪಾವತಿ.",
            "https://www.enam.gov.in/",
        ),
        (
            "Karnataka Raitha Shakti / Krishi Bhagya",
            "ಕರ್ನಾಟಕ ರೈತ ಶಕ್ತಿ / ಕೃಷಿ ಭಾಗ್ಯ ಯೋಜನೆ",
            "State Support",
            "Karnataka state agricultural support for farm mechanization, rainwater harvesting (Krishi Honda), and micro-irrigation.",
            "ಕೃಷಿ ಯಾಂತ್ರೀಕರಣ, ಮಳೆನೀರು ಕೊಯ್ಲು (ಕೃಷಿ ಹೊಂಡ) ಮತ್ತು ಸೂಕ್ಷ್ಮ ನೀರಾವರಿಗೆ ಕರ್ನಾಟಕ ರಾಜ್ಯ ಸರ್ಕಾರದ ನೆರವು.",
            "Farmers residing in Karnataka with valid FRUITS ID and RTC (Pahani) land records.",
            "ಮಾನ್ಯವಾದ FRUITS ಐಡಿ ಮತ್ತು ಪಹಣಿ (RTC) ದಾಖಲೆ ಹೊಂದಿರುವ ಕರ್ನಾಟಕದ ರೈತರು.",
            "Subsidies on farm ponds, drip/sprinkler irrigation sets, and agricultural machinery through Raitha Samparka Kendras.",
            "ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರಗಳ ಮೂಲಕ ಕೃಷಿ ಹೊಂಡ, ಹನಿ ನೀರಾವರಿ ಮತ್ತು ಕೃಷಿ ಉಪಕರಣಗಳಿಗೆ ಸಹಾಯಧನ.",
            "https://raitamitra.karnataka.gov.in/",
        ),
    ]
    conn.executemany(
        """
        INSERT INTO schemes
        (name_en, name_kn, category, description_en, description_kn,
         eligibility_en, eligibility_kn, benefits_en, benefits_kn, official_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        schemes_rows,
    )
