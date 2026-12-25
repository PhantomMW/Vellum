import io
import re
import zipfile
from xml.sax.saxutils import escape as xml_escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

from utils import safe_int, compute_overall_score, slugify_filename

# Vellum Editorial Print Palette (Charcoal + Champagne Gold + Warm Vellum Paper)
CHARCOAL = colors.HexColor("#18181B")
SLATE = colors.HexColor("#52525B")
GOLD = colors.HexColor("#9A7432")
GOLD_LIGHT = colors.HexColor("#D8B46C")
VELLUM_TINT = colors.HexColor("#F8F6F1")
ROW_ALT = colors.HexColor("#FAFAF9")
HAIRLINE = colors.HexColor("#E4E4E7")


def _safe_paragraph_text(text, allow_markdown=False):
    if text is None:
        return ""
    escaped = xml_escape(str(text))
    if allow_markdown:
        escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
        escaped = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", escaped)
        escaped = re.sub(r"`([^`]+)`", r"<font face='Courier'>\1</font>", escaped)
    return escaped.replace("\n", "<br/>")


def _build_styles():
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "VellumTitle",
        parent=styles["Heading1"],
        alignment=TA_CENTER,
        textColor=CHARCOAL,
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        spaceAfter=4,
    )

    resume_name_style = ParagraphStyle(
        "ResumeName",
        parent=styles["Heading1"],
        alignment=TA_LEFT,
        textColor=CHARCOAL,
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        spaceAfter=3,
    )

    subtitle_style = ParagraphStyle(
        "VellumSubtitle",
        parent=styles["BodyText"],
        alignment=TA_CENTER,
        textColor=SLATE,
        fontSize=10,
        spaceAfter=12,
    )

    heading_style = ParagraphStyle(
        "VellumHeading",
        parent=styles["Heading2"],
        textColor=GOLD,
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        spaceBefore=12,
        spaceAfter=5,
    )

    subheading_style = ParagraphStyle(
        "VellumSubheading",
        parent=styles["Heading3"],
        textColor=CHARCOAL,
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        spaceBefore=7,
        spaceAfter=3,
    )

    body_style = ParagraphStyle(
        "VellumBody",
        parent=styles["BodyText"],
        textColor=CHARCOAL,
        fontSize=9.8,
        leading=14,
        spaceAfter=4,
    )

    table_cell_style = ParagraphStyle(
        "VellumTableCell",
        parent=body_style,
        alignment=TA_CENTER,
        fontSize=9,
        leading=11,
        spaceAfter=0,
    )

    bullet_style = ParagraphStyle(
        "VellumBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=3.5,
    )

    return (
        title_style,
        resume_name_style,
        subtitle_style,
        heading_style,
        subheading_style,
        body_style,
        table_cell_style,
        bullet_style,
    )


def generate_pdf(result, job_title):
    """
    Generate the Executive Audit PDF in Vellum's Charcoal & Champagne editorial palette.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=46,
        bottomMargin=46,
        title=f"Vellum Executive Audit - {job_title}",
    )

    title_style, _, subtitle_style, heading_style, _, body_style, table_cell_style, bullet_style = _build_styles()
    story = []

    story.append(Paragraph("VELLUM — EXECUTIVE RESUME AUDIT", title_style))
    story.append(
        Paragraph(
            f"Target Position: <b>{_safe_paragraph_text(job_title)}</b>",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.2, color=GOLD_LIGHT))
    story.append(Spacer(1, 14))

    ats = safe_int(result.get("ats_score", 0))
    resume = safe_int(result.get("resume_score", 0))
    job_match = safe_int(result.get("job_match", 0))
    grammar = safe_int(result.get("grammar_score", 0))
    formatting = safe_int(result.get("formatting_score", 0))
    keywords = safe_int(result.get("keyword_score", 0))
    overall = compute_overall_score(result)
    decision_cell = Paragraph(
        f"<b>{_safe_paragraph_text(result.get('hiring_decision') or 'N/A')}</b>",
        table_cell_style,
    )

    score_data = [
        ["Evaluation Vector", "Score", "Evaluation Vector", "Score"],
        ["ATS Compatibility", f"{ats}/100", "Grammar & Clarity", f"{grammar}/100"],
        ["Resume Quality", f"{resume}/100", "Structure & Format", f"{formatting}/100"],
        ["Job Match", f"{job_match}/100", "Keyword Density", f"{keywords}/100"],
        ["Overall Benchmark", f"{overall}/100", "Hiring Verdict", decision_cell],
    ]

    score_table = Table(score_data, colWidths=[145, 85, 145, 135])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), CHARCOAL),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#F4EFE6")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("ALIGN", (3, 0), (3, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 1), (-1, -2), ROW_ALT),
                ("BACKGROUND", (0, -1), (-1, -1), VELLUM_TINT),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, HAIRLINE),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(score_table)
    story.append(Spacer(1, 14))

    career_level = _safe_paragraph_text(result.get("career_level") or "Not Available")
    industry_fit = _safe_paragraph_text(result.get("industry_fit") or "Not Available")
    hiring_reason = _safe_paragraph_text(result.get("hiring_reason") or "")

    story.append(
        Paragraph(
            f"<b>Career Level:</b> {career_level} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Industry Fit:</b> {industry_fit}",
            body_style,
        )
    )
    if hiring_reason:
        story.append(Paragraph(f"<b>Hiring Rationale:</b> {hiring_reason}", body_style))

    summary_text = result.get("summary") or ""
    if summary_text:
        story.append(Paragraph("EXECUTIVE SYNOPSIS", heading_style))
        story.append(Paragraph(_safe_paragraph_text(summary_text, allow_markdown=True), body_style))

    skill_groups = [
        ("Technical Skills", "hard_skills"),
        ("Leadership & Soft Skills", "soft_skills"),
        ("Verified Matches", "matched_skills"),
        ("Missing Requirements", "missing_skills"),
    ]
    non_empty_skills = [
        (label, result.get(key) or [])
        for label, key in skill_groups
        if isinstance(result.get(key), list) and len(result.get(key) or []) > 0
    ]
    if non_empty_skills:
        story.append(Paragraph("SKILLS MATRIX", heading_style))
        for label, items in non_empty_skills:
            joined = ", ".join(_safe_paragraph_text(item) for item in items)
            story.append(Paragraph(f"<b>{label}:</b> {joined}", body_style))

    list_sections = [
        ("KEY STRENGTHS", "strengths"),
        ("CRITICAL GAPS", "weaknesses"),
        ("PRIORITY ACTION PLAN", "improvements"),
        ("TARGETED INTERVIEW QUESTIONS", "interview_questions"),
    ]
    for section_title, key in list_sections:
        values = result.get(key) or []
        if isinstance(values, list) and values:
            story.append(Paragraph(section_title, heading_style))
            for item in values:
                story.append(
                    Paragraph(f"&bull; {_safe_paragraph_text(item, allow_markdown=True)}", bullet_style)
                )

    review_sections = [
        ("EXPERIENCE REVIEW", "experience_review"),
        ("EDUCATION REVIEW", "education_review"),
        ("PROJECTS REVIEW", "projects_review"),
        ("CERTIFICATIONS REVIEW", "certifications_review"),
        ("STRATEGIC RECOMMENDATION", "overall_recommendation"),
    ]
    for section_title, key in review_sections:
        value = result.get(key) or ""
        if value and str(value).strip():
            story.append(Paragraph(section_title, heading_style))
            story.append(Paragraph(_safe_paragraph_text(value, allow_markdown=True), body_style))

    doc.build(story)
    return buffer.getvalue()


def generate_cover_letter_pdf(letter_text):
    """
    Clean recruiter-ready Cover Letter PDF (no awkward internal banner header).
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=60,
        rightMargin=60,
        topMargin=56,
        bottomMargin=56,
        title="Vellum Cover Letter",
    )

    _, _, _, _, _, body_style, _, _ = _build_styles()
    story = [
        HRFlowable(width="100%", thickness=1.5, color=GOLD_LIGHT),
        Spacer(1, 18),
    ]

    for line in str(letter_text or "").split("\n"):
        if line.strip():
            story.append(Paragraph(_safe_paragraph_text(line.strip(), allow_markdown=True), body_style))
            story.append(Spacer(1, 6))

    doc.build(story)
    return buffer.getvalue()


def generate_rewritten_resume_pdf(resume_text):
    """
    Clean recruiter-ready ATS Resume PDF with proper # / ## / ### hierarchy and zero boilerplate banners.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=44,
        bottomMargin=44,
        title="Vellum ATS-Optimized Resume",
    )

    _, resume_name_style, _, heading_style, subheading_style, body_style, _, bullet_style = _build_styles()
    story = []

    for raw_line in str(resume_text or "").split("\n"):
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 4))
            continue

        if line.startswith("### "):
            story.append(Paragraph(_safe_paragraph_text(line[4:].strip(), allow_markdown=True), subheading_style))
        elif line.startswith("## "):
            story.append(Paragraph(_safe_paragraph_text(line[3:].strip().upper(), allow_markdown=True), heading_style))
            story.append(HRFlowable(width="100%", thickness=0.6, color=HAIRLINE))
            story.append(Spacer(1, 4))
        elif line.startswith("# "):
            story.append(Paragraph(_safe_paragraph_text(line[2:].strip(), allow_markdown=True), resume_name_style))
        elif line.startswith(("- ", "* ", "• ")):
            clean_item = line[2:].strip()
            story.append(Paragraph(f"&bull; {_safe_paragraph_text(clean_item, allow_markdown=True)}", bullet_style))
        else:
            story.append(Paragraph(_safe_paragraph_text(line, allow_markdown=True), body_style))

    if not story:
        story.append(Paragraph("Resume content unavailable.", body_style))

    doc.build(story)
    return buffer.getvalue()


def generate_interview_prep_pdf(result, job_title, answers=None, evals=None):
    """
    Export a printable Interview Prep Sheet containing all questions, practiced answers, scores, and STAR model answers.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=46,
        bottomMargin=46,
        title=f"Vellum Interview Prep - {job_title}",
    )

    title_style, _, subtitle_style, heading_style, subheading_style, body_style, _, bullet_style = _build_styles()
    story = [
        Paragraph("VELLUM — INTERVIEW PREP DOSSIER", title_style),
        Paragraph(f"Target Role: <b>{_safe_paragraph_text(job_title)}</b>", subtitle_style),
        HRFlowable(width="100%", thickness=1.2, color=GOLD_LIGHT),
        Spacer(1, 14),
    ]

    questions = result.get("interview_questions") or []
    answers = answers or {}
    evals = evals or {}

    for idx, question in enumerate(questions):
        ev = evals.get(idx)
        score_tag = f"  —  Score: {ev.get('score')}/10" if (isinstance(ev, dict) and not ev.get("_error")) else ""
        story.append(Paragraph(f"QUESTION {idx + 1:02d}{score_tag}", heading_style))
        story.append(Paragraph(f"<b>{_safe_paragraph_text(question)}</b>", body_style))

        user_ans = str(answers.get(idx) or "").strip()
        if user_ans:
            story.append(Paragraph("Your Practice Answer:", subheading_style))
            story.append(Paragraph(_safe_paragraph_text(user_ans), body_style))

        if isinstance(ev, dict) and not ev.get("_error"):
            if ev.get("what_to_improve"):
                story.append(Paragraph("Coaching Notes:", subheading_style))
                for tip in ev.get("what_to_improve") or []:
                    story.append(Paragraph(f"&bull; {_safe_paragraph_text(tip)}", bullet_style))
            if ev.get("model_answer"):
                story.append(Paragraph("Stronger STAR Model Answer:", subheading_style))
                story.append(Paragraph(_safe_paragraph_text(ev.get("model_answer")), body_style))

        story.append(Spacer(1, 8))

    doc.build(story)
    return buffer.getvalue()


def build_career_kit_zip(
    result,
    job_title,
    cover_letter="",
    rewritten_resume="",
    linkedin_summary="",
    career=None,
    interview_answers=None,
    interview_evals=None,
):
    """
    Bundle all generated career deliverables into a single in-memory ZIP archive.
    """
    slug = slugify_filename(job_title, fallback="Career_Kit")
    buf = io.BytesIO()

    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"01_Executive_Audit_{slug}.pdf", generate_pdf(result, job_title))
        zf.writestr(
            f"02_Interview_Prep_{slug}.pdf",
            generate_interview_prep_pdf(result, job_title, interview_answers, interview_evals),
        )

        if cover_letter and not cover_letter.startswith("⚠️"):
            zf.writestr(f"03_Cover_Letter_{slug}.pdf", generate_cover_letter_pdf(cover_letter))
            zf.writestr(f"03_Cover_Letter_{slug}.txt", cover_letter)

        if rewritten_resume and not rewritten_resume.startswith("⚠️"):
            zf.writestr(f"04_Optimized_Resume_{slug}.pdf", generate_rewritten_resume_pdf(rewritten_resume))
            zf.writestr(f"04_Optimized_Resume_{slug}.md", rewritten_resume)

        if linkedin_summary and not linkedin_summary.startswith("⚠️"):
            zf.writestr(f"05_LinkedIn_About_{slug}.txt", linkedin_summary)

        if isinstance(career, dict) and not career.get("_error"):
            lines = [
                f"# Career Roadmap — {job_title}",
                "",
                f"- **Current Standing:** {career.get('career_level', 'N/A')}",
                f"- **Next Milestone:** {career.get('next_role', 'N/A')}",
                "",
                "## Priority Skills to Master",
                *[f"- {s}" for s in (career.get("skills_to_learn") or [])],
                "",
                "## Recommended Certifications",
                *[f"- {c}" for c in (career.get("recommended_certifications") or [])],
                "",
                "## Execution Roadmap",
                *[f"{i}. {step}" for i, step in enumerate(career.get("learning_roadmap") or [], start=1)],
                "",
                "## Advisor Note",
                str(career.get("career_advice") or ""),
            ]
            zf.writestr(f"06_Career_Roadmap_{slug}.md", "\n".join(lines))

    return buf.getvalue()
