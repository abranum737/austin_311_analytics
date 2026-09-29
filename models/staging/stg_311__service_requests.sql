-- One row per service request: latest version only, typed and renamed.
with source as (

    select * from {{ source('austin_311', 'raw_service_requests') }}

),

typed as (

    select
        cast(sr_number as varchar)                              as service_request_id,
        trim(cast(sr_type_desc as varchar))                     as request_type,
        trim(cast(sr_department_desc as varchar))               as department,
        trim(cast(sr_method_received_desc as varchar))          as intake_channel,
        trim(cast(sr_status_desc as varchar))                   as status,

        try_cast(sr_created_date as timestamp)                  as created_at,
        try_cast(sr_updated_date as timestamp)                  as updated_at,
        try_cast(sr_closed_date as timestamp)                   as closed_at,
        try_cast(sr_status_date as timestamp)                   as status_changed_at,

        nullif(trim(cast(sr_location as varchar)), '')          as address,
        nullif(trim(cast(sr_location_zip_code as varchar)), '') as zip_code,
        try_cast(sr_location_council_district as integer)       as council_district,
        try_cast(sr_location_lat as double)                     as latitude,
        try_cast(sr_location_long as double)                    as longitude,

        try_cast(_loaded_at as timestamp)                       as _loaded_at

    from source
    where sr_number is not null

)

select *
from typed
qualify row_number() over (
    partition by service_request_id
    order by updated_at desc nulls last, _loaded_at desc
) = 1
