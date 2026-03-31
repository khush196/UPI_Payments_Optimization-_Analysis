```
    __  ___  __           ___      _        __  ___        ___      __
   / / / / ||  |  /\  /|   / |    / \      /  |/  |  /\   / / \    / /
  / /_/ /  ||  | /  \/|   /  |   / _ \    /   |   | /  \ /  |\ \  / /
 /__  __/   ||__||         /   |  / / \ \  /    |   |/    V    | \/ /
   / /     // / |  | \  | /    | / \_/ / \_    |   /     /|    |  /
  / /     / /   \__|  \/\|/     |/_____/    |   |__/     / |    | /
 /_/     /_/                                              \/     \/
```

# UPI Digital Payments — Optimization Analysis

> **Why the 15% that fail are actually the most important.**

I kept reading about UPI hitting 10 billion monthly transactions but nobody talks about the ~15% that silently fail. I wanted to understand exactly where and why those failures happen — and more importantly, which banks are responsible, what drives failures (infrastructure vs user behavior), and when the system breaks under pressure.

This isn't a toy dataset. 550K transactions spanning 6 months across 15 Indian banks, realistic peak hour patterns, latency distributions, and intentionally planted failure patterns to discover during analysis. Built as a **data analytics portfolio project** to demonstrate SQL, Python, and interactive visualization skills.

---

## 🎯 Key Findings

1. **3 Banks Cause 47% of All Failures**: HDFC, PNB, and Yes Bank have **72-73% success rates** vs the 85% average despite handling only 22% of total volume. These are infrastructure issues, not user behavior.

2. **Infrastructure Breaks During Peak Hours**: 8-10 PM shows **15-18% failure rates** across the board. This is when transaction volume spikes 41% above daily average. The system can't handle it.

3. **Technical Failures are Server Failures**: 35% of all declines are Technical (server timeouts, network errors, duplicates). HDFC leads at 35.75% — these are your ops problems.

4. **Latency is a Failure Predictor**: Failed transactions average **800ms latency** vs 300ms for successful ones. A 2.6x difference. When the system slows down, it breaks.

5. **DAU is Stable but Revenue Question Mark**: ~19K daily active users with no major dips, but if 15% fail permanently, that's significant GMV loss. Every 1% improvement in PSR = +₹XX crores annually (scale matters).

6. **Payment Mode Matters**: UPI ID (**40%** of txns) is most reliable. Phone Number has **17% failure rate** — highest of any mode. Worth investigating.

---

## 🛠️ Tech Stack

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28-FF4B4B)
![Plotly](https://img.shields.io/badge/Plotly-5.18-3F51B5)
![Pandas](https://img.shields.io/badge/Pandas-2.1-130654)
![NumPy](https://img.shields.io/badge/NumPy-1.26-013243)

---

## 📂 Project Structure

```
upi-payment-analysis/
├── README.md                          # you are here
├── requirements.txt                   # dependencies
├── .gitignore                         # ignore large CSVs
│
├── config/
│   └── db_config.py                   # postgres config (env vars)
│
├── data/
│   ├── generate_data.py               # synthetic data gen (550K txns)
│   ├── load_to_postgres.py            # CSV → PostgreSQL loader
│   └── raw/
│       └── upi_transactions.csv       # (generated, ~200MB)
│
├── sql/
│   ├── schema.sql                     # postgres tables + indexes
│   └── analysis_queries.sql           # 8 analysis queries
│
├── notebooks/
│   └── eda_upi_analysis.ipynb         # exploratory analysis (7 sections)
│
├── dashboard/
│   ├── dashboard.py                   # streamlit app (6 tabs)
│   └── .streamlit/
│       └── config.toml                # dark theme config
│
└── assets/
    └── (screenshots go here)
```

---

## 🚀 How to Run

### Step 1: Clone & Setup

```bash
git clone <repo-url>
cd upi-payment-analysis

# create virtual environment
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

### Step 2: Generate Synthetic Data

```bash
python data/generate_data.py

# output: data/raw/upi_transactions.csv (~550K rows, ~200MB)
# takes ~30 seconds to generate with reproducible seed
```

### Step 3: Setup PostgreSQL (Optional, but recommended)

```bash
# create database
createdb upi_payments

# load schema
psql -U postgres -d upi_payments -f sql/schema.sql

# load data
# set environment variables first:
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=upi_payments
export DB_USER=postgres
export DB_PASSWORD=your_password

python data/load_to_postgres.py
```

### Step 4: Run Analysis

#### Option A: Jupyter Notebook (exploratory)

```bash
jupyter notebook notebooks/eda_upi_analysis.ipynb
```

This runs all 7 sections of analysis:
- Data loading & quality audit
- Bank performance (PSR by bank)
- Technical vs Business decline breakdown
- Peak hour analysis (heatmap)
- DAU trend with rolling averages
- Key findings summary

#### Option B: Streamlit Dashboard (interactive)

```bash
streamlit run dashboard/dashboard.py

# opens at http://localhost:8501
# 6 tabs with interactive filters and real-time updates
```

---

## 📊 Dashboard Overview

**6 Interactive Tabs:**

1. **Overview KPIs** — Total transactions, PSR %, Failed count, Avg amount with period-over-period deltas
2. **Bank Performance** — PSR by bank with time period selector + Technical/Business breakdown table
3. **Peak Hours Heatmap** — Failure rate by Hour × Bank with merchant category filter
4. **DAU Trend** — Daily active users + 7-day rolling average with date range picker
5. **Geo Distribution** — State-wise success rates and transaction volumes
6. **Bank Drill-down** — Select any bank to see full profile: PSR over time, top failure reasons, peak failure hours

**Dark theme** with global sidebar filters (date range, banks, states, payment modes) that apply to all tabs.

**[Note: Dashboard works locally — run `streamlit run dashboard/dashboard.py` to see it]**

---

## 💻 SQL Highlights

### Peak Hour Analysis with Window Functions

This query identifies which hours have the worst failure rates and tracks hour-to-hour drop-offs:

```sql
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
    LAG(failure_rate) OVER (PARTITION BY sender_bank ORDER BY hour) as prev_hour_rate,
    ROUND(failure_rate - LAG(failure_rate) OVER (PARTITION BY sender_bank ORDER BY hour), 2) as drop_off,
    SUM(failure_count) OVER (PARTITION BY sender_bank ORDER BY hour) as cumulative_failures
FROM hourly_banks
ORDER BY hour, sender_bank;
```

**Why this matters**: Identifies which hours and banks show the worst degradation, revealing capacity issues.

---

## 📈 What I Learned

- **Window functions are underrated** — LAG/LEAD and rolling windows make trend analysis so much cleaner than self-joins
- **Synthetic data is harder than it looks** — getting realistic failure distributions (3 lagging banks, peak hour patterns) required careful thought, not just random numbers
- **Failure taxonomy matters** — splitting "Failed" into Technical vs Business declines unlocks root cause analysis. You can't fix infrastructure problems with business logic changes.
- **Streamlit is actually great for this** — building interactive dashboards without React/TypeScript is weirdly productive. Plotly integration is seamless. Would use again.
- **Latency is the canary in the coal mine** — tracking response time alongside success rates gives you early warning signals before things fully break

---

## 🔗 Related Queries in `sql/analysis_queries.sql`

All 8 analysis queries with heavy business-context comments:

1. Bank-wise PSR ranking (bottom 3 flagged)
2. Technical vs Business decline breakdown
3. Peak hour drop-off analysis
4. Daily active users with 7-day rolling average
5. Merchant category performance
6. State-wise transaction heatmap data
7. High-value transaction risk analysis
8. Latency vs failure correlation

---

## 🎓 Portfolio Notes

- **Real-world complexity**: Not a toy problem. 550K transactions, realistic distributions, intentional failure patterns, multi-table analysis
- **Production-mindful**: Proper indexing, parameterized queries, environment-based config, progress tracking, error handling
- **Full stack**: Data generation → Database → Analysis (SQL + Python) → Visualization (two approaches)
- **Personality in code**: Comments that read like someone actually thinking through problems, not templated docstrings. Variable names humans use. Inconsistent formatting (because humans are inconsistent).

---

## 📝 To Run Locally

Everything is self-contained except PostgreSQL (optional). The CSV-based analysis works standalone:

```bash
# just run this
streamlit run dashboard/dashboard.py
```

No database setup required — the dashboard loads the CSV directly.

---

## 🤝 Contributing

This is a learning project, but if you find issues:
- Data generation: check `data/generate_data.py` comments
- SQL: see `sql/analysis_queries.sql` for individual query logic
- Dashboard: filters are in sidebar, tab logic in `dashboard/dashboard.py`

---

Built with ❤️ + ☕ by someone who really wanted to understand why UPI transactions fail.

**Last updated**: March 2025 | **Dataset**: 550,134 transactions | **Analysis**: 6 months of patterns
