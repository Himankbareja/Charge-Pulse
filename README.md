# ChargePulse

A simulated product-analytics platform for an EV-charging network in India. Built as a portfolio project to demonstrate an end-to-end data pipeline, A/B testing with proper statistics, and an LLM-powered insight-report agent.

Real charging station locations come from the [OpenChargeMap API](https://openchargemap.org/); drivers, sessions, and reliability events are simulated with Faker to produce a ~500K-session, 12-month dataset with realistic funnel drop-off, cohort retention, and station reliability patterns.

## Stack

Python, SQLite, pandas/NumPy, Faker, scikit-learn, statsmodels/SciPy, Streamlit, Gemini API, OpenChargeMap API.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in GEMINI_API_KEY (required for AI Insights page)
```

## Generate the dataset

```bash
python scripts/seed_data.py
```

This fetches real charging stations in India from OpenChargeMap, simulates ~12 months of driver activity, and loads everything into `data/chargepulse.db` (SQLite). Takes a few minutes.

## Run the dashboard

```bash
streamlit run dashboard/app.py
```

## Run tests

```bash
pytest
```

See [SPEC.md](SPEC.md) for the full spec and data model.
