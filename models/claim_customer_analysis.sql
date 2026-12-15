{{ config(materialized='table') }}

SELECT
    c.claim_id,
    c.policy_id,
    c.customer_id,
    cu.customer_name,
    cu.segment,
    cu.geography,
    p.product,
    p.premium,
    c.claim_type,
    c.claimed_amount,
    c.status,
    c.incident_date,
    c.agent_id
FROM workspace.gold.fact_claim c
INNER JOIN workspace.gold.dim_policy p
    ON c.policy_id = p.policy_id
INNER JOIN workspace.gold.dim_customer cu
    ON c.customer_id = cu.customer_id
