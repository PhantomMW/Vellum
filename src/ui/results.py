import streamlit as st
from src.core.utils import render_html, escape_html, safe_int, compute_overall_score, score_tier
from src.ui.components.icons import svg_icon

from src.ui.components.metrics import render_metrics
from src.ui.components.dashboard import render_dashboard
from src.ui.components.charts import render_charts
from src.ui.components.decision import render_decision


def render_results(result, job_title, previous_result=None):
    ats = safe_int(result.get("ats_score", 0))
    match = safe_int(result.get("job_match", 0))
    overall = compute_overall_score(result)

    decision = escape_html(result.get("hiring_decision") or "Pending")
    career_level = escape_html(result.get("career_level") or "Unspecified")
    industry_fit = escape_html(result.get("industry_fit") or "General")
    safe_job_title = escape_html(job_title or "Target Position")

    ring_color, _ = score_tier(overall)

    # Optional Before -> After overall improvement badge after Re-Audit
    delta_badge = ""
    if isinstance(previous_result, dict):
        prev_overall = compute_overall_score(previous_result)
        diff = overall - prev_overall
        if diff != 0:
            sign = "+" if diff > 0 else ""
            d_color = "#34D399" if diff > 0 else "#F87171"
            d_bg = "rgba(52,211,153,0.14)" if diff > 0 else "rgba(248,113,113,0.14)"
            delta_badge = (
                f'<span class="mono-label" style="font-size:10.5px; color:{d_color}; background:{d_bg}; '
                f'border:1px solid {d_color}; padding:3px 9px; border-radius:999px; margin-left:8px;">'
                f'{sign}{diff} pts vs previous</span>'
            )

    render_html(
        f"""
        <div class="studio-card" style="padding: 26px 28px; margin-bottom: 20px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 22px;">
            <div style="flex: 1; min-width: 260px;">
                <div style="display: flex; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 10px;">
                    <div style="display: inline-flex; align-items: center; gap: 7px; padding: 4px 11px; background: rgba(216,180,108,0.10); border: 1px solid rgba(216,180,108,0.28); border-radius: 999px;">
                        {svg_icon("check_circle", 14, "#D8B46C")}
                        <span class="mono-label" style="font-size: 10.5px; color: #E5C585; text-transform: uppercase; letter-spacing: 0.06em;">Audit Completed</span>
                    </div>
                    {delta_badge}
                </div>

                <h2 style="font-size: 27px; font-weight: 600; margin: 0 0 6px 0; color: #F4F4F5; letter-spacing: -0.03em;">
                    {safe_job_title}
                </h2>
                <p style="font-size: 13.5px; color: #A1A1AA; margin: 0 0 16px 0; max-width: 580px; line-height: 1.6;">
                    Multi-dimensional ATS calibration, interactive score simulation, and visual telemetry.
                </p>

                <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                    <span style="display: inline-flex; align-items: center; gap: 6px; padding: 5px 11px; background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; font-size: 12px; color: #D4D4D8;">
                        {svg_icon("briefcase", 14, "#A1A1AA")} {career_level}
                    </span>
                    <span style="display: inline-flex; align-items: center; gap: 6px; padding: 5px 11px; background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; font-size: 12px; color: #D4D4D8;">
                        {svg_icon("building", 14, "#A1A1AA")} {industry_fit}
                    </span>
                    <span style="display: inline-flex; align-items: center; gap: 6px; padding: 5px 11px; background: rgba(216,180,108,0.10); border: 1px solid rgba(216,180,108,0.28); border-radius: 8px; font-size: 12px; color: #E5C585; font-weight: 500;">
                        {svg_icon("award", 14, "#D8B46C")} {decision}
                    </span>
                </div>
            </div>

            <div style="display: flex; align-items: center; gap: 20px;">
                <div class="css-score-ring" style="width: 106px; height: 106px; --ring-target: {overall}%; --ring-color: {ring_color};">
                    <div style="width: 90px; height: 90px; border-radius: 50%; background: #131317; display: flex; flex-direction: column; align-items: center; justify-content: center;">
                        <span class="mono-label" style="font-size: 26px; font-weight: 600; color: #F4F4F5; line-height: 1;">{overall}</span>
                        <span class="mono-label" style="font-size: 9.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 3px;">Overall</span>
                    </div>
                </div>

                <div class="hero-stats-rail" style="display: flex; flex-direction: column; gap: 10px; border-left: 1px solid rgba(255,255,255,0.08); padding-left: 18px;">
                    <div>
                        <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.07em;">ATS Pass</div>
                        <div class="mono-label" style="font-size: 18px; font-weight: 600; color: #F4F4F5;">{ats}%</div>
                    </div>
                    <div>
                        <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.07em;">Job Match</div>
                        <div class="mono-label" style="font-size: 18px; font-weight: 600; color: #D8B46C;">{match}%</div>
                    </div>
                </div>
            </div>
        </div>
        """
    )

    # Concise Quick-Action Strip (zero truncation at 1280px)
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        if st.button("X-Ray Lab  →", key="dash_jump_skills", width="stretch"):
            st.session_state.active_page = "skills"
            st.rerun()
    with q2:
        if st.button("Interview  →", key="dash_jump_interview", width="stretch"):
            st.session_state.active_page = "interview"
            st.rerun()
    with q3:
        if st.button("Deliverables  →", key="dash_jump_deliv", width="stretch"):
            st.session_state.active_page = "deliverables"
            st.rerun()
    with q4:
        if st.button("Copilot  →", key="dash_jump_copilot", width="stretch"):
            st.session_state.active_page = "copilot"
            st.rerun()

    render_html("<div style='height: 16px;'></div>")

    render_metrics(result, previous_result=previous_result)
    render_decision(result)

    render_html("<div style='height: 14px;'></div>")

    render_dashboard(result)
    render_charts(result)
