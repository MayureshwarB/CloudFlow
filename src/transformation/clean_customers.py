
import pandas as pd
from pathlib import Path

# Define input and output paths
BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_customers():
    """Clean and standardise the customers dataset."""

    print("=" * 60)
    print("CLOUDFLOW - CUSTOMER SILVER TRANSFORMATION")
    print("=" * 60)

    # 1. Read the Bronze dataset
    input_file = BRONZE_DATA_PATH / "olist_customers_dataset.parquet"
    df = pd.read_parquet(input_file)

    print(f"\nOriginal row count: {len(df)}")

    # 2. Check missing values
    print("\nMissing values before cleaning:")
    print(df.isnull().sum())

    # 3. Check duplicate customer IDs
    duplicate_ids = df["customer_id"].duplicated().sum()
    print(f"\nDuplicate customer IDs: {duplicate_ids}")

    # 4. Standardise city names
    df["customer_city"] = (
        df["customer_city"]
        .str.strip()
        .str.lower()
    )

    # 5. Standardise state codes
    df["customer_state"] = (
        df["customer_state"]
        .str.strip()
        .str.upper()
    )

    # 6. Validate ZIP code prefixes
    invalid_zip = (
        df["customer_zip_code_prefix"].isna()
        | ~df["customer_zip_code_prefix"].between(0, 99999)
    )

    print(f"\nInvalid ZIP code prefixes: {invalid_zip.sum()}")

    # 7. Save the cleaned dataset
    output_file = SILVER_DATA_PATH / "customers.parquet"
    df.to_parquet(output_file, index=False)

    print(f"\nCleaned row count: {len(df)}")
    print(f"Saved cleaned dataset to: {output_file}")
    print("\nCustomer Silver transformation completed!")


if __name__ == "__main__":
    clean_customers()
