{{ config(materialized='table') }}
SELECT date_trunc('hour', event_time) AS hour, count(*) AS n FROM {{ ref('stg_decisions') }} GROUP BY 1
