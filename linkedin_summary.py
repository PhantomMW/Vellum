from gemini_client import generate_ai_response
from utils import MAX_RESUME_CHARS


def generate_linkedin_summary(
    resume_text,
    job_title,
    tone="Executive & Approachable"
):
    prompt = f"""
You are an executive personal branding strategist.

Write an outstanding LinkedIn About section.

Voice / Tone: {tone}

Target Job:
{job_title}

Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}

Requirements:
- Tone: {tone}
- First person, authentic human voice (no buzzword clichés like "results-driven rockstar")
- Output clean plain prose with short paragraphs (no markdown asterisks or hash headings)
- Around 180-220 words optimized for mobile readability
- Highlight core technical strengths and verified achievements
- Close with clear direction and openness to relevant opportunities
"""
    return generate_ai_response(prompt)
