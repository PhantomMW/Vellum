import streamlit as st
import time

from ui import (
    configure_page,
    render_sidebar,
    render_header,
    upload_section,
    render_footer
)

from components.icons import svg_icon
from parser import extract_resume_text
from analyzer import analyze_resume
from utils import clean_text, render_html, escape_html, format_html_text
from results import render_results

from cover_letter import generate_cover_letter
from rewrite import rewrite_resume
from linkedin_summary import generate_linkedin_summary
from resume_chat import ask_resume_ai
from career_advisor import generate_career_advice
from history import (
    save_analysis,
    load_history,
    clear_history
)

from report import (
    generate_pdf,
    generate_cover_letter_pdf,
    generate_rewritten_resume_pdf
)

# ==========================================
# Session State Initialization
# ==========================================

DEFAULT_STATES = {
    "result": None,
    "resume_text": "",
    "job_title": "",
    "job_description": "",
    "cover_letter": "",
    "rewritten_resume": "",
    "linkedin_summary": "",
    "ai_answer": "",
    "career": None,
    "uploader_version": 0,
}

for key, value in DEFAULT_STATES.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# Session Reset Helpers
# ==========================================

def clear_generated_assets():
    st.session_state.cover_letter = ""
    st.session_state.rewritten_resume = ""
    st.session_state.linkedin_summary = ""
    st.session_state.ai_answer = ""
    st.session_state.career = None


def reset_analysis():
    st.session_state.result = None
    st.session_state.resume_text = ""
    st.session_state.job_title = ""
    st.session_state.job_description = ""
    clear_generated_assets()
    st.session_state.uploader_version = st.session_state.get("uploader_version", 0) + 1


# ==========================================
# Page Bootstrap
# ==========================================

configure_page()
render_sidebar()
render_header()

# ==========================================
# Upload & Trigger Section
# ==========================================

uploaded_file, job_title, job_description, analyze = upload_section()

if analyze:
    if uploaded_file is None:
        st.error("Please upload your resume (PDF or DOCX) before running an audit.")
        st.stop()

    if not job_title or not job_title.strip():
        st.error("Please enter the target job title.")
        st.stop()

    resume_text = extract_resume_text(uploaded_file)
    resume_text = clean_text(resume_text)

    if not resume_text:
        st.error(
            "Unable to extract readable text from this file. "
            "Ensure the PDF or DOCX is not encrypted or scanned as a flat image."
        )
        st.stop()

    # Editorial 4-Stage Scanning Stepper
    progress_bar = st.progress(0)
    status_box = st.empty()

    stages = [
        ("01", "Parsing document structure & layout", 20),
        ("02", "Normalizing sections & extracting tokens", 45),
        ("03", "Calibrating ATS & role requirements", 70),
        ("04", "Compiling executive evaluation dossier", 90),
    ]

    for stage_idx, (num, label, pct) in enumerate(stages):
        rows_html = ""
        for i, (s_num, s_label, _) in enumerate(stages):
            if i < stage_idx:
                badge = f'<span style="color:#34D399;">{svg_icon("check", 13, "#34D399", 2.1)}</span>'
                txt_color = "#A1A1AA"
                border = "rgba(52, 211, 153, 0.2)"
            elif i == stage_idx:
                badge = f'<span class="mono-label" style="font-size:11px; color:#D8B46C; animation: scanPulse 1.1s infinite;">{s_num}</span>'
                txt_color = "#F4F4F5"
                border = "rgba(216, 180, 108, 0.42)"
            else:
                badge = f'<span class="mono-label" style="font-size:11px; color:#52525B;">{s_num}</span>'
                txt_color = "#52525B"
                border = "rgba(255, 255, 255, 0.05)"

            rows_html += (
                f'<div style="display:flex; align-items:center; gap:10px; padding:9px 12px; '
                f'border:1px solid {border}; border-radius:10px; background:rgba(17,17,20,0.9);">'
                f'{badge}<span style="font-size:13px; color:{txt_color}; font-weight:500;">{s_label}</span></div>'
            )

        with status_box:
            render_html(
                f'<div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap:8px; margin:10px 0 14px 0;">{rows_html}</div>'
            )
        progress_bar.progress(pct)
        time.sleep(0.18)

    result = analyze_resume(
        resume_text=resume_text,
        job_title=job_title.strip(),
        job_description=job_description.strip()
    )

    progress_bar.empty()
    status_box.empty()

    if result.get("_error"):
        st.error(result.get("_error_message", "Analysis failed. Please try again."))
        st.stop()

    clear_generated_assets()
    st.session_state.result = result
    st.session_state.resume_text = resume_text
    st.session_state.job_title = job_title.strip()
    st.session_state.job_description = job_description.strip()

    save_analysis(st.session_state.job_title, result)
    st.toast("Audit complete — executive dossier ready.")


# ==========================================
# Results & Career Deliverables Suite
# ==========================================

if st.session_state.result is not None:
    render_results(
        result=st.session_state.result,
        job_title=st.session_state.job_title
    )

    render_html("<div style='height: 10px;'></div>")

    render_html(
        """
        <div style="margin-bottom: 16px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">07 / Deliverables Studio</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Career Assets &amp; Interactive Tools</h3>
        </div>
        """
    )

    tab_report, tab_cover, tab_rewrite, tab_linkedin, tab_career, tab_chat, tab_history = st.tabs([
        "PDF Dossier",
        "Cover Letter",
        "Resume Rewrite",
        "LinkedIn",
        "Career Roadmap",
        "Resume Copilot",
        "History Vault"
    ])

    # ------------------------------------------
    # Tab 1: Executive PDF Report
    # ------------------------------------------
    with tab_report:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("download", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Executive Audit PDF</div>
                    <div style="font-size: 13px; color: #71717A;">Structured summary with scorecard table, skills matrix, section reviews, and interview prep.</div>
                </div>
            </div>
            """
        )

        pdf_bytes = generate_pdf(
            st.session_state.result,
            st.session_state.job_title
        )

        st.download_button(
            label="Download Executive Report (PDF)",
            data=pdf_bytes,
            file_name="Vellum_Executive_Report.pdf",
            mime="application/pdf",
            width="stretch"
        )

    # ------------------------------------------
    # Tab 2: Cover Letter
    # ------------------------------------------
    with tab_cover:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("mail", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Tailored Cover Letter</div>
                    <div style="font-size: 13px; color: #71717A;">Generate a concise, role-specific letter anchored to your strongest verified accomplishments.</div>
                </div>
            </div>
            """
        )

        if st.button("Generate Cover Letter  →", type="primary", width="stretch"):
            with st.spinner("Drafting cover letter..."):
                cover_letter = generate_cover_letter(
                    st.session_state.resume_text,
                    st.session_state.job_title,
                    st.session_state.job_description
                )
            st.session_state.cover_letter = cover_letter

        if st.session_state.cover_letter:
            if st.session_state.cover_letter.startswith("⚠️"):
                st.error(st.session_state.cover_letter)
            else:
                render_html("<div style='height: 10px;'></div>")
                st.text_area(
                    "Cover Letter Draft",
                    value=st.session_state.cover_letter,
                    height=440
                )

                cover_pdf_bytes = generate_cover_letter_pdf(st.session_state.cover_letter)
                st.download_button(
                    label="Download Cover Letter (PDF)",
                    data=cover_pdf_bytes,
                    file_name="Cover_Letter.pdf",
                    mime="application/pdf",
                    width="stretch"
                )

    # ------------------------------------------
    # Tab 3: Resume Rewriter
    # ------------------------------------------
    with tab_rewrite:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("pen", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">ATS Resume Rewrite</div>
                    <div style="font-size: 13px; color: #71717A;">Reframe experience bullets with crisp action verbs, measurable outcomes, and clean hierarchy.</div>
                </div>
            </div>
            """
        )

        if st.button("Rewrite & Optimize Resume  →", type="primary", width="stretch"):
            with st.spinner("Restructuring resume for ATS clarity..."):
                rewritten_resume = rewrite_resume(
                    st.session_state.resume_text,
                    st.session_state.job_title,
                    st.session_state.job_description
                )
            st.session_state.rewritten_resume = rewritten_resume

        if st.session_state.rewritten_resume:
            if st.session_state.rewritten_resume.startswith("⚠️"):
                st.error(st.session_state.rewritten_resume)
            else:
                render_html("<div style='height: 10px;'></div>")
                st.text_area(
                    "Optimized Resume Draft",
                    value=st.session_state.rewritten_resume,
                    height=540
                )

                resume_pdf_bytes = generate_rewritten_resume_pdf(st.session_state.rewritten_resume)
                st.download_button(
                    label="Download Rewritten Resume (PDF)",
                    data=resume_pdf_bytes,
                    file_name="Rewritten_Resume.pdf",
                    mime="application/pdf",
                    width="stretch"
                )

    # ------------------------------------------
    # Tab 4: LinkedIn Summary
    # ------------------------------------------
    with tab_linkedin:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("briefcase", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">LinkedIn Positioning Summary</div>
                    <div style="font-size: 13px; color: #71717A;">Craft a sharp first-person About section built for recruiter search visibility.</div>
                </div>
            </div>
            """
        )

        if st.button("Generate LinkedIn Summary  →", type="primary", width="stretch"):
            with st.spinner("Writing LinkedIn summary..."):
                linkedin_summary = generate_linkedin_summary(
                    st.session_state.resume_text,
                    st.session_state.job_title
                )
            st.session_state.linkedin_summary = linkedin_summary

        if st.session_state.linkedin_summary:
            if st.session_state.linkedin_summary.startswith("⚠️"):
                st.error(st.session_state.linkedin_summary)
            else:
                render_html("<div style='height: 10px;'></div>")
                st.text_area(
                    "LinkedIn About Section",
                    value=st.session_state.linkedin_summary,
                    height=310
                )

    # ------------------------------------------
    # Tab 5: Career Roadmap
    # ------------------------------------------
    with tab_career:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("compass", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Strategic Career Trajectory</div>
                    <div style="font-size: 13px; color: #71717A;">Map your next promotion milestone, priority technical skills, and high-signal certifications.</div>
                </div>
            </div>
            """
        )

        if st.button("Build Career Roadmap  →", type="primary", width="stretch"):
            with st.spinner("Synthesizing career trajectory..."):
                st.session_state.career = generate_career_advice(
                    st.session_state.resume_text,
                    st.session_state.job_title,
                    st.session_state.job_description
                )

        if st.session_state.career:
            career = st.session_state.career
            if career.get("_error"):
                st.error(career.get("_error_message", "Unable to generate career advice."))
            else:
                render_html("<div style='height: 14px;'></div>")

                col1, col2 = st.columns(2, gap="medium")
                with col1:
                    render_html(
                        f"""
                        <div class="studio-card" style="padding: 18px 20px;">
                            <div class="mono-label" style="font-size: 10.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.07em;">Current Standing</div>
                            <div style="font-size: 20px; font-weight: 600; color: #F4F4F5; margin-top: 6px;">{escape_html(career.get('career_level', 'Professional'))}</div>
                        </div>
                        """
                    )
                with col2:
                    render_html(
                        f"""
                        <div class="studio-card" style="padding: 18px 20px; border-color: rgba(216,180,108,0.28);">
                            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.07em;">Next Milestone</div>
                            <div style="font-size: 20px; font-weight: 600; color: #F4F4F5; margin-top: 6px;">{escape_html(career.get('next_role', 'Lead Role'))}</div>
                        </div>
                        """
                    )

                render_html("<div style='height: 14px;'></div>")

                col_s1, col_s2 = st.columns(2, gap="medium")
                with col_s1:
                    skills_html = "".join(
                        f'<div style="padding: 8px 12px; background: rgba(216,180,108,0.08); border: 1px solid rgba(216,180,108,0.22); border-radius: 8px; margin-bottom: 7px; font-size: 13px; color: #E5C585;">{escape_html(skill)}</div>'
                        for skill in career.get("skills_to_learn", [])
                    ) or "<div style='font-size:13px; color:#71717A;'>No additional skills suggested.</div>"

                    render_html(
                        f"""
                        <div class="studio-card" style="padding: 18px 20px; height: 100%;">
                            <div style="font-size: 14px; font-weight: 600; color: #F4F4F5; margin-bottom: 12px;">Priority Skills to Master</div>
                            {skills_html}
                        </div>
                        """
                    )

                with col_s2:
                    certs_html = "".join(
                        f'<div style="padding: 8px 12px; background: rgba(52,211,153,0.07); border: 1px solid rgba(52,211,153,0.22); border-radius: 8px; margin-bottom: 7px; font-size: 13px; color: #6EE7B7;">{escape_html(cert)}</div>'
                        for cert in career.get("recommended_certifications", [])
                    ) or "<div style='font-size:13px; color:#71717A;'>No certifications suggested.</div>"

                    render_html(
                        f"""
                        <div class="studio-card" style="padding: 18px 20px; height: 100%;">
                            <div style="font-size: 14px; font-weight: 600; color: #F4F4F5; margin-bottom: 12px;">Recommended Certifications</div>
                            {certs_html}
                        </div>
                        """
                    )

                if career.get("learning_roadmap"):
                    render_html("<div style='height: 14px;'></div>")
                    steps_html = "".join(
                        f"""
                        <div style="padding: 10px 14px; background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 10px; margin-bottom: 7px; font-size: 13.5px; color: #E4E4E7; display: flex; align-items: flex-start; gap: 12px;">
                            <span class="mono-label" style="font-size: 11px; color: #D8B46C; background: rgba(216,180,108,0.12); border: 1px solid rgba(216,180,108,0.28); padding: 2px 7px; border-radius: 6px;">0{idx}</span>
                            <span>{format_html_text(step)}</span>
                        </div>
                        """
                        for idx, step in enumerate(career.get("learning_roadmap", []), start=1)
                    )
                    render_html(
                        f"""
                        <div class="studio-card" style="padding: 20px 22px;">
                            <div style="font-size: 14px; font-weight: 600; color: #F4F4F5; margin-bottom: 12px;">Execution Roadmap</div>
                            {steps_html}
                        </div>
                        """
                    )

                if career.get("career_advice"):
                    render_html("<div style='height: 12px;'></div>")
                    render_html(
                        f"""
                        <div class="studio-card" style="padding: 18px 22px; border-color: rgba(216,180,108,0.25);">
                            <div style="font-size: 13.5px; font-weight: 600; color: #E5C585; margin-bottom: 6px;">Advisor Note</div>
                            <div style="font-size: 14px; line-height: 1.7; color: #D4D4D8;">{format_html_text(career.get('career_advice'))}</div>
                        </div>
                        """
                    )

    # ------------------------------------------
    # Tab 6: Resume Copilot Chat
    # ------------------------------------------
    with tab_chat:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("message", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Resume Copilot</div>
                    <div style="font-size: 13px; color: #71717A;">Ask targeted questions about framing experience, addressing career gaps, or interview defense.</div>
                </div>
            </div>
            """
        )

        question = st.text_input(
            "Ask a specific question about your resume",
            placeholder="e.g. How should I reframe my firmware project to stand out for senior roles?"
        )

        if st.button("Ask Copilot  →", type="primary", width="stretch"):
            if not question.strip():
                st.warning("Enter a question before submitting.")
            else:
                with st.spinner("Analyzing your question..."):
                    answer = ask_resume_ai(
                        st.session_state.resume_text,
                        st.session_state.job_title,
                        st.session_state.job_description,
                        question
                    )
                st.session_state.ai_answer = answer

        if st.session_state.ai_answer:
            if st.session_state.ai_answer.startswith("⚠️"):
                st.error(st.session_state.ai_answer)
            else:
                render_html("<div style='height: 12px;'></div>")
                render_html(
                    f"""
                    <div class="studio-card" style="padding: 20px 24px; border-left: 3px solid #D8B46C;">
                        <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 8px;">Copilot Response</div>
                        <div style="font-size: 14px; line-height: 1.72; color: #E4E4E7;">
                            {format_html_text(st.session_state.ai_answer)}
                        </div>
                    </div>
                    """
                )

    # ------------------------------------------
    # Tab 7: History Vault
    # ------------------------------------------
    with tab_history:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {svg_icon("history", 17, "#D8B46C", 1.7)}
                <div>
                    <div style="font-size: 15px; font-weight: 600; color: #F4F4F5;">Audit History Vault</div>
                    <div style="font-size: 13px; color: #71717A;">Track score progression across resume revisions and target positions.</div>
                </div>
            </div>
            """
        )

        history = load_history()
        if history:
            for item in reversed(history):
                ts = f" · {item['timestamp']}" if item.get("timestamp") else ""
                with st.expander(
                    f"{item.get('job', 'Position')}  —  ATS {item.get('ats', 0)}% · Resume {item.get('resume', 0)}%{ts}"
                ):
                    st.markdown(
                        f"""
                        - **ATS Score:** `{item.get('ats', 0)}%`
                        - **Resume Quality:** `{item.get('resume', 0)}%`
                        - **Hiring Verdict:** `{item.get('decision', 'N/A')}`
                        """
                    )

            render_html("<div style='height: 8px;'></div>")
            if st.button("Clear History Vault", width="stretch"):
                clear_history()
                st.rerun()
        else:
            st.info("No saved audit records yet.")

    render_html("<div style='height: 22px;'></div>")
    if st.button("Start New Audit", width="stretch"):
        reset_analysis()
        st.rerun()

# ==========================================
# Footer
# ==========================================

render_footer()
