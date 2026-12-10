"""
Structured Streaming Tumbling Time Window Count

Category: window-functions
Tags: learning-spark, structured-streaming, window, groupby, count
Status: collected

Groups streaming events by key and 5-minute tumbling event-time windows.
"""

from pyspark.sql.functions import window

sensor_counts = (
    sensorReadings
    .groupBy("sensorId", window("eventTime", "5 minute"))
    .count()
)
