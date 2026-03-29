"""ChemGuard home page."""

import reflex as rx

from Front_end.state import AppState
from Front_end.styles import (
    BORDER,
    BTN_PRIMARY,
    BTN_SECONDARY,
    GLASS_CARD,
    INPUT_STYLE,
    LABEL,
    NAVBAR_STYLE,
    NEON_BLUE,
    NEON_CYAN,
    NEON_PURPLE,
    PAGE_STYLE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

EXAMPLE_SMILES = [
    ("Aspirin", "CC(=O)Oc1ccccc1C(=O)O"),
    ("Caffeine", "Cn1cnc2c1c(=O)n(c(=O)n2C)C"),
    ("Ibuprofen", "CC(C)Cc1ccc(cc1)C(C)C(=O)O"),
    ("Paracetamol", "CC(=O)Nc1ccc(O)cc1"),
]

def navbar() -> rx.Component:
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
                rx.link("Home", href="/", color=NEON_BLUE, font_size="14px", font_weight="500", text_decoration="none"),
                rx.link(
                    "Batch",
                    href="/batch",
                    color=TEXT_SECONDARY,
                    font_size="14px",
                    text_decoration="none",
                    _hover={"color": TEXT_PRIMARY},
                ),
                rx.link(
                    "History",
                    href="/history",
                    color=TEXT_SECONDARY,
                    font_size="14px",
                    text_decoration="none",
                    _hover={"color": TEXT_PRIMARY},
                ),
                spacing="6",
            ),
            width="100%",
            max_width="1100px",
            margin="0 auto",
        ),
        **NAVBAR_STYLE,
    )


def hero_section() -> rx.Component:
    return rx.box(
        rx.text(
            "AI-Powered Drug Candidate Screening",
            font_size="13px",
            font_weight="600",
            color=NEON_CYAN,
            letter_spacing="0.12em",
            text_transform="uppercase",
            margin_bottom="16px",
        ),
        rx.heading(
            "Predict Drug Viability",
            rx.text(
                " Instantly",
                as_="span",
                background=f"linear-gradient(90deg,{NEON_BLUE},{NEON_PURPLE})",
                background_clip="text",
                webkit_background_clip="text",
                color="transparent",
            ),
            size="8",
            font_weight="800",
            color=TEXT_PRIMARY,
            letter_spacing="-0.03em",
            line_height="1.1",
            margin_bottom="16px",
        ),
        rx.text(
            "Enter a SMILES string to evaluate pharmacokinetic properties and get "
            "a toxicity-focused score in seconds.",
            font_size="16px",
            color=TEXT_SECONDARY,
            max_width="560px",
            line_height="1.7",
            margin_bottom="40px",
        ),
        text_align="center",
        max_width="660px",
        margin="0 auto",
        padding="80px 24px 0",
    )


def predict_card() -> rx.Component:
    return rx.box(
        rx.cond(
            AppState.error != "",
            rx.box(
                rx.hstack(
                    rx.icon("circle-x", size=16, color="#EF4444"),
                    rx.text(AppState.error, font_size="13px", color="#FCA5A5", font_weight="500"),
                    spacing="2",
                    align="center",
                ),
                background="rgba(239,68,68,0.12)",
                border="1px solid rgba(239,68,68,0.35)",
                border_radius="10px",
                padding="12px 16px",
                margin_bottom="20px",
            ),
            rx.fragment(),
        ),
        rx.box(
            rx.text("SMILES String", **LABEL),
            rx.text_area(
                placeholder="e.g. CC(=O)Oc1ccccc1C(=O)O",
                value=AppState.smiles_input,
                on_change=AppState.set_smiles,
                rows="3",
                font_family="'JetBrains Mono','Fira Code',monospace",
                resize="vertical",
                **INPUT_STYLE,
            ),
            margin_bottom="16px",
        ),
        rx.button(
            rx.cond(
                AppState.loading,
                rx.hstack(
                    rx.spinner(size="3", color="white"),
                    rx.text("Predicting..."),
                    spacing="2",
                    align="center",
                ),
                rx.text("Predict"),
            ),
            on_click=AppState.predict,
            disabled=AppState.loading,
            width="100%",
            **BTN_PRIMARY,
        ),
        rx.box(
            rx.text("Quick examples:", font_size="12px", color=TEXT_MUTED, margin_bottom="8px"),
            rx.flex(
                *[
                    rx.button(
                        name,
                        on_click=AppState.set_smiles(smiles),
                        font_size="12px",
                        color=TEXT_SECONDARY,
                        background="rgba(255,255,255,0.04)",
                        border=f"1px solid {BORDER}",
                        border_radius="6px",
                        padding="5px 12px",
                        cursor="pointer",
                        _hover={
                            "background": "rgba(59,130,246,0.12)",
                            "color": NEON_BLUE,
                            "border": f"1px solid {NEON_BLUE}44",
                        },
                    )
                    for name, smiles in EXAMPLE_SMILES
                ],
                wrap="wrap",
                gap="8px",
            ),
            margin_top="24px",
            padding_top="20px",
            border_top="1px solid rgba(255,255,255,0.06)",
        ),
        **GLASS_CARD,
        padding="32px",
        max_width="560px",
        width="100%",
        margin="32px auto 0",
    )


def _health_item(label: str, value, accent: str) -> rx.Component:
    return rx.box(
        rx.text(
            label,
            font_size="11px",
            font_weight="700",
            color=TEXT_MUTED,
            text_transform="uppercase",
            letter_spacing="0.08em",
            margin_bottom="6px",
        ),
        rx.text(value, font_size="14px", font_weight="600", color=accent),
        padding="14px 16px",
        background="rgba(255,255,255,0.04)",
        border=f"1px solid {BORDER}",
        border_radius="12px",
    )


def health_card() -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text("Backend Health", font_size="18px", font_weight="700", color=TEXT_PRIMARY),
                rx.text("Live status from the FastAPI backend.", font_size="14px", color=TEXT_SECONDARY),
                align="start",
                spacing="1",
            ),
            rx.spacer(),
            rx.button(
                rx.cond(
                    AppState.health_loading,
                    rx.hstack(
                        rx.spinner(size="3", color=NEON_CYAN),
                        rx.text("Refreshing"),
                        spacing="2",
                        align="center",
                    ),
                    rx.text("Refresh Status"),
                ),
                on_click=AppState.load_health,
                disabled=AppState.health_loading,
                **BTN_SECONDARY,
            ),
            width="100%",
            margin_bottom="20px",
            align="center",
        ),
        rx.cond(
            AppState.health_error != "",
            rx.box(
                rx.text(AppState.health_error, font_size="13px", color="#FCA5A5"),
                background="rgba(239,68,68,0.12)",
                border="1px solid rgba(239,68,68,0.35)",
                border_radius="10px",
                padding="12px 16px",
                margin_bottom="16px",
            ),
            rx.fragment(),
        ),
        rx.grid(
            _health_item("API", AppState.health_api, NEON_CYAN),
            _health_item("Database", AppState.health_database, NEON_BLUE),
            _health_item("Redis", AppState.health_redis, NEON_PURPLE),
            _health_item("ML Model", AppState.health_ml_model, TEXT_PRIMARY),
            template_columns="repeat(auto-fit, minmax(160px, 1fr))",
            gap="14px",
        ),
        **GLASS_CARD,
        padding="28px",
        max_width="900px",
        width="100%",
        margin="24px auto 0",
    )


def home_page() -> rx.Component:
    return rx.box(
        navbar(),
        rx.box(
            width="500px",
            height="500px",
            border_radius="50%",
            background=f"radial-gradient(circle,{NEON_BLUE}18 0%,transparent 70%)",
            position="fixed",
            top="-100px",
            left="-100px",
            pointer_events="none",
            z_index="0",
        ),
        rx.box(
            width="400px",
            height="400px",
            border_radius="50%",
            background=f"radial-gradient(circle,{NEON_PURPLE}14 0%,transparent 70%)",
            position="fixed",
            bottom="-80px",
            right="-80px",
            pointer_events="none",
            z_index="0",
        ),
        rx.box(
            hero_section(),
            predict_card(),
            health_card(),
            position="relative",
            z_index="1",
            padding_bottom="80px",
        ),
        on_mount=AppState.load_health,
        **PAGE_STYLE,
    )
