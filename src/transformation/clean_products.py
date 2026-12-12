
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_products():
    """Clean and standardise the products dataset."""

    input_file = BRONZE_DATA_PATH / "olist_products_dataset.parquet"
    output_file = SILVER_DATA_PATH / "products.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 65)
    print("CLOUDFLOW - PRODUCTS SILVER TRANSFORMATION")
    print("=" * 65)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise product ID
    df["product_id"] = (
        df["product_id"].astype("string").str.strip()
    )

    # 2. Standardise product category
    df["product_category_name"] = (
        df["product_category_name"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # 3. Convert descriptive attributes to numeric types
    descriptive_columns = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty"
    ]

    for column in descriptive_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        ).astype("Int64")

    # 4. Convert physical measurements to numeric types
    dimension_columns = [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for column in dimension_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # 5. Create data-quality flags
    df["is_category_missing"] = (
        df["product_category_name"].isna()
    )

    df["is_weight_zero"] = (
        df["product_weight_g"] == 0
    )

    df["has_missing_dimensions"] = (
        df[dimension_columns].isna().any(axis=1)
    )

    # 6. Validate product IDs
    duplicate_ids = df["product_id"].duplicated().sum()

    # 7. Display data-quality results
    print("\nData quality results:")
    print("Duplicate product IDs:", duplicate_ids)

    print(
        "Products with missing categories:",
        df["is_category_missing"].sum()
    )

    print(
        "Products with zero weight:",
        df["is_weight_zero"].sum()
    )

    print(
        "Products with missing physical measurements:",
        df["has_missing_dimensions"].sum()
    )

    # 8. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(df)}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns after transformation: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nProducts Silver transformation completed!")


if __name__ == "__main__":
    clean_products()
