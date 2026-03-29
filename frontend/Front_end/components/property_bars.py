"""
ChemGuard – Property Bars Component
"""
import reflex as rx
from Front_end.state  import AppState, BreakdownItem
from Front_end.styles import TEXT_PRIMARY, TEXT_SECONDARY, RED, YELLOW, GREEN


def _score_color_var(score_var) -> rx.Var:
    return rx.cond(
        score_var < 0.4,
        RED,
        rx.cond(score_var < 0.7, YELLOW, GREEN),
    )


def _score_pct_var(score_var) -> rx.Var:
    return (score_var * 100).to(int).to(str) + "%"


def _property_row(item: BreakdownItem) -> rx.Component:
    color_var = _score_color_var(item.score)
    pct_var   = _score_pct_var(item.score)

    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(
                    item.display_name,
                    font_size="13px",
                    font_weight="600",
                    color=TEXT_PRIMARY,
                ),
                rx.text(
                    "Dataset: " + item.dataset_name,
                    font_size="11px",
                    color=TEXT_SECONDARY,
                ),
                align="start",
                spacing="1",
            ),
            rx.spacer(),
            rx.text(
                item.score_pct_text,
                font_size="12px",
                font_weight="700",
                color=color_var,
            ),
            width="100%",
            margin_bottom="8px",
        ),
        rx.box(
            rx.box(
                width=pct_var,
                height="100%",
                background=rx.cond(
                    item.score < 0.4,
                    f"linear-gradient(90deg,{RED}cc,{RED})",
                    rx.cond(
                        item.score < 0.7,
                        f"linear-gradient(90deg,{YELLOW}cc,{YELLOW})",
                        f"linear-gradient(90deg,{GREEN}cc,{GREEN})",
                    ),
                ),
                border_radius="4px",
                transition="width 0.9s cubic-bezier(0.4,0,0.2,1)",
                box_shadow=rx.cond(
                    item.score < 0.4,
                    f"0 0 8px {RED}66",
                    rx.cond(
                        item.score < 0.7,
                        f"0 0 8px {YELLOW}66",
                        f"0 0 8px {GREEN}66",
                    ),
                ),
            ),
            width="100%",
            height="8px",
            background="rgba(255,255,255,0.07)",
            border_radius="4px",
            overflow="hidden",
        ),
        rx.hstack(
            rx.text(
                "Raw: " + item.raw_text,
                font_size="11px",
                color=TEXT_SECONDARY,
            ),
            rx.spacer(),
            rx.text(
                "Desirability: " + item.desirability_pct_text,
                font_size="11px",
                color=TEXT_SECONDARY,
            ),
            width="100%",
            margin_top="6px",
        ),
        rx.text(
            item.interpretation,
            font_size="11px",
            color=TEXT_SECONDARY,
            line_height="1.6",
            margin_top="10px",
        ),
        padding="14px 16px",
        border_bottom="1px solid rgba(255,255,255,0.04)",
        transition="background 0.2s ease",
        _hover={"background": "rgba(255,255,255,0.03)"},
    )


def property_bars() -> rx.Component:
    return rx.box(
        rx.cond(
            AppState.breakdown_items.length() > 0,
            rx.foreach(AppState.breakdown_items, _property_row),
            rx.box(
                rx.text(
                    "No property breakdown available.",
                    font_size="14px",
                    color=TEXT_SECONDARY,
                    text_align="center",
                    padding="24px",
                ),
            ),
        ),
        background="rgba(255,255,255,0.05)",
        backdrop_filter="blur(12px)",
        border="1px solid rgba(255,255,255,0.10)",
        border_radius="16px",
        overflow="hidden",
    )
