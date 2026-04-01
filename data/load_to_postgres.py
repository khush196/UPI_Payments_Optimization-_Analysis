"""
Load UPI transaction CSV into PostgreSQL
Uses SQLAlchemy + chunked inserts for performance
tqdm for progress bar
"""

import pandas as pd
import sys
from sqlalchemy import create_engine, text
from tqdm import tqdm
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.db_config import DATABASE_URL

# load CSV
csv_file = 'data/raw/upi_transactions.csv'
print(f"[INFO] loading from: {csv_file}")

if not os.path.exists(csv_file):
    print(f"[ERROR] file not found: {csv_file}")
    print("   did you run: python data/generate_data.py ?")
    sys.exit(1)

df = pd.read_csv(csv_file)
print(f"[OK] loaded {len(df):,} rows from CSV")

# create engine
print(f"[INFO] connecting to database: {DATABASE_URL.split('@')[1]}")
engine = create_engine(DATABASE_URL)

# check connection
try:
    with engine.connect() as conn:
        print("[OK] database connection successful")
except Exception as e:
    print(f"[ERROR] database connection failed: {e}")
    print("   make sure PostgreSQL is running and credentials are correct")
    sys.exit(1)

# insert in chunks (10k at a time is nice balance)
chunksize = 10_000
table_name = 'upi_transactions'

print(f"\n[INFO] inserting {len(df):,} transactions into '{table_name}'...")
print(f"   chunk size: {chunksize:,} rows\n")

# drop dependent views before replacing table
try:
    with engine.connect() as conn:
        conn.execute(text("DROP VIEW IF EXISTS bank_psr CASCADE"))
        conn.execute(text("DROP VIEW IF EXISTS hourly_failure_rates CASCADE"))
        conn.commit()
except Exception as e:
    print(f"[WARNING] could not drop views: {e}")

# progress tracking
total_rows = 0
num_chunks = (len(df) + chunksize - 1) // chunksize

for i, chunk in tqdm(enumerate(pd.read_csv(csv_file, chunksize=chunksize), 1)):
    try:
        # append mode for first chunk, append for rest
        if_exists = 'replace' if i == 1 else 'append'
        chunk.to_sql(table_name, engine, if_exists=if_exists, index=False)
        total_rows += len(chunk)
        # could use a logger here but print is simpler
        # print(f'   chunk {i}/{num_chunks} — {total_rows:,} rows loaded so far')
    except Exception as e:
        print(f"[ERROR] error loading chunk {i}: {e}")
        sys.exit(1)

print(f"\n[OK] successfully loaded {total_rows:,} transactions")
print(f"[INFO] table: '{table_name}' in database")
print(f"\n[INFO] next step: run the SQL schema setup")
print(f"   psql -U postgres -d upi_payments -f sql/schema.sql")
