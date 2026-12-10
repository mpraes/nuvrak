"""
Structured Streaming Fair Scheduler Pools

Category: performance
Tags: structured-streaming, scheduler, pool, concurrency
Status: collected

Assigns concurrent streaming queries to separate Spark scheduler pools.
"""

spark.sparkContext.setLocalProperty("spark.scheduler.pool", "pool1")
df.writeStream.queryName("query1").format("parquet").start(path1)

spark.sparkContext.setLocalProperty("spark.scheduler.pool", "pool2")
df.writeStream.queryName("query2").format("parquet").start(path2)
