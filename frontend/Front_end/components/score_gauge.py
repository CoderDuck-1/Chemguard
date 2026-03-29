"""
ChemGuard – Score Gauge Component
"""
import reflex as rx
from Front_end.state  import AppState
from Front_end.styles import TEXT_PRIMARY, TEXT_SECONDARY

CIRCUMFERENCE = 2 * 3.14159 * 80  # r=80 → ~502.65


def score_gauge() -> rx.Component:
    return rx.box(
        rx.html(
            f"""<svg width="220" height="220" viewBox="0 0 220 220"
                  xmlns="http://www.w3.org/2000/svg"
                  style="display:block;overflow:visible">
              <defs>
                <linearGradient id="gaugeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%"   stop-color="#3B82F6"/>
                  <stop offset="100%" stop-color="#8B5CF6"/>
                </linearGradient>
                <filter id="glow">
                  <feGaussianBlur stdDeviation="3" result="blur"/>
                  <feMerge>
                    <feMergeNode in="blur"/>
                    <feMergeNode in="SourceGraphic"/>
                  </feMerge>
                </filter>
              </defs>
              <circle cx="110" cy="110" r="80" fill="none"
                      stroke="rgba(255,255,255,0.07)"
                      stroke-width="14" stroke-linecap="round"/>
              <circle id="cg-arc" cx="110" cy="110" r="80" fill="none"
                      stroke="url(#gaugeGrad)" stroke-width="14"
                      stroke-linecap="round"
                      stroke-dasharray="{CIRCUMFERENCE:.2f}"
                      stroke-dashoffset="{CIRCUMFERENCE:.2f}"
                      transform="rotate(-90 110 110)"
                      filter="url(#glow)"
                      style="transition:stroke-dashoffset 1.1s cubic-bezier(.4,0,.2,1)"/>
            </svg>"""
        ),
        rx.box(
            rx.text(
                AppState.health_score_pct.to(str) + "%",
                font_size="34px",
                font_weight="700",
                color=AppState.score_color,
                line_height="1",
            ),
            rx.text(
                "Toxicity Score",
                font_size="11px",
                color=TEXT_SECONDARY,
                font_weight="600",
                letter_spacing="0.09em",
                text_transform="uppercase",
                margin_top="5px",
            ),
            position="absolute",
            top="50%",
            left="50%",
            transform="translate(-50%,-50%)",
            display="flex",
            flex_direction="column",
            align_items="center",
        ),
        position="relative",
        width="220px",
        height="220px",
    )


def _meta_cell(label: str, value, color=TEXT_PRIMARY) -> rx.Component:
    return rx.box(
        rx.text(label, font_size="11px", color=TEXT_SECONDARY,
                text_transform="uppercase", letter_spacing="0.07em"),
        rx.text(value, font_size="14px", font_weight="600",
                color=color, margin_top="2px"),
        flex="1",
        text_align="center",
    )


def score_card() -> rx.Component:
    return rx.box(
        rx.box(
            score_gauge(),
            display="flex",
            justify_content="center",
            margin_bottom="24px",
        ),
        rx.box(
            rx.text(
                AppState.toxicity_band,
                font_size="15px",
                font_weight="700",
                color=AppState.score_color,
                text_align="center",
            ),
            rx.text(
                AppState.toxicity_summary,
                font_size="13px",
                color=TEXT_SECONDARY,
                line_height="1.6",
                text_align="center",
                margin_top="8px",
            ),
            rx.cond(
                AppState.top_risk_drivers.length() > 0,
                rx.box(
                    rx.text(
                        "Primary risk drivers: " + AppState.top_risk_drivers_text,
                        font_size="12px",
                        font_weight="600",
                        color=TEXT_PRIMARY,
                        text_align="center",
                        margin_top="12px",
                    ),
                ),
                rx.fragment(),
            ),
            margin_bottom="20px",
        ),
        rx.hstack(
            _meta_cell("Model", AppState.model_used),
            _meta_cell(
                "Cached",
                rx.cond(AppState.is_cached, "Yes", "No"),
                rx.cond(AppState.is_cached, "#10B981", TEXT_SECONDARY),
            ),
            _meta_cell("Latency", AppState.inference_ms.to(str) + " ms"),
            width="100%",
            padding_top="16px",
            border_top="1px solid rgba(255,255,255,0.07)",
        ),
        rx.text(
            "This is a computational screening score and does not replace laboratory safety testing.",
            font_size="11px",
            color=TEXT_SECONDARY,
            text_align="center",
            line_height="1.5",
            margin_top="18px",
        ),
        background="rgba(255,255,255,0.05)",
        backdrop_filter="blur(12px)",
        border="1px solid rgba(255,255,255,0.10)",
        border_radius="16px",
        padding="28px",
        transition="all 0.2s ease-in-out",
    )
