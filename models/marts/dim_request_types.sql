-- One row per request type with its owning department and lifetime volume.
select
    request_type,
    arg_max(department, created_at)      as department,
    count(*)                             as lifetime_requests,
    min(created_date)                    as first_seen_date,
    max(created_date)                    as last_seen_date
from {{ ref('int_service_requests__enriched') }}
group by request_type
