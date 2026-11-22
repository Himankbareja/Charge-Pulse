import random
from datetime import date, datetime, timedelta

EVENT_TYPES = ["connector_fault", "network_fault", "payment_fault", "planned_maintenance"]
PLANTED_OUTAGE_DAYS = 5


def generate_reliability_events(
    station_ids: list[int],
    start_date: date,
    end_date: date,
    planted_bad_station_ids: list[int] | None = None,
    seed: int = 42,
) -> list[dict]:
    rng = random.Random(seed)
    total_days = (end_date - start_date).days
    planted = set(planted_bad_station_ids or [])

    events = []
    event_id = 1
    for station_id in station_ids:
        for _ in range(rng.randint(0, 6)):
            offset = rng.randint(0, total_days - 1)
            event_start = datetime.combine(start_date, datetime.min.time()) + timedelta(
                days=offset, hours=rng.randint(0, 23)
            )
            events.append({
                "event_id": event_id,
                "station_id": station_id,
                "event_type": rng.choice(EVENT_TYPES),
                "start_time": event_start.isoformat(),
                "duration_minutes": rng.randint(15, 180),
            })
            event_id += 1

    outage_offset = int(total_days * 0.5)
    for station_id in planted:
        event_start = datetime.combine(start_date, datetime.min.time()) + timedelta(days=outage_offset)
        events.append({
            "event_id": event_id,
            "station_id": station_id,
            "event_type": "network_fault",
            "start_time": event_start.isoformat(),
            "duration_minutes": PLANTED_OUTAGE_DAYS * 24 * 60,
        })
        event_id += 1

    return events


def build_station_outage_index(events: list[dict]) -> dict[int, list[tuple[datetime, datetime, str]]]:
    index: dict[int, list[tuple[datetime, datetime, str]]] = {}
    for event in events:
        start = datetime.fromisoformat(event["start_time"])
        end = start + timedelta(minutes=event["duration_minutes"])
        index.setdefault(event["station_id"], []).append((start, end, event["event_type"]))
    return index


def station_is_down(index: dict[int, list[tuple[datetime, datetime, str]]], station_id: int, at: datetime) -> bool:
    return any(start <= at <= end for start, end, _ in index.get(station_id, []))


def payment_fault_active(index: dict[int, list[tuple[datetime, datetime, str]]], station_id: int, at: datetime) -> bool:
    return any(
        start <= at <= end and event_type == "payment_fault"
        for start, end, event_type in index.get(station_id, [])
    )
