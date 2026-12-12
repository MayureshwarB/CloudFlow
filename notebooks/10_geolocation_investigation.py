import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

geo = pd.read_csv(
    DATA_PATH / "olist_geolocation_dataset.csv"
)

print("=" * 65)
print("CLOUDFLOW - GEOLOCATION INVESTIGATION")
print("=" * 65)

# 1. Basic information

print("\n1. BASIC INFORMATION")

print("Total rows:", len(geo))
print(
    "Unique ZIP prefixes:",
    geo["geolocation_zip_code_prefix"].nunique()
)

# 2. Number of records per ZIP prefix

print("\n2. RECORDS PER ZIP PREFIX")

zip_counts = (
    geo.groupby("geolocation_zip_code_prefix")
    .size()
)

print("ZIP prefixes with 1 record:", (zip_counts == 1).sum())
print("ZIP prefixes with multiple records:", (zip_counts > 1).sum())
print("Maximum records for one ZIP prefix:", zip_counts.max())

# 3. Unique coordinates per ZIP prefix

print("\n3. UNIQUE COORDINATES PER ZIP PREFIX")

coordinate_counts = (
    geo.groupby("geolocation_zip_code_prefix")
    [["geolocation_lat", "geolocation_lng"]]
    .apply(lambda x: x.drop_duplicates().shape[0])
)

print("ZIP prefixes with multiple coordinates:",
      (coordinate_counts > 1).sum())

print("Maximum unique coordinates for one ZIP prefix:",
      coordinate_counts.max())

# 4. City and state variations

print("\n4. CITY AND STATE VARIATIONS")

city_counts = (
    geo.groupby("geolocation_zip_code_prefix")
    ["geolocation_city"]
    .nunique()
)

state_counts = (
    geo.groupby("geolocation_zip_code_prefix")
    ["geolocation_state"]
    .nunique()
)

print("ZIP prefixes with multiple cities:",
      (city_counts > 1).sum())

print("ZIP prefixes with multiple states:",
      (state_counts > 1).sum())

# 5. Missing values

print("\n5. MISSING VALUES")

print(geo.isnull().sum())

print("\nInvestigation completed!")