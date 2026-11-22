import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import require_data  # noqa: E402
from dashboard.data import load_cohort_retention  # noqa: E402

st.set_page_config(page_title="Cohort Retention · ChargePulse", page_icon="⚡", layout="wide")
require_data()

st.title("Cohort Retention")
st.caption("Share of each signup cohort that returns to charge again in later months")

df = load_cohort_retention()
pivot = df.pivot(index="cohort_label", columns="month_offset", values="retention").sort_index()
pivot.columns = [f"Month {c}" for c in pivot.columns]

fig = px.imshow(
    pivot,
    color_continuous_scale="Teal",
    labels=dict(x="Months since signup", y="Signup cohort", color="Retention"),
    text_auto=".0%",
    aspect="auto",
)
fig.update_layout(margin=dict(l=0, r=0, t=10, b=10), height=500, paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

st.caption("Darker = a larger share of that cohort was still active that month.")
