-- =============================================================
-- customer_behavior.sql
-- RFM segmentation and behavioral pattern queries
-- =============================================================

-- ---------------------------------------------------------------
-- 1. RFM Scoring
-- ---------------------------------------------------------------
WITH rfm_base AS (
    SELECT
        customer_id,
        MAX(transaction_date)                    AS last_purchase_date,
        COUNT(DISTINCT order_id)                 AS frequency,
        ROUND(SUM(net_amount), 2)                AS monetary,
        DATEDIFF('day', MAX(transaction_date), '2025-01-01') AS recency
    FROM transactions
    GROUP BY customer_id
),
rfm_scores AS (
    SELECT *,
        NTILE(4) OVER (ORDER BY recency ASC)    AS r_score,
        NTILE(4) OVER (ORDER BY frequency DESC) AS f_score,
        NTILE(4) OVER (ORDER BY monetary DESC)  AS m_score
    FROM rfm_base
)
SELECT *,
    r_score + f_score + m_score AS rfm_total,
    CASE
        WHEN r_score + f_score + m_score >= 10 THEN 'Champions'
        WHEN r_score + f_score + m_score >= 8  THEN 'Loyal Customers'
        WHEN r_score + f_score + m_score >= 6  THEN 'Potential Loyalists'
        WHEN r_score + f_score + m_score >= 4  THEN 'At Risk'
        ELSE 'Lost'
    END AS segment
FROM rfm_scores;


-- ---------------------------------------------------------------
-- 2. Segment Revenue Summary
-- ---------------------------------------------------------------
WITH rfm_base AS (
    SELECT customer_id,
        DATEDIFF('day', MAX(transaction_date), '2025-01-01') AS recency,
        COUNT(DISTINCT order_id)   AS frequency,
        SUM(net_amount)            AS monetary
    FROM transactions GROUP BY customer_id
),
scored AS (
    SELECT *,
        NTILE(4) OVER (ORDER BY recency ASC)    AS r_score,
        NTILE(4) OVER (ORDER BY frequency DESC) AS f_score,
        NTILE(4) OVER (ORDER BY monetary DESC)  AS m_score
    FROM rfm_base
),
segmented AS (
    SELECT *, r_score+f_score+m_score AS total,
        CASE WHEN r_score+f_score+m_score >= 10 THEN 'Champions'
             WHEN r_score+f_score+m_score >= 8  THEN 'Loyal Customers'
             WHEN r_score+f_score+m_score >= 6  THEN 'Potential Loyalists'
             WHEN r_score+f_score+m_score >= 4  THEN 'At Risk'
             ELSE 'Lost' END AS segment
    FROM scored
)
SELECT segment,
    COUNT(*)                          AS customer_count,
    ROUND(AVG(recency), 1)            AS avg_recency_days,
    ROUND(AVG(frequency), 1)          AS avg_orders,
    ROUND(AVG(monetary), 2)           AS avg_spend,
    ROUND(SUM(monetary), 2)           AS total_revenue
FROM segmented
GROUP BY segment
ORDER BY total_revenue DESC;


-- ---------------------------------------------------------------
-- 3. Category Preference by Segment
-- ---------------------------------------------------------------
SELECT t.category, s.segment,
    COUNT(DISTINCT t.order_id)  AS orders,
    ROUND(SUM(t.net_amount), 2) AS net_revenue
FROM transactions t
JOIN (
    -- inline segment CTE for compatibility
    SELECT customer_id,
        CASE WHEN NTILE(4) OVER (ORDER BY DATEDIFF('day', MAX(transaction_date),'2025-01-01') ASC)
                + NTILE(4) OVER (ORDER BY COUNT(DISTINCT order_id) DESC)
                + NTILE(4) OVER (ORDER BY SUM(net_amount) DESC) >= 10 THEN 'Champions'
             ELSE 'Other' END AS segment
    FROM transactions GROUP BY customer_id
) s ON t.customer_id = s.customer_id
GROUP BY 1, 2
ORDER BY net_revenue DESC;


-- ---------------------------------------------------------------
-- 4. Monthly Purchase Trend
-- ---------------------------------------------------------------
SELECT
    DATE_TRUNC('month', transaction_date)   AS month,
    COUNT(DISTINCT order_id)                AS orders,
    COUNT(DISTINCT customer_id)             AS unique_customers,
    ROUND(SUM(net_amount), 2)               AS net_revenue,
    ROUND(AVG(net_amount), 2)               AS avg_basket_size
FROM transactions
GROUP BY 1
ORDER BY 1;


-- ---------------------------------------------------------------
-- 5. Repeat Purchase Rate
-- ---------------------------------------------------------------
WITH orders_per_customer AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM transactions
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                  AS repeat_rate_pct
FROM orders_per_customer;
