from gemini_client import generate_ai_response


def rewrite_resume(
    resume_text,
    job_title,
    job_description,
    focus="ATS & Impact Metrics"
):
    prompt = f"""
You are an expert Executive ATS Resume Writer.

Rewrite the following resume professionally.

Optimization Focus: {focus}

Target Job:
{job_title}

Job Description:
{job_description}

Resume:
{resume_text}

Requirements:
- ATS Optimized with clear standard section headings (# Summary, # Experience, # Education, # Projects, # Skills)
- Focus: {focus}
- Transform passive responsibilities into sharp, action-verb bullet points with measurable impact
- Keep 100% of facts truthful — never invent employers, degrees, or fake dates
- Clean, modern, scannable executive readability
"""
    return generate_ai_response(prompt)
