{{ config(materialized='table') }}

WITH policy_summary AS (
    SELECT
        product,
        COUNT(policy_id) AS total_policies,
        SUM(premium) AS total_premium
    FROM workspace.gold.dim_policy
    GROUP BY product
),

claim_summary AS (
    SELECT
        p.product,
        COUNT(c.claim_id) AS total_claims,
        SUM(c.claimed_amount) AS total_claim_amount,
        AVG(c.claimed_amount) AS average_claim_amount
    FROM workspace.gold.fact_claim c
    INNER JOIN workspace.gold.dim_policy p
        ON c.policy_id = p.policy_id
    GROUP BY p.product
)

SELECT
    ps.product,
    ps.total_policies,
    COALESCE(cs.total_claims, 0) AS total_claims,
    ps.total_premium,
    COALESCE(cs.total_claim_amount, 0) AS total_claim_amount,
    cs.average_claim_amount
FROM policy_summary ps
LEFT JOIN claim_summary cs
    ON ps.product = cs.product
