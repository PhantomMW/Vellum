import streamlit as st
from utils import render_html, escape_html
from components.icons import svg_icon


def render_skill_chips(skills, empty_message, chip_type):
    if not skills:
        render_html(
            f"""
            <div style="padding: 14px; background: rgba(255, 255, 255, 0.02); border-radius: 10px; color: #71717A; font-size: 13px; text-align: center;">
                {escape_html(empty_message)}
            </div>
            """
        )
        return

    styles = {
        "hard": ("rgba(216, 180, 108, 0.09)", "rgba(216, 180, 108, 0.28)", "#E5C585"),
        "soft": ("rgba(96, 165, 250, 0.09)", "rgba(96, 165, 250, 0.28)", "#93C5FD"),
        "matched": ("rgba(52, 211, 153, 0.09)", "rgba(52, 211, 153, 0.30)", "#6EE7B7"),
        "missing": ("rgba(248, 113, 113, 0.09)", "rgba(248, 113, 113, 0.30)", "#FCA5A5"),
    }

    bg, border, text = styles.get(chip_type, styles["hard"])

    chips_html = "".join(
        f'<span class="skill-tag" style="background: {bg}; border: 1px solid {border}; color: {text};">{escape_html(skill)}</span>'
        for skill in skills
    )

    render_html(f'<div style="display: flex; flex-wrap: wrap; padding: 4px 0;">{chips_html}</div>')


def render_skills(result):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">04 / Competencies</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Skills Gap Matrix</h3>
        </div>
        """
    )

    hard_skills = result.get("hard_skills", [])
    soft_skills = result.get("soft_skills", [])
    matched_skills = result.get("matched_skills", [])
    missing_skills = result.get("missing_skills", [])

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(border=True):
            render_html(
                f"""
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                    <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                        {svg_icon("code", 15, "#D8B46C", 1.7)} Technical Skills
                    </span>
                    <span class="mono-label" style="font-size: 11px; color: #A1A1AA;">{len(hard_skills)} detected</span>
                </div>
                """
            )
            render_skill_chips(hard_skills, "No technical skills detected.", "hard")

    with col2:
        with st.container(border=True):
            render_html(
                f"""
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                    <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                        {svg_icon("users", 15, "#60A5FA", 1.7)} Leadership &amp; Soft Skills
                    </span>
                    <span class="mono-label" style="font-size: 11px; color: #A1A1AA;">{len(soft_skills)} detected</span>
                </div>
                """
            )
            render_skill_chips(soft_skills, "No soft skills detected.", "soft")

    render_html("<div style='height: 10px;'></div>")

    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(border=True):
            render_html(
                f"""
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                    <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                        {svg_icon("check_circle", 15, "#34D399", 1.7)} Verified Role Matches
                    </span>
                    <span class="mono-label" style="font-size: 11px; color: #34D399;">{len(matched_skills)} matched</span>
                </div>
                """
            )
            render_skill_chips(matched_skills, "No direct skill matches detected.", "matched")

    with right:
        with st.container(border=True):
            render_html(
                f"""
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                    <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                        {svg_icon("alert", 15, "#F87171", 1.7)} Missing Requirements
                    </span>
                    <span class="mono-label" style="font-size: 11px; color: #F87171;">{len(missing_skills)} gaps</span>
                </div>
                """
            )
            if missing_skills:
                render_skill_chips(missing_skills, "", "missing")
            else:
                render_html(
                    """
                    <div style="padding: 12px; background: rgba(52, 211, 153, 0.08); border: 1px solid rgba(52, 211, 153, 0.25); border-radius: 10px; color: #6EE7B7; font-size: 13px; text-align: center; font-weight: 500;">
                        Full coverage — no critical technical skills missing.
                    </div>
                    """
                )

    total_detected = len(hard_skills) + len(soft_skills)
    total_target = len(matched_skills) + len(missing_skills)
    match_ratio = round((len(matched_skills) / total_target) * 100) if total_target > 0 else 0

    render_html("<div style='height: 12px;'></div>")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Detected", total_detected)
    c2.metric("Matched", len(matched_skills))
    c3.metric("Missing", len(missing_skills))
    c4.metric("Coverage", f"{match_ratio}%")

    st.divider()
