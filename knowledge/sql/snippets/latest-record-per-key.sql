/*
Latest Record Per Key

Category: window-functions
Tags: row-number, deduplication, latest-record, partition-by
Status: collected

Retrieve the most recent record for each business key.
*/
WITH ranked_records AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY updated_at DESC
        ) AS row_num
    FROM customers
)

SELECT *
FROM ranked_records
WHERE row_num = 1;
