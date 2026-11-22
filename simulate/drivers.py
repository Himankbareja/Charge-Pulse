import random
from datetime import date, timedelta

from faker import Faker


def generate_drivers(num_drivers: int, start_date: date, end_date: date, seed: int = 42) -> list[dict]:
    fake = Faker()
    Faker.seed(seed)
    rng = random.Random(seed)

    total_days = (end_date - start_date).days
    drivers = []
    for driver_id in range(1, num_drivers + 1):
        t = rng.betavariate(2.0, 1.3)
        signup_date = start_date + timedelta(days=int(t * total_days))
        drivers.append({
            "driver_id": driver_id,
            "name": fake.name(),
            "email": fake.unique.email(),
            "signup_date": signup_date.isoformat(),
        })
    return drivers
