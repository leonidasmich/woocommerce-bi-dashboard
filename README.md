# 📊 Case Study: WooCommerce Business Intelligence Dashboard

## 🚀 Overview

Many WooCommerce store owners struggle with **limited reporting** inside WordPress.
While WooCommerce offers some basic sales reports, it lacks the **advanced analytics** that businesses need to make data-driven decisions.

This project delivers a **plug-and-play Business Intelligence dashboard** that connects directly to a WooCommerce store, extracts the data, and presents it in an **interactive Streamlit dashboard** with exportable insights.

---

## 🏆 Business Problem

* Store owners don’t know which **products** or **categories** generate the most revenue.
* Identifying **VIP customers**, **repeat buyers**, and **churn risks** is difficult.
* Tracking **revenue trends**, **seasonality**, and **growth** is limited.
* Exporting **shareable reports** (for investors, accountants, or marketing teams) is not straightforward.

---

## 💡 Solution

I built an **ETL-powered analytics dashboard**:

1. **Extract**

   * Orders, products, customers, and line items are pulled via the WooCommerce REST API.

2. **Transform**

   * Customers are reconstructed from orders (works even with guest checkouts).
   * Orders are normalized into `orders`, `customers`, `products`, and `order_items` tables.
   * Metrics like **AOV**, **repeat purchase rate**, **RFM scores**, and **churn risk** are calculated.

3. **Load**

   * Data is stored in a lightweight SQLite database (`store.db`).

4. **Visualize**

   * Interactive Streamlit dashboard with:

     * 📈 Revenue trends & growth
     * 👥 Customer segmentation & churn analysis
     * 📦 Best-selling products & low stock alerts
     * 🏷️ Revenue by category
     * 🚀 Advanced KPIs: RFM, cohorts, product affinity
     * ⬇️ Export to CSV (filtered by date range)

---

## 🔑 Features

* **Core KPIs**

  * Total Revenue, Total Orders, Average Order Value (AOV)
  * Month-over-month growth analysis

* **Customer Insights**

  * VIP, Regular, and One-time customer segmentation
  * Repeat Purchase Rate & Churn detection
  * Top customers by spend

* **Product & Category Insights**

  * Best-selling products (by units & revenue)
  * Revenue by category with bar charts
  * Low stock alerts

* **Advanced Analytics**

  * **RFM Segmentation** (Recency, Frequency, Monetary)
  * **Cohort Analysis** for retention tracking
  * **Product Affinity** (frequently bought together)

* **Interactivity & Exports**

  * Quick period filters: *All Years*, *This Year*, *Last Year*, *Last 6 Months*, *Custom Range*
  * Export Revenue, Customers, Products, and Categories to CSV

---

## 🛠️ Tech Stack

* **Python** (ETL + Analytics)
* **WooCommerce REST API** (data extraction)
* **SQLite** (lightweight database)
* **Pandas** (data transformations)
* **Streamlit** (dashboard UI)

---

## 🎯 Business Impact

* **Data-driven growth**: Store owners gain visibility into revenue trends, customer loyalty, and product performance.
* **Customer retention**: Churn detection + repeat purchase rate helps optimize remarketing campaigns.
* **Inventory efficiency**: Low-stock alerts and category insights reduce lost sales.
* **Executive-ready reports**: CSV exports allow quick sharing with investors, finance teams, and marketers.

---

## 📝 License

MIT License — free to use and adapt.