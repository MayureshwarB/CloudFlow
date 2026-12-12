import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
order_items = pd.read_csv(
    DATA_PATH / "olist_order_items_dataset.csv"
)

print("=" * 60)
print("CLOUDFLOW - PRIMARY KEY VALIDATION")
print("=" * 60)

# 1. Check whether order_id is unique in orders

print("\n1. ORDERS TABLE")

print("Total rows:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print(
    "Duplicate order IDs:",
    orders["order_id"].duplicated().sum()
)

# 2. Check composite key in order_items

print("\n2. ORDER ITEMS TABLE")

print("Total rows:", len(order_items))

composite_duplicates = order_items.duplicated(
    subset=["order_id", "order_item_id"]
).sum()

print("Duplicate composite keys:", composite_duplicates)

# 3. Check order item numbering

print("\n3. ORDER ITEM NUMBERING")

print(
    order_items.groupby("order_id")["order_item_id"]
    .max()
    .describe()
)

# 4. Check missing key values

print("\n4. MISSING KEY VALUES")

print("Missing order IDs:", orders["order_id"].isna().sum())
print("Missing item order IDs:", order_items["order_id"].isna().sum())
print("Missing item numbers:", order_items["order_item_id"].isna().sum())

print("\nValidation completed!")