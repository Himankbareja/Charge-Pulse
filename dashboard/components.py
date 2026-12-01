import streamlit as st

from dashboard.data import has_data
from db import init_db

ACCENT = "#0EA5A4"


def require_data() -> None:
    init_db()
    if has_data():
        return

    try:
        from abtest.simulate import run_experiment
        from simulate.seed import END_DATE, START_DATE, run

        with st.spinner("Preparing the sample charging network dataset. This can take a few minutes on first launch..."):
            run()
            run_experiment(START_DATE)
    except Exception:
        st.error(
            "ChargePulse could not prepare its sample dataset. Check that the OpenChargeMap API key "
            "is configured in your environment or Streamlit secrets, then restart the app."
        )
        st.stop()

    has_data.clear()
    st.success(f"Sample dataset ready ({START_DATE:%b %Y}–{END_DATE:%b %Y}).")


def uptime_color(pct: float, lo: float, hi: float) -> list[int]:
    t = 1.0 if hi <= lo else (pct - lo) / (hi - lo)
    t = max(0.0, min(1.0, t))
    red = int(220 - 120 * t)
    green = int(80 + 100 * t)
    blue = int(80 + 60 * t)
    return [red, green, blue, 180]
