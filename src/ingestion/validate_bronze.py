
import pandas as pd
from pathlib import Path

BRONZE_DATA_PATH = Path("data/bronze")

print("=" * 65)
print("CLOUDFLOW - BRONZE DATA VALIDATION")
print("=" * 65)

parquet_files = list(BRONZE_DATA_PATH.glob("*.parquet"))

print(f"\nFound {len(parquet_files)} Parquet files.\n")

for parquet_file in sorted(parquet_files):

    df = pd.read_parquet(parquet_file)

    print("-" * 65)
    print(f"Dataset: {parquet_file.name}")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
    print("\nColumn data types:")
    print(df.dtypes.to_string())

print("\nBronze validation completed!")
