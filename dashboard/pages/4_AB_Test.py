import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import math  # noqa: E402

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from abtest.analysis import analyze, load_assignments  # noqa: E402
from abtest.simulate import EXPERIMENT_WEEKS  # noqa: E402
from dashboard.components import ACCENT, require_data  # noqa: E402

st.set_page_config(page_title="A/B Test · ChargePulse", page_icon="⚡", layout="wide")
require_data()

st.title("A/B Test")
st.caption("Simulated experiment: a redesigned station-search UI, tested for two weeks on real session traffic")

df = load_assignments()
if df.empty:
    st.warning("No experiment data yet — run `python scripts/run_ab_test.py` first.")
    st.stop()

result = analyze(df)

if result["insufficient_data"]:
    st.warning(
        f"Not enough data to analyze — control has {result['n_control']:,} sessions, "
        f"treatment has {result['n_treatment']:,}. Re-run `python scripts/run_ab_test.py`."
    )
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Control conversion", f"{result['rate_control']:.1%}", help=f"n = {result['n_control']:,}")
col2.metric(
    "Treatment conversion",
    f"{result['rate_treatment']:.1%}",
    f"{result['lift']:+.1%} pts",
    help=f"n = {result['n_treatment']:,} · relative lift {result['relative_lift']:+.1%}",
)
col3.metric("p-value", f"{result['p_value']:.4f}")

fig = go.Figure(
    go.Bar(
        x=["Control", "Treatment"],
        y=[result["rate_control"], result["rate_treatment"]],
        marker_color=["#94A3B8", ACCENT],
        text=[f"{result['rate_control']:.1%}", f"{result['rate_treatment']:.1%}"],
        textposition="outside",
        width=[0.5, 0.5],
    )
)
fig.update_layout(
    height=360, yaxis_tickformat=".0%", margin=dict(l=0, r=0, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)"
)
st.plotly_chart(fig, use_container_width=True)

if result["significant"] and result["lift"] > 0:
    st.success(
        f"**{result['recommendation']}** — the lift is statistically significant "
        f"(p = {result['p_value']:.4f}, z = {result['z_stat']:.2f})."
    )
elif result["significant"] and result["lift"] < 0:
    st.error(f"**{result['recommendation']}** — treatment performed significantly worse (p = {result['p_value']:.4f}).")
else:
    st.warning(f"**{result['recommendation']}** — the difference is not statistically significant (p = {result['p_value']:.4f}).")

st.divider()
st.subheader("Power analysis")

required_n = result["required_n_per_group"]
required_n_display = "N/A (no measurable effect)" if math.isinf(required_n) else f"{required_n:.0f}"

pcol1, pcol2 = st.columns(2)
pcol1.metric("Achieved power", f"{result['achieved_power']:.1%}")
pcol2.metric("Sample needed per arm for 80% power", required_n_display)

st.caption(
    f"Experiment ran for {EXPERIMENT_WEEKS} weeks ({result['n_control'] + result['n_treatment']:,} sessions total). "
    "Achieved power is the probability this test would correctly detect an effect of this size, "
    "given the sample size actually collected."
)
