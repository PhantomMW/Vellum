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
- Reference specific verified skills and quantified projects from the resume
- Connect directly to the target role's priorities
- Confident closing call to action
"""
    return generate_ai_response(prompt)
