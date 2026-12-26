from gemini_client import generate_ai_response
from utils import MAX_RESUME_CHARS, MAX_JD_CHARS


def generate_cover_letter(
    resume_text,
    job_title,
    job_description,
    tone="Executive & Polished"
):
    prompt = f"""
You are an expert Hiring Director and Executive Communications Writer.

Write a tailored, compelling Cover Letter.

Writing Style / Tone: {tone}

Job Title:
{job_title}

Job Description:
{(job_description or '')[:MAX_JD_CHARS]}

Resume:
{(resume_text or '')[:MAX_RESUME_CHARS]}

Requirements:
- Tone: {tone}
- Strictly concise (one page maximum, 3-4 tight paragraphs)
- Output clean plain prose ready to send — do NOT use markdown asterisks (**bold**), hash headings (#), or code fences
- Sharp opening hook (avoid generic "I am writing to apply..." clichés)
- STRICT ZERO-FABRICATION RULE: ONLY claim skills, tools, frameworks, CI/CD workflows, metrics, or projects that EXPLICITLY appear in the Resume text above. NEVER claim experience with a skill or tool just because it appears in the Job Description!
- If a Job Description requirement is missing from the Resume, either omit it or frame it honestly as eagerness to ramp up quickly leveraging verified adjacent strengths from the Resume — never state the candidate already used it
- Confident closing call to action
"""
    return generate_ai_response(prompt)
