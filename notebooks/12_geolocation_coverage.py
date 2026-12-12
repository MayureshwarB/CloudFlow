
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

geo = pd.read_csv(DATA_PATH / "olist_geolocation_dataset.csv")
customers = pd.read_csv(DATA_PATH / "olist_customers_dataset.csv")
sellers = pd.read_csv(DATA_PATH / "olist_sellers_dataset.csv")

print("=" * 65)
print("CLOUDFLOW - GEOLOCATION COVERAGE ANALYSIS")
print("=" * 65)

# Extract unique ZIP prefixes from geolocation, customers and sellers

geo_zips = set(geo["geolocation_zip_code_prefix"].unique())
customer_zips = set(customers["customer_zip_code_prefix"].unique())
seller_zips = set(sellers["seller_zip_code_prefix"].unique())

# 1. Customer ZIP coverage

customer_matched = customer_zips.intersection(geo_zips)

print("\n1. CUSTOMER GEOLOCATION COVERAGE")
print("Unique customer ZIP prefixes:", len(customer_zips))
print("ZIP prefixes found in geolocation:", len(customer_matched))
print("ZIP prefixes not found:", len(customer_zips - geo_zips))

# 2. Seller ZIP coverage

seller_matched = seller_zips.intersection(geo_zips)

print("\n2. SELLER GEOLOCATION COVERAGE")
print("Unique seller ZIP prefixes:", len(seller_zips))
print("ZIP prefixes found in geolocation:", len(seller_matched))
print("ZIP prefixes not found:", len(seller_zips - geo_zips))

# 3. Display unmatched ZIP prefixes

print("\n3. CUSTOMER ZIP PREFIXES WITHOUT GEOLOCATION")
print(sorted(customer_zips - geo_zips)[:30])

print("\n4. SELLER ZIP PREFIXES WITHOUT GEOLOCATION")
print(sorted(seller_zips - geo_zips)[:30])

print("\nInvestigation completed!")
