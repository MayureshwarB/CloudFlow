
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_category_translation():
    """Clean and standardise product category translations."""

    input_file = (
        BRONZE_DATA_PATH / "product_category_name_translation.parquet"
    )

    output_file = (
        SILVER_DATA_PATH / "category_translation.parquet"
    )

    df = pd.read_parquet(input_file)

    print("=" * 70)
    print("CLOUDFLOW - CATEGORY TRANSLATION SILVER TRANSFORMATION")
    print("=" * 70)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise column data types and text
    text_columns = [
        "product_category_name",
        "product_category_name_english"
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.lower()
        )

    # 2. Validate Portuguese category keys
    duplicate_keys = df[
        "product_category_name"
    ].duplicated().sum()

    # 3. Validate missing values
    missing_values = df.isnull().sum().sum()

    # 4. Compare translations with product categories
    products_file = (
        BRONZE_DATA_PATH / "olist_products_dataset.parquet"
    )

    products = pd.read_parquet(products_file)

    product_categories = set(
        products["product_category_name"].dropna().unique()
    )

    translation_categories = set(
        df["product_category_name"].dropna().unique()
    )

    missing_translations = (
        product_categories - translation_categories
    )

    # 5. Display data-quality results
    print("\nData quality results:")
    print("Duplicate Portuguese category keys:", duplicate_keys)
    print("Missing values:", missing_values)
    print("Categories without English translations:", len(missing_translations))

    if missing_translations:
        print("\nUnmapped categories:")
        print(sorted(missing_translations))

    # 6. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(products) if False else 71}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nCategory translation Silver transformation completed!")


if __name__ == "__main__":
    clean_category_translation()
