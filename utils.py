import html
import json
import re
import textwrap
import streamlit as st


MAX_RESUME_CHARS = 25000


def safe_int(value, default=0, min_val=0, max_val=100):
    """
    Safely coerce numeric values (int, float, '85%', None, bool) into a clamped int.
    """
    if isinstance(value, bool) or value is None:
        return default
    if isinstance(value, (int, float)):
        return max(min_val, min(max_val, int(round(value))))
    if isinstance(value, str):
        match = re.search(r"-?\d+(?:\.\d+)?", value)
        if match:
            return max(min_val, min(max_val, int(round(float(match.group())))))
    return default


def clean_text(text):
    """
    Clean extracted resume text while preserving meaningful line structure.
    """
    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def escape_html(text):
    """
    Escape text safely for HTML interpolation.
    """
    if text is None:
        return ""
    return html.escape(str(text), quote=True)


def format_html_text(text):
    """
    Safely escape text and convert basic markdown bold and line breaks into HTML.
    """
    if text is None:
        return ""
    escaped = html.escape(str(text), quote=True)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b style='color:#FFFFFF;'>\1</b>", escaped)
    return escaped.replace("\n", "<br>")


def extract_json_object(text):
    """
    Robustly extract and parse a JSON object (dict) from an LLM response,
    handling markdown code fences and surrounding commentary.
    """
    if not text or not isinstance(text, str):
        raise ValueError("Empty AI response.")

    cleaned = text.strip()

    # Strip outer markdown code fence if wrapped
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.IGNORECASE | re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    # Extract from outermost '{' to '}'
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]

    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("Expected a JSON object from AI response.")
    return parsed


def inject_css(css_str):
    """
    Inject global CSS cleanly without Markdown code-block interference.
    """
    cleaned = "\n".join(line.lstrip() for line in css_str.splitlines()).strip()
    st.markdown(cleaned, unsafe_allow_html=True)


def extract_resume_signals(text):
    """
    Fast, local (zero-API) pre-scan of resume text with accurate contact, section, and metric detection.
    """
    if not text:
        return {
            "words": 0,
            "lines": 0,
            "read_min": 0,
            "has_email": False,
            "has_phone": False,
            "has_linkedin": False,
            "has_github": False,
            "sections": [],
            "metrics_count": 0,
        }

    lower = text.lower()
    words = len(re.findall(r"\b\w+\b", text))
    non_empty_lines = [line.strip() for line in text.splitlines() if line.strip()]
    read_min = max(1, round(words / 220))

    has_email = bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text))

    # Strip year ranges (e.g. 2021 - 2023) before checking for phone numbers (>= 10 digits)
    text_no_years = re.sub(r"\b(?:19|20)\d{2}\s*[-–—]\s*(?:(?:19|20)\d{2}|present|current)\b", " ", lower)
    phone_candidates = re.findall(r"(?:\+?\d[\d\s\-().]{8,}\d)", text_no_years)
    has_phone = any(len(re.sub(r"\D", "", p)) >= 10 for p in phone_candidates)

    has_linkedin = "linkedin.com" in lower
    has_github = "github.com" in lower

    # Match section headers only on short standalone heading lines (<= 4 words) to avoid prose false positives
    section_keywords = {
        "Summary": ("summary", "profile", "objective", "about me", "professional summary"),
        "Experience": ("experience", "employment", "work history", "career history"),
        "Education": ("education", "academic", "qualifications"),
        "Skills": ("skills", "technologies", "competencies", "tech stack", "technical skills"),
        "Projects": ("projects", "portfolio", "selected projects"),
        "Certifications": ("certifications", "certificates", "licenses"),
    }
    heading_lines = [
        re.sub(r"[^a-z\s]", "", ln.lower()).strip()
        for ln in non_empty_lines
        if len(ln.split()) <= 5
    ]
    sections = [
        name for name, kws in section_keywords.items()
        if any(any(hl == kw or hl.startswith(kw + " ") for kw in kws) for hl in heading_lines)
    ]

    # Match both currency prefixes ($500, $2.5M) and numeric metrics with strict word boundaries
    metric_pattern = (
        r"(?:[$€£]\s*\d[\d,]*(?:\.\d+)?\s*[kmb]?\b"
        r"|\b\d[\d,]*(?:\.\d+)?\s*(?:%|\+|x\b|ms\b|us\b|khz\b|mhz\b|gb\b|mb\b|k\b|m\b))"
    )
    metrics_count = len(re.findall(metric_pattern, lower))

    return {
        "words": words,
        "lines": len(non_empty_lines),
        "read_min": read_min,
        "has_email": has_email,
        "has_phone": has_phone,
        "has_linkedin": has_linkedin,
        "has_github": has_github,
        "sections": sections,
        "metrics_count": metrics_count,
    }


def render_html(html_str):
    """
    Safely render raw HTML without CommonMark treating indented lines as code blocks.
    """
    lines = [line.strip() for line in textwrap.dedent(html_str).splitlines() if line.strip()]
    compact = "\n".join(lines)
    st.markdown(compact, unsafe_allow_html=True)
