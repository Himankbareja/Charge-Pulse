from metrics.cohorts import cohort_retention


def _session(conn, session_id, driver_id, month):
    conn.execute(
        "INSERT INTO sessions (session_id, driver_id, station_id, session_start) VALUES (?, ?, 1, ?)",
        (session_id, driver_id, f"2025-{month:02d}-15T10:00:00"),
    )


def test_cohort_retention_basic(conn):
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (1,'A','a@x.com','2025-08-05')")
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (2,'B','b@x.com','2025-08-10')")

    _session(conn, 1, 1, 8)
    _session(conn, 2, 1, 9)
    _session(conn, 3, 2, 8)
    conn.commit()

    df = cohort_retention(conn)
    cohort = df[df["cohort_label"] == "2025-08"].set_index("month_offset")

    assert cohort.loc[0, "cohort_size"] == 2
    assert cohort.loc[0, "active_drivers"] == 2
    assert cohort.loc[0, "retention"] == 1.0
    assert cohort.loc[1, "active_drivers"] == 1
    assert cohort.loc[1, "retention"] == 0.5


def test_cohort_retention_empty_db_does_not_crash(conn):
    df = cohort_retention(conn)
    assert df.empty


def test_cohort_signed_up_after_last_session_still_appears(conn):
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (1,'A','a@x.com','2025-01-05')")
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (2,'B','b@x.com','2025-03-01')")
    _session(conn, 1, 1, 1)
    conn.commit()

    df = cohort_retention(conn)

    assert "2025-03" in df["cohort_label"].values
    late_cohort = df[df["cohort_label"] == "2025-03"]
    assert (late_cohort["retention"] == 0).all()
