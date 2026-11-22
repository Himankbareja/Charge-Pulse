import pandas as pd
from sklearn.ensemble import IsolationForest

from metrics.cohorts import cohort_retention
from metrics.funnel import weekly_completion_rate
from metrics.reliability import station_reliability

RANDOM_STATE = 42


def _flag_anomalies(df: pd.DataFrame, feature_cols: list[str], contamination: float = 0.12) -> pd.DataFrame:
    df = df.copy()
    if len(df) < 8:
        df["is_anomaly"] = False
        df["anomaly_score"] = 0.0
        return df

    model = IsolationForest(contamination=contamination, random_state=RANDOM_STATE)
    features = df[feature_cols].fillna(0)
    preds = model.fit_predict(features)
    scores = model.decision_function(features)

    df["is_anomaly"] = preds == -1
    df["anomaly_score"] = -scores
    return df


def detect_funnel_anomalies(conn, top_n: int = 3) -> pd.DataFrame:
    weekly = weekly_completion_rate(conn)
    weekly = weekly[weekly["started"] >= 30]
    flagged = _flag_anomalies(weekly, ["completion_rate"])
    bad = flagged[flagged["is_anomaly"] & (flagged["completion_rate"] < flagged["completion_rate"].median())]
    return bad.sort_values("anomaly_score", ascending=False).head(top_n)


def detect_cohort_anomalies(conn, top_n: int = 3) -> pd.DataFrame:
    cohorts = cohort_retention(conn)
    pivot = cohorts.pivot(index="cohort_label", columns="month_offset", values="retention")
    early_cols = [c for c in [1, 2, 3] if c in pivot.columns]
    # Only compare cohorts once all early months are observable — a cohort with just 1-2 of
    # those months so far would otherwise be averaged over fewer, earlier (typically higher)
    # months than fully-matured cohorts, understating how bad a genuinely bad cohort looks.
    fully_observed = pivot[early_cols].notna().all(axis=1)
    summary = (
        pivot.loc[fully_observed, early_cols].mean(axis=1).rename("avg_early_retention").reset_index()
    )
    flagged = _flag_anomalies(summary, ["avg_early_retention"])
    bad = flagged[
        flagged["is_anomaly"] & (flagged["avg_early_retention"] < flagged["avg_early_retention"].median())
    ]
    return bad.sort_values("anomaly_score", ascending=False).head(top_n)


def detect_station_anomalies(conn, top_n: int = 3) -> pd.DataFrame:
    stations = station_reliability(conn)
    # A station with no sessions has an undefined completion_rate (NaN) — exclude it rather
    # than let that NaN flow into an anomaly report as a stated "fact".
    stations = stations[stations["total_sessions"] > 0]
    flagged = _flag_anomalies(stations, ["uptime_pct", "num_events"])
    bad = flagged[flagged["is_anomaly"] & (flagged["uptime_pct"] < flagged["uptime_pct"].median())]
    return bad.sort_values("anomaly_score", ascending=False).head(top_n)
