
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw")

csv_files = list(DATA_PATH.glob("*.csv"))

print("=" * 60)
print("CLOUDFLOW - DATA QUALITY ANALYSIS")
print("=" * 60)

for file in csv_files:

    df = pd.read_csv(file)

    print(f"\nDataset: {file.name}")
    print("-" * 60)

    # 1. Missing values
    print("\nMissing Values:")
    missing = df.isnull().sum()
    print(missing[missing > 0])

    # 2. Duplicate rows
    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    # 3. Unique values per column
    print("\nUnique Values:")
    print(df.nunique())

    # 4. Dataset dimensions
    print("\nDataset Shape:")
    print(df.shape)

print("\nData quality analysis completed!")
