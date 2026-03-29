"""
ChemGuard Design System
Dark glassmorphism theme with neon accents.
"""

# ── Palette ───────────────────────────────────────────────────────────────────
BG_BASE       = "#0B0F19"
BG_SURFACE    = "rgba(255,255,255,0.05)"
BG_SURFACE_HV = "rgba(255,255,255,0.09)"
BORDER        = "rgba(255,255,255,0.10)"
BORDER_HV     = "rgba(255,255,255,0.22)"

NEON_BLUE   = "#3B82F6"
NEON_PURPLE = "#8B5CF6"
NEON_CYAN   = "#06B6D4"

TEXT_PRIMARY   = "#F0F4FF"
TEXT_SECONDARY = "#8B9AB5"
TEXT_MUTED     = "#4A5568"

RED    = "#EF4444"
YELLOW = "#F59E0B"
GREEN  = "#10B981"

# ── Shared style dicts ────────────────────────────────────────────────────────
GLASS_CARD = {
    "background":      BG_SURFACE,
    "backdrop_filter": "blur(12px)",
    "border":          f"1px solid {BORDER}",
    "border_radius":   "16px",
    "transition":      "all 0.2s ease-in-out",
}

GLASS_CARD_HOVER = {
    **GLASS_CARD,
    "border":     f"1px solid {BORDER_HV}",
    "box_shadow": "0 0 24px rgba(59,130,246,0.15)",
}

INPUT_STYLE = {
    "background":    "rgba(255,255,255,0.06)",
    "border":        f"1px solid {BORDER}",
    "border_radius": "10px",
    "color":         TEXT_PRIMARY,
    "font_size":     "17px",
    "padding":       "14px 18px",
    "width":         "100%",
    "outline":       "none",
    "transition":    "border 0.2s ease-in-out",
    "_focus": {
        "border":     f"1px solid {NEON_BLUE}",
        "box_shadow": "0 0 0 3px rgba(59,130,246,0.15)",
    },
    "_placeholder": {"color": TEXT_MUTED},
}

BTN_PRIMARY = {
    "background":     f"linear-gradient(135deg, {NEON_BLUE}, {NEON_PURPLE})",
    "color":          "#fff",
    "border_radius":  "10px",
    "padding":        "14px 30px",
    "font_size":      "17px",
    "font_weight":    "600",
    "cursor":         "pointer",
    "border":         "none",
    "transition":     "all 0.2s ease-in-out",
    "letter_spacing": "0.02em",
    "_hover": {
        "box_shadow": "0 0 20px rgba(139,92,246,0.45)",
        "transform":  "translateY(-1px)",
    },
    "_disabled": {
        "opacity":    "0.5",
        "cursor":     "not-allowed",
        "transform":  "none",
        "box_shadow": "none",
    },
}

BTN_SECONDARY = {
    "background":    "transparent",
    "color":         TEXT_SECONDARY,
    "border":        f"1px solid {BORDER}",
    "border_radius": "10px",
    "padding":       "12px 24px",
    "font_size":     "16px",
    "font_weight":   "500",
    "cursor":        "pointer",
    "transition":    "all 0.2s ease-in-out",
    "_hover": {
        "border":     f"1px solid {NEON_CYAN}",
        "color":      NEON_CYAN,
        "box_shadow": "0 0 12px rgba(6,182,212,0.2)",
    },
}

TABLE_HEADER = {
    "color":          TEXT_SECONDARY,
    "font_size":      "13px",
    "font_weight":    "600",
    "text_transform": "uppercase",
    "letter_spacing": "0.08em",
    "padding":        "12px 16px",
    "border_bottom":  f"1px solid {BORDER}",
}

TABLE_CELL = {
    "color":         TEXT_PRIMARY,
    "font_size":     "15px",
    "padding":       "16px 18px",
    "border_bottom": "1px solid rgba(255,255,255,0.04)",
}

LABEL = {
    "color":          TEXT_SECONDARY,
    "font_size":      "13px",
    "font_weight":    "500",
    "letter_spacing": "0.06em",
    "text_transform": "uppercase",
    "margin_bottom":  "6px",
}

PAGE_STYLE = {
    "min_height":     "100vh",
    "background":     BG_BASE,
    "color":          TEXT_PRIMARY,
    "font_family":    "'Inter', 'DM Sans', sans-serif",
    "font_size":      "17px",
    "padding_bottom": "60px",
}

NAVBAR_STYLE = {
    "background":      "rgba(11,15,25,0.85)",
    "backdrop_filter": "blur(16px)",
    "border_bottom":   f"1px solid {BORDER}",
    "padding":         "0 32px",
    "height":          "64px",
    "display":         "flex",
    "align_items":     "center",
    "position":        "sticky",
    "top":             "0",
    "z_index":         "100",
    "width":           "100%",
}

def score_color(score: float) -> str:
    if score < 0.4:
        return RED
    if score < 0.7:
        return YELLOW
    return GREEN
