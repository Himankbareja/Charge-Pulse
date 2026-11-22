import pandas as pd

FUNNEL_STAGES = [
    ("Search", "reached_search"),
    ("Viewed station", "reached_view_station"),
    ("Started charging", "reached_start_charging"),
    ("Completed payment", "reached_completed_payment"),
]


def funnel_summary(conn) -> pd.DataFrame:
    total = pd.read_sql("SELECT COUNT(*) AS n FROM sessions", conn)["n"][0]
    rows = []
    prev_count = total
    for label, col in FUNNEL_STAGES:
        count = int(pd.read_sql(f"SELECT COUNT(*) AS n FROM sessions WHERE {col} = 1", conn)["n"][0])
        rows.append({
            "stage": label,
            "sessions": count,
            "pct_of_total": count / total if total else 0,
            "pct_of_previous": count / prev_count if prev_count else 0,
        })
        prev_count = count
    return pd.DataFrame(rows)


def daily_completion_rate(conn) -> pd.DataFrame:
    query = """
        SELECT date(session_start) AS day,
               COUNT(*) AS sessions,
               SUM(reached_start_charging) AS started,
               SUM(reached_completed_payment) AS completed
        FROM sessions
        GROUP BY day
        ORDER BY day
    """
    df = pd.read_sql(query, conn)
    df["completion_rate"] = df["completed"] / df["started"].replace(0, pd.NA)
    return df


def weekly_completion_rate(conn) -> pd.DataFrame:
    daily = daily_completion_rate(conn)
    daily["day"] = pd.to_datetime(daily["day"])
    weekly = daily.set_index("day").resample("W").agg({"started": "sum", "completed": "sum"})
    weekly["completion_rate"] = weekly["completed"] / weekly["started"].replace(0, pd.NA)
    return weekly.reset_index()
