import streamlit as st
from utils import render_html, escape_html, format_html_text, safe_int, compute_overall_score, score_tier
from components.icons import svg_icon


def render_dashboard(result):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">02 / Executive Dossier</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Profile, Insights &amp; Score Simulator</h3>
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
                    {svg_icon("file", 15, "#D8B46C")}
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
                        {svg_icon("briefcase", 14, "#D8B46C")}
                    </div>
                    <div style="font-size: 20px; font-weight: 600; color: #F4F4F5;">{career_level}</div>
                </div>
                <div class="studio-card" style="padding: 16px 18px; flex: 1;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                        <span class="mono-label" style="font-size: 10.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.07em;">Industry Fit</span>
                        {svg_icon("building", 14, "#D8B46C")}
                    </div>
                    <div style="font-size: 20px; font-weight: 600; color: #F4F4F5;">{industry}</div>
                </div>
            </div>
            """
        )

    render_html("<div style='height: 14px;'></div>")

    # Strengths & Critical Gaps
    strengths = result.get("strengths") or []
    weaknesses = result.get("weaknesses") or []

    if strengths or weaknesses:
        col_str, col_weak = st.columns(2, gap="medium")

        with col_str:
            strength_rows = "".join(
                f"""
                <div style="display: flex; align-items: flex-start; gap: 10px; padding: 9px 12px; background: rgba(52, 211, 153, 0.05); border: 1px solid rgba(52, 211, 153, 0.16); border-radius: 10px; margin-bottom: 8px; font-size: 13.5px; color: #E4E4E7; line-height: 1.55;">
                    <span style="padding-top: 2px;">{svg_icon("check", 14, "#34D399")}</span>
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
                    <span style="padding-top: 2px;">{svg_icon("alert", 14, "#F87171")}</span>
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

    # ==================================================
    # Interactive "What-If" ATS Score Simulator
    # ==================================================
    improvements = result.get("improvements") or []
    missing_skills = (result.get("missing_skills") or [])[:3]

    sim_items = []
    for imp in improvements:
        sim_items.append((str(imp), "improvement"))
    for sk in missing_skills:
        sim_items.append((f"Incorporate missing keyword honestly: {sk}", "skill"))

    current_ats = safe_int(result.get("ats_score", 0))
    current_overall = compute_overall_score(result)
    headroom_ats = max(0, 98 - current_ats)
    headroom_overall = max(0, 97 - current_overall)

    if sim_items:
        per_item_ats = max(1, round(headroom_ats / max(len(sim_items), 1))) if headroom_ats > 0 else 0
        per_item_ov = max(1, round(headroom_overall / max(len(sim_items), 1))) if headroom_overall > 0 else 0

        with st.container(border=True):
            render_html(
                f"""
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; margin-bottom: 12px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        {svg_icon("zap", 16, "#D8B46C")}
                        <div>
                            <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">What-If ATS Score Simulator</div>
                            <div style="font-size: 12px; color: #71717A;">Check off priority fixes below to preview your projected ATS boost and send them directly to Resume Rewrite.</div>
                        </div>
                    </div>
                    <span class="mono-label" style="font-size: 10.5px; color: #D8B46C; background: rgba(216,180,108,0.10); border: 1px solid rgba(216,180,108,0.28); padding: 3px 9px; border-radius: 6px;">INTERACTIVE</span>
                </div>
                """
            )

            selected_fixes = []
            sim_col_l, sim_col_r = st.columns([2.1, 1], gap="medium")

            with sim_col_l:
                for idx, (text, kind) in enumerate(sim_items):
                    lift_tag = f"+{per_item_ats} ATS" if per_item_ats > 0 else "Polish"
                    checked = st.checkbox(
                        f"[{lift_tag}] {text}",
                        key=f"sim_check_{idx}",
                    )
                    if checked:
                        selected_fixes.append(text)

            num_checked = len(selected_fixes)
            projected_ats = min(98, current_ats + num_checked * per_item_ats)
            projected_overall = min(97, current_overall + num_checked * per_item_ov)
            ats_gain = projected_ats - current_ats
            ov_gain = projected_overall - current_overall
            proj_color, proj_tier = score_tier(projected_ats)

            st.session_state["simulated_ats_score"] = projected_ats

            with sim_col_r:
                gain_pill = (
                    f'<span class="mono-label" style="font-size:11px; color:#34D399; background:rgba(52,211,153,0.14); padding:2px 7px; border-radius:6px;">+{ats_gain} ATS</span>'
                    if ats_gain > 0 else
                    '<span class="mono-label" style="font-size:11px; color:#71717A;">Select fixes</span>'
                )
                render_html(
                    f"""
                    <div style="padding: 16px; background: #131317; border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; text-align: center; margin-bottom: 12px;">
                        <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; margin-bottom: 10px;">Projected ATS</div>
                        <div style="display: flex; justify-content: center; margin-bottom: 10px;">
                            <div class="css-score-ring" style="width: 82px; height: 82px; --ring-target: {projected_ats}%; --ring-color: {proj_color};">
                                <div style="width: 68px; height: 68px; border-radius: 50%; background: #131317; display: flex; flex-direction: column; align-items: center; justify-content: center;">
                                    <span class="mono-label" style="font-size: 21px; font-weight: 600; color: #F4F4F5; line-height: 1;">{projected_ats}%</span>
                                    <span class="mono-label" style="font-size: 9px; color: {proj_color}; margin-top: 2px;">{proj_tier}</span>
                                </div>
                            </div>
                        </div>
                        <div style="margin-bottom: 8px;">{gain_pill}</div>
                        <div class="mono-label" style="font-size: 11px; color: #A1A1AA;">
                            Overall: {current_overall}% → <b style="color:#F4F4F5;">{projected_overall}%</b>{' (+' + str(ov_gain) + ')' if ov_gain > 0 else ''}
                        </div>
                    </div>
                    """
                )

                if st.button(
                    f"Apply {num_checked} Fix{'es' if num_checked != 1 else ''} in Rewrite →" if num_checked > 0 else "Open Resume Rewrite →",
                    type="primary" if num_checked > 0 else "secondary",
                    width="stretch",
                    key="apply_sim_fixes_btn",
                ):
                    st.session_state["selected_rewrite_fixes"] = selected_fixes
                    st.session_state.active_page = "deliverables"
                    st.rerun()

        render_html("<div style='height: 14px;'></div>")

    # Strategic Recommendation
    render_html(
        f"""
        <div class="studio-card" style="padding: 20px 24px; border-color: rgba(216, 180, 108, 0.25); background: linear-gradient(180deg, rgba(216, 180, 108, 0.06) 0%, rgba(17, 17, 20, 0.96) 100%);">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                {svg_icon("compass", 15, "#D8B46C")}
                <span style="font-size: 14.5px; font-weight: 600; color: #E5C585;">Strategic Recommendation</span>
            </div>
            <div style="font-size: 14px; line-height: 1.7; color: #E4E4E7;">
                {recommendation}
            </div>
        </div>
        """
    )

    st.divider()
