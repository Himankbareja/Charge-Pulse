from datetime import date, timedelta

from insights.anomalies import detect_cohort_anomalies, detect_funnel_anomalies, detect_station_anomalies
from metrics.funnel import weekly_completion_rate


def _insert_session(conn, session_id, driver_id, station_id, start, start_charging=1, pay=1):
    conn.execute(
        """INSERT INTO sessions (session_id, driver_id, station_id, session_start,
           reached_search, reached_view_station, reached_start_charging, reached_completed_payment)
           VALUES (?, ?, ?, ?, 1, 1, ?, ?)""",
        (session_id, driver_id, station_id, start, start_charging, pay),
    )


def test_detect_funnel_anomalies_flags_worst_week(conn):
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (1,'A','a@x.com','2025-01-01')")
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")

    base = date(2025, 1, 6)
    session_id = 1
    for week in range(10):
        week_start = base + timedelta(weeks=week)
        bad_week = week == 5
        for i in range(50):
            ts = f"{(week_start + timedelta(days=i % 7)).isoformat()}T10:00:00"
            pay = 0 if (bad_week and i % 2 == 0) else 1
            _insert_session(conn, session_id, 1, 1, ts, pay=pay)
            session_id += 1
    conn.commit()

    worst_day = weekly_completion_rate(conn).pipe(lambda d: d.loc[d["completion_rate"].idxmin(), "day"])
    anomalies = detect_funnel_anomalies(conn)

    assert len(anomalies) >= 1
    assert worst_day in anomalies["day"].values


def test_detect_station_anomalies_flags_worst_station(conn):
    conn.execute("INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (1,'A','a@x.com','2025-01-01')")
    session_id = 1
    for sid in range(1, 11):
        conn.execute(
            "INSERT INTO stations (station_id, name, latitude, longitude) VALUES (?, ?, 0, 0)", (sid, f"S{sid}")
        )
        for i in range(20):
            _insert_session(conn, session_id, 1, sid, f"2025-01-{(i % 28) + 1:02d}T10:00:00")
            session_id += 1
    conn.execute(
        """INSERT INTO reliability_events (event_id, station_id, event_type, start_time, duration_minutes)
           VALUES (1, 3, 'network_fault', '2025-01-01T00:00:00', 7200)"""
    )
    conn.commit()

    anomalies = detect_station_anomalies(conn)

    assert len(anomalies) >= 1
    assert 3 in anomalies["station_id"].values


def test_detect_cohort_anomalies_flags_worst_cohort(conn):
    conn.execute("INSERT INTO stations (station_id, name, latitude, longitude) VALUES (1,'S1',0,0)")
    driver_id = 1
    session_id = 1
    for month in range(1, 11):
        signup = f"2025-{month:02d}-01"
        for _ in range(5):
            conn.execute(
                "INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (?, 'A', ?, ?)",
                (driver_id, f"d{driver_id}@x.com", signup),
            )
            is_bad_cohort = month == 4
            for offset in range(4):
                active = not (is_bad_cohort and offset >= 1)
                if active:
                    year, mo = 2025, month + offset
                    year += (mo - 1) // 12
                    mo = (mo - 1) % 12 + 1
                    _insert_session(conn, session_id, driver_id, 1, f"{year}-{mo:02d}-10T10:00:00")
                    session_id += 1
            driver_id += 1
    conn.commit()

    anomalies = detect_cohort_anomalies(conn)

    assert len(anomalies) >= 1
    assert "2025-04" in anomalies["cohort_label"].values
