import random
from datetime import date

from db import get_connection, init_db
from simulate.drivers import generate_drivers
from simulate.reliability import generate_reliability_events
from simulate.sessions import generate_sessions
from simulate.stations import get_stations

START_DATE = date(2025, 8, 1)
END_DATE = date(2026, 7, 31)
NUM_DRIVERS = 7150
BAD_COHORT_MONTH_INDEX = 3


def run(max_stations: int = 500, use_cache: bool = True, stations: list[dict] | None = None) -> dict:
    init_db()
    conn = get_connection()

    if stations is None:
        stations = get_stations(country_code="IN", max_results=max_stations, use_cache=use_cache)
    if not stations:
        raise RuntimeError("No stations available — check the OpenChargeMap API key and network access.")

    drivers = generate_drivers(NUM_DRIVERS, START_DATE, END_DATE)

    station_ids = [s["station_id"] for s in stations]
    planted_bad_stations = random.Random(7).sample(station_ids, k=min(2, len(station_ids)))

    reliability_events = generate_reliability_events(
        station_ids, START_DATE, END_DATE, planted_bad_station_ids=planted_bad_stations
    )

    sessions = generate_sessions(
        drivers,
        stations,
        reliability_events,
        START_DATE,
        END_DATE,
        bad_cohort_month_index=BAD_COHORT_MONTH_INDEX,
    )

    _clear_tables(conn)
    _bulk_insert(conn, stations, drivers, sessions, reliability_events)
    conn.close()

    return {
        "num_stations": len(stations),
        "num_drivers": len(drivers),
        "num_sessions": len(sessions),
        "num_reliability_events": len(reliability_events),
        "planted_bad_stations": planted_bad_stations,
        "bad_cohort_month_index": BAD_COHORT_MONTH_INDEX,
    }


def _clear_tables(conn) -> None:
    for table in ["ab_assignments", "insight_reports", "reliability_events", "sessions", "drivers", "stations"]:
        conn.execute(f"DELETE FROM {table}")
    conn.commit()


def _bulk_insert(conn, stations, drivers, sessions, reliability_events) -> None:
    conn.executemany(
        """INSERT INTO stations
           (station_id, name, latitude, longitude, city, state, operator, connector_types, num_connectors)
           VALUES (:station_id, :name, :latitude, :longitude, :city, :state, :operator, :connector_types, :num_connectors)""",
        stations,
    )
    conn.executemany(
        "INSERT INTO drivers (driver_id, name, email, signup_date) VALUES (:driver_id, :name, :email, :signup_date)",
        drivers,
    )
    conn.executemany(
        """INSERT INTO sessions
           (session_id, driver_id, station_id, session_start, reached_search, reached_view_station,
            reached_start_charging, reached_completed_payment)
           VALUES (:session_id, :driver_id, :station_id, :session_start, :reached_search, :reached_view_station,
                   :reached_start_charging, :reached_completed_payment)""",
        sessions,
    )
    conn.executemany(
        """INSERT INTO reliability_events (event_id, station_id, event_type, start_time, duration_minutes)
           VALUES (:event_id, :station_id, :event_type, :start_time, :duration_minutes)""",
        reliability_events,
    )
    conn.commit()
