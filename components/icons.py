"""
Minimalist vector iconography powered by Google Material Symbols Outlined (thin 300 weight).
Uses clean <span> elements so Streamlit HTML sanitization never strips icons.
"""

_GLYPHS = {
    "logo": "layers",
    "upload": "upload_file",
    "file": "description",
    "target": "track_changes",
    "chart": "bar_chart",
    "layers": "stacks",
    "check": "check",
    "check_circle": "check_circle",
    "alert": "error_outline",
    "briefcase": "work_outline",
    "building": "domain",
    "award": "workspace_premium",
    "compass": "explore",
    "pen": "edit_note",
    "mail": "mail_outline",
    "message": "chat_bubble_outline",
    "history": "history",
    "download": "download",
    "shield": "verified_user",
    "code": "code",
    "users": "group",
    "mic": "mic",
    "arrow_up_right": "north_east",
    "cpu": "memory",
    "book": "menu_book",
    "zap": "bolt",
}


def svg_icon(name, size=16, color="currentColor", stroke_width=1.7):
    """
    Render a crisp thin-stroke Material Symbol icon inside a <span>.
    Kept as `svg_icon` for drop-in compatibility across all components.
    """
    glyph = _GLYPHS.get(name, "layers")
    return (
        f'<span class="ms-icon" style="font-size:{size}px; color:{color}; '
        f'width:{size}px; height:{size}px; line-height:1;">{glyph}</span>'
    )
