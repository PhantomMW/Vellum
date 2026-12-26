from gemini_client import generate_ai_response
from utils import MAX_RESUME_CHARS, MAX_JD_CHARS


def rewrite_resume(
    resume_text,
    job_title,
    job_description,
    focus="ATS & Impact Metrics",
    priority_fixes=None,
):
    fixes_block = ""
    if priority_fixes:
        bullet_lines = "\n".join(f"- {fix}" for fix in priority_fixes if str(fix).strip())
        if bullet_lines:
            fixes_block = f"""
Priority Fixes Selected by the Candidate (Explicitly address these honestly without fabricating experience):
{bullet_lines}
"""

    prompt = f"""
You are an expert Executive ATS Resume Writer.

Rewrite the following resume professionally.

Optimization Focus: {focus}

Target Job:
{job_title}

Job Description:
{(job_description or '')[:MAX_JD_CHARS]}
{fixes_block}
Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}

Requirements:
- Start with the candidate's Name as `# Full Name` followed by their contact line
- Use clean standard section headings (`## Summary`, `## Experience`, `## Projects`, `## Education`, `## Skills`)
- Focus: {focus}
- Transform passive responsibilities into sharp, action-verb bullet points (`- ...`) with measurable impact
- STRICT ZERO-FABRICATION RULE: Keep 100% of facts truthful — NEVER invent employers, degrees, dates, metrics, tools, frameworks, or workflows (such as CI/CD or test suites) that do NOT explicitly appear in the Resume above.
- If a Priority Fix or Job Description keyword is NOT already proven in the Resume, DO NOT insert it as claimed past experience. Instead, strengthen verified bullets truthfully and use explicit `[ADD IF APPLICABLE: ...]` or `[X%]` placeholders only where the candidate must verify and fill in their own real data.
- Clean, modern, scannable executive readability
"""
    return generate_ai_response(prompt)
