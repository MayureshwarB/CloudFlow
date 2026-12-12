
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_orders():
    """Clean and standardise the orders dataset."""

    input_file = BRONZE_DATA_PATH / "olist_orders_dataset.parquet"
    output_file = SILVER_DATA_PATH / "orders.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 65)
    print("CLOUDFLOW - ORDERS SILVER TRANSFORMATION")
    print("=" * 65)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise order status
    df["order_status"] = (
        df["order_status"]
        .str.strip()
        .str.lower()
    )

    # 2. Convert timestamp columns to datetime
    timestamp_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column in timestamp_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    # 3. Create data-quality flags
    df["is_carrier_date_before_purchase"] = (
        df["order_delivered_carrier_date"].notna()
        & (
            df["order_delivered_carrier_date"]
            < df["order_purchase_timestamp"]
        )
    )

    df["is_delivered_date_missing"] = (
        (df["order_status"] == "delivered")
        & df["order_delivered_customer_date"].isna()
    )

    # 4. Display quality results
    print("\nData quality results:")
    print(
        "Carrier date before purchase:",
        df["is_carrier_date_before_purchase"].sum()
    )

    print(
        "Delivered orders with missing delivery date:",
        df["is_delivered_date_missing"].sum()
    )

    # 5. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(df)}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns after transformation: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nOrders Silver transformation completed!")


if __name__ == "__main__":
    clean_orders()
