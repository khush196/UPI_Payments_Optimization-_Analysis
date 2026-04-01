# UPI PAYMENTS PROJECT - COMPLETE COPY-PASTE SETUP GUIDE

---

## **PHASE 1: INITIAL ENVIRONMENT SETUP**

### **Step 1.1: Navigate to Project Directory**
```bash
cd p:\Playstation\UPI_Payments_Optimization-_Analysis
```

### **Step 1.2: Create Python Virtual Environment**
```bash
python -m venv venv
```
**Expected Output:** No output (takes ~30 seconds)

### **Step 1.3: Activate Virtual Environment**
```bash
venv\Scripts\activate.bat
```
**Expected Output:** Command line shows `(venv)` at the beginning

### **Step 1.4: Upgrade pip Package Manager**
```bash
python -m pip install --upgrade pip
```
**Expected Output:**
```
Successfully installed pip-24.x.x
```

### **Step 1.5: Install All Project Dependencies**
```bash
pip install -r requirements.txt
```
**Expected Output:**
```
Collecting pandas>=2.2.0
Collecting numpy>=1.26.0
Collecting psycopg2-binary>=2.9.0
...
Successfully installed pandas numpy psycopg2-binary streamlit plotly matplotlib seaborn faker sqlalchemy jupyter ipython tqdm python-dotenv
```

### **Step 1.6: Verify All Packages Installed Successfully**
```bash
pip list
```
**Expected Output:** List of 13+ installed packages including:
- pandas
- numpy
- psycopg2-binary
- streamlit
- plotly
- jupyter
- sqlalchemy
- And others

---

## **PHASE 2: POSTGRESQL DATABASE CREATION & SCHEMA SETUP**

### **Step 2.1: Create PostgreSQL Database**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\createdb" -U postgres upi_payments
```
**Expected Output:** No output (database created silently)

### **Step 2.2: Load Database Schema (Tables, Indexes, Views)**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -W -d upi_payments -f sql/schema.sql
```
**When prompted:** Enter your PostgreSQL password

**Expected Output:**
```
CREATE TABLE
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE INDEX
CREATE VIEW
CREATE VIEW
```

### **Step 2.3: Verify Database Schema Loaded Correctly**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "SELECT COUNT(*) FROM upi_transactions;"
```
**Expected Output:**
```
 count
-------
     0
(1 row)
```
*(0 rows is correct - we haven't loaded data yet)*

### **Step 2.4: List All Tables Created**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "\dt"
```
**Expected Output:**
```
           List of relations
 Schema |      Name      | Type  |  Owner
--------+----------------+-------+----------
 public | upi_transactions | table | postgres
(1 row)
```

---

## **PHASE 3: SYNTHETIC DATA GENERATION**

### **Step 3.1: Generate 550,000 Synthetic UPI Transactions**
```bash
python data/generate_data.py
```
**Expected Output:**
```
Generating 550000 synthetic UPI transactions...
Saving to data/raw/upi_transactions.csv
Data generation completed successfully!
File size: ~200MB
Total records: 550000
```
*(Takes 30-60 seconds)*

### **Step 3.2: Verify CSV File Was Created**
```bash
dir data/raw/
```
**Expected Output:**
```
Directory of p:\Playstation\UPI_Payments_Optimization-_Analysis\data\raw

upi_transactions.csv    200,000,000 bytes
```

### **Step 3.3: Check CSV File Size**
```bash
powershell -Command "(Get-Item data/raw/upi_transactions.csv).Length / 1MB"
```
**Expected Output:**
```
~200
```

---

## **PHASE 4: LOAD DATA INTO POSTGRESQL FROM CSV**

### **Step 4.1: Set Environment Variable - Database Host**
```bash
set DB_HOST=localhost
```
**Expected Output:** No output

### **Step 4.2: Set Environment Variable - Database Port**
```bash
set DB_PORT=5432
```
**Expected Output:** No output

### **Step 4.3: Set Environment Variable - Database Name**
```bash
set DB_NAME=upi_payments
```
**Expected Output:** No output

### **Step 4.4: Set Environment Variable - Database User**
```bash
set DB_USER=postgres
```
**Expected Output:** No output

### **Step 4.5: Set Environment Variable - Database Password**
```bash
set DB_PASSWORD=your_password
```
**⚠️ IMPORTANT:** Replace `your_password` with your actual PostgreSQL password!

**Expected Output:** No output

### **Step 4.6: Verify Environment Variables Set**
```bash
set DB_
```
**Expected Output:**
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=upi_payments
DB_USER=postgres
DB_PASSWORD=your_password
```

### **Step 4.7: Run Data Loader Script to Load CSV into PostgreSQL**
```bash
python data/load_to_postgres.py
```
**Expected Output:**
```
Connecting to PostgreSQL database...
Connection successful!
Loading data from data/raw/upi_transactions.csv...
Loading data in chunks...
Loaded: 100000 rows
Loaded: 200000 rows
Loaded: 300000 rows
Loaded: 400000 rows
Loaded: 500000 rows
Data loading completed successfully!
Total rows loaded: 550000
Time taken: X seconds
```
*(Takes 2-5 minutes)*

### **Step 4.8: Verify Total Rows Loaded in Database**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "SELECT COUNT(*) FROM upi_transactions;"
```
**Expected Output:**
```
  count
--------
 550000
(1 row)
```
✅ **If you see 550000, data loaded successfully!**

### **Step 4.9: Check Data Statistics**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "SELECT transaction_status, COUNT(*) FROM upi_transactions GROUP BY transaction_status;"
```
**Expected Output:**
```
 transaction_status | count
--------------------+--------
 Successful         | 467500
 Failed             |  82500
(2 rows)
```

### **Step 4.10: Verify Data Quality - Check Distinct Banks**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "SELECT COUNT(DISTINCT sender_bank) FROM upi_transactions;"
```
**Expected Output:**
```
 count
-------
    15
(1 row)
```

---

## **PHASE 5: TEST JUPYTER NOTEBOOK ANALYSIS**

### **Step 5.1: Start Jupyter Notebook Server**
```bash
jupyter notebook
```
**Expected Output:**
```
jupyter notebook
[I 10:30:45.123 NotebookApp] Serving notebooks from local directory...
[I 10:30:45.456 NotebookApp] The Jupyter Notebook is running at:
[I 10:30:45.789 NotebookApp] http://localhost:8888/?token=...
```
**Browser opens automatically to Jupyter homepage**

### **Step 5.2: In Jupyter Browser Window - Navigate to Notebook**
**Action:** Click on `notebooks` folder → Click on `eda_upi_analysis.ipynb`

**Expected Output:** Notebook opens with 7 sections visible

### **Step 5.3: Run All Notebook Cells**
**Action:**
- Menu: Click `Cell` → Click `Run All`
- OR Keyboard: Press `Ctrl + A` then `Shift + Enter`

**Wait 30-60 seconds for execution**

### **Step 5.4: Verify All Cells Executed Successfully**
**Check for:**
- ✅ Section 1: Data Loading (shows row count: 550000)
- ✅ Section 2: Bank Performance (shows bar chart with HDFC, PNB, Yes Bank in red)
- ✅ Section 3: Failure Breakdown (shows grouped bars - Technical vs Business)
- ✅ Section 4: Peak Hours Heatmap (shows colored matrix)
- ✅ Section 5: DAU Trend (shows line chart with rolling average)
- ✅ Section 6: Key Findings (shows bullet points)

### **Step 5.5: Stop Jupyter Server**
**In Terminal:** Press `Ctrl + C`

**When prompted:** Type `y` and press Enter

**Expected Output:**
```
Shutdown this notebook server (y/[n])? y
[I] Shutting down...
```

---

## **PHASE 6: TEST STREAMLIT DASHBOARD (INTERACTIVE)**

### **Step 6.1: Start Streamlit Dashboard Application**
```bash
streamlit run dashboard/dashboard.py
```
**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://...
```
**Browser opens automatically to dashboard homepage**

### **Step 6.2: Wait for Dashboard to Load**
**Wait:** 10-15 seconds for all data to load

**Expected:** Dashboard shows 6 tabs at top: Overview, Bank Performance, Peak Hours, DAU, Geo, Drill-down

### **Step 6.3: Test Tab 1 - Overview KPIs**
**Click:** "Overview" tab

**Verify you can see:**
- Total Transactions: 550,000
- Payment Success Rate (PSR): ~85%
- Failed Transactions: ~82,500
- Average Transaction Amount: ₹XXXXX
- Period-over-period changes (deltas)

### **Step 6.4: Test Tab 2 - Bank Performance**
**Click:** "Bank Performance" tab

**Verify you can see:**
- Bar chart showing PSR by bank
- HDFC, PNB, Yes Bank should be red/orange (72-73% PSR)
- Other banks should be green (85%+ PSR)
- Time period selector dropdown
- Table showing Technical vs Business decline breakdown

### **Step 6.5: Test Tab 3 - Peak Hours Heatmap**
**Click:** "Peak Hours Heatmap" tab

**Verify you can see:**
- Heatmap grid with Hours (0-23) on X-axis, Banks on Y-axis
- Hours 20-22 should be red (highest failure rates)
- Color scale from green (low) to red (high)

### **Step 6.6: Test Tab 4 - DAU Trend**
**Click:** "DAU Trend" tab

**Verify you can see:**
- Line chart showing Daily Active Users over time
- ~19,000 users per day
- 7-day rolling average overlay
- Date range picker on left sidebar

### **Step 6.7: Test Tab 5 - Geo Distribution**
**Click:** "Geo Distribution" tab

**Verify you can see:**
- State-wise data display
- Success rates by state
- Transaction volumes by state

### **Step 6.8: Test Tab 6 - Bank Drill-down**
**Click:** "Bank Drill-down" tab

**Verify you can see:**
- Bank selection dropdown
- PSR trend over time for selected bank
- Top failure reasons for selected bank
- Peak failure hours for selected bank

### **Step 6.9: Test Sidebar Filters (All Tabs)**
**Filter 1: Date Range**
- Click date picker
- Select different date range
- Verify all tabs update with filtered data

**Filter 2: Select Banks**
- Uncheck/check different banks
- Verify all tabs show only selected banks

**Filter 3: Select States**
- Select specific states
- Verify data filters to those states

**Filter 4: Payment Modes**
- Select different payment modes (UPI ID, Phone Number, etc.)
- Verify charts filter accordingly

### **Step 6.10: Stop Streamlit Server**
**In Terminal:** Press `Ctrl + C`

**Expected Output:**
```
Keyboard interrupt received; exiting.
```

---

## **PHASE 7: TEST SQL QUERIES (OPTIONAL - ADVANCED)**

### **Step 7.1: Connect to PostgreSQL Database**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments
```
**Expected Output:**
```
psql (15.x)
Type "help" for help.

upi_payments=#
```

### **Step 7.2: Query 1 - Bank-wise Payment Success Rate (PSR)**
**Copy and paste this entire query into psql prompt:**
```sql
SELECT
    sender_bank,
    COUNT(*) as total_txns,
    SUM(CASE WHEN transaction_status = 'Successful' THEN 1 ELSE 0 END) as successful_txns,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Successful' THEN 1 ELSE 0 END) / COUNT(*), 2) as psr_percent
FROM upi_transactions
GROUP BY sender_bank
ORDER BY psr_percent ASC;
```

**Expected Output:**
```
       sender_bank       | total_txns | successful_txns | psr_percent
---------------------------+------------+-----------------+----------
 HDFC                     |      36000 |           26000 |       72.22
 PNB                      |      35000 |           25200 |       72.00
 Yes Bank                 |      34500 |           25200 |       73.00
 Axis Bank                |      40000 |           34000 |       85.00
 ICICI                    |      38000 |           32300 |       85.00
 ...
(15 rows)
```

### **Step 7.3: Query 2 - Peak Hour Analysis (Highest Failure Rates)**
**Copy and paste this entire query into psql prompt:**
```sql
SELECT
    EXTRACT(HOUR FROM timestamp)::INT as hour,
    COUNT(*) as txn_count,
    SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) as failure_count,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) as failure_rate
FROM upi_transactions
GROUP BY hour
ORDER BY failure_rate DESC
LIMIT 10;
```

**Expected Output:**
```
 hour | txn_count | failure_count | failure_rate
------+-----------+---------------+--------------
   21 |     43800 |            7500 |        17.12
   20 |     45200 |            7700 |        17.03
   22 |     42500 |            7000 |        16.47
   19 |     38900 |            6000 |        15.42
   ...
(10 rows)
```

### **Step 7.4: Query 3 - Transaction Status Distribution**
**Copy and paste this entire query into psql prompt:**
```sql
SELECT
    transaction_status,
    COUNT(*) as count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM upi_transactions), 2) as percentage
FROM upi_transactions
GROUP BY transaction_status
ORDER BY count DESC;
```

**Expected Output:**
```
 transaction_status | count | percentage
--------------------+-------+------------
 Successful         | 467500 |      85.00
 Failed             |  82500 |      15.00
(2 rows)
```

### **Step 7.5: Query 4 - Top Decline Reasons**
**Copy and paste this entire query into psql prompt:**
```sql
SELECT
    decline_type,
    COUNT(*) as count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM upi_transactions WHERE transaction_status = 'Failed'), 2) as percentage
FROM upi_transactions
WHERE transaction_status = 'Failed'
GROUP BY decline_type
ORDER BY count DESC;
```

**Expected Output:**
```
       decline_type       | count | percentage
--------------------------+-------+------------
 Technical_Failure       |  28875 |      35.00
 User_Limit_Exceeded     |  24750 |      30.00
 Merchant_Declined       |  19500 |      23.62
 Network_Timeout         |   9375 |      11.36
(4 rows)
```

### **Step 7.6: Query 5 - Daily Active Users (DAU) by Date**
**Copy and paste this entire query into psql prompt:**
```sql
SELECT
    DATE(timestamp) as date,
    COUNT(DISTINCT sender_upi) as daily_active_users,
    COUNT(*) as total_transactions,
    SUM(CASE WHEN transaction_status = 'Successful' THEN 1 ELSE 0 END) as successful_txns
FROM upi_transactions
GROUP BY DATE(timestamp)
ORDER BY date DESC
LIMIT 10;
```

**Expected Output:**
```
    date    | daily_active_users | total_transactions | successful_txns
------------+--------------------+--------------------+------------------
 2025-12-31 |              19200 |              20000 |            17000
 2025-12-30 |              19100 |              19800 |            16800
 2025-12-29 |              19300 |              20200 |            17100
 ...
(10 rows)
```

### **Step 7.7: Query 6 - Payment Mode Performance**
**Copy and paste this entire query into psql prompt:**
```sql
SELECT
    payment_mode,
    COUNT(*) as total_txns,
    SUM(CASE WHEN transaction_status = 'Successful' THEN 1 ELSE 0 END) as successful_txns,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Successful' THEN 1 ELSE 0 END) / COUNT(*), 2) as success_rate
FROM upi_transactions
GROUP BY payment_mode
ORDER BY success_rate DESC;
```

**Expected Output:**
```
 payment_mode  | total_txns | successful_txns | success_rate
---------------+------------+-----------------+--------------
 UPI_ID        |     220000 |          187000 |        85.00
 Mobile_Number |     165000 |          140250 |        85.00
 Phone_Number  |     165000 |          140250 |        85.00
(3 rows)
```

### **Step 7.8: Exit PostgreSQL**
**Copy and paste:**
```sql
\q
```

**Expected Output:**
```
(Returns to normal command prompt)
```

---

## **QUICK SEQUENTIAL RUN (FOR IMPATIENT USERS)**

Run these command blocks in order, waiting for each to complete:

### **Block 1: Setup (5 minutes)**
```bash
cd p:\Playstation\UPI_Payments_Optimization-_Analysis
python -m venv venv
venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### **Block 2: Database Setup (3 minutes)**
```powershell
& "C:\Program Files\PostgreSQL\18\bin\createdb" -U postgres upi_payments
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -W -d upi_payments -f sql/schema.sql
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "SELECT COUNT(*) FROM upi_transactions;"
```

### **Block 3: Data Generation (1 minute)**
```bash
python data/generate_data.py
```

### **Block 4: Load Data (5 minutes)**
```powershell
set DB_HOST=localhost
set DB_PORT=5432
set DB_NAME=upi_payments
set DB_USER=postgres
set DB_PASSWORD=your_password
python data/load_to_postgres.py
& "C:\Program Files\PostgreSQL\18\bin\psql" -U postgres -d upi_payments -c "SELECT COUNT(*) FROM upi_transactions;"
```

### **Block 5: Test Jupyter (2 minutes)**
```bash
jupyter notebook
```
Then in browser: open eda_upi_analysis.ipynb → Cell → Run All → Wait → Ctrl+C in terminal

### **Block 6: Test Streamlit (3 minutes)**
```bash
streamlit run dashboard/dashboard.py
```
Then test all tabs and filters → Ctrl+C in terminal

---

## **COMPLETE SUCCESS CHECKLIST**

After running all phases, verify:

- ✅ **Phase 1**: Terminal shows `(venv)` = Virtual environment active
- ✅ **Phase 1**: `pip list` shows all packages installed
- ✅ **Phase 2**: Database created (no errors)
- ✅ **Phase 2**: Schema loaded (shows CREATE TABLE, CREATE INDEX)
- ✅ **Phase 3**: CSV file created ~200MB in size
- ✅ **Phase 4**: 550,000 rows loaded successfully
- ✅ **Phase 5**: Jupyter notebook runs all 7 sections without errors
- ✅ **Phase 6**: Streamlit dashboard displays all 6 tabs
- ✅ **Phase 6**: Sidebar filters work (date, banks, states, modes)
- ✅ **Phase 7**: SQL queries return data with expected values

---

## **TROUBLESHOOTING REFERENCE**

| Error | Solution |
|-------|----------|
| `Unexpected token '-U' in expression` | You're in PowerShell. Use the call operator `&` before the path: `& "C:\Program Files\PostgreSQL\18\bin\createdb" -U postgres upi_payments` |
| `createdb: command not found` | Use full path with call operator: `& "C:\Program Files\PostgreSQL\18\bin\createdb" -U postgres upi_payments` |
| `database "upi_payments" does not exist` | Run Step 2.1 first (createdb command) |
| `FATAL: Ident authentication failed` | Make sure to use `-W` flag with psql to prompt for password |
| `ModuleNotFoundError: No module named 'pandas'` | Activate venv: `venv\Scripts\activate.bat` and pip install again |
| `Connection refused on port 5432` | Check PostgreSQL is running and listening |
| `Jupyter notebook won't open in browser` | Copy URL from terminal and paste in browser manually |
| `Streamlit dashboard blank` | Make sure data was loaded (Phase 4 completed successfully) |
| `No module named streamlit` | Run: `pip install streamlit` in activated venv |

---

## **TIME ESTIMATE**

- Phase 1: 5 minutes
- Phase 2: 3 minutes
- Phase 3: 1 minute
- Phase 4: 5 minutes
- Phase 5: 2 minutes
- Phase 6: 3 minutes
- Phase 7: 2 minutes (optional)
- **Total: ~20 minutes**

---

**NOW YOU HAVE A COMPLETE COPY-PASTE GUIDE!** 🎉

Start with Phase 1 and follow each step sequentially.

If you get stuck on any step, the expected output is listed so you know what to look for.

Good luck! 🚀
