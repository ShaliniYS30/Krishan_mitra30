/**
 * KisanMitra Frontend Application
 * Connects all 8 dashboard sections to the FastAPI backend,
 * supports English & Kannada localization, and enables browser Voice (STT & TTS).
 */

const state = {
  lang: localStorage.getItem("km_lang") || "en",
  token: localStorage.getItem("km_token") || "",
  user: null,
  activeSection: "home",
  lastCropSpeech: "",
  lastDiseaseSpeech: "",
};

const I18N = {
  en: {
    brandSubtitle: "Smart Agriculture Assistant",
    navHome: "Home",
    navCrop: "Crop Recommendation",
    navDisease: "Disease Detection",
    navChatbot: "AI Chatbot",
    navMarket: "Market Prices",
    navSchemes: "Government Schemes",
    navWeather: "Weather",
    navProfile: "My Profile",
    guestFarmer: "Guest Farmer",
    signInHint: "Sign in to save history",
    apiDocsLink: "API Docs (Swagger)",
    loginRegisterBtn: "Login / Register",
    profileBtnLabel: "My Profile",
    homeSubtitle: "Welcome to your digital farming dashboard",
    heroBadge: "Voice & Multilingual Ready",
    heroTitle: "Empowering Farmers with Smart Decisions",
    heroDesc:
      "Check soil-based ML crop recommendations, ask questions by voice in English or Kannada, explore mandi prices, and browse official government schemes—all in one place.",
    startCropCheck: "🌱 Check Best Crop",
    askVoiceAssistant: "🎤 Ask AI Assistant",
    statCropsLabel: "Crop Checks Saved",
    statDiseaseLabel: "Leaf Images Uploaded",
    statMarketLabel: "Sample Market Crops",
    statSchemesLabel: "Govt Schemes Listed",
    quickServicesTitle: "Quick Farmer Tools",
    quickCropDesc: "ML prediction from NPK, pH, temperature & rainfall",
    quickDiseaseDesc: "Upload leaf photo & inspect model status/care tips",
    quickChatDesc: "Voice & text farming advice in English or Kannada",
    quickMarketDesc: "Filter mandi crop prices by crop & market",
    quickSchemesDesc: "PM-KISAN, PMFBY, KCC & Karnataka schemes",
    quickWeatherDesc: "Live OpenWeather forecast when API key is configured",
    cropFormTitle: "Soil & Climate Input",
    cropFormDesc: "Powered by a trained scikit-learn RandomForest ML model across 16 crops.",
    fillSampleBtn: "Fill Sample Soil",
    labelN: "Nitrogen (N) kg/ha",
    labelP: "Phosphorus (P) kg/ha",
    labelK: "Potassium (K) kg/ha",
    labelPh: "Soil pH (0–14)",
    labelTemp: "Temperature (°C)",
    labelHumidity: "Humidity (%)",
    labelRainfall: "Rainfall (mm)",
    labelLocation: "Location (District/Village)",
    predictCropBtn: "🌱 Recommend Best Crop",
    cropResultTitle: "Recommendation Result",
    speakBtn: "Read Aloud",
    cropResultPlaceholder: "Enter soil and weather readings on the left to see the ML crop recommendation.",
    recentSavedTitle: "Your Saved History",
    diseaseUploadTitle: "Upload Crop or Leaf Photo",
    diseaseUploadDesc:
      "Upload a clear photo of a plant leaf. Only real trained model outputs are shown—never fake guesses.",
    labelCropOptional: "Crop Name (Optional)",
    chooseLeafPhoto: "Click to select a JPG, PNG, or WEBP leaf photo (max 8 MB)",
    analyzeLeafBtn: "🍃 Upload & Inspect Leaf",
    diseaseResultTitle: "Inspection & Disease Analysis",
    diseasePlaceholder: "Upload a leaf photo to display it and check model availability.",
    recentUploadsTitle: "Your Uploaded Leaf Records",
    chatbotTitle: "KisanMitra Voice & Text Assistant",
    chatbotSubtitle:
      "Ask about crop cultivation, fertilizers, irrigation, pests, soil health, or government schemes.",
    topicCultivation: "Crop Cultivation",
    topicFertilizers: "Fertilizers",
    topicIrrigation: "Irrigation",
    topicPests: "Pest Management",
    topicSoil: "Soil Health",
    topicSchemes: "Govt Schemes",
    voiceBtn: "Speak",
    listeningBtn: "Listening...",
    chatInputPlaceholder: "Type or speak your farming question...",
    sendBtn: "Send",
    marketTitle: "Crop Market (Mandi) Prices",
    selectCropLabel: "Select Crop",
    selectLocationLabel: "Select Market Location",
    allCrops: "All Crops",
    allLocations: "All Locations",
    filterBtn: "Apply Filter",
    resetBtn: "Reset",
    colCrop: "Crop",
    colVariety: "Variety",
    colLocation: "Market",
    colMin: "Min Price",
    colModal: "Modal Price",
    colMax: "Max Price",
    colUnit: "Unit",
    colDate: "Updated",
    schemesTitle: "Government Agriculture Schemes",
    schemesSubtitle: "Explore central & state farmer welfare programs with official portals.",
    searchSchemesLabel: "Search Schemes",
    searchSchemesPlaceholder: "e.g., PM-KISAN, insurance, loan...",
    categoryLabel: "Category",
    allCategories: "All Categories",
    searchBtn: "Search",
    weatherTitle: "Weather Information",
    weatherSubtitle: "Checks live weather when OPENWEATHER_API_KEY is configured in .env.",
    weatherCityLabel: "City / District Name",
    checkWeatherBtn: "Check Weather",
    loginTab: "Farmer Login",
    registerTab: "New Farmer Registration",
    phoneOrEmailLabel: "Phone Number or Email",
    passwordLabel: "Password",
    loginBtn: "Login to KisanMitra",
    fullNameLabel: "Full Name",
    phoneLabel: "Phone Number",
    emailOptionalLabel: "Email (Optional)",
    passwordMinLabel: "Password (min 6 chars)",
    locationLabel: "District / Village",
    prefLangLabel: "Preferred Language",
    farmSizeLabel: "Farm Size (Acres)",
    primaryCropsLabel: "Primary Crops",
    registerBtn: "Create Farmer Account",
    logoutBtn: "Logout",
    saveProfileBtn: "Save Profile Changes",
    voiceReady: "Voice Supported",
    voiceUnavailable: "Voice Mic Unavailable in Browser",
    sampleBadge: "Sample Data (Not Live)",
    liveBadge: "Live Market Data",
  },
  kn: {
    brandSubtitle: "ಸ್ಮಾರ್ಟ್ ಕೃಷಿ ಸಹಾಯಕ",
    navHome: "ಮುಖಪುಟ",
    navCrop: "ಬೆಳೆ ಶಿಫಾರಸು",
    navDisease: "ರೋಗ ಪತ್ತೆ",
    navChatbot: "AI ಕೃಷಿ ಚಾಟ್‌ಬಾಟ್",
    navMarket: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳು",
    navSchemes: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
    navWeather: "ಹವಾಮಾನ ಮಾಹಿತಿ",
    navProfile: "ನನ್ನ ಪ್ರೊಫೈಲ್",
    guestFarmer: "ಅತಿಥಿ ರೈತ",
    signInHint: "ಇತಿಹಾಸ ಉಳಿಸಲು ಲಾಗಿನ್ ಆಗಿ",
    apiDocsLink: "API ದಾಖಲೆ (Swagger)",
    loginRegisterBtn: "ಲಾಗಿನ್ / ನೋಂದಣಿ",
    profileBtnLabel: "ನನ್ನ ಪ್ರೊಫೈಲ್",
    homeSubtitle: "ನಿಮ್ಮ ಡಿಜಿಟಲ್ ಕೃಷಿ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ಗೆ ಸ್ವಾಗತ",
    heroBadge: "ಧ್ವನಿ ಮತ್ತು ಕನ್ನಡ ಬೆಂಬಲಿತ",
    heroTitle: "ಸ್ಮಾರ್ಟ್ ತಂತ್ರಜ್ಞಾನದಿಂದ ರೈತರಿಗೆ ನೆರವು",
    heroDesc:
      "ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಆಧಾರಿತ ಬೆಳೆ ಶಿಫಾರಸು ಪಡೆಯಿರಿ, ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಧ್ವನಿ ಮೂಲಕ ಪ್ರಶ್ನೆ ಕೇಳಿ, ಮಾರುಕಟ್ಟೆ ದರಗಳು ಮತ್ತು ಸರ್ಕಾರಿ ಯೋಜನೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    startCropCheck: "🌱 ಸೂಕ್ತ ಬೆಳೆ ಪರಿಶೀಲಿಸಿ",
    askVoiceAssistant: "🎤 ಸಹಾಯಕರನ್ನು ಕೇಳಿ",
    statCropsLabel: "ಬೆಳೆ ಶಿಫಾರಸುಗಳು",
    statDiseaseLabel: "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಎಲೆ ಚಿತ್ರಗಳು",
    statMarketLabel: "ಮಾದರಿ ಮಾರುಕಟ್ಟೆ ಬೆಳೆಗಳು",
    statSchemesLabel: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
    quickServicesTitle: "ರೈತರಿಗೆ ತ್ವರಿತ ಸೇವೆಗಳು",
    quickCropDesc: "NPK, pH, ತಾಪಮಾನ ಮತ್ತು ಮಳೆಯ ಆಧಾರದ ಮೇಲೆ ML ಬೆಳೆ ಸಲಹೆ",
    quickDiseaseDesc: "ಎಲೆ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಮಾದರಿ ಸ್ಥಿತಿ ಮತ್ತು ಸಲಹೆ ನೋಡಿ",
    quickChatDesc: "ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಧ್ವನಿ ಮತ್ತು ಪಠ್ಯ ಕೃಷಿ ಸಲಹೆ",
    quickMarketDesc: "ಬೆಳೆ ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಪ್ರಕಾರ ದರಗಳನ್ನು ಹುಡುಕಿ",
    quickSchemesDesc: "ಪಿಎಂ-ಕಿಸಾನ್, ಫಸಲ್ ಬಿಮಾ, ಕೆಸಿಸಿ ಮತ್ತು ಕರ್ನಾಟಕ ಯೋಜನೆಗಳು",
    quickWeatherDesc: "API ಕೀ ಸೇರಿಸಿದಾಗ ನೇರ ಹವಾಮಾನ ಮಾಹಿತಿ",
    cropFormTitle: "ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ವಿವರಗಳು",
    cropFormDesc: "16 ಪ್ರಮುಖ ಬೆಳೆಗಳ ಮೇಲೆ ತರಬೇತಿ ಪಡೆದ RandomForest ML ಮಾದರಿ.",
    fillSampleBtn: "ಮಾದರಿ ಮೌಲ್ಯ ತುಂಬಿ",
    labelN: "ಸಾರಜನಕ (N) kg/ha",
    labelP: "ರಂಜಕ (P) kg/ha",
    labelK: "ಪೊಟ್ಯಾಷ್ (K) kg/ha",
    labelPh: "ಮಣ್ಣಿನ pH (0–14)",
    labelTemp: "ತಾಪಮಾನ (°C)",
    labelHumidity: "ತೇವಾಂಶ (%)",
    labelRainfall: "ಮಳೆ (mm)",
    labelLocation: "ಸ್ಥಳ (ಜಿಲ್ಲೆ / ಗ್ರಾಮ)",
    predictCropBtn: "🌱 ಸೂಕ್ತ ಬೆಳೆ ಶಿಫಾರಸು ಪಡೆಯಿರಿ",
    cropResultTitle: "ಶಿಫಾರಸು ಫಲಿತಾಂಶ",
    speakBtn: "ಕೇಳಿ (ಓದು)",
    cropResultPlaceholder: "ಬೆಳೆ ಶಿಫಾರಸು ನೋಡಲು ಎಡಭಾಗದಲ್ಲಿ ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ವಿವರಗಳನ್ನು ನಮೂದಿಸಿ.",
    recentSavedTitle: "ನಿಮ್ಮ ಉಳಿಸಿದ ಇತಿಹಾಸ",
    diseaseUploadTitle: "ಬೆಳೆ ಅಥವಾ ಎಲೆಯ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
    diseaseUploadDesc:
      "ಸ್ಪಷ್ಟವಾದ ಎಲೆಯ ಫೋಟೋವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. ತರಬೇತಿ ಪಡೆದ ಮಾದರಿ ಇದ್ದರೆ ಮಾತ್ರ ಫಲಿತಾಂಶ ತೋರಿಸಲಾಗುತ್ತದೆ.",
    labelCropOptional: "ಬೆಳೆಯ ಹೆಸರು (ಐಚ್ಛಿಕ)",
    chooseLeafPhoto: "JPG, PNG ಅಥವಾ WEBP ಎಲೆ ಫೋಟೋ ಆಯ್ಕೆಮಾಡಿ (ಗರಿಷ್ಠ 8 MB)",
    analyzeLeafBtn: "🍃 ಎಲೆ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಪರಿಶೀಲಿಸಿ",
    diseaseResultTitle: "ಪರಿಶೀಲನೆ ಮತ್ತು ರೋಗ ವಿಶ್ಲೇಷಣೆ",
    diseasePlaceholder: "ಚಿತ್ರವನ್ನು ನೋಡಲು ಮತ್ತು ಮಾದರಿ ಲಭ್ಯತೆ ಪರಿಶೀಲಿಸಲು ಎಲೆ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    recentUploadsTitle: "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಎಲೆ ದಾಖಲೆಗಳು",
    chatbotTitle: "ಕಿಸಾನ್‌ಮಿತ್ರ ಧ್ವನಿ ಮತ್ತು ಪಠ್ಯ ಸಹಾಯಕ",
    chatbotSubtitle:
      "ಬೆಳೆ ಸಾಗುವಳಿ, ಗೊಬ್ಬರ, ನೀರಾವರಿ, ಕೀಟ ನಿಯಂತ್ರಣ, ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಅಥವಾ ಯೋಜನೆಗಳ ಬಗ್ಗೆ ಕೇಳಿ.",
    topicCultivation: "ಬೆಳೆ ಸಾಗುವಳಿ",
    topicFertilizers: "ಗೊಬ್ಬರಗಳು",
    topicIrrigation: "ನೀರಾವರಿ",
    topicPests: "ಕೀಟ ನಿಯಂತ್ರಣ",
    topicSoil: "ಮಣ್ಣಿನ ಆರೋಗ್ಯ",
    topicSchemes: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
    voiceBtn: "ಮಾತನಾಡಿ",
    listeningBtn: "ಕೇಳುತ್ತಿದೆ...",
    chatInputPlaceholder: "ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಮಾತನಾಡಿ...",
    sendBtn: "ಕಳುಹಿಸಿ",
    marketTitle: "ಕೃಷಿ ಮಾರುಕಟ್ಟೆ (ಮಂಡಿ) ಬೆಲೆಗಳು",
    selectCropLabel: "ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ",
    selectLocationLabel: "ಮಾರುಕಟ್ಟೆ ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ",
    allCrops: "ಎಲ್ಲಾ ಬೆಳೆಗಳು",
    allLocations: "ಎಲ್ಲಾ ಮಾರುಕಟ್ಟೆಗಳು",
    filterBtn: "ಫಿಲ್ಟರ್ ಮಾಡಿ",
    resetBtn: "ಮರುಹೊಂದಿಸಿ",
    colCrop: "ಬೆಳೆ",
    colVariety: "ತಳಿ",
    colLocation: "ಮಾರುಕಟ್ಟೆ",
    colMin: "ಕನಿಷ್ಠ ಬೆಲೆ",
    colModal: "ಸರಾಸರಿ ಬೆಲೆ",
    colMax: "ಗರಿಷ್ಠ ಬೆಲೆ",
    colUnit: "ಘಟಕ",
    colDate: "ದಿನಾಂಕ",
    schemesTitle: "ಸರ್ಕಾರಿ ಕೃಷಿ ಯೋಜನೆಗಳು",
    schemesSubtitle: "ಕೇಂದ್ರ ಮತ್ತು ರಾಜ್ಯ ಸರ್ಕಾರದ ರೈತ ಕಲ್ಯಾಣ ಯೋಜನೆಗಳು ಮತ್ತು ಅಧಿಕೃತ ಲಿಂಕ್‌ಗಳು.",
    searchSchemesLabel: "ಯೋಜನೆ ಹುಡುಕಿ",
    searchSchemesPlaceholder: "ಉದಾ: ಪಿಎಂ-ಕಿಸಾನ್, ವಿಮೆ, ಸಾಲ...",
    categoryLabel: "ವರ್ಗ",
    allCategories: "ಎಲ್ಲಾ ವರ್ಗಗಳು",
    searchBtn: "ಹುಡುಕಿ",
    weatherTitle: "ಹವಾಮಾನ ಮಾಹಿತಿ",
    weatherSubtitle: ".env ನಲ್ಲಿ OPENWEATHER_API_KEY ಇದ್ದಾಗ ನೇರ ಹವಾಮಾನ ತೋರಿಸುತ್ತದೆ.",
    weatherCityLabel: "ನಗರ / ಜಿಲ್ಲೆಯ ಹೆಸರು",
    checkWeatherBtn: "ಹವಾಮಾನ ಪರಿಶೀಲಿಸಿ",
    loginTab: "ರೈತ ಲಾಗಿನ್",
    registerTab: "ಹೊಸ ರೈತ ನೋಂದಣಿ",
    phoneOrEmailLabel: "ಫೋನ್ ಸಂಖ್ಯೆ ಅಥವಾ ಇಮೇಲ್",
    passwordLabel: "ಪಾಸ್‌ವರ್ಡ್",
    loginBtn: "ಲಾಗಿನ್ ಆಗಿ",
    fullNameLabel: "ಪೂರ್ಣ ಹೆಸರು",
    phoneLabel: "ಫೋನ್ ಸಂಖ್ಯೆ",
    emailOptionalLabel: "ಇಮೇಲ್ (ಐಚ್ಛಿಕ)",
    passwordMinLabel: "ಪಾಸ್‌ವರ್ಡ್ (ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳು)",
    locationLabel: "ಜಿಲ್ಲೆ / ಗ್ರಾಮ",
    prefLangLabel: "ಆದ್ಯತೆಯ ಭಾಷೆ",
    farmSizeLabel: "ಜಮೀನಿನ ವಿಸ್ತೀರ್ಣ (ಎಕರೆ)",
    primaryCropsLabel: "ಪ್ರಮುಖ ಬೆಳೆಗಳು",
    registerBtn: "ರೈತ ಖಾತೆ ರಚಿಸಿ",
    logoutBtn: "ಲಾಗ್ ಔಟ್",
    saveProfileBtn: "ಬದಲಾವಣೆಗಳನ್ನು ಉಳಿಸಿ",
    voiceReady: "ಧ್ವನಿ ಬೆಂಬಲ ಸಿದ್ಧವಾಗಿದೆ",
    voiceUnavailable: "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಮೈಕ್ ಬೆಂಬಲವಿಲ್ಲ",
    sampleBadge: "ಮಾದರಿ ದರ (Live ಅಲ್ಲ)",
    liveBadge: "ನೇರ ಮಾರುಕಟ್ಟೆ ದರ",
  },
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text == null ? "" : String(text);
  return div.innerHTML;
}

function showAlert(message, type = "success") {
  const box = document.getElementById("globalAlert");
  box.textContent = message;
  box.className = `alert ${type}`;
  clearTimeout(showAlert._timer);
  showAlert._timer = setTimeout(() => {
    box.className = "alert hidden";
  }, 5500);
}

async function apiFetch(url, options = {}) {
  const headers = new Headers(options.headers || {});
  if (state.token) {
    headers.set("Authorization", `Bearer ${state.token}`);
  }
  const res = await fetch(url, { ...options, headers });
  let data = null;
  try {
    data = await res.json();
  } catch {
    data = null;
  }
  if (!res.ok) {
    const detail = (data && (data.detail || data.message)) || `Request failed (${res.status})`;
    throw new Error(detail);
  }
  return data;
}

/* ---------------- Language & Voice ---------------- */

function applyTranslations() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    el.textContent = t(key);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.getAttribute("data-i18n-placeholder");
    el.setAttribute("placeholder", t(key));
  });
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === state.lang);
  });
  updateAuthUI();
  updateVoiceBadge();
  updatePageHeader();
}

function setLanguage(lang) {
  state.lang = lang === "kn" ? "kn" : "en";
  localStorage.setItem("km_lang", state.lang);
  applyTranslations();
  // Refresh dynamic sections so notices & scheme text match active language
  if (state.activeSection === "market") loadMarketPrices();
  if (state.activeSection === "schemes") loadSchemes();
  if (state.activeSection === "weather") checkWeather();
}

function speakText(text) {
  if (!("speechSynthesis" in window)) {
    showAlert("Text-to-Speech is not supported in this browser.", "warning");
    return;
  }
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  const desiredLang = state.lang === "kn" ? "kn-IN" : "en-IN";
  utter.lang = desiredLang;

  const voices = window.speechSynthesis.getVoices();
  const match = voices.find((v) =>
    v.lang.toLowerCase().startsWith(state.lang === "kn" ? "kn" : "en")
  );
  if (match) utter.voice = match;
  utter.rate = 0.96;
  window.speechSynthesis.speak(utter);
}

function updateVoiceBadge() {
  const badge = document.getElementById("voiceSupportBadge");
  const micBtn = document.getElementById("micBtn");
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (SpeechRec) {
    badge.textContent = `🎤 ${t("voiceReady")}`;
    badge.className = "pill-badge";
    micBtn.disabled = false;
  } else {
    badge.textContent = t("voiceUnavailable");
    badge.className = "pill-badge neutral";
    micBtn.disabled = true;
  }
}

/* ---------------- Navigation ---------------- */

const SECTION_TITLE_KEYS = {
  home: "navHome",
  crop: "navCrop",
  disease: "navDisease",
  chatbot: "navChatbot",
  market: "navMarket",
  schemes: "navSchemes",
  weather: "navWeather",
  profile: "navProfile",
};

function updatePageHeader() {
  const titleEl = document.getElementById("pageTitle");
  titleEl.textContent = t(SECTION_TITLE_KEYS[state.activeSection] || "navHome");
}

function navigateTo(sectionName) {
  state.activeSection = sectionName;
  document.querySelectorAll(".dashboard-section").forEach((sec) => {
    sec.classList.toggle("active", sec.id === `section-${sectionName}`);
  });
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.section === sectionName);
  });
  updatePageHeader();
  closeMobileSidebar();

  if (sectionName === "home") loadDashboardSummary();
  if (sectionName === "crop") loadCropHistory();
  if (sectionName === "disease") loadDiseaseHistory();
  if (sectionName === "chatbot") loadChatHistory();
  if (sectionName === "market") loadMarketPrices();
  if (sectionName === "schemes") loadSchemes();
  if (sectionName === "weather") checkWeather();
}

function openMobileSidebar() {
  document.getElementById("sidebar").classList.add("open");
  document.getElementById("sidebarOverlay").classList.add("open");
}

function closeMobileSidebar() {
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("sidebarOverlay").classList.remove("open");
}

/* ---------------- Auth & Profile ---------------- */

function updateAuthUI() {
  const dot = document.getElementById("authDot");
  const nameEl = document.getElementById("sidebarUserName");
  const subEl = document.getElementById("sidebarUserSub");
  const topBtn = document.getElementById("topAuthBtn");
  const authForms = document.getElementById("authFormsContainer");
  const profDetails = document.getElementById("profileDetailsContainer");

  if (state.user) {
    dot.className = "status-dot online";
    nameEl.textContent = state.user.full_name;
    subEl.textContent = `${state.user.location} • ${state.user.phone}`;
    topBtn.textContent = t("profileBtnLabel");
    authForms.classList.add("hidden");
    profDetails.classList.remove("hidden");

    document.getElementById("profileHeaderName").textContent = state.user.full_name;
    document.getElementById("profileHeaderPhone").textContent = `${state.user.phone}${state.user.email ? " • " + state.user.email : ""}`;
    document.getElementById("profName").value = state.user.full_name || "";
    document.getElementById("profEmail").value = state.user.email || "";
    document.getElementById("profLocation").value = state.user.location || "";
    document.getElementById("profLang").value = state.user.preferred_language || "en";
    document.getElementById("profFarmSize").value = state.user.farm_size_acres ?? 0;
    document.getElementById("profCrops").value = state.user.primary_crops || "";

    const locInput = document.getElementById("cropLocation");
    if (locInput && !locInput.value) locInput.value = state.user.location || "";
  } else {
    dot.className = "status-dot offline";
    nameEl.textContent = t("guestFarmer");
    subEl.textContent = t("signInHint");
    topBtn.textContent = t("loginRegisterBtn");
    authForms.classList.remove("hidden");
    profDetails.classList.add("hidden");
  }
}

async function restoreSession() {
  if (!state.token) {
    state.user = null;
    updateAuthUI();
    return;
  }
  try {
    state.user = await apiFetch("/api/auth/me");
    updateAuthUI();
  } catch {
    state.token = "";
    state.user = null;
    localStorage.removeItem("km_token");
    updateAuthUI();
  }
}

/* ---------------- Home Summary ---------------- */

async function loadDashboardSummary() {
  try {
    const data = await apiFetch("/api/dashboard/summary");
    document.getElementById("statCropRuns").textContent = data.crop_recommendations_count;
    document.getElementById("statDiseaseRuns").textContent = data.disease_uploads_count;
    document.getElementById("statMarketCrops").textContent = data.market_crops_count;
    document.getElementById("statSchemes").textContent = data.schemes_count;
  } catch {
    // Non-fatal on initial load
  }
}

/* ---------------- Crop Recommendation ---------------- */

async function handleCropSubmit(event) {
  event.preventDefault();
  const payload = {
    nitrogen: Number(document.getElementById("cropN").value),
    phosphorus: Number(document.getElementById("cropP").value),
    potassium: Number(document.getElementById("cropK").value),
    ph: Number(document.getElementById("cropPh").value),
    temperature: Number(document.getElementById("cropTemp").value),
    humidity: Number(document.getElementById("cropHumidity").value),
    rainfall: Number(document.getElementById("cropRainfall").value),
    location: document.getElementById("cropLocation").value.trim(),
    language: state.lang,
  };

  try {
    const res = await apiFetch("/api/crops/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const box = document.getElementById("cropResultBox");
    box.className = "";
    const altHtml = res.top_alternatives
      .map(
        (c) =>
          `<span class="alt-pill">${escapeHtml(state.lang === "kn" ? c.crop_kn : c.crop)} (${c.confidence}%)</span>`
      )
      .join("");

    const displayCrop = state.lang === "kn" ? `${res.recommended_crop_kn} (${res.recommended_crop})` : res.recommended_crop;
    box.innerHTML = `
      <div class="result-highlight">
        <span class="pill-badge">${escapeHtml(res.model_used)}</span>
        <div class="result-crop-name">🌾 ${escapeHtml(displayCrop)}</div>
        <div><strong>Confidence:</strong> ${res.confidence}%</div>
      </div>
      <div><strong>Top Matches:</strong></div>
      <div class="alt-list">${altHtml}</div>
      <p><strong>Soil Advisory:</strong> ${escapeHtml(res.soil_advisory)}</p>
      <p class="muted">${escapeHtml(res.location_note)}</p>
    `;

    state.lastCropSpeech = `${displayCrop}. ${res.soil_advisory}`;
    document.getElementById("speakCropBtn").classList.remove("hidden");
    showAlert("Crop recommendation generated!", "success");
    loadCropHistory();
    loadDashboardSummary();
  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function loadCropHistory() {
  const wrap = document.getElementById("cropHistoryWrap");
  const list = document.getElementById("cropHistoryList");
  if (!state.user) {
    wrap.classList.add("hidden");
    return;
  }
  try {
    const data = await apiFetch("/api/crops/history");
    if (!data.history.length) {
      wrap.classList.add("hidden");
      return;
    }
    wrap.classList.remove("hidden");
    list.innerHTML = data.history
      .map(
        (h) => `
        <div class="history-item">
          <div><strong>${escapeHtml(h.recommended_crop)}</strong> (${h.confidence}%) • ${escapeHtml(h.location)}</div>
          <span class="muted">N:${h.nitrogen} P:${h.phosphorus} K:${h.potassium}</span>
        </div>`
      )
      .join("");
  } catch {
    wrap.classList.add("hidden");
  }
}

/* ---------------- Disease Detection ---------------- */

function setupLeafPreview() {
  const input = document.getElementById("diseaseFile");
  const img = document.getElementById("leafPreviewImg");
  const prompt = document.getElementById("uploadPromptText");

  input.addEventListener("change", () => {
    const file = input.files && input.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      img.src = e.target.result;
      prompt.textContent = `${file.name} (${Math.round(file.size / 1024)} KB)`;
    };
    reader.readAsDataURL(file);
  });
}

async function handleDiseaseSubmit(event) {
  event.preventDefault();
  const fileInput = document.getElementById("diseaseFile");
  if (!fileInput.files || !fileInput.files[0]) {
    showAlert("Please select a leaf image first.", "warning");
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  formData.append("crop_name", document.getElementById("diseaseCropName").value.trim());
  formData.append("language", state.lang);

  try {
    const res = await apiFetch("/api/disease/analyze", {
      method: "POST",
      body: formData,
    });

    const box = document.getElementById("diseaseResultBox");
    box.className = "";

    const tipsHtml = res.prevention_suggestions
      .map((tip) => `<li>${escapeHtml(tip)}</li>`)
      .join("");

    const statusHtml = res.model_available
      ? `<div class="result-highlight">
           <span class="pill-badge">Trained Model Active</span>
           <div class="result-crop-name">${escapeHtml(res.predicted_disease)}</div>
           ${res.confidence !== null ? `<div><strong>Confidence:</strong> ${res.confidence}%</div>` : ""}
         </div>`
      : `<div class="result-highlight" style="background:#fef3c7;border-color:#fde68a;">
           <span class="pill-badge warning">No Trained Disease Model Installed</span>
           <p style="margin:8px 0 0;">${escapeHtml(res.status_message)}</p>
         </div>`;

    box.innerHTML = `
      <img src="${escapeHtml(res.image_url)}" alt="Uploaded leaf" class="leaf-preview" style="margin-bottom:12px;" />
      <p class="muted">Image: ${res.image_info.width}×${res.image_info.height} (${escapeHtml(res.image_info.format)})${res.crop_name ? " • Crop: " + escapeHtml(res.crop_name) : ""}</p>
      ${statusHtml}
      <strong>Preventive Leaf-Care Suggestions:</strong>
      <ul class="tips-list">${tipsHtml}</ul>
    `;

    state.lastDiseaseSpeech = `${res.predicted_disease || res.status_message}. ${res.prevention_suggestions.join(" ")}`;
    document.getElementById("speakDiseaseBtn").classList.remove("hidden");
    showAlert("Leaf image uploaded and inspected.", "success");
    loadDiseaseHistory();
    loadDashboardSummary();
  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function loadDiseaseHistory() {
  const wrap = document.getElementById("diseaseHistoryWrap");
  const list = document.getElementById("diseaseHistoryList");
  if (!state.user) {
    wrap.classList.add("hidden");
    return;
  }
  try {
    const data = await apiFetch("/api/disease/history");
    if (!data.history.length) {
      wrap.classList.add("hidden");
      return;
    }
    wrap.classList.remove("hidden");
    list.innerHTML = data.history
      .map(
        (d) => `
        <div class="history-item">
          <div>
            <strong>${escapeHtml(d.crop_name || "Leaf Upload")}</strong> —
            ${d.model_available ? escapeHtml(d.predicted_disease) : "Model not connected"}
          </div>
          <a href="${escapeHtml(d.image_url)}" target="_blank" rel="noopener">View</a>
        </div>`
      )
      .join("");
  } catch {
    wrap.classList.add("hidden");
  }
}

/* ---------------- AI Chatbot ---------------- */

function appendChatBubble(sender, text, topic = "") {
  const win = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = `chat-bubble ${sender}`;

  const body = document.createElement("div");
  body.textContent = text;
  div.appendChild(body);

  if (sender === "bot") {
    const meta = document.createElement("div");
    meta.className = "chat-meta";
    const topicSpan = document.createElement("span");
    topicSpan.textContent = topic;
    const speakBtn = document.createElement("button");
    speakBtn.type = "button";
    speakBtn.className = "btn btn-outline btn-sm";
    speakBtn.textContent = `🔊 ${t("speakBtn")}`;
    speakBtn.addEventListener("click", () => speakText(text));
    meta.append(topicSpan, speakBtn);
    div.appendChild(meta);
  }

  win.appendChild(div);
  win.scrollTop = win.scrollHeight;
}

async function sendChatMessage(message) {
  if (!message.trim()) return;
  appendChatBubble("user", message);
  document.getElementById("chatInput").value = "";

  try {
    const res = await apiFetch("/api/chatbot/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, language: state.lang }),
    });
    appendChatBubble("bot", res.reply, res.topic);
    loadDashboardSummary();
  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function loadChatHistory() {
  const win = document.getElementById("chatMessages");
  if (!win.children.length) {
    appendChatBubble(
      "bot",
      state.lang === "kn"
        ? "ನಮಸ್ಕಾರ! ಕೃಷಿ ಸಲಹೆಗಳಿಗಾಗಿ ಕೆಳಗೆ ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಮೈಕ್ ಬಟನ್ ಒತ್ತಿ."
        : "Namaste! Ask me any farming question below or tap a topic chip above.",
      "KisanMitra"
    );
  }
  if (!state.user) return;
  try {
    const data = await apiFetch("/api/chatbot/history");
    if (data.history.length) {
      win.innerHTML = "";
      data.history.forEach((m) => {
        appendChatBubble("user", m.user_message);
        appendChatBubble("bot", m.bot_reply, m.topic);
      });
    }
  } catch {
    // Ignore
  }
}

function setupVoiceRecognition() {
  const micBtn = document.getElementById("micBtn");
  const label = document.getElementById("micBtnLabel");
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) return;

  let recognition = null;
  let active = false;

  micBtn.addEventListener("click", () => {
    if (active && recognition) {
      recognition.stop();
      return;
    }
    recognition = new SpeechRec();
    recognition.lang = state.lang === "kn" ? "kn-IN" : "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      active = true;
      micBtn.classList.add("listening");
      label.textContent = t("listeningBtn");
    };
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      document.getElementById("chatInput").value = transcript;
      sendChatMessage(transcript);
    };
    recognition.onerror = (event) => {
      showAlert(`Voice input error: ${event.error}`, "warning");
    };
    recognition.onend = () => {
      active = false;
      micBtn.classList.remove("listening");
      label.textContent = t("voiceBtn");
    };
    recognition.start();
  });
}

/* ---------------- Market Prices ---------------- */

async function loadMarketPrices() {
  const crop = document.getElementById("marketCropSelect").value;
  const loc = document.getElementById("marketLocationSelect").value;
  const params = new URLSearchParams();
  if (crop) params.set("crop", crop);
  if (loc) params.set("location", loc);

  try {
    const data = await apiFetch(`/api/market/prices?${params.toString()}`);
    const badge = document.getElementById("marketSourceBadge");
    const notice = document.getElementById("marketSourceNotice");

    if (data.is_live) {
      badge.className = "pill-badge";
      badge.textContent = t("liveBadge");
    } else {
      badge.className = "pill-badge warning";
      badge.textContent = t("sampleBadge");
    }
    notice.textContent = state.lang === "kn" ? data.notice_kn || data.notice : data.notice;

    const cropSel = document.getElementById("marketCropSelect");
    const locSel = document.getElementById("marketLocationSelect");
    if (cropSel.options.length <= 1 && data.available_crops.length) {
      data.available_crops.forEach((c) => {
        const opt = document.createElement("option");
        opt.value = c;
        opt.textContent = c;
        cropSel.appendChild(opt);
      });
    }
    if (locSel.options.length <= 1 && data.available_locations.length) {
      data.available_locations.forEach((l) => {
        const opt = document.createElement("option");
        opt.value = l;
        opt.textContent = l;
        locSel.appendChild(opt);
      });
    }

    const tbody = document.getElementById("marketTableBody");
    if (!data.prices.length) {
      tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;">No matching market records found.</td></tr>`;
      return;
    }

    tbody.innerHTML = data.prices
      .map(
        (p) => `
        <tr>
          <td><strong>${escapeHtml(p.crop)}</strong></td>
          <td>${escapeHtml(p.variety)}</td>
          <td>${escapeHtml(p.location)}${p.state ? ", " + escapeHtml(p.state) : ""}</td>
          <td>₹${p.min_price}</td>
          <td><strong>₹${p.modal_price}</strong></td>
          <td>₹${p.max_price}</td>
          <td>${escapeHtml(p.unit)}</td>
          <td>${escapeHtml(p.updated_date)}</td>
        </tr>`
      )
      .join("");
  } catch (err) {
    showAlert(err.message, "error");
  }
}

/* ---------------- Government Schemes ---------------- */

async function loadSchemes() {
  const search = document.getElementById("schemeSearchInput").value.trim();
  const category = document.getElementById("schemeCategorySelect").value;
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (category) params.set("category", category);

  try {
    const data = await apiFetch(`/api/schemes?${params.toString()}`);
    const catSel = document.getElementById("schemeCategorySelect");
    if (catSel.options.length <= 1 && data.categories.length) {
      data.categories.forEach((c) => {
        const opt = document.createElement("option");
        opt.value = c;
        opt.textContent = c;
        catSel.appendChild(opt);
      });
    }

    const grid = document.getElementById("schemesGrid");
    if (!data.schemes.length) {
      grid.innerHTML = `<div class="card">No schemes matched your filter.</div>`;
      return;
    }

    grid.innerHTML = data.schemes
      .map((s) => {
        const isKn = state.lang === "kn";
        const name = isKn ? s.name_kn : s.name_en;
        const desc = isKn ? s.description_kn : s.description_en;
        const elig = isKn ? s.eligibility_kn : s.eligibility_en;
        const ben = isKn ? s.benefits_kn : s.benefits_en;
        const speakContent = `${name}. ${desc}. ${ben}`;

        return `
          <article class="scheme-card">
            <div><span class="pill-badge">${escapeHtml(s.category)}</span></div>
            <h4>${escapeHtml(name)}</h4>
            <div class="scheme-detail">${escapeHtml(desc)}</div>
            <div class="scheme-detail"><strong>${isKn ? "ಅರ್ಹತೆ:" : "Eligibility:"}</strong> ${escapeHtml(elig)}</div>
            <div class="scheme-detail"><strong>${isKn ? "ಪ್ರಯೋಜನಗಳು:" : "Benefits:"}</strong> ${escapeHtml(ben)}</div>
            <div class="scheme-actions">
              <button type="button" class="btn btn-outline btn-sm scheme-speak-btn" data-speak="${escapeHtml(speakContent)}">
                🔊 ${escapeHtml(t("speakBtn"))}
              </button>
              <a href="${escapeHtml(s.official_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">
                ${isKn ? "ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್ ↗" : "Official Website ↗"}
              </a>
            </div>
          </article>`;
      })
      .join("");

    grid.querySelectorAll(".scheme-speak-btn").forEach((btn) => {
      btn.addEventListener("click", () => speakText(btn.dataset.speak));
    });
  } catch (err) {
    showAlert(err.message, "error");
  }
}

/* ---------------- Weather ---------------- */

async function checkWeather(event) {
  if (event) event.preventDefault();
  const city = document.getElementById("weatherCityInput").value.trim() || "Bengaluru";
  const box = document.getElementById("weatherResultBox");

  try {
    const data = await apiFetch(
      `/api/weather?city=${encodeURIComponent(city)}&language=${state.lang}`
    );

    if (!data.live_available || !data.weather) {
      box.innerHTML = `
        <div class="alert warning" style="margin:0;">
          <strong>${state.lang === "kn" ? "ನೇರ ಹವಾಮಾನ ಲಭ್ಯವಿಲ್ಲ" : "Live Weather Unavailable"}</strong>
          <p style="margin:6px 0 0;">${escapeHtml(data.message)}</p>
        </div>`;
      return;
    }

    const w = data.weather;
    box.innerHTML = `
      <div class="result-highlight">
        <span class="pill-badge">${escapeHtml(data.city)} ${data.country ? "(" + escapeHtml(data.country) + ")" : ""}</span>
        <div class="result-crop-name">${w.temperature_c}°C — ${escapeHtml(w.description || w.condition)}</div>
        <p style="margin:6px 0 0;"><strong>Advisory:</strong> ${escapeHtml(data.advisory || "")}</p>
      </div>
      <div class="weather-cards">
        <div class="weather-metric"><span class="muted">Temperature</span><strong>${w.temperature_c}°C</strong></div>
        <div class="weather-metric"><span class="muted">Feels Like</span><strong>${w.feels_like_c}°C</strong></div>
        <div class="weather-metric"><span class="muted">Humidity</span><strong>${w.humidity}%</strong></div>
        <div class="weather-metric"><span class="muted">Wind Speed</span><strong>${w.wind_kmh} km/h</strong></div>
      </div>`;
  } catch (err) {
    showAlert(err.message, "error");
  }
}

/* ---------------- Event Listeners & Init ---------------- */

document.addEventListener("DOMContentLoaded", () => {
  applyTranslations();
  setupLeafPreview();
  setupVoiceRecognition();
  restoreSession().then(() => loadDashboardSummary());

  // Sidebar navigation
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.section));
  });
  document.querySelectorAll("[data-go-section]").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.goSection));
  });

  // Mobile sidebar drawer
  document.getElementById("openSidebarBtn").addEventListener("click", openMobileSidebar);
  document.getElementById("closeSidebarBtn").addEventListener("click", closeMobileSidebar);
  document.getElementById("sidebarOverlay").addEventListener("click", closeMobileSidebar);

  // Language switch
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => setLanguage(btn.dataset.lang));
  });

  // Top auth shortcut
  document.getElementById("topAuthBtn").addEventListener("click", () => navigateTo("profile"));

  // Crop Recommendation
  document.getElementById("fillSampleCropBtn").addEventListener("click", () => {
    document.getElementById("cropN").value = 82;
    document.getElementById("cropP").value = 46;
    document.getElementById("cropK").value = 40;
    document.getElementById("cropPh").value = 6.4;
    document.getElementById("cropTemp").value = 25.5;
    document.getElementById("cropHumidity").value = 82;
    document.getElementById("cropRainfall").value = 220;
    document.getElementById("cropLocation").value = "Mandya";
  });
  document.getElementById("cropForm").addEventListener("submit", handleCropSubmit);
  document.getElementById("speakCropBtn").addEventListener("click", () => speakText(state.lastCropSpeech));

  // Disease Detection
  document.getElementById("diseaseForm").addEventListener("submit", handleDiseaseSubmit);
  document.getElementById("speakDiseaseBtn").addEventListener("click", () => speakText(state.lastDiseaseSpeech));

  // Chatbot
  document.getElementById("chatForm").addEventListener("submit", (e) => {
    e.preventDefault();
    sendChatMessage(document.getElementById("chatInput").value);
  });
  document.querySelectorAll("#chatTopics .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const prompt = state.lang === "kn" ? chip.dataset.chatPromptKn : chip.dataset.chatPromptEn;
      sendChatMessage(prompt);
    });
  });

  // Market Prices
  document.getElementById("marketFilterForm").addEventListener("submit", (e) => {
    e.preventDefault();
    loadMarketPrices();
  });
  document.getElementById("resetMarketBtn").addEventListener("click", () => {
    document.getElementById("marketCropSelect").value = "";
    document.getElementById("marketLocationSelect").value = "";
    loadMarketPrices();
  });

  // Schemes
  document.getElementById("schemesFilterForm").addEventListener("submit", (e) => {
    e.preventDefault();
    loadSchemes();
  });

  // Weather
  document.getElementById("weatherForm").addEventListener("submit", checkWeather);

  // Auth Tabs & Forms
  const showLoginTab = document.getElementById("showLoginTab");
  const showRegisterTab = document.getElementById("showRegisterTab");
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");

  showLoginTab.addEventListener("click", () => {
    showLoginTab.classList.add("active");
    showRegisterTab.classList.remove("active");
    loginForm.classList.remove("hidden");
    registerForm.classList.add("hidden");
  });

  showRegisterTab.addEventListener("click", () => {
    showRegisterTab.classList.add("active");
    showLoginTab.classList.remove("active");
    registerForm.classList.remove("hidden");
    loginForm.classList.add("hidden");
  });

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          phone: document.getElementById("loginPhone").value.trim(),
          password: document.getElementById("loginPassword").value,
        }),
      });
      state.token = res.access_token;
      state.user = res.user;
      localStorage.setItem("km_token", state.token);
      setLanguage(res.user.preferred_language || state.lang);
      updateAuthUI();
      showAlert(`Welcome back, ${res.user.full_name}!`, "success");
      loadDashboardSummary();
    } catch (err) {
      showAlert(err.message, "error");
    }
  });

  registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: document.getElementById("regName").value.trim(),
          phone: document.getElementById("regPhone").value.trim(),
          email: document.getElementById("regEmail").value.trim(),
          password: document.getElementById("regPassword").value,
          location: document.getElementById("regLocation").value.trim(),
          preferred_language: document.getElementById("regLang").value,
          farm_size_acres: Number(document.getElementById("regFarmSize").value || 0),
          primary_crops: document.getElementById("regCrops").value.trim(),
        }),
      });
      state.token = res.access_token;
      state.user = res.user;
      localStorage.setItem("km_token", state.token);
      setLanguage(res.user.preferred_language || state.lang);
      updateAuthUI();
      showAlert(`Account created for ${res.user.full_name}!`, "success");
      loadDashboardSummary();
    } catch (err) {
      showAlert(err.message, "error");
    }
  });

  document.getElementById("profileUpdateForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const updated = await apiFetch("/api/auth/me", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: document.getElementById("profName").value.trim(),
          email: document.getElementById("profEmail").value.trim(),
          location: document.getElementById("profLocation").value.trim(),
          preferred_language: document.getElementById("profLang").value,
          farm_size_acres: Number(document.getElementById("profFarmSize").value || 0),
          primary_crops: document.getElementById("profCrops").value.trim(),
        }),
      });
      state.user = updated;
      setLanguage(updated.preferred_language);
      updateAuthUI();
      showAlert("Profile updated successfully!", "success");
    } catch (err) {
      showAlert(err.message, "error");
    }
  });

  document.getElementById("logoutBtn").addEventListener("click", async () => {
    try {
      await apiFetch("/api/auth/logout", { method: "POST" });
    } catch {
      // Clear local session regardless
    }
    state.token = "";
    state.user = null;
    localStorage.removeItem("km_token");
    updateAuthUI();
    showAlert("Logged out successfully.", "success");
    loadDashboardSummary();
  });
});
