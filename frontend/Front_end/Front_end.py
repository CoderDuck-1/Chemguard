"""
ChemGuard – Main Reflex Application Entry Point
"""
import reflex as rx

from Front_end.pages.home    import home_page
from Front_end.pages.result  import result_page
from Front_end.pages.batch   import batch_page
from Front_end.pages.history import history_page

FONTS = [
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
    "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap",
]

GLOBAL_CSS = """
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body {
    background: #0B0F19;
    color: #F0F4FF;
    font-family: 'Inter', 'DM Sans', sans-serif;
    font-size: 17px;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: rgba(255,255,255,0.04); }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.25); }
a { text-decoration: none; }
button { font-family: inherit; }
textarea, input, select { font-family: inherit; }
"""

app = rx.App(
    stylesheets=FONTS,
    style={"font_family": "Inter, DM Sans, sans-serif"},
    head_components=[rx.el.style(GLOBAL_CSS)],
)

app.add_page(home_page,    route="/")
app.add_page(result_page,  route="/result")
app.add_page(batch_page,   route="/batch")
app.add_page(history_page, route="/history")
