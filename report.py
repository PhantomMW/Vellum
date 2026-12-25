import io
import re
from xml.sax.saxutils import escape as xml_escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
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

from utils import safe_int


def _safe_paragraph_text(text, allow_markdown_bold=False):
    if text is None:
        return ""
    escaped = xml_escape(str(text))
    if allow_markdown_bold:
        escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    return escaped.replace("\n", "<br/>")


def _build_styles():
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ExecutiveTitle",
        parent=styles["Heading1"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1E1B4B"),
        fontSize=20,
        leading=24,
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "ExecutiveSubtitle",
        parent=styles["BodyText"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#475569"),
        fontSize=10,
        spaceAfter=14,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#3730A3"),
        fontSize=13,
        leading=16,
        spaceBefore=12,
        spaceAfter=6,
    )

    body_style = ParagraphStyle(
        "CleanBody",
        parent=styles["BodyText"],
        textColor=colors.HexColor("#1E293B"),
        fontSize=10,
        leading=14,
        spaceAfter=5,
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=body_style,
        alignment=TA_CENTER,
        fontSize=9,
        leading=11,
        spaceAfter=0,
    )

    bullet_style = ParagraphStyle(
        "CleanBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=4,
    )

    return title_style, subtitle_style, heading_style, body_style, table_cell_style, bullet_style


def generate_pdf(result, job_title):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=48,
        bottomMargin=48,
        title=f"Vellum Executive Report - {job_title}",
    )

    title_style, subtitle_style, heading_style, body_style, table_cell_style, bullet_style = _build_styles()
    story = []

    story.append(Paragraph("Vellum — Executive Resume Audit", title_style))
    story.append(
        Paragraph(
            f"Target Position: <b>{_safe_paragraph_text(job_title)}</b>",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1")))
    story.append(Spacer(1, 14))

    ats = safe_int(result.get("ats_score", 0))
    resume = safe_int(result.get("resume_score", 0))
    job_match = safe_int(result.get("job_match", 0))
    grammar = safe_int(result.get("grammar_score", 0))
    formatting = safe_int(result.get("formatting_score", 0))
    keywords = safe_int(result.get("keyword_score", 0))
    overall = round((ats + resume + job_match + grammar + formatting + keywords) / 6)
    decision_cell = Paragraph(
        f"<b>{_safe_paragraph_text(result.get('hiring_decision') or 'N/A')}</b>",
        table_cell_style,
    )

    score_data = [
        ["Metric", "Score", "Metric", "Score"],
        ["ATS Compatibility", f"{ats}/100", "Grammar & Tone", f"{grammar}/100"],
        ["Resume Quality", f"{resume}/100", "Formatting & Layout", f"{formatting}/100"],
        ["Job Match", f"{job_match}/100", "Keyword Density", f"{keywords}/100"],
        ["Overall Benchmark", f"{overall}/100", "Hiring Decision", decision_cell],
    ]

    score_table = Table(score_data, colWidths=[145, 85, 145, 135])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3730A3")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("ALIGN", (3, 0), (3, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 1), (-1, -2), colors.HexColor("#F8FAFC")),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EEF2FF")),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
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
        story.append(Paragraph("Professional Summary", heading_style))
        story.append(Paragraph(_safe_paragraph_text(summary_text, allow_markdown_bold=True), body_style))

    skill_groups = [
        ("Hard Skills", "hard_skills"),
        ("Soft Skills", "soft_skills"),
        ("Matched Skills", "matched_skills"),
        ("Missing Skills", "missing_skills"),
    ]
    non_empty_skills = [
        (label, result.get(key) or [])
        for label, key in skill_groups
        if isinstance(result.get(key), list) and len(result.get(key) or []) > 0
    ]
    if non_empty_skills:
        story.append(Paragraph("Skills Matrix", heading_style))
        for label, items in non_empty_skills:
            joined = ", ".join(_safe_paragraph_text(item) for item in items)
            story.append(Paragraph(f"<b>{label}:</b> {joined}", body_style))

    list_sections = [
        ("Key Strengths", "strengths"),
        ("Areas for Improvement", "weaknesses"),
        ("Actionable Recommendations", "improvements"),
        ("Targeted Interview Questions", "interview_questions"),
    ]
    for section_title, key in list_sections:
        values = result.get(key) or []
        if isinstance(values, list) and values:
            story.append(Paragraph(section_title, heading_style))
            for item in values:
                story.append(
                    Paragraph(f"&bull; {_safe_paragraph_text(item, allow_markdown_bold=True)}", bullet_style)
                )

    review_sections = [
        ("Experience Review", "experience_review"),
        ("Education Review", "education_review"),
        ("Projects Review", "projects_review"),
        ("Certifications Review", "certifications_review"),
        ("Overall Recommendation", "overall_recommendation"),
    ]
    for section_title, key in review_sections:
        value = result.get(key) or ""
        if value and str(value).strip():
            story.append(Paragraph(section_title, heading_style))
            story.append(Paragraph(_safe_paragraph_text(value, allow_markdown_bold=True), body_style))

    doc.build(story)
    return buffer.getvalue()


def generate_cover_letter_pdf(letter_text):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
        title="Vellum Cover Letter",
    )

    title_style, _, _, body_style, _, _ = _build_styles()
    story = [
        Paragraph("Cover Letter", title_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1")),
        Spacer(1, 16),
    ]

    for line in str(letter_text or "").split("\n"):
        if line.strip():
            story.append(Paragraph(_safe_paragraph_text(line.strip(), allow_markdown_bold=True), body_style))
            story.append(Spacer(1, 6))

    doc.build(story)
    return buffer.getvalue()


def generate_rewritten_resume_pdf(resume_text):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=48,
        bottomMargin=48,
        title="Vellum ATS-Optimized Resume",
    )

    title_style, _, heading_style, body_style, _, bullet_style = _build_styles()
    story = [
        Paragraph("ATS-Optimized Resume", title_style),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1")),
        Spacer(1, 14),
    ]

    for raw_line in str(resume_text or "").split("\n"):
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 4))
            continue

        if line.startswith("#"):
            clean_heading = line.lstrip("#").strip()
            story.append(Paragraph(_safe_paragraph_text(clean_heading, allow_markdown_bold=True), heading_style))
        elif line.startswith(("- ", "* ", "• ")):
            clean_item = line[2:].strip()
            story.append(Paragraph(f"&bull; {_safe_paragraph_text(clean_item, allow_markdown_bold=True)}", bullet_style))
        else:
            story.append(Paragraph(_safe_paragraph_text(line, allow_markdown_bold=True), body_style))

    doc.build(story)
    return buffer.getvalue()
