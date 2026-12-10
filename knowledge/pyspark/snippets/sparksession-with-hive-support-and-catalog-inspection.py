"""
SparkSession with Hive Support and Catalog Inspection

Category: dataframe
Tags: hive, catalog, sparksession, metadata
Status: collected

Enables Hive metastore support and inspects databases, tables, and columns via spark.catalog.
"""

from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local").enableHiveSupport().getOrCreate()
spark.catalog.listDatabases()
spark.catalog.listTables()
spark.catalog.listColumns("us_delay_flights_tbl")
