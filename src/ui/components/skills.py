import streamlit as st
from src.core.utils import render_html, escape_html, format_html_text, build_resume_xray
from src.ui.components.icons import svg_icon
from src.services.interview_coach import generate_skill_bridge_bullets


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


def render_skills(result, resume_text="", job_title=""):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">Skills &amp; X-Ray Lab</div>
            <h3 style="font-size: 22px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Competency Matrix &amp; ATS Keyword X-Ray</h3>
        </div>
        """
    )

    hard_skills = result.get("hard_skills") or []
    soft_skills = result.get("soft_skills") or []
    matched_skills = result.get("matched_skills") or []
    missing_skills = result.get("missing_skills") or []

    tab_matrix, tab_xray = st.tabs(["Competency Matrix", "ATS Keyword X-Ray"])

    # ==================================================
    # Tab 1: Interactive Competency Matrix + Skill Bridge
    # ==================================================
    with tab_matrix:
        f_col1, f_col2 = st.columns([2, 1.2])
        with f_col1:
            query = st.text_input(
                "Filter skills",
                placeholder="Search skills (e.g. Python, RTOS, Docker, Leadership)...",
                label_visibility="collapsed",
                key="skills_search_query",
            ).strip().lower()
        with f_col2:
            view_filter = st.selectbox(
                "Category filter",
                ["All Quadrants", "Role Matches & Gaps", "Technical & Soft"],
                label_visibility="collapsed",
                key="skills_view_filter",
            )

        def _filter(items):
            if not query:
                return items
            return [s for s in items if query in s.lower()]

        f_hard = _filter(hard_skills)
        f_soft = _filter(soft_skills)
        f_matched = _filter(matched_skills)
        f_missing = _filter(missing_skills)

        total_detected = len(hard_skills) + len(soft_skills)
        total_target = len(matched_skills) + len(missing_skills)
        match_ratio = round((len(matched_skills) / total_target) * 100) if total_target > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Detected", total_detected)
        c2.metric("Matched", len(matched_skills))
        c3.metric("Missing", len(missing_skills))
        c4.metric("Coverage", f"{match_ratio}%")

        render_html("<div style='height: 12px;'></div>")

        if view_filter in ("All Quadrants", "Role Matches & Gaps"):
            left, right = st.columns(2, gap="medium")

            with left:
                with st.container(border=True):
                    render_html(
                        f"""
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                            <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                                {svg_icon("check_circle", 15, "#34D399")} Verified Role Matches
                            </span>
                            <span class="mono-label" style="font-size: 11px; color: #34D399;">{len(f_matched)} matched</span>
                        </div>
                        """
                    )
                    render_skill_chips(f_matched, "No matching skills for this filter.", "matched")

            with right:
                with st.container(border=True):
                    render_html(
                        f"""
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                            <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                                {svg_icon("alert", 15, "#F87171")} Missing Requirements
                            </span>
                            <span class="mono-label" style="font-size: 11px; color: #F87171;">{len(f_missing)} {'gap' if len(f_missing) == 1 else 'gaps'}</span>
                        </div>
                        """
                    )
                    if f_missing:
                        render_skill_chips(f_missing, "", "missing")
                    else:
                        render_html(
                            """
                            <div style="padding: 12px; background: rgba(52, 211, 153, 0.08); border: 1px solid rgba(52, 211, 153, 0.25); border-radius: 10px; color: #6EE7B7; font-size: 13px; text-align: center; font-weight: 500;">
                                No missing requirements in this view.
                            </div>
                            """
                        )

            render_html("<div style='height: 10px;'></div>")

        if view_filter in ("All Quadrants", "Technical & Soft"):
            col1, col2 = st.columns(2, gap="medium")

            with col1:
                with st.container(border=True):
                    render_html(
                        f"""
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                            <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                                {svg_icon("code", 15, "#D8B46C")} Technical Skills
                            </span>
                            <span class="mono-label" style="font-size: 11px; color: #A1A1AA;">{len(f_hard)} detected</span>
                        </div>
                        """
                    )
                    render_skill_chips(f_hard, "No technical skills match this filter.", "hard")

            with col2:
                with st.container(border=True):
                    render_html(
                        f"""
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
                            <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; color: #F4F4F5;">
                                {svg_icon("users", 15, "#60A5FA")} Leadership &amp; Soft Skills
                            </span>
                            <span class="mono-label" style="font-size: 11px; color: #A1A1AA;">{len(f_soft)} detected</span>
                        </div>
                        """
                    )
                    render_skill_chips(f_soft, "No soft skills match this filter.", "soft")

        # Interactive Missing Skill Bullet Generator
        if missing_skills:
            st.divider()
            render_html(
                f"""
                <div style="display: flex; align-items: center; gap: 9px; margin-bottom: 10px;">
                    {svg_icon("zap", 16, "#D8B46C")}
                    <div>
                        <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Bridge a Missing Skill</div>
                        <div style="font-size: 12.5px; color: #71717A;">Select any missing requirement to generate truthful, ATS-ready resume bullet points.</div>
                    </div>
                </div>
                """
            )

            if not resume_text:
                st.info("Upload or paste your resume in Document Intake to generate tailored skill-bridge bullets.")
            else:
                b_col1, b_col2 = st.columns([2, 1])
                with b_col1:
                    selected_missing = st.selectbox(
                        "Missing skill to bridge",
                        missing_skills,
                        label_visibility="collapsed",
                        key="bridge_skill_select",
                    )
                with b_col2:
                    gen_bridge = st.button("Generate Bullets  →", type="primary", width="stretch", key="gen_bridge_btn")

                if gen_bridge:
                    with st.spinner(f"Crafting ATS bullets for {selected_missing}..."):
                        bullets = generate_skill_bridge_bullets(selected_missing, job_title, resume_text)
                    st.session_state["skill_bridge_output"] = (selected_missing, bullets)

                if st.session_state.get("skill_bridge_output"):
                    sk_name, sk_text = st.session_state["skill_bridge_output"]
                    if sk_text.startswith("⚠️"):
                        st.error(sk_text)
                        if any(k in sk_text.lower() for k in ("quota", "api key", "unauthorized")):
                            st.session_state["show_api_override"] = True
                    else:
                        render_html(
                            f"""
                            <div class="studio-card" style="padding: 18px 22px; margin-top: 10px; border-left: 3px solid #D8B46C;">
                                <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; margin-bottom: 8px;">
                                    Conditional Draft Templates · {escape_html(sk_name)} (Confirm Experience Before Adding)
                                </div>
                                <div style="font-size: 13.5px; line-height: 1.75; color: #E4E4E7;">
                                    {format_html_text(sk_text)}
                                </div>
                            </div>
                            """
                        )

    # ==================================================
    # Tab 2: Interactive ATS Keyword X-Ray
    # ==================================================
    with tab_xray:
        if not resume_text:
            st.info("Upload or paste your resume in Document Intake to inspect the live ATS Keyword X-Ray.")
        else:
            t1, t2, t3 = st.columns(3)
            with t1:
                show_skills = st.toggle("Skills (Green)", value=True, key="xray_t_skills")
            with t2:
                show_metrics = st.toggle("Metrics (Gold)", value=True, key="xray_t_metrics")
            with t3:
                show_weak = st.toggle("Weak Phrases (Red)", value=True, key="xray_t_weak")

            annotated_html, stats = build_resume_xray(
                resume_text=resume_text,
                matched_skills=matched_skills,
                show_skills=show_skills,
                show_metrics=show_metrics,
                show_weak=show_weak,
            )

            m1, m2, m3 = st.columns(3)
            m1.metric("Keyword Hits", stats["skill_hits"])
            m2.metric("Quantified Metrics", stats["metric_hits"])
            m3.metric("Weak Phrases", stats["weak_hits"])

            if stats["skills_only"]:
                unproven = ", ".join(escape_html(s) for s in stats["skills_only"])
                render_html(
                    f"""
                    <div style="margin: 12px 0; padding: 12px 16px; background: rgba(216,180,108,0.08); border: 1px solid rgba(216,180,108,0.28); border-radius: 10px; font-size: 13px; color: #E5C585; display: flex; align-items: flex-start; gap: 10px;">
                        <span style="padding-top: 2px;">{svg_icon("alert", 15, "#D8B46C")}</span>
                        <div><b>Section Provenance Signal:</b> These skills appear in your <i>Skills</i> list but aren't evidenced in your <i>Experience</i> or <i>Projects</i> bullets: <span style="color:#F4F4F5;">{unproven}</span></div>
                    </div>
                    """
                )

            render_html(f'<div class="xray-paper" style="margin-top: 10px;">{annotated_html}</div>')
