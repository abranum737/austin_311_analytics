-- Daily grain for Tableau: small enough to publish, detailed enough to slice.
-- Resolution time is stored as a sum + count so averages stay correct after re-aggregation.
select
    created_date,
    created_fiscal_year,
    council_district,
    department,
    request_type,
    intake_channel,
    count(*)                                                    as requests_opened,
    count(*) filter (where is_closed)                           as requests_closed,
    count(resolution_hours)                                     as requests_with_valid_resolution,
    sum(resolution_hours)                                       as total_resolution_hours
from {{ ref('fct_service_requests') }}
group by all
