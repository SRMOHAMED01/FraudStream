{{ config(materialized='view') }}
SELECT * FROM {{ source('fraud','decisions') }}
