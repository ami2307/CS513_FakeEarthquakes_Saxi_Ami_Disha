"""Download seismic events from the USGS Earthquake Catalog (FDSN event API).

Pulls analyst-reviewed events of each class for a date range, in monthly chunks
(the API returns at most 20,000 rows per request; chunks that would exceed that
are split in half automatically). Restricted to the US and nearby region, where
the blast/explosion labels come from.

Usage:
    python src/download.py                       # 2022-01-01 .. 2025-01-01
    python src/download.py --start 2023-01-01 --end 2024-01-01

Output: data/raw/<class>.csv, one file per event type.
"""
import argparse
import csv
import io
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

API = "https://earthquake.usgs.gov/fdsnws/event/1"
EVENT_TYPES = ["earthquake", "quarry blast", "explosion", "mining explosion"]
# US + Alaska + Hawaii + nearby Canada/Mexico
REGION = dict(minlatitude=17, maxlatitude=72, minlongitude=-180, maxlongitude=-60)
MAX_ROWS = 20000
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def _get(endpoint, **params):
    url = f"{API}/{endpoint}?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read().decode()
        except Exception as e:  # network hiccup / rate limit
            wait = 2 ** attempt
            print(f"  retry in {wait}s ({e})")
            time.sleep(wait)
    raise RuntimeError(f"failed: {url}")


def months(start, end):
    d = start
    while d < end:
        nxt = date(d.year + (d.month == 12), d.month % 12 + 1, 1)
        yield d, min(nxt, end)
        d = nxt


def fetch_range(etype, s, e):
    """Return CSV rows (list of dicts) for [s, e), splitting if too many."""
    q = dict(starttime=s.isoformat(), endtime=e.isoformat(), eventtype=etype,
             reviewstatus="reviewed", **REGION)
    n = int(_get("count", **q))
    if n == 0:
        return []
    if n > MAX_ROWS:
        mid = s + (e - s) // 2
        return fetch_range(etype, s, mid) + fetch_range(etype, mid, e)
    text = _get("query", format="csv", orderby="time-asc", **q)
    return list(csv.DictReader(io.StringIO(text)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2022-01-01")
    ap.add_argument("--end", default="2025-01-01")
    args = ap.parse_args()
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    RAW.mkdir(parents=True, exist_ok=True)

    for etype in EVENT_TYPES:
        rows = []
        for s, e in months(start, end):
            chunk = fetch_range(etype, s, e)
            rows += chunk
            print(f"{etype:17s} {s} .. {e}: {len(chunk):6d}  (total {len(rows)})")
        out = RAW / f"{etype.replace(' ', '_')}.csv"
        if rows:
            with open(out, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=rows[0].keys())
                w.writeheader()
                w.writerows(rows)
        print(f"==> {out.name}: {len(rows)} rows\n")


if __name__ == "__main__":
    main()
