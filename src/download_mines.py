"""Download the MSHA Mines dataset (second data source).

Source: U.S. Department of Labor, Mine Safety and Health Administration (MSHA),
Open Government Data, "Mines" data set: every US mine with its location, type
(surface / underground / facility), commodity and status.

Usage:
    python src/download_mines.py

Output: data/external/mines.csv (cleaned: rows with valid coordinates only)
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = "https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines.zip"
OUT = Path(__file__).resolve().parent.parent / "data" / "external"
KEEP = ["MINE_ID", "CURRENT_MINE_NAME", "CURRENT_MINE_TYPE", "CURRENT_MINE_STATUS",
        "COAL_METAL_IND", "PRIMARY_SIC", "STATE", "LATITUDE", "LONGITUDE"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"downloading {URL}")
    with urllib.request.urlopen(URL, timeout=300) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = next(n for n in z.namelist() if n.lower().endswith(".txt"))
    with z.open(name) as f:
        df = pd.read_csv(f, sep="|", encoding="latin-1", dtype=str, low_memory=False)
    df = df[[c for c in KEEP if c in df.columns]]
    df["LATITUDE"] = pd.to_numeric(df["LATITUDE"], errors="coerce")
    df["LONGITUDE"] = pd.to_numeric(df["LONGITUDE"], errors="coerce")
    # MSHA stores longitude as a positive number for the western hemisphere in some rows
    df.loc[df["LONGITUDE"] > 0, "LONGITUDE"] *= -1
    df = df[df["LATITUDE"].between(17, 72) & df["LONGITUDE"].between(-180, -60)]
    df.to_csv(OUT / "mines.csv", index=False)
    print(f"wrote {OUT / 'mines.csv'}: {len(df):,} mines")
    print(df["CURRENT_MINE_TYPE"].value_counts().to_string())


if __name__ == "__main__":
    main()
