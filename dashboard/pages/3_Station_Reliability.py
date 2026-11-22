import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pydeck as pdk  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import require_data, uptime_color  # noqa: E402
from dashboard.data import load_station_reliability  # noqa: E402

st.set_page_config(page_title="Station Reliability · ChargePulse", page_icon="⚡", layout="wide")
require_data()

st.title("Station Reliability")
st.caption("Uptime and fault activity across the real charging station network")

df = load_station_reliability()
lo, hi = df["uptime_pct"].min(), df["uptime_pct"].max()
df["color"] = df["uptime_pct"].apply(lambda p: uptime_color(p, lo, hi))

col_map, col_stats = st.columns([2, 1])

with col_map:
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position="[longitude, latitude]",
        get_fill_color="color",
        get_radius=8000,
        pickable=True,
    )
    view_state = pdk.ViewState(latitude=22.0, longitude=79.0, zoom=3.6)
    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            map_style="light",
            tooltip={"text": "{name}\nUptime: {uptime_pct}"},
        )
    )
    st.caption("Redder = lower uptime relative to the rest of the network.")

with col_stats:
    st.metric("Network-wide uptime", f"{df['uptime_pct'].mean():.1%}")
    st.metric("Total fault events", f"{int(df['num_events'].sum()):,}")
    st.metric("Stations tracked", f"{len(df):,}")

st.divider()
st.subheader("Least reliable stations")

worst = df.sort_values("uptime_pct").head(10).copy()
worst["uptime_display"] = worst["uptime_pct"] * 100
worst["completion_display"] = worst["completion_rate"] * 100

st.dataframe(
    worst[["name", "city", "state", "uptime_display", "num_events", "completion_display"]].rename(
        columns={
            "name": "Station",
            "city": "City",
            "state": "State",
            "uptime_display": "Uptime",
            "num_events": "Fault events",
            "completion_display": "Payment completion",
        }
    ),
    column_config={
        "Uptime": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
        "Payment completion": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
    },
    hide_index=True,
    use_container_width=True,
)
