import time

from config import get_api_key, MODEL_NAME

# Prefer the modern official `google-genai` SDK; fall back gracefully to legacy `google-generativeai`
try:
    from google import genai as modern_genai
    from google.genai import errors as modern_genai_errors
    _USE_MODERN_SDK = True
except ImportError:
    modern_genai = None
    modern_genai_errors = None
    _USE_MODERN_SDK = False

if not _USE_MODERN_SDK:
    import google.generativeai as legacy_genai
    from google.api_core.exceptions import (
        ResourceExhausted,
        ServiceUnavailable,
        DeadlineExceeded,
        InvalidArgument,
        PermissionDenied,
        Unauthenticated,
    )


_configured_key = None
_client_or_model = None


def _get_client(api_key):
    global _configured_key, _client_or_model

    if _client_or_model is None or api_key != _configured_key:
        if _USE_MODERN_SDK:
            _client_or_model = modern_genai.Client(api_key=api_key)
        else:
            legacy_genai.configure(api_key=api_key)
            _client_or_model = legacy_genai.GenerativeModel(MODEL_NAME)
        _configured_key = api_key

    return _client_or_model


def _classify_error_message(err):
    msg = str(err)
    lower = msg.lower()

    if any(k in lower for k in ("429", "resource_exhausted", "quota", "rate limit")):
        return (
            "⚠️ Gemini API quota has been exceeded.\n\n"
            "Please try again later or enter another API Key in the sidebar."
        )
    if any(k in lower for k in ("401", "403", "api_key_invalid", "invalid api key", "permission", "unauthenticated")):
        return (
            "⚠️ Invalid or unauthorized Gemini API Key.\n\n"
            "Please verify your API key in the sidebar, `.env`, or `.streamlit/secrets.toml`."
        )
    return None


def _is_transient_error(err):
    lower = str(err).lower()
    return any(k in lower for k in ("503", "504", "unavailable", "deadline", "timeout", "temporarily"))


# ==========================================
# AI Client
# ==========================================

def generate_ai_response(prompt, retries=3):
    current_key = get_api_key()

    if not current_key:
        return (
            "⚠️ Gemini API Key is missing.\n\n"
            "Add your key in the sidebar under **🔑 API Configuration**, or set `GEMINI_API_KEY` "
            "in `.env` or `.streamlit/secrets.toml`."
        )

    try:
        client = _get_client(current_key)
    except Exception as e:
        return f"⚠️ Failed to initialize Gemini client:\n\n{str(e)}"

    for attempt in range(retries):
        try:
            if _USE_MODERN_SDK:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt
                )
            else:
                response = client.generate_content(prompt)

            text = getattr(response, "text", None)
            if not text:
                return "⚠️ Gemini returned an empty response. Please try again."
            return text

        except Exception as e:
            classified = _classify_error_message(e)
            if classified:
                return classified

            if _is_transient_error(e):
                if attempt < retries - 1:
                    time.sleep(2)
                    continue
                return (
                    "⚠️ Gemini service is temporarily unavailable.\n\n"
                    "Please try again in a few moments."
                )

            return f"⚠️ Unexpected AI Error\n\n{str(e)}"

    return "⚠️ Unable to reach Gemini AI after multiple attempts."
