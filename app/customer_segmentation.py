
import pandas as pd
import numpy as np
import matplotlib

# Save charts without opening separate windows
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# -----------------------------------
# 1. LOAD DATASET
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = BASE_DIR / "data" / "processed_data.csv"

output_folder = BASE_DIR / "data" / "analytics"
output_folder.mkdir(parents=True, exist_ok=True)

print("Loading customer transaction data...")

df = pd.read_csv(file_path, low_memory=False)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["TotalPrice"] = pd.to_numeric(df["TotalPrice"])

# -----------------------------------
# 2. PREPARE CUSTOMER DATA
# -----------------------------------

# CustomerID is necessary for customer segmentation
df = df.dropna(subset=["CustomerID"])

df["CustomerID"] = df["CustomerID"].astype(str)

print("Customer records loaded:", len(df))

# -----------------------------------
# 3. CALCULATE RFM VALUES
# -----------------------------------

reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg({

    "InvoiceDate": lambda x: (reference_date - x.max()).days,

    "InvoiceNo": "nunique",

    "TotalPrice": "sum"

})

rfm.columns = ["Recency", "Frequency", "Monetary"]

print("\nRFM analysis completed!")

print(rfm.head())

# -----------------------------------
# 4. PREPARE DATA FOR K-MEANS
# -----------------------------------

# Log transformation reduces the effect of highly
# skewed purchase values and frequencies
rfm_features = np.log1p(rfm)

# Standardize the values
scaler = StandardScaler()

scaled_data = scaler.fit_transform(rfm_features)

# -----------------------------------
# 5. APPLY K-MEANS CLUSTERING
# -----------------------------------

print("\nApplying K-means clustering...")

kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

rfm["Cluster"] = kmeans.fit_predict(scaled_data)

print("K-means clustering completed!")

# -----------------------------------
# 6. NAME CUSTOMER SEGMENTS
# -----------------------------------

cluster_centers = pd.DataFrame(
    kmeans.cluster_centers_,
    columns=["Recency", "Frequency", "Monetary"]
)

# Lower recency and higher frequency/monetary
# indicate more valuable customer groups
cluster_scores = (
    -cluster_centers["Recency"]
    + cluster_centers["Frequency"]
    + cluster_centers["Monetary"]
)

ordered_clusters = cluster_scores.sort_values().index.tolist()

segment_names = [
    "Low Activity",
    "Occasional Customers",
    "Loyal Customers",
    "High Value Customers"
]

cluster_to_segment = {
    cluster: segment_names[rank]
    for rank, cluster in enumerate(ordered_clusters)
}

rfm["Segment"] = rfm["Cluster"].map(cluster_to_segment)

# -----------------------------------
# 7. GENERATE CUSTOMER SUMMARY
# -----------------------------------

segment_summary = rfm.groupby("Segment").agg(
    Customer_Count=("Recency", "count"),
    Average_Recency=("Recency", "mean"),
    Average_Frequency=("Frequency", "mean"),
    Average_Spending=("Monetary", "mean")
).round(2)

print("\n========== CUSTOMER SEGMENTATION ==========")

print(segment_summary)

# -----------------------------------
# 8. SAVE CUSTOMER DATA
# -----------------------------------

rfm.to_csv(
    output_folder / "customer_segments.csv"
)

segment_summary.to_csv(
    output_folder / "segment_summary.csv"
)

# -----------------------------------
# 9. CREATE CUSTOMER SEGMENT CHART
# -----------------------------------

print("\nCreating customer segmentation chart...")

segment_counts = rfm["Segment"].value_counts()

plt.figure(figsize=(10, 6))

segment_counts.plot(kind="bar")

plt.title("RetailIQ - Customer Segmentation")
plt.xlabel("Customer Groups")
plt.ylabel("Number of Customers")

plt.xticks(rotation=25)
plt.tight_layout()

plt.savefig(
    output_folder / "customer_segmentation.png",
    dpi=150
)

plt.close()

# -----------------------------------
# 10. FINAL RESULT
# -----------------------------------

print("\n====================================")
print("CUSTOMER SEGMENTATION COMPLETED!")
print("====================================")

print("\nGenerated files:")
print("1. customer_segments.csv")
print("2. segment_summary.csv")
print("3. customer_segmentation.png")

print("\nOutput folder:", output_folder)
