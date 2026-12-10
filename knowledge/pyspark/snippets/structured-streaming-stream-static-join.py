"""
Structured Streaming Stream-Static Join

Category: joins
Tags: structured-streaming, join, stream-static
Status: collected

Joins an unbounded streaming DataFrame with a static lookup DataFrame on a common key.
"""

impressionsStatic = spark.read.parquet("/path/to/impressions")
clicksStream = spark.readStream.parquet("/path/to/clicks")
matched = clicksStream.join(impressionsStatic, "adId")
