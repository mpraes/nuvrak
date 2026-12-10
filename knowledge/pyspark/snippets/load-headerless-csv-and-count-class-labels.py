"""
Load Headerless CSV and Count Class Labels

Category: dataframe
Tags: csv, toDF, groupBy, kdd-cup, anomaly-detection
Status: collected

Reads a headerless CSV dataset, assigns column names with toDF(), and counts label frequencies.
"""

from pyspark.sql.functions import col

data_without_header = spark.read.option("inferSchema", True).option("header", False).csv("data/kddcup.data")
data = data_without_header.toDF(*column_names)
data.select("label").groupBy("label").count().orderBy(col("count").desc()).show(25)
