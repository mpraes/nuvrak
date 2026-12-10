"""
Structured Streaming Stream-Stream Join

Category: joins
Tags: learning-spark, structured-streaming, stream-stream, join
Status: collected

Joins two unbounded streaming DataFrames on a shared key while buffering state.
"""

impressions = spark.readStream.parquet("/path/to/impressions")
clicks = spark.readStream.parquet("/path/to/clicks")
matched = impressions.join(clicks, "adId")
