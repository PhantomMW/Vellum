import html
import json
import re
import textwrap
import streamlit as st


def clean_text(text):
    """
    Clean extracted resume text while preserving meaningful line structure.
    """
    if not text:
        return ""

    # Normalize Windows/Mac line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Collapse redundant spaces/tabs on each line while keeping line breaks
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    cleaned = "\n".join(lines)

    # Collapse 3+ consecutive blank lines into at most 2
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    return cleaned.strip()


def is_supported_file(filename):
    """
    Check supported resume formats.
    """
    if not filename:
        return False
    filename = filename.lower()
    return filename.endswith(".pdf") or filename.endswith(".docx")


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
    # Convert **bold** safely after escaping
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b style='color:#FFFFFF;'>\1</b>", escaped)
    return escaped.replace("\n", "<br>")


def extract_json_object(text):
    """
    Robustly extract and parse a JSON object from an LLM response,
    handling markdown code fences and surrounding commentary.
    """
    if not text or not isinstance(text, str):
        raise ValueError("Empty AI response.")

    cleaned = text.strip()

    # Strip markdown code fences if present (case-insensitive)
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.IGNORECASE | re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    else:
        # Extract from first '{' to last '}'
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]

    return json.loads(cleaned)


def inject_css(css_str):
    """
    Inject global CSS cleanly without Markdown code-block interference.
    """
    cleaned = "\n".join(line.lstrip() for line in css_str.splitlines()).strip()
    st.markdown(cleaned, unsafe_allow_html=True)


def render_html(html_str):
    """
    Safely render raw HTML (including inline SVG icons and animated SVG rings)
    without CommonMark ever treating indented lines as code blocks or DOMPurify stripping SVGs.
    """
    lines = [line.strip() for line in textwrap.dedent(html_str).splitlines() if line.strip()]
    compact = "\n".join(lines)
    st.markdown(compact, unsafe_allow_html=True)
