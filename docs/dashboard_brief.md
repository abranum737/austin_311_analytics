# Dashboard brief (fill in before opening Tableau)

Sketch on paper first. Build only what answers the question.

## Audience and question
- **Who:** Council office staff and engaged residents.
- **Question:** Is Austin getting faster at resolving 311 requests, and which request types and districts still wait longest?
- **Action:** Follow up with the department behind the slowest high-volume request types; check whether a district's slow median is real or just its mix of request types.

## Layout (single page, top to bottom)
1. **KPI strip:** requests opened, closure rate, median hours to resolve, each vs. the prior fiscal year.
2. **Trend:** weekly requests opened, fiscal year over fiscal year.
3. **Where:** map or bar chart by council district, colored by median hours to resolve.
4. **What:** top request types by volume, with resolution time next to each.
5. **How:** intake channel mix over time (phone vs. app vs. web).
- Filters: fiscal year, department, district. Clicking a district filters the rest of the page.

## Design system
- **Palette:** one neutral base, one accent for "needs attention," one muted color for comparisons. base `#4A5560` (slate), accent `#D9622B` (burnt orange, for slower than citywide median), muted `#B8C2CC` (prior year / comparisons)
- **Type:** one font family, 3 sizes max (title, label, number).
- **Rules:** every chart title states the takeaway; no legends where direct labels work; sort bars by value.

## Data sources in Tableau
- `service_requests_fy2023.csv` for KPIs, trends, and medians (medians need request-level rows).
- `agg_daily_requests.csv` for fast volume counts and channel mix (re-aggregate using the sum and count columns).
- `service_requests_last_365.csv` for the map.
- `dim_request_types.csv` joined on `request_type`.
