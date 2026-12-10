"""
Read and Write Compressed ORC Files

Category: dataframe
Tags: orc, snappy, columnar, read, write
Status: collected

Reads ORC files using the vectorized reader and writes back with Snappy compression.
"""

df = spark.read.format("orc").option("path", "/databricks-datasets/learning-spark-v2/flights/summary-data/orc/*").load()
df.write.format("orc").mode("overwrite").option("compression", "snappy").save("/tmp/data/orc/flights_orc")
