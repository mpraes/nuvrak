"""
Read and Write Apache Avro Files

Category: dataframe
Tags: avro, read, write, serialization
Status: collected

Reads and writes DataFrames in Apache Avro format.
"""

df = spark.read.format("avro").load("/databricks-datasets/learning-spark-v2/flights/summary-data/avro/*")
df.write.format("avro").mode("overwrite").save("/tmp/data/avro/df_avro")
