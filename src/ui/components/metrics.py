import streamlit as st
from src.core.utils import render_html, escape_html, safe_int, score_tier
from src.ui.components.icons import svg_icon


def _delta_pill(current_val, prev_val):
    if prev_val is None:
        return ""
    diff = current_val - prev_val
    if diff == 0:
        return ""
    color = "#34D399" if diff > 0 else "#F87171"
    bg = "rgba(52,211,153,0.12)" if diff > 0 else "rgba(248,113,113,0.12)"
    sign = "+" if diff > 0 else ""
    return (
        f'<span class="mono-label" style="font-size:10.5px; font-weight:600; color:{color}; '
        f'background:{bg}; padding:2px 6px; border-radius:5px; margin-left:6px;">{sign}{diff}</span>'
    )


def render_metric_card(index_label, icon_name, title, score, stagger_idx, prev_score=None):
    safe_val = safe_int(score)
    accent, status_label = score_tier(safe_val)
    safe_title = escape_html(title)
    delta_html = _delta_pill(safe_val, safe_int(prev_score) if prev_score is not None else None)

    render_html(
        f"""
        <div class="studio-card studio-card-hover stagger-{stagger_idx}" style="padding: 18px 20px; height: 100%;">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 12px;">
                {svg_icon(icon_name, 15, "#A1A1AA")}
                <span style="font-size: 13px; font-weight: 500; color: #D4D4D8;">{safe_title}</span>
            </div>

            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
                <div>
                    <div style="display: flex; align-items: baseline;">
                        <span class="mono-label" style="font-size: 30px; font-weight: 600; color: #F4F4F5; line-height: 1;">
                            {safe_val}<span style="font-size: 14px; color: #71717A; margin-left: 2px;">%</span>
                        </span>
                        {delta_html}
                    </div>
                </div>

                <div class="css-score-ring" style="width: 42px; height: 42px; --ring-target: {safe_val}%; --ring-color: {accent};">
                    <div style="width: 32px; height: 32px; border-radius: 50%; background: #131317; display: flex; align-items: center; justify-content: center;">
                        <span class="mono-label" style="font-size: 9.5px; color: {accent}; font-weight: 600;">{safe_val}</span>
                    </div>
                </div>
            </div>

            <div style="width: 100%; height: 4px; background: rgba(255,255,255,0.06); border-radius: 999px; overflow: hidden; margin-bottom: 10px;">
                <div class="score-bar-fill" style="--bar-target: {safe_val}%; width: {safe_val}%; height: 100%; background: {accent}; border-radius: 999px;"></div>
            </div>

            <div style="display: flex; align-items: center; justify-content: space-between;">
                <span class="mono-label" style="font-size: 10px; color: #71717A;">VECTOR {index_label}</span>
                <span class="mono-label" style="font-size: 10px; color: {accent}; background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.08); padding: 2px 7px; border-radius: 5px;">
                    {status_label}
                </span>
            </div>
        </div>
        """
    )


def render_metrics(result, previous_result=None):
    prev = previous_result if isinstance(previous_result, dict) else {}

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
        render_metric_card("01", "file", "Resume Quality", result.get("resume_score", 0), 1, prev.get("resume_score"))
    with col2:
        render_metric_card("02", "target", "ATS Compatibility", result.get("ats_score", 0), 2, prev.get("ats_score"))
    with col3:
        render_metric_card("03", "check_circle", "Job Match", result.get("job_match", 0), 3, prev.get("job_match"))

    render_html("<div style='height: 14px;'></div>")

    col4, col5, col6 = st.columns(3)
    with col4:
        render_metric_card("04", "pen", "Grammar & Clarity", result.get("grammar_score", 0), 4, prev.get("grammar_score"))
    with col5:
        render_metric_card("05", "layers", "Structure & Format", result.get("formatting_score", 0), 5, prev.get("formatting_score"))
    with col6:
        render_metric_card("06", "code", "Keyword Density", result.get("keyword_score", 0), 6, prev.get("keyword_score"))

    render_html("<div style='height: 18px;'></div>")
