-- Adds time dimensions, resolution time, and data-quality flags.
with requests as (

    select * from {{ ref('stg_311__service_requests') }}

)

select
    *,

    cast(created_at as date)                          as created_date,
    {{ fiscal_year('created_at') }}                   as created_fiscal_year,
    dayname(created_at)                               as created_day_of_week,
    extract(hour from created_at)::integer            as created_hour,

    closed_at is not null                             as is_closed,

    -- Records closed before they were opened exist in the source; keep them, flag them,
    -- and exclude them from resolution-time metrics instead of silently dropping rows.
    coalesce(closed_at < created_at, false)           as has_invalid_close_date,

    case
        when closed_at is not null and closed_at >= created_at
            then date_diff('minute', created_at, closed_at) / 60.0
    end                                               as resolution_hours

from requests
