# Austin 311: How Fast Does the City Respond?

An end-to-end analytics project on Austin's 311 service requests: incremental ingestion from
the City of Austin open data API, a tested dbt warehouse on DuckDB, a semantic layer of shared
metrics, and a Tableau Public dashboard. The whole pipeline refreshes with four commands (see *Run it locally*).

**Dashboard:** Tableau Public (coming soon) · **Data docs & lineage:** [dbt docs](https://abranum737.github.io/austin_311_analytics/dbt/) · **Portfolio:** [abranum737.github.io](https://abranum737.github.io)

## The question

**Is Austin getting faster at resolving 311 requests, and who is still waiting longest?**
The dashboard is built for council office staff and engaged residents: it shows how resolution
times are trending by fiscal year, and which request types and council districts lag behind, so
attention goes where waits are longest.

## Architecture

```mermaid
flowchart LR
    A[Austin Open Data API<br/>xwdj-i9he] -->|Python, incremental| B[Raw NDJSON<br/>append-only]
    B --> C[staging<br/>typed + deduplicated]
    C --> D[intermediate<br/>time dims + quality flags]
    D --> E[marts<br/>fct / dim / daily agg]
    E --> F[Semantic layer<br/>shared metrics]
    E -->|CSV export| G[Tableau Public]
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
- **Medians, not averages, on the dashboard.** Resolution time is heavily skewed (a few requests stay open for
  months), so the median is the headline number and the average is available on hover.
- **Recent periods are labeled as still maturing.** Requests that are still open have no resolution time yet, so the
  latest weeks look faster than they will once everything closes. The trend chart marks the most recent 60 days.
- **Compare districts within request type.** Districts differ in *what* gets reported (downtown has many fast
  parking and noise complaints), so the district view can be filtered to one request type to compare like with like.
- **One accent color for "slower than citywide median."** Everything else stays neutral, so the eye goes straight
  to the problems.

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

- Group ~400 request types into ~15 categories (sanitation, traffic, code enforcement, animals...) for a cleaner top level.
- Treat duplicate requests separately: about 3% of last year's requests are marked as duplicates.
- Compare districts per 1,000 residents using census population.
- Schedule the refresh (GitHub Actions or a small cloud VM) and publish dbt docs to GitHub Pages.
- Forecast weekly request volume by department to help with staffing.

Data: [Austin 311 Public Data](https://data.austintexas.gov/Utilities-and-City-Services/Austin-311-Public-Data/xwdj-i9he), City of Austin Open Data Portal.
