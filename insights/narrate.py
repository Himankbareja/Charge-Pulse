from datetime import datetime, timezone

import pandas as pd
from google import genai

from config import GEMINI_API_KEY
from db import get_connection
from insights.anomalies import detect_cohort_anomalies, detect_funnel_anomalies, detect_station_anomalies

MODEL_NAME = "gemini-3.6-flash"

PROMPT_TEMPLATE = """You are a product data analyst writing a short insight report for a stakeholder \
update at an EV-charging network operator. Base your report ONLY on the facts given below — do not \
invent numbers, dates, or causes that are not stated or clearly implied by them.

Anomaly type: {anomaly_type}
Facts:
{facts}

Write 3-4 sentences in plain business language: (1) state what happened, (2) note the size of the \
impact, (3) suggest one plausible cause grounded in the facts, and (4) suggest one concrete next step \
for the team. No preamble, no headers, no markdown — just the paragraph."""


def _client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set — add it to your .env file.")
    return genai.Client(api_key=GEMINI_API_KEY)


def _narrate(anomaly_type: str, facts: str) -> str:
    client = _client()
    response = client.models.generate_content(
        model=MODEL_NAME, contents=PROMPT_TEMPLATE.format(anomaly_type=anomaly_type, facts=facts)
    )
    if not response.text:
        raise RuntimeError(f"Gemini returned no text for a {anomaly_type!r} report (possibly safety-filtered).")
    return response.text.strip()


def _existing_metrics(conn) -> set[str]:
    return {row[0] for row in conn.execute("SELECT related_metric FROM insight_reports").fetchall()}


def _save(conn, anomaly_type: str, related_metric: str, narrative_text: str) -> None:
    conn.execute(
        "INSERT INTO insight_reports (generated_at, anomaly_type, related_metric, narrative_text) "
        "VALUES (?, ?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(), anomaly_type, related_metric, narrative_text),
    )
    conn.commit()


def generate_new_reports(max_new: int = 5) -> int:
    conn = get_connection()
    try:
        existing = _existing_metrics(conn)
        created = 0

        funnel = detect_funnel_anomalies(conn)
        for _, row in funnel.iterrows():
            if created >= max_new:
                break
            metric_id = f"week of {str(row['day'])[:10]}"
            if metric_id in existing:
                continue
            facts = (
                f"For the week starting {str(row['day'])[:10]}, {int(row['started'])} sessions started "
                f"charging and {int(row['completed'])} completed payment — a completion rate of "
                f"{row['completion_rate']:.1%}, versus a typical network rate in the low-90% range."
            )
            text = _narrate("Funnel drop-off", facts)
            _save(conn, "Funnel drop-off", metric_id, text)
            existing.add(metric_id)
            created += 1

        cohorts = detect_cohort_anomalies(conn)
        for _, row in cohorts.iterrows():
            if created >= max_new:
                break
            metric_id = f"{row['cohort_label']} signup cohort"
            if metric_id in existing:
                continue
            facts = (
                f"Drivers who signed up in {row['cohort_label']} show average retention of "
                f"{row['avg_early_retention']:.1%} across their first three months, well below other "
                f"cohorts, which typically retain 55-75% of drivers over the same period."
            )
            text = _narrate("Cohort retention drop", facts)
            _save(conn, "Cohort retention drop", metric_id, text)
            existing.add(metric_id)
            created += 1

        stations = detect_station_anomalies(conn)
        for _, row in stations.iterrows():
            if created >= max_new:
                break
            metric_id = f"{row['name']} (ID {row['station_id']})"
            if metric_id in existing:
                continue
            city = row["city"] if pd.notna(row.get("city")) else None
            state = row["state"] if pd.notna(row.get("state")) else None
            location = city or state or "India"
            facts = (
                f"Station '{row['name']}' in {location} has an uptime of {row['uptime_pct']:.1%} with "
                f"{int(row['num_events'])} fault events recorded, and a payment completion rate of "
                f"{row['completion_rate']:.1%} — worse than the network median."
            )
            text = _narrate("Station reliability issue", facts)
            _save(conn, "Station reliability issue", metric_id, text)
            existing.add(metric_id)
            created += 1
    finally:
        conn.close()

    return created


def load_reports(conn=None) -> pd.DataFrame:
    own_conn = conn is None
    conn = conn or get_connection()
    try:
        return pd.read_sql(
            "SELECT report_id, generated_at, anomaly_type, related_metric, narrative_text "
            "FROM insight_reports ORDER BY generated_at DESC",
            conn,
        )
    finally:
        if own_conn:
            conn.close()
