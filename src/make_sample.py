"""Write a small sample of the processed data that is committed to the repo.

The full table (data/processed/events.csv, ~110 MB) is too large for GitHub, so this
sample lets readers see the data without running the downloads. It is stratified:
1,400 earthquakes + 200 of each man-made class, so every class shows up. It is NOT
representative of the real class balance (about 98% earthquakes).

Usage:
    python src/make_sample.py

Output: data/sample/events_sample.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "processed" / "events.csv"
OUT = ROOT / "data" / "sample" / "events_sample.csv"
PER_CLASS = {"earthquake": 1400, "quarry blast": 200, "explosion": 200, "mining explosion": 200}
SEED = 42


def main():
    df = pd.read_csv(SRC)
    parts = [df[df.label_multi == cls].sample(n, random_state=SEED) for cls, n in PER_CLASS.items()]
    sample = pd.concat(parts).sort_values("time")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(sample):,} rows")
    print(sample.label_multi.value_counts().to_string())


if __name__ == "__main__":
    main()
