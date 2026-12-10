"""
Structured Streaming Left Outer Join with Watermarks

Category: joins
Tags: learning-spark, structured-streaming, stream-stream, leftOuter, watermark
Status: collected

Performs a stateful leftOuter join between two watermarked streams within a time interval.
"""

from pyspark.sql.functions import expr

matched_outer = impressionsWithWatermark.join(
    clicksWithWatermark,
    expr("clickAdId = impressionAdId AND clickTime BETWEEN impressionTime AND impressionTime + interval 1 hour"),
    "leftOuter",
)
