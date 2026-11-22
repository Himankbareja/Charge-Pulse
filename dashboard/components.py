import streamlit as st

from dashboard.data import has_data

ACCENT = "#0EA5A4"


def require_data() -> None:
    if not has_data():
        st.warning("No data yet — run `python scripts/seed_data.py` first to generate the simulated dataset.")
        st.stop()


def uptime_color(pct: float, lo: float, hi: float) -> list[int]:
    t = 1.0 if hi <= lo else (pct - lo) / (hi - lo)
    t = max(0.0, min(1.0, t))
    red = int(220 - 120 * t)
    green = int(80 + 100 * t)
    blue = int(80 + 60 * t)
    return [red, green, blue, 180]
