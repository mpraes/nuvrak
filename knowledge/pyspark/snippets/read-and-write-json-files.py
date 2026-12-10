"""
Read and Write JSON Files

Category: dataframe
Tags: learning-spark, json, read, write, snappy
Status: collected

Reads JSON files into a DataFrame and writes them back with overwrite mode and Snappy compression.
"""

file = "/databricks-datasets/learning-spark-v2/flights/summary-data/json/*"
df = spark.read.format("json").load(file)

(df.write.format("json")
 .mode("overwrite")
 .option("compression", "snappy")
 .save("/tmp/data/json/df_json"))
