"""
Cache DataFrame and Materialize with count

Category: performance
Tags: learning-spark, cache, count, memory, performance
Status: collected

Caches a computed DataFrame and triggers materialization with count() so subsequent reads hit memory.
"""

from pyspark.sql.functions import col

df = spark.range(1 * 10000000).toDF("id").withColumn("square", col("id") * col("id"))
df.cache()
df.count()
df.count()
