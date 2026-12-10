"""
Structured Streaming Event-Time Window with Watermark

Category: window-functions
Tags: learning-spark, structured-streaming, watermark, window, event-time
Status: collected

Computes sliding 10-minute event-time averages every 5 minutes while bounding state with a 10-minute watermark.
"""

from pyspark.sql.functions import window

(
    sensorReadings
    .withWatermark("eventTime", "10 minutes")
    .groupBy("sensorId", window("eventTime", "10 minutes", "5 minutes"))
    .mean("value")
)
