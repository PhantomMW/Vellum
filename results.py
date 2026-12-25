import streamlit as st
from utils import render_html, escape_html
from components.icons import svg_icon

from components.metrics import render_metrics
from components.dashboard import render_dashboard
from components.skills import render_skills
from components.reviews import render_reviews
from components.interview import render_interview
from components.charts import render_charts
from components.decision import render_decision


def _safe_int(val):
    try:
        return max(0, min(100, int(round(float(val)))))
    except (TypeError, ValueError):
        return 0


def render_results(result, job_title):
    ats = _safe_int(result.get("ats_score", 0))
    resume = _safe_int(result.get("resume_score", 0))
    match = _safe_int(result.get("job_match", 0))
    grammar = _safe_int(result.get("grammar_score", 0))
    formatting = _safe_int(result.get("formatting_score", 0))
    keywords = _safe_int(result.get("keyword_score", 0))
    overall = round((ats + resume + match + grammar + formatting + keywords) / 6)

    decision = escape_html(result.get("hiring_decision") or "Pending")
    career_level = escape_html(result.get("career_level") or "Unspecified")
    industry_fit = escape_html(result.get("industry_fit") or "General")
    safe_job_title = escape_html(job_title or "Target Position")

    ring_color = "#34D399" if overall >= 80 else ("#D8B46C" if overall >= 60 else "#F87171")

    # ==================================================
    # Executive Snapshot Hero Card
    # ==================================================
    render_html(
        f"""
        <div class="studio-card" style="padding: 28px 30px; margin-bottom: 26px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 24px;">
            <div style="flex: 1; min-width: 280px;">
                <div style="display: inline-flex; align-items: center; gap: 7px; padding: 4px 11px; background: rgba(216,180,108,0.10); border: 1px solid rgba(216,180,108,0.28); border-radius: 999px; margin-bottom: 12px;">
                    {svg_icon("check_circle", 14, "#D8B46C")}
                    <span class="mono-label" style="font-size: 10.5px; color: #E5C585; text-transform: uppercase; letter-spacing: 0.06em;">Audit Completed</span>
                </div>

                <h2 style="font-size: 28px; font-weight: 600; margin: 0 0 6px 0; color: #F4F4F5; letter-spacing: -0.03em;">
                    {safe_job_title}
                </h2>
                <p style="font-size: 13.5px; color: #A1A1AA; margin: 0 0 18px 0; max-width: 600px; line-height: 1.6;">
                    Multi-dimensional ATS calibration, technical skill gap diagnostics, and recruiter-grade section feedback.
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

            <div style="display: flex; align-items: center; gap: 22px;">
                <div class="css-score-ring" style="width: 108px; height: 108px; --ring-target: {overall}%; --ring-color: {ring_color};">
                    <div style="width: 92px; height: 92px; border-radius: 50%; background: #131317; display: flex; flex-direction: column; align-items: center; justify-content: center;">
                        <span class="mono-label" style="font-size: 26px; font-weight: 600; color: #F4F4F5; line-height: 1;">{overall}</span>
                        <span class="mono-label" style="font-size: 9.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 3px;">Overall</span>
                    </div>
                </div>

                <div style="display: flex; flex-direction: column; gap: 10px; border-left: 1px solid rgba(255,255,255,0.08); padding-left: 18px;">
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

    render_metrics(result)
    render_decision(result)

    render_html("<div style='height: 14px;'></div>")

    render_dashboard(result)
    render_charts(result)
    render_skills(result)
    render_reviews(result)
    render_interview(result)
