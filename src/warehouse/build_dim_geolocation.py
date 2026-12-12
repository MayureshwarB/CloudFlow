
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. DEFINE FILE PATHS
# --------------------------------------------------

SILVER_DATA_PATH = Path("data/silver")
GOLD_DIMENSIONS_PATH = Path("data/gold/dimensions")
GOLD_BRIDGE_PATH = Path("data/gold/bridges")

INPUT_FILE = SILVER_DATA_PATH / "geolocation.parquet"

DIMENSION_OUTPUT = GOLD_DIMENSIONS_PATH / "dim_geolocation.parquet"
BRIDGE_OUTPUT = GOLD_BRIDGE_PATH / "bridge_zip_geolocation.parquet"


# --------------------------------------------------
# 2. BUILD GEOLOCATION DIMENSION
# --------------------------------------------------

def build_dim_geolocation():

    print("\nBUILDING GEOLOCATION DIMENSION")
    print("-" * 50)

    # Read cleaned Silver geolocation data
    df = pd.read_parquet(INPUT_FILE)

    print(f"Silver records loaded: {len(df):,}")

    # Required columns
    required_columns = [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state",
        "is_outside_brazil_bounds"
    ]

    # Check whether all required columns exist
    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Keep only the columns needed for this dimension
    dim_geolocation = df[required_columns].copy()

    # Check for missing ZIP prefixes
    if dim_geolocation[
        "geolocation_zip_code_prefix"
    ].isna().any():
        raise ValueError("Missing ZIP prefixes found!")

    # Generate a unique ID for every geographic record
    dim_geolocation.insert(
        0,
        "geolocation_key",
        range(1, len(dim_geolocation) + 1)
    )

    # Validate the generated key
    duplicate_keys = dim_geolocation[
        "geolocation_key"
    ].duplicated().sum()

    missing_keys = dim_geolocation[
        "geolocation_key"
    ].isna().sum()

    if duplicate_keys > 0 or missing_keys > 0:
        raise ValueError("Geolocation key validation failed!")

    # Validate that geographic records are unique
    duplicate_records = dim_geolocation.duplicated(
        subset=required_columns
    ).sum()

    if duplicate_records > 0:
        raise ValueError(
            f"Found {duplicate_records} duplicate geographic records!"
        )

    # Save dimension table
    GOLD_DIMENSIONS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    dim_geolocation.to_parquet(
        DIMENSION_OUTPUT,
        index=False
    )

    print(f"Dimension records: {len(dim_geolocation):,}")
    print(f"Duplicate keys: {duplicate_keys}")
    print(f"Missing keys: {missing_keys}")
    print(f"Duplicate geographic records: {duplicate_records}")
    print(f"Saved to: {DIMENSION_OUTPUT}")

    return dim_geolocation


# --------------------------------------------------
# 3. BUILD ZIP-TO-GEOLOCATION BRIDGE TABLE
# --------------------------------------------------

def build_bridge_zip_geolocation(dim_geolocation):

    print("\nBUILDING ZIP GEOLOCATION BRIDGE")
    print("-" * 50)

    # Select the ZIP prefix and its generated geolocation key
    bridge = dim_geolocation[
        [
            "geolocation_zip_code_prefix",
            "geolocation_key"
        ]
    ].copy()

    # Each combination of ZIP prefix and key must appear once
    bridge = bridge.drop_duplicates()

    # Validate bridge table
    duplicate_relationships = bridge.duplicated(
        subset=[
            "geolocation_zip_code_prefix",
            "geolocation_key"
        ]
    ).sum()

    if duplicate_relationships > 0:
        raise ValueError(
            "Duplicate ZIP-to-geolocation relationships found!"
        )

    # Check that every key in the bridge exists in the dimension
    invalid_keys = ~bridge["geolocation_key"].isin(
        dim_geolocation["geolocation_key"]
    )

    invalid_key_count = invalid_keys.sum()

    if invalid_key_count > 0:
        raise ValueError(
            f"Found {invalid_key_count} invalid geolocation keys!"
        )

    # Save bridge table
    GOLD_BRIDGE_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    bridge.to_parquet(
        BRIDGE_OUTPUT,
        index=False
    )

    # Calculate how many ZIP prefixes have multiple locations
    locations_per_zip = bridge.groupby(
        "geolocation_zip_code_prefix"
    )["geolocation_key"].nunique()

    multiple_location_zips = (
        locations_per_zip > 1
    ).sum()

    print(f"Bridge records: {len(bridge):,}")
    print(
        f"Unique ZIP prefixes: "
        f"{bridge['geolocation_zip_code_prefix'].nunique():,}"
    )
    print(
        f"ZIP prefixes with multiple locations: "
        f"{multiple_location_zips:,}"
    )
    print(
        f"Duplicate relationships: "
        f"{duplicate_relationships}"
    )
    print(f"Invalid geolocation keys: {invalid_key_count}")
    print(f"Saved to: {BRIDGE_OUTPUT}")

    return bridge


# --------------------------------------------------
# 4. VALIDATE BOTH TABLES
# --------------------------------------------------

def validate_geolocation_tables(dim_geolocation, bridge):

    print("\nFINAL GEOLOCATION VALIDATION")
    print("-" * 50)

    # Dimension validation
    dimension_keys_unique = (
        dim_geolocation["geolocation_key"].is_unique
    )

    # Bridge validation
    bridge_keys_valid = bridge["geolocation_key"].isin(
        dim_geolocation["geolocation_key"]
    ).all()

    bridge_zip_count = bridge[
        "geolocation_zip_code_prefix"
    ].nunique()

    dimension_zip_count = dim_geolocation[
        "geolocation_zip_code_prefix"
    ].nunique()

    zip_coverage_valid = (
        bridge_zip_count == dimension_zip_count
    )

    print(f"Dimension keys unique: {dimension_keys_unique}")
    print(f"Bridge keys valid: {bridge_keys_valid}")
    print(f"ZIP prefix coverage valid: {zip_coverage_valid}")

    if not all([
        dimension_keys_unique,
        bridge_keys_valid,
        zip_coverage_valid
    ]):
        raise ValueError(
            "GEOLOCATION VALIDATION FAILED!"
        )

    print("\nGEOLOCATION VALIDATION: PASSED")


# --------------------------------------------------
# 5. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Silver geolocation file not found: {INPUT_FILE}"
        )

    # Build dimension
    dim_geolocation = build_dim_geolocation()

    # Build bridge
    bridge = build_bridge_zip_geolocation(
        dim_geolocation
    )

    # Validate both tables
    validate_geolocation_tables(
        dim_geolocation,
        bridge
    )

    print("\nGEOLOCATION TABLES CREATED SUCCESSFULLY!")
