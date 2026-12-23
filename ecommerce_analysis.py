import os
import glob
import pandas as pd
import numpy as np

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# 1. Find all CSV files in the current folder and subfolders
csv_files = glob.glob("**/*.csv", recursive=True)
print("=== FOUND CSV FILES ===")
for f in csv_files:
    print(" ->", f)

# 2. Automatically map each CSV to the right table by checking its first column
tables = {}
for file_path in csv_files:
    df = pd.read_csv(file_path)
    first_col = df.columns[0].strip().lower()
    
    if first_col == "customer_id":
        tables["customers"] = df
    elif first_col == "date_key":
        tables["calendar"] = df
    elif first_col == "campaign_id":
        tables["campaigns"] = df
    elif first_col == "order_item_id":
        tables["order_items"] = df
    elif first_col == "order_id" and "customer_id" in df.columns:
        tables["orders"] = df
    elif first_col == "payment_id":
        tables["payments"] = df
    elif first_col == "product_id":
        tables["products"] = df

# Assign variables
customers = tables["customers"]
calendar = tables["calendar"]
campaigns = tables["campaigns"]
order_items = tables["order_items"]
orders = tables["orders"]
payments = tables["payments"]
products = tables["products"]

# 3. Run the Dataset Audit
print("\n=== DATASET AUDIT ===")
for name, df in tables.items():
    null_count = df.isnull().sum().sum()
    dup_count = df.duplicated().sum()
    print(f"{name:<12} | Rows: {df.shape[0]:<5} | Cols: {df.shape[1]:<2} | Nulls: {null_count:<4} | Duplicates: {dup_count}")

print("\n=== NULL BREAKDOWN IN ORDERS ===")
print(orders.isnull().sum()[orders.isnull().sum() > 0])


# DATA CLEANING & MASTER MERGE
# ==========================================
customers["signup_date"] = pd.to_datetime(customers["signup_date"])
orders["order_date"] = pd.to_datetime(orders["order_date"])
orders["order_dt_only"] = pd.to_datetime(orders["order_date"].dt.date)
calendar["full_date"] = pd.to_datetime(calendar["full_date"])
campaigns["start_date"] = pd.to_datetime(campaigns["start_date"])
campaigns["end_date"] = pd.to_datetime(campaigns["end_date"])
payments["payment_date"] = pd.to_datetime(payments["payment_date"])

orders["campaign_id"] = orders["campaign_id"].fillna("ORGANIC")

master_df = (
    order_items
    .merge(orders, on="order_id", how="left")
    .merge(customers, on="customer_id", how="left")
    .merge(products, on="product_id", how="left", suffixes=("", "_prod"))
    .merge(payments, on="order_id", how="left")
    .merge(campaigns, on="campaign_id", how="left")
    .merge(calendar, left_on="order_dt_only", right_on="full_date", how="left")
)

master_df["campaign_name"] = master_df["campaign_name"].fillna("Organic / Direct")
master_df["channel"] = master_df["channel"].fillna("Organic")

master_df["is_net_sale"] = np.where(
    (master_df["order_status"] == "Delivered") & (master_df["payment_status"] == "Successful"),
    1, 0
)

master_df["net_revenue"] = np.where(master_df["is_net_sale"] == 1, master_df["line_revenue"], 0.0)
master_df["net_profit"] = np.where(master_df["is_net_sale"] == 1, master_df["line_profit"], 0.0)
master_df["profit_margin_pct"] = np.where(
    master_df["line_revenue"] > 0,
    np.round((master_df["line_profit"] / master_df["line_revenue"]) * 100, 2),
    0.0
)

master_df["is_ghost_order"] = np.where(
    (master_df["order_status"] == "Cancelled") & (master_df["payment_status"] == "Successful"),
    1, 0
)

master_df["is_out_of_campaign_window"] = np.where(
    (master_df["campaign_id"] != "ORGANIC") & 
    ((master_df["order_dt_only"] < master_df["start_date"]) | (master_df["order_dt_only"] > master_df["end_date"])),
    1, 0
)

print("=== STEP 2: MASTER DATAFRAME SUMMARY ===")
print(f"Total Line Items Merged:     {master_df.shape[0]}")
print(f"Net Realized Revenue:        ₹{master_df['net_revenue'].sum():,.2f}")
print(f"Net Realized Profit:         ₹{master_df['net_profit'].sum():,.2f}")
print(f"Ghost Paid-Cancelled Rows:   {master_df['is_ghost_order'].sum()}")
print(f"Out-of-Window Campaign Rows: {master_df['is_out_of_campaign_window'].sum()}")

# ==========================================
#NUMPY STATISTICAL & RFM ANALYSIS
# ==========================================
delivered_orders = (
    master_df[master_df["is_net_sale"] == 1]
    .groupby("order_id", as_index=False)
    .agg(
        customer_id=("customer_id", "first"),
        order_date=("order_dt_only", "first"),
        order_revenue=("net_revenue", "sum"),
        order_profit=("net_profit", "sum"),
        total_units=("quantity", "sum")
    )
)

rev_array = delivered_orders["order_revenue"].to_numpy()
q25, q50, q75 = np.percentile(rev_array, [25, 50, 75])
iqr = q75 - q25
upper_fence = q75 + 1.5 * iqr
outliers_count = np.sum(rev_array > upper_fence)

print("\n=== STEP 3A: ORDER VALUE DISTRIBUTION (NUMPY) ===")
print(f"Valid Delivered Orders: {len(rev_array)}")
print(f"Mean AOV:               ₹{np.mean(rev_array):,.2f}")
print(f"Median AOV:             ₹{q50:,.2f}")
print(f"Std Deviation:          ₹{np.std(rev_array):,.2f}")
print(f"25th - 75th Percentile: ₹{q25:,.2f} - ₹{q75:,.2f}")
print(f"High-Value Outliers (> ₹{upper_fence:,.2f}): {outliers_count} orders")

net_items = master_df[master_df["is_net_sale"] == 1]
corr_disc_qty = np.corrcoef(net_items["discount_pct"], net_items["quantity"])[0, 1]
corr_disc_profit = np.corrcoef(net_items["discount_pct"], net_items["profit_margin_pct"])[0, 1]

print("\n=== STEP 3B: DISCOUNT CORRELATION (NUMPY) ===")
print(f"Correlation (Discount % vs. Quantity Sold):   {corr_disc_qty:.4f}")
print(f"Correlation (Discount % vs. Profit Margin %): {corr_disc_profit:.4f}")

snapshot_date = pd.Timestamp("2025-12-31")
rfm = (
    delivered_orders
    .groupby("customer_id", as_index=False)
    .agg(
        recency_days=("order_date", lambda x: (snapshot_date - x.max()).days),
        frequency=("order_id", "count"),
        monetary=("order_revenue", "sum"),
        total_profit=("order_profit", "sum")
    )
)

rfm["R_score"] = pd.qcut(rfm["recency_days"].rank(method="first"), q=4, labels=[4, 3, 2, 1]).astype(int)
rfm["F_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
rfm["M_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)

conditions = [
    (rfm["R_score"] >= 3) & (rfm["F_score"] >= 3) & (rfm["M_score"] >= 3),
    (rfm["F_score"] >= 3),
    (rfm["R_score"] <= 2) & (rfm["F_score"] >= 2)
]
choices = ["Champions", "Loyal Customers", "At Risk"]
rfm["Segment"] = np.select(conditions, choices, default="Hibernating / Low Value")

rfm_summary = (
    rfm.groupby("Segment", as_index=False)
    .agg(
        customers=("customer_id", "count"),
        avg_recency=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        total_segment_profit=("total_profit", "sum")
    )
    .sort_values(by="total_segment_profit", ascending=False)
)

print("\n=== STEP 3C: CUSTOMER RFM SEGMENTATION ===")
print(rfm_summary.round(2).to_string(index=False))

# ==========================================
# STEP 4: COHORT RETENTION & POWER BI EXPORT
# ==========================================

# 1. Build Monthly Cohort Retention Matrix (Pandas)
delivered_orders["order_month"] = delivered_orders["order_date"].dt.to_period("M")

# Find each customer's first purchase month (Cohort Month)
delivered_orders["cohort_month"] = (
    delivered_orders.groupby("customer_id")["order_month"].transform("min")
)

# Calculate Cohort Index (months elapsed since first order: 0, 1, 2...)
delivered_orders["cohort_index"] = (
    (delivered_orders["order_month"].dt.year - delivered_orders["cohort_month"].dt.year) * 12
    + (delivered_orders["order_month"].dt.month - delivered_orders["cohort_month"].dt.month)
)

cohort_data = (
    delivered_orders.groupby(["cohort_month", "cohort_index"])["customer_id"]
    .nunique()
    .reset_index()
)

cohort_counts = cohort_data.pivot(
    index="cohort_month", columns="cohort_index", values="customer_id"
)

# Divide each month by Month 0 cohort size to get Retention %
cohort_sizes = cohort_counts.iloc[:, 0]
retention_matrix = np.round(cohort_counts.divide(cohort_sizes, axis=0) * 100, 1)

print("\n=== STEP 4A: MONTHLY COHORT RETENTION RATE (%) ===")
print(retention_matrix.fillna("-").to_string())

# 2. Export Cleaned Analytical Tables for Power BI (Phase 5)
master_df.to_csv("cleaned_ecommerce_master.csv", index=False)
rfm.to_csv("customer_rfm_segments.csv", index=False)

print("\n=== STEP 4B: POWER BI FILES EXPORTED ===")
print("Saved: cleaned_ecommerce_master.csv")
print("Saved: customer_rfm_segments.csv")
