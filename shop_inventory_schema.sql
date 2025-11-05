-- ============================================
-- Local Shop Inventory and Billing System
-- Database Schema
-- ============================================

-- Create Database
CREATE DATABASE IF NOT EXISTS shop_inventory;
USE shop_inventory;

-- ============================================
-- Table 1: Products (Inventory)
-- ============================================
CREATE TABLE IF NOT EXISTS products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================
-- Table 2: Sales (Main sales record)
-- ============================================
CREATE TABLE IF NOT EXISTS sales (
    sale_id INT PRIMARY KEY AUTO_INCREMENT,
    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) NOT NULL,
    payment_status VARCHAR(20) DEFAULT 'Completed'
);

-- ============================================
-- Table 3: Sale Items (Individual items in each sale)
-- ============================================
CREATE TABLE IF NOT EXISTS sale_items (
    sale_item_id INT PRIMARY KEY AUTO_INCREMENT,
    sale_id INT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(100) NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES sales(sale_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ============================================
-- Insert Sample Data
-- ============================================
INSERT INTO products (product_name, price, stock) VALUES
('Rice (1kg)', 60.00, 100),
('Wheat Flour (1kg)', 45.00, 80),
('Sugar (1kg)', 50.00, 60),
('Cooking Oil (1L)', 150.00, 40),
('Tea Powder (250g)', 120.00, 50),
('Coffee Powder (200g)', 180.00, 30),
('Salt (1kg)', 20.00, 100),
('Biscuits Pack', 30.00, 150),
('Soap Bar', 35.00, 80),
('Toothpaste', 45.00, 60);

-- ============================================
-- Useful Queries for Sales Analysis
-- ============================================

-- View all products with current stock
-- SELECT * FROM products ORDER BY product_name;

-- View all sales records
-- SELECT * FROM sales ORDER BY sale_date DESC;

-- View detailed sales with items
-- SELECT s.sale_id, s.sale_date, s.total_amount, 
--        si.product_name, si.quantity, si.price, si.subtotal
-- FROM sales s
-- JOIN sale_items si ON s.sale_id = si.sale_id
-- ORDER BY s.sale_date DESC;

-- Weekly sales report (last 7 days)
-- SELECT DATE(sale_date) as date, COUNT(*) as total_sales, SUM(total_amount) as revenue
-- FROM sales
-- WHERE sale_date >= DATE_SUB(NOW(), INTERVAL 7 DAY)
-- GROUP BY DATE(sale_date)
-- ORDER BY date DESC;

-- Monthly sales report (current month)
-- SELECT YEAR(sale_date) as year, MONTH(sale_date) as month, 
--        COUNT(*) as total_sales, SUM(total_amount) as revenue
-- FROM sales
-- WHERE YEAR(sale_date) = YEAR(NOW()) AND MONTH(sale_date) = MONTH(NOW())
-- GROUP BY YEAR(sale_date), MONTH(sale_date);
