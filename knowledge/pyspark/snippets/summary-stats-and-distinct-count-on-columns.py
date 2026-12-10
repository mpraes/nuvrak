"""
Summary Stats and Distinct Count on Columns

Category: aggregations
Tags: agg, sum, avg, min, max, countDistinct
Status: collected

Computes sum, average, min, max, and countDistinct across DataFrame columns.
"""

import pyspark.sql.functions as F

fire_ts_df.select(
    F.sum("NumAlarms"),
    F.avg("ResponseDelayedinMins"),
    F.min("ResponseDelayedinMins"),
    F.max("ResponseDelayedinMins"),
).show()

fire_df.select("CallType").where(F.col("CallType").isNotNull()).agg(F.countDistinct("CallType").alias("DistinctCallTypes")).show()
