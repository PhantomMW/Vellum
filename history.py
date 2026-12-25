import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "history.json")


def load_history():
    """
    Load saved analysis history safely with UTF-8 encoding.
    """
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_analysis(job_title, result):
    """
    Append an analysis snapshot to history.json safely.
    """
    if not result or result.get("_error"):
        return

    history = load_history()

    history.append({
        "job": str(job_title or "Untitled Role").strip(),
        "ats": result.get("ats_score", 0),
        "resume": result.get("resume_score", 0),
        "job_match": result.get("job_match", 0),
        "decision": result.get("hiring_decision", "N/A"),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

    # Keep the latest 50 records to prevent unbounded file growth
    history = history[-50:]

    try:
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4, ensure_ascii=False)
    except OSError:
        pass


def clear_history():
    """
    Clear all stored history records.
    """
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)
    except OSError:
        pass
