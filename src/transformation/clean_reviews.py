
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_reviews():
    """Clean and standardise the reviews dataset."""

    input_file = BRONZE_DATA_PATH / "olist_order_reviews_dataset.parquet"
    output_file = SILVER_DATA_PATH / "reviews.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 65)
    print("CLOUDFLOW - REVIEWS SILVER TRANSFORMATION")
    print("=" * 65)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise ID columns
    id_columns = ["review_id", "order_id"]

    for column in id_columns:
        df[column] = (
            df[column].astype("string").str.strip()
        )

    # 2. Convert review score to integer
    df["review_score"] = pd.to_numeric(
        df["review_score"],
        errors="coerce"
    ).astype("int64")

    # 3. Standardise review text
    text_columns = [
        "review_comment_title",
        "review_comment_message"
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

        # Convert empty strings to missing values
        df[column] = df[column].replace("", pd.NA)

    # 4. Convert date columns to datetime
    date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # 5. Create data-quality flags
    df["has_review_title"] = (
        df["review_comment_title"].notna()
    )

    df["has_review_message"] = (
        df["review_comment_message"].notna()
    )

    # 6. Validate candidate composite key
    duplicate_keys = df.duplicated(
        subset=["order_id", "review_id"]
    ).sum()

    # 7. Display quality results
    print("\nData quality results:")
    print("Duplicate composite keys:", duplicate_keys)

    print(
        "Reviews without titles:",
        (~df["has_review_title"]).sum()
    )

    print(
        "Reviews without messages:",
        (~df["has_review_message"]).sum()
    )

    print(
        "Invalid review scores:",
        (~df["review_score"].between(1, 5)).sum()
    )

    print(
        "Missing review creation dates:",
        df["review_creation_date"].isna().sum()
    )

    # 8. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(df)}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns after transformation: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nReviews Silver transformation completed!")


if __name__ == "__main__":
    clean_reviews()
