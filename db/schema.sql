-- ChargePulse schema (SQLite)

CREATE TABLE IF NOT EXISTS stations (
    station_id       INTEGER PRIMARY KEY,
    name              TEXT NOT NULL,
    latitude          REAL NOT NULL,
    longitude         REAL NOT NULL,
    city              TEXT,
    state             TEXT,
    operator          TEXT,
    connector_types   TEXT,        -- comma-separated
    num_connectors    INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS drivers (
    driver_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,
    email             TEXT NOT NULL,
    signup_date       TEXT NOT NULL   -- ISO date
);

CREATE TABLE IF NOT EXISTS sessions (
    session_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_id              INTEGER NOT NULL REFERENCES drivers(driver_id),
    station_id             INTEGER NOT NULL REFERENCES stations(station_id),
    session_start           TEXT NOT NULL,  -- ISO datetime
    reached_search           INTEGER NOT NULL DEFAULT 0,
    reached_view_station      INTEGER NOT NULL DEFAULT 0,
    reached_start_charging    INTEGER NOT NULL DEFAULT 0,
    reached_completed_payment INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS reliability_events (
    event_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id        INTEGER NOT NULL REFERENCES stations(station_id),
    event_type        TEXT NOT NULL,  -- connector_fault | network_fault | payment_fault | planned_maintenance
    start_time        TEXT NOT NULL,
    duration_minutes  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS ab_assignments (
    session_id   INTEGER PRIMARY KEY REFERENCES sessions(session_id),
    variant      TEXT NOT NULL,   -- control | treatment
    converted    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS insight_reports (
    report_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    generated_at    TEXT NOT NULL,
    anomaly_type    TEXT NOT NULL,
    related_metric  TEXT NOT NULL,
    narrative_text  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_driver   ON sessions(driver_id);
CREATE INDEX IF NOT EXISTS idx_sessions_station  ON sessions(station_id);
CREATE INDEX IF NOT EXISTS idx_sessions_start    ON sessions(session_start);
CREATE INDEX IF NOT EXISTS idx_reliability_station ON reliability_events(station_id);
CREATE INDEX IF NOT EXISTS idx_reliability_start   ON reliability_events(start_time);
