
import pandas as pd
from pathlib import Path

SILVER_DATA_PATH = Path("data/silver")

file_path = SILVER_DATA_PATH / "customers.parquet"

df = pd.read_parquet(file_path)

print("=" * 55)
print("CLOUDFLOW - SILVER DATA VALIDATION")
print("=" * 55)

print(f"\nFile exists: {file_path.exists()}")
print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")

print("\nMissing values:")
print(df.isnull().sum())

print("\nSample cleaned records:")
print(df.head())

print("\nSilver validation completed!")
