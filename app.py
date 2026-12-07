
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales & Revenue Analysis Dashboard")
st.write("Analyze sales performance and business revenue.")

uploaded_file = st.file_uploader(
    "Upload Sales Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce"
    )

    df = df.dropna(subset=["Order Date", "Sales", "Profit"])

    # Sidebar filters
    st.sidebar.header("Dashboard Filters")

    categories = st.sidebar.multiselect(
        "Select Category",
        sorted(df["Category"].dropna().unique()),
        default=sorted(df["Category"].dropna().unique())
    )

    regions = st.sidebar.multiselect(
        "Select Region",
        sorted(df["Region"].dropna().unique()),
        default=sorted(df["Region"].dropna().unique())
    )

    # Date range filter
    start_date = df["Order Date"].min().date()
    end_date = df["Order Date"].max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(start_date, end_date),
        min_value=start_date,
        max_value=end_date
    )

    if len(selected_dates) != 2:
        st.info("Please select both start and end dates.")
        st.stop()

    start, end = selected_dates

    # Apply filters
    filtered = df[
        (df["Category"].isin(categories)) &
        (df["Region"].isin(regions)) &
        (df["Order Date"].dt.date >= start) &
        (df["Order Date"].dt.date <= end)
    ].copy()

    if filtered.empty:
        st.warning("No sales data found for selected filters.")
        st.stop()

    # KPI calculations
    total_sales = filtered["Sales"].sum()
    total_profit = filtered["Profit"].sum()
    total_orders = filtered["Order ID"].nunique()
    total_quantity = filtered["Quantity"].sum()

    st.subheader("Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Revenue", f"₹{total_sales:,.0f}")
    c2.metric("Total Profit", f"₹{total_profit:,.0f}")
    c3.metric("Total Orders", total_orders)
    c4.metric("Units Sold", total_quantity)

    st.divider()

    # Monthly revenue trend
    st.subheader("Monthly Revenue Trend")

    filtered["Month"] = (
        filtered["Order Date"].dt.to_period("M").astype(str)
    )

    monthly = filtered.groupby(
        "Month", as_index=False
    )["Sales"].sum()

    fig1 = px.line(
        monthly,
        x="Month",
        y="Sales",
        markers=True,
        title="Monthly Revenue"
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Category and product analysis
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Category-wise Sales")

        category = filtered.groupby(
            "Category", as_index=False
        )["Sales"].sum()

        fig2 = px.pie(
            category,
            names="Category",
            values="Sales"
        )

        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.subheader("Top Performing Products")

        products = filtered.groupby(
            "Product", as_index=False
        )["Sales"].sum().nlargest(10, "Sales")

        fig3 = px.bar(
            products,
            x="Product",
            y="Sales"
        )

        st.plotly_chart(fig3, use_container_width=True)

    # Region-wise sales analysis
    st.subheader("Region-wise Sales Analysis")

    region_sales = filtered.groupby(
        "Region", as_index=False
    )["Sales"].sum()

    fig4 = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        color="Region",
        title="Sales by Region"
    )

    st.plotly_chart(fig4, use_container_width=True)

    # Customer segment analysis
    st.subheader("Customer Segment Analysis")

    segments = filtered.groupby(
        "Customer Segment", as_index=False
    )["Sales"].sum()

    fig5 = px.pie(
        segments,
        names="Customer Segment",
        values="Sales"
    )

    st.plotly_chart(fig5, use_container_width=True)

    # Sales data
    st.subheader("Sales Data")
    st.dataframe(filtered, use_container_width=True)

else:
    st.info("Please upload your sales dataset to begin.")

