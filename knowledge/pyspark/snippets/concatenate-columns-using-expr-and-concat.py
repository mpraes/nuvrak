"""
Concatenate Columns Using expr and concat

Category: transformations
Tags: learning-spark, concat, expr, withColumn
Status: collected

Creates a composite ID column by concatenating multiple columns evaluated via expr().
"""

from pyspark.sql.functions import concat, expr, col

blogs_df.withColumn(
    "AuthorsId", concat(expr("First"), expr("Last"), expr("Id"))
).select(col("AuthorsId")).show(4)
