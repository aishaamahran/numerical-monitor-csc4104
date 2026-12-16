"""Generate the preserved, deterministic synthetic source data."""
from pathlib import Path

from numerical_monitor.data import generate_dataset


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "data" / "raw_data.csv"
    rows = generate_dataset(target)
    print(f"Wrote {len(rows)} rows to {target}")
