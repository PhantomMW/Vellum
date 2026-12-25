import streamlit as st
from utils import render_html, escape_html, format_html_text


# ==========================================
# Dashboard: Executive Profile Overview
# ==========================================

def render_dashboard(result):
    render_html(
        """
        <div style="margin-bottom: 15px;">
            <h3 style="font-size: 24px; font-weight: 800; margin: 0;" class="gradient-title">📋 Executive Profile Overview</h3>
            <p style="font-size: 13px; color: #94A3B8; margin: 4px 0 0 0;">High-level career classification, strengths, weaknesses, and strategic positioning</p>
        </div>
        """
    )

    career_level = escape_html(result.get("career_level") or "Not Available")
    industry = escape_html(result.get("industry_fit") or "Not Available")

    left, right = st.columns(2)

    with left:
        render_html(
            f"""
            <div class="luxury-card" style="background: linear-gradient(135deg, rgba(20, 27, 45, 0.82), rgba(15, 23, 42, 0.72)); border: 1px solid rgba(255, 255, 255, 0.08); border-top: 3px solid #6366F1; border-radius: 18px; padding: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.35);">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                    <span style="font-size: 12px; font-weight: 700; color: #818CF8; text-transform: uppercase; letter-spacing: 0.05em;">Career Seniority</span>
                    <span style="font-size: 20px;">💼</span>
                </div>
                <div style="font-size: 24px; font-weight: 800; color: #FFFFFF; font-family: 'Outfit', sans-serif;">
                    {career_level}
                </div>
                <div style="font-size: 12px; color: #94A3B8; margin-top: 4px;">Assessed based on depth of impact, tenure, and leadership metrics</div>
            </div>
            """
        )

    with right:
        render_html(
            f"""
            <div class="luxury-card" style="background: linear-gradient(135deg, rgba(20, 27, 45, 0.82), rgba(15, 23, 42, 0.72)); border: 1px solid rgba(255, 255, 255, 0.08); border-top: 3px solid #06B6D4; border-radius: 18px; padding: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.35);">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                    <span style="font-size: 12px; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.05em;">Industry Alignment</span>
                    <span style="font-size: 20px;">🏭</span>
                </div>
                <div style="font-size: 24px; font-weight: 800; color: #FFFFFF; font-family: 'Outfit', sans-serif;">
                    {industry}
                </div>
                <div style="font-size: 12px; color: #94A3B8; margin-top: 4px;">Primary sector relevance and market domain compatibility</div>
            </div>
            """
        )

    render_html("<div style='height: 14px;'></div>")

    # Professional Summary Card
    summary = format_html_text(result.get("summary") or "No summary available.")

    render_html(
        f"""
        <div class="luxury-card" style="background: linear-gradient(135deg, rgba(20, 27, 45, 0.82), rgba(15, 23, 42, 0.72)); border: 1px solid rgba(255, 255, 255, 0.08); border-left: 4px solid #8B5CF6; border-radius: 18px; padding: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.35);">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                <span style="font-size: 18px;">📝</span>
                <span style="font-size: 16px; font-weight: 800; color: #FFFFFF; font-family: 'Outfit', sans-serif;">Executive Synopsis</span>
            </div>
            <div style="font-size: 14.5px; line-height: 1.7; color: #CBD5E1;">
                {summary}
            </div>
        </div>
        """
    )

    render_html("<div style='height: 14px;'></div>")

    # Strengths & Weaknesses Matrix
    strengths = result.get("strengths", [])
    weaknesses = result.get("weaknesses", [])

    if strengths or weaknesses:
        col_str, col_weak = st.columns(2)

        with col_str:
            strength_items = "".join(
                f"""
                <div style="display: flex; align-items: flex-start; gap: 10px; padding: 9px 12px; background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.22); border-radius: 12px; margin-bottom: 8px; font-size: 13.5px; color: #E2E8F0; line-height: 1.55;">
                    <span style="color: #34D399; font-weight: 800;">✓</span>
                    <span>{format_html_text(item)}</span>
                </div>
                """
                for item in strengths
            ) or "<div style='color:#64748B; font-size:13px;'>No specific strengths listed.</div>"

            render_html(
                f"""
                <div class="luxury-card" style="background: linear-gradient(135deg, rgba(20, 27, 45, 0.82), rgba(15, 23, 42, 0.72)); border: 1px solid rgba(255, 255, 255, 0.08); border-top: 3px solid #10B981; border-radius: 18px; padding: 20px; height: 100%;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
                        <span style="font-size: 16px; font-weight: 800; color: #34D399; font-family: 'Outfit', sans-serif;">💪 Key Resume Strengths</span>
                        <span style="padding: 2px 10px; background: rgba(16, 185, 129, 0.18); border-radius: 999px; font-size: 11px; font-weight: 700; color: #34D399;">{len(strengths)}</span>
                    </div>
                    {strength_items}
                </div>
                """
            )

        with col_weak:
            weakness_items = "".join(
                f"""
                <div style="display: flex; align-items: flex-start; gap: 10px; padding: 9px 12px; background: rgba(244, 63, 94, 0.08); border: 1px solid rgba(244, 63, 94, 0.22); border-radius: 12px; margin-bottom: 8px; font-size: 13.5px; color: #E2E8F0; line-height: 1.55;">
                    <span style="color: #FB7185; font-weight: 800;">!</span>
                    <span>{format_html_text(item)}</span>
                </div>
                """
                for item in weaknesses
            ) or "<div style='color:#64748B; font-size:13px;'>No major weaknesses detected.</div>"

            render_html(
                f"""
                <div class="luxury-card" style="background: linear-gradient(135deg, rgba(20, 27, 45, 0.82), rgba(15, 23, 42, 0.72)); border: 1px solid rgba(255, 255, 255, 0.08); border-top: 3px solid #F43F5E; border-radius: 18px; padding: 20px; height: 100%;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
                        <span style="font-size: 16px; font-weight: 800; color: #FB7185; font-family: 'Outfit', sans-serif;">⚠️ Gaps &amp; Weaknesses</span>
                        <span style="padding: 2px 10px; background: rgba(244, 63, 94, 0.18); border-radius: 999px; font-size: 11px; font-weight: 700; color: #FB7185;">{len(weaknesses)}</span>
                    </div>
                    {weakness_items}
                </div>
                """
            )

        render_html("<div style='height: 14px;'></div>")

    # Actionable Improvements List
    improvements = result.get("improvements", [])
    if improvements:
        imp_html = "".join(
            f"""
            <div style="display: flex; align-items: flex-start; gap: 12px; padding: 10px 14px; background: rgba(99, 102, 241, 0.08); border: 1px solid rgba(99, 102, 241, 0.22); border-radius: 12px; margin-bottom: 8px; font-size: 14px; color: #E2E8F0; line-height: 1.6;">
                <span style="min-width: 24px; height: 24px; border-radius: 50%; background: linear-gradient(135deg, #6366F1, #8B5CF6); color: #FFFFFF; display: inline-flex; align-items: center; justify-content: center; font-size: 11.5px; font-weight: 800;">{idx}</span>
                <span>{format_html_text(step)}</span>
            </div>
            """
            for idx, step in enumerate(improvements, start=1)
        )

        render_html(
            f"""
            <div class="luxury-card" style="background: linear-gradient(135deg, rgba(20, 27, 45, 0.82), rgba(15, 23, 42, 0.72)); border: 1px solid rgba(255, 255, 255, 0.08); border-left: 4px solid #6366F1; border-radius: 18px; padding: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.35);">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 12px;">
                    <span style="font-size: 18px;">🚀</span>
                    <span style="font-size: 16px; font-weight: 800; color: #FFFFFF; font-family: 'Outfit', sans-serif;">Top Actionable Improvements</span>
                </div>
                {imp_html}
            </div>
            """
        )

        render_html("<div style='height: 14px;'></div>")

    # Overall Recommendation Card
    recommendation = format_html_text(result.get("overall_recommendation") or "No recommendation available.")

    render_html(
        f"""
        <div class="luxury-card" style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(6, 182, 212, 0.08)); border: 1px solid rgba(16, 185, 129, 0.35); border-radius: 18px; padding: 22px; box-shadow: 0 10px 25px rgba(0,0,0,0.35);">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                <span style="font-size: 18px;">⭐</span>
                <span style="font-size: 16px; font-weight: 800; color: #34D399; font-family: 'Outfit', sans-serif;">Strategic Action Recommendation</span>
            </div>
            <div style="font-size: 14.5px; line-height: 1.7; color: #E2E8F0;">
                {recommendation}
            </div>
        </div>
        """
    )

    st.divider()
