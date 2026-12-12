import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

reviews = pd.read_csv(
    DATA_PATH / "olist_order_reviews_dataset.csv"
)

print("=" * 60)
print("CLOUDFLOW - REVIEW KEY VALIDATION")
print("=" * 60)

# 1. Basic review ID validation

print("\n1. REVIEW ID")

print("Total rows:", len(reviews))
print("Unique review IDs:", reviews["review_id"].nunique())
print("Duplicate review IDs:", reviews["review_id"].duplicated().sum())

# 2. Check order and review combination

print("\n2. COMPOSITE KEY")

duplicate_keys = reviews.duplicated(
    subset=["order_id", "review_id"]
).sum()

print("Duplicate order-review combinations:", duplicate_keys)

# 3. Multiple reviews per order

print("\n3. REVIEWS PER ORDER")

review_counts = reviews.groupby("order_id").size()

print("Orders with 1 review:", (review_counts == 1).sum())
print("Orders with multiple reviews:", (review_counts > 1).sum())
print("Maximum reviews for one order:", review_counts.max())

# 4. Missing key values

print("\n4. MISSING KEY VALUES")

print("Missing review IDs:", reviews["review_id"].isna().sum())
print("Missing order IDs:", reviews["order_id"].isna().sum())

print("\nValidation completed!")
