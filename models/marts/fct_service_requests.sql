{{
    config(
        materialized='incremental',
        unique_key='service_request_id',
        on_schema_change='append_new_columns'
    )
}}

-- One row per service request. Incremental: only reprocesses requests updated since the last run.
select
    service_request_id,
    request_type,
    department,
    intake_channel,
    status,
    council_district,
    zip_code,
    latitude,
    longitude,
    created_at,
    created_date,
    created_fiscal_year,
    created_day_of_week,
    created_hour,
    closed_at,
    is_closed,
    has_invalid_close_date,
    resolution_hours,
    updated_at
from {{ ref('int_service_requests__enriched') }}

{% if is_incremental() %}
where updated_at > (select max(updated_at) from {{ this }})
{% endif %}
