/*
Top N Per Group with dense_rank in SQL

Category: window-functions
Tags: window, dense_rank, top-n, spark-sql
Status: collected

Ranks rows within each partition using dense_rank() and filters the top 3 per group.
*/

SELECT origin, destination, TotalDelays, rank
FROM (
    SELECT origin, destination, TotalDelays,
           dense_rank() OVER (PARTITION BY origin ORDER BY TotalDelays DESC) AS rank
    FROM departureDelaysWindow
) t
WHERE rank <= 3
