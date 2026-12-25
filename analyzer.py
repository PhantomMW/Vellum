import copy
import json
import re

from prompts import resume_analysis_prompt
from gemini_client import generate_ai_response
from utils import extract_json_object

# ==========================================
# Default Response Schema
# ==========================================

DEFAULT_RESPONSE = {
    "ats_score": 0,
    "resume_score": 0,
    "job_match": 0,
    "grammar_score": 0,
    "formatting_score": 0,
    "keyword_score": 0,

    "career_level": "Not Available",
    "industry_fit": "Not Available",

    "summary": "",

    "hard_skills": [],
    "soft_skills": [],

    "strengths": [],
    "weaknesses": [],
    "matched_skills": [],
    "missing_skills": [],
    "improvements": [],

    "experience_review": "",
    "education_review": "",
    "projects_review": "",
    "certifications_review": "",

    "overall_recommendation": "",

    "hiring_decision": "Needs Improvement",
    "hiring_reason": "",

    "interview_questions": []
}

SCORE_KEYS = (
    "ats_score",
    "resume_score",
    "job_match",
    "grammar_score",
    "formatting_score",
    "keyword_score",
)

LIST_KEYS = (
    "hard_skills",
    "soft_skills",
    "strengths",
    "weaknesses",
    "matched_skills",
    "missing_skills",
    "improvements",
    "interview_questions",
)


def _to_score(value):
    """
    Safely coerce score values (int, float, '85%', etc.) into an int clamped to [0, 100].
    """
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return max(0, min(100, int(round(value))))
    if isinstance(value, str):
        match = re.search(r"-?\d+(?:\.\d+)?", value)
        if match:
            return max(0, min(100, int(round(float(match.group())))))
    return 0


def _to_str_list(value):
    """
    Safely coerce list fields to a clean list of non-empty strings.
    """
    if isinstance(value, list):
        items = []
        for item in value:
            if item is None:
                continue
            text = str(item).strip()
            if text:
                items.append(text)
        return items
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _sanitize_result(raw):
    """
    Ensure every field in the parsed AI result matches the expected schema and types.
    """
    sanitized = copy.deepcopy(DEFAULT_RESPONSE)

    if not isinstance(raw, dict):
        return sanitized

    for key, default_val in DEFAULT_RESPONSE.items():
        if key not in raw or raw[key] is None:
            continue
        if key in SCORE_KEYS:
            sanitized[key] = _to_score(raw[key])
        elif key in LIST_KEYS:
            sanitized[key] = _to_str_list(raw[key])
        else:
            val = str(raw[key]).strip()
            if val:
                sanitized[key] = val

    return sanitized


def _error_result(message, recommendation=""):
    err = copy.deepcopy(DEFAULT_RESPONSE)
    err["_error"] = True
    err["_error_message"] = message
    err["summary"] = message
    err["overall_recommendation"] = recommendation or message
    return err


# ==========================================
# Analyze Resume
# ==========================================

def analyze_resume(resume_text, job_title, job_description):
    prompt = resume_analysis_prompt(
        resume_text,
        job_title,
        job_description
    )

    try:
        response = generate_ai_response(prompt)

        if response.startswith("⚠️"):
            return _error_result(
                response,
                "The AI service returned an error. Please check your API key or try again."
            )

        parsed = extract_json_object(response)
        return _sanitize_result(parsed)

    except (json.JSONDecodeError, ValueError):
        return _error_result(
            "⚠️ Failed to parse the AI analysis response as valid JSON. Please try running the analysis again.",
            "The AI returned a malformed response. Retry to regenerate."
        )

    except Exception as e:
        return _error_result(
            f"⚠️ Unexpected error occurred while analyzing the resume: {str(e)}",
            "Please retry or verify your input file."
        )
