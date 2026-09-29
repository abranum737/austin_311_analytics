-- Resolution time must never be negative; invalid close dates should already be nulled out.
select service_request_id, resolution_hours
from {{ ref('fct_service_requests') }}
where resolution_hours < 0
