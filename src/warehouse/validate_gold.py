
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. DEFINE FILE PATHS
# --------------------------------------------------

GOLD_PATH = Path("data/gold")
FACTS_PATH = GOLD_PATH / "facts"
DIMENSIONS_PATH = GOLD_PATH / "dimensions"
BRIDGES_PATH = GOLD_PATH / "bridges"


# --------------------------------------------------
# 2. LOAD ALL GOLD TABLES
# --------------------------------------------------

def load_gold_tables():

    print("\nLOADING GOLD TABLES")
    print("-" * 60)

    files = {
        "dim_customers": DIMENSIONS_PATH / "dim_customers.parquet",
        "dim_products": DIMENSIONS_PATH / "dim_products.parquet",
        "dim_sellers": DIMENSIONS_PATH / "dim_sellers.parquet",
        "dim_date": DIMENSIONS_PATH / "dim_date.parquet",
        "dim_geolocation": DIMENSIONS_PATH / "dim_geolocation.parquet",

        "bridge_zip_geolocation": BRIDGES_PATH / "bridge_zip_geolocation.parquet",

        "fact_orders": FACTS_PATH / "fact_orders.parquet",
        "fact_order_items": FACTS_PATH / "fact_order_items.parquet",
        "fact_payments": FACTS_PATH / "fact_payments.parquet",
        "fact_reviews": FACTS_PATH / "fact_reviews.parquet"
    }

    tables = {}

    for name, path in files.items():

        if not path.exists():
            raise FileNotFoundError(
                f"Gold table not found: {path}"
            )

        tables[name] = pd.read_parquet(path)

        print(
            f"{name}: "
            f"{len(tables[name]):,} rows | "
            f"{len(tables[name].columns)} columns"
        )

    return tables


# --------------------------------------------------
# 3. VALIDATE EXPECTED ROW COUNTS
# --------------------------------------------------

def validate_row_counts(tables):

    print("\nROW COUNT VALIDATION")
    print("-" * 60)

    expected_counts = {
        "dim_customers": 99441,
        "dim_products": 32951,
        "dim_sellers": 3095,
        "dim_date": 774,
        "dim_geolocation": 738332,
        "bridge_zip_geolocation": 738332,
        "fact_orders": 99441,
        "fact_order_items": 112650,
        "fact_payments": 103886,
        "fact_reviews": 99224
    }

    for name, expected in expected_counts.items():

        actual = len(tables[name])

        passed = actual == expected

        print(
            f"{name}: {actual:,} / {expected:,} "
            f"{'PASSED' if passed else 'FAILED'}"
        )

        if not passed:
            raise ValueError(
                f"Unexpected row count in {name}!"
            )


# --------------------------------------------------
# 4. VALIDATE UNIQUE KEYS
# --------------------------------------------------

def validate_unique_keys(tables):

    print("\nUNIQUE KEY VALIDATION")
    print("-" * 60)

    key_checks = {
        "dim_customers": ["customer_id"],
        "dim_products": ["product_id"],
        "dim_sellers": ["seller_id"],
        "dim_date": ["date_key"],
        "dim_geolocation": ["geolocation_key"],
        "fact_orders": ["order_id"],
        "fact_order_items": ["order_id", "order_item_id"],
        "fact_payments": ["order_id", "payment_sequential"],
        "fact_reviews": ["order_id", "review_id"],
        "bridge_zip_geolocation": [
            "geolocation_zip_code_prefix",
            "geolocation_key"
        ]
    }

    for name, columns in key_checks.items():

        duplicate_count = tables[name].duplicated(
            subset=columns
        ).sum()

        missing_count = tables[name][columns].isna().any(axis=1).sum()

        passed = (
            duplicate_count == 0
            and missing_count == 0
        )

        print(
            f"{name}: "
            f"Duplicates={duplicate_count}, "
            f"Missing keys={missing_count} "
            f"{'PASSED' if passed else 'FAILED'}"
        )

        if not passed:
            raise ValueError(
                f"Key validation failed for {name}!"
            )


# --------------------------------------------------
# 5. VALIDATE FACT TABLE RELATIONSHIPS
# --------------------------------------------------

def validate_fact_relationships(tables):

    print("\nFACT TABLE RELATIONSHIP VALIDATION")
    print("-" * 60)

    # Orders -> Customers
    invalid_customers = ~tables["fact_orders"][
        "customer_id"
    ].isin(tables["dim_customers"]["customer_id"])

    # Orders -> Date
    purchase_date_keys = tables["fact_orders"][
        "purchase_date_key"
    ].dropna()

    invalid_dates = ~purchase_date_keys.isin(
        tables["dim_date"]["date_key"]
    )

    # Order items -> Orders
    invalid_item_orders = ~tables["fact_order_items"][
        "order_id"
    ].isin(tables["fact_orders"]["order_id"])

    # Order items -> Products
    invalid_item_products = ~tables["fact_order_items"][
        "product_id"
    ].isin(tables["dim_products"]["product_id"])

    # Order items -> Sellers
    invalid_item_sellers = ~tables["fact_order_items"][
        "seller_id"
    ].isin(tables["dim_sellers"]["seller_id"])

    # Payments -> Orders
    invalid_payment_orders = ~tables["fact_payments"][
        "order_id"
    ].isin(tables["fact_orders"]["order_id"])

    # Reviews -> Orders
    invalid_review_orders = ~tables["fact_reviews"][
        "order_id"
    ].isin(tables["fact_orders"]["order_id"])

    checks = {
        "Orders -> Customers": invalid_customers.sum(),
        "Orders -> Date": invalid_dates.sum(),
        "Order Items -> Orders": invalid_item_orders.sum(),
        "Order Items -> Products": invalid_item_products.sum(),
        "Order Items -> Sellers": invalid_item_sellers.sum(),
        "Payments -> Orders": invalid_payment_orders.sum(),
        "Reviews -> Orders": invalid_review_orders.sum()
    }

    for relationship, invalid_count in checks.items():

        passed = invalid_count == 0

        print(
            f"{relationship}: "
            f"Invalid records={invalid_count} "
            f"{'PASSED' if passed else 'FAILED'}"
        )

        if not passed:
            raise ValueError(
                f"Relationship validation failed: {relationship}"
            )


# --------------------------------------------------
# 6. VALIDATE GEOLOCATION BRIDGE
# --------------------------------------------------

def validate_geolocation_bridge(tables):

    print("\nGEOLOCATION BRIDGE VALIDATION")
    print("-" * 60)

    dimension = tables["dim_geolocation"]
    bridge = tables["bridge_zip_geolocation"]

    # Every bridge key must exist in the dimension
    invalid_keys = ~bridge["geolocation_key"].isin(
        dimension["geolocation_key"]
    )

    # Every ZIP prefix in the dimension must exist in the bridge
    dimension_zips = set(
        dimension["geolocation_zip_code_prefix"]
    )

    bridge_zips = set(
        bridge["geolocation_zip_code_prefix"]
    )

    missing_zips = dimension_zips - bridge_zips

    # Check whether bridge ZIP and key combinations
    # correctly match the dimension records
    dimension_relationships = dimension[
        [
            "geolocation_zip_code_prefix",
            "geolocation_key"
        ]
    ]

    bridge_relationships = bridge[
        [
            "geolocation_zip_code_prefix",
            "geolocation_key"
        ]
    ]

    unmatched_relationships = bridge_relationships.merge(
        dimension_relationships.drop_duplicates(),
        on=[
            "geolocation_zip_code_prefix",
            "geolocation_key"
        ],
        how="left",
        indicator=True
    )

    invalid_relationships = (
        unmatched_relationships["_merge"] == "left_only"
    ).sum()

    print(f"Invalid geolocation keys: {invalid_keys.sum()}")
    print(f"ZIP prefixes missing from bridge: {len(missing_zips)}")
    print(f"Invalid ZIP-key relationships: {invalid_relationships}")

    if (
        invalid_keys.sum() > 0
        or len(missing_zips) > 0
        or invalid_relationships > 0
    ):
        raise ValueError(
            "Geolocation bridge validation failed!"
        )

    print("Geolocation bridge: PASSED")


# --------------------------------------------------
# 7. RUN ALL VALIDATIONS
# --------------------------------------------------

def main():

    print("\n" + "=" * 60)
    print("CLOUDFLOW GOLD LAYER VALIDATION")
    print("=" * 60)

    tables = load_gold_tables()

    validate_row_counts(tables)

    validate_unique_keys(tables)

    validate_fact_relationships(tables)

    validate_geolocation_bridge(tables)

    print("\n" + "=" * 60)
    print("GOLD LAYER VALIDATION: PASSED")
    print("=" * 60)

    print("\nAll 10 Gold tables passed validation.")


# --------------------------------------------------
# 8. EXECUTE
# --------------------------------------------------

if __name__ == "__main__":
    main()
