"""
Create and Access Row Objects

Category: dataframe
Tags: learning-spark, row, indexing, basics
Status: collected

Creates a Spark SQL Row object and accesses individual fields by index.
"""

from pyspark.sql import Row

row = Row(350, True, "Learning Spark 2E", None)
print(row[0], row[1], row[2])
