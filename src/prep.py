"""Clean the raw USGS downloads and build the modeling table.

Usage:
    python src/prep.py

Reads data/raw/*.csv, writes data/processed/events.csv.

Labels
  label_multi  : earthquake / quarry blast / explosion / mining explosion
  label_binary : 0 = natural (earthquake), 1 = man-made (any blast/explosion)

Feature groups (see FEATURES / LEAKY below)
  FEATURES : what the models should use
  LEAKY    : columns that encode the label through how analysts/networks
             record events. Keep them OUT of the main models; use them only
             in the leakage experiment (model with vs. without).
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"

NUMERIC = ["latitude", "longitude", "depth", "mag", "nst", "gap", "dmin", "rms",
           "horizontalError", "magError", "magNst"]
TIME = ["hour_sin", "hour_cos", "dow_sin", "dow_cos", "is_weekend", "is_daytime"]
MISSING_FLAGS = [f"{c}_missing" for c in ["nst", "gap", "dmin", "horizontalError", "magError"]]
CATEGORICAL = ["magType"]
FEATURES = NUMERIC + TIME + MISSING_FLAGS + CATEGORICAL
# depthError: networks write a placeholder (31.61 km, or 0) when an analyst fixes
# the depth by hand - which they mostly do for blasts. 63-74% of blasts have 31.61.
LEAKY = ["net", "locationSource", "magSource", "depth_is_round", "depthError"]
# Second data source: MSHA mine locations (src/download_mines.py). Distances, not
# coordinates, so they can transfer to regions the model has never seen.
MINE = ["dist_surface_mine_km", "n_surface_mines_10km", "dist_underground_mine_km"]
FEATURES_MINES = FEATURES + MINE
MINES_CSV = ROOT / "data" / "external" / "mines.csv"
OPERATING = {"Active", "Intermittent", "Temporarily Idled", "NonProducing"}
EARTH_KM = 6371.0


def load_raw():
    frames = [pd.read_csv(f) for f in sorted(RAW.glob("*.csv"))]
    if not frames:
        raise SystemExit("No raw files - run `python src/download.py` first.")
    return pd.concat(frames, ignore_index=True)


def add_mine_features(df):
    """Distance to the nearest operating surface / underground mine, and the number of
    operating surface mines within 10 km. Uses a haversine BallTree."""
    from sklearn.neighbors import BallTree
    if not MINES_CSV.exists():
        raise SystemExit("No mines file - run `python src/download_mines.py` first.")
    mines = pd.read_csv(MINES_CSV)
    mines = mines[mines["CURRENT_MINE_STATUS"].isin(OPERATING)]
    ev = np.radians(df[["latitude", "longitude"]].to_numpy())
    for kind, col in [("Surface", "dist_surface_mine_km"), ("Underground", "dist_underground_mine_km")]:
        m = mines[mines["CURRENT_MINE_TYPE"] == kind]
        tree = BallTree(np.radians(m[["LATITUDE", "LONGITUDE"]].to_numpy()), metric="haversine")
        d, _ = tree.query(ev, k=1)
        df[col] = d[:, 0] * EARTH_KM
        if kind == "Surface":
            df["n_surface_mines_10km"] = tree.query_radius(ev, r=10 / EARTH_KM, count_only=True)
    return df


def build(df):
    df = df.drop_duplicates("id")
    df = df[df["status"] == "reviewed"].copy()  # automatic = unverified label

    df["time"] = pd.to_datetime(df["time"], utc=True, format="ISO8601")
    # Local *solar* time from longitude (15 degrees = 1 hour). Avoids a timezone
    # library; off by ~1h vs. clock time, which is fine for a day/night signal.
    local = df["time"].dt.tz_localize(None) + pd.to_timedelta(df["longitude"] / 15, unit="h")
    hour = local.dt.hour + local.dt.minute / 60
    dow = local.dt.day_of_week
    df["local_hour"], df["local_dow"] = hour, dow
    df["hour_sin"], df["hour_cos"] = np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)
    df["dow_sin"], df["dow_cos"] = np.sin(2 * np.pi * dow / 7), np.cos(2 * np.pi * dow / 7)
    df["is_weekend"] = (dow >= 5).astype(int)
    df["is_daytime"] = hour.between(8, 18, inclusive="left").astype(int)

    for c in ["nst", "gap", "dmin", "horizontalError", "magError"]:
        df[f"{c}_missing"] = df[c].isna().astype(int)
    df["magType"] = df["magType"].str.lower().fillna("unknown")
    # Analysts often pin blast depths to a fixed round value (e.g. -2 km).
    df["depth_is_round"] = (df["depth"] == df["depth"].round()).astype(int)

    # Depth fixed by an analyst (placeholder error or a whole-number depth) vs. computed
    df["depth_fixed"] = (df["depthError"].round(2).isin([0.0, 31.61]) | (df["depth_is_round"] == 1)).astype(int)
    df = add_mine_features(df)

    df["label_multi"] = df["type"]
    df["label_binary"] = (df["type"] != "earthquake").astype(int)
    df["year"] = df["time"].dt.year

    keep = ["id", "time", "year", "place", "local_hour", "local_dow", "depth_fixed"] + FEATURES + MINE + LEAKY + [
        "label_multi", "label_binary"]
    return df[keep].sort_values("time").reset_index(drop=True)


def main():
    df = build(load_raw())
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "events.csv", index=False)
    print(f"wrote {OUT / 'events.csv'}: {len(df)} rows")
    print(df["label_multi"].value_counts().to_string())


if __name__ == "__main__":
    main()
