{{ config(materialized='table') }}
SELECT date_trunc('day', event_time) AS day, count(*) AS n FROM {{ ref('stg_decisions') }} GROUP BY 1
