from datetime import datetime
import copy
import streamlit as st

from src.core.utils import safe_int, MAX_RESUME_CHARS, MAX_JD_CHARS

MAX_HISTORY_ENTRIES = 10


def _get_store():
    """
    Session-isolated history store (prevents cross-user privacy leaks and file corruption
    on multi-user deployments like Streamlit Community Cloud).
    """
    if "session_history" not in st.session_state:
        st.session_state.session_history = []
    return st.session_state.session_history


def load_history():
    """
    Return the current session's saved audit history safely.
    """
    try:
        store = _get_store()
        return store if isinstance(store, list) else []
    except Exception:
        return []


def save_analysis(job_title, result, resume_text="", job_description=""):
    """
    Save a bounded audit snapshot in private session memory (capped to MAX_HISTORY_ENTRIES).
    """
    if not result or result.get("_error"):
        return

    store = _get_store()
    store.append({
        "job": str(job_title or "Untitled Role").strip()[:120],
        "ats": safe_int(result.get("ats_score", 0)),
        "resume": safe_int(result.get("resume_score", 0)),
        "job_match": safe_int(result.get("job_match", 0)),
        "decision": str(result.get("hiring_decision") or "N/A").strip(),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "snapshot": copy.deepcopy(result),
        "resume_text": str(resume_text or "")[:MAX_RESUME_CHARS],
        "job_description": str(job_description or "")[:MAX_JD_CHARS],
    })

    if len(store) > MAX_HISTORY_ENTRIES:
        del store[:-MAX_HISTORY_ENTRIES]


def clear_history():
    """
    Clear all saved audits for the current session.
    """
    st.session_state.session_history = []
