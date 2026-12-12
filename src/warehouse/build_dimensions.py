
import pandas as pd
from pathlib import Path

# Project directories
SILVER_DATA_PATH = Path("data/silver")
GOLD_DIMENSIONS_PATH = Path("data/gold/dimensions")


# ============================================================
# 1. BUILD CUSTOMER DIMENSION
# ============================================================

def build_dim_customers():

    print("\n" + "=" * 65)
    print("CLOUDFLOW - BUILDING CUSTOMER DIMENSION")
    print("=" * 65)

    df = pd.read_parquet(
        SILVER_DATA_PATH / "customers.parquet"
    )

    dim_customers = df[
        [
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state"
        ]
    ].copy()

    duplicate_ids = dim_customers["customer_id"].duplicated().sum()
    missing_ids = dim_customers["customer_id"].isna().sum()

    print("\nSource rows:", len(df))
    print("Duplicate customer IDs:", duplicate_ids)
    print("Missing customer IDs:", missing_ids)

    output_file = (
        GOLD_DIMENSIONS_PATH / "dim_customers.parquet"
    )

    dim_customers.to_parquet(output_file, index=False)

    print("Final rows:", len(dim_customers))
    print("Saved to:", output_file)
    print("Customer dimension created successfully!")


# ============================================================
# 2. BUILD PRODUCT DIMENSION
# ============================================================

def build_dim_products():

    print("\n" + "=" * 65)
    print("CLOUDFLOW - BUILDING PRODUCT DIMENSION")
    print("=" * 65)

    products = pd.read_parquet(
        SILVER_DATA_PATH / "products.parquet"
    )

    translations = pd.read_parquet(
        SILVER_DATA_PATH / "category_translation.parquet"
    )

    print("\nSource product rows:", len(products))

    dim_products = products.merge(
        translations,
        on="product_category_name",
        how="left",
        validate="many_to_one"
    )

    dim_products = dim_products[
        [
            "product_id",
            "product_category_name",
            "product_category_name_english",
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
            "is_category_missing",
            "is_weight_zero",
            "has_missing_dimensions"
        ]
    ].copy()

    duplicate_ids = dim_products["product_id"].duplicated().sum()
    missing_ids = dim_products["product_id"].isna().sum()

    missing_translations = (
        dim_products["product_category_name"].notna()
        & dim_products["product_category_name_english"].isna()
    ).sum()

    unmapped_categories = dim_products.loc[
        dim_products["product_category_name"].notna()
        & dim_products["product_category_name_english"].isna(),
        "product_category_name"
    ].unique()

    print("\nDimension validation:")
    print("Duplicate product IDs:", duplicate_ids)
    print("Missing product IDs:", missing_ids)
    print("Products without English translations:", missing_translations)

    print("\nDistinct unmapped categories:")
    print(sorted(unmapped_categories))
    print("Number of unmapped categories:", len(unmapped_categories))

    print(
        "Products with missing categories:",
        dim_products["is_category_missing"].sum()
    )

    output_file = (
        GOLD_DIMENSIONS_PATH / "dim_products.parquet"
    )

    dim_products.to_parquet(output_file, index=False)

    print("\nFinal rows:", len(dim_products))
    print("Total columns:", len(dim_products.columns))
    print("Saved to:", output_file)
    print("Product dimension created successfully!")


# ============================================================
# 3. BUILD SELLER DIMENSION
# ============================================================

def build_dim_sellers():

    print("\n" + "=" * 65)
    print("CLOUDFLOW - BUILDING SELLER DIMENSION")
    print("=" * 65)

    df = pd.read_parquet(
        SILVER_DATA_PATH / "sellers.parquet"
    )

    dim_sellers = df[
        [
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
            "is_valid_zip_prefix"
        ]
    ].copy()

    duplicate_ids = dim_sellers["seller_id"].duplicated().sum()
    missing_ids = dim_sellers["seller_id"].isna().sum()

    invalid_zip = (
        ~dim_sellers["is_valid_zip_prefix"]
    ).sum()

    print("\nSource rows:", len(df))
    print("Duplicate seller IDs:", duplicate_ids)
    print("Missing seller IDs:", missing_ids)
    print("Invalid ZIP prefixes:", invalid_zip)

    output_file = (
        GOLD_DIMENSIONS_PATH / "dim_sellers.parquet"
    )

    dim_sellers.to_parquet(output_file, index=False)

    print("\nFinal rows:", len(dim_sellers))
    print("Total columns:", len(dim_sellers.columns))
    print("Saved to:", output_file)
    print("Seller dimension created successfully!")


# ============================================================
# 4. BUILD DATE DIMENSION
# ============================================================

def build_dim_date():

    print("\n" + "=" * 65)
    print("CLOUDFLOW - BUILDING DATE DIMENSION")
    print("=" * 65)

    # Read Silver orders dataset
    orders = pd.read_parquet(
        SILVER_DATA_PATH / "orders.parquet",
        columns=["order_purchase_timestamp"]
    )

    # Convert purchase timestamps to datetime
    orders["order_purchase_timestamp"] = pd.to_datetime(
        orders["order_purchase_timestamp"],
        errors="coerce"
    )

    # Extract earliest and latest purchase dates
    earliest_date = orders[
        "order_purchase_timestamp"
    ].min().normalize()

    latest_date = orders[
        "order_purchase_timestamp"
    ].max().normalize()

    print("\nEarliest purchase date:", earliest_date.date())
    print("Latest purchase date:", latest_date.date())

    # Generate continuous calendar dates
    date_range = pd.date_range(
        start=earliest_date,
        end=latest_date,
        freq="D"
    )

    dim_date = pd.DataFrame({
        "full_date": date_range
    })

    # Generate date attributes
    dim_date["date_key"] = (
        dim_date["full_date"].dt.strftime("%Y%m%d").astype("int64")
    )

    dim_date["year"] = dim_date["full_date"].dt.year

    dim_date["quarter"] = (
        dim_date["full_date"].dt.quarter
    )

    dim_date["month"] = (
        dim_date["full_date"].dt.month
    )

    dim_date["month_name"] = (
        dim_date["full_date"].dt.month_name()
    )

    dim_date["week"] = (
        dim_date["full_date"].dt.isocalendar().week.astype("int64")
    )

    dim_date["day"] = (
        dim_date["full_date"].dt.day
    )

    dim_date["day_name"] = (
        dim_date["full_date"].dt.day_name()
    )

    dim_date["is_weekend"] = (
        dim_date["full_date"].dt.dayofweek >= 5
    )

    # Validate date dimension
    duplicate_dates = dim_date["date_key"].duplicated().sum()

    print("\nDate dimension validation:")
    print("Duplicate date keys:", duplicate_dates)
    print("Missing date keys:", dim_date["date_key"].isna().sum())
    print("Total calendar dates:", len(dim_date))

    # Save Gold date dimension
    output_file = (
        GOLD_DIMENSIONS_PATH / "dim_date.parquet"
    )

    dim_date.to_parquet(output_file, index=False)

    print("\nFinal rows:", len(dim_date))
    print("Total columns:", len(dim_date.columns))
    print("Saved to:", output_file)

    print("\nDate dimension created successfully!")


# ============================================================
# 5. EXECUTE ALL DIMENSION BUILDERS
# ============================================================

if __name__ == "__main__":

    build_dim_customers()
    build_dim_products()
    build_dim_sellers()
    build_dim_date()
