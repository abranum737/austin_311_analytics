# Dashboard brief (fill in before opening Tableau)

Sketch on paper first. Build only what answers the question.

## Audience and question
- **Who:** _[e.g. a council member's staff, a curious resident, a department manager]_
- **Question:** _[the one question the dashboard must answer at a glance]_
- **Action:** _[what someone would do differently after seeing it]_

## Layout (single page, top to bottom)
1. **KPI strip:** requests opened, closure rate, median hours to resolve, each vs. the prior fiscal year.
2. **Trend:** weekly requests opened, fiscal year over fiscal year.
3. **Where:** map or bar chart by council district, colored by median hours to resolve.
4. **What:** top request types by volume, with resolution time next to each.
5. **How:** intake channel mix over time (phone vs. app vs. web).
- Filters: fiscal year, department, district. Clicking a district filters the rest of the page.

## Design system
- **Palette:** one neutral base, one accent for "needs attention," one muted color for comparisons. _[hex codes]_
- **Type:** one font family, 3 sizes max (title, label, number).
- **Rules:** every chart title states the takeaway; no legends where direct labels work; sort bars by value.

## Data sources in Tableau
- `agg_daily_requests.csv` for KPIs, trends, and breakdowns (re-aggregate using the sum and count columns).
- `service_requests_last_365.csv` for the map.
- `dim_request_types.csv` joined on `request_type`.
