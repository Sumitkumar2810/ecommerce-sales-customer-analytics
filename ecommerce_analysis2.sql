CREATE DATABASE IF NOT EXISTS ecommerce_analytics;
USE ecommerce_analytics;

-- Load CSVs after creating these tables. Use the exact column order in each CSV.
CREATE TABLE customers (
  customer_id VARCHAR(10) PRIMARY KEY,
  customer_name VARCHAR(100), email VARCHAR(120), gender VARCHAR(30),
  age INT, city VARCHAR(60), state VARCHAR(60), signup_date DATE
);
CREATE TABLE products (
  product_id VARCHAR(10) PRIMARY KEY,
  product_name VARCHAR(120), category VARCHAR(60), brand VARCHAR(60),
  unit_price DECIMAL(12,2), unit_cost DECIMAL(12,2), stock_quantity INT
);
CREATE TABLE marketing_campaigns (
  campaign_id VARCHAR(10) PRIMARY KEY,
  campaign_name VARCHAR(120), channel VARCHAR(50),
  start_date DATE, end_date DATE, marketing_spend DECIMAL(14,2)
);
CREATE TABLE orders (
  order_id VARCHAR(10) PRIMARY KEY,
  customer_id VARCHAR(10), order_date DATETIME, order_status VARCHAR(30),
  shipping_city VARCHAR(60), shipping_state VARCHAR(60), campaign_id VARCHAR(10),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  FOREIGN KEY (campaign_id) REFERENCES marketing_campaigns(campaign_id)
);
CREATE TABLE order_items (
  order_item_id VARCHAR(12) PRIMARY KEY,
  order_id VARCHAR(10), product_id VARCHAR(10), quantity INT,
  unit_price DECIMAL(12,2), discount_pct DECIMAL(5,2),
  unit_cost DECIMAL(12,2), line_revenue DECIMAL(14,2),
  line_profit DECIMAL(14,2), item_status VARCHAR(30),
  FOREIGN KEY (order_id) REFERENCES orders(order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);
CREATE TABLE payments (
  payment_id VARCHAR(15) PRIMARY KEY,
  order_id VARCHAR(10), payment_date DATETIME,products
  payment_method VARCHAR(40), payment_status VARCHAR(30),
  FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
CREATE TABLE date_dimension (
  date_key INT PRIMARY KEY, full_date DATE,
  day INT, day_name VARCHAR(15), week_number INT,
  month_number INT, month_name VARCHAR(15), quarter VARCHAR(2),
  year INT, is_weekend BOOLEAN
);

