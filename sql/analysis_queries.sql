-- ================================================================
-- ANALYSIS QUERIES - UPI Transaction Deep Dive
-- ================================================================
-- These queries answer the key business questions about UPI success
-- Written like I'm exploring the data for the first time
-- ================================================================


-- QUERY 1: Bank-wise Payment Success Rate with Ranking
-- =====================================================
-- BUSINESS QUESTION: Which banks have the worst payment success rates?
-- we need to rank all 15 banks and flag the bottom 3 performing ones
-- This is critical for understanding where we're losing money at scale

SELECT
    sender_bank,
    COUNT(*) as total_transactions,
    SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) as successful_txns,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*), 2) as psr_percentage,
    RANK() OVER (ORDER BY 100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*) ASC) as rank_worst_to_best,
    PERCENT_RANK() OVER (ORDER BY 100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*) ASC) as percentile_rank,
    -- CASE to flag bottom 3
    CASE
        WHEN RANK() OVER (ORDER BY 100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*) ASC) <= 3
        THEN 'BOTTOM 3 - INVESTIGATE'
        ELSE 'OK'
    END as flag
FROM upi_transactions
GROUP BY sender_bank
ORDER BY psr_percentage ASC;


-- QUERY 2: Decline Type Breakdown (Technical vs Business) per Bank
-- ================================================================
-- BUSINESS QUESTION: Are banks failing because of infrastructure issues
-- (Technical declines) or because of user behavior/limits (Business declines)?
-- This tells us where to point the blame and where to make improvements

SELECT
    sender_bank,
    -- total failed transactions
    COUNT(*) FILTER (WHERE transaction_status = 'Failed') as total_failures,
    -- break down by decline type
    COUNT(*) FILTER (WHERE decline_type = 'Technical') as technical_declines,
    COUNT(*) FILTER (WHERE decline_type = 'Business') as business_declines,
    -- percentages make it easier to see the pattern
    ROUND(100.0 * COUNT(*) FILTER (WHERE decline_type = 'Technical') / NULLIF(COUNT(*) FILTER (WHERE transaction_status = 'Failed'), 0), 2) as pct_technical,
    ROUND(100.0 * COUNT(*) FILTER (WHERE decline_type = 'Business') / NULLIF(COUNT(*) FILTER (WHERE transaction_status = 'Failed'), 0), 2) as pct_business
FROM upi_transactions
WHERE transaction_status = 'Failed'
GROUP BY sender_bank
ORDER BY technical_declines DESC;
-- could also do this with a CTE and subqueries, but this is cleaner


-- QUERY 3: Peak Hour Drop-off Analysis
-- ====================================
-- BUSINESS QUESTION: which hours have the worst failure rates?
-- and which banks are responsible for those failures?
-- this uses LAG to compare hour-to-hour changes

WITH hourly_banks AS (
    SELECT
        EXTRACT(HOUR FROM timestamp)::INT as hour,
        sender_bank,
        COUNT(*) as txn_count,
        SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) as failure_count,
        ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) as failure_rate
    FROM upi_transactions
    GROUP BY hour, sender_bank
)
SELECT
    hour,
    sender_bank,
    txn_count,
    failure_rate,
    -- LAG to see previous hour's failure rate
    LAG(failure_rate) OVER (PARTITION BY sender_bank ORDER BY hour) as prev_hour_failure_rate,
    -- calculate drop-off
    ROUND(failure_rate - LAG(failure_rate) OVER (PARTITION BY sender_bank ORDER BY hour), 2) as drop_off_pct,
    -- running sum of failures throughout the day
    SUM(failure_count) OVER (PARTITION BY sender_bank ORDER BY hour) as cumulative_failures
FROM hourly_banks
ORDER BY hour, sender_bank;


-- QUERY 4: Daily Active Users (DAU) Trend with 7-day Rolling Average
-- ===================================================================
-- BUSINESS QUESTION: how many active users do we have each day?
-- are there any suspicious dips? what's the trend?
-- 7-day rolling average smooths out daily noise

WITH daily_users AS (
    SELECT
        DATE(timestamp) as date,
        COUNT(DISTINCT user_id) as dau
    FROM upi_transactions
    GROUP BY DATE(timestamp)
)
SELECT
    date,
    dau,
    -- 7-day rolling average using window function
    ROUND(AVG(dau) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 0) as rolling_avg_7day,
    -- also show 30-day to see longer trends
    ROUND(AVG(dau) OVER (ORDER BY date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW), 0) as rolling_avg_30day,
    -- compare to previous day
    LAG(dau) OVER (ORDER BY date) as prev_day_dau,
    ROUND(100.0 * (dau - LAG(dau) OVER (ORDER BY date)) / LAG(dau) OVER (ORDER BY date), 2) as pct_change_from_prev_day
FROM daily_users
ORDER BY date;


-- QUERY 5: Merchant Category Performance Analysis
-- ===============================================
-- BUSINESS QUESTION: which merchant categories have the worst failure rates?
-- is it infrastructure problems or user behavior causing those failures?

SELECT
    merchant_category,
    COUNT(*) as total_transactions,
    SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) as successful,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*), 2) as success_rate,
    -- break down failures by type
    SUM(CASE WHEN decline_type = 'Technical' THEN 1 ELSE 0 END) as technical_failures,
    SUM(CASE WHEN decline_type = 'Business' THEN 1 ELSE 0 END) as business_failures,
    -- which type dominates?
    CASE
        WHEN SUM(CASE WHEN decline_type = 'Technical' THEN 1 ELSE 0 END) > SUM(CASE WHEN decline_type = 'Business' THEN 1 ELSE 0 END)
        THEN 'Infrastructure'
        ELSE 'User Behavior'
    END as dominant_failure_type
FROM upi_transactions
GROUP BY merchant_category
ORDER BY success_rate ASC;


-- QUERY 6: State-wise Transaction Heatmap Data (Geographic Analysis)
-- ==================================================================
-- BUSINESS QUESTION: which states are performing well vs struggling?
-- what's the geographic distribution of our user base and their behavior?

SELECT
    state,
    -- volume metrics
    COUNT(*) as total_transactions,
    COUNT(DISTINCT user_id) as unique_users,
    -- success metrics
    SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) as successful_txns,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*), 2) as success_rate,
    -- financial metrics
    ROUND(AVG(amount), 0) as avg_transaction_amount,
    ROUND(SUM(amount), 0) as total_volume_amount,
    -- performance vs national average (subquery approach)
    ROUND(AVG(latency_ms), 0) as avg_latency_ms
FROM upi_transactions
GROUP BY state
ORDER BY success_rate DESC;


-- QUERY 7: High-Value Transaction Risk Analysis
-- ==============================================
-- BUSINESS QUESTION: are high-value transactions (>₹50,000) riskier?
-- do they fail at different rates than regular transactions?
-- using CTE + CASE WHEN pattern

WITH txn_buckets AS (
    SELECT
        transaction_id,
        amount,
        CASE
            WHEN amount >= 50000 THEN 'High Value (≥₹50K)'
            WHEN amount >= 10000 THEN 'Medium (₹10K-50K)'
            ELSE 'Small (<₹10K)'
        END as amount_bucket,
        transaction_status,
        failure_reason,
        sender_bank
    FROM upi_transactions
)
SELECT
    amount_bucket,
    COUNT(*) as total_txns,
    SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) as successful,
    SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) as failed,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) as failure_rate,
    -- most common failure reason for this bucket
    MODE() WITHIN GROUP (ORDER BY failure_reason) as top_failure_reason
FROM txn_buckets
GROUP BY amount_bucket
ORDER BY CASE
    WHEN amount_bucket = 'High Value (≥₹50K)' THEN 1
    WHEN amount_bucket = 'Medium (₹10K-50K)' THEN 2
    ELSE 3
END;


-- QUERY 8: Latency vs Failure Correlation
-- ========================================
-- BUSINESS QUESTION: do failed transactions have higher latencies?
-- this reveals whether failures are infrastructure-driven
-- bucket latency into ranges and analyze failure rates per bucket

WITH latency_buckets AS (
    SELECT
        CASE
            WHEN latency_ms <= 200 THEN '0-200ms (Fast)'
            WHEN latency_ms <= 500 THEN '200-500ms (Normal)'
            WHEN latency_ms <= 1000 THEN '500-1000ms (Slow)'
            ELSE '>1000ms (Very Slow)'
        END as latency_range,
        transaction_status,
        latency_ms,
        sender_bank
    FROM upi_transactions
)
SELECT
    latency_range,
    COUNT(*) as txn_count,
    ROUND(AVG(latency_ms), 0) as avg_latency,
    MIN(latency_ms) as min_latency,
    MAX(latency_ms) as max_latency,
    -- failure metrics
    SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) as failed_count,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) as failure_rate,
    -- bank-specific analysis within this latency range
    STRING_AGG(DISTINCT sender_bank, ', ' ORDER BY sender_bank) as banks_in_range
FROM latency_buckets
GROUP BY latency_range
ORDER BY CASE
    WHEN latency_range = '0-200ms (Fast)' THEN 1
    WHEN latency_range = '200-500ms (Normal)' THEN 2
    WHEN latency_range = '500-1000ms (Slow)' THEN 3
    ELSE 4
END;
