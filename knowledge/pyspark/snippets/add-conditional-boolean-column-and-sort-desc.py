"""
Add Conditional Boolean Column and Sort Desc

Category: transformations
Tags: learning-spark, withColumn, expr, sort, desc
Status: collected

Adds a derived boolean column from an expression and sorts the DataFrame descending by Id.
"""

from pyspark.sql.functions import col, expr

blogs_df.withColumn("Big Hitters", expr("Hits > 10000")).sort(col("Id").desc()).show()
