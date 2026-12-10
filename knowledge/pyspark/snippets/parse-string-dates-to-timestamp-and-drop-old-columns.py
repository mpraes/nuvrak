"""
Parse String Dates to Timestamp and Drop Old Columns

Category: transformations
Tags: learning-spark, to_timestamp, withColumn, drop, dates
Status: collected

Converts string date/time columns into Spark TimestampType using format patterns and drops original columns.
"""

from pyspark.sql.functions import col, to_timestamp

fire_ts_df = (
    new_fire_df
    .withColumn("IncidentDate", to_timestamp(col("CallDate"), "MM/dd/yyyy"))
    .drop("CallDate")
    .withColumn("OnWatchDate", to_timestamp(col("WatchDate"), "MM/dd/yyyy"))
    .drop("WatchDate")
    .withColumn("AvailableDtTS", to_timestamp(col("AvailableDtTm"), "MM/dd/yyyy hh:mm:ss a"))
    .drop("AvailableDtTm")
)
