
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

original_file = BASE_DIR / "data" / "processed_data.csv"
shop_file = BASE_DIR / "data" / "shop_orders.csv"

output_folder = BASE_DIR / "data" / "analytics"
output_folder.mkdir(parents=True, exist_ok=True)


def load_dataset(file_path):
    return pd.read_csv(
        file_path,
        low_memory=False,
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "CustomerID": "string"
        }
    )


def prepare_dataset(df):
    df = df.copy()

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    for column in ["Quantity", "UnitPrice", "TotalPrice"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(
        subset=[
            "InvoiceNo",
            "InvoiceDate",
            "CustomerID",
            "Description",
            "TotalPrice"
        ]
    )

    return df


def analyze_sales(df, dataset_name, currency):

    print("\n==========", dataset_name, "==========")

    total_revenue = df["TotalPrice"].sum()
    total_orders = df["InvoiceNo"].nunique()
    total_customers = df["CustomerID"].nunique()

    print("\n1. Business Performance")
    print(f"Total Revenue: {currency}{total_revenue:,.2f}")
    print("Total Orders:", total_orders)
    print("Unique Customers:", total_customers)

    # Top products
    top_products = (
        df.groupby("Description")["TotalPrice"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    print("\n2. Top 10 Products")
    print(top_products)

    # Monthly sales
    df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)

    monthly_sales = (
        df.groupby("Month")["TotalPrice"]
        .sum()
        .sort_index()
    )

    print("\n3. Monthly Sales")
    print(monthly_sales)

    # Category sales
    category_column = (
        "category" if "category" in df.columns
        else "Category" if "Category" in df.columns
        else None
    )

    if category_column:
        category_sales = (
            df.groupby(category_column)["TotalPrice"]
            .sum()
            .sort_values(ascending=False)
        )

        print("\n4. Sales by Category")
        print(category_sales)

        category_sales.to_csv(
            output_folder / f"{dataset_name.lower().replace(' ', '_')}_category_sales.csv"
        )

    # Save reports
    prefix = dataset_name.lower().replace(" ", "_")

    top_products.to_csv(
        output_folder / f"{prefix}_top_products.csv"
    )

    monthly_sales.to_csv(
        output_folder / f"{prefix}_monthly_sales.csv"
    )

    print("\nReports saved successfully!")


# Load original UCI dataset
original_df = prepare_dataset(
    load_dataset(original_file)
)

# Analyze original dataset in GBP
analyze_sales(
    original_df,
    "Original Retail Data",
    "£"
)


# Load and analyze MongoDB orders in INR
if shop_file.exists():

    shop_df = load_dataset(shop_file)

    if not shop_df.empty:

        shop_df = prepare_dataset(shop_df)

        analyze_sales(
            shop_df,
            "Shopping Website Data",
            "₹"
        )

    else:
        print("\nNo shopping website orders available.")

else:
    print("\nMongoDB orders CSV file not found.")


print("\n========== RETAILIQ ANALYTICS COMPLETED ==========")
