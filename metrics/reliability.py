import pandas as pd


def station_reliability(conn) -> pd.DataFrame:
    stations = pd.read_sql(
        "SELECT station_id, name, city, state, latitude, longitude FROM stations", conn
    )
    events = pd.read_sql(
        "SELECT station_id, event_type, start_time, duration_minutes FROM reliability_events", conn
    )
    sessions = pd.read_sql(
        "SELECT station_id, session_start, reached_start_charging, reached_completed_payment FROM sessions", conn
    )

    if sessions.empty:
        window_minutes = 0
    else:
        span = pd.to_datetime(sessions["session_start"]).max() - pd.to_datetime(sessions["session_start"]).min()
        window_minutes = max(span.total_seconds() / 60, 1)

    downtime = events.groupby("station_id")["duration_minutes"].sum().rename("downtime_minutes")
    event_counts = events.groupby("station_id").size().rename("num_events")

    session_stats = sessions.groupby("station_id").agg(
        total_sessions=("reached_start_charging", "size"),
        started_charging=("reached_start_charging", "sum"),
        completed_payment=("reached_completed_payment", "sum"),
    )

    result = (
        stations.merge(downtime, on="station_id", how="left")
        .merge(event_counts, on="station_id", how="left")
        .merge(session_stats, on="station_id", how="left")
    )

    count_cols = ["downtime_minutes", "num_events", "total_sessions", "started_charging", "completed_payment"]
    result[count_cols] = result[count_cols].fillna(0)
    result["uptime_pct"] = 1 - (result["downtime_minutes"] / window_minutes) if window_minutes else 1.0
    result["start_rate"] = result["started_charging"] / result["total_sessions"].replace(0, pd.NA)
    result["completion_rate"] = result["completed_payment"] / result["started_charging"].replace(0, pd.NA)

    return result.sort_values("uptime_pct")


def weekly_station_downtime(conn) -> pd.DataFrame:
    events = pd.read_sql("SELECT station_id, start_time, duration_minutes FROM reliability_events", conn)
    events["week"] = (
        pd.to_datetime(events["start_time"]).dt.to_period("W").apply(lambda p: p.start_time.date().isoformat())
    )
    return (
        events.groupby(["station_id", "week"])["duration_minutes"]
        .sum()
        .rename("downtime_minutes")
        .reset_index()
    )
