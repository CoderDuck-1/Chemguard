"""ChemGuard molecule viewer with structural alerts."""

import reflex as rx

from Front_end.state import AppState
from Front_end.styles import BORDER, TEXT_PRIMARY, TEXT_SECONDARY


def _alert_card(alert) -> rx.Component:
    severity_color = rx.cond(alert.severity == "high", "#F87171", "#FBBF24")

    return rx.box(
        rx.hstack(
            rx.text(
                alert.name,
                font_size="15px",
                font_weight="700",
                color=TEXT_PRIMARY,
            ),
            rx.spacer(),
            rx.text(
                alert.severity.upper(),
                font_size="11px",
                font_weight="700",
                color=severity_color,
            ),
            width="100%",
            align="center",
        ),
        rx.text(
            alert.risk_type,
            font_size="12px",
            font_weight="600",
            color=severity_color,
            margin_top="4px",
        ),
        rx.text(
            "Linked endpoints: " + alert.linked_endpoints_text,
            font_size="11px",
            color=TEXT_SECONDARY,
            margin_top="6px",
        ),
        rx.text(
            alert.explanation,
            font_size="12px",
            color=TEXT_SECONDARY,
            line_height="1.6",
            margin_top="8px",
        ),
        background="rgba(255,255,255,0.04)",
        border="1px solid rgba(255,255,255,0.08)",
        border_radius="12px",
        padding="14px",
        width="100%",
    )


def mol_viewer() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.cond(
                AppState.mol_svg != "",
                rx.box(
                    rx.html(AppState.mol_svg),
                    display="flex",
                    justify_content="center",
                    align_items="center",
                    padding="12px",
                    width="100%",
                ),
                rx.box(
                    rx.icon("flask-conical", size=48, color="rgba(255,255,255,0.15)"),
                    rx.text(
                        "No molecule structure available",
                        font_size="14px",
                        color=TEXT_SECONDARY,
                        margin_top="12px",
                    ),
                    display="flex",
                    flex_direction="column",
                    align_items="center",
                    justify_content="center",
                    height="220px",
                    width="100%",
                ),
            ),
            rx.cond(
                AppState.structural_alerts.length() > 0,
                rx.box(
                    rx.text(
                        "Highlighted in red: structural alerts associated with higher toxicity risk.",
                        font_size="12px",
                        color=TEXT_SECONDARY,
                        margin_bottom="10px",
                    ),
                    rx.vstack(
                        rx.foreach(AppState.structural_alerts, _alert_card),
                        spacing="3",
                        width="100%",
                    ),
                    width="100%",
                ),
                rx.box(
                    rx.text(
                        "No structural alerts were detected for this molecule with the current rule set.",
                        font_size="12px",
                        color=TEXT_SECONDARY,
                    ),
                    width="100%",
                ),
            ),
            spacing="4",
            width="100%",
        ),
        background="rgba(255,255,255,0.05)",
        backdrop_filter="blur(12px)",
        border=f"1px solid {BORDER}",
        border_radius="16px",
        overflow="hidden",
        padding="12px",
        width="100%",
    )
