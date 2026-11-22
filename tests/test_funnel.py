from metrics.funnel import funnel_summary


def _setup_driver_station(conn):
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (1,'A','a@x.com','2025-08-01')")
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")


def _insert_session(conn, session_id, search=1, view=0, start_charging=0, pay=0):
    conn.execute(
        """INSERT INTO sessions (session_id, driver_id, station_id, session_start,
           reached_search, reached_view_station, reached_start_charging, reached_completed_payment)
           VALUES (?, 1, 1, '2025-08-01T10:00:00', ?, ?, ?, ?)""",
        (session_id, search, view, start_charging, pay),
    )


def test_funnel_summary_counts_and_rates(conn):
    _setup_driver_station(conn)
    _insert_session(conn, 1, search=1, view=1, start_charging=1, pay=1)
    _insert_session(conn, 2, search=1, view=1, start_charging=1, pay=0)
    _insert_session(conn, 3, search=1, view=1, start_charging=0, pay=0)
    _insert_session(conn, 4, search=0, view=0, start_charging=0, pay=0)
    conn.commit()

    df = funnel_summary(conn).set_index("stage")

    assert df.loc["Search", "sessions"] == 3
    assert df.loc["Viewed station", "sessions"] == 3
    assert df.loc["Started charging", "sessions"] == 2
    assert df.loc["Completed payment", "sessions"] == 1
    assert df.loc["Completed payment", "pct_of_total"] == 0.25
    assert df.loc["Started charging", "pct_of_previous"] == 2 / 3
