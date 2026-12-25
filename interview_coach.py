from gemini_client import generate_ai_response
from utils import extract_json_object, safe_int


def evaluate_interview_answer(question, user_answer, job_title, resume_text):
    prompt = f"""
You are a Senior Hiring Manager conducting a mock interview for the role: {job_title}.

Candidate Resume Context:
{(resume_text or '')[:12000]}

Interview Question:
{question}

Candidate's Practice Answer:
{user_answer}

Evaluate the candidate's answer objectively using the STAR method and technical depth.
Return ONLY a valid JSON object (no markdown fences) with this exact schema:
{{
    "score": 0,
    "verdict": "",
    "what_worked": [],
    "what_to_improve": [],
    "model_answer": ""
}}

Rules:
- "score": integer from 1 to 10.
- "verdict": short 2-4 word assessment (e.g. "Strong Technical Depth", "Needs Quantified Impact").
- "what_worked": 2-3 concise strengths.
- "what_to_improve": 2-3 concise actionable improvements.
- "model_answer": a crisp, realistic 4-6 sentence improved answer grounded in the candidate's actual background.
"""

    response = generate_ai_response(prompt, json_mode=True)
    if response.startswith("⚠️"):
        return {"_error": True, "_error_message": response}

    try:
        parsed = extract_json_object(response)
        score = safe_int(parsed.get("score"), default=7, min_val=1, max_val=10)
        return {
            "score": score,
            "verdict": str(parsed.get("verdict") or "Evaluated").strip(),
            "what_worked": [str(x).strip() for x in (parsed.get("what_worked") or []) if str(x).strip()],
            "what_to_improve": [str(x).strip() for x in (parsed.get("what_to_improve") or []) if str(x).strip()],
            "model_answer": str(parsed.get("model_answer") or "").strip(),
        }
    except Exception:
        return {
            "score": 7,
            "verdict": "Feedback Ready",
            "what_worked": [],
            "what_to_improve": [],
            "model_answer": response,
        }


def generate_skill_bridge_bullets(skill, job_title, resume_text):
    prompt = f"""
You are an Executive ATS Resume Writer.

The candidate is targeting: {job_title}
Missing or underrepresented skill to integrate honestly: {skill}

Candidate's Current Resume:
{(resume_text or '')[:12000]}

Write 3 crisp, ATS-optimized resume bullet points showing how the candidate can legitimately highlight,
learn-and-apply, or connect their existing projects/experience to "{skill}" WITHOUT fabricating false employers or fake years of experience.

Return ONLY the 3 bullet points (each starting with "- "), using strong action verbs and realistic placeholders like [X%] where the candidate should insert their exact metric.
"""
    return generate_ai_response(prompt)
