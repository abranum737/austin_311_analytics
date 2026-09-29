{# City of Austin fiscal year: FY2026 = Oct 1, 2025 - Sep 30, 2026 #}
{% macro fiscal_year(ts) -%}
    (extract(year from {{ ts }}) + case when extract(month from {{ ts }}) >= {{ var('fiscal_year_start_month') }} then 1 else 0 end)::integer
{%- endmacro %}
