{{ config(materialized='table') }}

SELECT
    status,
    COUNT(payment_id) AS total_payments,
    SUM(amount) AS total_payment_amount,
    AVG(amount) AS average_payment_amount
FROM workspace.gold.fact_payment
GROUP BY status
