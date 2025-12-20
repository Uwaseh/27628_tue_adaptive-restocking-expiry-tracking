------------------------------------------------------------
-- DATA RETRIEVAL QUERIES
-- Basic table viewing, joins, and row counting.
------------------------------------------------------------
SELECT *
FROM products
ORDER BY product_id;


SELECT *
FROM inventory
ORDER BY product_id;


SELECT *
FROM sales
ORDER BY sale_id;


SELECT
    p.product_id,
    p.product_name,
    i.stock_quantity
FROM products p
JOIN inventory i ON p.product_id = i.product_id
ORDER BY p.product_id;


SELECT
    s.sale_id,
    s.sale_date,
    s.quantity,
    p.product_name
FROM sales s
JOIN products p ON s.product_id = p.product_id
ORDER BY s.sale_id;


SELECT 'PRODUCTS' AS table_name, COUNT(*) AS row_count FROM products
UNION ALL
SELECT 'INVENTORY', COUNT(*) FROM inventory
UNION ALL
SELECT 'SALES', COUNT(*) FROM sales
UNION ALL
SELECT 'AUDIT_LOG', COUNT(*) FROM audit_log;




