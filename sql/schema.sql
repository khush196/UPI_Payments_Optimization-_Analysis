-- ================================================================
-- UPI Digital Payments Analysis Database Schema
-- Project: UPI Transaction Success Optimization
-- Author: Me (third-year CS student)
-- Purpose: store and analyze 500K+ UPI transactions
-- don't hardcode credentials, learned this the hard way lol
-- ================================================================

CREATE TABLE IF NOT EXISTS upi_transactions (
    id SERIAL PRIMARY KEY,
    transaction_id UUID UNIQUE NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    sender_bank VARCHAR(50) NOT NULL,
    receiver_bank VARCHAR(50) NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    payment_mode VARCHAR(50) NOT NULL,
    merchant_category VARCHAR(50) NOT NULL,
    transaction_status VARCHAR(20) NOT NULL, -- Success or Failed
    failure_reason VARCHAR(100),
    decline_type VARCHAR(20), -- Technical or Business
    user_id INT NOT NULL,
    device_type VARCHAR(20) NOT NULL,
    state VARCHAR(50) NOT NULL,
    latency_ms INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- indexes for performance
-- these are critical for the queries we're running
CREATE INDEX idx_timestamp ON upi_transactions(timestamp);
CREATE INDEX idx_sender_bank ON upi_transactions(sender_bank);
CREATE INDEX idx_receiver_bank ON upi_transactions(receiver_bank);
CREATE INDEX idx_transaction_status ON upi_transactions(transaction_status);
CREATE INDEX idx_user_id ON upi_transactions(user_id);
CREATE INDEX idx_state ON upi_transactions(state);
CREATE INDEX idx_merchant_category ON upi_transactions(merchant_category);

-- composite indexes for common query patterns
-- most analyses group by bank + status + time
CREATE INDEX idx_bank_status_time ON upi_transactions(sender_bank, transaction_status, timestamp);
CREATE INDEX idx_hour_bank ON upi_transactions(EXTRACT(HOUR FROM timestamp), sender_bank);

-- constraints to keep data clean
ALTER TABLE upi_transactions
ADD CONSTRAINT check_status CHECK (transaction_status IN ('Success', 'Failed')),
ADD CONSTRAINT check_decline_type CHECK (decline_type IS NULL OR decline_type IN ('Technical', 'Business')),
ADD CONSTRAINT check_device CHECK (device_type IN ('Android', 'iOS', 'Web')),
ADD CONSTRAINT check_amount CHECK (amount > 0);

-- validation rule: failure_reason should only exist when status is Failed
-- (can't really enforce this at DB level without triggers, but it's the contract)

-- create view for bank-wise PSR (payment success rate) - used frequently
CREATE OR REPLACE VIEW bank_psr AS
SELECT
    sender_bank as bank,
    total_count,
    success_count,
    ROUND(100.0 * success_count / total_count, 2) as psr_percentage
FROM (
    SELECT
        sender_bank,
        COUNT(*) as total_count,
        SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) as success_count
    FROM upi_transactions
    GROUP BY sender_bank
) subquery;

-- view for hourly failure rates - used for peak hour analysis
CREATE OR REPLACE VIEW hourly_failure_rates AS
SELECT
    EXTRACT(HOUR FROM timestamp)::INT as hour,
    sender_bank as bank,
    COUNT(*) as total_txns,
    SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) as failed_txns,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) as failure_rate
FROM upi_transactions
GROUP BY hour, sender_bank
ORDER BY hour, bank;
