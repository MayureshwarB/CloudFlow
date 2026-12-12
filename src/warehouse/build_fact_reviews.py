
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

SILVER_DATA_PATH = Path("data/silver")
GOLD_FACTS_PATH = Path("data/gold/facts")

REVIEWS_INPUT = SILVER_DATA_PATH / "reviews.parquet"
ORDERS_INPUT = GOLD_FACTS_PATH / "fact_orders.parquet"

OUTPUT_FILE = GOLD_FACTS_PATH / "fact_reviews.parquet"


# --------------------------------------------------
# 2. BUILD FACT REVIEWS
# --------------------------------------------------

def build_fact_reviews():

    print("\nBUILDING FACT REVIEWS")
    print("-" * 50)

    reviews = pd.read_parquet(REVIEWS_INPUT)
    orders = pd.read_parquet(ORDERS_INPUT)

    print(f"Silver review records loaded: {len(reviews):,}")

    # Required columns
    required_columns = [
        "review_id",
        "order_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp",
        "has_review_title",
        "has_review_message"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in reviews.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required review columns: {missing_columns}"
        )

    # --------------------------------------------------
    # 3. VALIDATE REVIEW GRAIN
    # --------------------------------------------------

    # One row represents one review associated with an order.
    # review_id alone is not guaranteed to be unique.

    duplicate_keys = reviews.duplicated(
        subset=["order_id", "review_id"]
    ).sum()

    missing_order_ids = reviews["order_id"].isna().sum()
    missing_review_ids = reviews["review_id"].isna().sum()

    print(f"Duplicate review keys: {duplicate_keys}")
    print(f"Missing order IDs: {missing_order_ids}")
    print(f"Missing review IDs: {missing_review_ids}")

    if (
        duplicate_keys > 0
        or missing_order_ids > 0
        or missing_review_ids > 0
    ):
        raise ValueError("Review grain validation failed!")

    # --------------------------------------------------
    # 4. VALIDATE ORDER RELATIONSHIP
    # --------------------------------------------------

    invalid_orders = ~reviews["order_id"].isin(
        orders["order_id"]
    )

    invalid_order_count = invalid_orders.sum()

    print(f"Reviews with invalid order IDs: {invalid_order_count}")

    if invalid_order_count > 0:
        raise ValueError("Invalid order relationship found!")

    # --------------------------------------------------
    # 5. VALIDATE REVIEW SCORES
    # --------------------------------------------------

    invalid_scores = (
        reviews["review_score"].notna()
        & ~reviews["review_score"].between(1, 5)
    )

    invalid_score_count = invalid_scores.sum()

    print(f"Invalid review scores: {invalid_score_count}")

    if invalid_score_count > 0:
        raise ValueError("Invalid review scores found!")

    # --------------------------------------------------
    # 6. CREATE FACT TABLE
    # --------------------------------------------------

    fact_reviews = reviews[
        [
            "order_id",
            "review_id",
            "review_score",
            "review_comment_title",
            "review_comment_message",
            "review_creation_date",
            "review_answer_timestamp",
            "has_review_title",
            "has_review_message"
        ]
    ].copy()

    # --------------------------------------------------
    # 7. FINAL VALIDATION
    # --------------------------------------------------

    duplicate_fact_keys = fact_reviews.duplicated(
        subset=["order_id", "review_id"]
    ).sum()

    missing_order_ids_final = (
        fact_reviews["order_id"].isna().sum()
    )

    missing_review_ids_final = (
        fact_reviews["review_id"].isna().sum()
    )

    print("\nFINAL FACT REVIEWS VALIDATION")
    print("-" * 50)

    print(f"Final rows: {len(fact_reviews):,}")
    print(f"Final columns: {len(fact_reviews.columns)}")
    print(f"Duplicate review keys: {duplicate_fact_keys}")
    print(f"Missing order IDs: {missing_order_ids_final}")
    print(f"Missing review IDs: {missing_review_ids_final}")

    if (
        duplicate_fact_keys > 0
        or missing_order_ids_final > 0
        or missing_review_ids_final > 0
    ):
        raise ValueError("Final fact reviews validation failed!")

    # --------------------------------------------------
    # 8. SAVE GOLD FACT TABLE
    # --------------------------------------------------

    GOLD_FACTS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    fact_reviews.to_parquet(
        OUTPUT_FILE,
        index=False
    )

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nFACT REVIEWS CREATED SUCCESSFULLY!")

    return fact_reviews


# --------------------------------------------------
# 9. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    required_files = [
        REVIEWS_INPUT,
        ORDERS_INPUT
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

    build_fact_reviews()
