"""
customer_analysis.py
Customer segmentation, purchasing trends, and behavioral pattern analysis.
Uses RFM (Recency, Frequency, Monetary) segmentation.
"""
import os
import pandas as pd
import numpy as np
from datetime import datetime

DATA_PATH = "data/transactions.csv"
OUTPUT_PATH = "output"
os.makedirs(OUTPUT_PATH, exist_ok=True)
SNAPSHOT_DATE = datetime(2025, 1, 1)


def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["transaction_date"])
    print(f"Loaded {len(df):,} transaction records, {df['customer_id'].nunique():,} unique customers.")
    return df


def rfm_segmentation(df):
    """
    RFM: Recency (days since last purchase), Frequency (# orders), Monetary (total spend)
    """
    rfm = df.groupby("customer_id").agg(
        last_purchase=("transaction_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("net_amount", "sum"),
    ).reset_index()

    rfm["recency"] = (SNAPSHOT_DATE - rfm["last_purchase"]).dt.days

    # Score each dimension 1–4 (4 = best)
    rfm["r_score"] = pd.qcut(rfm["recency"], 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"], 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def segment(score):
        if score >= 10:
            return "Champions"
        elif score >= 8:
            return "Loyal Customers"
        elif score >= 6:
            return "Potential Loyalists"
        elif score >= 4:
            return "At Risk"
        else:
            return "Lost"

    rfm["segment"] = rfm["rfm_score"].apply(segment)
    return rfm


def segment_summary(rfm):
    return rfm.groupby("segment").agg(
        customer_count=("customer_id", "count"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        total_revenue=("monetary", "sum"),
    ).round(2).sort_values("total_revenue", ascending=False)


def purchase_trend(df):
    df["month"] = df["transaction_date"].dt.to_period("M")
    return df.groupby("month").agg(
        orders=("order_id", "nunique"),
        unique_customers=("customer_id", "nunique"),
        net_revenue=("net_amount", "sum"),
        avg_basket_size=("net_amount", "mean"),
    ).round(2)


def category_preference(df):
    return df.groupby(["segment_tag", "category"]).agg(
        orders=("order_id", "count"),
        net_revenue=("net_amount", "sum"),
        unique_customers=("customer_id", "nunique"),
    ).round(2).sort_values("net_revenue", ascending=False)


def repeat_purchase_rate(df):
    orders_per_customer = df.groupby("customer_id")["order_id"].nunique()
    repeat_customers = (orders_per_customer > 1).sum()
    total_customers = len(orders_per_customer)
    rate = repeat_customers / total_customers * 100
    print(f"\n  Repeat Purchase Rate: {rate:.1f}% ({repeat_customers:,} of {total_customers:,} customers)")
    return orders_per_customer.describe().to_frame("orders_per_customer")


def run_all(df):
    print("\nRunning customer behavior analysis...")

    rfm = rfm_segmentation(df)
    rfm_out = rfm.drop(columns=["last_purchase"])
    rfm_out.to_csv(f"{OUTPUT_PATH}/rfm_scores.csv", index=False)
    print(f"  Saved: {OUTPUT_PATH}/rfm_scores.csv")

    seg_summary = segment_summary(rfm)
    # Merge segment back to df for category analysis
    df = df.merge(rfm[["customer_id", "segment"]], on="customer_id", how="left")
    df.rename(columns={"segment": "segment_tag"}, inplace=True)

    reports = {
        "rfm_segment_summary": seg_summary,
        "purchase_trend": purchase_trend(df),
        "category_preference": category_preference(df),
        "repeat_purchase_stats": repeat_purchase_rate(df),
    }
    for name, report in reports.items():
        path = f"{OUTPUT_PATH}/{name}.csv"
        report.to_csv(path)
        print(f"  Saved: {path}")

    return rfm, reports


def print_summary(rfm, reports):
    print("\n========== CUSTOMER BEHAVIOR SUMMARY ==========")
    seg = reports["rfm_segment_summary"]
    print(f"Total Customers Segmented : {rfm['customer_id'].nunique():,}")
    print(f"Champions                 : {seg.loc['Champions', 'customer_count'] if 'Champions' in seg.index else 0:,}")
    print(f"At Risk                   : {seg.loc['At Risk', 'customer_count'] if 'At Risk' in seg.index else 0:,}")
    top_seg = seg["total_revenue"].idxmax()
    top_rev = seg["total_revenue"].max()
    print(f"Highest Revenue Segment   : {top_seg} (${top_rev:,.2f})")
    print("================================================\n")


if __name__ == "__main__":
    df = load_data()
    rfm, reports = run_all(df)
    print_summary(rfm, reports)
    print("Done. Check the /output folder.")
