
import pandas as pd
from pathlib import Path

file_path = Path("data") / "Online Retail.xlsx"

if file_path.exists():
    df = pd.read_excel(file_path)

    print("RetailIQ dataset loaded successfully!")
    print("Dataset shape:", df.shape)

    print("\nFirst five records:")
    print(df.head())

    print("\nColumn names:")
    print(df.columns.tolist())

else:
    print("Dataset not found!")
    print("Check the data folder and Excel filename.")
