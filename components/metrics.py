import streamlit as st
from utils import render_html, escape_html
from components.icons import svg_icon


def _safe_score(value):
    try:
        return max(0, min(100, int(round(float(value)))))
    except (TypeError, ValueError):
        return 0


def _score_tone(score):
    if score >= 85:
        return "#34D399", "Strong"
    if score >= 70:
        return "#60A5FA", "Competitive"
    if score >= 50:
        return "#D8B46C", "Fair"
    return "#F87171", "Needs Work"


def render_metric_card(index_label, icon_name, title, score, stagger_idx):
    safe_val = _safe_score(score)
    accent, status_label = _score_tone(safe_val)
    safe_title = escape_html(title)

    render_html(
        f"""
        <div class="studio-card stagger-{stagger_idx}" style="padding: 20px 20px 18px 20px; height: 100%;">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    {svg_icon(icon_name, 16, "#A1A1AA")}
                    <span style="font-size: 13px; font-weight: 500; color: #D4D4D8;">{safe_title}</span>
                </div>
                <span class="mono-label" style="font-size: 10.5px; color: {accent}; background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.08); padding: 2px 8px; border-radius: 6px;">
                    {status_label}
                </span>
            </div>

            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px;">
                <div>
                    <div class="mono-label" style="font-size: 32px; font-weight: 600; color: #F4F4F5; line-height: 1;">
                        {safe_val}<span style="font-size: 15px; color: #71717A; margin-left: 2px;">%</span>
                    </div>
                    <div class="mono-label" style="font-size: 10.5px; color: #71717A; margin-top: 5px;">VECTOR {index_label}</div>
                </div>

                <div class="css-score-ring" style="width: 44px; height: 44px; --ring-target: {safe_val}%; --ring-color: {accent};">
                    <div style="width: 34px; height: 34px; border-radius: 50%; background: #131317; display: flex; align-items: center; justify-content: center;">
                        <span class="mono-label" style="font-size: 10px; color: {accent}; font-weight: 600;">{safe_val}</span>
                    </div>
                </div>
            </div>

            <div style="width: 100%; height: 4px; background: rgba(255,255,255,0.06); border-radius: 999px; overflow: hidden;">
                <div class="score-bar-fill" style="--bar-target: {safe_val}%; width: {safe_val}%; height: 100%; background: {accent}; border-radius: 999px;"></div>
            </div>
        </div>
        """
    )


def render_metrics(result):
    ats = _safe_score(result.get("ats_score", 0))
    resume = _safe_score(result.get("resume_score", 0))
    match = _safe_score(result.get("job_match", 0))
    grammar = _safe_score(result.get("grammar_score", 0))
    formatting = _safe_score(result.get("formatting_score", 0))
    keywords = _safe_score(result.get("keyword_score", 0))

    render_html(
        """
        <div style="display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 14px;">
            <div>
                <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">01 / Scorecard</div>
                <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Performance Breakdown</h3>
            </div>
            <span class="mono-label" style="font-size: 11px; color: #71717A;">6 EVALUATION VECTORS</span>
        </div>
        """
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        render_metric_card("01", "file", "Resume Quality", resume, 1)
    with col2:
        render_metric_card("02", "target", "ATS Compatibility", ats, 2)
    with col3:
        render_metric_card("03", "check_circle", "Job Match", match, 3)

    render_html("<div style='height: 14px;'></div>")

    col4, col5, col6 = st.columns(3)
    with col4:
        render_metric_card("04", "pen", "Grammar & Clarity", grammar, 4)
    with col5:
        render_metric_card("05", "layers", "Structure & Format", formatting, 5)
    with col6:
        render_metric_card("06", "code", "Keyword Density", keywords, 6)

    render_html("<div style='height: 18px;'></div>")
