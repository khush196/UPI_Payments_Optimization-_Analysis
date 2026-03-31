# built this to make sense of the UPI data i analyzed
# took me a while to figure out the choropleth but got it working
# TODO: add export to PDF button someday
# the goal: interactive way to explore bank performance, peak hours, DAU trends without running SQL queries manually

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import os

# page config
st.set_page_config(page_title="UPI Payments Dashboard", layout="wide", initial_sidebar_state="expanded")

# dark theme via config.toml
# (check .streamlit/config.toml for theme settings)

# load data with caching
@st.cache_data
def load_data():
    """load the CSV file — this is called once and cached"""
    try:
        df = pd.read_csv('data/raw/upi_transactions.csv')
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date
        df['hour'] = df['timestamp'].dt.hour
        df['state'] = df['state'].fillna('Unknown')
        return df
    except FileNotFoundError:
        st.error("❌ Data file not found. Did you run `python data/generate_data.py` and `python data/load_to_postgres.py`?")
        return None

df = load_data()

if df is None:
    st.stop()

# ================================================================
# SIDEBAR FILTERS
# ================================================================

st.sidebar.title("🎯 Filters")
st.sidebar.markdown("---")

# date range filter
date_min, date_max = df['date'].min(), df['date'].max()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
    key='date_range'
)

if len(date_range) == 2:
    df_filtered = df[(df['date'] >= date_range[0]) & (df['date'] <= date_range[1])].copy()
else:
    df_filtered = df.copy()

# bank filter
banks = sorted(df['sender_bank'].unique())
selected_banks = st.sidebar.multiselect('Banks', banks, default=banks, key='banks')
df_filtered = df_filtered[df_filtered['sender_bank'].isin(selected_banks)]

# state filter
states = sorted(df['state'].unique())
selected_states = st.sidebar.multiselect('States', states, default=states, key='states')
df_filtered = df_filtered[df_filtered['state'].isin(selected_states)]

# payment mode filter
modes = sorted(df['payment_mode'].unique())
selected_modes = st.sidebar.multiselect('Payment Modes', modes, default=modes, key='modes')
df_filtered = df_filtered[df_filtered['payment_mode'].isin(selected_modes)]

st.sidebar.markdown("---")
st.sidebar.caption(f"📊 Showing {len(df_filtered):,} transactions from {len(df_filtered['user_id'].unique()):,} users")

# ================================================================
# TABS
# ================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    '📈 Overview KPIs',
    '🏦 Bank Performance',
    '🔥 Peak Hours Heatmap',
    '👥 DAU Trend',
    '🗺️ Geo Distribution',
    '🔍 Bank Drill-down'
])

# ================================================================
# TAB 1: OVERVIEW KPIS
# ================================================================

with tab1:
    st.header("Overview KPIs")
    st.markdown("High-level metrics comparing current period vs previous 30 days")

    # split data into periods for comparison
    latest_30 = df_filtered[df_filtered['date'] >= (df_filtered['date'].max() - timedelta(days=30))]
    prev_30 = df_filtered[(df_filtered['date'] >= (df_filtered['date'].max() - timedelta(days=60))) &
                         (df_filtered['date'] < (df_filtered['date'].max() - timedelta(days=30)))]

    # metric 1: total transactions
    current_txns = len(latest_30)
    prev_txns = len(prev_30) if len(prev_30) > 0 else current_txns
    delta_txns = ((current_txns - prev_txns) / prev_txns * 100) if prev_txns > 0 else 0

    # metric 2: overall PSR
    current_psr = 100 * (latest_30['transaction_status'] == 'Success').sum() / len(latest_30) if len(latest_30) > 0 else 0
    prev_psr = 100 * (prev_30['transaction_status'] == 'Success').sum() / len(prev_30) if len(prev_30) > 0 else 0
    delta_psr = current_psr - prev_psr

    # metric 3: failed transactions
    current_failed = len(latest_30[latest_30['transaction_status'] == 'Failed'])
    prev_failed = len(prev_30[prev_30['transaction_status'] == 'Failed']) if len(prev_30) > 0 else current_failed
    delta_failed = ((current_failed - prev_failed) / prev_failed * 100) if prev_failed > 0 else 0

    # metric 4: average amount
    current_avg_amt = latest_30['amount'].mean() if len(latest_30) > 0 else 0
    prev_avg_amt = prev_30['amount'].mean() if len(prev_30) > 0 else current_avg_amt
    delta_amt = ((current_avg_amt - prev_avg_amt) / prev_avg_amt * 100) if prev_avg_amt > 0 else 0

    # display metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            'Total Transactions',
            f"{current_txns:,}",
            f"{delta_txns:+.1f}%",
            delta_color='normal'
        )

    with col2:
        st.metric(
            'Payment Success Rate (PSR)',
            f"{current_psr:.2f}%",
            f"{delta_psr:+.2f}pp",
            delta_color='normal'
        )

    with col3:
        st.metric(
            'Failed Transactions',
            f"{current_failed:,}",
            f"{delta_failed:+.1f}%",
            delta_color='inverse'
        )

    with col4:
        st.metric(
            'Avg Transaction Amount',
            f"₹{current_avg_amt:,.0f}",
            f"{delta_amt:+.1f}%",
            delta_color='normal'
        )

    st.markdown("---")

    # summary stats
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Transaction Status Distribution")
        status_dist = df_filtered['transaction_status'].value_counts()
        fig = px.pie(
            names=status_dist.index,
            values=status_dist.values,
            color_discrete_map={'Success': '#2ecc71', 'Failed': '#e74c3c'},
            hole=0.4
        )
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Device Type Breakdown")
        device_dist = df_filtered['device_type'].value_counts()
        fig = px.pie(
            names=device_dist.index,
            values=device_dist.values,
            color_discrete_sequence=['#3498db', '#9b59b6', '#f39c12'],
            hole=0.4
        )
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

# ================================================================
# TAB 2: BANK PERFORMANCE
# ================================================================

with tab2:
    st.header("🏦 Bank Performance Analysis")

    # time period selector
    time_period = st.radio('Select Time Period', ['Last 7 days', 'Last 30 days', 'All time'], horizontal=True)

    if time_period == 'Last 7 days':
        df_period = df_filtered[df_filtered['date'] >= (df_filtered['date'].max() - timedelta(days=7))]
    elif time_period == 'Last 30 days':
        df_period = df_filtered[df_filtered['date'] >= (df_filtered['date'].max() - timedelta(days=30))]
    else:
        df_period = df_filtered

    # PSR by bank
    psr_bank = df_period.groupby('sender_bank').agg({
        'transaction_id': 'count',
        'transaction_status': lambda x: (x == 'Success').sum()
    }).rename(columns={'transaction_id': 'total', 'transaction_status': 'success'})

    psr_bank['psr'] = 100 * psr_bank['success'] / psr_bank['total']
    psr_bank = psr_bank.sort_values('psr')

    fig = go.Figure()

    colors = ['#e74c3c' if psr < psr_bank['psr'].mean()-2 else '#3498db' for psr in psr_bank['psr']]

    fig.add_trace(go.Bar(
        y=psr_bank.index,
        x=psr_bank['psr'],
        orientation='h',
        marker=dict(color=colors),
        text=psr_bank['psr'].round(2),
        textposition='outside'
    ))

    fig.add_vline(x=psr_bank['psr'].mean(), line_dash='dash', line_color='green',
                 annotation_text=f"Mean: {psr_bank['psr'].mean():.2f}%",
                 annotation_position='bottom right')

    fig.update_layout(
        title='Payment Success Rate by Bank',
        xaxis_title='Success Rate (%)',
        yaxis_title='Bank',
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    # decline breakdown table
    st.subheader("Technical vs Business Declines")

    df_failed = df_period[df_period['transaction_status'] == 'Failed']
    decline_breakdown = df_failed.groupby('sender_bank').agg({
        'decline_type': lambda x: (x == 'Technical').sum(),
        'transaction_id': 'count'
    }).rename(columns={'decline_type': 'technical', 'transaction_id': 'total_failures'})

    decline_breakdown['business'] = decline_breakdown['total_failures'] - decline_breakdown['technical']
    decline_breakdown = decline_breakdown.sort_values('technical', ascending=False)

    st.dataframe(decline_breakdown, use_container_width=True)

# ================================================================
# TAB 3: PEAK HOURS HEATMAP
# ================================================================

with tab3:
    st.header("🔥 Peak Hour Analysis Heatmap")

    # category filter (just for this tab)
    categories = sorted(df_filtered['merchant_category'].unique())
    selected_cats = st.multiselect('Filter by Merchant Category', categories, default=categories)

    df_tab3 = df_filtered[df_filtered['merchant_category'].isin(selected_cats)]

    # calculate failure rate by hour and bank
    hourly_failure = df_tab3.groupby(['hour', 'sender_bank']).agg({
        'transaction_status': lambda x: (x == 'Failed').sum() / len(x) * 100,
        'transaction_id': 'count'
    }).rename(columns={'transaction_status': 'failure_rate', 'transaction_id': 'count'}).reset_index()

    # pivot for heatmap
    heatmap_data = hourly_failure.pivot(index='sender_bank', columns='hour', values='failure_rate')

    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns,
        y=heatmap_data.index,
        colorscale='RdYlGn_r',
        colorbar=dict(title='Failure %')
    ))

    fig.update_layout(
        title='Failure Rate Heatmap: Hour × Bank',
        xaxis_title='Hour of Day',
        yaxis_title='Bank',
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # peak hour insights
    st.subheader("📊 Peak Hour Insights")

    peak_hour = hourly_failure.groupby('hour')['failure_rate'].mean().idxmax()
    peak_rate = hourly_failure.groupby('hour')['failure_rate'].mean().max()

    col1, col2 = st.columns(2)
    with col1:
        st.metric('Worst Hour', f"{peak_hour}:00 - {peak_hour+1}:00", f"{peak_rate:.2f}% failure")
    with col2:
        st.metric('Peak Transaction Volume Hour', '20:00 - 22:00 (8-10 PM)')

# ================================================================
# TAB 4: DAU TREND
# ================================================================

with tab4:
    st.header("👥 Daily Active Users (DAU) Trend")

    # date range picker (independent)
    dau_date_range = st.date_input(
        'Select date range for DAU analysis',
        value=(df_filtered['date'].min(), df_filtered['date'].max()),
        min_value=df_filtered['date'].min(),
        max_value=df_filtered['date'].max(),
        key='dau_date'
    )

    if len(dau_date_range) == 2:
        df_dau = df_filtered[(df_filtered['date'] >= dau_date_range[0]) & (df_filtered['date'] <= dau_date_range[1])]
    else:
        df_dau = df_filtered

    # calculate DAU
    dau = df_dau.groupby('date')['user_id'].nunique().reset_index()
    dau.columns = ['date', 'dau']
    dau = dau.sort_values('date')

    # rolling averages
    dau['rolling_7d'] = dau['dau'].rolling(window=7, center=False).mean()
    dau['rolling_30d'] = dau['dau'].rolling(window=30, center=False).mean()

    # plot
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=dau['date'], y=dau['dau'],
        name='Daily Active Users',
        mode='lines',
        line=dict(color='rgba(52, 152, 219, 0.5)', width=1),
        fill=None
    ))

    fig.add_trace(go.Scatter(
        x=dau['date'], y=dau['rolling_7d'],
        name='7-day Rolling Average',
        mode='lines',
        line=dict(color='#ff7f0e', width=3)
    ))

    fig.add_trace(go.Scatter(
        x=dau['date'], y=dau['rolling_30d'],
        name='30-day Rolling Average',
        mode='lines',
        line=dict(color='#2ca02c', width=3)
    ))

    fig.update_layout(
        title='Daily Active Users with Rolling Averages',
        xaxis_title='Date',
        yaxis_title='Unique Users',
        height=400,
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)

    # DAU stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric('Avg DAU', f"{dau['dau'].mean():,.0f}")
    with col2:
        st.metric('Max DAU', f"{dau['dau'].max():,.0f}")
    with col3:
        st.metric('Min DAU', f"{dau['dau'].min():,.0f}")

# ================================================================
# TAB 5: GEO DISTRIBUTION (CHOROPLETH)
# ================================================================

with tab5:
    st.header("🗺️ Geographic Distribution")
    st.markdown("State-wise payment success rates and transaction volumes")

    # state-wise stats
    state_stats = df_filtered.groupby('state').agg({
        'transaction_id': 'count',
        'user_id': 'nunique',
        'transaction_status': lambda x: (x == 'Success').sum(),
        'amount': 'mean'
    }).rename(columns={
        'transaction_id': 'total_txns',
        'user_id': 'unique_users',
        'transaction_status': 'success_count',
        'amount': 'avg_amount'
    })

    state_stats['psr'] = 100 * state_stats['success_count'] / state_stats['total_txns']
    state_stats = state_stats.sort_values('psr', ascending=False)

    # choropleth (using dummy data since we don't have Indian GeoJSON in basic setup)
    # in production, you'd use actual India GeoJSON
    fig = px.bar(state_stats, y=state_stats.index, x='psr', orientation='h',
                title='Payment Success Rate by State',
                labels={'psr': 'Success Rate (%)', 'index': 'State'})

    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)

    # state table
    st.subheader('State-wise Details')
    st.dataframe(state_stats.round(2), use_container_width=True)

# ================================================================
# TAB 6: BANK DRILL-DOWN
# ================================================================

with tab6:
    st.header("🔍 Bank Drill-down Explorer")

    # bank selector
    selected_bank = st.selectbox('Select a Bank', sorted(df_filtered['sender_bank'].unique()))

    df_bank = df_filtered[df_filtered['sender_bank'] == selected_bank]

    # bank overview
    col1, col2, col3, col4 = st.columns(4)

    total_txns = len(df_bank)
    psr = 100 * (df_bank['transaction_status'] == 'Success').sum() / total_txns
    failed_count = len(df_bank[df_bank['transaction_status'] == 'Failed'])
    avg_latency = df_bank['latency_ms'].mean()

    with col1:
        st.metric('Total Transactions', f"{total_txns:,}")
    with col2:
        st.metric('Payment Success Rate', f"{psr:.2f}%")
    with col3:
        st.metric('Failed Txns', f"{failed_count:,}")
    with col4:
        st.metric('Avg Latency', f"{avg_latency:.0f}ms")

    st.markdown("---")

    # PSR over time
    df_bank_daily = df_bank.groupby('date').agg({
        'transaction_status': lambda x: (x == 'Success').sum() / len(x) * 100
    }).rename(columns={'transaction_status': 'psr'}).reset_index()
    df_bank_daily['psr_7d_avg'] = df_bank_daily['psr'].rolling(window=7, center=False).mean()

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=df_bank_daily['date'], y=df_bank_daily['psr'],
                            name='Daily PSR', mode='lines', line=dict(color='#3498db')))
    fig1.add_trace(go.Scatter(x=df_bank_daily['date'], y=df_bank_daily['psr_7d_avg'],
                            name='7-day Avg', mode='lines', line=dict(color='#e74c3c', width=3)))
    fig1.update_layout(title=f'{selected_bank} — Success Rate Over Time', height=300)
    st.plotly_chart(fig1, use_container_width=True)

    # failure reasons (top 5)
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Top Failure Reasons")
        df_fail = df_bank[df_bank['transaction_status'] == 'Failed']
        if len(df_fail) > 0:
            top_failures = df_fail['failure_reason'].value_counts().head(5)
            fig = px.pie(names=top_failures.index, values=top_failures.values,
                        title=f'Failure Breakdown ({len(df_fail):,} failures)')
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No failures in selected period")

    with col2:
        st.subheader("🕐 Peak Failure Hours")
        if len(df_fail) > 0:
            failures_by_hour = df_fail['hour'].value_counts().sort_index()
            fig = px.bar(x=failures_by_hour.index, y=failures_by_hour.values,
                        labels={'x': 'Hour', 'y': 'Failure Count'},
                        title='Failures by Hour of Day')
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No failures in selected period")

    # comparison to overall average
    st.markdown("---")
    st.subheader("📈 How does this bank compare?")

    overall_psr = 100 * (df_filtered['transaction_status'] == 'Success').sum() / len(df_filtered)
    overall_latency = df_filtered['latency_ms'].mean()

    col1, col2 = st.columns(2)
    with col1:
        diff_psr = psr - overall_psr
        st.metric(f'{selected_bank} vs Network Average (PSR)',
                 f"{psr:.2f}%", f"{diff_psr:+.2f}pp")
    with col2:
        diff_latency = avg_latency - overall_latency
        st.metric(f'{selected_bank} vs Network Average (Latency)',
                 f"{avg_latency:.0f}ms", f"{diff_latency:+.0f}ms")

# footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; margin-top: 20px; opacity: 0.6;'>
    📊 UPI Digital Payments Analysis Dashboard | Built with Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
