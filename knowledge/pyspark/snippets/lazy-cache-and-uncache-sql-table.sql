/*
Lazy Cache and Uncache SQL Table

Category: performance
Tags: learning-spark, cache, lazy, spark-sql, spark3
Status: collected

Caches a Spark SQL table lazily on first access and uncaches it when no longer needed.
*/

CACHE LAZY TABLE us_delay_flights_tbl;
UNCACHE TABLE us_delay_flights_tbl;
