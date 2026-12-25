from gemini_client import generate_ai_response


def ask_resume_ai(
    resume_text,
    job_title,
    job_description,
    question,
    chat_history=None
):
    history_block = ""
    if chat_history:
        # Include the most recent 6 turns for crisp conversational continuity
        recent = chat_history[-6:]
        formatted = []
        for msg in recent:
            role = "Candidate" if msg.get("role") == "user" else "Advisor"
            content = str(msg.get("content") or "").strip()
            if content:
                formatted.append(f"{role}: {content}")
        if formatted:
            history_block = "\nPrevious Conversation:\n" + "\n".join(formatted) + "\n"

    prompt = f"""
You are an Executive Career Advisor and Senior Technical Recruiter inside Vellum.

Answer the candidate's question grounded strictly in their resume and target role.
Be direct, practical, specific, and concise — avoid generic filler.

Target Job:
{job_title}

Job Description:
{job_description}

Resume:
{resume_text}
{history_block}
Candidate's Question:
{question}

Provide a clear, actionable response (use bullet points where helpful).
"""
    return generate_ai_response(prompt)
