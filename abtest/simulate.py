import random
from datetime import date, datetime, timedelta

import pandas as pd

from db import get_connection

CONTROL_RATE = 0.63
TREATMENT_RATE = 0.67
EXPERIMENT_WEEKS = 2
EXPERIMENT_START_OFFSET_DAYS = 60


def run_experiment(start_date: date, seed: int = 99) -> dict:
    rng = random.Random(seed)
    conn = get_connection()

    exp_start = datetime.combine(start_date, datetime.min.time()) + timedelta(days=EXPERIMENT_START_OFFSET_DAYS)
    exp_end = exp_start + timedelta(weeks=EXPERIMENT_WEEKS)

    eligible = pd.read_sql(
        """SELECT session_id FROM sessions
           WHERE reached_view_station = 1 AND session_start >= ? AND session_start < ?""",
        conn,
        params=(exp_start.isoformat(), exp_end.isoformat()),
    )

    session_ids = eligible["session_id"].tolist()
    rng.shuffle(session_ids)
    half = len(session_ids) // 2
    control_ids, treatment_ids = session_ids[:half], session_ids[half:]

    rows = [(sid, "control", int(rng.random() < CONTROL_RATE)) for sid in control_ids]
    rows += [(sid, "treatment", int(rng.random() < TREATMENT_RATE)) for sid in treatment_ids]

    conn.execute("DELETE FROM ab_assignments")
    conn.executemany(
        "INSERT INTO ab_assignments (session_id, variant, converted) VALUES (?, ?, ?)", rows
    )
    conn.commit()
    conn.close()

    return {
        "experiment_start": exp_start.isoformat(),
        "experiment_end": exp_end.isoformat(),
        "control_n": len(control_ids),
        "treatment_n": len(treatment_ids),
    }
