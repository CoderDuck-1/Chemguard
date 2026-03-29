"""ChemGuard batch page."""

import reflex as rx

from Front_end.components.progress_bar import progress_bar
from Front_end.components.results_table import batch_results_table
from Front_end.state import AppState
from Front_end.styles import (
    BORDER,
    BTN_PRIMARY,
    GLASS_CARD,
    NEON_BLUE,
    NEON_CYAN,
    NEON_PURPLE,
    PAGE_STYLE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def _status_badge(label: str, color: str, icon_name: str) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.icon(icon_name, size=14, color=color),
            rx.text(label, font_size="13px", font_weight="600", color=color),
            spacing="2",
            align="center",
        ),
        background=f"{color}18",
        border=f"1px solid {color}44",
        border_radius="8px",
        padding="6px 14px",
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
                rx.link("Batch", href="/batch", color=NEON_BLUE, font_size="14px", font_weight="500", text_decoration="none"),
                rx.link("History", href="/history", color=TEXT_SECONDARY, font_size="14px", text_decoration="none", _hover={"color": TEXT_PRIMARY}),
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


def upload_section() -> rx.Component:
    return rx.box(
        rx.text("Batch SMILES", font_size="22px", font_weight="700", color=TEXT_PRIMARY, margin_bottom="8px"),
        rx.text(
            "Paste multiple SMILES or upload a CSV with a 'smiles' column. "
            "The backend queues the job and this page polls every second.",
            font_size="14px",
            color=TEXT_SECONDARY,
            margin_bottom="24px",
            line_height="1.6",
        ),
        rx.cond(
            AppState.csv_error != "",
            rx.box(
                rx.hstack(
                    rx.icon("circle-x", size=16, color="#EF4444"),
                    rx.text(AppState.csv_error, font_size="13px", color="#FCA5A5", font_weight="500"),
                    spacing="2",
                    align="center",
                ),
                background="rgba(239,68,68,0.12)",
                border="1px solid rgba(239,68,68,0.35)",
                border_radius="10px",
                padding="12px 16px",
                margin_bottom="16px",
            ),
            rx.fragment(),
        ),
        rx.cond(
            AppState.batch_error != "",
            rx.box(
                rx.hstack(
                    rx.icon("circle-x", size=16, color="#EF4444"),
                    rx.text(AppState.batch_error, font_size="13px", color="#FCA5A5", font_weight="500"),
                    spacing="2",
                    align="center",
                ),
                background="rgba(239,68,68,0.12)",
                border="1px solid rgba(239,68,68,0.35)",
                border_radius="10px",
                padding="12px 16px",
                margin_bottom="16px",
            ),
            rx.fragment(),
        ),
        rx.box(
            rx.text(
                "Paste SMILES",
                font_size="12px",
                font_weight="600",
                color=TEXT_SECONDARY,
                margin_bottom="8px",
                text_transform="uppercase",
                letter_spacing="0.06em",
            ),
            rx.text_area(
                placeholder="CCO\nCC(=O)Oc1ccccc1C(=O)O\nCn1cnc2c1c(=O)n(c(=O)n2C)C",
                value=AppState.batch_text_input,
                on_change=AppState.set_batch_text,
                rows="7",
                font_family="'JetBrains Mono','Fira Code',monospace",
                background="rgba(255,255,255,0.06)",
                border=f"1px solid {BORDER}",
                border_radius="12px",
                color=TEXT_PRIMARY,
                font_size="14px",
                padding="14px 16px",
                resize="vertical",
                width="100%",
                _focus={"border": f"1px solid {NEON_BLUE}", "box_shadow": "0 0 0 3px rgba(59,130,246,0.15)"},
            ),
            margin_bottom="18px",
        ),
        rx.button(
            rx.cond(
                AppState.batch_loading,
                rx.hstack(
                    rx.spinner(size="3", color="white"),
                    rx.text("Submitting text"),
                    spacing="2",
                    align="center",
                ),
                rx.text("Submit Text Batch"),
            ),
            on_click=AppState.submit_batch_text,
            disabled=AppState.batch_loading,
            width="100%",
            margin_bottom="24px",
            **BTN_PRIMARY,
        ),
        rx.text(
            "Or upload CSV",
            font_size="12px",
            font_weight="600",
            color=TEXT_SECONDARY,
            margin_bottom="10px",
            text_transform="uppercase",
            letter_spacing="0.06em",
        ),
        rx.upload(
            rx.box(
                rx.icon("upload-cloud", size=36, color="rgba(255,255,255,0.25)"),
                rx.text("Drag and drop CSV here, or click to browse", font_size="14px", color=TEXT_SECONDARY, margin_top="12px"),
                rx.text("CSV only, field name: smiles, max 100 rows", font_size="12px", color=TEXT_MUTED, margin_top="4px"),
                display="flex",
                flex_direction="column",
                align_items="center",
                padding="40px 24px",
            ),
            id="csv_upload",
            accept={".csv": ["text/csv"]},
            max_files=1,
            border=f"2px dashed {BORDER}",
            border_radius="12px",
            background="rgba(255,255,255,0.03)",
            cursor="pointer",
            transition="all 0.2s ease",
            _hover={"border": f"2px dashed {NEON_BLUE}88", "background": "rgba(59,130,246,0.06)"},
            margin_bottom="20px",
        ),
        rx.cond(
            rx.selected_files("csv_upload").length() > 0,
            rx.box(
                rx.text(
                    "Selected file:",
                    font_size="12px",
                    font_weight="600",
                    color=TEXT_SECONDARY,
                    margin_bottom="4px",
                ),
                rx.foreach(
                    rx.selected_files("csv_upload"),
                    lambda file_name: rx.text(
                        file_name,
                        font_size="13px",
                        color=NEON_CYAN,
                        font_family="'JetBrains Mono','Fira Code',monospace",
                    ),
                ),
                background="rgba(255,255,255,0.04)",
                border=f"1px solid {BORDER}",
                border_radius="10px",
                padding="10px 14px",
                margin_bottom="16px",
            ),
            rx.fragment(),
        ),
        rx.button(
            rx.cond(
                AppState.batch_loading,
                rx.hstack(
                    rx.spinner(size="3", color="white"),
                    rx.text("Uploading CSV"),
                    spacing="2",
                    align="center",
                ),
                rx.text("Submit CSV Batch"),
            ),
            on_click=AppState.handle_upload(rx.upload_files(upload_id="csv_upload")),
            disabled=AppState.batch_loading,
            width="100%",
            **BTN_PRIMARY,
        ),
        **GLASS_CARD,
        padding="32px",
        margin_bottom="28px",
    )


def progress_section() -> rx.Component:
    return rx.cond(
        (AppState.batch_status == "running") | (AppState.batch_status == "queued"),
        rx.box(
            rx.hstack(
                rx.text("Job Status", font_size="16px", font_weight="700", color=TEXT_PRIMARY),
                rx.spacer(),
                rx.cond(
                    AppState.batch_status == "running",
                    _status_badge("Running", NEON_BLUE, "loader-circle"),
                    _status_badge("Queued", NEON_PURPLE, "clock"),
                ),
                width="100%",
                margin_bottom="20px",
            ),
            rx.text("Job ID: " + AppState.batch_job_id, font_size="12px", color=TEXT_MUTED, font_family="monospace", margin_bottom="16px"),
            progress_bar(),
            **GLASS_CARD,
            padding="28px",
            margin_bottom="28px",
        ),
        rx.fragment(),
    )


def results_section() -> rx.Component:
    return rx.cond(
        AppState.batch_status == "complete",
        rx.box(
            rx.hstack(
                rx.text("Results", font_size="20px", font_weight="700", color=TEXT_PRIMARY),
                rx.spacer(),
                _status_badge("Complete", "#10B981", "check-circle"),
                width="100%",
                margin_bottom="16px",
            ),
            batch_results_table(),
        ),
        rx.cond(
            AppState.batch_status == "failed",
            rx.box(
                rx.hstack(
                    rx.icon("circle-x", size=20, color="#EF4444"),
                    rx.text("Batch job failed. Please try again.", font_size="14px", color="#FCA5A5"),
                    spacing="2",
                    align="center",
                ),
                background="rgba(239,68,68,0.10)",
                border="1px solid rgba(239,68,68,0.30)",
                border_radius="12px",
                padding="20px",
            ),
            rx.fragment(),
        ),
    )


def batch_page() -> rx.Component:
    return rx.box(
        _navbar(),
        rx.box(
            rx.text("Batch Screening", font_size="28px", font_weight="800", color=TEXT_PRIMARY, letter_spacing="-0.02em", margin_bottom="4px"),
            rx.text("Screen multiple drug candidates simultaneously.", font_size="15px", color=TEXT_SECONDARY, margin_bottom="32px"),
            upload_section(),
            progress_section(),
            results_section(),
            max_width="800px",
            margin="0 auto",
            padding="48px 24px",
        ),
        **PAGE_STYLE,
    )
