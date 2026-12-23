# ecommerce-sales-customer-analytics
An end-to-end data analytics project transforming a 7-CSV e-commerce dataset into actionable business insights using **Python (Pandas, NumPy)**, **MySQL**, and **Power BI (Power Query, Star Schema, DAX)**.

---

## Project Overview
This project analyzes sales performance, product profitability, marketing campaign attribution (organic vs. paid), regional demand, and customer behavior across a multi-page interactive Power BI dashboard.

### Tech Stack
- **Python:** Pandas & NumPy (Exploratory Data Analysis & data validation)
- **SQL (MySQL):** Joins, Subqueries, CTEs, Window Functions, CASE statements, and KPI queries
- **Power BI:** Power Query ETL (handling null `campaign_id` values as `"organic"`), Star Schema data modeling (`orders` ↔ `date_dimension`), DAX measures, and multi-page interactive dashboards

---

## Dashboard Previews

### 1. Executive Overview
![Executive Overview](01_executive_overview.png)

### 2. Product & Category Performance
![Product Performance](02_product_performance.png)

### 3. Regional Sales Analysis
![Regional Performance](03_regional_performance.png)

### 4. Customer Insights
![Customer Insights](04_customer_insights.png)

### 5. Business Insights & Recommendations
![Business Insights](05_business_insights_1.png)
![Business Insights](05_business_insights_2.png)

---

## Key Highlights & Business Insights
- **Data Cleaning & Modeling:** Standardized null `campaign_id` records as `"organic"` in Power Query and resolved `orders` and `date_dimension` star-schema relationships for accurate monthly revenue and profit trend reporting.
- **Regional Performance:** Top-performing region led by **Maharashtra** (`357,051.17` in sales).
- **End-to-End Pipeline:** Full SQL analytical scripts, Python EDA code, and the `.pbix` Power BI dashboard are included in this repository.

---

## Files in This Repository
- `*.pbix` — Interactive Power BI dashboard
- `*.sql` — MySQL analytical queries
- `*.ipynb` / `*.py` — Python EDA scripts
- `01_*.png` – `05_*.png` — Dashboard page screenshots
