
import pandas as pd
from pathlib import Path

# Define project directories
RAW_DATA_PATH = Path("data/raw")
BRONZE_DATA_PATH = Path("data/bronze")


def ingest_csv_to_bronze():
    """Read raw CSV files and save them as Parquet files."""

    # Find all CSV files in the raw directory
    csv_files = list(RAW_DATA_PATH.glob("*.csv"))

    print(f"Found {len(csv_files)} CSV files.")

    # Process each CSV file
    for csv_file in csv_files:

        # Read CSV using Pandas
        df = pd.read_csv(csv_file)

        # Create output Parquet filename
        parquet_file = BRONZE_DATA_PATH / f"{csv_file.stem}.parquet"

        # Save dataset in Parquet format
        df.to_parquet(parquet_file, index=False)

        print(
            f"Loaded {csv_file.name} | "
            f"Rows: {len(df)} | "
            f"Columns: {len(df.columns)}"
        )

        print(f"Saved to: {parquet_file}")


if __name__ == "__main__":
    ingest_csv_to_bronze()
