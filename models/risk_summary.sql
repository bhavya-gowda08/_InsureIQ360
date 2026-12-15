{{ config(
    materialized='table'
) }}

SELECT
    CASE
        WHEN claimed_amount < 100000 THEN 'Low'
        WHEN claimed_amount <= 300000 THEN 'Medium'
        ELSE 'High'
    END AS risk_category,

    COUNT(*) AS total_claims,
    SUM(claimed_amount) AS total_claimed_amount,
    AVG(claimed_amount) AS average_claim_amount

FROM workspace.silver.silver_kafka_claim_events

WHERE event_id IS NOT NULL
  AND claim_id IS NOT NULL
  AND claimed_amount > 0

GROUP BY
    CASE
        WHEN claimed_amount < 100000 THEN 'Low'
        WHEN claimed_amount <= 300000 THEN 'Medium'
        ELSE 'High'
    END
