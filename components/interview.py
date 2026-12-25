import streamlit as st
from utils import render_html, format_html_text


def render_interview(result):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">06 / Interview Prep</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Targeted Interview Questions</h3>
        </div>
        """
    )

    questions = result.get("interview_questions", [])

    if not questions:
        st.info("No interview questions were generated for this audit.")
        return

    for index, question in enumerate(questions, start=1):
        question_html = format_html_text(question)
        with st.expander(f"Question 0{index}" if index < 10 else f"Question {index}", expanded=(index == 1)):
            render_html(
                f"""
                <div style="padding: 10px 4px; font-size: 14.5px; font-weight: 400; line-height: 1.7; color: #F4F4F5;">
                    {question_html}
                </div>
                """
            )

    st.divider()
