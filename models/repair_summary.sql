{{ config(materialized='table') }}

SELECT
    COUNT(repair_id) AS total_repairs,
    SUM(estimate) AS total_repair_estimate,
    SUM(approved_amount) AS total_approved_amount,
    AVG(estimate) AS average_repair_estimate,
    AVG(approved_amount) AS average_approved_amount
FROM workspace.gold.fact_repair
