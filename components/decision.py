import streamlit as st
from utils import render_html, escape_html, format_html_text
from components.icons import svg_icon


def render_decision(result):
    raw_decision = str(result.get("hiring_decision") or "Not Available").strip()
    decision_lower = raw_decision.lower()

    reason_html = format_html_text(result.get("hiring_reason") or "No explanation available.")
    decision_html = escape_html(raw_decision)

    if "highly" in decision_lower:
        accent = "#34D399"
        pill_bg = "rgba(52, 211, 153, 0.12)"
        pill_border = "rgba(52, 211, 153, 0.35)"
        subtitle = "Strong alignment with role benchmarks and ATS thresholds"
        icon_name = "award"
    elif "not recommended" in decision_lower or "reject" in decision_lower:
        accent = "#F87171"
        pill_bg = "rgba(248, 113, 113, 0.12)"
        pill_border = "rgba(248, 113, 113, 0.35)"
        subtitle = "Substantial revisions advised prior to submission"
        icon_name = "alert"
    elif "recommended" in decision_lower:
        accent = "#60A5FA"
        pill_bg = "rgba(96, 165, 250, 0.12)"
        pill_border = "rgba(96, 165, 250, 0.35)"
        subtitle = "Competitive candidate with targeted optimization headroom"
        icon_name = "check_circle"
    elif "consider" in decision_lower or "improvement" in decision_lower:
        accent = "#D8B46C"
        pill_bg = "rgba(216, 180, 108, 0.12)"
        pill_border = "rgba(216, 180, 108, 0.35)"
        subtitle = "Promising profile — address listed gaps to boost shortlist odds"
        icon_name = "compass"
    else:
        accent = "#A1A1AA"
        pill_bg = "rgba(161, 161, 170, 0.12)"
        pill_border = "rgba(161, 161, 170, 0.3)"
        subtitle = "Automated hiring simulation summary"
        icon_name = "shield"

    render_html(
        f"""
        <div class="studio-card" style="padding: 24px 26px; border-left: 3px solid {accent};">
            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px; margin-bottom: 14px;">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <div style="width: 36px; height: 36px; border-radius: 9px; background: {pill_bg}; border: 1px solid {pill_border}; display: flex; align-items: center; justify-content: center;">
                        {svg_icon(icon_name, 17, accent, 1.8)}
                    </div>
                    <div>
                        <div style="font-size: 16px; font-weight: 600; color: #F4F4F5;">Hiring Simulation Verdict</div>
                        <div style="font-size: 12.5px; color: #71717A;">{subtitle}</div>
                    </div>
                </div>

                <span class="mono-label" style="background: {pill_bg}; border: 1px solid {pill_border}; color: {accent}; padding: 5px 14px; border-radius: 8px; font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em;">
                    {decision_html}
                </span>
            </div>

            <div style="padding: 15px 16px; background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; font-size: 14px; line-height: 1.7; color: #D4D4D8;">
                {reason_html}
            </div>
        </div>
        """
    )
