"""
Manage Structured Streaming Query Lifecycle

Category: transformations
Tags: learning-spark, structured-streaming, awaitTermination, stop
Status: collected

Waits for a streaming query with an optional timeout and stops it explicitly.
"""

streamingQuery.awaitTermination(60000)
streamingQuery.stop()
