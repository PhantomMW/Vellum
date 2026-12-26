import io
import os
import re
import textwrap
import zipfile
from xml.sax.saxutils import escape as xml_escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

from src.core.utils import safe_int, compute_overall_score, slugify_filename

try:
    import arabic_reshaper
    from bidi.algorithm import get_display as _bidi_get_display
    _ARABIC_SHAPING_AVAILABLE = True
except Exception:
    arabic_reshaper = None
    _bidi_get_display = None
    _ARABIC_SHAPING_AVAILABLE = False


# Vellum Editorial Print Palette (Charcoal + Champagne Gold + Warm Vellum Paper)
CHARCOAL = colors.HexColor("#18181B")
SLATE = colors.HexColor("#52525B")
GOLD = colors.HexColor("#9A7432")
GOLD_LIGHT = colors.HexColor("#D8B46C")
VELLUM_TINT = colors.HexColor("#F8F6F1")
ROW_ALT = colors.HexColor("#FAFAF9")
HAIRLINE = colors.HexColor("#E4E4E7")

_ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
_FONTS_INITIALIZED = False
FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_ITALIC = "Helvetica-Oblique"
FONT_BOLD_ITALIC = "Helvetica-BoldOblique"
FONT_MONO = "Courier"


def _find_font_file(filename):
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    candidates = [
        os.path.join(project_root, "assets", "fonts", filename),
        os.path.join("/usr/share/fonts/truetype/dejavu", filename),
        os.path.join("/usr/share/fonts/dejavu", filename),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def _ensure_unicode_fonts():
    """
    Register bundled DejaVuSans Unicode fonts (supporting Latin, Arabic, Cyrillic, Greek, symbols)
    once per process. Falls back gracefully to Helvetica if font files are unavailable.
    """
    global _FONTS_INITIALIZED, FONT_REGULAR, FONT_BOLD, FONT_ITALIC, FONT_BOLD_ITALIC, FONT_MONO
    if _FONTS_INITIALIZED:
        return

    regular_path = _find_font_file("DejaVuSans.ttf")
    bold_path = _find_font_file("DejaVuSans-Bold.ttf")
    italic_path = _find_font_file("DejaVuSans-Oblique.ttf")
    bold_italic_path = _find_font_file("DejaVuSans-BoldOblique.ttf")
    mono_path = _find_font_file("DejaVuSansMono.ttf")

    try:
        if regular_path:
            pdfmetrics.registerFont(TTFont("VellumSans", regular_path))
            FONT_REGULAR = "VellumSans"

            if bold_path:
                pdfmetrics.registerFont(TTFont("VellumSans-Bold", bold_path))
                FONT_BOLD = "VellumSans-Bold"
            else:
                FONT_BOLD = FONT_REGULAR

            if italic_path:
                pdfmetrics.registerFont(TTFont("VellumSans-Italic", italic_path))
                FONT_ITALIC = "VellumSans-Italic"
            else:
                FONT_ITALIC = FONT_REGULAR

            if bold_italic_path:
                pdfmetrics.registerFont(TTFont("VellumSans-BoldItalic", bold_italic_path))
                FONT_BOLD_ITALIC = "VellumSans-BoldItalic"
            else:
                FONT_BOLD_ITALIC = FONT_BOLD

            pdfmetrics.registerFontFamily(
                "VellumSans",
                normal=FONT_REGULAR,
                bold=FONT_BOLD,
                italic=FONT_ITALIC,
                boldItalic=FONT_BOLD_ITALIC,
            )

        if mono_path:
            pdfmetrics.registerFont(TTFont("VellumMono", mono_path))
            FONT_MONO = "VellumMono"
    except Exception:
        # Preserve Helvetica fallback if font loading fails unexpectedly
        FONT_REGULAR = "Helvetica"
        FONT_BOLD = "Helvetica-Bold"
        FONT_ITALIC = "Helvetica-Oblique"
        FONT_BOLD_ITALIC = "Helvetica-BoldOblique"
        FONT_MONO = "Courier"
    finally:
        _FONTS_INITIALIZED = True


def _has_arabic(text):
    return bool(_ARABIC_CHAR_RE.search(str(text or "")))


def _is_mostly_arabic(text):
    s = str(text or "")
    arabic_chars = len(_ARABIC_CHAR_RE.findall(s))
    if arabic_chars == 0:
        return False
    latin_chars = len(re.findall(r"[A-Za-z]", s))
    return arabic_chars >= latin_chars


def _shape_rtl_line(line, rtl_base=False):
    """
    Reshape Arabic ligatures and apply BiDi visual ordering for ReportLab output.
    """
    if not line or not _has_arabic(line) or not _ARABIC_SHAPING_AVAILABLE:
        return line
    try:
        reshaped = arabic_reshaper.reshape(line)
        if rtl_base:
            return _bidi_get_display(reshaped, base_dir="R")
        return _bidi_get_display(reshaped)
    except Exception:
        return line


def _safe_paragraph_text(text, allow_markdown=False, arabic_wrap_width=76):
    """
    Escape XML safely, apply inline markdown for LTR lines, and perform Arabic RTL shaping
    with logical line pre-wrapping so multi-line Arabic paragraphs read top-to-bottom, right-to-left.
    """
    _ensure_unicode_fonts()
    if text is None:
        return ""

    raw_lines = str(text).split("\n")
    formatted_lines = []

    for raw_line in raw_lines:
        if _has_arabic(raw_line):
            clean_line = raw_line
            if allow_markdown:
                clean_line = re.sub(r"\*\*(.+?)\*\*", r"\1", clean_line)
                clean_line = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"\1", clean_line)
                clean_line = re.sub(r"`([^`]+)`", r"\1", clean_line)
            rtl_base = _is_mostly_arabic(clean_line)
            wrapped = textwrap.wrap(clean_line, width=arabic_wrap_width) or [""]
            for seg in wrapped:
                shaped = _shape_rtl_line(seg, rtl_base=rtl_base)
                formatted_lines.append(xml_escape(shaped))
        else:
            escaped = xml_escape(raw_line)
            if allow_markdown:
                escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
                escaped = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", escaped)
                escaped = re.sub(r"`([^`]+)`", rf"<font face='{FONT_MONO}'>\1</font>", escaped)
            formatted_lines.append(escaped)

    return "<br/>".join(formatted_lines)


def _build_styles():
    _ensure_unicode_fonts()
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "VellumTitle",
        parent=styles["Heading1"],
        alignment=TA_CENTER,
        textColor=CHARCOAL,
        fontName=FONT_BOLD,
        fontSize=18,
        leading=23,
        spaceAfter=4,
    )

    resume_name_style = ParagraphStyle(
        "ResumeName",
        parent=styles["Heading1"],
        alignment=TA_LEFT,
        textColor=CHARCOAL,
        fontName=FONT_BOLD,
        fontSize=17,
        leading=22,
        spaceAfter=3,
    )

    resume_name_rtl = ParagraphStyle(
        "ResumeNameRTL",
        parent=resume_name_style,
        alignment=TA_RIGHT,
    )

    subtitle_style = ParagraphStyle(
        "VellumSubtitle",
        parent=styles["BodyText"],
        alignment=TA_CENTER,
        textColor=SLATE,
        fontName=FONT_REGULAR,
        fontSize=10,
        leading=14,
        spaceAfter=12,
    )

    heading_style = ParagraphStyle(
        "VellumHeading",
        parent=styles["Heading2"],
        textColor=GOLD,
        fontName=FONT_BOLD,
        fontSize=11,
        leading=15,
        spaceBefore=12,
        spaceAfter=5,
    )

    heading_rtl = ParagraphStyle(
        "VellumHeadingRTL",
        parent=heading_style,
        alignment=TA_RIGHT,
    )

    subheading_style = ParagraphStyle(
        "VellumSubheading",
        parent=styles["Heading3"],
        textColor=CHARCOAL,
        fontName=FONT_BOLD,
        fontSize=10.2,
        leading=14,
        spaceBefore=7,
        spaceAfter=3,
    )

    subheading_rtl = ParagraphStyle(
        "VellumSubheadingRTL",
        parent=subheading_style,
        alignment=TA_RIGHT,
    )

    body_style = ParagraphStyle(
        "VellumBody",
        parent=styles["BodyText"],
        textColor=CHARCOAL,
        fontName=FONT_REGULAR,
        fontSize=9.5,
        leading=14.5,
        spaceAfter=4,
    )

    body_rtl = ParagraphStyle(
        "VellumBodyRTL",
        parent=body_style,
        alignment=TA_RIGHT,
    )

    table_cell_style = ParagraphStyle(
        "VellumTableCell",
        parent=body_style,
        alignment=TA_CENTER,
        fontName=FONT_REGULAR,
        fontSize=8.8,
        leading=11.5,
        spaceAfter=0,
    )

    bullet_style = ParagraphStyle(
        "VellumBullet",
        parent=body_style,
        leftIndent=14,
        spaceAfter=3.5,
    )

    bullet_rtl = ParagraphStyle(
        "VellumBulletRTL",
        parent=body_rtl,
        rightIndent=14,
        spaceAfter=3.5,
    )

    return {
        "title": title_style,
        "resume_name": resume_name_style,
        "resume_name_rtl": resume_name_rtl,
        "subtitle": subtitle_style,
        "heading": heading_style,
        "heading_rtl": heading_rtl,
        "subheading": subheading_style,
        "subheading_rtl": subheading_rtl,
        "body": body_style,
        "body_rtl": body_rtl,
        "table_cell": table_cell_style,
        "bullet": bullet_style,
        "bullet_rtl": bullet_rtl,
    }


def _make_paragraph(text, styles, kind="body", allow_markdown=False, bullet=False):
    rtl = _is_mostly_arabic(text)
    style_key = f"{kind}_rtl" if (rtl and f"{kind}_rtl" in styles) else kind
    wrap_width = 70 if bullet else 76
    rendered = _safe_paragraph_text(text, allow_markdown=allow_markdown, arabic_wrap_width=wrap_width)
    if bullet:
        if rtl:
            # Place bullet at the right start of the FIRST logical line
            parts = rendered.split("<br/>")
            parts[0] = f"{parts[0]} &bull;"
            rendered = "<br/>".join(parts)
        else:
            rendered = f"&bull; {rendered}"
    return Paragraph(rendered, styles[style_key])


def generate_pdf(result, job_title):
    """
    Generate the Executive Audit PDF in Vellum's Charcoal & Champagne editorial palette
    with full Unicode & Arabic RTL support.
    """
    styles = _build_styles()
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

    story = []
    story.append(Paragraph("VELLUM — EXECUTIVE RESUME AUDIT", styles["title"]))
    story.append(
        Paragraph(
            f"Target Position: <b>{_safe_paragraph_text(job_title)}</b>",
            styles["subtitle"],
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
        styles["table_cell"],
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
                ("FONTNAME", (0, 0), (-1, -1), FONT_REGULAR),
                ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                ("FONTSIZE", (0, 0), (-1, -1), 9.2),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("ALIGN", (3, 0), (3, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 1), (-1, -2), ROW_ALT),
                ("BACKGROUND", (0, -1), (-1, -1), VELLUM_TINT),
                ("FONTNAME", (0, -1), (-1, -1), FONT_BOLD),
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
    hiring_reason = result.get("hiring_reason") or ""

    story.append(
        Paragraph(
            f"<b>Career Level:</b> {career_level} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Industry Fit:</b> {industry_fit}",
            styles["body"],
        )
    )
    if hiring_reason:
        if _is_mostly_arabic(hiring_reason):
            story.append(_make_paragraph(hiring_reason, styles, kind="body"))
        else:
            story.append(Paragraph(f"<b>Hiring Rationale:</b> {_safe_paragraph_text(hiring_reason)}", styles["body"]))

    summary_text = result.get("summary") or ""
    if summary_text:
        story.append(Paragraph("EXECUTIVE SYNOPSIS", styles["heading"]))
        story.append(_make_paragraph(summary_text, styles, kind="body", allow_markdown=True))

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
        story.append(Paragraph("SKILLS MATRIX", styles["heading"]))
        for label, items in non_empty_skills:
            joined = ", ".join(_safe_paragraph_text(item) for item in items)
            story.append(Paragraph(f"<b>{label}:</b> {joined}", styles["body"]))

    list_sections = [
        ("KEY STRENGTHS", "strengths"),
        ("CRITICAL GAPS", "weaknesses"),
        ("PRIORITY ACTION PLAN", "improvements"),
        ("TARGETED INTERVIEW QUESTIONS", "interview_questions"),
    ]
    for section_title, key in list_sections:
        values = result.get(key) or []
        if isinstance(values, list) and values:
            story.append(Paragraph(section_title, styles["heading"]))
            for item in values:
                story.append(_make_paragraph(item, styles, kind="bullet", allow_markdown=True, bullet=True))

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
            story.append(Paragraph(section_title, styles["heading"]))
            story.append(_make_paragraph(value, styles, kind="body", allow_markdown=True))

    doc.build(story)
    return buffer.getvalue()


def generate_cover_letter_pdf(letter_text):
    """
    Clean recruiter-ready Cover Letter PDF with full Unicode & Arabic RTL support.
    """
    styles = _build_styles()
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

    story = [
        HRFlowable(width="100%", thickness=1.5, color=GOLD_LIGHT),
        Spacer(1, 18),
    ]

    for line in str(letter_text or "").split("\n"):
        if line.strip():
            story.append(_make_paragraph(line.strip(), styles, kind="body", allow_markdown=True))
            story.append(Spacer(1, 6))

    doc.build(story)
    return buffer.getvalue()


def generate_rewritten_resume_pdf(resume_text):
    """
    Clean recruiter-ready ATS Resume PDF with # / ## / ### hierarchy and Unicode/Arabic RTL support.
    """
    styles = _build_styles()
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

    story = []

    for raw_line in str(resume_text or "").split("\n"):
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 4))
            continue

        if line.startswith("### "):
            story.append(_make_paragraph(line[4:].strip(), styles, kind="subheading", allow_markdown=True))
        elif line.startswith("## "):
            heading_text = line[3:].strip()
            if not _has_arabic(heading_text):
                heading_text = heading_text.upper()
            story.append(_make_paragraph(heading_text, styles, kind="heading", allow_markdown=True))
            story.append(HRFlowable(width="100%", thickness=0.6, color=HAIRLINE))
            story.append(Spacer(1, 4))
        elif line.startswith("# "):
            story.append(_make_paragraph(line[2:].strip(), styles, kind="resume_name", allow_markdown=True))
        elif line.startswith(("- ", "* ", "• ")):
            clean_item = line[2:].strip()
            story.append(_make_paragraph(clean_item, styles, kind="bullet", allow_markdown=True, bullet=True))
        else:
            story.append(_make_paragraph(line, styles, kind="body", allow_markdown=True))

    if not story:
        story.append(Paragraph("Resume content unavailable.", styles["body"]))

    doc.build(story)
    return buffer.getvalue()


def generate_interview_prep_pdf(result, job_title, answers=None, evals=None):
    """
    Export a printable Interview Prep Sheet containing all questions, practiced answers, scores, and STAR model answers.
    """
    styles = _build_styles()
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

    story = [
        Paragraph("VELLUM — INTERVIEW PREP DOSSIER", styles["title"]),
        Paragraph(f"Target Role: <b>{_safe_paragraph_text(job_title)}</b>", styles["subtitle"]),
        HRFlowable(width="100%", thickness=1.2, color=GOLD_LIGHT),
        Spacer(1, 14),
    ]

    questions = result.get("interview_questions") or []
    answers = answers or {}
    evals = evals or {}

    for idx, question in enumerate(questions):
        ev = evals.get(idx)
        score_tag = f"  —  Score: {ev.get('score')}/10" if (isinstance(ev, dict) and not ev.get("_error")) else ""
        story.append(Paragraph(f"QUESTION {idx + 1:02d}{score_tag}", styles["heading"]))
        if _is_mostly_arabic(question):
            story.append(_make_paragraph(question, styles, kind="subheading"))
        else:
            story.append(Paragraph(f"<b>{_safe_paragraph_text(question)}</b>", styles["body"]))

        user_ans = str(answers.get(idx) or "").strip()
        if user_ans:
            story.append(Paragraph("Your Practice Answer:", styles["subheading"]))
            story.append(_make_paragraph(user_ans, styles, kind="body"))

        if isinstance(ev, dict) and not ev.get("_error"):
            if ev.get("what_to_improve"):
                story.append(Paragraph("Coaching Notes:", styles["subheading"]))
                for tip in ev.get("what_to_improve") or []:
                    story.append(_make_paragraph(tip, styles, kind="bullet", bullet=True))
            if ev.get("model_answer"):
                story.append(Paragraph("Stronger STAR Model Answer:", styles["subheading"]))
                story.append(_make_paragraph(ev.get("model_answer"), styles, kind="body"))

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
