import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

customers = pd.read_csv(DATA_PATH / "olist_customers_dataset.csv")
products = pd.read_csv(DATA_PATH / "olist_products_dataset.csv")
sellers = pd.read_csv(DATA_PATH / "olist_sellers_dataset.csv")

datasets = {
    "CUSTOMERS": (customers, "customer_id"),
    "PRODUCTS": (products, "product_id"),
    "SELLERS": (sellers, "seller_id")
}

print("=" * 65)
print("CLOUDFLOW - DIMENSION KEY VALIDATION")
print("=" * 65)

for name, (df, key) in datasets.items():

    print(f"\n{name}")

    print("Total rows:", len(df))
    print("Unique keys:", df[key].nunique())
    print("Duplicate keys:", df[key].duplicated().sum())
    print("Missing keys:", df[key].isna().sum())

    print("-" * 40)

print("\nValidation completed!")