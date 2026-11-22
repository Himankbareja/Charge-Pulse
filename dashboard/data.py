import pandas as pd
import streamlit as st

from db import get_connection
from metrics.cohorts import cohort_retention
from metrics.funnel import funnel_summary, weekly_completion_rate
from metrics.reliability import station_reliability


def _query(fn):
    conn = get_connection()
    try:
        return fn(conn)
    finally:
        conn.close()


@st.cache_data(ttl=60)
def has_data() -> bool:
    conn = get_connection()
    try:
        n = pd.read_sql("SELECT COUNT(*) AS n FROM sessions", conn)["n"][0]
        return bool(n > 0)
    finally:
        conn.close()


@st.cache_data(ttl=3600)
def load_overview_stats() -> dict:
    conn = get_connection()
    try:
        stations = int(pd.read_sql("SELECT COUNT(*) AS n FROM stations", conn)["n"][0])
        drivers = int(pd.read_sql("SELECT COUNT(*) AS n FROM drivers", conn)["n"][0])
        sessions = int(pd.read_sql("SELECT COUNT(*) AS n FROM sessions", conn)["n"][0])
        date_range = pd.read_sql("SELECT MIN(session_start) AS lo, MAX(session_start) AS hi FROM sessions", conn)
        return {
            "stations": stations,
            "drivers": drivers,
            "sessions": sessions,
            "start": date_range["lo"][0],
            "end": date_range["hi"][0],
        }
    finally:
        conn.close()


@st.cache_data(ttl=3600)
def load_funnel_summary() -> pd.DataFrame:
    return _query(funnel_summary)


@st.cache_data(ttl=3600)
def load_weekly_completion() -> pd.DataFrame:
    return _query(weekly_completion_rate)


@st.cache_data(ttl=3600)
def load_cohort_retention() -> pd.DataFrame:
    return _query(cohort_retention)


@st.cache_data(ttl=3600)
def load_station_reliability() -> pd.DataFrame:
    return _query(station_reliability)
