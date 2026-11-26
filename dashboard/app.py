import json
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Smart-Commerce Analytics Engine", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    with open("data/processed/kpis.json") as f:
        kpis = json.load(f)
    clean_df = pd.read_csv("data/processed/ecommerce_clean.csv")
    rfm = pd.read_csv("data/processed/rfm_segments.csv")
    cat = pd.read_csv("data/processed/category_performance.csv")
    state = pd.read_csv("data/processed/state_performance.csv")
    pay = pd.read_csv("data/processed/payment_performance.csv")
    monthly = pd.read_csv("data/processed/monthly_trends.csv")
    dq = pd.read_csv("docs/data_quality_report.csv")
    return kpis, clean_df, rfm, cat, state, pay, monthly, dq

kpis, clean_df, rfm, cat, state, pay, monthly, dq = load_data()

st.title("📊 Smart-Commerce Revenue, Retention & Data Quality Engine")
st.caption("End-to-End Business Intelligence Pipeline | Built with Python, Pandas, RFM Modeling & Streamlit")

# Sidebar Filters
st.sidebar.header("🔍 Interactive Filters")
regions = ["All"] + sorted(clean_df["DeliveryRegion"].dropna().unique().tolist())
selected_region = st.sidebar.selectbox("Delivery Region", regions)

statuses = ["All"] + sorted(clean_df["DeliveryStatus"].dropna().unique().tolist())
selected_status = st.sidebar.selectbox("Delivery Status", statuses)

filtered_df = clean_df.copy()
if selected_region != "All":
    filtered_df = filtered_df[filtered_df["DeliveryRegion"] == selected_region]
if selected_status != "All":
    filtered_df = filtered_df[filtered_df["DeliveryStatus"] == selected_status]

# Top KPI Row
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", f"₹{filtered_df['Revenue'].sum()/1e7:.2f} Cr")
c2.metric("Net Profit", f"₹{filtered_df['Profit'].sum()/1e7:.2f} Cr")
c3.metric("Total Orders", f"{len(filtered_df):,}")
c4.metric("Avg Order Value", f"₹{filtered_df['Revenue'].mean():,.0f}")
c5.metric("Avg Delivery Time", f"{filtered_df['Delivery_Days'].mean():.1f} Days")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Executive Overview",
    "👥 RFM Customer Retention",
    "🚨 Revenue Leakage & Logistics",
    "🧹 Data Quality Audit"
])

with tab1:
    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("Monthly Revenue & Profit Trajectory")
        fig_m = px.line(
            monthly, x="Order_Month", y=["Revenue", "Profit"],
            markers=True, template="plotly_dark"
        )
        st.plotly_chart(fig_m, use_container_width=True)
    with col2:
        st.subheader("Top 10 Sub-Categories by Revenue")
        fig_c = px.bar(
            cat.head(10), x="Total_Revenue", y="Product_subCategory",
            orientation="h", color="Total_Profit", template="plotly_dark"
        )
        fig_c.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_c, use_container_width=True)

with tab2:
    st.subheader("RFM Customer Segmentation (Recency, Frequency, Monetary)")
    c1, c2 = st.columns(2)
    with c1:
        fig_rfm_rev = px.pie(
            rfm, names="Segment", values="Total_Revenue",
            title="Revenue Contribution by Customer Segment", hole=0.45, template="plotly_dark"
        )
        st.plotly_chart(fig_rfm_rev, use_container_width=True)
    with c2:
        fig_rfm_cnt = px.bar(
            rfm, x="Segment", y="Customers", color="Avg_Frequency",
            title="Customer Count & Order Frequency by Segment", template="plotly_dark"
        )
        st.plotly_chart(fig_rfm_cnt, use_container_width=True)
    st.dataframe(rfm, use_container_width=True, hide_index=True)

with tab3:
    st.error(f"⚠️ Critical Finding: ₹{kpis['undelivered_revenue_leakage']/1e7:.2f} Cr revenue is tied up in Undelivered Orders ({100 - kpis['delivery_success_rate_pct']:.1f}% non-delivery rate).")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Undelivered Rate by Payment Mode")
        fig_pay = px.bar(
            pay, x="PaymentMode", y="Undelivered_Pct", color="Orders",
            text="Undelivered_Pct", template="plotly_dark"
        )
        st.plotly_chart(fig_pay, use_container_width=True)
    with c2:
        st.subheader("Top 10 States by Revenue & Delivery Bottlenecks")
        st.dataframe(state.head(10), use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Pre-Cleaning Automated Data Quality Audit (`docs/data_quality_report.csv`)")
    st.info("Audit highlights raw missing values, mixed data types, and malformed categorical anomalies resolved by `src/clean_data.py`.")
    fig_dq = px.bar(
        dq[dq["Missing_Percentage"] > 0], x="Column", y="Missing_Percentage",
        color="Missing_Count", title="Missing Data % Across Raw Columns", template="plotly_dark"
    )
    st.plotly_chart(fig_dq, use_container_width=True)
    st.dataframe(dq, use_container_width=True, hide_index=True)
