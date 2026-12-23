# Austin 311: How Fast Does the City Respond?

An end-to-end analytics project on Austin's 311 service requests: incremental ingestion from
the City of Austin open data API, a tested dbt warehouse on DuckDB, a semantic layer of shared
metrics, and a Tableau Public dashboard. The whole pipeline refreshes with four commands (see *Run it locally*).

**Dashboard:** [Tableau Public](https://public.tableau.com/views/Austin311Analytics/Dashboard1) · **Data docs & lineage:** [dbt docs](https://abranum737.github.io/austin_311_analytics/dbt/) · **Portfolio:** [abranum737.github.io](https://abranum737.github.io)

## The question

**Is Austin getting faster at resolving 311 requests, and who is still waiting longest?**
The dashboard is built for council office staff and engaged residents: it shows how resolution
times are trending by fiscal year, and which request types and council districts lag behind, so
attention goes where waits are longest.

**Short answer:** outside the February 2023 ice storm, the typical request has been resolved in about a day
(22–35 hours) for four years running, with slower summers. FY2023's much higher median (45.5 hours) comes
from roughly 43,000 storm-debris pickups that took a median of about 90 days.

## Architecture

```mermaid
flowchart LR
    A[Austin Open Data API<br/>xwdj-i9he] -->|Python, incremental| B[Raw NDJSON<br/>append-only]
    B --> C[staging<br/>typed + deduplicated]
    C --> D[intermediate<br/>time dims + quality flags]
    D --> E[marts<br/>fct / dim / daily agg]
    E --> F[Semantic layer<br/>shared metrics]
    E -->|CSV export| G[Tableau Public]
    H[Council district<br/>boundaries GeoJSON] --> G
```

| Layer | Model | Grain |
|---|---|---|
| Staging | `stg_311__service_requests` | One row per request (latest version) |
| Intermediate | `int_service_requests__enriched` | One row per request, with fiscal year, resolution time, data-quality flags |
| Marts | `fct_service_requests` (incremental) | One row per request |
| | `dim_request_types` | One row per request type |
| | `agg_daily_requests` | Day × district × department × type × channel |

## Design decisions

- **Append-only landing, dedupe in dbt.** The API returns a request again every time it changes. Landing every
  version and keeping the latest in staging makes ingestion simple, replayable, and auditable.
- **Incremental extraction by watermark.** Each run pulls only records updated since the latest `sr_updated_date`
  already landed.
- **Flag bad data, don't drop it.** Some requests have a close date before their create date. They stay in the
  data with `has_invalid_close_date = true` and are excluded only from resolution-time metrics. A warning test
  fires if their share goes above 1%.
- **Averages that survive re-aggregation.** The daily table stores total resolution hours and a count instead of an
  average, so Tableau can roll it up to any level without averaging averages.
- **Fiscal years match the City's.** Austin's fiscal year runs October–September, so reporting lines up with how
  the City budgets.
- **Complete history starts in FY2023.** Extraction is keyed on *updated* date from October 2022, so earlier years
  only contain older requests that happened to change later (FY2022 shows ~184k requests vs. ~341k in FY2023).
  The Tableau export keeps FY2023 onward rather than presenting partial years as real trends.
- **Placeholder coordinates are excluded from the map.** About 900 requests a year (mostly "Street Light Issue -
  No Address") carry a dummy location in the Pacific Ocean (3.44, -105.98). The map export keeps only points
  inside the Austin area; these requests still count everywhere else.
- **Medians, not averages, on the dashboard.** Resolution time is heavily skewed (a few requests stay open for
  months), so the median is the headline number.
- **The ice storm is annotated, not removed.** The Feb 2023 storm drove both FY2023's request volume and its median.
  Dropping it would make FY2023 look normal; leaving it unmarked would flatten every other month. The trend chart
  caps the y-axis and labels the spike instead.
- **Recent periods are labeled as still maturing.** Requests that are still open have no resolution time yet, so the
  latest months look faster, and the latest fiscal year's closure rate looks lower, than they will once everything closes.
- **One year selector drives the whole dashboard.** A fiscal-year parameter feeds the KPI cards, the district map, and
  the request-type ranking, so every view always shows the same year.
- **Click a district to filter.** Official council district boundaries (City of Austin open data) are joined on
  district number; clicking a district filters the KPIs, trend, request types, and intake channels to that district.
- **One accent color for "slower than citywide median."** Everything else stays neutral, so the eye goes straight
  to the problems.

## Validation: small bugs, big discrepancies

Every KPI is reconciled against an independent calculation from the exported data
(`python scripts/check_dashboard_numbers.py`), for every fiscal year. That check caught several bugs
that looked plausible on screen:

| Issue | What the dashboard showed | Correct | Fix |
|---|---|---|---|
| KPI median calculations typed as whole numbers, silently dropping decimals | FY2025 median "no change" vs. prior year | ▲0.4% (25.5 → 25.6 hrs) | Set the calculated fields to decimal |
| Closure-rate change not scaled to points | ▲0.0 pts for FY2025 | ▼0.3 pts | Multiply the difference by 100 |
| Missing parentheses: `latest − prior × 100` | ▼98.5 pts | ▼1.2 pts (FY2026) | `(latest − prior) × 100` |
| Top request types ranked before the year filter applied | A type with 2 requests in the top-types list | Ranking within the selected year | Made the year filter a context filter |
| A filter control removed from the dashboard kept filtering its sheet | District 6 median of 1,647 hrs (storm debris only) | 214 hrs, all request types, FY2023 | Removed the hidden filter |
| A fixed citywide value summed across rows | Reference line in the wrong place | Citywide median | Aggregate with MIN, not SUM |

None of these raised an error. Each one produced a believable number, which is why the reconciliation
runs for every year, not just the default view.

## Metrics (semantic layer)

| Metric | Definition |
|---|---|
| Requests opened | Count of service requests |
| Requests closed | Requests with a close date |
| Closure rate | Closed ÷ opened |
| Average hours to resolve | Total resolution hours ÷ requests with a valid resolution time |
| Median hours to resolve | Median resolution hours |

## Run it locally

```bash
pip install -r requirements.txt
python ingest/extract_311.py          # first run backfills from FY2023
dbt build --profiles-dir .            # models + tests
python scripts/export_for_tableau.py  # CSVs for Tableau in data/export/
python scripts/check_dashboard_numbers.py  # expected KPI values to reconcile the dashboard against
dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .
```

## What I'd do next

- Group ~400 request types into ~15 categories (sanitation, traffic, code enforcement, animals...) for a cleaner top level.
- Treat duplicate requests separately: about 3% of last year's requests are marked as duplicates.
- Compare districts per 1,000 residents using census population.
- Add neighborhood names with a spatial join in dbt (DuckDB spatial extension + the City's neighborhood boundaries).
- Schedule the refresh (GitHub Actions or a small cloud VM).
- Forecast weekly request volume by department to help with staffing.

Data: [Austin 311 Public Data](https://data.austintexas.gov/Utilities-and-City-Services/Austin-311-Public-Data/xwdj-i9he)
and [Council District boundaries](https://data.austintexas.gov/d/w3v2-cj58), City of Austin Open Data Portal.
