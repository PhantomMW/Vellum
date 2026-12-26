import re
from gemini_client import generate_ai_response
from grounding import format_forbidden_block, verify_and_repair_output
from utils import MAX_RESUME_CHARS


def _clean_plain_prose(text):
    if not text or text.startswith("⚠️"):
        return text
    return re.sub(r"\*\*(.+?)\*\*", r"\1", text).strip()


def generate_linkedin_summary(
    resume_text,
    job_title,
    tone="Executive & Approachable",
    job_description="",
    missing_skills=None,
):
    forbidden_block = format_forbidden_block(
        resume_text=resume_text,
        missing_skills=missing_skills,
        job_description=job_description,
    )

    prompt = f"""
You are an executive personal branding strategist.

Write an outstanding LinkedIn About section grounded 100% in the candidate's verified resume.

Voice / Tone: {tone}

Target Job:
{job_title}

Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}
{forbidden_block}
Requirements:
- Tone: {tone}
- First person, authentic human voice (no buzzword clichés like "results-driven rockstar")
- Output clean plain prose with short paragraphs (no markdown asterisks or hash headings)
- Around 180-220 words optimized for mobile readability
- STRICT ZERO-FABRICATION RULE: Highlight ONLY technical strengths, tools, and achievements explicitly verified in the Resume above — NEVER claim or mention any term from the DO-NOT-CLAIM BLOCKLIST
- Close with clear direction and openness to relevant opportunities
"""
    draft = _clean_plain_prose(generate_ai_response(prompt))
    if draft.startswith("⚠️"):
        return draft

    def _repair(current_draft, flagged_terms):
        flagged_str = ", ".join(flagged_terms)
        repair_prompt = f"""
You are a strict fact-checking editor.

Remove EVERY mention of these unverified terms that do NOT appear in the candidate's Resume: {flagged_str}

Candidate's Verified Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}

Current LinkedIn Summary:
{current_draft}

Rewrite cleanly in first-person plain prose (no markdown asterisks, 180-220 words) using ONLY verified resume experience. Return ONLY the corrected LinkedIn summary.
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
