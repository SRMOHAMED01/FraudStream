{{ config(materialized='table') }}
SELECT rule, count(*) AS n FROM {{ ref('stg_decisions') }} GROUP BY 1
