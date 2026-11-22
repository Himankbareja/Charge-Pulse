import pandas as pd

from metrics.reliability import station_reliability


def _setup_two_stations_with_a_years_sessions(conn):
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (2,'S2',0,0)")
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (1,'A','a@x.com','2025-08-01')")
    conn.execute(
        """INSERT INTO sessions (session_id, driver_id, station_id, session_start,
           reached_search, reached_view_station, reached_start_charging, reached_completed_payment)
           VALUES (1, 1, 1, '2025-08-01T00:00:00', 1, 1, 1, 1)"""
    )
    conn.execute(
        """INSERT INTO sessions (session_id, driver_id, station_id, session_start,
           reached_search, reached_view_station, reached_start_charging, reached_completed_payment)
           VALUES (2, 1, 2, '2026-07-31T00:00:00', 1, 1, 1, 1)"""
    )


def test_station_reliability_uptime(conn):
    _setup_two_stations_with_a_years_sessions(conn)
    conn.execute(
        """INSERT INTO reliability_events (event_id, station_id, event_type, start_time, duration_minutes)
           VALUES (1, 1, 'network_fault', '2025-08-01T00:00:00', 1440)"""
    )
    conn.commit()

    df = station_reliability(conn).set_index("station_id")

    assert df.loc[1, "downtime_minutes"] == 1440
    assert df.loc[2, "downtime_minutes"] == 0
    assert df.loc[1, "uptime_pct"] < df.loc[2, "uptime_pct"]


def test_station_reliability_no_sessions_does_not_crash(conn):
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")

    df = station_reliability(conn).set_index("station_id")

    assert df.loc[1, "total_sessions"] == 0
    assert df.loc[1, "uptime_pct"] == 1.0
    assert pd.isna(df.loc[1, "completion_rate"])
