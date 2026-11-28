
import pandas as pd
from pathlib import Path

# Locate the dataset
BASE_DIR = Path(__file__).resolve().parent.parent
input_file = BASE_DIR / "data" / "Online Retail.xlsx"
output_file = BASE_DIR / "data" / "processed_data.csv"

print("Loading dataset...")

df = pd.read_excel(input_file)

print("Original dataset shape:", df.shape)

# 1. Remove duplicate records
df = df.drop_duplicates()

# 2. Remove rows with missing important transaction details
df = df.dropna(subset=["InvoiceNo", "StockCode", "Quantity",
                       "InvoiceDate", "UnitPrice"])

# 3. Convert columns into correct data types
df["InvoiceNo"] = df["InvoiceNo"].astype(str)
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

# 4. Remove invalid values
df = df.dropna(subset=["Quantity", "UnitPrice", "InvoiceDate"])
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

# 5. Remove cancelled transactions
df = df[~df["InvoiceNo"].str.startswith("C")]

# 6. Handle missing product descriptions
df["Description"] = df["Description"].fillna("Unknown")

# 7. Create a revenue column
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

# 8. Save cleaned data
df.to_csv(output_file, index=False)

print("\nData cleaning completed successfully!")
print("Cleaned dataset shape:", df.shape)
print("Missing CustomerID values:", df["CustomerID"].isna().sum())
print("Saved cleaned data to:", output_file)
print("\nFirst five cleaned records:")
print(df.head())
