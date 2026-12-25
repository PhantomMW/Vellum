from gemini_client import generate_ai_response
from utils import extract_json_object, MAX_RESUME_CHARS


def _clean_list(value):
    if isinstance(value, list):
        return [str(x).strip() for x in value if x is not None and str(x).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def generate_career_advice(resume_text, job_title, job_description):
    prompt = f"""
You are an expert Career Coach and Senior Engineering Manager.

Analyze the resume and provide actionable career advice tailored to the target job.

Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}

Target Job:
{job_title}

Job Description:
{(job_description or '')[:10000]}

Return ONLY a valid JSON object (no markdown fences, no commentary) with this exact structure:

{{
    "career_level": "",
    "next_role": "",
    "skills_to_learn": [],
    "recommended_certifications": [],
    "learning_roadmap": [],
    "career_advice": ""
}}
"""

    response = generate_ai_response(prompt, json_mode=True)

    if response.startswith("⚠️"):
        return {
            "_error": True,
            "_error_message": response,
            "career_level": "Unavailable",
            "next_role": "Unavailable",
            "skills_to_learn": [],
            "recommended_certifications": [],
            "learning_roadmap": [],
            "career_advice": response
        }

    try:
        parsed = extract_json_object(response)
        return {
            "career_level": str(parsed.get("career_level") or "Professional").strip(),
            "next_role": str(parsed.get("next_role") or "Next Career Milestone").strip(),
            "skills_to_learn": _clean_list(parsed.get("skills_to_learn")),
            "recommended_certifications": _clean_list(parsed.get("recommended_certifications")),
            "learning_roadmap": _clean_list(parsed.get("learning_roadmap")),
            "career_advice": str(parsed.get("career_advice") or "").strip(),
        }

    except Exception:
        return {
            "career_level": "Professional",
            "next_role": "Next Career Milestone",
            "skills_to_learn": [],
            "recommended_certifications": [],
            "learning_roadmap": [],
            "career_advice": response
        }
