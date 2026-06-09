"""
generate_data.py — Customer transaction data generator
"""
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(77)
np.random.seed(77)

CATEGORIES = ["Electronics", "Apparel", "Home & Garden", "Sports", "Beauty", "Books", "Food & Beverage"]
CHANNELS = ["Web", "Mobile", "In-Store", "Phone"]

n = 40000
start, end = datetime(2023, 1, 1), datetime(2024, 12, 31)

def rdate():
    return start + timedelta(days=random.randint(0, (end - start).days))

df = pd.DataFrame({
    "order_id":          [f"TXN{i:08d}" for i in range(1, n+1)],
    "customer_id":       [f"CUST{random.randint(1, 8000):05d}" for _ in range(n)],
    "transaction_date":  [rdate().strftime("%Y-%m-%d") for _ in range(n)],
    "category":          [random.choice(CATEGORIES) for _ in range(n)],
    "channel":           [random.choice(CHANNELS) for _ in range(n)],
    "quantity":          np.random.randint(1, 10, n),
    "unit_price":        np.round(np.random.lognormal(4.0, 1.0, n), 2),
    "discount_pct":      np.round(np.random.uniform(0, 0.25, n), 3),
})
df["gross_amount"] = np.round(df["quantity"] * df["unit_price"], 2)
df["discount_amount"] = np.round(df["gross_amount"] * df["discount_pct"], 2)
df["net_amount"] = np.round(df["gross_amount"] - df["discount_amount"], 2)

import os
os.makedirs("data", exist_ok=True)
df.to_csv("data/transactions.csv", index=False)
print(f"Generated {len(df):,} transaction records -> data/transactions.csv")
