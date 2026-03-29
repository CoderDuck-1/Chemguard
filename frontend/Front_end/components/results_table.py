"""ChemGuard results table components."""

import reflex as rx

from Front_end.state import AppState, BatchResultItem, HistoryItem
from Front_end.styles import (
    BORDER,
    GREEN,
    NEON_BLUE,
    NEON_CYAN,
    RED,
    TABLE_CELL,
    TABLE_HEADER,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    YELLOW,
)


def _score_badge(score_var) -> rx.Component:
    color = rx.cond(score_var < 0.4, GREEN, rx.cond(score_var < 0.7, YELLOW, RED))
    background = rx.cond(score_var < 0.4, f"{GREEN}18", rx.cond(score_var < 0.7, f"{YELLOW}18", f"{RED}18"))
    border_color = rx.cond(score_var < 0.4, f"{GREEN}55", rx.cond(score_var < 0.7, f"{YELLOW}55", f"{RED}55"))
    pct_label = (score_var * 100).to(int).to(str) + "%"

    return rx.box(
        rx.text(pct_label, font_size="13px", font_weight="700", color=color),
        background=background,
        border="1px solid " + border_color,
        border_radius="6px",
        padding="3px 10px",
        display="inline-block",
    )


def _sort_icon(column: str) -> rx.Component:
    return rx.cond(
        AppState.sort_by == column,
        rx.cond(
            AppState.sort_order == "desc",
            rx.icon("chevron-down", size=12, color=NEON_BLUE),
            rx.icon("chevron-up", size=12, color=NEON_BLUE),
        ),
        rx.icon("chevrons-up-down", size=12, color=TEXT_SECONDARY),
    )


def _header_cell(label: str, column: str) -> rx.Component:
    return rx.el.th(
        rx.hstack(rx.text(label), _sort_icon(column), spacing="1", align="center"),
        **TABLE_HEADER,
        cursor="pointer",
        on_click=AppState.set_sort(column),
        _hover={"color": NEON_CYAN},
    )


def _batch_row(item: BatchResultItem) -> rx.Component:
    return rx.el.tr(
        rx.el.td(
            rx.button(
                item.smiles,
                on_click=AppState.load_history_detail(item.id),
                font_size="12px",
                color=NEON_CYAN,
                font_family="monospace",
                background="transparent",
                border="none",
                padding="0",
                max_width="280px",
                overflow="hidden",
                text_overflow="ellipsis",
                white_space="nowrap",
                cursor="pointer",
                text_align="left",
                _hover={"color": TEXT_PRIMARY, "text_decoration": "underline"},
            ),
            **TABLE_CELL,
        ),
        rx.el.td(_score_badge(item.health_score), **TABLE_CELL),
        rx.el.td(rx.text(item.model_used, font_size="13px", color=TEXT_PRIMARY), **TABLE_CELL),
        rx.el.td(
            rx.text(
                rx.cond(item.cached, "Yes", "No"),
                font_size="13px",
                color=rx.cond(item.cached, "#10B981", TEXT_SECONDARY),
            ),
            **TABLE_CELL,
        ),
        _hover={"background": "rgba(255,255,255,0.03)"},
    )


def _history_row(item: HistoryItem) -> rx.Component:
    return rx.el.tr(
        rx.el.td(
            rx.text(
                item.smiles,
                font_size="12px",
                color=TEXT_SECONDARY,
                font_family="monospace",
                max_width="260px",
                overflow="hidden",
                text_overflow="ellipsis",
                white_space="nowrap",
            ),
            **TABLE_CELL,
        ),
        rx.el.td(_score_badge(item.health_score), **TABLE_CELL),
        rx.el.td(rx.text(item.created_at, font_size="13px", color=TEXT_SECONDARY), **TABLE_CELL),
        rx.el.td(
            rx.hstack(
                rx.button(
                    "View",
                    on_click=AppState.load_history_detail(item.id),
                    font_size="12px",
                    color=NEON_CYAN,
                    background="transparent",
                    border=f"1px solid {NEON_CYAN}44",
                    border_radius="6px",
                    padding="4px 12px",
                    cursor="pointer",
                    _hover={"background": f"{NEON_CYAN}18"},
                ),
                rx.button(
                    "Reuse",
                    on_click=AppState.reuse_smiles(item.smiles),
                    font_size="12px",
                    color=NEON_BLUE,
                    background="transparent",
                    border=f"1px solid {NEON_BLUE}44",
                    border_radius="6px",
                    padding="4px 12px",
                    cursor="pointer",
                    _hover={"background": f"{NEON_BLUE}18"},
                ),
                spacing="2",
            ),
            **TABLE_CELL,
        ),
        _hover={"background": "rgba(255,255,255,0.03)"},
    )


def batch_results_table() -> rx.Component:
    return rx.box(
        rx.cond(
            AppState.sorted_batch_results.length() > 0,
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        _header_cell("SMILES", "smiles"),
                        _header_cell("Toxicity Score", "health_score"),
                        _header_cell("Model", "model_used"),
                        _header_cell("Cached", "cached"),
                    )
                ),
                rx.el.tbody(rx.foreach(AppState.sorted_batch_results, _batch_row)),
                width="100%",
                border_collapse="collapse",
            ),
            rx.box(rx.text("No results yet.", font_size="14px", color=TEXT_SECONDARY, text_align="center", padding="32px")),
        ),
        background="rgba(255,255,255,0.05)",
        backdrop_filter="blur(12px)",
        border=f"1px solid {BORDER}",
        border_radius="16px",
        overflow="hidden",
        overflow_x="auto",
    )


def history_table() -> rx.Component:
    return rx.box(
        rx.cond(
            AppState.sorted_history.length() > 0,
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        _header_cell("SMILES", "smiles"),
                        _header_cell("Toxicity Score", "health_score"),
                        _header_cell("Date", "created_at"),
                        rx.el.th("", **TABLE_HEADER),
                    )
                ),
                rx.el.tbody(rx.foreach(AppState.sorted_history, _history_row)),
                width="100%",
                border_collapse="collapse",
            ),
            rx.box(rx.text("No history found.", font_size="14px", color=TEXT_SECONDARY, text_align="center", padding="32px")),
        ),
        background="rgba(255,255,255,0.05)",
        backdrop_filter="blur(12px)",
        border=f"1px solid {BORDER}",
        border_radius="16px",
        overflow="hidden",
        overflow_x="auto",
    )
