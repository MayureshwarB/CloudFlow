
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

SILVER_DATA_PATH = Path("data/silver")
GOLD_DIMENSIONS_PATH = Path("data/gold/dimensions")
GOLD_FACTS_PATH = Path("data/gold/facts")

ITEMS_INPUT = SILVER_DATA_PATH / "order_items.parquet"
ORDERS_INPUT = GOLD_FACTS_PATH / "fact_orders.parquet"
PRODUCTS_INPUT = GOLD_DIMENSIONS_PATH / "dim_products.parquet"
SELLERS_INPUT = GOLD_DIMENSIONS_PATH / "dim_sellers.parquet"

OUTPUT_FILE = GOLD_FACTS_PATH / "fact_order_items.parquet"


# --------------------------------------------------
# 2. BUILD FACT ORDER ITEMS
# --------------------------------------------------

def build_fact_order_items():

    print("\nBUILDING FACT ORDER ITEMS")
    print("-" * 50)

    # Read Silver order items and Gold tables
    items = pd.read_parquet(ITEMS_INPUT)
    orders = pd.read_parquet(ORDERS_INPUT)
    products = pd.read_parquet(PRODUCTS_INPUT)
    sellers = pd.read_parquet(SELLERS_INPUT)

    print(f"Silver order items loaded: {len(items):,}")

    # Required columns
    required_columns = [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
        "is_zero_freight"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in items.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # --------------------------------------------------
    # 3. VALIDATE GRAIN AND COMPOSITE KEY
    # --------------------------------------------------

    duplicate_items = items.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()

    missing_order_ids = items["order_id"].isna().sum()
    missing_item_ids = items["order_item_id"].isna().sum()

    print(f"Duplicate order-item keys: {duplicate_items}")
    print(f"Missing order IDs: {missing_order_ids}")
    print(f"Missing item IDs: {missing_item_ids}")

    if (
        duplicate_items > 0
        or missing_order_ids > 0
        or missing_item_ids > 0
    ):
        raise ValueError("Order-item grain validation failed!")

    # --------------------------------------------------
    # 4. VALIDATE ORDER RELATIONSHIP
    # --------------------------------------------------

    invalid_orders = ~items["order_id"].isin(
        orders["order_id"]
    )

    invalid_order_count = invalid_orders.sum()

    print(f"Order items with invalid order IDs: {invalid_order_count}")

    if invalid_order_count > 0:
        raise ValueError("Invalid order relationship found!")

    # --------------------------------------------------
    # 5. VALIDATE PRODUCT RELATIONSHIP
    # --------------------------------------------------

    invalid_products = ~items["product_id"].isin(
        products["product_id"]
    )

    invalid_product_count = invalid_products.sum()

    print(f"Order items with invalid product IDs: {invalid_product_count}")

    if invalid_product_count > 0:
        raise ValueError("Invalid product relationship found!")

    # --------------------------------------------------
    # 6. VALIDATE SELLER RELATIONSHIP
    # --------------------------------------------------

    invalid_sellers = ~items["seller_id"].isin(
        sellers["seller_id"]
    )

    invalid_seller_count = invalid_sellers.sum()

    print(f"Order items with invalid seller IDs: {invalid_seller_count}")

    if invalid_seller_count > 0:
        raise ValueError("Invalid seller relationship found!")

    # --------------------------------------------------
    # 7. CREATE FACT TABLE
    # --------------------------------------------------

    fact_order_items = items[
        [
            "order_id",
            "order_item_id",
            "product_id",
            "seller_id",
            "shipping_limit_date",
            "price",
            "freight_value",
            "is_zero_freight"
        ]
    ].copy()

    # --------------------------------------------------
    # 8. FINAL VALIDATION
    # --------------------------------------------------

    duplicate_fact_keys = fact_order_items.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()

    missing_product_ids = fact_order_items["product_id"].isna().sum()
    missing_seller_ids = fact_order_items["seller_id"].isna().sum()

    print("\nFINAL FACT ORDER ITEMS VALIDATION")
    print("-" * 50)

    print(f"Final rows: {len(fact_order_items):,}")
    print(f"Final columns: {len(fact_order_items.columns)}")
    print(f"Duplicate composite keys: {duplicate_fact_keys}")
    print(f"Missing product IDs: {missing_product_ids}")
    print(f"Missing seller IDs: {missing_seller_ids}")

    if (
        duplicate_fact_keys > 0
        or missing_product_ids > 0
        or missing_seller_ids > 0
    ):
        raise ValueError("Final fact table validation failed!")

    # --------------------------------------------------
    # 9. SAVE GOLD FACT TABLE
    # --------------------------------------------------

    GOLD_FACTS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    fact_order_items.to_parquet(
        OUTPUT_FILE,
        index=False
    )

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nFACT ORDER ITEMS CREATED SUCCESSFULLY!")

    return fact_order_items


# --------------------------------------------------
# 10. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    required_files = [
        ITEMS_INPUT,
        ORDERS_INPUT,
        PRODUCTS_INPUT,
        SELLERS_INPUT
    ]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

    build_fact_order_items()
