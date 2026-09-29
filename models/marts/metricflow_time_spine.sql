{{ config(materialized='table') }}
-- Daily date spine required by the dbt semantic layer (MetricFlow).
select cast(range as date) as date_day
from range(date '2014-01-01', date '2031-01-01', interval 1 day)
