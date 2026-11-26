import os
import re
import pandas as pd
import numpy as np

RAW_PATH = "data/raw/ecommerce_raw.csv"
CLEAN_PATH = "data/processed/ecommerce_clean.csv"
REPORT_PATH = "docs/data_quality_report.csv"

os.makedirs("data/processed", exist_ok=True)
os.makedirs("docs", exist_ok=True)

df = pd.read_csv(RAW_PATH, na_values=["null", "NULL", "None", "N/A", "na", ""], low_memory=False)
df.columns = [re.sub(r"\s+", "", col.strip()) for col in df.columns]

# 1. Data Quality Audit BEFORE cleaning
report = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": df.dtypes.astype(str).values,
    "Missing_Count": df.isnull().sum().values,
    "Missing_Percentage": (df.isnull().mean() * 100).round(2).values,
    "Unique_Values_Raw": df.nunique().values
}).sort_values("Missing_Percentage", ascending=False)

report.to_csv(REPORT_PATH, index=False)

df = df.drop_duplicates().copy()

def clean_text(series):
    return (
        series.fillna("Unknown")
        .astype(str)
        .str.replace(r"[^a-zA-Z0-9\s&-]", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .str.title()
    )

# Normalize DeliveryStatus
status_clean = clean_text(df["DeliveryStatus"])
df["DeliveryStatus"] = np.where(
    status_clean.str.contains("Undeliver|Cancel|Fail|Return", case=False),
    "Undelivered",
    np.where(status_clean.str.contains("Deliver", case=False), "Delivered", "In Transit")
)

# Normalize PaymentMode
pay_clean = clean_text(df["PaymentMode"])
df["PaymentMode"] = np.select(
    [
        pay_clean.str.contains("Cod|Cash", case=False),
        pay_clean.str.contains("Credit", case=False),
        pay_clean.str.contains("Debit", case=False),
        pay_clean.str.contains("Upi|Wallet|Online|Net", case=False),
        pay_clean.str.contains("Emi", case=False),
    ],
    ["Cash on Delivery", "Credit Card", "Debit Card", "UPI / Digital", "EMI"],
    default="Other"
)

# Normalize Gender
gen_clean = clean_text(df["Gender"])
df["Gender"] = np.select(
    [
        gen_clean.str.startswith("F"),
        gen_clean.str.startswith("M"),
    ],
    ["Female", "Male"],
    default="Other"
)

# Clean Category, Region, State, Feedback
df["Product_subCategory"] = clean_text(df["Product_subCategory"])
df["DeliveryRegion"] = clean_text(df["DeliveryRegion"])
df["DeliveryState"] = clean_text(df["DeliveryState"])
df["CustomerFeedback"] = clean_text(df["CustomerFeedback"]).replace({"Nan": "No Feedback", "Unknown": "No Feedback"})

# Parse Dates & Delivery Days
for col in ["Order_date", "ShippingDate", "Delivered_date"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

df["Delivery_Days"] = (df["Delivered_date"] - df["Order_date"]).dt.days
df["Delivery_Days"] = df["Delivery_Days"].clip(lower=0)

# Numeric Cleaning & Median Imputation
num_cols = [
    "Age", "Totalhours_spendonApp", "Numberof_timesOrdered",
    "NumberofTimes_ordersAccepted", "Number_ofTimes_ordersDeclined",
    "Product_realprice", "Product_marketingPrice", "Quantity",
    "Discount", "DeliveryCharge", "Sales", "Cost", "Revenue", "Profit"
]
for col in num_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df[col] = df[col].fillna(df[col].median())

df["Order_Month"] = df["Order_date"].dt.to_period("M").astype(str)
df["Order_Year"] = df["Order_date"].dt.year.fillna(0).astype(int)
df["Profit_Margin_Pct"] = np.where(df["Revenue"] > 0, (df["Profit"] / df["Revenue"]) * 100, 0).round(2)

df.to_csv(CLEAN_PATH, index=False)
print(f"Cleaned dataset updated: {len(df)} rows | DeliveryStatus: {df['DeliveryStatus'].unique().tolist()} | PaymentMode: {df['PaymentMode'].unique().tolist()}")
