"""
Manage Spark Catalog Views

Category: dataframe
Tags: catalog, spark-sql, temp-view
Status: collected

Lists registered temporary views in the Spark catalog and drops a view by name.
"""

spark.catalog.listTables()
spark.catalog.dropTempView("elements")
