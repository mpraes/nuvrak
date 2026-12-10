"""
Define DDL Schema with ArrayType

Category: dataframe
Tags: schema, ddl, array, createDataFrame
Status: collected

Defines a DataFrame schema using a concise DDL string including an ARRAY<STRING> column.
"""

from pyspark.sql import SparkSession

schema = "`Id` INT, `First` STRING, `Last` STRING, `Url` STRING, `Published` STRING, `Hits` INT, `Campaigns` ARRAY<STRING>"
data = [[1, "Jules", "Damji", "https://tinyurl.1", "1/4/2016", 4535, ["twitter", "LinkedIn"]]]
blogs_df = spark.createDataFrame(data, schema)
