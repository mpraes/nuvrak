"""
Higher-Order Function Filter on Array in SQL

Category: transformations
Tags: higher-order-functions, array, filter, spark-sql
Status: collected

Filters elements inside an array column without exploding using Spark SQL filter().
"""

spark.sql("""
SELECT celsius, filter(celsius, t -> t > 38) AS high
FROM tC
""").show()
