"""
Cache SQL Table via Spark SQL

Category: performance
Tags: cache, spark-sql, temp-view, memory
Status: collected

Registers a DataFrame as a temporary view and caches it in memory using SQL.
"""

df.createOrReplaceTempView("dfTable")
spark.sql("CACHE TABLE dfTable")
spark.sql("SELECT count(*) FROM dfTable").show()
