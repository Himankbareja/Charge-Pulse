# ChargePulse

A simulated product-analytics dashboard for an EV-charging network in India. ChargePulse combines real public charging-station locations from OpenChargeMap with synthetic driver, session, and reliability data to demonstrate analytics, A/B testing, and Gemini-generated insight reports.

## Technology

- Python 3.12
- Streamlit
- SQLite
- pandas, NumPy, scikit-learn, SciPy, statsmodels
- Google Gemini API
- OpenChargeMap API

## Run locally

Use Python 3.12 for local development and deployment parity:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Set `OPENCHARGEMAP_API_KEY` in `.env` to fetch the real station locations. `GEMINI_API_KEY` is optional for the dashboard and required only when generating AI Insights. Alternatively, create `.streamlit/secrets.toml` using the format below; environment variables take precedence.

```toml
OPENCHARGEMAP_API_KEY = "your-openchargemap-key"
GEMINI_API_KEY = "your-gemini-key"
```

Generate the local dataset and A/B assignment data, then start the app:

```bash
python scripts/seed_data.py
python scripts/run_ab_test.py
streamlit run dashboard/app.py
```

The app initializes its SQLite schema automatically and seeds the data on first launch if the database is empty. The explicit seed commands are also useful for preparing data before launching locally. Seeding fetches up to 500 Indian charging stations and simulates roughly 7,150 drivers and 500,000 sessions; first generation can take a few minutes.

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), select **Create app** and choose this repository and branch.
3. Set the app's **Main file path** to `dashboard/app.py`.
4. In the app's **Settings > Secrets**, add the secrets in TOML format:

   ```toml
   OPENCHARGEMAP_API_KEY = "your-openchargemap-key"
   GEMINI_API_KEY = "your-gemini-key"
   ```

   `OPENCHARGEMAP_API_KEY` is required to bootstrap station data. `GEMINI_API_KEY` is optional until you use AI Insights. Do not commit `.env` or `.streamlit/secrets.toml`.
5. Choose Python 3.12 in the app's advanced settings, then deploy. Community Cloud installs packages from the root `requirements.txt`; the Streamlit configuration is in `.streamlit/config.toml`.
6. On first launch, ChargePulse creates `data/chargepulse.db`, fetches station records, and generates the sample dataset and A/B assignments. This initial run can take a few minutes.

### Database and generated data on Community Cloud

The SQLite file and OpenChargeMap response cache are generated under `data/` and are intentionally excluded from Git. Community Cloud does not guarantee persistence for files written by a running app, so the database can be removed when the app restarts or its instance is replaced. ChargePulse detects an empty database and rebuilds the sample data at startup. This is suitable for a public, read-only demo; it is not durable storage for user-created or business-critical data. A persistent external database would be needed if the app later stores data that must survive restarts.

## Tests

```bash
python -m pip install -r requirements.txt
python -m pytest tests/
```

Tests use an in-memory SQLite database and do not call either external API.

## Project structure

```text
dashboard/app.py          Streamlit entry point
dashboard/pages/          Funnel, retention, reliability, A/B, and AI Insights pages
db/                       SQLite connection and schema
metrics/                  Funnel, cohort, and reliability metrics
simulate/                 Station, driver, session, and reliability data generation
abtest/                   Experiment simulation and statistical analysis
insights/                 Anomaly detection and Gemini narratives
scripts/                  Manual data and experiment commands
tests/                    Automated test suite
```

See [SPEC.md](SPEC.md) for the project data model and feature specification.
