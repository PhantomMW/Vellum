import streamlit as st
from utils import render_html, escape_html, format_html_text
from components.icons import svg_icon


def render_dashboard(result):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">02 / Executive Dossier</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Profile &amp; Strategic Insights</h3>
        </div>
        """
    )

    career_level = escape_html(result.get("career_level") or "Not Available")
    industry = escape_html(result.get("industry_fit") or "Not Available")
    summary = format_html_text(result.get("summary") or "No summary available.")
    recommendation = format_html_text(result.get("overall_recommendation") or "No recommendation available.")

    # Executive Synopsis + Seniority/Industry side-by-side
    left, right = st.columns([2, 1], gap="medium")

    with left:
        render_html(
            f"""
            <div class="studio-card" style="padding: 22px 24px; height: 100%;">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                    {svg_icon("file", 15, "#D8B46C", 1.7)}
                    <span style="font-size: 14.5px; font-weight: 600; color: #F4F4F5;">Executive Synopsis</span>
                </div>
                <div style="font-size: 14px; line-height: 1.72; color: #D4D4D8;">
                    {summary}
                </div>
            </div>
            """
        )

    with right:
        render_html(
            f"""
            <div style="display: flex; flex-direction: column; gap: 12px; height: 100%;">
                <div class="studio-card" style="padding: 16px 18px; flex: 1;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                        <span class="mono-label" style="font-size: 10.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.07em;">Career Level</span>
                        {svg_icon("briefcase", 14, "#D8B46C", 1.7)}
                    </div>
                    <div style="font-size: 20px; font-weight: 600; color: #F4F4F5;">{career_level}</div>
                </div>
                <div class="studio-card" style="padding: 16px 18px; flex: 1;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                        <span class="mono-label" style="font-size: 10.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.07em;">Industry Fit</span>
                        {svg_icon("building", 14, "#D8B46C", 1.7)}
                    </div>
                    <div style="font-size: 20px; font-weight: 600; color: #F4F4F5;">{industry}</div>
                </div>
            </div>
            """
        )

    render_html("<div style='height: 14px;'></div>")

    # Strengths & Gaps Split
    strengths = result.get("strengths", [])
    weaknesses = result.get("weaknesses", [])

    if strengths or weaknesses:
        col_str, col_weak = st.columns(2, gap="medium")

        with col_str:
            strength_rows = "".join(
                f"""
                <div style="display: flex; align-items: flex-start; gap: 10px; padding: 9px 12px; background: rgba(52, 211, 153, 0.05); border: 1px solid rgba(52, 211, 153, 0.16); border-radius: 10px; margin-bottom: 8px; font-size: 13.5px; color: #E4E4E7; line-height: 1.55;">
                    <span style="padding-top: 2px;">{svg_icon("check", 14, "#34D399", 2.1)}</span>
                    <span>{format_html_text(item)}</span>
                </div>
                """
                for item in strengths
            ) or "<div style='color:#71717A; font-size:13px;'>No specific strengths listed.</div>"

            render_html(
                f"""
                <div class="studio-card" style="padding: 20px 22px; height: 100%;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px;">
                        <span style="font-size: 14.5px; font-weight: 600; color: #F4F4F5;">Key Strengths</span>
                        <span class="mono-label" style="font-size: 11px; color: #34D399; background: rgba(52,211,153,0.1); border: 1px solid rgba(52,211,153,0.25); padding: 2px 8px; border-radius: 6px;">{len(strengths)}</span>
                    </div>
                    {strength_rows}
                </div>
                """
            )

        with col_weak:
            weakness_rows = "".join(
                f"""
                <div style="display: flex; align-items: flex-start; gap: 10px; padding: 9px 12px; background: rgba(248, 113, 113, 0.05); border: 1px solid rgba(248, 113, 113, 0.16); border-radius: 10px; margin-bottom: 8px; font-size: 13.5px; color: #E4E4E7; line-height: 1.55;">
                    <span style="padding-top: 2px;">{svg_icon("alert", 14, "#F87171", 1.9)}</span>
                    <span>{format_html_text(item)}</span>
                </div>
                """
                for item in weaknesses
            ) or "<div style='color:#71717A; font-size:13px;'>No major gaps detected.</div>"

            render_html(
                f"""
                <div class="studio-card" style="padding: 20px 22px; height: 100%;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px;">
                        <span style="font-size: 14.5px; font-weight: 600; color: #F4F4F5;">Critical Gaps</span>
                        <span class="mono-label" style="font-size: 11px; color: #F87171; background: rgba(248,113,113,0.1); border: 1px solid rgba(248,113,113,0.25); padding: 2px 8px; border-radius: 6px;">{len(weaknesses)}</span>
                    </div>
                    {weakness_rows}
                </div>
                """
            )

        render_html("<div style='height: 14px;'></div>")

    # Actionable Improvements
    improvements = result.get("improvements", [])
    if improvements:
        imp_rows = "".join(
            f"""
            <div style="display: flex; align-items: flex-start; gap: 12px; padding: 11px 14px; background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; margin-bottom: 8px; font-size: 13.5px; color: #E4E4E7; line-height: 1.6;">
                <span class="mono-label" style="font-size: 11px; color: #D8B46C; background: rgba(216,180,108,0.12); border: 1px solid rgba(216,180,108,0.28); padding: 2px 7px; border-radius: 6px; font-weight: 600;">0{idx}</span>
                <span>{format_html_text(step)}</span>
            </div>
            """
            for idx, step in enumerate(improvements, start=1)
        )

        render_html(
            f"""
            <div class="studio-card" style="padding: 22px 24px;">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 14px;">
                    {svg_icon("zap", 15, "#D8B46C", 1.8)}
                    <span style="font-size: 14.5px; font-weight: 600; color: #F4F4F5;">Priority Action Plan</span>
                </div>
                {imp_rows}
            </div>
            """
        )

        render_html("<div style='height: 14px;'></div>")

    # Strategic Recommendation
    render_html(
        f"""
        <div class="studio-card" style="padding: 20px 24px; border-color: rgba(216, 180, 108, 0.25); background: linear-gradient(180deg, rgba(216, 180, 108, 0.06) 0%, rgba(17, 17, 20, 0.96) 100%);">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                {svg_icon("compass", 15, "#D8B46C", 1.8)}
                <span style="font-size: 14.5px; font-weight: 600; color: #E5C585;">Strategic Recommendation</span>
            </div>
            <div style="font-size: 14px; line-height: 1.7; color: #E4E4E7;">
                {recommendation}
            </div>
        </div>
        """
    )

    st.divider()
