from gemini_client import generate_ai_response
from utils import MAX_RESUME_CHARS, MAX_JD_CHARS, safe_int


def _format_audit_context(audit_result):
    if not isinstance(audit_result, dict):
        return ""
    missing = ", ".join((audit_result.get("missing_skills") or [])[:10]) or "None"
    weaknesses = "; ".join((audit_result.get("weaknesses") or [])[:5]) or "None"
    improvements = "; ".join((audit_result.get("improvements") or [])[:5]) or "None"
    return (
        f"\nActive Vellum Audit Telemetry (stay 100% consistent with these findings):\n"
        f"- ATS Score: {safe_int(audit_result.get('ats_score'))}% | "
        f"Resume Quality: {safe_int(audit_result.get('resume_score'))}% | "
        f"Job Match: {safe_int(audit_result.get('job_match'))}%\n"
        f"- Hiring Verdict: {audit_result.get('hiring_decision') or 'N/A'}\n"
        f"- Missing Skills: {missing}\n"
        f"- Key Weaknesses: {weaknesses}\n"
        f"- Priority Improvements: {improvements}\n"
    )


def ask_resume_ai(
    resume_text,
    job_title,
    job_description,
    question,
    chat_history=None,
    audit_result=None,
):
    history_block = ""
    if chat_history:
        recent = chat_history[-6:]
        formatted = []
        for msg in recent:
            role = "Candidate" if msg.get("role") == "user" else "Advisor"
            content = str(msg.get("content") or "").strip()
            if content:
                formatted.append(f"{role}: {content}")
        if formatted:
            history_block = "\nPrevious Conversation:\n" + "\n".join(formatted) + "\n"

    audit_block = _format_audit_context(audit_result)

    prompt = f"""
You are an Executive Career Advisor and Senior Technical Recruiter inside Vellum.

Answer the candidate's question grounded strictly in their resume, target role, and active audit telemetry.
Be direct, practical, specific, and concise — avoid generic filler.

CRITICAL TRUTHFULNESS & ZERO-FABRICATION RULES:
1. NEVER invent, assume, or insert tools, frameworks, CI/CD pipelines, testing suites, metrics, or experiences into a resume bullet or claim unless they EXPLICITLY appear in the candidate's Resume below.
2. Remember that "Missing Skills" in the audit telemetry are GAPS the candidate has NOT proven on their resume. NEVER fold Missing Skills into a rewritten resume bullet as claimed past experience.
3. Whenever you suggest rewriting a resume bullet or strengthening experience:
   - First provide a **"Verified Rewrite (Resume-Only)"** using strictly the facts and technologies already present in the resume (use bracketed placeholders like `[X%]` or `[metric]` if a number is missing).
   - If you also recommend addressing missing skills from the job description, place them in a separate clearly labeled section **"Optional / Unverified Suggestions (Confirm Only If You Actually Used These)"** and explicitly ask the candidate to verify before adding them.

Target Job:
{job_title}

Job Description:
{(job_description or '')[:MAX_JD_CHARS]}

Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}
{audit_block}
{history_block}
Candidate's Question:
{question}

Provide a clear, truthful, actionable response (use bullet points where helpful).
"""
    return generate_ai_response(prompt)
