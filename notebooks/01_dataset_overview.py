
import pandas as pd
from pathlib import Path

# Define the location of raw datasets
DATA_PATH = Path("data/raw")

# Find all CSV files
csv_files = list(DATA_PATH.glob("*.csv"))

print("=" * 60)
print("CLOUDFLOW - DATASET OVERVIEW")
print("=" * 60)

# Inspect each dataset
for file in csv_files:

    print(f"\nDataset: {file.name}")

    # Read CSV
    df = pd.read_csv(file)

    # Display basic information
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")
    print(f"Memory Usage: {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")

    print("\nColumn Names:")
    print(list(df.columns))

    print("\nData Types:")
    print(df.dtypes)

    print("-" * 60)
