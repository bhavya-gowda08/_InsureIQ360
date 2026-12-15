{{ config(
    materialized='table',
    schema='gold'
) }}

SELECT
    status,
    COUNT(claim_id) AS total_claims,
    SUM(claimed_amount) AS total_claimed_amount,
    AVG(claimed_amount) AS average_claim_amount
FROM workspace.gold.fact_claim
GROUP BY status
