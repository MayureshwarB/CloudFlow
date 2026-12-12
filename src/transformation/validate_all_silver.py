
import pandas as pd
from pathlib import Path

SILVER_DATA_PATH = Path("data/silver")

EXPECTED_ROWS = {
    "customers": 99441,
    "orders": 99441,
    "order_items": 112650,
    "payments": 103886,
    "reviews": 99224,
    "products": 32951,
    "sellers": 3095,
    "geolocation": 738332,
    "category_translation": 71
}


def validate_all_silver():
    """Validate all nine Silver datasets."""

    print("=" * 75)
    print("CLOUDFLOW - COMPLETE SILVER LAYER VALIDATION")
    print("=" * 75)

    all_passed = True

    for dataset, expected_rows in EXPECTED_ROWS.items():

        file_path = SILVER_DATA_PATH / f"{dataset}.parquet"

        print(f"\n{'-' * 65}")
        print(f"Dataset: {dataset}")

        # 1. Check whether file exists
        if not file_path.exists():
            print("FAILED: File does not exist!")
            all_passed = False
            continue

        # 2. Read Parquet file
        df = pd.read_parquet(file_path)

        # 3. Validate row count
        row_check = len(df) == expected_rows

        # 4. Check missing values
        missing_values = df.isnull().sum().sum()

        # 5. Display results
        print("File exists: YES")
        print(f"Rows: {len(df)}")
        print(f"Expected rows: {expected_rows}")
        print(f"Columns: {len(df.columns)}")
        print(f"Row count check: {'PASS' if row_check else 'FAIL'}")
        print(f"Missing values: {missing_values}")

        if not row_check:
            all_passed = False

    # 6. Validate important primary and composite keys
    print(f"\n{'=' * 75}")
    print("KEY VALIDATION")
    print("=" * 75)

    key_checks = {
        "customers": (["customer_id"], "customers.parquet"),
        "orders": (["order_id"], "orders.parquet"),
        "order_items": (
            ["order_id", "order_item_id"],
            "order_items.parquet"
        ),
        "payments": (
            ["order_id", "payment_sequential"],
            "payments.parquet"
        ),
        "reviews": (
            ["order_id", "review_id"],
            "reviews.parquet"
        ),
        "products": (["product_id"], "products.parquet"),
        "sellers": (["seller_id"], "sellers.parquet"),
        "category_translation": (
            ["product_category_name"],
            "category_translation.parquet"
        )
    }

    for dataset, (key_columns, filename) in key_checks.items():

        df = pd.read_parquet(SILVER_DATA_PATH / filename)

        duplicate_keys = df.duplicated(
            subset=key_columns
        ).sum()

        print(
            f"{dataset}: duplicate keys = {duplicate_keys}"
        )

        if duplicate_keys > 0:
            all_passed = False

    # 7. Final result
    print(f"\n{'=' * 75}")

    if all_passed:
        print("SILVER LAYER VALIDATION: PASSED")
    else:
        print("SILVER LAYER VALIDATION: ISSUES FOUND")

    print("=" * 75)


if __name__ == "__main__":
    validate_all_silver()
