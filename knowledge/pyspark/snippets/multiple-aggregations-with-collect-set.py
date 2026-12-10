"""
Multiple Aggregations with collect_set

Category: aggregations
Tags: groupby, agg, count, mean, collect_set
Status: collected

Computes count, mean, and distinct collected values in a single groupBy().agg() call.
"""

from pyspark.sql import functions as F

multipleAggs = (
    sensorReadings
    .groupBy("sensorId")
    .agg(
        F.count("*"),
        F.mean("value").alias("baselineValue"),
        F.collect_set("errorCode").alias("allErrorCodes"),
    )
)
