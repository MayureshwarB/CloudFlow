
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")
SILVER_DATA_PATH = Path("data/silver")


def clean_geolocation():
    """Clean and standardise the geolocation dataset."""

    input_file = (
        BRONZE_DATA_PATH / "olist_geolocation_dataset.parquet"
    )

    output_file = SILVER_DATA_PATH / "geolocation.parquet"

    df = pd.read_parquet(input_file)

    print("=" * 70)
    print("CLOUDFLOW - GEOLOCATION SILVER TRANSFORMATION")
    print("=" * 70)

    print(f"\nOriginal row count: {len(df)}")

    # 1. Remove exact duplicate records
    df = df.drop_duplicates().copy()

    print(f"Rows after exact deduplication: {len(df)}")

    # 2. Standardise ZIP code prefixes
    df["geolocation_zip_code_prefix"] = (
        df["geolocation_zip_code_prefix"]
        .astype("int64")
        .astype("string")
        .str.zfill(5)
    )

    # 3. Convert coordinates to numeric types
    df["geolocation_lat"] = pd.to_numeric(
        df["geolocation_lat"],
        errors="coerce"
    )

    df["geolocation_lng"] = pd.to_numeric(
        df["geolocation_lng"],
        errors="coerce"
    )

    # 4. Standardise city names
    df["geolocation_city"] = (
        df["geolocation_city"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # 5. Standardise state codes
    df["geolocation_state"] = (
        df["geolocation_state"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # 6. Create geographic quality flag
    df["is_outside_brazil_bounds"] = (
        ~df["geolocation_lat"].between(-34, 6)
        | ~df["geolocation_lng"].between(-75, -30)
    )

    # 7. Validate distinct geolocation records
    duplicate_records = df.duplicated(
        subset=[
            "geolocation_zip_code_prefix",
            "geolocation_lat",
            "geolocation_lng",
            "geolocation_city",
            "geolocation_state"
        ]
    ).sum()

    # 8. Display quality results
    print("\nData quality results:")
    print("Remaining exact duplicates:", duplicate_records)

    print(
        "Records outside Brazil bounds:",
        df["is_outside_brazil_bounds"].sum()
    )

    print(
        "Unique ZIP prefixes:",
        df["geolocation_zip_code_prefix"].nunique()
    )

    print(
        "Unique coordinates:",
        df[["geolocation_lat", "geolocation_lng"]]
        .drop_duplicates().shape[0]
    )

    # 9. Save Silver dataset
    df.to_parquet(output_file, index=False)

    print(f"\nOriginal rows: 1000163")
    print(f"Final rows: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Saved to: {output_file}")

    print("\nGeolocation Silver transformation completed!")


if __name__ == "__main__":
    clean_geolocation()
