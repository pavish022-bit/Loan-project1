
import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset location
file_path = BASE_DIR / "data" / "loan_applicants.csv"

# Check whether the file exists
if not file_path.exists():
    raise FileNotFoundError(
        f"Dataset not found: {file_path}"
    )

# Load CSV
df = pd.read_csv(file_path)

# Display dataset information
print("\n========== DATASET INFORMATION ==========")

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Records:")
print(df.head())

print("\nDataset Information:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

print("\nDuplicate Loan IDs:")
print(df["Loan_ID"].duplicated().sum())

print("\nLoan Status Counts:")
print(df["Loan_Status"].value_counts(dropna=False))

print("\n========== INSPECTION COMPLETED ==========")
