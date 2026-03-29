"""ChemGuard history page."""

import reflex as rx

from Front_end.components.results_table import history_table
from Front_end.state import AppState
from Front_end.styles import (
    BORDER,
    BTN_SECONDARY,
    NEON_BLUE,
    NEON_CYAN,
    NEON_PURPLE,
    PAGE_STYLE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def _navbar() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.hstack(
                rx.box(
                    rx.text("[]", font_size="22px", color=NEON_CYAN),
                    width="36px",
                    height="36px",
                    border_radius="10px",
                    background=f"linear-gradient(135deg,{NEON_BLUE}33,{NEON_PURPLE}33)",
                    border=f"1px solid {NEON_BLUE}55",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                ),
                rx.text(
                    "ChemGuard",
                    font_size="18px",
                    font_weight="700",
                    color=TEXT_PRIMARY,
                    letter_spacing="-0.02em",
                ),
                spacing="3",
                align="center",
            ),
            rx.spacer(),
            rx.hstack(
                rx.link("Home", href="/", color=TEXT_SECONDARY, font_size="14px", text_decoration="none", _hover={"color": TEXT_PRIMARY}),
                rx.link("Batch", href="/batch", color=TEXT_SECONDARY, font_size="14px", text_decoration="none", _hover={"color": TEXT_PRIMARY}),
                rx.link("History", href="/history", color=NEON_BLUE, font_size="14px", font_weight="500", text_decoration="none"),
                spacing="6",
            ),
            width="100%",
            max_width="1100px",
            margin="0 auto",
        ),
        background="rgba(11,15,25,0.85)",
        backdrop_filter="blur(16px)",
        border_bottom=f"1px solid {BORDER}",
        padding="0 32px",
        height="64px",
        display="flex",
        align_items="center",
        position="sticky",
        top="0",
        z_index="100",
        width="100%",
    )


def history_page() -> rx.Component:
    return rx.box(
        _navbar(),
        rx.box(
            rx.hstack(
                rx.vstack(
                    rx.text("Prediction History", font_size="28px", font_weight="800", color=TEXT_PRIMARY, letter_spacing="-0.02em"),
                    rx.text("Your previous drug candidate screenings.", font_size="15px", color=TEXT_SECONDARY),
                    align="start",
                    spacing="1",
                ),
                rx.spacer(),
                rx.button(
                    rx.icon("refresh-cw", size=14),
                    rx.text("Refresh"),
                    on_click=AppState.load_history,
                    display="flex",
                    align_items="center",
                    gap="6px",
                    **BTN_SECONDARY,
                ),
                width="100%",
                align="center",
                margin_bottom="32px",
            ),
            rx.cond(
                AppState.history_loading,
                rx.box(
                    rx.hstack(
                        rx.spinner(size="3", color=NEON_BLUE),
                        rx.text("Loading history...", font_size="14px", color=TEXT_SECONDARY),
                        spacing="3",
                        align="center",
                    ),
                    padding="40px",
                    display="flex",
                    justify_content="center",
                ),
                rx.fragment(),
            ),
            rx.cond(
                AppState.history_detail_loading,
                rx.box(
                    rx.hstack(
                        rx.spinner(size="3", color=NEON_BLUE),
                        rx.text("Opening prediction details...", font_size="14px", color=TEXT_SECONDARY),
                        spacing="3",
                        align="center",
                    ),
                    padding="18px 0",
                ),
                rx.fragment(),
            ),
            rx.cond(
                AppState.history_error != "",
                rx.box(
                    rx.hstack(
                        rx.icon("circle-x", size=16, color="#EF4444"),
                        rx.text(AppState.history_error, font_size="13px", color="#FCA5A5"),
                        spacing="2",
                        align="center",
                    ),
                    background="rgba(239,68,68,0.12)",
                    border="1px solid rgba(239,68,68,0.30)",
                    border_radius="10px",
                    padding="14px 18px",
                    margin_bottom="20px",
                ),
                rx.fragment(),
            ),
            rx.cond(~AppState.history_loading, history_table(), rx.fragment()),
            max_width="900px",
            margin="0 auto",
            padding="48px 24px",
        ),
        on_mount=AppState.load_history,
        **PAGE_STYLE,
    )
