"""
Structured Streaming Read JSON Directory

Category: dataframe
Tags: structured-streaming, json, readStream, schema
Status: collected

Streams JSON files arriving in a directory using an explicit StructType schema.
"""

from pyspark.sql.types import StructType, StructField, IntegerType

fileSchema = StructType().add(StructField("key", IntegerType())).add(StructField("value", IntegerType()))
inputDF = spark.readStream.format("json").schema(fileSchema).load(inputDirectoryOfJsonFiles)
