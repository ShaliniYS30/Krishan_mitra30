"""Bilingual (English & Kannada) agriculture chatbot knowledge service."""

from datetime import datetime, timezone
from typing import Optional

from ..database import db_session
from ..models import ChatbotResponse

KNOWLEDGE_BASE = [
    {
        "topic": "Crop Cultivation",
        "keywords": [
            "crop", "cultivation", "sow", "seed", "rice", "paddy", "ragi",
            "maize", "wheat", "tomato", "kharif", "rabi", "planting", "harvest",
            "ಬೆಳೆ", "ಸಾಗುವಳಿ", "ಬಿತ್ತನೆ", "ಬೀಜ", "ಭತ್ತ", "ರಾಗಿ", "ಮೆಕ್ಕೆಜೋಳ", "ಕೊಯ್ಲು",
        ],
        "reply_en": (
            "For healthy crop cultivation:\n"
            "1. Choose season-appropriate certified seeds (Kharif: Rice, Ragi, Maize, Tur; Rabi: Wheat, Chickpea, Groundnut).\n"
            "2. Treat seeds with Trichoderma or bio-fertilizers before sowing to prevent early root rot.\n"
            "3. Maintain recommended row-to-row spacing for sunlight and airflow.\n"
            "You can also use the Crop Recommendation page with your soil N-P-K and pH values for a tailored ML suggestion."
        ),
        "reply_kn": (
            "ಉತ್ತಮ ಬೆಳೆ ಸಾಗುವಳಿಗಾಗಿ ಮುಖ್ಯ ಸಲಹೆಗಳು:\n"
            "1. ಋತುವಿಗೆ ತಕ್ಕ ಪ್ರಮಾಣೀಕೃತ ಬೀಜಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡಿ (ಖರೀಫ್: ಭತ್ತ, ರಾಗಿ, ಮೆಕ್ಕೆಜೋಳ, ತೊಗರಿ; ರಬಿ: ಗೋಧಿ, ಕಡಲೆ, ಶೇಂಗಾ).\n"
            "2. ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಬೀಜೋಪಚಾರ ಮಾಡಿ (ಟ್ರೈಕೋಡರ್ಮಾ ಅಥವಾ ಜೈವಿಕ ಗೊಬ್ಬರ ಬಳಸಿ).\n"
            "3. ಸೂರ್ಯನ ಬೆಳಕು ಮತ್ತು ಗಾಳಿಗಾಗಿ ಸಸಿಗಳ ನಡುವೆ ಸೂಕ್ತ ಅಂತರ ಕಾಪಾಡಿ.\n"
            "ನಿಮ್ಮ ಮಣ್ಣಿನ N-P-K ಮತ್ತು pH ಮೌಲ್ಯಗಳನ್ನು ನಮೂದಿಸಿ Crop Recommendation ವಿಭಾಗದಲ್ಲಿ ಬೆಳೆ ಸಲಹೆ ಪಡೆಯಿರಿ."
        ),
    },
    {
        "topic": "Fertilizers",
        "keywords": [
            "fertilizer", "urea", "dap", "npk", "potash", "manure", "compost",
            "nutrient", "vermicompost", "nitrogen", "phosphorus", "potassium",
            "ಗೊಬ್ಬರ", "ರಸಗೊಬ್ಬರ", "ಯೂರಿಯಾ", "ಡಿಎಪಿ", "ಕಾಂಪೋಸ್ಟ್", "ಸಾವಯವ", "ಪೋಷಕಾಂಶ",
        ],
        "reply_en": (
            "Balanced fertilizer management improves yield and protects soil:\n"
            "1. Apply well-decomposed farmyard manure (FYM) or vermicompost before final ploughing.\n"
            "2. Base chemical NPK doses on your Soil Health Card rather than guessing.\n"
            "3. Split nitrogen (urea) into 2-3 applications (basal, tillering/vegetative, flowering) to reduce leaching.\n"
            "4. Include micronutrients like Zinc and Boron where deficiencies appear."
        ),
        "reply_kn": (
            "ಸಮತೋಲಿತ ಗೊಬ್ಬರ ನಿರ್ವಹಣೆ ಇಳುವರಿ ಹೆಚ್ಚಿಸುತ್ತದೆ:\n"
            "1. ಕೊನೆಯ ಉಳುಮೆಯ ಸಮಯದಲ್ಲಿ ಚೆನ್ನಾಗಿ ಕೊಳೆತ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಅಥವಾ ಎರೆಹುಳು ಗೊಬ್ಬರ ಹಾಕಿ.\n"
            "2. ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಆಧಾರದ ಮೇಲೆ ಮಾತ್ರ NPK ರಸಗೊಬ್ಬರ ಬಳಸಿ.\n"
            "3. ಸಾರಜನಕ (ಯೂರಿಯಾ) ಗೊಬ್ಬರವನ್ನು ಒಂದೇ ಬಾರಿಗೆ ಹಾಕದೆ 2-3 ಹಂತಗಳಲ್ಲಿ ನೀಡಿ.\n"
            "4. ಅಗತ್ಯವಿದ್ದಲ್ಲಿ ಸತು (Zinc) ಮತ್ತು ಬೋರಾನ್ ಸೂಕ್ಷ್ಮ ಪೋಷಕಾಂಶಗಳನ್ನು ಬಳಸಿ."
        ),
    },
    {
        "topic": "Irrigation",
        "keywords": [
            "irrigation", "water", "drip", "sprinkler", "moisture", "drought",
            "pump", "borewell", "rainwater",
            "ನೀರಾವರಿ", "ನೀರು", "ಹನಿ ನೀರಾವರಿ", "ತುಂತುರು", "ತೇವಾಂಶ", "ಮಳೆ",
        ],
        "reply_en": (
            "Smart irrigation saves water and prevents root diseases:\n"
            "1. Prefer drip or sprinkler irrigation to save 35-50% water and keep fertilizer near roots.\n"
            "2. Irrigate early morning or late evening to minimize evaporation loss.\n"
            "3. Critical stages needing moisture: germination, flowering, and grain/pod filling.\n"
            "4. Use mulching (crop residue) to retain soil moisture in dry weeks."
        ),
        "reply_kn": (
            "ಸಮರ್ಪಕ ನೀರಾವರಿ ನೀರು ಉಳಿಸುತ್ತದೆ ಮತ್ತು ಬೆಳೆ ರಕ್ಷಿಸುತ್ತದೆ:\n"
            "1. ಹನಿ ನೀರಾವರಿ ಅಥವಾ ತುಂತುರು ನೀರಾವರಿ ಬಳಸುವುದರಿಂದ ಶೇ. 35-50 ರಷ್ಟು ನೀರು ಉಳಿತಾಯವಾಗುತ್ತದೆ.\n"
            "2. ಆವಿಯಾಗುವಿಕೆಯನ್ನು ತಡೆಯಲು ಬೆಳಗ್ಗೆ ಅಥವಾ ಸಂಜೆ ವೇಳೆ ನೀರು ಹಾಯಿಸಿ.\n"
            "3. ಮೊಳಕೆಯೊಡೆಯುವಿಕೆ, ಹೂಬಿಡುವಿಕೆ ಮತ್ತು ಕಾಳು ಕಟ್ಟುವ ಹಂತದಲ್ಲಿ ತೇವಾಂಶ ಬಹಳ ಮುಖ್ಯ.\n"
            "4. ಮಣ್ಣಿನ ತೇವಾಂಶ ಕಾಪಾಡಲು ಬೆಳೆ ತ್ಯಾಜ್ಯದಿಂದ ಹೊದಿಕೆ (Mulching) ಮಾಡಿ."
        ),
    },
    {
        "topic": "Pest Management",
        "keywords": [
            "pest", "insect", "disease", "fungus", "blight", "aphid", "bollworm",
            "neem", "spray", "leaf", "spot", "worm", "pesticide",
            "ಕೀಟ", "ರೋಗ", "ಹುಳು", "ಬೇವು", "ಸಿಂಪಡಣೆ", "ಎಲೆ", "ಚುಕ್ಕೆ", "ಶಿಲೀಂಧ್ರ",
        ],
        "reply_en": (
            "Integrated Pest Management (IPM) best practices:\n"
            "1. Monitor fields twice weekly; check leaf undersides for eggs, aphids, or whiteflies.\n"
            "2. Install yellow/blue sticky traps and pheromone traps (4-5 per acre) for early detection.\n"
            "3. Use neem oil (Azadirachtin 1500 ppm) as a gentle first-line deterrent.\n"
            "4. Rotate crops and avoid repeating the same chemical pesticide to prevent resistance."
        ),
        "reply_kn": (
            "ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ (IPM) ಕ್ರಮಗಳು:\n"
            "1. ವಾರಕ್ಕೆ ಎರಡು ಬಾರಿ ಜಮೀನು ಪರಿಶೀಲಿಸಿ, ಎಲೆಗಳ ಕೆಳಭಾಗದಲ್ಲಿ ಮೊಟ್ಟೆ ಅಥವಾ ರಸ ಹೀರುವ ಕೀಟಗಳಿವೆಯೇ ನೋಡಿ.\n"
            "2. ಎಕರೆಗೆ 4-5 ಹಳದಿ/ನೀಲಿ ಅಂಟು ಬಲೆಗಳು ಮತ್ತು ಫೆರೋಮೋನ್ ಬಲೆಗಳನ್ನು ಅಳವಡಿಸಿ.\n"
            "3. ಆರಂಭಿಕ ನಿಯಂತ್ರಣಕ್ಕಾಗಿ ಬೇವಿನ ಎಣ್ಣೆ (Neem oil) ಸಿಂಪಡಣೆ ಬಹಳ ಉಪಯುಕ್ತ.\n"
            "4. ಕೀಟ ನಿರೋಧಕ ಶಕ್ತಿ ತಪ್ಪಿಸಲು ಒಂದೇ ರಾಸಾಯನಿಕ ಔಷಧವನ್ನು ಪದೇ ಪದೇ ಬಳಸಬೇಡಿ."
        ),
    },
    {
        "topic": "Soil Health",
        "keywords": [
            "soil", "ph", "testing", "organic", "earthworm", "acidic", "alkaline",
            "fertility", "humus", "carbon",
            "ಮಣ್ಣು", "ಮಣ್ಣಿನ ಆರೋಗ್ಯ", "ಪರೀಕ್ಷೆ", "ಪಿಎಚ್", "ಫಲವತ್ತತೆ", "ಎರೆಹುಳು",
        ],
        "reply_en": (
            "Building long-term soil health:\n"
            "1. Test soil every 2 years (free under the Soil Health Card scheme).\n"
            "2. Ideal soil pH for most crops is 6.0 to 7.5.\n"
            "3. Practice crop rotation with legumes (chickpea, moong, tur) to naturally fix atmospheric nitrogen.\n"
            "4. Avoid burning crop residues; incorporate or compost them to boost organic carbon."
        ),
        "reply_kn": (
            "ದೀರ್ಘಕಾಲೀನ ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾಪಾಡಲು:\n"
            "1. ಪ್ರತಿ 2 ವರ್ಷಕ್ಕೊಮ್ಮೆ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ (ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಯೋಜನೆಯಡಿ ಉಚಿತ).\n"
            "2. ಬಹುತೇಕ ಬೆಳೆಗಳಿಗೆ ಮಣ್ಣಿನ pH ಮಟ್ಟ 6.0 ರಿಂದ 7.5 ರ ನಡುವೆ ಇರುವುದು ಉತ್ತಮ.\n"
            "3. ಮಣ್ಣಿನಲ್ಲಿ ನೈಸರ್ಗಿಕ ಸಾರಜನಕ ಹೆಚ್ಚಿಸಲು ದ್ವಿದಳ ಧಾನ್ಯಗಳೊಂದಿಗೆ (ಹೆಸರು, ತೊಗರಿ, ಕಡಲೆ) ಬೆಳೆ ಪರಿವರ್ತನೆ ಮಾಡಿ.\n"
            "4. ಬೆಳೆ ಕಡ್ಡಿಗಳನ್ನು ಸುಡಬೇಡಿ; ಅವುಗಳನ್ನು ಮಣ್ಣಿಗೆ ಸೇರಿಸಿ ಸಾವಯವ ಇಂಗಾಲ ಹೆಚ್ಚಿಸಿ."
        ),
    },
    {
        "topic": "Government Schemes",
        "keywords": [
            "scheme", "subsidy", "pm-kisan", "pmkisan", "pmfby", "insurance",
            "loan", "kcc", "credit", "kusum", "government", "enam", "raitamitra",
            "ಯೋಜನೆ", "ಸಹಾಯಧನ", "ಸಬ್ಸಿಡಿ", "ವಿಮೆ", "ಸಾಲ", "ಪಿಎಂ ಕಿಸಾನ್", "ಸರ್ಕಾರಿ",
        ],
        "reply_en": (
            "Key government agriculture schemes for farmers:\n"
            "- PM-KISAN: INR 6,000/year direct income support in 3 installments.\n"
            "- PMFBY: Low-premium crop insurance against weather and pest damage.\n"
            "- Kisan Credit Card (KCC): Subsidized crop loans up to INR 3 lakh.\n"
            "- PM-KUSUM & Karnataka Krishi Bhagya: Subsidies for solar pumps, drip irrigation, and farm ponds.\n"
            "Open the Government Schemes tab in the sidebar to view eligibility and official links."
        ),
        "reply_kn": (
            "ರೈತರಿಗಾಗಿ ಪ್ರಮುಖ ಸರ್ಕಾರಿ ಕೃಷಿ ಯೋಜನೆಗಳು:\n"
            "- ಪಿಎಂ-ಕಿಸಾನ್: ವರ್ಷಕ್ಕೆ ರೂ. 6,000 ನೇರ ಆರ್ಥಿಕ ನೆರವು.\n"
            "- ಫಸಲ್ ಬಿಮಾ (PMFBY): ಪ್ರಕೃತಿ ವಿಕೋಪ ಮತ್ತು ಬೆಳೆ ನಷ್ಟಕ್ಕೆ ಕಡಿಮೆ ದರದ ಬೆಳೆ ವಿಮೆ.\n"
            "- ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ (KCC): ಕಡಿಮೆ ಬಡ್ಡಿದರದಲ್ಲಿ ರೂ. 3 ಲಕ್ಷದವರೆಗೆ ಕೃಷಿ ಸಾಲ.\n"
            "- ಪಿಎಂ-ಕುಸುಮ್ ಮತ್ತು ಕೃಷಿ ಭಾಗ್ಯ: ಸೌರ ಪಂಪ್‌ಸೆಟ್, ಹನಿ ನೀರಾವರಿ ಮತ್ತು ಕೃಷಿ ಹೊಂಡಕ್ಕೆ ಸಹಾಯಧನ.\n"
            "ಹೆಚ್ಚಿನ ವಿವರ ಮತ್ತು ಅಧಿಕೃತ ಲಿಂಕ್‌ಗಳಿಗಾಗಿ Government Schemes ವಿಭಾಗವನ್ನು ನೋಡಿ."
        ),
    },
]

SUGGESTIONS_EN = [
    "How to improve soil health?",
    "Best fertilizer schedule for paddy",
    "Natural pest control tips",
    "Explain PM-KISAN and crop insurance",
]

SUGGESTIONS_KN = [
    "ಮಣ್ಣಿನ ಆರೋಗ್ಯವನ್ನು ಹೇಗೆ ಸುಧಾರಿಸುವುದು?",
    "ಬೆಳೆಗಳಿಗೆ ಸಮತೋಲಿತ ಗೊಬ್ಬರ ಸಲಹೆ",
    "ನೈಸರ್ಗಿಕ ಕೀಟ ನಿಯಂತ್ರಣ ಕ್ರಮಗಳು",
    "ಪಿಎಂ-ಕಿಸಾನ್ ಮತ್ತು ಬೆಳೆ ವಿಮೆ ಮಾಹಿತಿ",
]


def answer_farmer_question(
    message: str, language: str = "en", user_id: Optional[int] = None
) -> ChatbotResponse:
    """Match a farmer's query against agricultural knowledge topics and save to SQLite."""
    lang = "kn" if language == "kn" else "en"
    normalized = message.lower().strip()

    best_entry = None
    best_score = 0
    for entry in KNOWLEDGE_BASE:
        score = sum(1 for kw in entry["keywords"] if kw in normalized)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry is not None and best_score > 0:
        topic = best_entry["topic"]
        reply = best_entry["reply_kn"] if lang == "kn" else best_entry["reply_en"]
    else:
        topic = "General Agriculture"
        if lang == "kn":
            reply = (
                "ನಮಸ್ಕಾರ! ನಾನು ಕಿಸಾನ್‌ಮಿತ್ರ ಕೃಷಿ ಸಹಾಯಕ.\n"
                "ನಾನು ನಿಮಗೆ ಈ ವಿಷಯಗಳಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ:\n"
                "• ಬೆಳೆ ಸಾಗುವಳಿ ಮತ್ತು ಬೀಜ ಆಯ್ಕೆ\n"
                "• ರಸಗೊಬ್ಬರ ಮತ್ತು ಸಾವಯವ ಗೊಬ್ಬರ\n"
                "• ಹನಿ ನೀರಾವರಿ ಮತ್ತು ನೀರು ನಿರ್ವಹಣೆ\n"
                "• ಕೀಟ ಮತ್ತು ರೋಗ ನಿಯಂತ್ರಣ\n"
                "• ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಮತ್ತು ಸರ್ಕಾರಿ ಕೃಷಿ ಯೋಜನೆಗಳು\n\n"
                "ದಯವಿಟ್ಟು ಮೇಲಿನ ಯಾವುದೇ ವಿಷಯದ ಬಗ್ಗೆ ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ."
            )
        else:
            reply = (
                "Namaste! I am your KisanMitra Agriculture Assistant.\n"
                "I can help you with:\n"
                "• Crop cultivation & seasonal planting\n"
                "• Fertilizers & organic nutrition\n"
                "• Irrigation & water-saving methods\n"
                "• Pest management & IPM\n"
                "• Soil health & government schemes\n\n"
                "Ask a question or tap one of the quick topic buttons below!"
            )

    now_iso = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO chat_messages (user_id, language, user_message, bot_reply, topic, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, lang, message.strip(), reply, topic, now_iso),
        )

    return ChatbotResponse(
        reply=reply,
        topic=topic,
        language=lang,
        suggestions=SUGGESTIONS_KN if lang == "kn" else SUGGESTIONS_EN,
    )


def get_chat_history(user_id: int, limit: int = 30) -> list[dict]:
    """Return recent chat interactions for a logged-in farmer."""
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT id, language, user_message, bot_reply, topic, created_at
            FROM chat_messages
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]
