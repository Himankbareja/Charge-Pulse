import pandas as pd


def _year_month_index(series: pd.Series) -> pd.Series:
    dt = pd.to_datetime(series)
    return dt.dt.year * 12 + dt.dt.month


def cohort_retention(conn) -> pd.DataFrame:
    drivers = pd.read_sql("SELECT driver_id, signup_date FROM drivers", conn)
    if drivers.empty:
        return pd.DataFrame(columns=["cohort_label", "month_offset", "active_drivers", "cohort_size", "retention"])

    drivers["cohort_idx"] = _year_month_index(drivers["signup_date"])
    drivers["cohort_label"] = pd.to_datetime(drivers["signup_date"]).dt.strftime("%Y-%m")

    sessions = pd.read_sql("SELECT driver_id, session_start FROM sessions", conn)
    sessions["month_idx"] = _year_month_index(sessions["session_start"])

    # Bound "observable" offsets by whichever is later — the last month with any session
    # activity, or the last month anyone signed up — so a cohort that signed up after the
    # last recorded session (or before any sessions exist at all) still gets its own row
    # instead of silently vanishing.
    sessions_max = int(sessions["month_idx"].max()) if not sessions.empty else None
    drivers_max = int(drivers["cohort_idx"].max())
    max_month_idx = max(sessions_max, drivers_max) if sessions_max is not None else drivers_max

    merged = sessions.merge(drivers[["driver_id", "cohort_idx", "cohort_label"]], on="driver_id")
    merged["month_offset"] = merged["month_idx"] - merged["cohort_idx"]
    merged = merged[merged["month_offset"] >= 0]

    cohort_sizes = (
        drivers.groupby(["cohort_idx", "cohort_label"])["driver_id"]
        .nunique()
        .rename("cohort_size")
        .reset_index()
    )

    active = (
        merged.groupby(["cohort_idx", "cohort_label", "month_offset"])["driver_id"]
        .nunique()
        .rename("active_drivers")
        .reset_index()
    )

    # A cohort with zero active drivers in an observable month produces no groupby row at all —
    # reindex over every observable (cohort, offset) pair so a fully-collapsed cohort shows up as
    # explicit 0% retention instead of silently disappearing from the output.
    grid_rows = [
        (row.cohort_idx, row.cohort_label, offset)
        for row in cohort_sizes.itertuples()
        for offset in range(max_month_idx - int(row.cohort_idx) + 1)
    ]
    full_grid = pd.DataFrame(grid_rows, columns=["cohort_idx", "cohort_label", "month_offset"])

    result = full_grid.merge(active, on=["cohort_idx", "cohort_label", "month_offset"], how="left")
    result["active_drivers"] = result["active_drivers"].fillna(0).astype(int)
    result = result.merge(cohort_sizes, on=["cohort_idx", "cohort_label"])
    result["retention"] = result["active_drivers"] / result["cohort_size"]
    return result.sort_values(["cohort_idx", "month_offset"]).drop(columns=["cohort_idx"])
