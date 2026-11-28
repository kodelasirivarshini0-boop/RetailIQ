

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

from recommendations import recommend_products


# ---------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="RetailIQ | Customer Analytics",
    page_icon="🛍️",
    layout="wide"
)


# ---------------------------------------
# 2. PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "processed_data.csv"

SHOP_FILE = BASE_DIR / "data" / "shop_orders.csv"

SEGMENT_FILE = (
    BASE_DIR / "data" / "analytics" / "customer_segments.csv"
)


# ---------------------------------------
# 3. LOAD ORIGINAL RETAIL DATA
# ---------------------------------------

@st.cache_data
def load_data():

    data = pd.read_csv(
        DATA_FILE,
        low_memory=False,
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "CustomerID": "string"
        }
    )

    data["InvoiceDate"] = pd.to_datetime(
        data["InvoiceDate"],
        errors="coerce"
    )

    data["TotalPrice"] = pd.to_numeric(
        data["TotalPrice"],
        errors="coerce"
    )

    data["Quantity"] = pd.to_numeric(
        data["Quantity"],
        errors="coerce"
    )

    data["UnitPrice"] = pd.to_numeric(
        data["UnitPrice"],
        errors="coerce"
    )

    return data.dropna(
        subset=["InvoiceDate", "TotalPrice"]
    )


# ---------------------------------------
# 4. LOAD SHOPPING WEBSITE DATA
# ---------------------------------------

@st.cache_data
def load_shop_data():

    if not SHOP_FILE.exists():
        return pd.DataFrame()

    data = pd.read_csv(
        SHOP_FILE,
        low_memory=False,
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "CustomerID": "string"
        }
    )

    if data.empty:
        return data

    data["InvoiceDate"] = pd.to_datetime(
        data["InvoiceDate"],
        errors="coerce"
    )

    data["TotalPrice"] = pd.to_numeric(
        data["TotalPrice"],
        errors="coerce"
    )

    data["Quantity"] = pd.to_numeric(
        data["Quantity"],
        errors="coerce"
    )

    data["UnitPrice"] = pd.to_numeric(
        data["UnitPrice"],
        errors="coerce"
    )

    return data.dropna(
        subset=["InvoiceDate", "TotalPrice"]
    )


# ---------------------------------------
# 5. LOAD CUSTOMER SEGMENTS
# ---------------------------------------

@st.cache_data
def load_segments():

    return pd.read_csv(
        SEGMENT_FILE,
        dtype={"CustomerID": "string"}
    )


df = load_data()

shop_df = load_shop_data()


# ---------------------------------------
# 6. SIDEBAR
# ---------------------------------------

st.sidebar.title("🛍️ RetailIQ")

st.sidebar.write("Smart Customer Analytics")

st.sidebar.markdown("---")

st.sidebar.subheader("Dashboard Filters")

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Original Retail Data Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = df[
        (df["InvoiceDate"].dt.date >= start_date) &
        (df["InvoiceDate"].dt.date <= end_date)
    ]

else:

    filtered_df = df.copy()


# ---------------------------------------
# 7. DASHBOARD HEADER
# ---------------------------------------

st.title("🛍️ RetailIQ Dashboard")

st.write(
    "Smart Customer Analytics and Product Recommendation System"
)

st.markdown("---")


# ---------------------------------------
# 8. ORIGINAL RETAIL DATA ANALYTICS
# ---------------------------------------

st.header("📊 Original Retail Dataset")

st.caption(
    "Historical retail transactions | Currency: GBP (£)"
)

total_revenue = filtered_df["TotalPrice"].sum()

total_orders = filtered_df["InvoiceNo"].nunique()

total_customers = filtered_df["CustomerID"].nunique()

total_products = filtered_df["StockCode"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"£{total_revenue:,.2f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col4.metric(
    "Products Sold",
    f"{total_products:,}"
)

st.markdown("---")


# ---------------------------------------
# 9. ORIGINAL MONTHLY REVENUE
# ---------------------------------------

st.subheader("📈 Original Retail Monthly Revenue")

if not filtered_df.empty:

    monthly_sales = (
        filtered_df
        .assign(
            Month=filtered_df["InvoiceDate"]
            .dt.to_period("M")
            .astype(str)
        )
        .groupby("Month", as_index=False)["TotalPrice"]
        .sum()
    )

    fig_monthly = px.line(
        monthly_sales,
        x="Month",
        y="TotalPrice",
        markers=True,
        title="Monthly Revenue"
    )

    fig_monthly.update_layout(
        xaxis_title="Month",
        yaxis_title="Revenue (£)"
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

else:

    st.info("No original retail sales data available.")


# ---------------------------------------
# 10. TOP 10 ORIGINAL PRODUCTS
# ---------------------------------------

st.subheader("🏆 Original Retail Top 10 Products")

top_products = (
    filtered_df
    .groupby("Description")["TotalPrice"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

if not top_products.empty:

    fig_products = px.bar(
        top_products.sort_values("TotalPrice"),
        x="TotalPrice",
        y="Description",
        orientation="h",
        title="Top 10 Products by Revenue"
    )

    fig_products.update_layout(
        xaxis_title="Revenue (£)",
        yaxis_title="Product"
    )

    st.plotly_chart(
        fig_products,
        use_container_width=True
    )

else:

    st.info("No product data available.")


# ---------------------------------------
# 11. CUSTOMER SEGMENTATION
# ---------------------------------------

st.markdown("---")

st.header("👥 Customer Segmentation")

segments = pd.DataFrame()

if SEGMENT_FILE.exists():

    segments = load_segments()

    segment_counts = (
        segments["Segment"]
        .value_counts()
        .reset_index()
    )

    segment_counts.columns = [
        "Segment",
        "Customers"
    ]

    col1, col2 = st.columns(2)

    with col1:

        fig_pie = px.pie(
            segment_counts,
            names="Segment",
            values="Customers",
            title="Customer Distribution"
        )

        st.plotly_chart(
            fig_pie,
            use_container_width=True
        )

    with col2:

        fig_bar = px.bar(
            segment_counts,
            x="Segment",
            y="Customers",
            title="Customers in Each Segment"
        )

        st.plotly_chart(
            fig_bar,
            use_container_width=True
        )

    st.write("Customer Segment Details")

    st.dataframe(
        segment_counts,
        use_container_width=True
    )

else:

    st.warning(
        "Customer segmentation file not found."
    )


# ---------------------------------------
# 12. ORIGINAL RECENT TRANSACTIONS
# ---------------------------------------

st.markdown("---")

st.subheader("📋 Original Retail Recent Transactions")

st.dataframe(
    filtered_df[
        [
            "InvoiceNo",
            "Description",
            "Quantity",
            "UnitPrice",
            "TotalPrice",
            "InvoiceDate",
            "CustomerID"
        ]
    ].sort_values(
        "InvoiceDate",
        ascending=False
    ).head(100),
    use_container_width=True
)


# ---------------------------------------
# 13. PRODUCT RECOMMENDATIONS
# ---------------------------------------

st.markdown("---")

st.header("🎯 Personalized Product Recommendations")

st.write(
    "Discover products based on customer purchasing behaviour."
)

if not segments.empty:

    available_customers = sorted(
        segments["CustomerID"].astype(str).unique()
    )

    selected_customer = st.selectbox(
        "Select Customer ID",
        available_customers
    )

    if st.button("Generate Recommendations"):

        recommendations = recommend_products(
            selected_customer,
            top_n=5
        )

        customer_info = segments[
            segments["CustomerID"].astype(str)
            == selected_customer
        ]

        if not customer_info.empty:

            st.info(
                "Customer Segment: "
                + str(customer_info.iloc[0]["Segment"])
            )

        if not recommendations.empty:

            st.success(
                "Recommended products generated!"
            )

            st.dataframe(
                recommendations,
                use_container_width=True
            )

        else:

            st.warning(
                "No new recommendations available."
            )

else:

    st.warning(
        "Customer segmentation data is unavailable."
    )


# ---------------------------------------
# 14. MONGODB SHOPPING WEBSITE ANALYTICS
# ---------------------------------------

st.markdown("---")

st.header("🛒 Shopping Website Analytics")

st.caption(
    "Live customer orders exported from MongoDB | Currency: INR (₹)"
)

if not shop_df.empty:

    shop_revenue = shop_df["TotalPrice"].sum()

    shop_orders = shop_df["InvoiceNo"].nunique()

    shop_customers = shop_df["CustomerID"].nunique()

    shop_products = shop_df["StockCode"].nunique()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Shopping Revenue",
        f"₹{shop_revenue:,.2f}"
    )

    col2.metric(
        "Shopping Orders",
        f"{shop_orders:,}"
    )

    col3.metric(
        "Shopping Customers",
        f"{shop_customers:,}"
    )

    col4.metric(
        "Products Purchased",
        f"{shop_products:,}"
    )

    st.markdown("---")

    # Monthly shopping revenue

    st.subheader("📈 Shopping Website Monthly Revenue")

    shop_monthly = (
        shop_df
        .assign(
            Month=shop_df["InvoiceDate"]
            .dt.to_period("M")
            .astype(str)
        )
        .groupby("Month", as_index=False)["TotalPrice"]
        .sum()
    )

    fig_shop_monthly = px.line(
        shop_monthly,
        x="Month",
        y="TotalPrice",
        markers=True,
        title="Shopping Website Monthly Revenue"
    )

    fig_shop_monthly.update_layout(
        xaxis_title="Month",
        yaxis_title="Revenue (₹)"
    )

    st.plotly_chart(
        fig_shop_monthly,
        use_container_width=True
    )

    # Shopping website top products

    st.subheader("🏆 Shopping Website Top Products")

    shop_top_products = (
        shop_df
        .groupby("Description")["TotalPrice"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig_shop_products = px.bar(
        shop_top_products.sort_values("TotalPrice"),
        x="TotalPrice",
        y="Description",
        orientation="h",
        title="Top Shopping Products by Revenue"
    )

    fig_shop_products.update_layout(
        xaxis_title="Revenue (₹)",
        yaxis_title="Product"
    )

    st.plotly_chart(
        fig_shop_products,
        use_container_width=True
    )

    # Shopping transactions

    st.subheader("📋 Shopping Website Transactions")

    st.dataframe(
        shop_df[
            [
                "InvoiceNo",
                "Description",
                "Quantity",
                "UnitPrice",
                "TotalPrice",
                "InvoiceDate",
                "CustomerID",
                "Country"
            ]
        ].sort_values(
            "InvoiceDate",
            ascending=False
        ),
        use_container_width=True
    )

else:

    st.info(
        "No shopping website orders found. "
        "Place an order on the shopping website and export orders again."
    )


# ---------------------------------------
# 15. REFRESH DATA
# ---------------------------------------

st.markdown("---")

if st.button("🔄 Refresh Dashboard Data"):

    st.cache_data.clear()

    st.rerun()


# ---------------------------------------
# 16. FOOTER
# ---------------------------------------

st.markdown("---")

st.caption(
    "RetailIQ | Smart Customer Analytics and Product Recommendation System"
)

st.caption(
    "Developed using Python, Pandas, Scikit-learn, Plotly, MongoDB and Streamlit."
)
