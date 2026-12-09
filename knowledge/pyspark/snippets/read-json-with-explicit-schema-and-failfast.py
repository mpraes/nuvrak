"""
Read JSON with Explicit Schema and FAILFAST

Category: dataframe
Tags: json, schema, structtype, failfast
Status: collected

Reads a JSON file enforcing a strict StructType schema using FAILFAST mode.
"""

import pyspark.sql.types as T

image_schema = T.StructType([
    T.StructField("medium", T.StringType()),
    T.StructField("original", T.StringType()),
])
shows = spark.read.json(
    "./data/shows/shows-silicon-valley.json",
    schema=image_schema,
    mode="FAILFAST",
)
