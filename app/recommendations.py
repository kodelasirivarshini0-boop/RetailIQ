
import pandas as pd
from pathlib import Path

# -----------------------------------
# 1. LOAD PROJECT DATA
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "processed_data.csv"

SEGMENT_FILE = (
    BASE_DIR / "data" / "analytics" / "customer_segments.csv"
)

df = pd.read_csv(DATA_FILE, low_memory=False)
segments = pd.read_csv(SEGMENT_FILE, low_memory=False)

# Keep CustomerID in the same format in both datasets
df = df.dropna(subset=["CustomerID"])
df["CustomerID"] = df["CustomerID"].astype(str)

segments["CustomerID"] = segments["CustomerID"].astype(str)

# Remove missing product descriptions
df = df.dropna(subset=["Description"])

# -----------------------------------
# 2. CONNECT CUSTOMERS TO SEGMENTS
# -----------------------------------

customer_segments = segments[
    ["CustomerID", "Segment"]
].drop_duplicates("CustomerID")

df = df.merge(
    customer_segments,
    on="CustomerID",
    how="inner"
)

# -----------------------------------
# 3. BUILD PRODUCT POPULARITY
# -----------------------------------

# Calculate product popularity within each segment
product_popularity = (
    df.groupby(["Segment", "Description"])
    .agg(
        Total_Quantity=("Quantity", "sum"),
        Total_Revenue=("TotalPrice", "sum")
    )
    .reset_index()
)

# Sort products by quantity purchased
product_popularity = product_popularity.sort_values(
    ["Segment", "Total_Quantity"],
    ascending=[True, False]
)

# -----------------------------------
# 4. RECOMMEND PRODUCTS
# -----------------------------------

def recommend_products(customer_id, top_n=5):

    customer_id = str(customer_id)

    # Find customer segment
    customer_info = customer_segments[
        customer_segments["CustomerID"] == customer_id
    ]

    if customer_info.empty:
        return pd.DataFrame()

    customer_segment = customer_info.iloc[0]["Segment"]

    # Find products already purchased
    purchased_products = set(
        df.loc[
            df["CustomerID"] == customer_id,
            "Description"
        ].unique()
    )

    # Get popular products in customer's segment
    candidates = product_popularity[
        product_popularity["Segment"] == customer_segment
    ].copy()

    # Exclude products already purchased
    recommendations = candidates[
        ~candidates["Description"].isin(purchased_products)
    ]

    return recommendations[
        ["Description", "Total_Quantity", "Total_Revenue"]
    ].head(top_n).reset_index(drop=True)


# -----------------------------------
# 5. TEST RECOMMENDATION SYSTEM
# -----------------------------------

if __name__ == "__main__":

    print("\n========== RETAILIQ PRODUCT RECOMMENDATIONS ==========")

    available_customers = customer_segments["CustomerID"].unique()

    if len(available_customers) > 0:

        sample_customer = available_customers[0]

        print("\nSample Customer ID:", sample_customer)

        customer_info = customer_segments[
            customer_segments["CustomerID"] == sample_customer
        ]

        print("Customer Segment:", customer_info.iloc[0]["Segment"])

        results = recommend_products(sample_customer)

        print("\nRecommended Products:")

        if not results.empty:
            print(results.to_string(index=False))
        else:
            print("No new product recommendations available.")

    else:
        print("No customers available for recommendations.")

    print("\nRecommendation system completed!")
