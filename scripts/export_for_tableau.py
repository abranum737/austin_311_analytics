"""
Export dbt marts to CSV for Tableau Public (which can't connect to DuckDB directly).

Outputs to data/export/:
  agg_daily_requests.csv        - daily counts by district, department, type, channel
  dim_request_types.csv         - request type lookup
  service_requests_fy2023.csv   - request-level rows from FY2023 (for medians)
  service_requests_last_365.csv - request-level rows for the past year (for the map)
"""

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
EXPORT_DIR = ROOT / "data" / "export"

QUERIES = {
    # FY2023 onward only: earlier years are incomplete (see README, "Complete history starts in FY2023").
    "agg_daily_requests": "select * from marts.agg_daily_requests where created_fiscal_year >= 2023 order by created_date",
    "dim_request_types": "select * from marts.dim_request_types order by request_type",
    # Request-level rows (no coordinates) so Tableau can compute true medians by fiscal year.
    "service_requests_fy2023": """
        select service_request_id, request_type, department, intake_channel, status,
               council_district, zip_code, created_fiscal_year, created_at, closed_at, resolution_hours
        from marts.fct_service_requests
        where created_fiscal_year >= 2023
    """,
    "service_requests_last_365": """
        select service_request_id, request_type, department, intake_channel, status,
               council_district, zip_code, latitude, longitude, created_at, closed_at, resolution_hours
        from marts.fct_service_requests
        where created_date >= (select max(created_date) from marts.fct_service_requests) - interval 365 day
          and latitude is not null and longitude is not null
          -- drop the placeholder location (3.44, -105.98) the source uses for requests with no address
          and latitude between 29.9 and 30.7 and longitude between -98.2 and -97.3
    """,
}


def main() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(ROOT / "austin_311.duckdb"), read_only=True)
    for name, sql in QUERIES.items():
        path = EXPORT_DIR / f"{name}.csv"
        con.sql(sql).write_csv(str(path))
        rows = con.sql(f"select count(*) from ({sql})").fetchone()[0]
        print(f"{name}: {rows:,} rows -> {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
