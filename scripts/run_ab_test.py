import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from abtest.simulate import run_experiment  # noqa: E402
from simulate.seed import START_DATE  # noqa: E402

if __name__ == "__main__":
    stats = run_experiment(START_DATE)
    print("A/B test simulated:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
