import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import uuid

# setting seed for reproducibility
# seed 42 because why not, everyone uses it lol
np.random.seed(42)

# parameters
num_transactions = 550_000
output_file = 'data/raw/upi_transactions.csv'

# bank list - all 15 major Indian banks
banks = [
    'SBI', 'HDFC', 'ICICI', 'Axis', 'Kotak',
    'PNB', 'BoB', 'Canara', 'Union', 'IDBI',
    'Yes Bank', 'IndusInd', 'RBL', 'Federal', 'IDFC'
]

# payment modes
payment_modes = ['UPI ID', 'QR Code', 'Phone Number', 'Intent']

# merchant categories
merchant_cats = [
    'Food', 'Retail', 'Travel', 'Recharge',
    'Utility', 'P2P', 'Entertainment', 'Healthcare'
]

# indian states (weighted by population, normalized)
_states_raw = {
    'Maharashtra': 0.10, 'Uttar Pradesh': 0.12, 'Karnataka': 0.08,
    'Tamil Nadu': 0.07, 'Gujarat': 0.08, 'West Bengal': 0.08,
    'Rajasthan': 0.06, 'Bihar': 0.07, 'Madhya Pradesh': 0.06,
    'Andhra Pradesh': 0.05, 'Telangana': 0.05, 'Punjab': 0.03,
    'Haryana': 0.04, 'Jharkhand': 0.02, 'Kerala': 0.03,
    'Assam': 0.02, 'Chhattisgarh': 0.02, 'Goa': 0.01,
    'Odisha': 0.01, 'Himachal Pradesh': 0.01, 'Uttarakhand': 0.01,
    'Tripura': 0.005, 'Meghalaya': 0.005
}
_total = sum(_states_raw.values())
states = {k: v/_total for k, v in _states_raw.items()}

print("> starting UPI transaction data generation...")
print(f"target: {num_transactions:,} transactions")

# generate transaction data
data = {
    'transaction_id': [str(uuid.uuid4()) for _ in range(num_transactions)],
    'timestamp': None,
    'sender_bank': np.random.choice(banks, num_transactions),
    'receiver_bank': np.random.choice(banks, num_transactions),
    'amount': None,
    'payment_mode': np.random.choice(payment_modes, num_transactions, p=[0.4, 0.35, 0.15, 0.1]),
    'merchant_category': np.random.choice(merchant_cats, num_transactions),
    'user_id': np.random.randint(1, 100_001, num_transactions),
    'device_type': np.random.choice(['Android', 'iOS', 'Web'], num_transactions, p=[0.55, 0.35, 0.10]),
    'state': np.random.choice(
        list(states.keys()),
        num_transactions,
        p=list(states.values())
    ),
}

# generate timestamps with realistic peak hours
# peak hours: 9-11 AM, 1-3 PM, 7-10 PM
# this took me forever to get right lol
start_date = datetime(2024, 9, 1)
end_date = datetime(2025, 3, 1)
date_range = (end_date - start_date).days

# distribute transactions across 6 months
dates = np.random.randint(0, date_range, num_transactions)
base_timestamps = [start_date + timedelta(days=int(d)) for d in dates]

# now add hours with peak hour bias
hours = []
for _ in range(num_transactions):
    rand_val = np.random.random()
    # peak hours get 60% of traffic, off-peak get 40%
    if rand_val < 0.60:  # peak hours
        peak_hour = np.random.choice([
            np.random.randint(9, 12),      # 9-11 AM
            np.random.randint(13, 16),     # 1-3 PM
            np.random.randint(19, 23)      # 7-10 PM
        ])
        hours.append(peak_hour)
    else:  # off-peak
        hours.append(np.random.randint(0, 24))

# combine date and hour
timestamps = [
    ts.replace(hour=h, minute=np.random.randint(0, 60), second=np.random.randint(0, 60))
    for ts, h in zip(base_timestamps, hours)
]
data['timestamp'] = pd.to_datetime(timestamps)

# generate amounts using log-normal distribution
# normal distribution gave weird outliers, log-normal is way better
# most transactions are small (₹1000-5000), few are large (₹100K+)
mu, sigma = 9.2, 1.2
amounts = np.random.lognormal(mu, sigma, num_transactions)
# cap at 1 crore (realistic for UPI)
amounts = np.minimum(amounts, 1_00_00_000)
data['amount'] = amounts.astype(int)

# transaction status - 85% success overall, BUT...
# HDFC, PNB, Yes Bank should have ~70-75% success (intentional finding for analysis)
status = []
sender_banks_list = data['sender_bank']

for bank in sender_banks_list:
    if bank in ['HDFC', 'PNB', 'Yes Bank']:
        # these banks have higher failure rates - infrastructure issues maybe?
        status.append(np.random.choice(['Success', 'Failed'], p=[0.73, 0.27]))
    else:
        # rest get 85% success
        status.append(np.random.choice(['Success', 'Failed'], p=[0.85, 0.15]))

data['transaction_status'] = status

# failure reasons and decline types
failure_reasons = [
    'Insufficient Funds',
    'Bank Server Timeout',
    'Invalid VPA',
    'Risk Threshold Exceeded',
    'Network Error',
    'Duplicate Request',
    'Beneficiary Account Blocked',
    'Daily Limit Exceeded'
]

# map to technical vs business
technical_reasons = {
    'Bank Server Timeout': 'Technical',
    'Network Error': 'Technical',
    'Duplicate Request': 'Technical'
}

business_reasons = {
    'Insufficient Funds': 'Business',
    'Risk Threshold Exceeded': 'Business',
    'Daily Limit Exceeded': 'Business',
    'Invalid VPA': 'Business',
    'Beneficiary Account Blocked': 'Business'
}

all_decline_map = {**technical_reasons, **business_reasons}

failure_reason_list = []
decline_type_list = []

for txn_status in data['transaction_status']:
    if txn_status == 'Success':
        failure_reason_list.append(None)
        decline_type_list.append(None)
    else:
        # harder to weight technical vs business realistically
        # let's say 35% technical, 65% business across the board
        if np.random.random() < 0.35:
            reason = np.random.choice(list(technical_reasons.keys()))
        else:
            reason = np.random.choice(list(business_reasons.keys()))

        failure_reason_list.append(reason)
        decline_type_list.append(all_decline_map[reason])

data['failure_reason'] = failure_reason_list
data['decline_type'] = decline_type_list

# latency - failed txns should have higher latency on average
# thinking: failed transactions often timeout, so they hang longer
latencies = []
for i, status in enumerate(data['transaction_status']):
    if status == 'Success':
        # success: gaussian around 300ms, range 50-1000ms
        latency = np.abs(np.random.normal(300, 150))
        latency = np.clip(latency, 50, 1000)
    else:
        # failed: gaussian around 800ms, range 200-3000ms (timeouts are slow)
        latency = np.abs(np.random.normal(800, 400))
        latency = np.clip(latency, 200, 3000)

    latencies.append(int(latency))

data['latency_ms'] = latencies

# create dataframe
df = pd.DataFrame(data)

print(f"\n[OK] dataframe shape: {df.shape}")
print(f"[OK] timestamp range: {df['timestamp'].min()} to {df['timestamp'].max()}")
print(f"[OK] overall success rate: {(df['transaction_status'] == 'Success').sum() / len(df) * 100:.2f}%")
print(f"[OK] failure rate by bank:")
for bank in banks:
    bank_data = df[df['sender_bank'] == bank]
    if len(bank_data) > 0:
        success_rate = (bank_data['transaction_status'] == 'Success').sum() / len(bank_data) * 100
        print(f"   {bank}: {success_rate:.2f}%")

# save to CSV
import os
os.makedirs('data/raw', exist_ok=True)
df.to_csv(output_file, index=False)
print(f"\n[SAVED] saved to {output_file}")
print(f"[INFO] file size: {os.path.getsize(output_file) / (1024**2):.2f} MB")
