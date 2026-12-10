"""
Structured Streaming Window and Watermark

Category: window-functions
Tags: structured-streaming, watermark, window, late-data
Status: collected

Handles late-arriving streaming data using withWatermark and sliding event-time windows.
"""

from pyspark.sql.functions import window, max, to_timestamp

raw_stream_df = raw_stream_df.withColumn("InvoiceTime", to_timestamp("InvoiceDate", "dd/M/yy HH:mm"))
aggregated_df = (
    raw_stream_df.withWatermark("InvoiceTime", "1 minutes")
    .groupBy("InvoiceNo", window("InvoiceDate", "30 seconds", "10 seconds", "0 seconds"))
    .agg(max("InvoiceDate").alias("event_time"))
)
