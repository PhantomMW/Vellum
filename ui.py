import streamlit as st
from config import APP_TITLE, APP_VERSION, get_api_key
from utils import inject_css, render_html
from components.icons import svg_icon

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

/* Base Typography */
html, body, .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
}

/* Architectural Matte Canvas with Subtle Dot Matrix & Warm Horizon */
.stApp {
    background-color: var(--bg-canvas);
    background-image:
        radial-gradient(ellipse 75% 45% at 50% -15%, rgba(216, 180, 108, 0.10) 0%, transparent 65%),
        radial-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px);
    background-size: 100% 100%, 26px 26px;
    background-attachment: fixed;
}

/* Hide cluttering Streamlit footer, Deploy button & decoration bar while preserving sidebar toggle */
footer { visibility: hidden; height: 0; }
div[data-testid="stDecoration"] { display: none; }
div[data-testid="stAppDeployButton"] { display: none; }
header[data-testid="stHeader"] {
    background: rgba(9, 9, 11, 0.65) !important;
    backdrop-filter: blur(12px) !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

/* ==========================================
   Motion & Keyframe Choreography
========================================== */
@keyframes revealBlurUp {
    0% {
        opacity: 0;
        transform: translateY(16px);
        filter: blur(6px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
        filter: blur(0);
    }
}

@keyframes subtleSlideIn {
    0% {
        opacity: 0;
        transform: translateY(12px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes drawStroke {
    from {
        stroke-dashoffset: var(--ring-circumference, 226);
    }
    to {
        stroke-dashoffset: var(--ring-offset, 0);
    }
}

@keyframes fillBar {
    from { width: 0%; }
    to { width: var(--bar-target, 0%); }
}

@keyframes sheenSweep {
    0% { transform: translateX(-140%) skewX(-22deg); }
    100% { transform: translateX(260%) skewX(-22deg); }
}

@keyframes scanPulse {
    0%, 100% { opacity: 0.45; }
    50% { opacity: 1; }
}

@keyframes statusPulse {
    0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.55); }
    70% { box-shadow: 0 0 0 7px rgba(52, 211, 153, 0); }
    100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
}

/* Container Layout */
.block-container {
    max-width: 1260px;
    padding-top: 2.2rem;
    padding-bottom: 4rem;
}

/* ==========================================
   Editorial Typography Classes
========================================== */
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

/* ==========================================
   Sidebar: Architectural Minimalism
========================================== */
section[data-testid="stSidebar"] {
    background: #0C0C0F !important;
    border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
    padding-left: 1.15rem;
    padding-right: 1.15rem;
}

.nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    border-radius: 9px;
    border: 1px solid transparent;
    color: #A1A1AA;
    font-size: 13px;
    font-weight: 500;
    transition: background 0.2s ease, color 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
    position: relative;
}

.nav-item:hover {
    background: rgba(255, 255, 255, 0.04);
    border-color: rgba(255, 255, 255, 0.07);
    color: #F4F4F5;
    transform: translateX(3px);
}

/* ==========================================
   Studio Cards & Surfaces
========================================== */
.studio-card {
    background: linear-gradient(180deg, rgba(22, 22, 27, 0.92) 0%, rgba(17, 17, 20, 0.95) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05), 0 12px 32px rgba(0, 0, 0, 0.35);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease, box-shadow 0.28s ease;
    animation: subtleSlideIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.studio-card:hover {
    transform: translateY(-3px);
    border-color: rgba(216, 180, 108, 0.32);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08), 0 20px 44px rgba(0, 0, 0, 0.5);
}

.stagger-1 { animation-delay: 0.04s; }
.stagger-2 { animation-delay: 0.10s; }
.stagger-3 { animation-delay: 0.16s; }
.stagger-4 { animation-delay: 0.22s; }
.stagger-5 { animation-delay: 0.28s; }
.stagger-6 { animation-delay: 0.34s; }

/* Animated SVG Ring */
.score-ring-arc {
    animation: drawStroke 1.15s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

.score-bar-fill {
    animation: fillBar 1.05s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

/* Hero Pillars Grid */
.pillar-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
}

@media (max-width: 960px) {
    .pillar-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 540px) {
    .pillar-grid {
        grid-template-columns: 1fr;
    }
}

.pillar-tile {
    background: rgba(17, 17, 20, 0.85);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 16px 18px;
    transition: border-color 0.25s ease, transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), background 0.25s ease;
    animation: subtleSlideIn 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.pillar-tile:hover {
    border-color: var(--accent-border);
    background: rgba(24, 24, 29, 0.95);
    transform: translateY(-2px);
}

/* Pipeline Stage Row */
.pipeline-step {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 12px 14px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    background: rgba(255, 255, 255, 0.015);
    transition: border-color 0.22s ease, background 0.22s ease, transform 0.22s ease;
}

.pipeline-step:hover {
    border-color: rgba(216, 180, 108, 0.28);
    background: rgba(216, 180, 108, 0.04);
    transform: translateX(3px);
}

/* Skill Tags (Refined, High-Legibility Pills) */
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

/* ==========================================
   Streamlit Native Widgets Refinements
========================================== */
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

/* Metric Widgets */
div[data-testid="stMetric"] {
    background: #111114 !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    padding: 16px 18px !important;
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
    font-size: 1.75rem !important;
}

/* Secondary Buttons: Crisp Architectural Dark */
.stButton > button {
    width: 100%;
    min-height: 46px;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    letter-spacing: -0.01em !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    background: #18181D !important;
    color: #F4F4F5 !important;
    transition: all 0.22s cubic-bezier(0.22, 1, 0.36, 1) !important;
    position: relative;
    overflow: hidden;
}

.stButton > button:hover {
    border-color: rgba(216, 180, 108, 0.45) !important;
    background: #1F1F26 !important;
    transform: translateY(-1.5px) !important;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.4) !important;
}

.stButton > button:active {
    transform: scale(0.99) !important;
}

/* Primary CTA Button: Crisp High-Contrast Ivory/Champagne with Metallic Sheen */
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

/* Download Buttons: Refined Matte Surface with Champagne Edge */
.stDownloadButton > button {
    width: 100%;
    min-height: 46px;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    background: #16161B !important;
    color: #F4F4F5 !important;
    border: 1px solid var(--accent-border) !important;
    transition: all 0.22s ease !important;
}

.stDownloadButton > button:hover {
    background: rgba(216, 180, 108, 0.12) !important;
    border-color: var(--accent) !important;
    transform: translateY(-1.5px) !important;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.35) !important;
}

/* Inputs, Textarea & File Uploader */
div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="textarea"] {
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

/* Editorial Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    background: #111114 !important;
    padding: 5px !important;
    border-radius: 12px !important;
    border: 1px solid var(--border-subtle) !important;
    margin-bottom: 20px !important;
    flex-wrap: wrap !important;
}

.stTabs [data-baseweb="tab"] {
    height: 38px !important;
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
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Progress Bar */
.stProgress > div > div {
    border-radius: 999px !important;
    background: linear-gradient(90deg, #B8934A, #E5C585) !important;
}

/* Accordions / Expanders */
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

/* Alerts & Dividers */
div[data-testid="stAlert"] {
    border-radius: 12px !important;
    border: 1px solid var(--border-subtle) !important;
    animation: subtleSlideIn 0.35s ease !important;
}

hr {
    border: none !important;
    height: 1px !important;
    background: rgba(255, 255, 255, 0.07) !important;
    margin-top: 2rem !important;
    margin-bottom: 2rem !important;
}

/* Minimal Scrollbar */
::-webkit-scrollbar { width: 7px; height: 7px; }
::-webkit-scrollbar-track { background: #09090B; }
::-webkit-scrollbar-thumb { background: #27272A; border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: #3F3F46; }
</style>
"""


# ==========================================
# Page Configuration
# ==========================================

def configure_page():
    st.set_page_config(
        page_title=f"{APP_TITLE} — Career & ATS Intelligence",
        page_icon="◆",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    inject_css(CUSTOM_CSS)


# ==========================================
# Sidebar: Clean Architectural Navigation
# ==========================================

def render_sidebar():
    with st.sidebar:
        render_html(
            f"""
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 6px 2px 16px 2px; border-bottom: 1px solid rgba(255,255,255,0.07);">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <div style="width: 32px; height: 32px; border-radius: 8px; background: linear-gradient(180deg, #1E1E24 0%, #141418 100%); border: 1px solid rgba(216,180,108,0.38); display: flex; align-items: center; justify-content: center;">
                        {svg_icon("logo", 16, "#D8B46C", 1.8)}
                    </div>
                    <div>
                        <div style="font-size: 15px; font-weight: 600; color: #F4F4F5; letter-spacing: -0.02em; line-height: 1.1;">ResumeAI</div>
                        <div style="font-size: 10.5px; color: #71717A; font-family: 'JetBrains Mono', monospace;">PRO SUITE</div>
                    </div>
                </div>
                <span class="mono-label" style="font-size: 10.5px; color: #A1A1AA; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); padding: 2px 7px; border-radius: 6px;">v{APP_VERSION}</span>
            </div>
            """
        )

        # Engine Status Bar
        has_key = bool(get_api_key())
        dot_color = "#34D399" if has_key else "#D8B46C"
        status_text = "Connected" if has_key else "Key required"
        dot_anim = "animation: statusPulse 2.4s infinite;" if has_key else ""

        render_html(
            f"""
            <div style="margin: 14px 0 10px 0; padding: 11px 12px; background: #121216; border: 1px solid rgba(255,255,255,0.07); border-radius: 10px;">
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 5px;">
                    <span class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.08em;">Engine</span>
                    <span style="display: inline-flex; align-items: center; gap: 6px; font-size: 11px; color: {dot_color}; font-weight: 500;">
                        <span style="width: 6px; height: 6px; border-radius: 50%; background: {dot_color}; {dot_anim}"></span>
                        {status_text}
                    </span>
                </div>
                <div style="font-size: 13px; font-weight: 500; color: #E4E4E7;">Gemini 2.5 Flash</div>
            </div>
            """
        )

        with st.expander("API Configuration", expanded=(not has_key)):
            st.text_input(
                "Gemini API Key",
                type="password",
                key="custom_gemini_api_key",
                placeholder="AIzaSy...",
                help="Optional override if GEMINI_API_KEY is not configured in environment or secrets."
            )
            if has_key:
                st.caption("API key active for this session.")
            else:
                st.caption("Enter a Gemini API key above or set GEMINI_API_KEY in .env / Streamlit Secrets.")

        render_html(
            """
            <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.09em; margin: 18px 0 8px 4px;">
                Capabilities
            </div>
            """
        )

        modules = [
            ("target", "ATS Compatibility Audit"),
            ("chart", "Six-Dimension Scoring"),
            ("layers", "Skill Gap Benchmarking"),
            ("mail", "Tailored Cover Letter"),
            ("pen", "Executive Resume Rewrite"),
            ("compass", "Career Trajectory Plan"),
            ("message", "Resume Copilot Q&A"),
            ("download", "PDF Dossier Export"),
            ("history", "Audit History Vault"),
        ]

        nav_html = "".join(
            f'<div class="nav-item">{svg_icon(ic, 14, "#A1A1AA", 1.6)}<span>{label}</span></div>'
            for ic, label in modules
        )
        render_html(f"<div>{nav_html}</div>")

        render_html(
            f"""
            <div style="margin-top: 26px; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.07);">
                <div class="mono-label" style="font-size: 10px; color: #71717A; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px;">Crafted By</div>
                <div style="font-size: 13.5px; font-weight: 600; color: #F4F4F5;">Mohammed Wael</div>
                <div style="font-size: 12px; color: #71717A; margin-top: 2px;">AI &amp; Mechatronics Engineering</div>
                <a href="https://github.com/PhantomMW/ResumeAI-Pro" target="_blank" style="display: inline-flex; align-items: center; gap: 5px; margin-top: 10px; font-size: 12px; color: #D8B46C; text-decoration: none; font-weight: 500;">
                    <span>github.com/PhantomMW</span>
                    {svg_icon("arrow_up_right", 13, "#D8B46C", 1.8)}
                </a>
            </div>
            """
        )


# ==========================================
# Hero Header: Editorial Swiss Precision
# ==========================================

def render_header():
    render_html(
        f"""
        <div style="padding: 18px 0 8px 0; animation: revealBlurUp 0.75s cubic-bezier(0.22, 1, 0.36, 1) both;">
            <div style="display: inline-flex; align-items: center; gap: 8px; padding: 5px 12px; background: rgba(216, 180, 108, 0.08); border: 1px solid rgba(216, 180, 108, 0.25); border-radius: 999px; margin-bottom: 18px;">
                <span style="width: 5px; height: 5px; border-radius: 50%; background: #D8B46C;"></span>
                <span class="mono-label" style="font-size: 11px; color: #E5C585; letter-spacing: 0.06em; text-transform: uppercase;">ATS &amp; Career Intelligence</span>
            </div>

            <h1 style="font-size: clamp(2.3rem, 4.2vw, 3.55rem); font-weight: 600; line-height: 1.08; letter-spacing: -0.035em; margin: 0 0 16px 0; color: #F4F4F5; max-width: 820px;">
                Sharpen your resume to <span class="serif-accent" style="font-size: 1.12em;">executive precision.</span>
            </h1>

            <p style="font-size: 15.5px; color: #A1A1AA; max-width: 660px; line-height: 1.65; margin: 0 0 28px 0; font-weight: 400;">
                Benchmark your CV against real hiring criteria, surface missing technical qualifications,
                rewrite weak impact statements, and export structured dossiers in seconds.
            </p>

            <div class="pillar-grid">
                <div class="pillar-tile stagger-1">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                        <span class="mono-label" style="font-size: 11px; color: #71717A;">01</span>
                        {svg_icon("target", 15, "#D8B46C", 1.6)}
                    </div>
                    <div style="font-size: 13.5px; font-weight: 600; color: #F4F4F5;">ATS Calibration</div>
                    <div style="font-size: 12px; color: #71717A; margin-top: 3px;">6-vector structural &amp; keyword audit</div>
                </div>
                <div class="pillar-tile stagger-2">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                        <span class="mono-label" style="font-size: 11px; color: #71717A;">02</span>
                        {svg_icon("layers", 15, "#D8B46C", 1.6)}
                    </div>
                    <div style="font-size: 13.5px; font-weight: 600; color: #F4F4F5;">Skill Gap Matrix</div>
                    <div style="font-size: 12px; color: #71717A; margin-top: 3px;">Matched vs. missing role requirements</div>
                </div>
                <div class="pillar-tile stagger-3">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                        <span class="mono-label" style="font-size: 11px; color: #71717A;">03</span>
                        {svg_icon("pen", 15, "#D8B46C", 1.6)}
                    </div>
                    <div style="font-size: 13.5px; font-weight: 600; color: #F4F4F5;">Executive Rewrite</div>
                    <div style="font-size: 12px; color: #71717A; margin-top: 3px;">Tailored CV, cover letter &amp; LinkedIn</div>
                </div>
                <div class="pillar-tile stagger-4">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                        <span class="mono-label" style="font-size: 11px; color: #71717A;">04</span>
                        {svg_icon("download", 15, "#D8B46C", 1.6)}
                    </div>
                    <div style="font-size: 13.5px; font-weight: 600; color: #F4F4F5;">Print-Ready PDFs</div>
                    <div style="font-size: 12px; color: #71717A; margin-top: 3px;">Clean in-memory report exports</div>
                </div>
            </div>
        </div>
        """
    )

    st.divider()


# ==========================================
# Upload Workspace
# ==========================================

def upload_section():
    uploader_version = st.session_state.get("uploader_version", 0)
    left, right = st.columns([2.05, 1], gap="large")

    with left:
        render_html(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                <div style="width: 34px; height: 34px; border-radius: 9px; background: #16161B; border: 1px solid rgba(255,255,255,0.09); display: flex; align-items: center; justify-content: center;">
                    {svg_icon("upload", 16, "#D8B46C", 1.7)}
                </div>
                <div>
                    <h2 style="font-size: 18px; margin: 0; font-weight: 600; color: #F4F4F5;">Document Intake</h2>
                    <div style="font-size: 12.5px; color: #71717A;">Upload your PDF or Word resume and define the target position</div>
                </div>
            </div>
            """
        )

        uploaded_file = st.file_uploader(
            "Resume Document (PDF or DOCX)",
            type=["pdf", "docx"],
            key=f"resume_uploader_{uploader_version}",
            help="Supports standard PDF documents and Word (.docx) files including table layouts."
        )

        job_title = st.text_input(
            "Target Job Title",
            placeholder="e.g. Embedded Systems Engineer, Senior Backend Engineer",
            key=f"job_title_input_{uploader_version}",
        )

        job_description = st.text_area(
            "Job Description (Optional — improves keyword accuracy)",
            height=195,
            key=f"job_desc_input_{uploader_version}",
            placeholder="Paste the role responsibilities, required stack, and qualifications..."
        )

        render_html("<div style='height: 6px;'></div>")

        analyze = st.button(
            "Run Resume Audit  →",
            type="primary",
            width="stretch"
        )

    with right:
        render_html(
            f"""
            <div class="studio-card" style="padding: 22px 20px;">
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.07);">
                    <div style="font-size: 14px; font-weight: 600; color: #F4F4F5;">Evaluation Pipeline</div>
                    <span class="mono-label" style="font-size: 10.5px; color: #D8B46C; white-space: nowrap;">4 STAGES</span>
                </div>

                <div style="display: flex; flex-direction: column; gap: 10px;">
                    <div class="pipeline-step">
                        <span class="mono-label" style="font-size: 11px; color: #D8B46C; padding-top: 2px;">01</span>
                        <div>
                            <div style="font-size: 13px; font-weight: 600; color: #F4F4F5;">Structural Extraction</div>
                            <div style="font-size: 12px; color: #71717A; margin-top: 2px;">Parses paragraphs, multi-column tables, and hierarchy.</div>
                        </div>
                    </div>

                    <div class="pipeline-step">
                        <span class="mono-label" style="font-size: 11px; color: #D8B46C; padding-top: 2px;">02</span>
                        <div>
                            <div style="font-size: 13px; font-weight: 600; color: #F4F4F5;">ATS &amp; Quality Scoring</div>
                            <div style="font-size: 12px; color: #71717A; margin-top: 2px;">Benchmarks grammar, formatting, keywords, and job fit.</div>
                        </div>
                    </div>

                    <div class="pipeline-step">
                        <span class="mono-label" style="font-size: 11px; color: #D8B46C; padding-top: 2px;">03</span>
                        <div>
                            <div style="font-size: 13px; font-weight: 600; color: #F4F4F5;">Skill Gap Diagnostics</div>
                            <div style="font-size: 12px; color: #71717A; margin-top: 2px;">Separates verified competencies from missing criteria.</div>
                        </div>
                    </div>

                    <div class="pipeline-step">
                        <span class="mono-label" style="font-size: 11px; color: #D8B46C; padding-top: 2px;">04</span>
                        <div>
                            <div style="font-size: 13px; font-weight: 600; color: #F4F4F5;">Actionable Deliverables</div>
                            <div style="font-size: 12px; color: #71717A; margin-top: 2px;">Interview prep, tailored rewrite, cover letter &amp; PDFs.</div>
                        </div>
                    </div>
                </div>

                <div style="margin-top: 16px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.07); display: flex; align-items: center; justify-content: space-between;">
                    <span style="display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; color: #A1A1AA;">
                        {svg_icon("shield", 13, "#34D399", 1.8)}
                        In-memory processing
                    </span>
                    <span class="mono-label" style="font-size: 11px; color: #71717A;">PDF · DOCX</span>
                </div>
            </div>
            """
        )

    return uploaded_file, job_title, job_description, analyze


# ==========================================
# Footer
# ==========================================

def render_footer():
    st.divider()
    render_html(
        f"""
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px; padding: 6px 2px 16px 2px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                {svg_icon("logo", 15, "#D8B46C", 1.7)}
                <span style="font-size: 13.5px; font-weight: 600; color: #F4F4F5;">ResumeAI Pro</span>
                <span class="mono-label" style="font-size: 11px; color: #71717A;">v{APP_VERSION}</span>
            </div>
            <div style="font-size: 12.5px; color: #71717A;">
                Designed &amp; engineered by <span style="color: #E4E4E7; font-weight: 500;">Mohammed Wael</span> · AI &amp; Mechatronics Engineering
            </div>
        </div>
        """
    )
