"""
Programmatic StructType Schema for CSV

Category: dataframe
Tags: learning-spark, schema, structtype, structfield, csv
Status: collected

Defines an explicit StructType schema programmatically before reading a large CSV file.
"""

from pyspark.sql.types import StructType, StructField, IntegerType, StringType

fire_schema = StructType([
    StructField("CallNumber", IntegerType(), True),
    StructField("UnitID", StringType(), True),
    StructField("IncidentNumber", IntegerType(), True),
    StructField("CallType", StringType(), True),
    StructField("CallDate", StringType(), True),
])
fire_df = spark.read.schema(fire_schema).option("header", "true").csv(sf_fire_file)
