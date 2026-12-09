/*
Deduplicate Records

Category: data-cleaning
Tags: sql, deduplication
Status: tested

Remove duplicate records using ROW_NUMBER.
*/

WITH ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY updated_at DESC
        ) AS row_num
    FROM customers
)

SELECT *
FROM ranked
WHERE row_num = 1;