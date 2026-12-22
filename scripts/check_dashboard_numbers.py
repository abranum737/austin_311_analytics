"""
Print the numbers the Tableau dashboard should show, computed independently from the
exported CSV. Run after every refresh and compare against each KPI card for every fiscal year.

    python scripts/check_dashboard_numbers.py
"""

from pathlib import Path

import duckdb

CSV = Path(__file__).resolve().parents[1] / "data" / "export" / "service_requests_fy2023.csv"

SQL = f"""
with fy as (
    select
        created_fiscal_year                                   as fiscal_year,
        count(*)                                              as requests,
        100.0 * count(closed_at) / count(*)                   as closure_rate,
        median(resolution_hours)                              as median_hours
    from read_csv_auto('{CSV.as_posix()}')
    group by 1
)
select
    fiscal_year,
    requests,
    round(100.0 * (requests / lag(requests) over w - 1), 1)            as requests_chg_pct,
    round(median_hours, 1)                                              as median_hours,
    round(100.0 * (median_hours / lag(median_hours) over w - 1), 1)    as median_chg_pct,
    round(closure_rate, 1)                                              as closure_rate_pct,
    round(closure_rate - lag(closure_rate) over w, 1)                   as closure_chg_pts
from fy
window w as (order by fiscal_year)
order by fiscal_year
"""


def main() -> None:
    duckdb.sql(SQL).show()


if __name__ == "__main__":
    main()
