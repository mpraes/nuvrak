"""
Enable Adaptive Query Execution and Skew Handling

Category: performance
Tags: aqe, spark3, skew-join, coalesce
Status: collected

Enables Spark 3 Adaptive Query Execution, dynamic partition coalescing, and skew join handling.
"""

spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.adaptive.coalescePartitions.enabled", "true")
spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
