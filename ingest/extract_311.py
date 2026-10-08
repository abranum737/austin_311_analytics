"""
Extract Austin 311 service requests from the City of Austin open data portal (Socrata).

Append-only landing: each run writes one newline-delimited JSON file to data/raw/.
Incremental: only pulls records updated since the latest `sr_updated_date` already landed.
Deduplication to the latest version of each request happens downstream in dbt staging.

Usage:
    python ingest/extract_311.py                   # incremental (full load on first run)
    python ingest/extract_311.py --since 2022-10-01 # backfill from a date
Optional: set SOCRATA_APP_TOKEN to raise API rate limits.
"""

import argparse
import glob
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import requests

DATASET_ID = "xwdj-i9he"
BASE_URL = f"https://data.austintexas.gov/resource/{DATASET_ID}.json"
RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
PAGE_SIZE = 50_000
DEFAULT_START = "2022-10-01"  # start of FY2023; widen for a bigger backfill

# Columns dbt staging depends on. Socrata omits keys that are null, so every landed row is
# padded with all of them; a page with no closed requests can't drop sr_closed_date.
EXPECTED_COLUMNS = [
    "sr_number", "sr_type_desc", "sr_department_desc", "sr_method_received_desc",
    "sr_status_desc", "sr_status_date", "sr_created_date", "sr_updated_date",
    "sr_closed_date", "sr_location", "sr_location_zip_code",
    "sr_location_council_district", "sr_location_lat", "sr_location_long",
]


def current_watermark() -> str | None:
    """Latest sr_updated_date across everything already landed."""
    files = glob.glob(str(RAW_DIR / "*.ndjson"))
    if not files:
        return None
    con = duckdb.connect()
    value = con.execute(
        f"""
        select max(try_cast(sr_updated_date as timestamp))
        from read_json('{RAW_DIR}/*.ndjson', format='newline_delimited',
                       union_by_name=true, columns={{'sr_updated_date': 'VARCHAR'}})
        """
    ).fetchone()[0]
    return value.strftime("%Y-%m-%dT%H:%M:%S") if value else None


def fetch_page(session: requests.Session, where: str, offset: int) -> list[dict]:
    params = {
        "$where": where,
        "$order": "sr_updated_date, sr_number",
        "$limit": PAGE_SIZE,
        "$offset": offset,
    }
    for attempt in range(5):
        resp = session.get(BASE_URL, params=params, timeout=120)
        if resp.status_code == 200:
            return resp.json()
        wait = 2**attempt
        print(f"  HTTP {resp.status_code}, retrying in {wait}s", file=sys.stderr)
        time.sleep(wait)
    resp.raise_for_status()
    return []


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", help="Pull records updated on/after this date (YYYY-MM-DD)")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    since = args.since or current_watermark() or DEFAULT_START
    where = f"sr_updated_date >= '{since}'"
    print(f"Extracting records where {where}")

    session = requests.Session()
    if token := os.getenv("SOCRATA_APP_TOKEN"):
        session.headers["X-App-Token"] = token

    run_ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = RAW_DIR / f"sr_{run_ts}.ndjson"
    loaded_at = datetime.now(timezone.utc).isoformat()

    total, offset = 0, 0
    with out_path.open("w") as f:
        while True:
            rows = fetch_page(session, where, offset)
            if not rows:
                break
            for row in rows:
                for col in EXPECTED_COLUMNS:
                    row.setdefault(col, None)
                row["_loaded_at"] = loaded_at
                f.write(json.dumps(row) + "\n")
            total += len(rows)
            offset += PAGE_SIZE
            print(f"  fetched {total:,} rows")
            if len(rows) < PAGE_SIZE:
                break

    if total == 0:
        out_path.unlink()
        print("No new records.")
    else:
        print(f"Landed {total:,} rows -> {out_path.name}")


if __name__ == "__main__":
    main()
