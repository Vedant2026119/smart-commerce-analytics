import os
import json
import pandas as pd
import numpy as np

CLEAN_PATH = "data/processed/ecommerce_clean.csv"
OUT_DIR = "data/processed"
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(CLEAN_PATH, parse_dates=["Order_date", "ShippingDate", "Delivered_date"])

# 1. Executive KPIs
total_revenue = round(df["Revenue"].sum(), 2)
total_profit = round(df["Profit"].sum(), 2)
avg_margin = round((total_profit / total_revenue) * 100, 2) if total_revenue > 0 else 0
delivered_df = df[df["DeliveryStatus"] == "Delivered"]
undelivered_df = df[df["DeliveryStatus"] == "Undelivered"]

delivery_rate = round((len(delivered_df) / len(df)) * 100, 2)
revenue_leakage = round(undelivered_df["Revenue"].sum(), 2)
avg_order_value = round(df["Revenue"].mean(), 2)

kpis = {
    "total_orders": int(len(df)),
    "unique_customers": int(df["Customer_id"].nunique()),
    "total_revenue": total_revenue,
    "total_profit": total_profit,
    "avg_profit_margin_pct": avg_margin,
    "delivery_success_rate_pct": delivery_rate,
    "undelivered_revenue_leakage": revenue_leakage,
    "avg_order_value": avg_order_value,
    "avg_delivery_days": round(df["Delivery_Days"].mean(), 1)
}

with open(f"{OUT_DIR}/kpis.json", "w") as f:
    json.dump(kpis, f, indent=2)

# 2. RFM Customer Segmentation (Recency, Frequency, Monetary)
max_date = df["Order_date"].max()
rfm = df.groupby("Customer_id").agg(
    Recency=("Order_date", lambda x: (max_date - x.max()).days if pd.notnull(x.max()) else 999),
    Frequency=("Numberof_timesOrdered", "max"),
    Monetary=("Revenue", "sum"),
    App_Hours=("Totalhours_spendonApp", "mean")
).reset_index()

rfm["R_Score"] = pd.qcut(rfm["Recency"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["M_Score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["RFM_Total"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

def segment_customer(row):
    if row["RFM_Total"] >= 10:
        return "Champions"
    elif row["RFM_Total"] >= 8:
        return "Loyal Customers"
    elif row["R_Score"] <= 2 and row["M_Score"] >= 3:
        return "At-Risk High Value"
    elif row["RFM_Total"] >= 5:
        return "Potential Loyalists"
    else:
        return "Hibernating / Lost"

rfm["Segment"] = rfm.apply(segment_customer, axis=1)
rfm_summary = rfm.groupby("Segment").agg(
    Customers=("Customer_id", "count"),
    Avg_Recency_Days=("Recency", "mean"),
    Avg_Frequency=("Frequency", "mean"),
    Total_Revenue=("Monetary", "sum"),
    Avg_App_Hours=("App_Hours", "mean")
).round(2).reset_index().sort_values("Total_Revenue", ascending=False)

rfm_summary.to_csv(f"{OUT_DIR}/rfm_segments.csv", index=False)

# 3. Category Performance & Pareto Analysis
cat_perf = df.groupby("Product_subCategory").agg(
    Orders=("Customer_id", "count"),
    Total_Revenue=("Revenue", "sum"),
    Total_Profit=("Profit", "sum"),
    Avg_Discount=("Discount", "mean"),
    Undelivered_Rate=("DeliveryStatus", lambda x: (x == "Undelivered").mean() * 100)
).round(2).reset_index().sort_values("Total_Revenue", ascending=False)

cat_perf["Revenue_Share_Pct"] = ((cat_perf["Total_Revenue"] / total_revenue) * 100).round(2)
cat_perf["Cumulative_Share_Pct"] = cat_perf["Revenue_Share_Pct"].cumsum().round(2)
cat_perf.to_csv(f"{OUT_DIR}/category_performance.csv", index=False)

# 4. State & Payment Mode Leakage Analysis
state_perf = df.groupby("DeliveryState").agg(
    Orders=("Customer_id", "count"),
    Revenue=("Revenue", "sum"),
    Profit=("Profit", "sum"),
    Undelivered_Pct=("DeliveryStatus", lambda x: (x == "Undelivered").mean() * 100),
    Avg_Delivery_Days=("Delivery_Days", "mean")
).round(2).reset_index().sort_values("Revenue", ascending=False)
state_perf.to_csv(f"{OUT_DIR}/state_performance.csv", index=False)

pay_perf = df.groupby("PaymentMode").agg(
    Orders=("Customer_id", "count"),
    Revenue=("Revenue", "sum"),
    Undelivered_Pct=("DeliveryStatus", lambda x: (x == "Undelivered").mean() * 100)
).round(2).reset_index().sort_values("Orders", ascending=False)
pay_perf.to_csv(f"{OUT_DIR}/payment_performance.csv", index=False)

# 5. Monthly Revenue Trend
monthly = df[df["Order_Year"] >= 2020].groupby("Order_Month").agg(
    Orders=("Customer_id", "count"),
    Revenue=("Revenue", "sum"),
    Profit=("Profit", "sum")
).round(2).reset_index().sort_values("Order_Month")
monthly.to_csv(f"{OUT_DIR}/monthly_trends.csv", index=False)

print("=== EXECUTIVE KPIs ===")
for k, v in kpis.items():
    print(f"{k}: {v:,}" if isinstance(v, (int, float)) else f"{k}: {v}")

print("\n=== RFM CUSTOMER SEGMENTS ===")
print(rfm_summary.to_string(index=False))

print("\n=== TOP 10 CATEGORIES BY REVENUE ===")
print(cat_perf.head(10).to_string(index=False))

print("\n=== PAYMENT MODE & UNDELIVERED RATE ===")
print(pay_perf.to_string(index=False))
