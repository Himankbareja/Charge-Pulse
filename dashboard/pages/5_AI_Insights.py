import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st  # noqa: E402

from config import GEMINI_API_KEY  # noqa: E402
from dashboard.components import require_data  # noqa: E402
from insights.narrate import generate_new_reports, load_reports  # noqa: E402

st.set_page_config(page_title="AI Insights · ChargePulse", page_icon="⚡", layout="wide")
require_data()

st.title("AI Insights")
st.caption("Anomalies detected with scikit-learn, written up as stakeholder-ready reports by Gemini")

if not GEMINI_API_KEY:
    st.warning(
        "No `GEMINI_API_KEY` is configured. Add it to your environment or Streamlit secrets to generate reports "
        "(a free key is available at Google AI Studio)."
    )
else:
    if st.button("Generate new insight reports", type="primary"):
        with st.spinner("Scanning for anomalies and writing reports..."):
            try:
                created = generate_new_reports()
            except Exception as e:
                if "RESOURCE_EXHAUSTED" in str(e) or "429" in str(e):
                    st.error(
                        "Hit Gemini's free-tier request quota. Any reports generated before this point "
                        "were already saved — wait a bit (daily quotas reset every 24h) and try again."
                    )
                else:
                    st.error("Couldn't generate reports. Check the Gemini API key and try again.")
            else:
                if created == 0:
                    st.info("No new anomalies found beyond what's already reported.")
                else:
                    st.success(f"Generated {created} new report{'s' if created != 1 else ''}.")

st.divider()

reports = load_reports()

if reports.empty:
    st.info("No insight reports yet. Click **Generate new insight reports** above to create some.")
else:
    for _, report in reports.iterrows():
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            col1.markdown(f"**{report['anomaly_type']}** — {report['related_metric']}")
            col2.caption(report["generated_at"][:16].replace("T", " "))
            st.write(report["narrative_text"])
