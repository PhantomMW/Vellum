from gemini_client import generate_ai_response
from grounding import format_forbidden_block, verify_and_repair_output
from utils import MAX_RESUME_CHARS, MAX_JD_CHARS


def rewrite_resume(
    resume_text,
    job_title,
    job_description,
    focus="ATS & Impact Metrics",
    priority_fixes=None,
    missing_skills=None,
):
    fixes_block = ""
    if priority_fixes:
        bullet_lines = "\n".join(f"- {fix}" for fix in priority_fixes if str(fix).strip())
        if bullet_lines:
            fixes_block = f"""
Priority Fixes Selected by the Candidate (Address honestly without fabricating experience):
{bullet_lines}
"""

    forbidden_block = format_forbidden_block(
        resume_text=resume_text,
        missing_skills=missing_skills,
        job_description=job_description,
    )

    prompt = f"""
You are an expert Executive ATS Resume Writer.

Rewrite the following resume professionally.

Optimization Focus: {focus}

Target Job:
{job_title}

Job Description:
{(job_description or '')[:MAX_JD_CHARS]}
{fixes_block}{forbidden_block}
Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}

Requirements:
- Start with the candidate's Name as `# Full Name` followed by their contact line
- Use clean standard section headings (`## Summary`, `## Experience`, `## Projects`, `## Education`, `## Skills`)
- Focus: {focus}
- Transform passive responsibilities into sharp, action-verb bullet points (`- ...`) with measurable impact
- STRICT ZERO-FABRICATION RULE: Keep 100% of facts truthful — NEVER invent employers, degrees, dates, metrics, tools, frameworks, or workflows from the DO-NOT-CLAIM BLOCKLIST that do NOT explicitly appear in the Resume above.
- If a Priority Fix references a missing skill not proven in the Resume, DO NOT insert it as claimed past experience. Only use an explicit bracketed placeholder like `[ADD IF APPLICABLE: ...]` or `[X%]` where the candidate must verify their own real data.
- Clean, modern, scannable executive readability
"""
    draft = generate_ai_response(prompt)
    if draft.startswith("⚠️"):
        return draft

    def _repair(current_draft, flagged_terms):
        flagged_str = ", ".join(flagged_terms)
        repair_prompt = f"""
You are a strict ATS resume fact-checker.

The rewritten resume below inserted UNVERIFIED tools/skills that do NOT exist in the candidate's original Resume:
UNVERIFIED TERMS TO REMOVE: {flagged_str}

Original Candidate Resume (ONLY source of truth):
{(resume_text or '')[:MAX_RESUME_CHARS]}

Current Rewritten Resume:
{current_draft}

Instructions:
- Remove EVERY unverified claim or mention of ({flagged_str}) from the rewritten resume (or wrap optional candidate-only reminders strictly inside `[ADD IF APPLICABLE: ...]` brackets if essential).
- Keep all verified employers, roles, tools, and metrics from the original resume intact with clean `#` / `##` / `- ` markdown formatting.
- Return ONLY the corrected rewritten resume.
"""
        return generate_ai_response(repair_prompt)

    verified_draft, _ = verify_and_repair_output(
        generated_text=draft,
        resume_text=resume_text,
        repair_fn=_repair,
        missing_skills=missing_skills,
        job_description=job_description,
        ignore_bracketed=True,
        max_repairs=2,
    )
    return verified_draft
