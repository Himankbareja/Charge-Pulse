# ChargePulse — Spec

## What this is
A simulated product-analytics platform for a fictional EV-charging network. It exists to demonstrate real, defensible skills for a resume/portfolio: building a data pipeline, computing standard product metrics, designing and evaluating an A/B test, and using an LLM to turn anomalies into written stakeholder reports. This is a solo college/portfolio project, not a production system — working and honest beats polished.

Runs entirely on your own machine (Streamlit app + local SQLite database). No hosting, no public link, no login.

## Who uses it
Just you. No roles, no accounts, no login — open the app locally and everything is visible.

## Data model (the "nouns")

| Entity | Description | Key fields |
|---|---|---|
| **Stations** | Real EV charging stations in India, pulled from the OpenChargeMap API | station_id, name, lat/lon, city/state, connector types, operator |
| **Drivers** | Simulated app users, generated with Faker | driver_id, fake name/email, signup_date, cohort (signup week/month) |
| **Sessions** | One driver's journey through the app in a single visit | session_id, driver_id, station_id, timestamp, funnel stage reached (app opened → searched → viewed station → started charging → completed payment) |
| **Reliability Events** | Simulated faults/outages layered onto real stations | event_id, station_id, event_type (connector fault, network fault, payment fault), start_time, duration, sessions_affected |
| **A/B Test Assignments** | Which simulated variant each session was assigned, for the experiment | session_id, variant (control/treatment), converted (bool) |
| **Insight Reports** | LLM-generated narrative reports about detected anomalies | report_id, generated_at, anomaly_type, related_metric, narrative_text |

Scale target: ~12 months of simulated activity, a few thousand simulated drivers, a few hundred real stations in India, adding up to ~500K sessions.

## Features for v1 (all in scope, built in this order)

1. **Data foundation** — pull real Indian charging stations from OpenChargeMap; generate simulated drivers, sessions, and reliability events with Faker; load it all into SQLite. SQL/Python pipeline computes funnel conversion, cohort retention, and station reliability metrics.
2. **Dashboard** (Streamlit, light mode, clean/minimal) — visualizes the funnel, cohort retention curves, and station reliability.
3. **A/B test module** — simulates a feature experiment (e.g. a redesigned station search), analyzed with two-proportion z-tests and power analysis, ending in a go/no-go read-out.
4. **LLM insight agent** — detects anomalies in the computed metrics (e.g. a cohort's retention drop, a station's reliability dip) and uses the Gemini API to write stakeholder-ready narrative reports, shown in the dashboard.

## Tech stack
Python, SQLite (SQL pipeline), NumPy/pandas, Faker, scikit-learn (anomaly detection), Streamlit (dashboard), Gemini API (narrative generation), OpenChargeMap API (real station data).

## Explicitly deferred (not in v1)
- Login, accounts, roles
- Public deployment / hosting
- Any real user or charging-network data (only station *locations* are real; everything else is simulated)
- Mobile-specific design pass
