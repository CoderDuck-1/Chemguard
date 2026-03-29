"""
ChemGuard – Progress Bar Component
"""
import reflex as rx
from Front_end.state  import AppState
from Front_end.styles import NEON_BLUE, NEON_PURPLE, TEXT_SECONDARY


def progress_bar() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.text(
                "Processing…",
                font_size="13px",
                color=TEXT_SECONDARY,
                font_weight="500",
            ),
            rx.spacer(),
            rx.text(
                AppState.batch_progress.to(str)
                + " / "
                + AppState.batch_total.to(str)
                + "  ("
                + AppState.batch_progress_pct.to(str)
                + "%)",
                font_size="13px",
                color=TEXT_SECONDARY,
                font_weight="600",
            ),
            width="100%",
            margin_bottom="8px",
        ),
        rx.box(
            rx.box(
                width=AppState.batch_progress_pct.to(str) + "%",
                height="100%",
                background=f"linear-gradient(90deg, {NEON_BLUE}, {NEON_PURPLE})",
                border_radius="4px",
                transition="width 0.6s cubic-bezier(0.4,0,0.2,1)",
                box_shadow=f"0 0 10px {NEON_BLUE}66",
            ),
            width="100%",
            height="8px",
            background="rgba(255,255,255,0.07)",
            border_radius="4px",
            overflow="hidden",
        ),
    )