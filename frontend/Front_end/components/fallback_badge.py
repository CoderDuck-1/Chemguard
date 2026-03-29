"""
ChemGuard – Fallback Badge Component
"""
import reflex as rx
from ..state import AppState
from ..styles import YELLOW


def fallback_badge() -> rx.Component:
    return rx.cond(
        AppState.fallback_reason != "",
        rx.box(
            rx.hstack(
                rx.icon("triangle-alert", size=16, color=YELLOW),
                rx.text(
                    "Fallback model used: ",
                    font_size="13px",
                    font_weight="600",
                    color=YELLOW,
                ),
                rx.text(
                    AppState.fallback_reason,
                    font_size="13px",
                    color="#FCD34D",
                ),
                spacing="2",
                align="center",
            ),
            background="rgba(245,158,11,0.12)",
            border="1px solid rgba(245,158,11,0.35)",
            border_radius="10px",
            padding="12px 16px",
            margin_bottom="16px",
        ),
        rx.fragment(),
    )
