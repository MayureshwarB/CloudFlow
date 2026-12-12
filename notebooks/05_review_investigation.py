import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

reviews = pd.read_csv(
    DATA_PATH / "olist_order_reviews_dataset.csv"
)

print("=" * 65)
print("CLOUDFLOW - REVIEW INVESTIGATION")
print("=" * 65)

# 1. How many orders are associated with each review ID?

review_order_counts = (
    reviews.groupby("review_id")["order_id"]
    .nunique()
)

print("\n1. ORDERS PER REVIEW ID")

print("Review IDs linked to 1 order:",
      (review_order_counts == 1).sum())

print("Review IDs linked to 2 orders:",
      (review_order_counts == 2).sum())

print("Review IDs linked to more than 2 orders:",
      (review_order_counts > 2).sum())

# 2. Check whether repeated review records
# have identical review details.

review_details = [
    "review_score",
    "review_comment_title",
    "review_comment_message",
    "review_creation_date",
    "review_answer_timestamp"
]

repeated_ids = review_order_counts[
    review_order_counts > 1
].index

repeated_records = reviews[
    reviews["review_id"].isin(repeated_ids)
]

detail_variations = (
    repeated_records.groupby("review_id")[review_details]
    .nunique(dropna=False)
)

identical_reviews = (
    detail_variations.max(axis=1) == 1
)

print("\n2. REPEATED REVIEW DETAIL COMPARISON")

print("Repeated review IDs with identical details:",
      identical_reviews.sum())

print("Repeated review IDs with different details:",
      (~identical_reviews).sum())

# 3. How many reviews are associated with each order?

order_review_counts = (
    reviews.groupby("order_id")["review_id"]
    .nunique()
)

print("\n3. REVIEWS PER ORDER")

print("Orders with 1 review:",
      (order_review_counts == 1).sum())

print("Orders with multiple reviews:",
      (order_review_counts > 1).sum())

print("\nInvestigation completed!")