
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. DEFINE FILE PATHS
# --------------------------------------------------

SILVER_DATA_PATH = Path("data/silver")
GOLD_DIMENSIONS_PATH = Path("data/gold/dimensions")
GOLD_FACTS_PATH = Path("data/gold/facts")

ORDERS_INPUT = SILVER_DATA_PATH / "orders.parquet"
CUSTOMERS_INPUT = GOLD_DIMENSIONS_PATH / "dim_customers.parquet"
DATE_INPUT = GOLD_DIMENSIONS_PATH / "dim_date.parquet"

OUTPUT_FILE = GOLD_FACTS_PATH / "fact_orders.parquet"


# --------------------------------------------------
# 2. BUILD FACT ORDERS
# --------------------------------------------------

def build_fact_orders():

    print("\nBUILDING FACT ORDERS")
    print("-" * 50)

    # Read the Silver orders and Gold dimensions
    orders = pd.read_parquet(ORDERS_INPUT)
    customers = pd.read_parquet(CUSTOMERS_INPUT)
    dates = pd.read_parquet(DATE_INPUT)

    print(f"Silver orders loaded: {len(orders):,}")

    # Required source columns
    required_columns = [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "is_carrier_date_before_purchase",
        "is_delivered_date_missing"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in orders.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required order columns: {missing_columns}"
        )

    # --------------------------------------------------
    # 3. VALIDATE ORDER GRAIN
    # --------------------------------------------------

    # Each order_id must represent exactly one order
    duplicate_orders = orders["order_id"].duplicated().sum()

    missing_order_ids = orders["order_id"].isna().sum()

    print(f"Duplicate order IDs: {duplicate_orders}")
    print(f"Missing order IDs: {missing_order_ids}")

    if duplicate_orders > 0 or missing_order_ids > 0:
        raise ValueError("Order ID validation failed!")

    # --------------------------------------------------
    # 4. VALIDATE CUSTOMER RELATIONSHIP
    # --------------------------------------------------

    # Every order must refer to an existing customer
    invalid_customers = ~orders["customer_id"].isin(
        customers["customer_id"]
    )

    invalid_customer_count = invalid_customers.sum()

    print(f"Orders with invalid customer IDs: {invalid_customer_count}")

    if invalid_customer_count > 0:
        raise ValueError("Customer relationship validation failed!")

    # --------------------------------------------------
    # 5. CREATE PURCHASE DATE KEY
    # --------------------------------------------------

    # Convert purchase timestamp to datetime
    orders["order_purchase_timestamp"] = pd.to_datetime(
        orders["order_purchase_timestamp"],
        errors="coerce"
    )

    # Extract YYYYMMDD from the purchase timestamp
    orders["purchase_date_key"] = (
        orders["order_purchase_timestamp"]
        .dt.strftime("%Y%m%d")
    )

    # Convert date keys to nullable integers
    orders["purchase_date_key"] = pd.to_numeric(
        orders["purchase_date_key"],
        errors="coerce"
    ).astype("Int64")

    # Validate purchase date keys against dim_date
    valid_date_keys = set(dates["date_key"])

    invalid_dates = (
        orders["purchase_date_key"].notna()
        & ~orders["purchase_date_key"].isin(valid_date_keys)
    )

    invalid_date_count = invalid_dates.sum()

    print(f"Invalid purchase date keys: {invalid_date_count}")

    if invalid_date_count > 0:
        raise ValueError("Purchase date relationship validation failed!")

    # --------------------------------------------------
    # 6. SELECT FACT TABLE COLUMNS
    # --------------------------------------------------

    fact_orders = orders[
        [
            "order_id",
            "customer_id",
            "purchase_date_key",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "is_carrier_date_before_purchase",
            "is_delivered_date_missing"
        ]
    ].copy()

    # --------------------------------------------------
    # 7. FINAL VALIDATION
    # --------------------------------------------------

    duplicate_fact_orders = (
        fact_orders["order_id"].duplicated().sum()
    )

    missing_fact_order_ids = (
        fact_orders["order_id"].isna().sum()
    )

    missing_customer_ids = (
        fact_orders["customer_id"].isna().sum()
    )

    print("\nFINAL FACT ORDERS VALIDATION")
    print("-" * 50)

    print(f"Final rows: {len(fact_orders):,}")
    print(f"Final columns: {len(fact_orders.columns)}")
    print(f"Duplicate order IDs: {duplicate_fact_orders}")
    print(f"Missing order IDs: {missing_fact_order_ids}")
    print(f"Missing customer IDs: {missing_customer_ids}")

    if (
        duplicate_fact_orders > 0
        or missing_fact_order_ids > 0
        or missing_customer_ids > 0
    ):
        raise ValueError("Final fact table validation failed!")

    # --------------------------------------------------
    # 8. SAVE GOLD FACT TABLE
    # --------------------------------------------------

    GOLD_FACTS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    fact_orders.to_parquet(
        OUTPUT_FILE,
        index=False
    )

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nFACT ORDERS CREATED SUCCESSFULLY!")

    return fact_orders


# --------------------------------------------------
# 9. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    required_files = [
        ORDERS_INPUT,
        CUSTOMERS_INPUT,
        DATE_INPUT
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

    build_fact_orders()
