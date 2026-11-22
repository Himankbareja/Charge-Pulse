import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import ACCENT, require_data  # noqa: E402
from dashboard.data import load_funnel_summary, load_weekly_completion  # noqa: E402

st.set_page_config(page_title="Funnel · ChargePulse", page_icon="⚡", layout="wide")
require_data()

st.title("Funnel")
st.caption("How sessions move through search → view station → start charging → complete payment")

summary = load_funnel_summary()

fig = go.Figure(
    go.Funnel(
        y=summary["stage"],
        x=summary["sessions"],
        textinfo="value+percent initial",
        marker={"color": ACCENT},
    )
)
fig.update_layout(margin=dict(l=0, r=0, t=10, b=10), height=420, paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

rows = summary.to_dict("records")
for i in range(0, len(rows), 2):
    cols = st.columns(2)
    for col, row in zip(cols, rows[i : i + 2]):
        col.metric(row["stage"], f"{row['sessions']:,}", f"{row['pct_of_previous']:.0%} of prior step")

st.divider()
st.subheader("Weekly payment-completion rate")
st.caption("Share of started-charging sessions that went on to complete payment, by week")

weekly = load_weekly_completion()
line = go.Figure(
    go.Scatter(x=weekly["day"], y=weekly["completion_rate"], mode="lines", line={"color": ACCENT, "width": 2})
)
line.update_layout(
    margin=dict(l=0, r=0, t=10, b=10),
    height=320,
    yaxis_tickformat=".0%",
    yaxis_title=None,
    xaxis_title=None,
    paper_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(line, use_container_width=True)
