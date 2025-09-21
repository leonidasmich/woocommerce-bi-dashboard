import streamlit as st
import pandas as pd
from datetime import date

import kpis  # our KPI module

# ======================
# 🔹 Streamlit Config
# ======================
st.set_page_config(
    page_title="WooCommerce Business Dashboard",
    layout="wide"
)

# ======================
# 🔹 Sidebar Filters
# ======================
st.sidebar.header("Filters")

period_type = st.sidebar.selectbox(
    "Select Period",
    ["All Years", "This Year", "Last Year", "Last 6 Months", "Custom Range"]
)

start_date, end_date = None, None

if period_type == "This Year":
    start_date, end_date = date(date.today().year, 1, 1), date.today()

elif period_type == "Last Year":
    start_date = date(date.today().year - 1, 1, 1)
    end_date = date(date.today().year - 1, 12, 31)

elif period_type == "Last 6 Months":
    start_date = (pd.Timestamp.today() - pd.DateOffset(months=6)).date()
    end_date = date.today()

elif period_type == "Custom Range":
    start_date, end_date = st.sidebar.date_input(
        "Select Date Range",
        [date(2024, 1, 1), date.today()]
    )
    if isinstance(start_date, list):
        start_date, end_date = start_date

# ======================
# 🔹 Top KPIs (cards)
# ======================
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Revenue", f"€{kpis.total_revenue(start_date, end_date):,.2f}")

with col2:
    st.metric("Total Orders", f"{kpis.total_orders(start_date, end_date):,}")

with col3:
    st.metric("AOV", f"€{kpis.average_order_value(start_date, end_date):,.2f}")

# ======================
# 🔹 Revenue Trend
# ======================
st.subheader("📈 Revenue Trend")

df_revenue = kpis.revenue_per_month(start_date, end_date)
if not df_revenue.empty:
    st.line_chart(df_revenue.set_index("month")["revenue"])
else:
    st.info("No revenue data available for this period.")

# ======================
# 🔹 Customers Section
# ======================
st.subheader("👥 Customers")

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Customers", f"{kpis.total_customers(start_date, end_date):,}")
    st.metric("Repeat Purchase Rate", f"{kpis.repeat_purchase_rate(start_date, end_date)*100:.1f}%")

with col2:
    st.write("Top Customers")
    top_customers = kpis.top_customers(5, start_date, end_date)
    st.dataframe(top_customers)

# ======================
# 🔹 Customer Segmentation Chart
# ======================
st.subheader("📊 Customer Segmentation")

segments = kpis.segment_customers(start_date, end_date)
if not segments.empty:
    chart_data = segments["segment"].value_counts()
    st.bar_chart(chart_data)
else:
    st.info("No customer data available for this period.")

# ======================
# 🔹 Products Section
# ======================
st.subheader("📦 Products")

col1, col2 = st.columns(2)

with col1:
    st.write("Best Selling Products")
    best_products = kpis.best_selling_products(5, start_date, end_date)
    st.dataframe(best_products)

with col2:
    st.write("Low Stock Alerts")
    low_stock = kpis.low_stock_products()
    st.dataframe(low_stock)

# Category Insights
st.write("Revenue per Category")
categories = kpis.revenue_per_category(5, start_date, end_date)
st.dataframe(categories)

#Category Segmentation Chart
st.subheader("📊 Category Segmentation")
if not categories.empty:
    chart_data = categories.set_index("categories")["revenue"]
    st.bar_chart(chart_data)
else:
    st.info("No category data available for this period.")


# ======================
# 🔹 Advanced Insights
# ======================
st.subheader("🚀 Advanced Insights")

tab1, tab2, tab3 = st.tabs(["RFM Analysis", "Cohorts", "Product Affinity"])

with tab1:
    rfm = kpis.rfm_scores()
    st.dataframe(rfm)

with tab2:
    cohorts = kpis.customer_cohorts()
    st.dataframe(cohorts)

with tab3:
    affinity = kpis.product_affinity()
    st.dataframe(affinity)

# ======================
# 🔹 Export Section (CSV only)
# ======================
st.subheader("⬇️ Export Data")

if not df_revenue.empty:
    csv = df_revenue.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download Revenue CSV", csv, "revenue_report.csv", "text/csv")

if not top_customers.empty:
    csv_customers = top_customers.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download Customers CSV", csv_customers, "customers_report.csv", "text/csv")

if not best_products.empty:
    csv_products = best_products.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download Products CSV", csv_products, "products_report.csv", "text/csv")

if not categories.empty:
    csv_categories = categories.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download Categories CSV", csv_categories, "categories_report.csv", "text/csv")