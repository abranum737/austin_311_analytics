{{ config(severity='warn') }}
-- Warn if more than 1% of requests have a close date before their create date (source data drift).
select share_invalid
from (
    select avg(case when has_invalid_close_date then 1.0 else 0.0 end) as share_invalid
    from {{ ref('fct_service_requests') }}
)
where share_invalid > 0.01
