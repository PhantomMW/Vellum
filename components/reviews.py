import streamlit as st
from utils import render_html, format_html_text


def render_reviews(result):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">05 / Line-by-Line Critique</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Section-by-Section Audit</h3>
        </div>
        """
    )

    sections = [
        ("01 · Professional Experience", "experience_review", True),
        ("02 · Academic & Education", "education_review", False),
        ("03 · Portfolio & Projects", "projects_review", False),
        ("04 · Certifications & Credentials", "certifications_review", False),
    ]

    for title, key, default_open in sections:
        review_html = format_html_text(result.get(key) or "No feedback available for this section.")
        with st.expander(title, expanded=default_open):
            render_html(
                f"""
                <div style="padding: 8px 4px; font-size: 14px; line-height: 1.72; color: #D4D4D8;">
                    {review_html}
                </div>
                """
            )

    st.divider()
