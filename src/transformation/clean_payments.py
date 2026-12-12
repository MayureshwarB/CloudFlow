
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_payments():
    """Clean and standardise the payments dataset."""

    input_file = BRONZE_DATA_PATH / "olist_order_payments_dataset.parquet"
    output_file = SILVER_DATA_PATH / "payments.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 65)
    print("CLOUDFLOW - PAYMENTS SILVER TRANSFORMATION")
    print("=" * 65)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Standardise ID and category columns
    df["order_id"] = (
        df["order_id"].astype("string").str.strip()
    )

    df["payment_type"] = (
        df["payment_type"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # 2. Convert numeric columns to appropriate data types
    df["payment_sequential"] = pd.to_numeric(
        df["payment_sequential"], errors="coerce"
    ).astype("int64")

    df["payment_installments"] = pd.to_numeric(
        df["payment_installments"], errors="coerce"
    ).astype("int64")

    df["payment_value"] = pd.to_numeric(
        df["payment_value"], errors="coerce"
    )

    # 3. Create data-quality flags
    df["is_zero_installments"] = (
        df["payment_installments"] == 0
    )

    df["is_zero_payment"] = (
        df["payment_value"] == 0
    )

    df["is_undefined_payment_type"] = (
        df["payment_type"] == "not_defined"
    )

    # 4. Validate composite key
    duplicate_keys = df.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()

    # 5. Display quality results
    print("\nData quality results:")
    print("Duplicate composite keys:", duplicate_keys)
    print("Zero installment records:", df["is_zero_installments"].sum())
    print("Zero payment records:", df["is_zero_payment"].sum())
    print(
        "Undefined payment type records:",
        df["is_undefined_payment_type"].sum()
    )

    # 6. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: {len(df)}")
    print(f"Final rows: {len(df)}")
    print(f"Total columns after transformation: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nPayments Silver transformation completed!")


if __name__ == "__main__":
    clean_payments()
