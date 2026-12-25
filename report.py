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


def _safe_paragraph_text(text, allow_markdown_bold=False):
    """
    Escape XML special characters (&, <, >) so ReportLab Paragraph never crashes.
    Optionally converts **bold** markdown markers to <b>...</b> safely.
    """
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

    bullet_style = ParagraphStyle(
        "CleanBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=4,
    )

    return title_style, subtitle_style, heading_style, body_style, bullet_style


def generate_pdf(result, job_title):
    """
    Generate the Executive Resume Analysis PDF report in-memory and return raw bytes.
    Thread-safe and multi-user safe (no files written to disk).
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=48,
        bottomMargin=48,
        title=f"ResumeAI Pro Report - {job_title}",
    )

    title_style, subtitle_style, heading_style, body_style, bullet_style = _build_styles()
    story = []

    story.append(Paragraph("ResumeAI Pro - Executive Audit Report", title_style))
    story.append(
        Paragraph(
            f"Target Position: <b>{_safe_paragraph_text(job_title)}</b>",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1")))
    story.append(Spacer(1, 14))

    # Score Summary Table
    ats = result.get("ats_score", 0)
    resume = result.get("resume_score", 0)
    job_match = result.get("job_match", 0)
    grammar = result.get("grammar_score", 0)
    formatting = result.get("formatting_score", 0)
    keywords = result.get("keyword_score", 0)
    overall = round((ats + resume + job_match + grammar + formatting + keywords) / 6)

    score_data = [
        ["Metric", "Score", "Metric", "Score"],
        ["ATS Compatibility", f"{ats}/100", "Grammar & Tone", f"{grammar}/100"],
        ["Resume Quality", f"{resume}/100", "Formatting & Layout", f"{formatting}/100"],
        ["Job Match", f"{job_match}/100", "Keyword Density", f"{keywords}/100"],
        ["Overall Benchmark", f"{overall}/100", "Hiring Decision", str(result.get("hiring_decision", "N/A"))],
    ]

    score_table = Table(score_data, colWidths=[150, 90, 150, 120])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3730A3")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("ALIGN", (3, 0), (3, -1), "CENTER"),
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

    # Profile Metadata
    career_level = _safe_paragraph_text(result.get("career_level", "Not Available"))
    industry_fit = _safe_paragraph_text(result.get("industry_fit", "Not Available"))
    hiring_reason = _safe_paragraph_text(result.get("hiring_reason", ""))

    story.append(
        Paragraph(
            f"<b>Career Level:</b> {career_level} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Industry Fit:</b> {industry_fit}",
            body_style,
        )
    )
    if hiring_reason:
        story.append(Paragraph(f"<b>Hiring Rationale:</b> {hiring_reason}", body_style))

    # Professional Summary
    summary_text = result.get("summary", "")
    if summary_text:
        story.append(Paragraph("Professional Summary", heading_style))
        story.append(Paragraph(_safe_paragraph_text(summary_text, allow_markdown_bold=True), body_style))

    # Skills Overview
    skill_groups = [
        ("Hard Skills", "hard_skills"),
        ("Soft Skills", "soft_skills"),
        ("Matched Skills", "matched_skills"),
        ("Missing Skills", "missing_skills"),
    ]
    story.append(Paragraph("Skills Matrix", heading_style))
    for label, key in skill_groups:
        items = result.get(key, [])
        if isinstance(items, list) and items:
            joined = ", ".join(_safe_paragraph_text(item) for item in items)
            story.append(Paragraph(f"<b>{label}:</b> {joined}", body_style))

    # List Sections
    list_sections = [
        ("Key Strengths", "strengths"),
        ("Areas for Improvement", "weaknesses"),
        ("Actionable Recommendations", "improvements"),
        ("Targeted Interview Questions", "interview_questions"),
    ]
    for section_title, key in list_sections:
        values = result.get(key, [])
        if isinstance(values, list) and values:
            story.append(Paragraph(section_title, heading_style))
            for item in values:
                story.append(
                    Paragraph(f"&bull; {_safe_paragraph_text(item, allow_markdown_bold=True)}", bullet_style)
                )

    # Detailed Text Reviews
    review_sections = [
        ("Experience Review", "experience_review"),
        ("Education Review", "education_review"),
        ("Projects Review", "projects_review"),
        ("Certifications Review", "certifications_review"),
        ("Overall Recommendation", "overall_recommendation"),
    ]
    for section_title, key in review_sections:
        value = result.get(key, "")
        if value and str(value).strip():
            story.append(Paragraph(section_title, heading_style))
            story.append(Paragraph(_safe_paragraph_text(value, allow_markdown_bold=True), body_style))

    doc.build(story)
    return buffer.getvalue()


def generate_cover_letter_pdf(letter_text):
    """
    Generate a clean Cover Letter PDF in-memory and return raw bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
        title="AI Generated Cover Letter",
    )

    title_style, _, _, body_style, _ = _build_styles()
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
    """
    Generate an ATS-friendly Rewritten Resume PDF in-memory and return raw bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=48,
        bottomMargin=48,
        title="ATS Optimized Resume",
    )

    title_style, _, heading_style, body_style, bullet_style = _build_styles()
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

        # Convert markdown headings (# / ## / ###) cleanly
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
