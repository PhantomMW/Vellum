import re
from gemini_client import generate_ai_response
from grounding import format_forbidden_block, verify_and_repair_output
from utils import MAX_RESUME_CHARS, MAX_JD_CHARS


def _clean_plain_prose(text):
    if not text or text.startswith("⚠️"):
        return text
    cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    return cleaned.strip()


def generate_cover_letter(
    resume_text,
    job_title,
    job_description,
    tone="Executive & Polished",
    missing_skills=None,
):
    forbidden_block = format_forbidden_block(
        resume_text=resume_text,
        missing_skills=missing_skills,
        job_description=job_description,
    )

    prompt = f"""
You are an expert Hiring Director and Executive Communications Writer.

Write a tailored, compelling Cover Letter grounded 100% in the candidate's verified resume.

Writing Style / Tone: {tone}

Job Title:
{job_title}

Job Description:
{(job_description or '')[:MAX_JD_CHARS]}

Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}
{forbidden_block}
Requirements:
- Tone: {tone}
- Strictly concise (one page maximum, 3-4 tight paragraphs)
- Output clean plain prose ready to send — do NOT use markdown asterisks (**bold**), hash headings (#), or code fences
- Sharp opening hook (avoid generic "I am writing to apply..." clichés)
- STRICT ZERO-FABRICATION RULE: ONLY mention skills, tools, frameworks, workflows, metrics, or projects that EXPLICITLY appear in the Resume text above.
- NEVER mention, imply, or claim ANY tool or workflow from the DO-NOT-CLAIM BLOCKLIST or Job Description that is absent from the Resume (do NOT mention them even in passing).
- Connect the candidate's verified resume accomplishments directly to the role's goals
- Confident closing call to action
"""
    draft = _clean_plain_prose(generate_ai_response(prompt))
    if draft.startswith("⚠️"):
        return draft

    def _repair(current_draft, flagged_terms):
        flagged_str = ", ".join(flagged_terms)
        repair_prompt = f"""
You are a strict fact-checking editor.

The Cover Letter draft below contains UNVERIFIED terms that do NOT appear in the candidate's Resume:
UNVERIFIED TERMS TO REMOVE COMPLETELY: {flagged_str}

Candidate's Verified Resume (ONLY source of truth):
{(resume_text or '')[:MAX_RESUME_CHARS]}

Current Cover Letter Draft:
{current_draft}

Instructions:
- Rewrite the Cover Letter so that EVERY mention, reference, or claim involving ({flagged_str}) is COMPLETELY REMOVED.
- Do NOT mention those terms even as things to learn or adapt to — focus strictly on the candidate's verified tools, projects, and measurable achievements from the Resume.
- Preserve the {tone} tone, clean plain prose (no markdown asterisks `**` or `#` headings), and 3-4 concise paragraphs.
- Return ONLY the corrected Cover Letter text.
"""
        return _clean_plain_prose(generate_ai_response(repair_prompt))

    verified_draft, _ = verify_and_repair_output(
        generated_text=draft,
        resume_text=resume_text,
        repair_fn=_repair,
        missing_skills=missing_skills,
        job_description=job_description,
        ignore_bracketed=False,
        max_repairs=2,
    )
    return verified_draft
