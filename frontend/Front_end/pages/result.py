"""
ChemGuard – Result Page  /result
"""
import reflex as rx
from Front_end.state  import AppState
from Front_end.styles import (
    PAGE_STYLE,
    TEXT_PRIMARY, TEXT_SECONDARY,
    NEON_BLUE, NEON_PURPLE, NEON_CYAN, BORDER,
    BTN_SECONDARY,
)
from Front_end.components.score_gauge    import score_card
from Front_end.components.property_bars  import property_bars
from Front_end.components.mol_viewer     import mol_viewer
from Front_end.components.fallback_badge import fallback_badge


def _navbar() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.hstack(
                rx.box(
                    rx.text("⬡", font_size="22px", color=NEON_CYAN),
                    width="36px", height="36px",
                    border_radius="10px",
                    background=f"linear-gradient(135deg,{NEON_BLUE}33,{NEON_PURPLE}33)",
                    border=f"1px solid {NEON_BLUE}55",
                    display="flex", align_items="center", justify_content="center",
                ),
                rx.text("ChemGuard", font_size="18px", font_weight="700",
                        color=TEXT_PRIMARY, letter_spacing="-0.02em"),
                spacing="3", align="center",
            ),
            rx.spacer(),
            rx.hstack(
                rx.link("Home",    href="/",        color=TEXT_SECONDARY,
                        font_size="14px", text_decoration="none",
                        _hover={"color": TEXT_PRIMARY}),
                rx.link("Batch",   href="/batch",   color=TEXT_SECONDARY,
                        font_size="14px", text_decoration="none",
                        _hover={"color": TEXT_PRIMARY}),
                rx.link("History", href="/history", color=TEXT_SECONDARY,
                        font_size="14px", text_decoration="none",
                        _hover={"color": TEXT_PRIMARY}),
                spacing="6",
            ),
            width="100%", max_width="1100px", margin="0 auto",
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


def _section_label(text: str) -> rx.Component:
    return rx.text(
        text,
        font_size="11px", font_weight="700", color=TEXT_SECONDARY,
        text_transform="uppercase", letter_spacing="0.10em",
        margin_bottom="12px",
    )


def _smiles_chip() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.icon("atom", size=14, color=NEON_CYAN),
            rx.text(
                AppState.smiles_display,
                font_size="13px",
                color=TEXT_SECONDARY,
                font_family="'JetBrains Mono', monospace",
                overflow="hidden",
                text_overflow="ellipsis",
                white_space="nowrap",
                max_width="600px",
            ),
            spacing="2", align="center",
        ),
        background="rgba(6,182,212,0.07)",
        border="1px solid rgba(6,182,212,0.25)",
        border_radius="8px",
        padding="8px 14px",
        margin_bottom="24px",
    )


def no_result_state() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.icon("flask-conical", size=64, color="rgba(255,255,255,0.12)"),
            rx.text("No prediction data", font_size="24px",
                    font_weight="700", color=TEXT_PRIMARY, margin_top="16px"),
            rx.text("Go to the home page and run a prediction first.",
                    font_size="15px", color=TEXT_SECONDARY, margin_top="8px"),
            rx.link(
                rx.button("Go Home", **BTN_SECONDARY, margin_top="24px"),
                href="/",
            ),
            align="center", spacing="0", padding="80px 24px",
        ),
        display="flex",
        justify_content="center",
        min_height="60vh",
    )


def result_content() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text("Prediction Result", font_size="26px",
                        font_weight="800", color=TEXT_PRIMARY,
                        letter_spacing="-0.02em"),
                _smiles_chip(),
                align="start", spacing="0",
            ),
            rx.spacer(),
            rx.link(
                rx.button(
                    rx.icon("arrow-left", size=14),
                    rx.text("New Prediction"),
                    display="flex", align_items="center", gap="6px",
                    **BTN_SECONDARY,
                ),
                href="/",
            ),
            width="100%", align="start", margin_bottom="12px",
        ),

        fallback_badge(),

        rx.grid(
            rx.box(_section_label("Toxicity Score"),     score_card()),
            rx.box(_section_label("Molecule Structure & Alerts"), mol_viewer()),
            columns="2",
            gap="24px",
            margin_bottom="28px",
            template_columns="1fr 1fr",
        ),

        rx.box(
            _section_label("Property Breakdown"),
            property_bars(),
        ),

        max_width="1000px",
        margin="0 auto",
        padding="48px 24px",
    )


def result_page() -> rx.Component:
    return rx.box(
        _navbar(),
        rx.cond(
            AppState.has_result,
            result_content(),
            no_result_state(),
        ),
        **PAGE_STYLE,
    )
