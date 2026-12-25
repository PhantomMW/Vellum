from gemini_client import generate_ai_response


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
{resume_text}

Requirements:
- Tone: {tone}
- First person, authentic human voice (no buzzword clichés like "results-driven rockstar")
- Around 180-220 words with clean short paragraphs for mobile readability
- Highlight core technical strengths and verified achievements
- Close with clear direction and openness to relevant opportunities
"""
    return generate_ai_response(prompt)
