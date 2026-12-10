"""
Conditional Column with expr CASE WHEN

Category: transformations
Tags: learning-spark, expr, withColumn, case-when
Status: collected

Adds a derived status column using a SQL CASE WHEN expression inside expr().
"""

from pyspark.sql.functions import expr

foo2 = foo.withColumn(
    "status",
    expr("CASE WHEN delay <= 10 THEN 'On-time' ELSE 'Delayed' END"),
)
