import os
from dotenv import load_dotenv
import streamlit as st

# ==========================================
# Load Environment Variables
# ==========================================

load_dotenv()

# ==========================================
# Gemini Model & Application Settings
# ==========================================

MODEL_NAME = "gemini-2.5-flash"

APP_TITLE = "ResumeAI Pro"

APP_VERSION = "2.2"


# ==========================================
# Dynamic Safe API Key Loader
# ==========================================

def get_api_key():
    """
    Retrieve the Gemini API key safely in priority order:
    1. User-provided custom key in session state (optional override)
    2. Streamlit secrets (st.secrets["GEMINI_API_KEY"])
    3. Environment variable / .env file (GEMINI_API_KEY)
    """
    # 1. Optional custom key entered in UI
    try:
        custom_key = st.session_state.get("custom_gemini_api_key", "")
        if custom_key and str(custom_key).strip():
            return str(custom_key).strip()
    except Exception:
        pass

    # 2. Streamlit secrets (safe check without crashing if secrets.toml is absent)
    try:
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            secret_key = str(st.secrets["GEMINI_API_KEY"]).strip()
            if secret_key:
                return secret_key
    except Exception:
        pass

    # 3. Environment variable / .env
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    return env_key


# Backward-compatible module constant
GEMINI_API_KEY = get_api_key()
