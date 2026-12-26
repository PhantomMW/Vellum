import os
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"
APP_TITLE = "Vellum"


def has_server_api_key():
    """
    Return True only if GEMINI_API_KEY is configured via Streamlit secrets or environment/.env.
    """
    try:
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            if str(st.secrets["GEMINI_API_KEY"]).strip():
                return True
    except Exception:
        pass

    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def get_api_key():
    """
    Retrieve the active Gemini API key safely in priority order:
    1. User-provided session key (optional override)
    2. Streamlit secrets (st.secrets["GEMINI_API_KEY"])
    3. Environment variable / .env file (GEMINI_API_KEY)
    """
    try:
        custom_key = st.session_state.get("custom_gemini_api_key", "")
        if custom_key and str(custom_key).strip():
            return str(custom_key).strip()
    except Exception:
        pass

    try:
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            secret_key = str(st.secrets["GEMINI_API_KEY"]).strip()
            if secret_key:
                return secret_key
    except Exception:
        pass

    return os.getenv("GEMINI_API_KEY", "").strip()
