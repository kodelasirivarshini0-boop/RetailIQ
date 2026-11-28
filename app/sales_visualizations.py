
import pandas as pd
import matplotlib

# Use a non-interactive backend to save charts directly
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

# ---------------------------------------
# 1. SET PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = BASE_DIR / "data" / "processed_data.csv"

output_folder = BASE_DIR / "data" / "analytics"

output_folder.mkdir(parents=True, exist_ok=True)

print("====================================")
print("       RETAILIQ VISUALIZATIONS")
print("====================================")

# ---------------------------------------
# 2. LOAD DATASET
# ---------------------------------------

print("\nLoading cleaned dataset...")

df = pd.read_csv(
    file_path,
    low_memory=False,
    dtype={"InvoiceNo": "string"}
)

print("Dataset loaded successfully!")
print("Total records:", len(df))

# Convert required columns
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["TotalPrice"] = pd.to_numeric(
    df["TotalPrice"],
    errors="coerce"
)

df = df.dropna(subset=["InvoiceDate", "TotalPrice"])

# ---------------------------------------
# 3. MONTHLY REVENUE CHART
# ---------------------------------------

print("\nGenerating monthly revenue chart...")

df["Month"] = df["InvoiceDate"].dt.to_period("M")

monthly_sales = (
    df.groupby("Month")["TotalPrice"]
    .sum()
    .sort_index()
)

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_sales.index.astype(str),
    monthly_sales.values,
    marker="o",
    linewidth=2
)

plt.title(
    "RetailIQ - Monthly Revenue Trend",
    fontsize=16
)

plt.xlabel("Month")
plt.ylabel("Revenue (£)")

plt.xticks(rotation=45)

plt.grid(True, alpha=0.3)

plt.tight_layout()

monthly_chart = output_folder / "monthly_revenue.png"

plt.savefig(
    monthly_chart,
    dpi=150,
    bbox_inches="tight"
)

plt.close()

print("Monthly revenue chart saved!")

# ---------------------------------------
# 4. TOP 10 PRODUCTS CHART
# ---------------------------------------

print("\nGenerating top products chart...")

top_products = (
    df.groupby("Description", dropna=True)["TotalPrice"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

plt.figure(figsize=(12, 7))

top_products.sort_values().plot(
    kind="barh",
    width=0.7
)

plt.title(
    "RetailIQ - Top 10 Products by Revenue",
    fontsize=16
)

plt.xlabel("Revenue (£)")
plt.ylabel("Product")

plt.tight_layout()

products_chart = output_folder / "top_10_products.png"

plt.savefig(
    products_chart,
    dpi=150,
    bbox_inches="tight"
)

plt.close()

print("Top products chart saved!")

# ---------------------------------------
# 5. SAVE ANALYTICS DATA
# ---------------------------------------

monthly_sales.to_csv(
    output_folder / "monthly_sales.csv"
)

top_products.to_csv(
    output_folder / "top_products.csv"
)

# ---------------------------------------
# 6. FINAL RESULT
# ---------------------------------------

print("\n====================================")
print(" ALL VISUALIZATIONS COMPLETED!")
print("====================================")

print("\nGenerated files:")

print("1. monthly_revenue.png")
print("2. top_10_products.png")
print("3. monthly_sales.csv")
print("4. top_products.csv")

print("\nOutput folder:", output_folder)
