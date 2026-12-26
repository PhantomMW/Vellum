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
- "model_answer": a crisp, realistic 4-6 sentence improved answer grounded STRICTLY in the candidate's actual resume and practice answer — never invent tools, frameworks, employers, or metrics not present in their resume (use `[your specific metric/example]` if a detail is missing).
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

Write 3 conditional, ATS-ready resume bullet TEMPLATES showing how the candidate can honestly connect their verified background to "{skill}" — ONLY if they actually have hands-on experience with "{skill}" or after completing a self-directed project with it.

STRICT ZERO-FABRICATION RULES:
- Start with a one-line reminder: "Conditional templates — confirm and customize ONLY if you have hands-on experience with {skill}:"
- NEVER claim the candidate already used "{skill}" at a past employer unless it is explicitly mentioned in the Resume above.
- Clearly mark unverified specifics with bracketed placeholders like `[VERIFY: your actual {skill} project/metric]` or `[X%]` so nothing unverified slips into a real resume.
- Return the one-line reminder followed by the 3 bullet points (each starting with "- ").
"""
    return generate_ai_response(prompt)
