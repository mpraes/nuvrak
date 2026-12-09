
/*
Monthly Revenue

Category: analytics
Tags: sql, aggregation, revenue, date-functions
Status: tested

Calculate total revenue grouped by year and month.
*/

SELECT
    DATE_TRUNC('month', order_date) AS revenue_month,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(amount) AS total_revenue,
    AVG(amount) AS average_order_value
FROM orders
WHERE status = 'completed'
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY revenue_month;
