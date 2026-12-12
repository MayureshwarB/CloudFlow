
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_order_items():
    """Clean and standardise the order items dataset."""

    input_file = BRONZE_DATA_PATH / "olist_order_items_dataset.parquet"
    output_file = SILVER_DATA_PATH / "order_items.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 65)
    print("CLOUDFLOW - ORDER ITEMS SILVER TRANSFORMATION")
    print("=" * 65)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise ID columns
    id_columns = [
        "order_id",
        "product_id",
        "seller_id"
    ]

    for column in id_columns:
        df[column] = df[column].astype("string").str.strip()

    # 2. Convert data types
    df["order_item_id"] = df["order_item_id"].astype("int64")

    df["shipping_limit_date"] = pd.to_datetime(
        df["shipping_limit_date"],
        errors="coerce"
    )

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["freight_value"] = pd.to_numeric(
        df["freight_value"],
        errors="coerce"
    )

    # 3. Create data-quality flags
    df["is_zero_freight"] = df["freight_value"] == 0

    # 4. Validate composite key
    duplicate_keys = df.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()

    # 5. Display quality results
    print("\nData quality results:")
    print("Duplicate composite keys:", duplicate_keys)
    print("Zero freight records:", df["is_zero_freight"].sum())
    print("Missing shipping dates:", df["shipping_limit_date"].isna().sum())

    # 6. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(df)}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns after transformation: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nOrder items Silver transformation completed!")


if __name__ == "__main__":
    clean_order_items()
