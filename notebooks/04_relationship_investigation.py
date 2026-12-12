
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

# Load datasets
orders = pd.read_csv(DATA_PATH / "olist_orders_dataset.csv")
order_items = pd.read_csv(DATA_PATH / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_PATH / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(DATA_PATH / "olist_order_reviews_dataset.csv")

print("=" * 65)
print("CLOUDFLOW - RELATIONSHIP INVESTIGATION")
print("=" * 65)

# Convert order IDs into sets
all_orders = set(orders["order_id"])
item_orders = set(order_items["order_id"])
payment_orders = set(payments["order_id"])
review_orders = set(reviews["order_id"])

# 1. Orders without order items
missing_items = all_orders - item_orders

print("\n1. ORDERS WITHOUT ORDER ITEMS")
print("Total:", len(missing_items))

print("\nTheir order statuses:")
print(
    orders[orders["order_id"].isin(missing_items)]
    ["order_status"]
    .value_counts()
)

# 2. Orders without payments
missing_payments = all_orders - payment_orders

print("\n2. ORDERS WITHOUT PAYMENTS")
print("Total:", len(missing_payments))

print(
    orders[orders["order_id"].isin(missing_payments)]
    [["order_id", "order_status"]]
)

# 3. Orders without reviews
missing_reviews = all_orders - review_orders

print("\n3. ORDERS WITHOUT REVIEWS")
print("Total:", len(missing_reviews))

# 4. Repeated review IDs
print("\n4. REPEATED REVIEW IDS")

repeated_reviews = reviews[
    reviews.duplicated(subset=["review_id"], keep=False)
].sort_values("review_id")

print("Records with repeated review IDs:", len(repeated_reviews))
print("Number of repeated review IDs:",
      repeated_reviews["review_id"].nunique())

print("\nSample repeated review records:")
print(repeated_reviews.head(10).to_string(index=False))

# 5. Order status distribution
print("\n5. ORDER STATUS DISTRIBUTION")
print(orders["order_status"].value_counts(dropna=False))

print("\nInvestigation completed!")
