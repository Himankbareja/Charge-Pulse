import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulate.seed import run  # noqa: E402

if __name__ == "__main__":
    stats = run()
    print("Seed complete:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
