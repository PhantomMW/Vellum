import streamlit as st
from src.core.utils import render_html, escape_html, format_html_text
from src.ui.components.icons import svg_icon
from src.services.interview_coach import evaluate_interview_answer


def render_interview(result, job_title="", resume_text=""):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">Interview Simulator</div>
            <h3 style="font-size: 22px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Interactive Mock Interview Lab</h3>
        </div>
        """
    )

    questions = result.get("interview_questions") or []

    if not questions:
        st.info("No interview questions were generated for this audit.")
        return

    if "interview_evals" not in st.session_state:
        st.session_state.interview_evals = {}
    if "interview_answers" not in st.session_state:
        st.session_state.interview_answers = {}

    q_labels = [
        f"Q{idx:02d} — {q[:72]}{'...' if len(q) > 72 else ''}"
        for idx, q in enumerate(questions, start=1)
    ]

    selected_idx = st.selectbox(
        "Choose a question to practice",
        range(len(questions)),
        format_func=lambda i: q_labels[i],
        key="interview_selected_q",
    )

    active_question = questions[selected_idx]

    render_html(
        f"""
        <div class="studio-card" style="padding: 20px 24px; margin: 10px 0 14px 0; border-left: 3px solid #D8B46C;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 8px;">
                Question {selected_idx + 1:02d} of {len(questions):02d}
            </div>
            <div style="font-size: 15.5px; font-weight: 500; line-height: 1.65; color: #F4F4F5;">
                {format_html_text(active_question)}
            </div>
        </div>
        """
    )

    if not resume_text:
        st.info("Upload or paste your resume in Document Intake to enable AI answer coaching for this snapshot.")

    answer_widget_key = f"practice_answer_{selected_idx}"
    if answer_widget_key not in st.session_state:
        st.session_state[answer_widget_key] = st.session_state.interview_answers.get(selected_idx, "")

    def _sync_answer(idx=selected_idx, wkey=answer_widget_key):
        st.session_state.interview_answers[idx] = st.session_state.get(wkey, "")

    user_answer = st.text_area(
        "Your Practice Answer (STAR Method: Situation, Task, Action, Result)",
        height=165,
        key=answer_widget_key,
        on_change=_sync_answer,
        placeholder="Type how you would answer this in a real interview, including specific metrics and trade-offs...",
    )
    st.session_state.interview_answers[selected_idx] = user_answer

    eval_btn = st.button("Evaluate My Answer  →", type="primary", width="stretch", key=f"eval_q_{selected_idx}")

    if eval_btn:
        if not user_answer.strip():
            st.warning("Write a practice response before evaluating.")
        else:
            with st.spinner("Scoring answer on technical depth and STAR clarity..."):
                feedback = evaluate_interview_answer(
                    question=active_question,
                    user_answer=user_answer.strip(),
                    job_title=job_title,
                    resume_text=resume_text,
                )
            if feedback.get("_error"):
                st.error(feedback.get("_error_message", "Could not evaluate answer."))
                if "quota" in str(feedback.get("_error_message", "")).lower():
                    st.session_state["show_api_override"] = True
            else:
                st.session_state.interview_evals[selected_idx] = feedback

    feedback = st.session_state.interview_evals.get(selected_idx)
    if feedback and not feedback.get("_error"):
        score = feedback.get("score", 0)
        score_color = "#34D399" if score >= 8 else ("#D8B46C" if score >= 6 else "#F87171")
        verdict = escape_html(feedback.get("verdict", "Evaluated"))

        worked_html = "".join(
            f'<div style="display:flex; gap:8px; margin-bottom:6px; font-size:13px; color:#E4E4E7;">'
            f'<span style="padding-top:2px;">{svg_icon("check", 14, "#34D399")}</span>'
            f'<span>{format_html_text(w)}</span></div>'
            for w in (feedback.get("what_worked") or [])
        ) or '<div style="font-size:13px; color:#71717A;">—</div>'

        improve_html = "".join(
            f'<div style="display:flex; gap:8px; margin-bottom:6px; font-size:13px; color:#E4E4E7;">'
            f'<span style="padding-top:2px;">{svg_icon("alert", 14, "#F87171")}</span>'
            f'<span>{format_html_text(w)}</span></div>'
            for w in (feedback.get("what_to_improve") or [])
        ) or '<div style="font-size:13px; color:#71717A;">—</div>'

        render_html(
            f"""
            <div class="studio-card" style="padding: 22px 24px; margin-top: 14px;">
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; padding-bottom: 14px; border-bottom: 1px solid rgba(255,255,255,0.07); margin-bottom: 14px;">
                    <div>
                        <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase;">Answer Evaluation</div>
                        <div style="font-size: 16px; font-weight: 600; color: #F4F4F5; margin-top: 2px;">{verdict}</div>
                    </div>
                    <span class="mono-label" style="font-size: 20px; font-weight: 600; color: {score_color}; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.1); padding: 5px 14px; border-radius: 10px;">
                        {score} / 10
                    </span>
                </div>

                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-bottom: 14px;">
                    <div style="padding: 12px 14px; background: rgba(52,211,153,0.05); border: 1px solid rgba(52,211,153,0.16); border-radius: 10px;">
                        <div class="mono-label" style="font-size: 10px; color: #34D399; text-transform: uppercase; margin-bottom: 8px;">What Worked</div>
                        {worked_html}
                    </div>
                    <div style="padding: 12px 14px; background: rgba(248,113,113,0.05); border: 1px solid rgba(248,113,113,0.16); border-radius: 10px;">
                        <div class="mono-label" style="font-size: 10px; color: #F87171; text-transform: uppercase; margin-bottom: 8px;">How to Elevate</div>
                        {improve_html}
                    </div>
                </div>

                <div style="padding: 14px 16px; background: rgba(216,180,108,0.06); border: 1px solid rgba(216,180,108,0.24); border-radius: 10px;">
                    <div class="mono-label" style="font-size: 10px; color: #D8B46C; text-transform: uppercase; margin-bottom: 6px;">Stronger STAR Model Answer</div>
                    <div style="font-size: 13.5px; line-height: 1.7; color: #E4E4E7;">
                        {format_html_text(feedback.get("model_answer", ""))}
                    </div>
                </div>
            </div>
            """
        )

    st.divider()
    with st.expander(f"All {len(questions)} Predicted Questions", expanded=False):
        for idx, q in enumerate(questions, start=1):
            ev = st.session_state.interview_evals.get(idx - 1)
            done_badge = f" · {ev.get('score')}/10" if (ev and not ev.get("_error")) else ""
            render_html(
                f"""
                <div style="padding: 9px 12px; border-bottom: 1px solid rgba(255,255,255,0.06); font-size: 13.5px; color: #D4D4D8;">
                    <span class="mono-label" style="font-size: 11px; color: #D8B46C; margin-right: 8px;">Q{idx:02d}{done_badge}</span>
                    {format_html_text(q)}
                </div>
                """
            )
