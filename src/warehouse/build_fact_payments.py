
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

SILVER_DATA_PATH = Path("data/silver")
GOLD_FACTS_PATH = Path("data/gold/facts")

PAYMENTS_INPUT = SILVER_DATA_PATH / "payments.parquet"
ORDERS_INPUT = GOLD_FACTS_PATH / "fact_orders.parquet"

OUTPUT_FILE = GOLD_FACTS_PATH / "fact_payments.parquet"


# --------------------------------------------------
# 2. BUILD FACT PAYMENTS
# --------------------------------------------------

def build_fact_payments():

    print("\nBUILDING FACT PAYMENTS")
    print("-" * 50)

    payments = pd.read_parquet(PAYMENTS_INPUT)
    orders = pd.read_parquet(ORDERS_INPUT)

    print(f"Silver payment records loaded: {len(payments):,}")

    # Required columns
    required_columns = [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
        "is_zero_installments",
        "is_zero_payment",
        "is_undefined_payment_type"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in payments.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # --------------------------------------------------
    # 3. VALIDATE PAYMENT GRAIN
    # --------------------------------------------------

    # One row represents one payment within an order
    duplicate_keys = payments.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()

    missing_order_ids = payments["order_id"].isna().sum()
    missing_sequential_ids = payments[
        "payment_sequential"
    ].isna().sum()

    print(f"Duplicate payment keys: {duplicate_keys}")
    print(f"Missing order IDs: {missing_order_ids}")
    print(f"Missing payment sequential IDs: {missing_sequential_ids}")

    if (
        duplicate_keys > 0
        or missing_order_ids > 0
        or missing_sequential_ids > 0
    ):
        raise ValueError("Payment grain validation failed!")

    # --------------------------------------------------
    # 4. VALIDATE ORDER RELATIONSHIP
    # --------------------------------------------------

    invalid_orders = ~payments["order_id"].isin(
        orders["order_id"]
    )

    invalid_order_count = invalid_orders.sum()

    print(f"Payments with invalid order IDs: {invalid_order_count}")

    if invalid_order_count > 0:
        raise ValueError("Invalid order relationship found!")

    # --------------------------------------------------
    # 5. CREATE FACT TABLE
    # --------------------------------------------------

    fact_payments = payments[
        [
            "order_id",
            "payment_sequential",
            "payment_type",
            "payment_installments",
            "payment_value",
            "is_zero_installments",
            "is_zero_payment",
            "is_undefined_payment_type"
        ]
    ].copy()

    # --------------------------------------------------
    # 6. FINAL VALIDATION
    # --------------------------------------------------

    duplicate_fact_keys = fact_payments.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()

    missing_payment_values = (
        fact_payments["payment_value"].isna().sum()
    )

    print("\nFINAL FACT PAYMENTS VALIDATION")
    print("-" * 50)

    print(f"Final rows: {len(fact_payments):,}")
    print(f"Final columns: {len(fact_payments.columns)}")
    print(f"Duplicate payment keys: {duplicate_fact_keys}")
    print(f"Missing payment values: {missing_payment_values}")

    if duplicate_fact_keys > 0:
        raise ValueError("Final payment key validation failed!")

    # --------------------------------------------------
    # 7. SAVE GOLD FACT TABLE
    # --------------------------------------------------

    GOLD_FACTS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    fact_payments.to_parquet(
        OUTPUT_FILE,
        index=False
    )

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nFACT PAYMENTS CREATED SUCCESSFULLY!")

    return fact_payments


# --------------------------------------------------
# 8. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    required_files = [
        PAYMENTS_INPUT,
        ORDERS_INPUT
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

    build_fact_payments()
