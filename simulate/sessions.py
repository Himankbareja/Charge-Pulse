import random
from datetime import date, datetime, timedelta

from simulate.reliability import build_station_outage_index, payment_fault_active, station_is_down

P_SEARCH = 0.95
P_VIEW_STATION = 0.85
P_START_CHARGING = 0.70
P_START_CHARGING_DURING_OUTAGE = 0.35
P_COMPLETED_PAYMENT = 0.92
P_COMPLETED_PAYMENT_DURING_FAULT = 0.46

NORMAL_RETENTION_FACTOR = 0.88
BAD_COHORT_RETENTION_FACTOR = 0.45
RETENTION_FLOOR = 0.08
BAD_COHORT_RETENTION_FLOOR = 0.02

PAYMENT_DIP_WINDOW_DAYS = 10
AVG_SESSIONS_PER_ACTIVE_MONTH = 21.0


def month_index(d: date, start_date: date) -> int:
    return (d.year - start_date.year) * 12 + (d.month - start_date.month)


def add_months(d: date, months: int) -> date:
    month = d.month - 1 + months
    year = d.year + month // 12
    month = month % 12 + 1
    day = min(d.day, 28)
    return date(year, month, day)


def generate_sessions(
    drivers: list[dict],
    stations: list[dict],
    reliability_events: list[dict],
    start_date: date,
    end_date: date,
    bad_cohort_month_index: int,
    seed: int = 42,
) -> list[dict]:
    rng = random.Random(seed)
    station_ids = [s["station_id"] for s in stations]
    home_station = {d["driver_id"]: rng.choice(station_ids) for d in drivers}
    outage_index = build_station_outage_index(reliability_events)

    total_months = month_index(end_date, start_date) + 1
    payment_dip_start = datetime.combine(start_date, datetime.min.time()) + timedelta(
        days=int((end_date - start_date).days * 0.65)
    )
    payment_dip_end = payment_dip_start + timedelta(days=PAYMENT_DIP_WINDOW_DAYS)

    sessions = []
    session_id = 1

    for driver in drivers:
        driver_id = driver["driver_id"]
        signup_date = date.fromisoformat(driver["signup_date"])
        signup_month = month_index(signup_date, start_date)
        is_bad_cohort = signup_month == bad_cohort_month_index

        retention_factor = BAD_COHORT_RETENTION_FACTOR if is_bad_cohort else NORMAL_RETENTION_FACTOR
        floor = BAD_COHORT_RETENTION_FLOOR if is_bad_cohort else RETENTION_FLOOR

        for m in range(signup_month, total_months):
            offset = m - signup_month
            p_active = max(floor, 0.95 * (retention_factor ** offset))
            if rng.random() > p_active:
                continue

            calendar_month_start = add_months(start_date, m)
            window_start = max(calendar_month_start, signup_date) if offset == 0 else calendar_month_start
            next_calendar_month_start = add_months(start_date, m + 1)
            days_in_window = (min(next_calendar_month_start, end_date + timedelta(days=1)) - window_start).days
            if days_in_window <= 0:
                continue

            num_sessions = max(1, int(rng.gauss(AVG_SESSIONS_PER_ACTIVE_MONTH, 2.5)))
            for _ in range(num_sessions):
                station_id = home_station[driver_id] if rng.random() < 0.8 else rng.choice(station_ids)
                ts = datetime.combine(window_start, datetime.min.time()) + timedelta(
                    days=rng.randint(0, days_in_window - 1),
                    hours=rng.randint(6, 22),
                    minutes=rng.randint(0, 59),
                )

                reached_search = rng.random() < P_SEARCH
                reached_view = reached_search and rng.random() < P_VIEW_STATION

                p_start = P_START_CHARGING_DURING_OUTAGE if station_is_down(outage_index, station_id, ts) else P_START_CHARGING
                reached_start = reached_view and rng.random() < p_start

                in_payment_dip = payment_dip_start <= ts <= payment_dip_end
                p_pay = (
                    P_COMPLETED_PAYMENT_DURING_FAULT
                    if (payment_fault_active(outage_index, station_id, ts) or in_payment_dip)
                    else P_COMPLETED_PAYMENT
                )
                reached_pay = reached_start and rng.random() < p_pay

                sessions.append({
                    "session_id": session_id,
                    "driver_id": driver_id,
                    "station_id": station_id,
                    "session_start": ts.isoformat(),
                    "reached_search": int(reached_search),
                    "reached_view_station": int(reached_view),
                    "reached_start_charging": int(reached_start),
                    "reached_completed_payment": int(reached_pay),
                })
                session_id += 1

    return sessions
