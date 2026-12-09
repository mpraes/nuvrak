/*
Row Number

Category: window-functions
Tags: row-number, ranking, partition-by, deduplication
Status: collected

Assign sequential numbers to records within each partition.
*/

SELECT
    customer_id,
    order_id,
    order_date,
    ROW_NUMBER() OVER (
        PARTITION BY customer_id
        ORDER BY order_date DESC
    ) AS row_num
FROM orders;