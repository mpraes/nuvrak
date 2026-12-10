"""
Read Spark SQL Table into DataFrame

Category: dataframe
Tags: learning-spark, spark-sql, table, read
Status: collected

Loads an existing Spark SQL table into a DataFrame using spark.sql() or spark.table().
"""

us_flights_df = spark.sql("SELECT * FROM us_delay_flights_tbl")
us_flights_df2 = spark.table("us_delay_flights_tbl")
