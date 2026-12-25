import streamlit as st
from config import APP_TITLE, get_api_key, has_server_api_key
from utils import (
    inject_css,
    render_html,
    escape_html,
    extract_resume_signals,
    clean_text,
    safe_int,
    MAX_RESUME_CHARS,
)
from components.icons import svg_icon
from parser import extract_resume_bytes
from demo_data import ROLE_PRESETS

# ==========================================
# Navigation Pages Registry
# ==========================================

NAV_PAGES = [
    ("intake", "Document Intake"),
    ("dashboard", "Executive Dashboard"),
    ("skills", "Skills Gap Lab"),
    ("reviews", "Section Audit"),
    ("interview", "Interview Simulator"),
    ("deliverables", "Deliverables Studio"),
    ("copilot", "Resume Copilot"),
    ("history", "History Vault"),
]

PRESET_SHORT_LABELS = {
    "Embedded Systems Engineer": "Embedded",
    "Full-Stack Software Engineer": "Full-Stack",
    "AI / Machine Learning Engineer": "AI / ML",
    "Product Manager": "Product",
    "Data Analyst": "Data",
}

# ==========================================
# Editorial Obsidian & Champagne Design System
# ==========================================

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20,300,0,0&display=swap');

.ms-icon {
    font-family: 'Material Symbols Outlined' !important;
    font-weight: 300;
    font-style: normal;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
    letter-spacing: normal;
    text-transform: none;
    white-space: nowrap;
    word-wrap: normal;
    direction: ltr;
    -webkit-font-smoothing: antialiased;
    font-variation-settings: 'FILL' 0, 'wght' 300, 'GRAD' 0, 'opsz' 20;
    flex-shrink: 0;
    user-select: none;
}

@property --ring-pct {
    syntax: '<percentage>';
    inherits: false;
    initial-value: 0%;
}

@keyframes ringSweep {
    from { --ring-pct: 0%; }
    to { --ring-pct: var(--ring-target, 0%); }
}

.css-score-ring {
    --ring-pct: var(--ring-target, 0%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: conic-gradient(var(--ring-color, #D8B46C) var(--ring-pct), rgba(255, 255, 255, 0.07) 0);
    animation: ringSweep 1.15s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    flex-shrink: 0;
}

:root {
    --bg-canvas: #09090B;
    --bg-surface: #111114;
    --bg-elevated: #16161B;
    --border-subtle: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.16);
    --accent: #D8B46C;
    --accent-soft: rgba(216, 180, 108, 0.14);
    --accent-border: rgba(216, 180, 108, 0.35);
    --text-primary: #F4F4F5;
    --text-secondary: #A1A1AA;
    --text-muted: #71717A;
    --emerald: #34D399;
    --cobalt: #60A5FA;
    --coral: #F87171;
}

html, body, .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
}

.stApp {
    background-color: var(--bg-canvas);
    background-image:
        radial-gradient(ellipse 75% 45% at 50% -15%, rgba(216, 180, 108, 0.10) 0%, transparent 65%),
        radial-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px);
    background-size: 100% 100%, 26px 26px;
    background-attachment: fixed;
}

footer { visibility: hidden; height: 0; }
div[data-testid="stDecoration"] { display: none; }
div[data-testid="stAppDeployButton"] { display: none; }
header[data-testid="stHeader"] {
    background: rgba(9, 9, 11, 0.72) !important;
    backdrop-filter: blur(12px) !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

@keyframes revealBlurUp {
    0% { opacity: 0; transform: translateY(14px); filter: blur(5px); }
    100% { opacity: 1; transform: translateY(0); filter: blur(0); }
}

@keyframes subtleSlideIn {
    0% { opacity: 0; transform: translateY(10px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes fillBar {
    from { width: 0%; }
    to { width: var(--bar-target, 0%); }
}

@keyframes sheenSweep {
    0% { transform: translateX(-140%) skewX(-22deg); }
    100% { transform: translateX(260%) skewX(-22deg); }
}

/* Generous top clearance below Streamlit's fixed header so no eyebrow ever clips */
.block-container {
    max-width: 1260px;
    padding-top: 3.8rem !important;
    padding-bottom: 3.5rem !important;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', -apple-system, sans-serif !important;
    letter-spacing: -0.025em !important;
    color: var(--text-primary);
}

.serif-accent {
    font-family: 'Instrument Serif', Georgia, serif !important;
    font-style: italic;
    font-weight: 400;
    color: var(--accent);
    letter-spacing: 0.005em;
}

.mono-label {
    font-family: 'JetBrains Mono', monospace !important;
    font-variant-numeric: tabular-nums;
}

.stMarkdown p, .stMarkdown li, label[data-testid="stWidgetLabel"] p {
    color: #D4D4D8;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0C0C0F !important;
    border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.2rem !important;
    padding-left: 0.95rem !important;
    padding-right: 0.95rem !important;
}

section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
    gap: 0.35rem !important;
}

/* Left-aligned, compact Sidebar Nav Buttons */
section[data-testid="stSidebar"] .stButton > button {
    display: flex !important;
    min-height: 35px !important;
    padding: 5px 12px !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #A1A1AA !important;
    box-shadow: none !important;
}

section[data-testid="stSidebar"] .stButton > button [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] .stButton > button > div,
section[data-testid="stSidebar"] .stButton > button p {
    width: 100% !important;
    text-align: left !important;
    justify-content: flex-start !important;
    margin: 0 !important;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255, 255, 255, 0.045) !important;
    border-color: rgba(255, 255, 255, 0.08) !important;
    color: #F4F4F5 !important;
    transform: translateX(3px) !important;
    box-shadow: none !important;
}

section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: rgba(216, 180, 108, 0.13) !important;
    border: 1px solid rgba(216, 180, 108, 0.36) !important;
    color: #F4EFE6 !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}

section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
    color: #F4EFE6 !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] .stButton > button[kind="primary"]::after {
    display: none !important;
}

/* Studio Cards */
.studio-card {
    background: linear-gradient(180deg, rgba(22, 22, 27, 0.92) 0%, rgba(17, 17, 20, 0.96) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05), 0 12px 32px rgba(0, 0, 0, 0.35);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease, box-shadow 0.28s ease;
    animation: subtleSlideIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.studio-card:hover {
    transform: translateY(-2.5px);
    border-color: rgba(216, 180, 108, 0.32);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08), 0 18px 40px rgba(0, 0, 0, 0.48);
}

.stagger-1 { animation-delay: 0.03s; }
.stagger-2 { animation-delay: 0.08s; }
.stagger-3 { animation-delay: 0.13s; }
.stagger-4 { animation-delay: 0.18s; }
.stagger-5 { animation-delay: 0.23s; }
.stagger-6 { animation-delay: 0.28s; }

.score-bar-fill {
    animation: fillBar 1.0s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

.check-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.06);
    background: rgba(255, 255, 255, 0.015);
    transition: border-color 0.2s ease, background 0.2s ease;
}

.check-row-done {
    border-color: rgba(52, 211, 153, 0.26);
    background: rgba(52, 211, 153, 0.05);
}

.skill-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    margin: 3.5px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 500;
    transition: transform 0.2s ease, border-color 0.2s ease, background 0.2s ease;
}

.skill-tag:hover {
    transform: translateY(-1.5px);
}

div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #111114 !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 16px !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04) !important;
    transition: border-color 0.25s ease !important;
}

div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(255, 255, 255, 0.14) !important;
}

div[data-testid="stMetric"] {
    background: #111114 !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    padding: 15px 17px !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04) !important;
    transition: transform 0.25s ease, border-color 0.25s ease !important;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px) !important;
    border-color: var(--accent-border) !important;
}

div[data-testid="stMetricLabel"] p {
    color: #71717A !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

div[data-testid="stMetricValue"] div {
    color: #F4F4F5 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 600 !important;
    font-size: 1.7rem !important;
}

/* Main Content Buttons */
.stButton > button {
    width: 100%;
    min-height: 42px;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    letter-spacing: -0.01em !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    background: #17171C !important;
    color: #F4F4F5 !important;
    transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1) !important;
    position: relative;
    overflow: hidden;
}

.stButton > button:hover {
    border-color: rgba(216, 180, 108, 0.45) !important;
    background: #1F1F26 !important;
    transform: translateY(-1.5px) !important;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.38) !important;
}

.stButton > button:active {
    transform: scale(0.99) !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(180deg, #F4EFE6 0%, #E3D3B4 100%) !important;
    color: #09090B !important;
    font-weight: 600 !important;
    border: 1px solid rgba(255, 255, 255, 0.45) !important;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.4), 0 8px 24px rgba(216, 180, 108, 0.18) !important;
}

.stButton > button[kind="primary"] p {
    color: #09090B !important;
    font-weight: 600 !important;
}

.stButton > button[kind="primary"]::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 45%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.55), transparent);
    transform: translateX(-140%) skewX(-22deg);
    pointer-events: none;
}

.stButton > button[kind="primary"]:hover {
    background: linear-gradient(180deg, #FAF7F0 0%, #ECDDBE 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 30px rgba(216, 180, 108, 0.28) !important;
}

.stButton > button[kind="primary"]:hover::after {
    animation: sheenSweep 0.75s ease forwards;
}

.stDownloadButton > button {
    width: 100%;
    min-height: 44px;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    background: #16161B !important;
    color: #F4F4F5 !important;
    border: 1px solid var(--accent-border) !important;
    transition: all 0.22s ease !important;
}

.stDownloadButton > button:hover {
    background: rgba(216, 180, 108, 0.12) !important;
    border-color: var(--accent) !important;
    transform: translateY(-1.5px) !important;
}

div[data-baseweb="input"],
div[data-baseweb="base-input"],
div[data-baseweb="textarea"],
div[data-baseweb="select"] > div {
    background-color: #131317 !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
    border-radius: 10px !important;
    color: #F4F4F5 !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

div[data-baseweb="input"]:focus-within,
div[data-baseweb="base-input"]:focus-within,
div[data-baseweb="textarea"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(216, 180, 108, 0.14) !important;
}

input, textarea {
    color: #F4F4F5 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
}

div[data-testid="stFileUploader"] {
    background: #111115 !important;
    border: 1px dashed rgba(255, 255, 255, 0.18) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    transition: border-color 0.25s ease, background 0.25s ease !important;
}

div[data-testid="stFileUploader"]:hover {
    border-color: var(--accent) !important;
    background: #15151A !important;
}

div[data-testid="stFileUploaderDropzone"] {
    background: transparent !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    background: #111114 !important;
    padding: 5px !important;
    border-radius: 12px !important;
    border: 1px solid var(--border-subtle) !important;
    margin-bottom: 18px !important;
    flex-wrap: wrap !important;
}

.stTabs [data-baseweb="tab"] {
    height: 36px !important;
    border-radius: 8px !important;
    color: #A1A1AA !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    transition: color 0.2s ease, background 0.2s ease !important;
    border: 1px solid transparent !important;
    padding: 0 14px !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #F4F4F5 !important;
    background: rgba(255, 255, 255, 0.04) !important;
}

.stTabs [aria-selected="true"] {
    background: #1E1E24 !important;
    color: #F4F4F5 !important;
    border: 1px solid rgba(216, 180, 108, 0.35) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

div[data-testid="stChatMessage"] {
    background: #111115 !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    padding: 14px 16px !important;
    margin-bottom: 10px !important;
}

.stProgress > div > div {
    border-radius: 999px !important;
    background: linear-gradient(90deg, #B8934A, #E5C585) !important;
}

details {
    background: #111114 !important;
    border-radius: 12px !important;
    border: 1px solid var(--border-subtle) !important;
    padding: 4px 12px !important;
    margin-bottom: 10px !important;
    transition: border-color 0.22s ease !important;
}

details:hover {
    border-color: rgba(255, 255, 255, 0.16) !important;
}

summary {
    font-weight: 500 !important;
    color: #F4F4F5 !important;
    font-size: 14px !important;
}

hr {
    border: none !important;
    height: 1px !important;
    background: rgba(255, 255, 255, 0.07) !important;
    margin-top: 1.5rem !important;
    margin-bottom: 1.5rem !important;
}

::-webkit-scrollbar { width: 7px; height: 7px; }
::-webkit-scrollbar-track { background: #09090B; }
::-webkit-scrollbar-thumb { background: #27272A; border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: #3F3F46; }
</style>
"""


@st.cache_data(show_spinner=False)
def _cached_extract(file_bytes, file_name):
    text, err = extract_resume_bytes(file_bytes, file_name)
    return clean_text(text), err


# ==========================================
# Page Configuration
# ==========================================

def configure_page():
    st.set_page_config(
        page_title=f"{APP_TITLE} — Career Studio",
        page_icon="◆",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    inject_css(CUSTOM_CSS)


# ==========================================
# Interactive Sidebar Navigation
# ==========================================

def render_sidebar(on_reset=None):
    with st.sidebar:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 11px; padding: 2px 2px 14px 2px; border-bottom: 1px solid rgba(255,255,255,0.07);">
                <div style="width: 32px; height: 32px; border-radius: 8px; background: linear-gradient(180deg, #1E1E24 0%, #141418 100%); border: 1px solid rgba(216,180,108,0.40); display: flex; align-items: center; justify-content: center;">
                    {svg_icon("logo", 16, "#D8B46C")}
                </div>
                <div>
                    <div style="font-size: 15.5px; font-weight: 600; color: #F4F4F5; letter-spacing: -0.025em; line-height: 1.1;">{APP_TITLE}</div>
                    <div style="font-size: 9.5px; color: #71717A; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.08em; margin-top: 2px;">CAREER STUDIO</div>
                </div>
            </div>
            """
        )

        # Keep API key widget mounted whenever server key is missing OR user requested override on quota error
        if (not has_server_api_key()) or st.session_state.get("show_api_override"):
            with st.expander("API Configuration", expanded=(not bool(get_api_key()))):
                st.text_input(
                    "Gemini API Key",
                    type="password",
                    key="custom_gemini_api_key",
                    placeholder="AIzaSy...",
                    help="Used only for this browser session. Never written to disk."
                )
                if bool(get_api_key()):
                    st.caption("Session API key active.")
                else:
                    st.caption("Enter a Gemini key above, or try Interactive Demo without a key.")

        # Active Audit Live Mini-Card
        result = st.session_state.get("result")
        if result is not None:
            scores = [
                safe_int(result.get("ats_score", 0)),
                safe_int(result.get("resume_score", 0)),
                safe_int(result.get("job_match", 0)),
                safe_int(result.get("grammar_score", 0)),
                safe_int(result.get("formatting_score", 0)),
                safe_int(result.get("keyword_score", 0)),
            ]
            overall = round(sum(scores) / 6)
            ring_color = "#34D399" if overall >= 80 else ("#D8B46C" if overall >= 60 else "#F87171")
            role_label = escape_html(st.session_state.get("job_title") or "Active Audit")
            demo_tag = (
                '<span class="mono-label" style="font-size:9px; color:#D8B46C; background:rgba(216,180,108,0.12); '
                'border:1px solid rgba(216,180,108,0.28); padding:1px 5px; border-radius:4px;">DEMO</span>'
                if st.session_state.get("is_demo") else ""
            )

            render_html(
                f"""
                <div style="margin: 10px 0 4px 0; padding: 10px 11px; background: #131317; border: 1px solid rgba(216,180,108,0.25); border-radius: 10px; display: flex; align-items: center; gap: 10px;">
                    <div class="css-score-ring" style="width: 36px; height: 36px; --ring-target: {overall}%; --ring-color: {ring_color};">
                        <div style="width: 28px; height: 28px; border-radius: 50%; background: #131317; display: flex; align-items: center; justify-content: center;">
                            <span class="mono-label" style="font-size: 10px; color: #F4F4F5; font-weight: 600;">{overall}</span>
                        </div>
                    </div>
                    <div style="min-width: 0; flex: 1;">
                        <div style="display: flex; align-items: center; gap: 6px;">
                            <span class="mono-label" style="font-size: 9px; color: #71717A; text-transform: uppercase;">Active</span>
                            {demo_tag}
                        </div>
                        <div title="{role_label}" style="font-size: 12px; font-weight: 600; color: #F4F4F5; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 1px;">{role_label}</div>
                    </div>
                </div>
                """
            )

        render_html(
            """
            <div class="mono-label" style="font-size: 9.5px; color: #71717A; text-transform: uppercase; letter-spacing: 0.09em; margin: 16px 0 8px 4px;">
                Workspace
            </div>
            """
        )

        active_page = st.session_state.get("active_page", "intake")
        for page_id, label in NAV_PAGES:
            is_active = (active_page == page_id)
            prefix = "▸ " if is_active else ""
            if st.button(
                f"{prefix}{label}",
                key=f"nav_btn_{page_id}",
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                st.session_state.active_page = page_id
                st.rerun()

        if result is not None and on_reset is not None:
            render_html("<div style='height: 8px;'></div>")
            if st.button("New Audit", key="sidebar_reset_btn", width="stretch"):
                on_reset()
                st.rerun()


# ==========================================
# Hero Header (Intake Workspace)
# ==========================================

def render_header(on_load_demo=None):
    render_html(
        """
        <div style="padding: 4px 0 4px 0; animation: revealBlurUp 0.7s cubic-bezier(0.22, 1, 0.36, 1) both;">
            <h1 style="font-size: clamp(2.1rem, 4vw, 3.3rem); font-weight: 600; line-height: 1.08; letter-spacing: -0.035em; margin: 0 0 12px 0; color: #F4F4F5; max-width: 820px;">
                Sharpen your resume to <span class="serif-accent" style="font-size: 1.12em;">executive precision.</span>
            </h1>

            <p style="font-size: 15px; color: #A1A1AA; max-width: 650px; line-height: 1.65; margin: 0 0 18px 0;">
                Upload or paste your CV to run a live structural pre-scan, benchmark ATS fit,
                practice mock interviews with instant scoring, and generate tailored career assets.
            </p>
        </div>
        """
    )

    if on_load_demo is not None:
        c_demo, c_hist, _ = st.columns([1.2, 1.0, 2.4])
        with c_demo:
            if st.button("Explore Interactive Demo  →", key="hero_demo_btn", width="stretch"):
                on_load_demo()
                st.rerun()
        with c_hist:
            if st.button("Open History Vault", key="hero_hist_btn", width="stretch"):
                st.session_state.active_page = "history"
                st.rerun()

    st.divider()


# ==========================================
# Interactive Document Intake + Live Pre-Scan
# ==========================================

def upload_section():
    uploader_version = st.session_state.get("uploader_version", 0)
    left, right = st.columns([1.95, 1.05], gap="large")

    extracted_preview_text = ""
    parse_error = ""
    uploaded_file = None

    with left:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
                <div style="width: 34px; height: 34px; border-radius: 9px; background: #16161B; border: 1px solid rgba(255,255,255,0.09); display: flex; align-items: center; justify-content: center;">
                    {svg_icon("upload", 16, "#D8B46C")}
                </div>
                <div>
                    <h2 style="font-size: 18px; margin: 0; font-weight: 600; color: #F4F4F5;">Document Intake</h2>
                    <div style="font-size: 12.5px; color: #71717A;">Upload a file or paste resume text — instant pre-scan runs automatically</div>
                </div>
            </div>
            """
        )

        # Explicit source selector so a hidden uploaded file never overrides pasted text
        input_mode = st.radio(
            "Resume Input Method",
            ["Upload PDF / DOCX", "Paste Resume Text"],
            horizontal=True,
            label_visibility="collapsed",
            key=f"intake_mode_{uploader_version}",
        )

        if input_mode == "Upload PDF / DOCX":
            uploaded_file = st.file_uploader(
                "Resume Document (PDF or DOCX)",
                type=["pdf", "docx"],
                key=f"resume_uploader_{uploader_version}",
                help="Extracts headers, paragraphs, and multi-column Word tables automatically.",
            )
            if uploaded_file is not None:
                extracted_preview_text, parse_error = _cached_extract(
                    uploaded_file.getvalue(),
                    uploaded_file.name,
                )
                if parse_error:
                    st.warning(parse_error)
        else:
            pasted_text = st.text_area(
                "Paste your resume text",
                height=175,
                key=f"resume_paste_{uploader_version}",
                placeholder="Paste your resume content here if you prefer not to upload a file...",
            )
            if pasted_text and pasted_text.strip():
                extracted_preview_text = clean_text(pasted_text)

        if len(extracted_preview_text) > MAX_RESUME_CHARS:
            st.info(
                f"Document is very long ({len(extracted_preview_text):,} chars) — "
                f"the first {MAX_RESUME_CHARS:,} characters will be analyzed."
            )

        # Crisp Quick Role Presets (short labels so ZERO truncation at 1280px)
        render_html(
            """
            <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.08em; margin: 12px 0 6px 2px;">
                Quick Role Presets
            </div>
            """
        )
        preset_names = list(ROLE_PRESETS.keys())
        preset_cols = st.columns([1.25, 1.25, 0.95, 1.05, 0.85])
        for idx, role_name in enumerate(preset_names):
            short_label = PRESET_SHORT_LABELS.get(role_name, role_name)
            with preset_cols[idx]:
                if st.button(short_label, key=f"preset_{idx}_{uploader_version}", width="stretch"):
                    st.session_state[f"job_title_input_{uploader_version}"] = role_name
                    st.session_state[f"job_desc_input_{uploader_version}"] = ROLE_PRESETS[role_name]
                    st.rerun()

        job_title = st.text_input(
            "Target Job Title",
            placeholder="e.g. Embedded Systems Engineer, Senior Backend Engineer",
            key=f"job_title_input_{uploader_version}",
        )

        job_description = st.text_area(
            "Job Description (Optional — improves keyword precision)",
            height=150,
            key=f"job_desc_input_{uploader_version}",
            placeholder="Paste the role responsibilities, required stack, and qualifications...",
        )

        render_html("<div style='height: 6px;'></div>")

        analyze = st.button(
            "Run Full Resume Audit  →",
            type="primary",
            width="stretch",
        )

    # Right Column: Live Interactive Pre-Scan & Readiness Telemetry
    with right:
        signals = extract_resume_signals(extracted_preview_text)
        has_resume = bool(extracted_preview_text)
        has_title = bool(job_title and job_title.strip())
        has_jd = bool(job_description and job_description.strip())

        def _check_item(label, done, detail):
            cls = "check-row check-row-done" if done else "check-row"
            icon_html = svg_icon("check_circle", 15, "#34D399") if done else svg_icon("target", 15, "#52525B")
            status_color = "#34D399" if done else "#71717A"
            return (
                f'<div class="{cls}">'
                f'<div style="display:flex; align-items:center; gap:9px;">{icon_html}'
                f'<span style="font-size:13px; color:#F4F4F5; font-weight:500;">{label}</span></div>'
                f'<span class="mono-label" style="font-size:11px; color:{status_color};">{detail}</span>'
                f'</div>'
            )

        checklist_html = "".join([
            _check_item("Resume Content", has_resume, f"{signals['words']} words" if has_resume else "Waiting"),
            _check_item("Target Role", has_title, "Ready" if has_title else "Required"),
            _check_item("Job Description", has_jd, f"{len(job_description.split())} words" if has_jd else "Optional"),
        ])

        render_html(
            f"""
            <div class="studio-card" style="padding: 20px;">
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; padding-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.07);">
                    <div style="font-size: 14px; font-weight: 600; color: #F4F4F5;">Live Intake Pre-Scan</div>
                    <span class="mono-label" style="font-size: 10.5px; color: {'#34D399' if (has_resume and has_title) else '#D8B46C'}; white-space: nowrap;">
                        {'READY TO RUN' if (has_resume and has_title) else 'LIVE MONITOR'}
                    </span>
                </div>
                <div style="display: flex; flex-direction: column; gap: 8px;">
                    {checklist_html}
                </div>
            </div>
            """
        )

        if has_resume:
            render_html("<div style='height: 12px;'></div>")

            contact_badges = "".join(
                f'<span class="mono-label" style="font-size:10.5px; padding:3px 8px; border-radius:6px; '
                f'background:{"rgba(52,211,153,0.10)" if present else "rgba(255,255,255,0.03)"}; '
                f'border:1px solid {"rgba(52,211,153,0.30)" if present else "rgba(255,255,255,0.08)"}; '
                f'color:{"#6EE7B7" if present else "#52525B"};">{name}</span>'
                for name, present in [
                    ("Email", signals["has_email"]),
                    ("Phone", signals["has_phone"]),
                    ("LinkedIn", signals["has_linkedin"]),
                    ("GitHub", signals["has_github"]),
                ]
            )

            sec_badges = "".join(
                f'<span style="font-size:11.5px; padding:3px 8px; border-radius:6px; background:rgba(216,180,108,0.10); border:1px solid rgba(216,180,108,0.28); color:#E5C585;">{sec}</span>'
                for sec in signals["sections"]
            ) or '<span style="font-size:12px; color:#71717A;">No standard section headers detected</span>'

            render_html(
                f"""
                <div class="studio-card" style="padding: 18px 20px;">
                    <div class="mono-label" style="font-size: 10px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 12px;">
                        Instant Document Signals
                    </div>
                    <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 14px;">
                        <div style="padding: 10px; background: rgba(255,255,255,0.025); border-radius: 8px; text-align: center;">
                            <div class="mono-label" style="font-size: 16px; font-weight: 600; color: #F4F4F5;">{signals['words']}</div>
                            <div class="mono-label" style="font-size: 9.5px; color: #71717A;">WORDS</div>
                        </div>
                        <div style="padding: 10px; background: rgba(255,255,255,0.025); border-radius: 8px; text-align: center;">
                            <div class="mono-label" style="font-size: 16px; font-weight: 600; color: #F4F4F5;">~{signals['read_min']}m</div>
                            <div class="mono-label" style="font-size: 9.5px; color: #71717A;">READ</div>
                        </div>
                        <div style="padding: 10px; background: rgba(255,255,255,0.025); border-radius: 8px; text-align: center;">
                            <div class="mono-label" style="font-size: 16px; font-weight: 600; color: #D8B46C;">{signals['metrics_count']}</div>
                            <div class="mono-label" style="font-size: 9.5px; color: #71717A;">METRICS</div>
                        </div>
                    </div>

                    <div class="mono-label" style="font-size: 9.5px; color: #71717A; text-transform: uppercase; margin-bottom: 6px;">Contact Signals</div>
                    <div style="display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px;">{contact_badges}</div>

                    <div class="mono-label" style="font-size: 9.5px; color: #71717A; text-transform: uppercase; margin-bottom: 6px;">Detected Sections</div>
                    <div style="display: flex; flex-wrap: wrap; gap: 6px;">{sec_badges}</div>
                </div>
                """
            )

            with st.expander("Preview Extracted Text", expanded=False):
                preview_chunk = extracted_preview_text[:4000]
                if len(extracted_preview_text) > 4000:
                    preview_chunk += f"\n\n... [Showing first 4,000 of {len(extracted_preview_text):,} characters]"
                st.text_area(
                    "Extracted Content",
                    value=preview_chunk,
                    height=180,
                    disabled=True,
                    label_visibility="collapsed",
                )
        else:
            render_html(
                f"""
                <div class="studio-card" style="padding: 18px 20px; margin-top: 12px;">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        {svg_icon("shield", 15, "#34D399")}
                        <span style="font-size: 13px; font-weight: 600; color: #F4F4F5;">Private In-Memory Parsing</span>
                    </div>
                    <div style="font-size: 12.5px; color: #71717A; line-height: 1.6;">
                        Upload a PDF/DOCX or paste text to inspect word count, detected sections, and quantified metrics instantly before running the full audit.
                    </div>
                </div>
                """
            )

    return uploaded_file, extracted_preview_text, job_title, job_description, analyze
