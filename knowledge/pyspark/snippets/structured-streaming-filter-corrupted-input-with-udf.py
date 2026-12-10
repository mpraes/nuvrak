"""
Structured Streaming Filter Corrupted Input with UDF

Category: transformations
Tags: learning-spark, structured-streaming, udf, filter, fault-tolerance
Status: collected

Filters out malformed records in a streaming DataFrame using a registered UDF.
"""

filteredLines = lines.filter("isCorruptedUdf(value) = false")
words = filteredLines.select(explode(split(col("value"), "\\s")).alias("word"))
