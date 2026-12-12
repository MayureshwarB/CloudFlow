
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_sellers():
    """Clean and standardise the sellers dataset."""

    input_file = BRONZE_DATA_PATH / "olist_sellers_dataset.parquet"
    output_file = SILVER_DATA_PATH / "sellers.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 65)
    print("CLOUDFLOW - SELLERS SILVER TRANSFORMATION")
    print("=" * 65)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise seller IDs
    df["seller_id"] = (
        df["seller_id"].astype("string").str.strip()
    )

    # 2. Standardise ZIP code prefixes
    # Keep them as strings because ZIP codes are identifiers,
    # not quantities used for mathematical calculations.
    df["seller_zip_code_prefix"] = (
        df["seller_zip_code_prefix"]
        .astype("int64")
        .astype("string")
        .str.zfill(5)
    )

    # 3. Standardise city names
    df["seller_city"] = (
        df["seller_city"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # 4. Standardise state codes
    df["seller_state"] = (
        df["seller_state"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # 5. Create data-quality flag
    df["is_valid_zip_prefix"] = (
        df["seller_zip_code_prefix"].str.fullmatch(r"\d{5}")
    )

    # 6. Validate seller IDs
    duplicate_ids = df["seller_id"].duplicated().sum()

    # 7. Display quality results
    print("\nData quality results:")
    print("Duplicate seller IDs:", duplicate_ids)

    print(
        "Invalid ZIP code prefixes:",
        (~df["is_valid_zip_prefix"]).sum()
    )

    print(
        "Unique seller cities:",
        df["seller_city"].nunique()
    )

    print(
        "Unique seller states:",
        df["seller_state"].nunique()
    )

    # 8. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(df)}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns after transformation: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nSellers Silver transformation completed!")


if __name__ == "__main__":
    clean_sellers()
