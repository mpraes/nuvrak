"""
Rename Column and Filter Threshold

Category: transformations
Tags: learning-spark, withColumnRenamed, where, columns
Status: collected

Renames a column using withColumnRenamed and filters values above a threshold.
"""

from pyspark.sql.functions import col

new_fire_df = fire_df.withColumnRenamed("Delay", "ResponseDelayedinMins")
new_fire_df.select("ResponseDelayedinMins").where(col("ResponseDelayedinMins") > 5).show(5, False)
