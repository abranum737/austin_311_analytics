# Austin 311: How Fast Does the City Respond?

An end-to-end analytics project on Austin's 311 service requests: incremental ingestion from
the City of Austin open data API, a tested dbt warehouse on DuckDB, a semantic layer of shared
metrics, and a Tableau Public dashboard, refreshed daily by GitHub Actions.

**Dashboard:** _[Tableau Public link]_ · **Data docs & lineage:** _[dbt docs link]_ · **Write-up:** _[portfolio link]_

## The question

_[1–2 sentences: who is this for, and what decision does it help with? e.g. "Which request types
and council districts wait longest for resolution, and is that changing?"]_

## Architecture

```mermaid
flowchart LR
    A[Austin Open Data API<br/>xwdj-i9he] -->|Python, incremental| B[Raw NDJSON<br/>append-only]
    B --> C[staging<br/>typed + deduplicated]
    C --> D[intermediate<br/>time dims + quality flags]
    D --> E[marts<br/>fct / dim / daily agg]
    E --> F[Semantic layer<br/>shared metrics]
    E -->|CSV export| G[Tableau Public]
    H[GitHub Actions<br/>daily] -.-> A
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
- _[Add your dashboard design decisions: audience, layout, color, what you left out and why.]_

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
dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .
```

## What I'd do next

_[e.g. add a request-category mapping, forecast weekly volume, compare districts per capita using census data.]_

Data: [Austin 311 Public Data](https://data.austintexas.gov/Utilities-and-City-Services/Austin-311-Public-Data/xwdj-i9he), City of Austin Open Data Portal.
