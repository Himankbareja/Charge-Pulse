import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st  # noqa: E402

from dashboard.components import require_data  # noqa: E402
from dashboard.data import load_overview_stats  # noqa: E402

st.set_page_config(page_title="ChargePulse", page_icon="⚡", layout="wide")

require_data()

st.title("⚡ ChargePulse")
st.caption("Simulated product analytics for an EV-charging network in India")

stats = load_overview_stats()

col1, col2, col3 = st.columns(3)
col1.metric("Sessions", f"{stats['sessions']:,}")
col2.metric("Drivers", f"{stats['drivers']:,}")
col3.metric("Stations", f"{stats['stations']:,}")
st.caption(f"Simulated activity from {stats['start'][:10]} to {stats['end'][:10]}")

st.divider()

st.markdown(
    """
Use the sidebar to explore:

- **Funnel** — conversion through each step of a charging session
- **Cohort Retention** — how signup cohorts return to charge again over time
- **Station Reliability** — uptime and fault activity across the real station network
- **A/B Test** — results of a simulated feature experiment
- **AI Insights** — auto-generated narrative reports on detected anomalies
    """
)
