import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

payments = pd.read_csv(
    DATA_PATH / "olist_order_payments_dataset.csv"
)

print("=" * 60)
print("CLOUDFLOW - PAYMENT KEY VALIDATION")
print("=" * 60)

# 1. Basic validation

print("\n1. PAYMENT TABLE")

print("Total rows:", len(payments))
print("Unique order IDs:", payments["order_id"].nunique())
print("Duplicate order IDs:", payments["order_id"].duplicated().sum())

# 2. Composite primary key validation

print("\n2. COMPOSITE KEY")

duplicate_keys = payments.duplicated(
    subset=["order_id", "payment_sequential"]
).sum()

print("Duplicate composite keys:", duplicate_keys)

# 3. Payment records per order

print("\n3. PAYMENTS PER ORDER")

payment_counts = payments.groupby("order_id").size()

print("Orders with 1 payment:", (payment_counts == 1).sum())
print("Orders with multiple payments:", (payment_counts > 1).sum())
print("Maximum payments for one order:", payment_counts.max())

# 4. Missing keys

print("\n4. MISSING KEY VALUES")

print("Missing order IDs:", payments["order_id"].isna().sum())
print(
    "Missing payment sequence:",
    payments["payment_sequential"].isna().sum()
)

print("\nValidation completed!")