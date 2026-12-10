"""
Structured Streaming Inner Join with Watermarks

Category: joins
Tags: learning-spark, structured-streaming, stream-stream, watermark, join
Status: collected

Joins two unbounded streams using watermarks and a bounded event-time interval condition.
"""

from pyspark.sql.functions import expr

impressionsWithWatermark = (
    impressions.selectExpr("adId AS impressionAdId", "impressionTime")
    .withWatermark("impressionTime", "2 hours")
)
clicksWithWatermark = (
    clicks.selectExpr("adId AS clickAdId", "clickTime")
    .withWatermark("clickTime", "3 hours")
)
matched = impressionsWithWatermark.join(
    clicksWithWatermark,
    expr("clickAdId = impressionAdId AND clickTime BETWEEN impressionTime AND impressionTime + interval 1 hour"),
)
