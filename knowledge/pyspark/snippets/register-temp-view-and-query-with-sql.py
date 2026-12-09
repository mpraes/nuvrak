"""
Register Temp View and Query with SQL

Category: dataframe
Tags: spark-sql, temp-view, catalog
Status: collected

Registers a DataFrame as a temporary view and executes a Spark SQL query against it.
"""

elements.createOrReplaceTempView("elements")
spark.sql(
    "select period, count(*) from elements where phase='liq' group by period"
).show(5)
