import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

geo = pd.read_csv(
    DATA_PATH / "olist_geolocation_dataset.csv"
)

print("=" * 65)
print("CLOUDFLOW - GEOLOCATION CONFLICT INVESTIGATION")
print("=" * 65)

# 1. Find ZIP prefixes associated with multiple states

state_counts = (
    geo.groupby("geolocation_zip_code_prefix")
    ["geolocation_state"]
    .nunique()
)

conflicting_zips = state_counts[
    state_counts > 1
].index

print("\n1. ZIP PREFIXES ASSOCIATED WITH MULTIPLE STATES")

print("Number of conflicting ZIP prefixes:",
      len(conflicting_zips))

# 2. Display their state combinations

conflict_data = geo[
    geo["geolocation_zip_code_prefix"].isin(conflicting_zips)
]

print("\n2. CONFLICTING ZIP PREFIX DETAILS")

print(
    conflict_data.groupby("geolocation_zip_code_prefix")
    ["geolocation_state"]
    .unique()
    .to_string()
)

# 3. Inspect city variations

print("\n3. CITY VARIATIONS FOR CONFLICTING ZIP PREFIXES")

print(
    conflict_data.groupby("geolocation_zip_code_prefix")
    ["geolocation_city"]
    .nunique()
    .to_string()
)

# 4. Show sample records

print("\n4. SAMPLE CONFLICTING RECORDS")

print(
    conflict_data.sort_values(
        "geolocation_zip_code_prefix"
    ).head(20).to_string(index=False)
)

print("\nInvestigation completed!")